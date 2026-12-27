"""CAD-STALE: the manifest of derived geometry files, the read-only stale command and the committed pending refusal.

Everything here runs on temporary CAD folders and manifests: no SolidWorks, Gabriel's CAD is never read or written
(except the read-only coverage check of the real manifest's shape, which does not hash anything)."""
from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from px2_twin import cad_stale as S  # noqa: E402
from tools import cad_sync as C  # noqa: E402


@pytest.fixture(autouse=True)
def _no_frozen_parts(monkeypatch):
    """The temporary CAD folders have no NutV2: the frozen-file check is tested on its own (test_frozen_cad_...)."""
    monkeypatch.setattr(S, "FROZEN_CAD", {})


def _cad(tmp_path: Path) -> Path:
    cad = tmp_path / "PX2"
    (cad / "Components").mkdir(parents=True)
    (cad / "Components" / "TriggerLeft.SLDPRT").write_bytes(b"trigger v1")
    (cad / "Components" / "Sear.SLDPRT").write_bytes(b"sear v1")
    return cad


def _manifest(tmp_path: Path, cad: Path, extra=()) -> Path:
    def h(rel):
        return hashlib.sha256((cad / rel).read_bytes()).hexdigest()
    rows = [dict(derived="docs/x/trig_faces.json", what="trigger outline", task="T1", read_on="2026-12-19T10:00",
                 readers=["docs/trigger_hw/hw_geom.py"],
                 sources=[dict(cad="Components/TriggerLeft.SLDPRT", sha256=h("Components/TriggerLeft.SLDPRT"))]),
            dict(derived="docs/x/sear.json", what="sear", task="T2", read_on="2026-12-19T10:00", readers=[],
                 sources=[dict(cad="Components/Sear.SLDPRT", sha256=h("Components/Sear.SLDPRT"))])] + list(extra)
    m = tmp_path / "derived.json"
    m.write_text(json.dumps({"rows": rows}), encoding="utf-8")
    return m


def test_unchanged_cad_lists_nothing_and_exits_0(tmp_path, capsys):
    cad = _cad(tmp_path)
    m = _manifest(tmp_path, cad)
    rep = S.stale_report(cad, m, tmp_path / "pending")
    assert rep["ok"] and rep["stale"] == [] and len(rep["current"]) == 2
    assert S.main(["--cad", str(cad), "--manifest", str(m), "--pending", str(tmp_path / "pending")]) == 0
    assert "No live derived file is behind its CAD" in capsys.readouterr().out


def test_changed_cad_file_shows_up_with_its_reader_and_exits_1(tmp_path, capsys):
    cad = _cad(tmp_path)
    m = _manifest(tmp_path, cad)
    (cad / "Components" / "TriggerLeft.SLDPRT").write_bytes(b"trigger v2: pocket re-cut")
    rep = S.stale_report(cad, m, tmp_path / "pending")
    assert [r["derived"] for r in rep["stale"]] == ["docs/x/trig_faces.json"]
    assert rep["stale"][0]["behind"][0]["state"] == "changed"
    assert rep["current"] == ["docs/x/sear.json"]
    assert S.main(["--cad", str(cad), "--manifest", str(m), "--pending", str(tmp_path / "pending")]) == 1
    out = capsys.readouterr().out
    assert "docs/x/trig_faces.json" in out and "hw_geom.py" in out and "changed" in out
    assert S.main(["--json", "--cad", str(cad), "--manifest", str(m), "--pending", str(tmp_path / "pending")]) == 1
    js = json.loads(capsys.readouterr().out)
    assert js["stale"][0]["derived"] == "docs/x/trig_faces.json" and js["ok"] is False


def test_unknown_or_missing_source_is_stale_pinned_and_superseded_do_not_count(tmp_path):
    cad = _cad(tmp_path)
    extra = [dict(derived="old.json", task="T0", sources=[dict(cad="Components/Sear.SLDPRT", sha256="unknown",
                                                               why="no hash kept")]),
             dict(derived="gone.json", task="T0", sources=[dict(cad="Components/Gone.SLDPRT", sha256="ab")]),
             dict(derived="frozen.json", task="T0", pinned="frozen file",
                  sources=[dict(cad="Components/Sear.SLDPRT", sha256="unknown")]),
             dict(derived="trigL_old.json", task="T0", superseded_by="docs/x/trig_faces.json",
                  sources=[dict(cad="Components/TriggerLeft.SLDPRT", sha256="unknown")])]
    rep = S.stale_report(cad, _manifest(tmp_path, cad, extra), tmp_path / "pending")
    st = {r["derived"]: r["behind"][0]["state"] for r in rep["stale"]}
    assert st == {"old.json": "unknown", "gone.json": "missing"}
    assert [r["derived"] for r in rep["pinned"]] == ["frozen.json"]
    assert [r["derived"] for r in rep["superseded"]] == ["trigL_old.json"]


def test_missing_cad_folder_is_a_clear_message_not_a_traceback(tmp_path, capsys):
    m = tmp_path / "derived.json"
    m.write_text(json.dumps({"rows": []}), encoding="utf-8")
    rc = S.main(["--cad", str(tmp_path / "nowhere"), "--manifest", str(m)])
    err = capsys.readouterr().err
    assert rc == 2 and "CAD folder not found" in err and "PX2_ONEDRIVE" in err and "Traceback" not in err


def test_require_current_refuses_a_stale_file_unless_told(tmp_path, monkeypatch):
    cad = _cad(tmp_path)
    m = _manifest(tmp_path, cad)
    monkeypatch.delenv(S.ENV_ALLOW, raising=False)
    assert S.require_current("docs/x/trig_faces.json", cad=cad, manifest=m)["state"] == "current"
    (cad / "Components" / "TriggerLeft.SLDPRT").write_bytes(b"trigger v2")
    with pytest.raises(S.StaleGeometry) as e:
        S.require_current("docs/x/trig_faces.json", cad=cad, manifest=m)
    assert "PX2_ALLOW_STALE_GEOM=1" in str(e.value) and "allow_stale=True" in str(e.value)
    assert "TriggerLeft.SLDPRT changed" in str(e.value)
    assert S.require_current("docs/x/trig_faces.json", allow_stale=True, cad=cad, manifest=m)["state"] == "stale"
    monkeypatch.setenv(S.ENV_ALLOW, "1")
    assert S.require_current("docs/x/trig_faces.json", cad=cad, manifest=m)["state"] == "stale"
    monkeypatch.delenv(S.ENV_ALLOW)
    with pytest.raises(S.StaleGeometry, match="not in data/cad_sync/derived.json"):
        S.require_current("docs/x/unlisted.json", cad=cad, manifest=m)


def test_require_current_without_a_cad_folder(tmp_path, monkeypatch):
    cad = _cad(tmp_path)
    extra = [dict(derived="old.json", task="T0", sources=[dict(cad="Components/Sear.SLDPRT", sha256="unknown")])]
    m = _manifest(tmp_path, cad, extra)
    monkeypatch.delenv(S.ENV_ALLOW, raising=False)
    nowhere = tmp_path / "nowhere"
    assert S.require_current("docs/x/sear.json", cad=nowhere, manifest=m)["state"] == "unchecked"
    with pytest.raises(S.StaleGeometry):
        S.require_current("old.json", cad=nowhere, manifest=m)


# ----------------------------------------------------------------------------------------- the real manifest
def test_real_manifest_rows_are_complete_and_cover_hw_geom():
    man = S.load_manifest()
    rows = {r["derived"]: r for r in man["rows"]}
    for r in man["rows"]:
        path = r["derived"].split("#")[0]
        assert (REPO / path).exists(), path
        assert r.get("task") and r.get("read_on") and r.get("sources"), r["derived"]
        for s in r["sources"]:
            assert s["cad"] and not s["cad"].startswith(("C:", "/")), (r["derived"], s)
            assert s["sha256"] == "unknown" and s.get("why") or len(s["sha256"]) == 64, (r["derived"], s)
    # the files hw_geom loads, the report's five stale sources and the CAD-STALE re-extractions
    import importlib.util
    spec = importlib.util.spec_from_file_location("hw_geom_t", REPO / "docs" / "trigger_hw" / "hw_geom.py")
    src = (REPO / "docs" / "trigger_hw" / "hw_geom.py").read_text(encoding="utf-8")
    for rel in ("docs/cad/CAD-STALE/trigL_faces_2026-12-19.json", "docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-19.json",
                "docs/cad/CAD-STALE/sear_rest_2026-12-19.json"):
        assert rel in src and rel in rows and rows[rel]["task"] == "CAD-STALE"
        assert all(len(s["sha256"]) == 64 for s in rows[rel]["sources"])
    for rel in ("docs/cad/CAD-D3/trigL_faces_after.json", "data/cad_snapshots/2026-11-30_trigger_zone_envelope.json",
                "data/cad_sync/reference.json", "data/meshes/px2_2026-12-14", "data/meshes/px2_2026-12-17",
                "data/meshes/px2_2026-12-20"):
        assert rel in rows, rel
    assert any(r.get("derived_part") == "docs/trigger_fix/trigfix_spec.json" for r in man["rows"])
    assert spec is not None


# ---------------------------------------------------------------------------------------- pending refusals
def _part(mass):
    return dict(file="Components/Tensioner.SLDPRT", config="Default", material="7075-T6 (SN)", mass_g=mass,
                volume_mm3=mass / 2.81e-3, com_mm=[32.5, -5.4, 0.0], box_mm=[[-3.2, -10.1, -47.49], [64.96, 0.0, 47.49]],
                cylinders=[[3.05, 57.5, 0.0, -38.4, 0.0, 1.0, 0.0]],
                instances=[dict(name="A. Handles-1/Tensioner-1", transform=[1, 0, 0, 0, 1, 0, 0, 0, 1, -247.5, 0, 23])])


def test_refusal_is_committed_as_an_open_pending_list_and_listed(tmp_path):
    reg = C.load_registry()
    ref = {"parts": {"Tensioner": dict(_part(44.25), source="x")}}
    rec = {"date": "2026-12-19", "tag": "t", "parts": {"Tensioner": _part(46.10)}}
    g = C.guard(rec["parts"], ref, reg)
    assert g["verdict"] == "REFUSE"
    src = tmp_path / "records" / "2026-12-19_t.json"
    src.parent.mkdir()
    src.write_text(json.dumps(rec), encoding="utf-8")
    pend = tmp_path / "pending"
    lst_path = C.park_refusal(rec, g, "SEAR-CAD", src=src, pending_dir=pend)
    assert not src.exists() and (pend / "2026-12-19_t.json").exists()
    lst = json.loads(lst_path.read_text(encoding="utf-8"))
    assert lst["status"] == "open" and lst["task"] == "SEAR-CAD" and lst["refused"] == ["Tensioner"]
    assert any("46.100 g" in f for f in lst["findings"]) and "accept" in lst["clear_by"][0]
    cad = _cad(tmp_path)
    rep = S.stale_report(cad, _manifest(tmp_path, cad), pend)
    assert rep["ok"] is False and rep["pending_refusals"][0]["refused"] == ["Tensioner"]
    # closing: refused while the guard still refuses; closed once the reference holds the new values
    refp = tmp_path / "reference.json"
    refp.write_text(json.dumps(ref), encoding="utf-8")
    lst["record"] = str(pend / "2026-12-19_t.json")
    lst_path.write_text(json.dumps(lst), encoding="utf-8")
    ok, still = C.close_pending(lst_path, "CAD-RESYNC", reference=refp)
    assert not ok and still == ["Tensioner"]
    ref2 = copy.deepcopy(ref)
    ref2["parts"]["Tensioner"] = dict(_part(46.10), source="accepted")
    refp.write_text(json.dumps(ref2), encoding="utf-8")
    ok, still = C.close_pending(lst_path, "CAD-RESYNC", reference=refp)
    assert ok and json.loads(lst_path.read_text(encoding="utf-8"))["status"] == "closed"
    assert S.open_pending(pend) == []


# ---------------------------------------------------------------- governing checks and the merge check (audit 12-21)
def _gov_extra(state="unknown", pinned=True):
    src = dict(cad="Components/TriggerLeft.SLDPRT", sha256="unknown" if state == "unknown" else "0" * 64)
    row = dict(derived="data/cad_snapshots/old_asbuilt.json", task="T0", read_on="2026-12-01T00:00",
               readers=["px2_twin/sims/latch_contact"], governing=["px2_twin/sims/latch_contact (trigger/sear sims)"],
               sources=[src])
    if pinned:
        row["pinned"] = "dated reference"
    return [row]


def test_governing_row_with_unknown_source_fails_even_when_pinned(tmp_path, capsys):
    cad = _cad(tmp_path)
    m = _manifest(tmp_path, cad, _gov_extra())
    rep = S.stale_report(cad, m, tmp_path / "pending")
    assert rep["stale"] == [] and [r["derived"] for r in rep["governing_stale"]] == ["data/cad_snapshots/old_asbuilt.json"]
    assert rep["ok"] is False
    assert S.main(["--cad", str(cad), "--manifest", str(m), "--pending", str(tmp_path / "pending")]) == 1
    assert "GOVERNING" in capsys.readouterr().out
    # the same pinned row without a governing reader keeps today's behaviour: listed apart, exit 0
    row = _gov_extra()[0]
    row.pop("governing")
    m2 = _manifest(tmp_path, cad, [row])
    assert S.stale_report(cad, m2, tmp_path / "pending")["ok"] is True


def test_require_current_governing_ignores_overrides(tmp_path, monkeypatch):
    cad = _cad(tmp_path)
    m = _manifest(tmp_path, cad, _gov_extra())
    monkeypatch.setenv(S.ENV_ALLOW, "1")
    assert S.require_current("data/cad_snapshots/old_asbuilt.json", cad=cad, manifest=m)["state"] == "stale"
    with pytest.raises(S.StaleGeometry):
        S.require_current("data/cad_snapshots/old_asbuilt.json", allow_stale=True, cad=cad, manifest=m, governing=True)
    with pytest.raises(S.StaleGeometry):
        S.require_current("not/listed.json", allow_stale=True, cad=cad, manifest=m, governing=True)
    assert S.require_current("docs/x/trig_faces.json", cad=cad, manifest=m, governing=True)["state"] == "current"


def test_merge_problems_scoped_to_the_branch(tmp_path):
    cad = _cad(tmp_path)
    m = _manifest(tmp_path, cad, _gov_extra())
    pend = tmp_path / "pending"
    assert S.merge_problems(["px2_twin/viewer/app.js", "docs/x/sear.json"], cad, m, pend) == []
    probs = S.merge_problems(["px2_twin/sims/latch_contact/sim.py"], cad, m, pend)
    assert len(probs) == 1 and "governing check" in probs[0] and "unknown" in probs[0]
    (cad / "Components" / "Sear.SLDPRT").write_bytes(b"sear v2")
    probs = S.merge_problems(["docs/x/sear.json"], cad, m, pend)
    assert len(probs) == 1 and "re-extract" in probs[0]
    # an unrelated stale row never blocks another branch
    assert S.merge_problems(["px2_twin/viewer/app.js"], cad, m, pend) == []


def test_merge_problems_open_refusal_for_a_touched_part(tmp_path):
    cad = _cad(tmp_path)
    m = _manifest(tmp_path, cad)
    pend = tmp_path / "pending"
    pend.mkdir()
    (pend / "2026-12-21_T.pending.json").write_text(json.dumps({"status": "open", "refused": ["Sear"], "task": "T"}),
                                                    encoding="utf-8")
    probs = S.merge_problems(["docs/x/sear.json"], cad, m, pend)
    assert len(probs) == 1 and "refusal" in probs[0]
    assert S.merge_problems(["docs/x/trig_faces.json"], cad, m, pend) == []


def test_frozen_cad_file_changed_is_red(tmp_path, monkeypatch, capsys):
    cad = _cad(tmp_path)
    m = _manifest(tmp_path, cad)
    want = hashlib.sha256(b"sear v1").hexdigest()
    monkeypatch.setattr(S, "FROZEN_CAD", {"Components/Sear.SLDPRT": want})
    assert S.stale_report(cad, m, tmp_path / "pending")["ok"] is True
    (cad / "Components" / "Sear.SLDPRT").write_bytes(b"sear v2")
    rep = S.stale_report(cad, m, tmp_path / "pending")
    assert rep["ok"] is False and rep["frozen_changed"][0]["state"] == "changed"
    assert S.main(["--cad", str(cad), "--manifest", str(m), "--pending", str(tmp_path / "pending")]) == 1
    assert "FROZEN FILE CHANGED" in capsys.readouterr().out


def test_real_manifest_governing_rows_name_existing_readers():
    man = S.load_manifest()
    gov = [r for r in man["rows"] if r.get("governing")]
    assert gov, "the latch_contact rows carry governing flags (audit 12-21)"
    for r in gov:
        for g in r["governing"]:
            assert (REPO / S._reader_path(g)).exists(), g


def test_a_typed_effort_row_is_listed_when_its_part_changes(tmp_path):
    """CAD-RESYNC-LAST: an Effort row typed from a study names the part file it was solved on; a later save of that part, or a
    row that names no part, is listed and fails the check."""
    cad = _cad(tmp_path)
    m, eff = _manifest(tmp_path, cad), tmp_path / "effort"
    eff.mkdir()
    rel = "Components/Sear.SLDPRT"
    src = dict(cad=rel, sha256=hashlib.sha256((cad / rel).read_bytes()).hexdigest())
    row = lambda i, **k: dict(id=i, derive={"kind": "json"}, cad_products=["Sear"], **k)  # noqa: E731
    (eff / "rows.json").write_text(json.dumps({"rows": [row("a"), row("old", active=False)]}), encoding="utf-8")
    (eff / "rows_hand.json").write_text(json.dumps({"rows": []}), encoding="utf-8")
    geom = {"rows": {"a": {"basis": "solved on it", "parts": [src]}, "old": {"basis": "x", "parts": [dict(src, sha256="0" * 64)]}}}
    (eff / "geometry.json").write_text(json.dumps(geom), encoding="utf-8")
    rep = lambda: S.stale_report(cad, m, tmp_path / "none", effort=eff)  # noqa: E731
    r = rep()
    assert r["effort_stale"] == [] and r["ok"]
    (cad / rel).write_bytes(b"sear v2")
    (e,) = rep()["effort_stale"]
    assert e["row"] == "a" and e["behind"][0]["cad"] == rel
    assert not S.for_parts(rep(), ["Sear"])["ok"]
    (cad / rel).write_bytes(b"sear v1")
    (eff / "geometry.json").write_text(json.dumps({"rows": {}}), encoding="utf-8")
    r = rep()
    assert [x["row"] for x in r["effort_stale"]] == ["a"] and not r["ok"]


def test_the_real_effort_rows_all_name_a_part_file():
    geom = json.loads((S.EFFORT / "geometry.json").read_text(encoding="utf-8"))["rows"]
    for f in ("rows.json", "rows_hand.json"):
        for r in json.loads((S.EFFORT / f).read_text(encoding="utf-8"))["rows"]:
            assert not r.get("active", True) or r["derive"]["kind"] == "identity" or r["id"] in geom, r["id"]


def test_merge_problems_waits_for_a_queued_task_at_one_exact_hash(tmp_path):
    """Temporary exemption (coordinator 12-28; CAD-RESYNC-HANDLE removes its rows): named task, listed files, exact hash."""
    cad = _cad(tmp_path)
    m, pend, sear = _manifest(tmp_path, cad), tmp_path / "pending", cad / "Components" / "Sear.SLDPRT"
    sear.write_bytes(b"sear v2")

    def exempt(**w):
        man = json.loads(m.read_text(encoding="utf-8"))
        next(r for r in man["rows"] if r["derived"] == "docs/x/sear.json")["waits_for"] = w
        m.write_text(json.dumps(man), encoding="utf-8")
        return S.merge_problems(["docs/x/sear.json"], cad, m, pend)

    now = {"Components/Sear.SLDPRT": S.sha256(sear)}
    assert exempt(task="T", cad=now) == []
    assert "docs/x/sear.json" in [r["derived"] for r in S.stale_report(cad, m, pend)["stale"]]     # still reported
    assert len(exempt(cad=now)) == 1 and len(exempt(task="T", cad={})) == 1
    assert exempt(task="T", cad=now) == []
    sear.write_bytes(b"sear v3")                                        # any later save blocks again
    assert len(S.merge_problems(["docs/x/sear.json"], cad, m, pend)) == 1
