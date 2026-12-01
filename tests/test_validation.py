"""CORE-05: validation registry (data/validation.json) and the aggregation gate.

The mechanism is tested on a throw-away copy of a tiny repository layout (tmp_path), so each test can
change code or CAD and see the flag drop; the real registry is checked for integrity against git.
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


@pytest.fixture()
def repo(tmp_path: Path):
    """Two sims, A upstream of B; A reads a CAD export directly. Registry written as if both were audited."""
    root = tmp_path
    for name, files in {
        "sim_a": {"__init__.py": "", "sim.py": "X = 1\n", "table.json": '{"k": 1}\n', "test_sim.py": "def test(): pass\n"},
        "sim_b": {"__init__.py": "", "sim.py": "Y = 2\n"},
    }.items():
        d = root / V.SIMS_REL / name
        d.mkdir(parents=True)
        for fn, txt in files.items():
            (d / fn).write_text(txt, encoding="utf-8", newline="\n")
    (root / V.SIMS_REL / "sim_a" / "__pycache__").mkdir()
    (root / V.SIMS_REL / "sim_a" / "__pycache__" / "sim.cpython-312.pyc").write_bytes(b"\x00")
    snaps = root / "data" / "cad_snapshots"
    snaps.mkdir(parents=True)
    shutil.copyfile(REAL_SNAP, snaps / REAL_SNAP.name)
    exp = root / "data" / "cad_exports" / "2026-11-30_v1"
    exp.mkdir(parents=True)
    (exp / "mass_properties.json").write_text("{}\n", encoding="utf-8")
    pats = {"sim_a": ["data/cad_exports/*/mass_properties.json"], "sim_b": []}

    reg = {"schema": V.REGISTRY_SCHEMA, "sims": {}}
    for name in ("sim_a", "sim_b"):
        reg["sims"][name] = {
            "audits": [{"task": f"T-{name}", "audit_report": None, "commit": "0" * 40, "merged_as": None}],
            "cad_snapshot": {"id": "2026-11-29_baseline", "sha256": V.sha256_bytes(REAL_SNAP.read_bytes())},
            "cad_inputs": {"patterns": pats[name], "files": V.cad_input_files(name, root, pats[name])},
            "files": {p: {"sha256": s, "task": f"T-{name}"} for p, s in V.package_files(name, root).items()},
        }
    return root, reg


DAG = {"sim_a": [], "sim_b": ["sim_a"]}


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


@pytest.mark.parametrize("change", ["edit", "add", "remove", "edit_test", "edit_data"])
def test_code_change_since_audit_shows_not_current(repo, change):
    root, reg = repo
    d = root / V.SIMS_REL / "sim_a"
    if change == "edit":
        (d / "sim.py").write_text("X = 1.0000001\n", encoding="utf-8")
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


def test_unaudited_and_uncovered(repo):
    root, reg = repo
    rep = _ev(root, {"schema": V.REGISTRY_SCHEMA, "sims": {}})
    assert {sv.status for sv in rep.sims.values()} == {"unaudited"} and not rep.gate.open
    path = "px2_twin/sims/sim_b/sim.py"
    reg["sims"]["sim_b"]["files"][path] = {"sha256": None, "task": None}
    rep = _ev(root, reg)
    assert rep.sims["sim_b"].reasons == [f"code: {path} not covered by any passed audit"]
    assert not rep.sims["sim_b"].whole_package_one_audit


def test_registry_schema_mismatch_raises(tmp_path):
    p = tmp_path / "v.json"
    p.write_text(json.dumps({"schema": 99, "sims": {}}), encoding="utf-8")
    with pytest.raises(ValueError):
        V.load_registry(p)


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
    """Every recorded file hash is the blob at the audited commit of the task it names (no hand edits)."""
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
            latest = rec["audits"][0]["commit"]
            assert V.sha256_bytes(_git("show", f"{latest}:data/cad_snapshots/{snap['id']}.json")) == snap["sha256"]


@pytest.mark.skipif(not _have_git(), reason="needs the git history")
def test_record_attributes_files_to_the_audited_commit(tmp_path):
    """record() on a real merged audit (STR-11, draw_force): files whose bytes equal the audited
    commit's take that task; a file edited after the audit would not (checked on a copy)."""
    state = json.loads((PROJECT_DIR / "ops" / "state" / "STR-11.json").read_text(encoding="utf-8"))
    p = tmp_path / "v.json"
    p.write_text(json.dumps({"schema": V.REGISTRY_SCHEMA, "sims": {}}), encoding="utf-8")
    reg = V.record("STR-11", state["commit"], sims=["draw_force"], path=p)
    rec = reg["sims"]["draw_force"]
    at = V._files_at(PROJECT_DIR, state["commit"], "px2_twin/sims/draw_force")
    now = V.package_files("draw_force")
    for path, f in rec["files"].items():
        assert (f["task"] == "STR-11") == (at.get(path) == now[path]), path
    assert rec["audits"][0]["audit_report"] == "ops/audits/STR-11.1.md"
    with pytest.raises(ValueError):
        V.record("CORE-05", state["commit"], sims=["draw_force"], path=p)  # no PASS report: refused


# ---------------------------------------------------------------- engine and API


def test_engine_exposes_the_flags():
    from px2_twin.core.engine import TwinEngine

    eng = TwinEngine()
    rep = eng.validation(cad=load_snapshot())
    assert list(rep.sims) == eng.execution_order()
    assert rep.gate.open == all(sv.chain_current for sv in rep.sims.values())
    rep_t = eng.validation(cad=load_snapshot(), targets=["draw_force"])
    assert list(rep_t.sims) == ["draw_force"]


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
    assert "validation" in CycleTimeline.model_fields and CONTRACT_VERSION == "1.1.0"
