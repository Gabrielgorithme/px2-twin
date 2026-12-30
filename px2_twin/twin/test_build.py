"""TWIN-1: run_build('p2_pick_strbal') reproduces STR-03 and BAL-04, read from their files; the engine is unchanged.

TWIN-1C: p2_pick_strbal is p2_pick on the frozen cam's mass and inertia (CAD-01 export), as STR-03 and BAL-04
solved it; p2_pick itself carries the drawn cam D's mass record (tests at the end of this module).

The reference values are read from docs/strings/build_pick_metrics.json and docs/ballistics/after_shot_pick.json,
never typed here. One uncached build run (about 1 min) serves every test of the module.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from px2_twin.core.schema import TwinResult
from px2_twin.twin import build as B

REPO = Path(__file__).resolve().parents[2]
STR03 = REPO / "docs" / "strings" / "build_pick_metrics.json"
BAL04 = REPO / "docs" / "ballistics" / "after_shot_pick.json"
ENGINE_REF = Path(__file__).with_name("engine_reference.json")

REL_STATIC = 1e-6  # acceptance: STR-03 forces and energy
REL_SHOT = 1e-3  # acceptance: BAL-04 shot runs
STRBAL = "p2_pick_strbal"  # TWIN-1C: the frozen-cam definition that reproduces STR-03 and BAL-04


@pytest.fixture(scope="module")
def res() -> TwinResult:
    return B.run_build(STRBAL, use_cache=False)


def _rel(a: float, b: float) -> float:
    return abs(a - b) / abs(b)


def test_returns_twinresult_for_the_definition(res):
    assert isinstance(res, TwinResult)
    defn = B.load_definition(STRBAL)
    assert "cam_mass_properties" not in defn and res.summary["build"]["shot_mass_overrides"] is None
    assert res.design.limbs_strings.limb_width_mm == 30.0
    assert res.summary["build"]["inputs"]["preset"]["value"] == defn["preset"]["value"]
    assert Path(res.design.latch.profile_spec_file).name == "p2_pick_latch_spec.json"
    assert tuple(res.design.latch.nut_pivot_B) == (-185.9867, 16.0)
    assert set(res.sims) == set(B.TwinEngine().execution_order())


def test_reproduces_str03(res):
    ref = json.loads(STR03.read_text(encoding="utf-8"))["builds"]["pick"]["at_E"]["35"]
    b = res.summary["build"]
    got = {
        "dU_full_J": b["stored_energy_J"],
        "peak_full_nut_kink_N": b["peak_full_nut_kink_N"],
        "latched_on_nut_N": b["latched"]["hook_N"],
        "dU_latched_J": b["latched"]["dU_J"],
        "full_on_hooks_N": b["hooks"]["F_full_N"],
        "rear_stop_on_hooks_N": b["rear_stop_N"],
        "hand_hooks_outer_N": b["hooks"]["hand_peak_N"],
    }
    bad = {k: (v, ref[k], _rel(v, ref[k])) for k, v in got.items() if _rel(v, ref[k]) > REL_STATIC}
    assert not bad, bad
    assert _rel(b["hooks"]["F_rear_stop_N"], ref["rear_stop_on_hooks_N"]) <= REL_STATIC


def test_reproduces_bal04(res):
    ref = json.loads(BAL04.read_text(encoding="utf-8"))
    sd = res.sims["shot_dynamics"]
    assert _rel(sd["E_shot_J"], ref["e_shot_J"]) <= REL_SHOT
    assert sd["ea_N"] == 300e3
    rows = {float(r["bolt_gr"]): r for r in sd["rows"]}
    runs = [r for r in ref["runs"] if r["kind"] == "bal03" and r.get("ea") is None]
    assert sorted(r["gr"] for r in runs) == [0.0, 154.0, 250.0, 400.0]
    bad = []
    for r in runs:
        row = sd["dry_fire"] if r["gr"] == 0.0 else rows[r["gr"]]
        got = {"v": row["v_bolt_mps"], "Tp": row["Tp_peak_N"], "Ts": row["Ts_peak_N"], "axle": row["axle_peak_N"],
               "clamp": row["clamp_peak_N"]}
        want = {"v": r["v"], **r["peaks"]}
        bad += [(r["gr"], k, got[k], want[k]) for k in got if _rel(got[k], want[k]) > REL_SHOT]
    assert not bad, bad


def test_cycle_model_builds(res):
    from px2_twin.core.cycle_adapters import CycleModel

    tl = CycleModel.from_result(res).timeline(include_shapes=False)
    assert tl.samples
    assert tl.preset_name == f"build:{STRBAL}"


def test_disk_cache_round_trip(res, tmp_path, monkeypatch):
    monkeypatch.setattr(B, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(B, "_run_uncached", lambda *a, **k: res)
    first = B.run_build(STRBAL)
    monkeypatch.setattr(B, "_run_uncached", lambda *a, **k: pytest.fail("cache not read"))
    second = B.run_build(STRBAL)
    assert not any(first.cache_hits.values()) and all(second.cache_hits.values())
    assert second.model_dump_json(exclude={"cache_hits"}) == first.model_dump_json(exclude={"cache_hits"})


def test_shot_dynamics_default_unchanged():
    """cam_polylines defaults to None: the engine path is the snapshot's cam, as before TWIN-1."""
    import inspect

    from px2_twin.sims.shot_dynamics.sim import SIM

    assert inspect.signature(SIM.run).parameters["cam_polylines"].default is None


@pytest.mark.parametrize("preset", ["frozen_2026_11_29", "cad_baseline"])
def test_engine_output_byte_identical(preset):
    """TwinEngine().run output (timings and cache flags aside) hashes to the value recorded on the code before
    TWIN-1's edit (engine_reference.json). Skipped, not failed, once a sim's version moves past the recorded one:
    a later deliberate change then owns its own reference."""
    from px2_twin.core.engine import TwinEngine, load_preset

    ref = json.loads(ENGINE_REF.read_text(encoding="utf-8"))
    eng = TwinEngine()
    moved = {n: s.version for n, s in eng.sims.items() if s.version not in ref["sim_versions"].get(n, [])}
    if moved:
        pytest.skip(f"sim versions moved past the TWIN-1 reference: {moved}")
    r = eng.run(load_preset(preset), preset_name=preset)
    d = r.model_dump(mode="json", exclude={"timings_ms", "cache_hits"})
    raw = json.dumps(d, sort_keys=True, separators=(",", ":"))
    assert hashlib.sha256(raw.encode()).hexdigest() == ref["sha256"][preset]


def test_shot_timeline_holds_the_bal04_peaks(res):
    """TWIN-5: on the pick, the shot timeline's samples (launch + after_shot, 250 gr) hold BAL-04's run maxima
    within one 50 us timeline step; the peaks themselves are in the contract's shot point result."""
    from px2_twin.core.cycle_adapters import CycleModel

    ref = json.loads(BAL04.read_text(encoding="utf-8"))
    want = next(r for r in ref["runs"] if r["kind"] == "bal03" and r.get("ea") is None and r["gr"] == 250.0)
    cm = CycleModel.from_result(res, shot="timeline")
    row = cm.shot.row
    assert cm.shot.bolt_gr == 250.0 and _rel(row["Tp_peak_N"], want["peaks"]["Tp"]) <= REL_SHOT
    best: dict[str, tuple[float, float]] = {}
    for seg in cm.segs:
        if seg.meta.phase not in ("launch", "after_shot"):
            continue
        for c in seg.keys:
            s = cm.sample_segment(seg, c)
            f = {x.id: x.value_N for x in s.forces}
            for k, v in (("Tp", s.scalars["Tp_N"].value), ("Ts", s.scalars["Ts_N"].value),
                         ("axle", f["pin_load_left"]), ("clamp", f["tip_on_limb_left"])):
                if v > best.get(k, (-1.0, 0.0))[0]:
                    best[k] = (v, c)
    for k in ("Tp", "Ts", "axle", "clamp"):
        v, t = best[k]
        assert v <= row[f"{k}_peak_N"] + 1e-9  # a sample never exceeds the run maximum over every step
        assert abs(t - row[f"{k}_peak_t_ms"] * 1e-3) <= 50e-6, k
        assert _rel(v, row[f"{k}_peak_N"]) <= 2e-3, (k, v, row[f"{k}_peak_N"])
    pr = next(p for p in cm.timeline(n=11, include_shapes=False).point_results if p.sim == "shot_dynamics")
    assert pr.values["Tp_peak_N"].value == row["Tp_peak_N"] and pr.phase == "after_shot"


TWIN5_TIMELINE_KEYS = ("u_primary_xy", "u_secondary_xy", "primary_tangent_xy_B", "secondary_tangent_xy_B",
                       "limb_sigma_MPa", "limb_strain_pct")


@pytest.mark.parametrize("preset", ["frozen_2026_11_29", "cad_baseline"])
def test_engine_output_identical_but_for_the_twin5_export(preset):
    """shot_dynamics 1.2.0 (TWIN-5) only adds exported fields: with them removed, TwinEngine().run output hashes to
    the TWIN-1 reference (test_engine_output_byte_identical skips on the version move; this keeps its check)."""
    from px2_twin.core.engine import TwinEngine, load_preset

    ref = json.loads(ENGINE_REF.read_text(encoding="utf-8"))
    eng = TwinEngine()
    moved = {n: s.version for n, s in eng.sims.items()
             if n != "shot_dynamics" and s.version not in ref["sim_versions"].get(n, [])}
    if moved or eng.sims["shot_dynamics"].version != "1.2.0":
        pytest.skip(f"sim versions moved past this reference: {moved}")
    r = eng.run(load_preset(preset), preset_name=preset)
    d = r.model_dump(mode="json", exclude={"timings_ms", "cache_hits"})
    sd = d["sims"]["shot_dynamics"]
    assert len(sd.pop("dry_fire_timeline")) > 50
    for t in sd["timeline"]:
        for k in TWIN5_TIMELINE_KEYS:
            assert t.pop(k) is not None
    raw = json.dumps(d, sort_keys=True, separators=(",", ":"))
    assert hashlib.sha256(raw.encode()).hexdigest() == ref["sha256"][preset]


# ---------------------------------------------------------------- TWIN-1C: p2_pick on the drawn cam D's mass record

CAM_REC = REPO / "data" / "cad_exports" / "2026-12-04_TWIN-1C_cam" / "cam_mass_properties.json"
CAD01 = REPO / "data" / "cad_exports" / "2026-11-30_v1" / "mass_properties.json"


@pytest.fixture(scope="module")
def pick() -> TwinResult:
    return B.run_build("p2_pick")


def test_cam_record_left_and_mirror_agree():
    rec = json.loads(CAM_REC.read_text(encoding="utf-8"))["components"]
    lc, mc = rec["A. Cam-1/LeftCam-1"], rec["MirrorA. Cam-3/MirrorLeftCam-1"]
    for c in (lc, mc):
        assert c["material"].startswith("7075-T6") and c["density_g_cm3"] == 2.81
        assert abs(c["mass_g"] - 17.34) < 0.005  # CAD-FIX: 17.34 g with Fillet4 restored
    assert _rel(mc["mass_g"], lc["mass_g"]) < 1e-5
    assert _rel(mc["part_frame"]["I_axle_gmm2"], lc["part_frame"]["I_axle_gmm2"]) < 1e-5
    pf = lc["part_frame"]
    m, (x, y, _), izz = lc["mass_g"], pf["com_mm"], pf["inertia_com_gmm2"][2][2]
    assert abs(izz + m * (x * x + y * y) - pf["I_axle_gmm2"]) < 0.01  # parallel axis to the axle bore axis


def test_cad01_export_untouched():
    """The record is new: the CAD-01 cam entry (frozen 6061 cam) is the one p2_pick_strbal and the engine read."""
    c = json.loads(CAD01.read_text(encoding="utf-8"))["components"]["A. Cam-1/LeftCam-1"]
    assert c["mass_g"] == 19.167941 and c["material"] == "6061-T6 (SS)"
    from px2_twin.sims.shot_energy.masses import latest_cad_export

    assert latest_cad_export().name == "2026-11-30_v1"  # the record is not a mass_properties.json pack


# TWIN-MESH (12-14): p2_pick and p2_sized read FE-1212's 12-13 cam (accepted into the twin); CAM_REC stays TWIN-1C's
CAM_REC_1213 = REPO / "data" / "cad_exports" / "2026-12-14_TWIN-MESH_cam" / "cam_mass_properties.json"


def test_pick_uses_the_drawn_cam(pick):
    assert B.load_definition("p2_pick")["cam_mass_properties"]["file"] == CAM_REC_1213.relative_to(REPO).as_posix()
    rec = json.loads(CAM_REC_1213.read_text(encoding="utf-8"))["components"]["A. Cam-1/LeftCam-1"]
    assert abs(rec["mass_g"] - 17.5355) < 0.0005  # FE-1212's 12-13 cam (7075-T6, 2.81 g/cm3)
    ov = pick.summary["build"]["shot_mass_overrides"]
    assert ov["cam_mass"]["value"] == rec["mass_g"]
    assert ov["cam_I_axle"]["value"] == rec["part_frame"]["I_axle_gmm2"]
    assert ov["cam_com_local"]["value"] == rec["part_frame"]["com_mm"][:2]
    assert all(v["provenance"] == "assumed" for v in ov.values())
    # the rest of A. Cam is the CAD-01 export's: total = 63.060808 - 19.167941 + cam D
    assert abs(ov["tip_assembly_total"]["value"] - (63.060808 - 19.167941 + rec["mass_g"])) < 1e-6


def test_pick_differs_from_strbal_only_in_the_shot(pick, res):
    """The cam's mass enters the shot only: every other sim's output and the STR-03 statics are identical."""
    for n in pick.sims:
        if n != "shot_dynamics":
            assert json.dumps(pick.sims[n], sort_keys=True, default=str) == json.dumps(res.sims[n], sort_keys=True, default=str), n
    sp, ss = pick.sims["shot_dynamics"], res.sims["shot_dynamics"]
    assert sp["E_shot_J"] == ss["E_shot_J"]
    assert sp["dry_fire"]["v_bolt_mps"] != ss["dry_fire"]["v_bolt_mps"]
    for k in ("stored_energy_J", "peak_full_nut_kink_N", "latched", "hooks", "rear_stop_N"):
        assert pick.summary["build"][k] == res.summary["build"][k], k


@pytest.mark.cad_pin
def test_sized_uses_the_as_built_tip_assembly():
    """E37-SWITCH: p2_sized's shot takes the tip assembly read in the CAD (60.89 g per side since CAD-RESYNC-BOW, 75.71 g in CAD-RESYNC-LAST,
    73.08 g in BOW-CAD's read of 12-14) through tip_assembly_mass, and its own cam's record; p2_pick (the comparison row) keeps the CAD-01 rest + cam."""
    from px2_twin.core.cad_import import load_snapshot

    read = json.loads((REPO / "data" / "cad_sync" / "records" / "2026-12-29_resyncbow.json").read_text(encoding="utf-8"))["parts"]
    as_built = round(sum(p["mass_g"] * sum(i["name"].startswith("A. Cam-1/") for i in p["instances"]) for p in read.values()), 2)
    out = {}
    for name in ("p2_sized", "p2_pick"):
        defn = B.load_definition(name)
        design = B.build_design(defn)
        out[name] = B.cam_mass_overrides(defn, design, load_snapshot(B._v(defn, "cad_snapshot")))
    assert B.load_definition("p2_sized")["tip_assembly_mass"]["value"] == as_built == 60.89
    assert out["p2_sized"]["tip_assembly_total"]["value"] == as_built
    assert out["p2_sized"]["tip_assembly_total"]["provenance"] == "assumed"
    assert out["p2_sized"]["cam_mass"]["value"] == pytest.approx(read["LeftCam"]["mass_g"], abs=5e-4)
    assert out["p2_sized"]["cam_I_axle"]["value"] > out["p2_pick"]["cam_I_axle"]["value"]  # the stronger cam is heavier
    rec = json.loads(CAM_REC_1213.read_text(encoding="utf-8"))["components"]["A. Cam-1/LeftCam-1"]
    assert abs(out["p2_pick"]["tip_assembly_total"]["value"] - (63.060808 - 19.167941 + rec["mass_g"])) < 1e-6


def test_sized_runs_the_190_gr_design_bolt_and_keeps_154_as_regression():
    """BOLT-190 (Gabriel 12-17): p2_sized runs 190 / 250 / 400 gr and keeps 154 gr as a regression row; the comparison
    builds keep BAL-04's set; the 11 J floor row is judged on 190 / 250 / 400 when a build runs them, never on 154."""
    from types import SimpleNamespace

    from px2_twin.core.targets import GABRIEL_BOLTS_GR, LEGACY_BOLTS_GR, floor_bolts

    assert B._v(B.load_definition("p2_sized"), "bolts_gr") == [154.0, 190.0, 250.0, 400.0]
    for name in ("p2_pick", "p2_pick_strbal"):
        assert B._v(B.load_definition(name), "bolts_gr") == [154.0, 250.0, 400.0], name
    row = lambda g: SimpleNamespace(bolt_gr=g, KE_bolt_J=1.0)
    assert GABRIEL_BOLTS_GR == (190.0, 250.0, 400.0)
    assert floor_bolts([row(g) for g in (154.0, 190.0, 250.0, 400.0)]) == GABRIEL_BOLTS_GR
    assert floor_bolts([row(g) for g in (154.0, 250.0, 400.0)]) == LEGACY_BOLTS_GR


def _bolt190_run() -> dict:
    return json.loads((REPO / "docs" / "bolt" / "bolt_190" / "twin_runs.json").read_text(encoding="utf-8"))


def test_bolt190_cam_h1_root_factor_recorded():
    """BOLT-190: the recorded re-run (docs/bolt/bolt_190/twin_runs.json, twin p2_sized at E37 with the as-built tip)
    gives E37-SWITCH's 154 gr shot exactly, and the cam H1 root fatigue factor computed as E37-SWITCH F1 (352.9 MPa x
    Ts / 1404.6 N against 338 MPa at 25 000 cycles, ALLOWABLE-7075) is the recorded one. OLD SHAPE: FE-1212's trial 13,
    before the 12-20 floor-end re-shape. It fails (0.958 at 190 gr) and is pinned as a fail; the >= 1.0 check is on the
    cam in the CAD, test_bolt190_cad_cam_fatigue_factor. Reads the files; no build."""
    run = _bolt190_run()
    e37 = json.loads((REPO / "docs" / "e37_switch" / "twin_runs.json").read_text(encoding="utf-8"))["cases"]
    assert run["shots"]["154"]["Ts_peak_N"] == e37["E37_tip73.08"]["shots"]["154"]["Ts_peak_N"]
    ts35 = e37["E35_tipbase"]["shots"]["154"]["Ts_peak_N"]
    rows = json.loads((REPO / "docs" / "bolt" / "bolt_190" / "rows.json").read_text(encoding="utf-8"))
    allowed = rows["cam_h1"]["allowed_MPa"]
    factor = allowed / (352.9 * run["shots"]["190"]["Ts_peak_N"] / ts35)
    assert abs(factor - 0.958) < 1e-3, factor
    assert abs(factor - rows["cam_h1"]["by_bolt"]["190"]["factor"]) < 1e-3
    assert abs(allowed / (352.9 * run["shots"]["154"]["Ts_peak_N"] / ts35) - 0.846) < 1e-3


def test_bolt190_cad_cam_fatigue_factor():
    """ALLOWABLE-7075, CAM-FACTOR-TEST (12-30): the cam in Gabriel's CAD (saved 12-28, with his dot) keeps a 190 gr fatigue factor >= 1.3
    (lock, rule 26), at each of two mesh densities, at both of its worst spots: the plate at the cable groove's foot (follows the cable) and
    the string post's neck (follows the string, whose peak falls at another instant).

    The FE cam is tied to the CAD by hash: derived.json's LeftCam = the 12-29 export record's = the file whose STEP the FE solved. Every
    current row of derived.json (the p2_sized mesh set among them) was read from this cam. Another cam turns this red until its own FE is
    in; re-solve it then, do not re-pin the hash. Runs in every merge that changes derived.json (conftest.py, cad_pin)."""
    from px2_twin.core.allowables import FATIGUE_7075_25K_MPA
    from tools.fe.twin import mesh_set_info

    load = lambda *q: json.loads(REPO.joinpath(*q).read_text(encoding="utf-8"))
    export = load("docs", "cad", "CAD-RESYNC-BOW", "sw_export.json")["LeftCam"]
    fe = load("docs", "fe", "bow_fields", "fe.json")
    current = {r["derived"]: s["sha256"] for r in load("data", "cad_sync", "derived.json")["rows"]
               for s in r["sources"]
               if s["cad"] == "Components/LeftCam.SLDPRT" and not r.get("pinned") and not r.get("superseded_by")}
    assert f"data/meshes/{mesh_set_info()['id']}" in current
    assert set(current.values()) == {export["sha256"]}, current
    step = REPO / "docs" / "cad" / "CAD-RESYNC-BOW" / "steps" / "LeftCam.step"
    assert hashlib.sha256(step.read_bytes()).hexdigest() == export["step_sha256"]

    set_ = load("docs", "ballistics", "cord", "loads.json")["set"]
    shot = load("docs", "dryfire", "swing", "shot", "load.json")["design"]["shot_string_N"]
    now = {"Ts_N": max(set_["Ts"], _bolt190_run()["shots"]["190"]["Ts_peak_N"]),  # the highest of the recorded 190 gr loads
           "Tp_N": max(set_["Tp"], shot)}  # nine 190 gr shots in ten, the second swing counted (SHOT-SWING)
    u = {}
    for case, by in (("shot", "Ts_N"), ("neck", "Tp_N")):  # two densities, balls of h 0.10 / 0.05 mm on the hot spots; linear in the load
        for q in ("mid", "fine"):
            v = fe[f"dot_{case}_{q}"]
            assert v["step_sha256"] == export["step_sha256"], (case, q)
            u[case, q] = max(p["vm_MPa"] for p in v["peaks"]) * now[by] / v[by] / FATIGUE_7075_25K_MPA
            assert 1.0 / u[case, q] >= 1.3, (case, q, 1.0 / u[case, q])
    # u of each spot, the higher density counted: plate 0.547 at 1520 N (0.546 on the cam before the dot), post 0.682 at 940 N (margin 1.47)
    assert abs(max(u["shot", "mid"], u["shot", "fine"]) - 0.547) < 1e-3
    assert abs(max(u["neck", "mid"], u["neck", "fine"]) - 0.682) < 1e-3


def test_cached_build_names_this_checkouts_latch_spec(tmp_path, monkeypatch):
    """CAD-RESYNC-NEXT 12-22: a build cached by another worktree carried that worktree's latch spec path, and the trigger
    pack was baked on its old shape. A cache hit points at this checkout's file, whatever path is stored."""
    res = B.run_build("p2_pick").model_copy(deep=True)
    res.design.latch.profile_spec_file = r"C:\elsewhere\merge\data\twin\builds\p2_pick_latch_spec.json"
    monkeypatch.setattr(B, "CACHE_DIR", tmp_path)
    defn = B.load_definition("p2_pick")
    path = B.cache_path("p2_pick", B.cache_key("p2_pick", defn, B.TwinEngine()))
    assert path.parent == tmp_path
    path.write_text(res.model_dump_json(), encoding="utf-8", newline="\n")
    again = B.run_build("p2_pick")
    assert all(again.cache_hits.values())
    assert Path(again.design.latch.profile_spec_file) == B._spec_path(defn)
