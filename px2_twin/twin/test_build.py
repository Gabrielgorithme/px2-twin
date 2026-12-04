"""TWIN-1: run_build('p2_pick') reproduces STR-03 and BAL-04, read from their files; the engine is unchanged.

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


@pytest.fixture(scope="module")
def res() -> TwinResult:
    return B.run_build("p2_pick", use_cache=False)


def _rel(a: float, b: float) -> float:
    return abs(a - b) / abs(b)


def test_returns_twinresult_for_the_definition(res):
    assert isinstance(res, TwinResult)
    defn = B.load_definition("p2_pick")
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
    assert tl.preset_name == "build:p2_pick"


def test_disk_cache_round_trip(res, tmp_path, monkeypatch):
    monkeypatch.setattr(B, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(B, "_run_uncached", lambda *a, **k: res)
    first = B.run_build("p2_pick")
    monkeypatch.setattr(B, "_run_uncached", lambda *a, **k: pytest.fail("cache not read"))
    second = B.run_build("p2_pick")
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
