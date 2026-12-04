"""CORE-05: validation registry (data/validation.json) and the aggregation gate.

The mechanism is tested on a throw-away copy of a tiny repository layout (tmp_path), so each test can
change code or CAD and see the flag drop; crediting and order are tested on a tiny git repository built
in tmp_path; the real registry is checked for integrity against git.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from px2_twin.core import validation as V
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.paths import PROJECT_DIR

REAL_SNAP = PROJECT_DIR / "data" / "cad_snapshots" / "2026-11-29_baseline.json"

# A tiny px2_twin tree: sim_a imports a core physics module (module level) and an interface module
# (function level); sim_b imports sim_a (its upstream); cad_import imports frames (every sim's code).
TREE = {
    "px2_twin/__init__.py": "",
    "px2_twin/core/__init__.py": "",
    "px2_twin/core/sections.py": "def inertia(b, h):\n    return b * h ** 3 / 12\n",
    "px2_twin/core/schema.py": "class DesignSpec:\n    pass\n",
    "px2_twin/core/frames.py": "OFFSET = 5.24\n",
    "px2_twin/core/cad_import.py": "from px2_twin.core.frames import OFFSET\nfrom px2_twin.core import schema\n",
    "px2_twin/sims/__init__.py": "",
    "px2_twin/sims/sim_a/__init__.py": "",
    "px2_twin/sims/sim_a/sim.py": "from px2_twin.core.sections import inertia\nX = 1\n\n\ndef run():\n    from px2_twin.core.schema import DesignSpec\n    return inertia(1, 2)\n",
    "px2_twin/sims/sim_a/table.json": '{"k": 1}\n',
    "px2_twin/sims/sim_a/test_sim.py": "from px2_twin.core import engine\n\n\ndef test(): pass\n",
    "px2_twin/sims/sim_b/__init__.py": "",
    "px2_twin/sims/sim_b/sim.py": "from px2_twin.sims.sim_a.sim import X\nY = 2\n",
}
DAG = {"sim_a": [], "sim_b": ["sim_a"]}


def _write_tree(root: Path, tree: dict[str, str]) -> None:
    for rel, txt in tree.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(txt, encoding="utf-8", newline="\n")


@pytest.fixture()
def repo(tmp_path: Path):
    """Two sims, A upstream of B; A reads a CAD export directly. Registry written as if both were audited."""
    root = tmp_path
    _write_tree(root, TREE)
    (root / V.SIMS_REL / "sim_a" / "__pycache__").mkdir()
    (root / V.SIMS_REL / "sim_a" / "__pycache__" / "sim.cpython-312.pyc").write_bytes(b"\x00")
    snaps = root / "data" / "cad_snapshots"
    snaps.mkdir(parents=True)
    shutil.copyfile(REAL_SNAP, snaps / REAL_SNAP.name)
    exp = root / "data" / "cad_exports" / "2026-11-30_v1"
    exp.mkdir(parents=True)
    (exp / "mass_properties.json").write_text("{}\n", encoding="utf-8")
    pats = {"sim_a": ["data/cad_exports/*/mass_properties.json"], "sim_b": []}
    ups = V.transitive_upstream(DAG)

    reg = {"schema": V.REGISTRY_SCHEMA, "sims": {}}
    for name in ("sim_a", "sim_b"):
        files, deps = V.code_files(name, root, ups[name])
        reg["sims"][name] = {
            "audits": [{"task": f"T-{name}", "audit_report": None, "commit": "0" * 40, "merged_as": None}],
            "cad_snapshot": {"id": "2026-11-29_baseline", "sha256": V.sha256_bytes(REAL_SNAP.read_bytes())},
            "cad_inputs": {"patterns": pats[name], "files": V.cad_input_files(name, root, pats[name])},
            "files": {p: {"sha256": s, "task": f"T-{name}", **({"via": "import"} if p in deps else {})} for p, s in files.items()},
        }
    return root, reg


def _ev(root, reg, cad=None, dag=DAG):
    return V.evaluate(dag, cad=cad, registry=reg, root=root)


def test_unchanged_is_audited_and_gate_open(repo):
    root, reg = repo
    rep = _ev(root, reg, cad=load_snapshot(REAL_SNAP))
    for n in DAG:
        sv = rep.sims[n]
        assert (sv.status, sv.audit_current, sv.chain_current, sv.reasons) == ("audited", True, True, [])
        assert sv.whole_package_one_audit
    assert rep.gate.open and rep.gate.blocking == []
    assert not any("__pycache__" in p for p in reg["sims"]["sim_a"]["files"])


def test_code_of_a_sim_is_its_package_and_its_imported_modules(repo):
    root, _ = repo
    ups = V.transitive_upstream(DAG)
    _, deps_a = V.code_files("sim_a", root, ups["sim_a"])
    _, deps_b = V.code_files("sim_b", root, ups["sim_b"])
    common = ["px2_twin/__init__.py", "px2_twin/core/__init__.py", "px2_twin/core/cad_import.py", "px2_twin/core/frames.py",
              "px2_twin/sims/__init__.py"]
    # sections: imported by sim_a; schema: interface, not counted; engine: imported by a test file only
    assert deps_a == sorted(common + ["px2_twin/core/sections.py"])
    # sim_b imports sim_a, its upstream: covered by the chain flag, so not part of sim_b's code
    assert deps_b == sorted(common)


@pytest.mark.parametrize("change", ["edit", "add", "remove", "edit_test", "edit_data"])
def test_code_change_since_audit_shows_not_current(repo, change):
    root, reg = repo
    d = root / V.SIMS_REL / "sim_a"
    if change == "edit":
        (d / "sim.py").write_text(TREE["px2_twin/sims/sim_a/sim.py"].replace("X = 1", "X = 1.0000001"), encoding="utf-8")
    elif change == "add":
        (d / "helper.py").write_text("", encoding="utf-8")
    elif change == "remove":
        (d / "table.json").unlink()
    elif change == "edit_test":
        (d / "test_sim.py").write_text("def test(): assert True\n", encoding="utf-8")
    else:
        (d / "table.json").write_text('{"k": 2}\n', encoding="utf-8")
    rep = _ev(root, reg, cad=load_snapshot(REAL_SNAP))
    a, b = rep.sims["sim_a"], rep.sims["sim_b"]
    assert a.status == "changed" and not a.audit_current and not a.chain_current
    assert len(a.reasons) == 1 and a.reasons[0].startswith("code: px2_twin/sims/sim_a/")
    # downstream keeps its own flag but loses the chain flag; the gate closes on both
    assert b.audit_current and not b.chain_current and b.upstream_not_current == ["sim_a"]
    assert not rep.gate.open and rep.gate.blocking == ["sim_a", "sim_b"]


def test_imported_core_module_change_shows_not_current(repo):
    """Audit CORE-05.1 finding 2: a change to the core code a sim computes with drops its flag."""
    root, reg = repo
    p = root / "px2_twin" / "core" / "sections.py"
    p.write_text(p.read_text(encoding="utf-8").replace("/ 12", "/ 12 * 1.005"), encoding="utf-8")
    rep = _ev(root, reg)
    a, b = rep.sims["sim_a"], rep.sims["sim_b"]
    assert a.status == "changed" and a.reasons == ["code: px2_twin/core/sections.py (imported) changed since audit T-sim_a"]
    assert b.audit_current and not b.chain_current and b.upstream_not_current == ["sim_a"]
    # the CAD loader and what it imports are code of every sim
    f = root / "px2_twin" / "core" / "frames.py"
    f.write_text("OFFSET = 5.25\n", encoding="utf-8")
    rep = _ev(root, reg)
    assert all(any(r.startswith("code: px2_twin/core/frames.py (imported) changed") for r in sv.reasons) for sv in rep.sims.values())


def test_new_import_is_seen(repo):
    root, reg = repo
    p = root / V.SIMS_REL / "sim_b" / "sim.py"
    p.write_text(TREE["px2_twin/sims/sim_b/sim.py"] + "\n\ndef f():\n    from px2_twin.core.sections import inertia\n", encoding="utf-8")
    rep = _ev(root, reg)
    assert "code: px2_twin/core/sections.py (imported) added since the audit" in rep.sims["sim_b"].reasons


def test_import_of_a_sim_that_is_not_upstream_is_code(repo):
    root, reg = repo
    # sim_a imports sim_b although sim_b is not upstream of it: sim_b's files are then sim_a's code
    p = root / V.SIMS_REL / "sim_a" / "sim.py"
    p.write_text(TREE["px2_twin/sims/sim_a/sim.py"] + "\n\ndef g():\n    from px2_twin.sims.sim_b import sim\n", encoding="utf-8")
    _, deps = V.code_files("sim_a", root, [])
    assert {"px2_twin/sims/sim_b/__init__.py", "px2_twin/sims/sim_b/sim.py"} <= set(deps)


def test_interface_modules_are_outside_the_fingerprint(repo):
    """Documented boundary (docs/core/validation.md): an edit to core/schema.py does not change the flag."""
    root, reg = repo
    (root / "px2_twin" / "core" / "schema.py").write_text("class DesignSpec:\n    x = 1\n", encoding="utf-8")
    assert _ev(root, reg).sims["sim_a"].status == "audited"
    assert "px2_twin/core/schema.py" in V.CORE_INTERFACE


def test_crlf_rewrite_counts_as_a_change(repo):
    root, reg = repo
    p = root / V.SIMS_REL / "sim_b" / "sim.py"
    p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
    assert _ev(root, reg).sims["sim_b"].status == "changed"


def test_cad_snapshot_of_the_run_differs(repo):
    root, reg = repo
    cad = load_snapshot(REAL_SNAP)
    rep = _ev(root, reg, cad=cad.model_copy(update={"version": "2026-12-01_asbuilt"}))
    assert all(sv.status == "changed" for sv in rep.sims.values())
    assert "the audit ran on '2026-11-29_baseline'" in rep.sims["sim_b"].reasons[0]
    assert rep.sims["sim_b"].cad_snapshot_run == "2026-12-01_asbuilt"
    # same id, a value edited in memory
    edited = cad.model_copy(update={"hook_pin_r_mm": cad.hook_pin_r_mm + 0.01})
    rep = _ev(root, reg, cad=edited)
    assert rep.sims["sim_b"].reasons == ["CAD snapshot of the run differs from 2026-11-29_baseline.json (edited in memory)"]


def test_cad_snapshot_file_changed_on_disk(repo):
    root, reg = repo
    f = root / "data" / "cad_snapshots" / REAL_SNAP.name
    f.write_bytes(f.read_bytes() + b"\n")
    for cad in (None, load_snapshot(f)):
        rep = _ev(root, reg, cad=cad)
        assert not rep.sims["sim_b"].audit_current
        assert any("changed" in r for r in rep.sims["sim_b"].reasons)


def test_new_cad_export_read_directly_by_a_sim(repo):
    root, reg = repo
    new = root / "data" / "cad_exports" / "2026-12-02_v2"
    new.mkdir()
    (new / "mass_properties.json").write_text("{}\n", encoding="utf-8")
    rep = _ev(root, reg)
    assert rep.sims["sim_a"].reasons == ["CAD input data/cad_exports/2026-12-02_v2/mass_properties.json added since the audit"]
    assert rep.sims["sim_b"].audit_current and not rep.sims["sim_b"].chain_current


def test_match_cad_inputs_pattern_forms():
    names = [
        "data/cad_exports/v1/mass_properties.json",
        "data/cad_exports/v1/meshes/limb.stl",
        "data/cad_exports/v1/raw/deep/x.json",
        "data/cad_exports/raw_dump/a.json",            # no marker: not an export the sim can read
        "data/cad_exports/tools/build.py",
        "data/cad_exports/top.json",
        "data/cad_snapshots/trigger_v3_a.json",
        "data/cad_snapshots/sub/trigger_v3_b.json",    # a plain "*" never crosses a "/"
    ]
    assert V.match_cad_inputs(names, ["data/cad_exports/*{mass_properties.json}/**"]) == [
        "data/cad_exports/v1/mass_properties.json", "data/cad_exports/v1/meshes/limb.stl", "data/cad_exports/v1/raw/deep/x.json"]
    assert V.match_cad_inputs(names, ["data/cad_exports/*/**"]) == sorted(n for n in names if n.startswith("data/cad_exports/") and n.count("/") > 2)
    assert V.match_cad_inputs(names, ["data/cad_snapshots/trigger_v3_*.json"]) == ["data/cad_snapshots/trigger_v3_a.json"]


@pytest.mark.parametrize("change", ["edit_mesh", "remove_mesh", "new_export", "raw_dump"])
def test_files_below_a_read_export_folder(repo, change):
    """Audit CORE-05.2 finding 1: a sim reads files whose names come from data (meshes named in transforms.json)."""
    root, reg = repo
    exp = root / "data" / "cad_exports" / "2026-11-30_v1"
    (exp / "meshes").mkdir()
    (exp / "meshes" / "limb.stl").write_bytes(b"\x00" * 84)
    pats = ["data/cad_exports/*{mass_properties.json}/**"]
    reg["sims"]["sim_a"]["cad_inputs"] = {"patterns": pats, "files": V.cad_input_files("sim_a", root, pats)}
    assert sorted(reg["sims"]["sim_a"]["cad_inputs"]["files"]) == [
        "data/cad_exports/2026-11-30_v1/mass_properties.json", "data/cad_exports/2026-11-30_v1/meshes/limb.stl"]
    assert _ev(root, reg).sims["sim_a"].status == "audited"
    mesh = "data/cad_exports/2026-11-30_v1/meshes/limb.stl"
    if change == "edit_mesh":
        (root / mesh).write_bytes(b"\x00" * 83 + b"\x01")
        want = [f"CAD input {mesh} changed since the audit"]
    elif change == "remove_mesh":
        (root / mesh).unlink()
        want = [f"CAD input {mesh} removed since the audit"]
    elif change == "new_export":
        new = root / "data" / "cad_exports" / "2026-12-02_v2" / "meshes"
        new.mkdir(parents=True)
        (new.parent / "mass_properties.json").write_text("{}\n", encoding="utf-8")
        (new / "limb.stl").write_bytes(b"\x00" * 84)
        want = ["CAD input data/cad_exports/2026-12-02_v2/mass_properties.json added since the audit",
                "CAD input data/cad_exports/2026-12-02_v2/meshes/limb.stl added since the audit"]
    else:  # a raw dump without mass_properties.json is never picked by cad_export="auto"
        raw = root / "data" / "cad_exports" / "2026-12-02_raw"
        raw.mkdir()
        (raw / "x.json").write_text("{}\n", encoding="utf-8")
        want = []
    sv = _ev(root, reg).sims["sim_a"]
    assert sv.reasons == want
    assert sv.status == ("changed" if want else "audited")


def test_real_shot_energy_mesh_edit_drops_the_flag(tmp_path):
    """Audit CORE-05.2 finding 1, the auditor's probe on real files: one limb STL edited in a copy of the tree."""
    reg = V.load_registry()
    if not reg["sims"].get("shot_energy", {}).get("audits"):
        pytest.skip("shot_energy has no audit recorded")
    for top in ("px2_twin", "data/cad_exports"):
        for p in (PROJECT_DIR / top).rglob("*"):
            rel = p.relative_to(PROJECT_DIR)
            if p.is_file() and not V._skip(rel.parts):
                (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, tmp_path / rel)
    (tmp_path / "data" / "cad_snapshots").mkdir(parents=True)
    shutil.copyfile(REAL_SNAP, tmp_path / "data" / "cad_snapshots" / REAL_SNAP.name)
    ups = V._sim_upstreams()
    dag = {n: sorted(ups[n]) for n in sorted(ups, key=lambda n: len(ups[n]))}
    assert V.evaluate(dag, registry=reg, root=tmp_path).sims["shot_energy"].status == "audited"
    mesh = "data/cad_exports/2026-11-30_v1/meshes/25mm_Limb__Default.stl"
    b = bytearray((tmp_path / mesh).read_bytes())
    b[96] ^= 0x01  # one bit of the first vertex of the first triangle
    (tmp_path / mesh).write_bytes(bytes(b))
    sv = V.evaluate(dag, registry=reg, root=tmp_path).sims["shot_energy"]
    assert sv.status == "changed" and sv.reasons == [f"CAD input {mesh} changed since the audit"]


def test_real_registry_covers_every_mesh_shot_energy_names():
    """The meshes shot_energy reads are named in transforms.json (data), so the code scan cannot see them."""
    from px2_twin.sims.shot_energy.masses import latest_cad_export

    exp = latest_cad_export()
    if exp is None:
        pytest.skip("no CAD export")
    files = V.load_registry()["sims"]["shot_energy"]["cad_inputs"]["files"]
    tr = json.loads((exp / "transforms.json").read_text(encoding="utf-8"))
    named = {(exp / c["mesh"]).relative_to(PROJECT_DIR).as_posix() for c in tr.get("components", {}).values() if c.get("mesh")}
    assert named and named <= set(files), sorted(named - set(files))


def test_cad_inputs_match_the_registry_patterns():
    """Audit CORE-05.3 O1: evaluate() uses the patterns stored in the registry, so a regression in
    CAD_INPUTS alone would pass every other test until the next reseed. Pin them together."""
    reg = V.load_registry()["sims"]
    for sim, pats in V.CAD_INPUTS.items():
        if sim in reg:
            assert reg[sim].get("cad_inputs", {}).get("patterns") == pats, sim


def test_unaudited_and_uncovered(repo):
    root, reg = repo
    rep = _ev(root, {"schema": V.REGISTRY_SCHEMA, "sims": {}})
    assert {sv.status for sv in rep.sims.values()} == {"unaudited"} and not rep.gate.open
    path = "px2_twin/sims/sim_b/sim.py"
    reg["sims"]["sim_b"]["files"][path] = {"sha256": None, "task": None}
    rep = _ev(root, reg)
    assert rep.sims["sim_b"].reasons == [f"code: {path} not covered by any passed audit of this sim"]
    assert not rep.sims["sim_b"].whole_package_one_audit


def test_registry_schema_mismatch_raises(tmp_path):
    p = tmp_path / "v.json"
    p.write_text(json.dumps({"schema": 99, "sims": {}}), encoding="utf-8")
    with pytest.raises(ValueError):
        V.load_registry(p)


def test_credits_rule():
    owner = "L"
    assert V.credits({"lane": "L"}, "sim_x", True, owner) == "lane L owns the package"
    assert V.credits({"lane": "L"}, "sim_x", False, owner) is None          # did not change the package
    assert V.credits({"lane": "C"}, "sim_x", True, owner) is None          # another lane's edit (a hook)
    assert V.credits({"lane": "C", "audits_sims": ["sim_x"]}, "sim_x", False, owner) == "board audits_sims"
    assert V.credits({"lane": "L"}, "sim_x", True, None) is None           # package owned by no lane


# ---------------------------------------------------------------- crediting and order on a tiny git repository


def _g(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@invalid", "-c", "core.autocrlf=false", *args], cwd=root,
                          capture_output=True, text=True, check=True).stdout.strip()


def _commit(root: Path, files: dict[str, str], msg: str) -> str:
    _write_tree(root, files)
    _g(root, "add", "-A")
    _g(root, "commit", "-q", "-m", msg)
    return _g(root, "rev-parse", "HEAD")


def _task_branch(root: Path, task: str, base: str, files: dict[str, str]) -> str:
    _g(root, "checkout", "-q", "-b", f"task/{task}", base)
    c = _commit(root, files, task)
    _g(root, "checkout", "-q", "main")
    return c


def _merge(root: Path, task: str, commit: str) -> None:
    _g(root, "merge", "-q", "--no-ff", "-m", f"merge {task} (audited)", commit)
    _write_tree(root, {f"ops/state/{task}.json": json.dumps({"task": task, "state": "done", "commit": commit}),
                       f"ops/audits/{task}.1.md": f"# Audit {task} #1 — PASS\n"})
    _g(root, "add", "-A")
    _g(root, "commit", "-q", "-m", f"state {task}: done")


@pytest.fixture()
def gitrepo(tmp_path: Path):
    """main: sim_x (lane L) imports core/sections (lane C). Tasks, in merge order:
    L-1 changes sim.py; L-3 (cut before L-1 merged) changes table.json; L-2 (cut before both) changes a doc only;
    C-1 changes core/sections.py; R-1 (lane C) is named on the board as an audit of sim_x and changes a report only."""
    root = tmp_path / "r"
    root.mkdir()
    _g(root, "init", "-q", "-b", "main")
    tree = {k: v for k, v in TREE.items() if not k.startswith("px2_twin/sims/sim_")}
    tree.update({
        "px2_twin/sims/sim_x/__init__.py": "",
        "px2_twin/sims/sim_x/sim.py": "from px2_twin.core.sections import inertia\nK = 1\n",
        "px2_twin/sims/sim_x/table.json": '{"k": 1}\n',
        "ops/BOARD.json": json.dumps({"lanes": {"L": {"owns": ["px2_twin/sims/sim_x/"]}, "C": {"owns": ["px2_twin/core/"]}},
                                      "tasks": [{"id": "L-1", "lane": "L"}, {"id": "L-2", "lane": "L"}, {"id": "L-3", "lane": "L"},
                                                {"id": "C-1", "lane": "C"}, {"id": "R-1", "lane": "C", "audits_sims": ["sim_x"]}]}),
        ".gitattributes": "* -text\n",
    })
    (root / "data" / "cad_snapshots").mkdir(parents=True)
    shutil.copyfile(REAL_SNAP, root / "data" / "cad_snapshots" / REAL_SNAP.name)
    c0 = _commit(root, tree, "bootstrap")
    l1 = _task_branch(root, "L-1", c0, {"px2_twin/sims/sim_x/sim.py": "from px2_twin.core.sections import inertia\nK = 2\n"})
    l3 = _task_branch(root, "L-3", c0, {"px2_twin/sims/sim_x/table.json": '{"k": 3}\n'})
    l2 = _task_branch(root, "L-2", c0, {"docs/l2.md": "doc only\n"})
    _merge(root, "L-1", l1)
    _merge(root, "L-3", l3)
    _merge(root, "L-2", l2)
    return root, {"L-1": l1, "L-2": l2, "L-3": l3}


def test_seed_credits_only_the_branch_own_changes_newest_first(gitrepo):
    """Audit CORE-05.1 findings 1 and 4. L-2 was cut before L-1 and L-3 changed sim_x: the plain diff from
    main to L-2 shows sim_x changed, its own diff does not, so L-2 is not credited. Order: newest first."""
    root, c = gitrepo
    tasks = {t["task"]: t for t in V._merged_tasks(root, "HEAD")}
    assert [t["task"] for t in V._merged_tasks(root, "HEAD")] == ["L-2", "L-3", "L-1"]
    two_dot = _g(root, "diff", "--name-only", tasks["L-2"]["base"], c["L-2"], "--", "px2_twin/sims").splitlines()
    assert two_dot and V.own_changes(root, tasks["L-2"]["base"], c["L-2"]) == []
    reg = V.seed(root=root, sims=["sim_x"])
    rec = reg["sims"]["sim_x"]
    assert [a["task"] for a in rec["audits"]] == ["L-3", "L-1"]
    assert rec["files"]["px2_twin/sims/sim_x/sim.py"]["task"] == "L-1"
    assert rec["files"]["px2_twin/sims/sim_x/table.json"]["task"] == "L-3"
    assert rec["files"]["px2_twin/core/sections.py"] == {"sha256": V.sha256_bytes((root / "px2_twin/core/sections.py").read_bytes()),
                                                         "task": "L-3", "via": "import"}
    # record() of the newest audit on the registry as it stood before it gives the same order
    before = V.seed(root=root, ref=f"HEAD~{2 * 2}", sims=["sim_x"])  # before the L-3 and L-2 merges
    assert [a["task"] for a in before["sims"]["sim_x"]["audits"]] == ["L-1"]
    p = root / "v.json"
    V.write_registry(before, p)
    after = V.record("L-3", c["L-3"], root=root, sims=["sim_x"], path=p)
    assert [a["task"] for a in after["sims"]["sim_x"]["audits"]] == ["L-3", "L-1"]
    assert after["sims"]["sim_x"]["files"] == rec["files"]


def test_core_change_by_another_lane_uncovers_until_a_named_reaudit(gitrepo):
    root, _ = gitrepo
    head = _g(root, "rev-parse", "HEAD")
    c1 = _task_branch(root, "C-1", head, {"px2_twin/core/sections.py": "def inertia(b, h):\n    return 1.005 * b * h ** 3 / 12\n"})
    _merge(root, "C-1", c1)
    reg = V.seed(root=root, sims=["sim_x"])
    assert [a["task"] for a in reg["sims"]["sim_x"]["audits"]] == ["L-3", "L-1"]   # C-1 is not an audit of sim_x
    assert reg["sims"]["sim_x"]["files"]["px2_twin/core/sections.py"]["sha256"] is None
    rep = V.evaluate({"sim_x": []}, registry=reg, root=root)
    assert rep.sims["sim_x"].status == "changed"
    assert rep.sims["sim_x"].reasons == ["code: px2_twin/core/sections.py (imported) not covered by any passed audit of this sim"]
    # a task the board names as an audit of sim_x covers it again, without changing the package
    r1 = _task_branch(root, "R-1", _g(root, "rev-parse", "HEAD"), {"docs/r1.md": "re-audit of sim_x\n"})
    _merge(root, "R-1", r1)
    reg = V.seed(root=root, sims=["sim_x"])
    rec = reg["sims"]["sim_x"]
    assert [(a["task"], a["credited_by"]) for a in rec["audits"]] == [("R-1", "board audits_sims")]
    assert V.evaluate({"sim_x": []}, registry=reg, root=root).sims["sim_x"].status == "audited"


# ---------------------------------------------------------------- the real registry


def _git(*args) -> bytes:
    return subprocess.run(["git", *args], cwd=PROJECT_DIR, capture_output=True, check=True).stdout


def _have_git() -> bool:
    try:
        _git("rev-parse", "HEAD")
        return True
    except Exception:
        return False


def test_real_registry_names_passed_audits():
    from px2_twin.core.engine import TwinEngine

    reg = V.load_registry()
    eng = TwinEngine()
    # a sim without an entry is evaluated as unaudited (not an error): no coverage assertion here
    rep = eng.validation()
    assert all(rep.sims[n].status == "unaudited" for n in eng.sims if n not in reg["sims"])
    for name, rec in reg["sims"].items():
        for a in rec["audits"]:
            rpt = PROJECT_DIR / a["audit_report"]
            assert rpt.exists() and "PASS" in rpt.read_text(encoding="utf-8").splitlines()[0], (name, a)
        tasks = {a["task"] for a in rec["audits"]}
        assert {f["task"] for f in rec.get("files", {}).values()} <= tasks | {None}


@pytest.mark.skipif(not _have_git(), reason="needs the git history")
def test_real_registry_hashes_are_the_audited_bytes():
    """Every recorded file hash is the blob at the audited commit of the task it names (no hand edits);
    the CAD snapshot hash is the one at the newest audit, audits[0]."""
    reg = V.load_registry()
    for name, rec in reg["sims"].items():
        commits = {a["task"]: a["commit"] for a in rec["audits"]}
        for path, f in rec.get("files", {}).items():
            if f["sha256"] is None:
                continue
            c = commits[f["task"]]
            _git("merge-base", "--is-ancestor", c, "HEAD")
            assert V.sha256_bytes(_git("show", f"{c}:{path}")) == f["sha256"], (name, path)
        snap = rec.get("cad_snapshot")
        if snap:
            newest = rec["audits"][0]["commit"]
            assert V.sha256_bytes(_git("show", f"{newest}:data/cad_snapshots/{snap['id']}.json")) == snap["sha256"]


@pytest.mark.skipif(not _have_git(), reason="needs the git history")
def test_real_registry_audits_newest_merge_first():
    reg = V.load_registry()
    for name, rec in reg["sims"].items():
        merged = [a["merged_as"] for a in rec["audits"]]
        assert None not in merged[1:], name   # only the audit recorded inside the current merge lacks its merge id
        known = [m for m in merged if m]
        for newer, older in zip(known, known[1:]):
            _git("merge-base", "--is-ancestor", older, newer)


@pytest.mark.skipif(not _have_git(), reason="needs the git history")
def test_real_tasks_credited_only_for_packages_they_changed():
    """Audit CORE-05.1 finding 1 on real history: CORE-19 (drift.py and its report) and BAL-02
    (shot_energy) were merged after main changed latch_contact and draw_force; neither covers them."""
    tasks = {t["task"]: t for t in V._merged_tasks(PROJECT_DIR, "HEAD")}
    if "CORE-19" not in tasks or "BAL-02" not in tasks:
        pytest.skip("history without CORE-19 or BAL-02")
    c19, b02 = tasks["CORE-19"], tasks["BAL-02"]
    assert V.own_changes(PROJECT_DIR, c19["base"], c19["commit"]) == []
    assert not any(p.startswith("px2_twin/sims/draw_force/") for p in V.own_changes(PROJECT_DIR, b02["base"], b02["commit"]))
    reg = V.load_registry()
    assert "CORE-19" not in {a["task"] for a in reg["sims"].get("latch_contact", {}).get("audits", [])}
    assert "BAL-02" not in {a["task"] for a in reg["sims"].get("draw_force", {}).get("audits", [])}


def test_real_code_closure_holds_the_core_physics_modules():
    ups = V._sim_upstreams()
    deps = {n: V.code_files(n, upstream=ups[n])[1] for n in ups}
    assert "px2_twin/core/sections.py" in deps["draw_force"]   # limb second moment (audit CORE-05.1 finding 2)
    for n in ("stow_kinematics", "latch_contact"):
        assert "px2_twin/core/frames.py" in deps[n]
    for n, d in deps.items():
        assert V.ENGINE_CAD_LOADER in d and "px2_twin/core/frames.py" in d, n
        assert not set(d) & set(V.CORE_INTERFACE), n
        assert not any(V._sim_of(p) in ups[n] for p in d), n
    for path, why in V.CORE_INTERFACE.items():
        assert (PROJECT_DIR / path).is_file() and len(why) > 20, path


def _names_cad_files(sim: str) -> list[str]:
    """Where a sim's non-test code names a CAD folder: a path string (docstrings excluded) or a folder constant."""
    import ast

    hits = []
    for p in sorted((PROJECT_DIR / V.SIMS_REL / sim).rglob("*.py")):
        if p.name.startswith("test_") or "__pycache__" in p.parts:
            continue
        tree = ast.parse(p.read_bytes())
        docs = {id(n.body[0].value) for n in ast.walk(tree)
                if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
        for n in ast.walk(tree):
            if (isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs
                    and ("cad_snapshots" in n.value or "cad_exports" in n.value)):
                hits.append(f"{p.name}: {n.value[:60]!r}")
            elif isinstance(n, ast.Name) and n.id in ("SNAPSHOTS_DIR", "EXPORTS_DIR", "DATA_DIR", "HANDOFF_DIR"):
                hits.append(f"{p.name}: {n.id}")
    return hits


def test_cad_inputs_cover_the_cad_files_sims_name():
    """Audit CORE-05.1 O5: CAD_INPUTS is a hand list; a sim whose code names a CAD folder must have an entry."""
    ups = V._sim_upstreams()
    for sim in ups:
        hits = _names_cad_files(sim)
        assert not hits or V.CAD_INPUTS.get(sim), (sim, hits)
    assert set(V.CAD_INPUTS) <= set(ups)


def test_real_tree_core_edit_drops_draw_force(tmp_path):
    """Audit CORE-05.1 finding 2, the auditor's probe: limb_second_moment x 1.005 in a copy of the tree."""
    reg = V.load_registry()
    if not reg["sims"].get("draw_force", {}).get("audits"):
        pytest.skip("draw_force has no audit recorded")
    for p in (PROJECT_DIR / "px2_twin").rglob("*"):
        rel = p.relative_to(PROJECT_DIR)
        if p.is_file() and not V._skip(rel.parts):
            (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, tmp_path / rel)
    (tmp_path / "data" / "cad_snapshots").mkdir(parents=True)
    shutil.copyfile(REAL_SNAP, tmp_path / "data" / "cad_snapshots" / REAL_SNAP.name)
    sec = tmp_path / "px2_twin" / "core" / "sections.py"
    txt = sec.read_text(encoding="utf-8")
    assert "return i_25 * (width / 25.0)" in txt
    sec.write_text(txt.replace("return i_25 * (width / 25.0)", "return 1.005 * i_25 * (width / 25.0)"), encoding="utf-8")
    sv = V.evaluate({"draw_force": []}, registry=reg, root=tmp_path).sims["draw_force"]
    assert sv.status == "changed" and any(r.startswith("code: px2_twin/core/sections.py (imported) changed since audit") for r in sv.reasons)


@pytest.mark.skipif(not _have_git(), reason="needs the git history")
def test_record_attributes_files_to_the_audited_commit(tmp_path):
    """record() on a real merged audit (STR-11, draw_force): files whose bytes equal the audited
    commit's take that task; a file edited after the audit would not (checked on a copy)."""
    state = json.loads((PROJECT_DIR / "ops" / "state" / "STR-11.json").read_text(encoding="utf-8"))
    p = tmp_path / "v.json"
    p.write_text(json.dumps({"schema": V.REGISTRY_SCHEMA, "sims": {}}), encoding="utf-8")
    reg = V.record("STR-11", state["commit"], sims=["draw_force"], path=p)
    rec = reg["sims"]["draw_force"]
    now, deps = V.code_files("draw_force")
    at = V._Tree(PROJECT_DIR, state["commit"])  # sha None for a file added after STR-11 (e.g. STR-10's root.py)
    for path, f in rec["files"].items():
        assert (f["task"] == "STR-11") == (at.sha(path) == now[path]), path
        assert (f.get("via") == "import") == (path in deps), path
    assert rec["audits"][0]["audit_report"] == "ops/audits/STR-11.1.md"
    with pytest.raises(ValueError):
        # no PASS report can exist for this id (not a task id): refused, whatever the audit history of the repo
        V.record("NOT-A-TASK", state["commit"], sims=["draw_force"], path=p)


# ---------------------------------------------------------------- engine and API


def test_engine_exposes_the_flags():
    from px2_twin.core.engine import TwinEngine

    eng = TwinEngine()
    rep = eng.validation(cad=load_snapshot())
    assert list(rep.sims) == eng.execution_order()
    assert rep.gate.open == all(sv.chain_current for sv in rep.sims.values())
    rep_t = eng.validation(cad=load_snapshot(), targets=["draw_force"])
    assert list(rep_t.sims) == ["draw_force"]
    assert "px2_twin/core/sections.py" in rep_t.sims["draw_force"].imported_code


def test_api_exposes_the_flags_to_the_viewer():
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app
    from px2_twin.core.cycle import CONTRACT_VERSION, CycleTimeline

    c = TestClient(app)
    r = c.get("/api/validation")
    assert r.status_code == 200
    body = r.json()
    assert set(body) >= {"sims", "gate", "label_note"} and "draw_force" in body["sims"]
    assert isinstance(body["sims"]["draw_force"]["audit_current"], bool)
    assert c.get("/api/validation", params={"cad_snapshot": "no_such_snapshot"}).status_code == 400

    r = c.post("/api/run", json={"preset": "frozen_2026_11_29", "targets": ["draw_force"]})
    assert r.status_code == 200
    v = r.json()["validation"]
    assert list(v["sims"]) == ["draw_force"] and isinstance(v["gate"]["open"], bool)

    r = c.post("/api/cycle", json={"preset": "frozen_2026_11_29", "u": 0.5})
    assert r.status_code == 200
    v = r.json()["validation"]
    assert set(v["sims"]) == set(body["sims"]) and "chain_current" in v["sims"]["latch_contact"]
    # Coordinator decision 02:00 (2026-12-04, option (a), Gabriel may veto), TWIN-5: the contract is 1.2.0;
    # this checks what CORE-05 meant, that validation exists since 1.1.0.
    assert "validation" in CycleTimeline.model_fields and tuple(int(x) for x in CONTRACT_VERSION.split('.')) >= (1, 1, 0)
