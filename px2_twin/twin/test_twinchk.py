"""TWIN-CHK: the stale checks and payload gaps found by the TWIN-UI survey (run2/specs/TWIN-CHK.md, items 1-8).

Each test names its item. Nothing here recomputes physics: every expected value is read from a sim's own output.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import pytest

from px2_twin.twin import service as svc

REPO = Path(__file__).resolve().parents[2]
ENGINE_REF = Path(__file__).with_name("engine_reference.json")
SD_EXPORT_KEYS = ("u_primary_xy", "u_secondary_xy", "primary_tangent_xy_B", "secondary_tangent_xy_B", "limb_sigma_MPa",
                  "limb_strain_pct", "v_nock_mps")  # TWIN-5's six, and TWIN-CHK's v_nock_mps
GABRIEL_BOLTS = (154.0, 250.0, 400.0)


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    s = svc.TwinService(answer_dir=tmp_path_factory.mktemp("answers_twinchk"))
    s.warm("p2_pick")
    return s


@pytest.fixture(scope="module")
def pick(service):
    return service._builds["p2_pick"]


def _check(res, cid):
    rows = [c for c in res.checks if c.id == cid]
    assert len(rows) == 1, (cid, [c.id for c in res.checks])
    return rows[0]


# ---------------------------------------------------------------- the engine is unchanged but for the named additions


@pytest.mark.parametrize("preset", ["frozen_2026_11_29", "cad_baseline"])
def test_engine_output_identical_but_for_twinchk_additions(preset):
    """TwinEngine().run on the Run 1 presets hashes to the TWIN-1 reference once the additions are removed: the
    shot_dynamics export fields (TWIN-5's and v_nock_mps), its dry-fire timeline and the new core row
    bolt_energy_floor_target. Keeps the byte-identity check that test_build skips once shot_dynamics is 1.2.1."""
    from px2_twin.core.engine import TwinEngine, load_preset

    ref = json.loads(ENGINE_REF.read_text(encoding="utf-8"))
    eng = TwinEngine()
    moved = {n: s.version for n, s in eng.sims.items()
             if n != "shot_dynamics" and s.version not in ref["sim_versions"].get(n, [])}
    if moved or eng.sims["shot_dynamics"].version != "1.2.1":
        pytest.skip(f"sim versions moved past this reference: {moved}")
    r = eng.run(load_preset(preset), preset_name=preset)
    d = r.model_dump(mode="json", exclude={"timings_ms", "cache_hits"})
    sd = d["sims"]["shot_dynamics"]
    assert len(sd.pop("dry_fire_timeline")) > 50
    for t in sd["timeline"]:
        for k in SD_EXPORT_KEYS:
            assert t.pop(k) is not None
    new = [c for c in d["checks"] if c["id"] == "bolt_energy_floor_target"]
    assert len(new) == 1 and new[0]["status"] == "PASS"
    d["checks"] = [c for c in d["checks"] if c["id"] != "bolt_energy_floor_target"]
    d["summary"]["pass_count"] -= 1  # the new row's PASS, counted by engine._build_summary
    raw = json.dumps(d, sort_keys=True, separators=(",", ":"))
    assert hashlib.sha256(raw.encode()).hexdigest() == ref["sha256"][preset]


# ---------------------------------------------------------------- items 1 and 2: the checks on the pick


def test_item1_bolt_floor_reads_the_simulated_shot(pick):
    res = pick.res
    sd = res.sims["shot_dynamics"]
    rows = [r for r in sd["rows"] if any(abs(r["bolt_gr"] - g) < 0.5 for g in GABRIEL_BOLTS)]
    assert len(rows) == 3
    low = min(rows, key=lambda r: r["KE_bolt_J"])
    c = _check(res, "bolt_energy_floor_target")
    # TWIN-REVIEW-FIX: one floor check, on SHOT-FLEX's audited best-estimate efficiency 0.74 (band 0.66-0.80) x the
    # build's energy for the shot; the idealised shot and the North Star's 65 % are named in its note
    ke = 0.74 * sd["E_shot_J"]
    assert c.value == round(ke, 4) and c.limit == 11.0 and c.validation_level == "assumed"
    assert c.status == ("PASS" if ke > 11.0 else "WARN")
    assert f"{low['KE_bolt_J']:.2f} J" in c.note and "SHOT-FLEX" in c.note and f"{0.66 * sd['E_shot_J']:.2f}" in c.note
    assert f"{0.65 * res.sims['shot_energy']['E_shot_J']:.2f} J" in c.note  # the assumed 65 % stays visible beside it
    assert all(x.id != "shot_energy_bolt_floor" for x in res.checks)  # one floor check (BAL-02's row not listed)


def test_item2_one_strain_limit_on_the_pick(pick):
    res = pick.res
    lim = res.design.limits
    assert lim.limb_strain_fail_pct == lim.limb_strain_warn_pct == lim.limb_strain_target.value == 0.77
    full = _check(res, "draw_strain")
    assert full.limit == 0.77 and full.value == round(res.sims["draw_force"]["peak_strain_pct"], 3)
    assert full.status == ("FAIL" if full.value > 0.77 else "PASS")
    tgt = _check(res, "limb_strain_target")
    assert tgt.limit == full.limit and "TWIN-CHK" in tgt.note
    rs = _check(res, "draw_strain_rear_stop")  # past full draw: the lock judges at full draw only
    assert rs.limit == 1.5 and "rear-stop fail limit" in rs.note  # the pre-TWIN-CHK fail limit, kept
    assert rs.status == ("FAIL" if rs.value > 1.5 else ("WARN" if rs.value > 0.77 else "PASS"))
    assert rs.margin == round(1.5 - rs.value, 3)


def test_item2_other_presets_keep_their_rule():
    from px2_twin.core.engine import load_preset

    for name in ("frozen_2026_11_29", "asbuilt_2026_12_01_gabriel_limits"):
        lim = load_preset(name).limits
        assert (lim.limb_strain_warn_pct, lim.limb_strain_fail_pct) == (1.2, 1.5)
    from px2_twin.sims.string_opt.build_pick import BASE_PRESET, apply_lock_strain_limit, preset_dict

    assert BASE_PRESET == "asbuilt_2026_12_01_gabriel_limits"
    on_disk = json.loads((REPO / "data" / "presets" / "str03_pick_camD_30x5.json").read_text(encoding="utf-8"))
    gen = preset_dict("str03_pick_camD_30x5", 30.0, on_disk["limbs_strings"]["delta_Lp_mm"])
    assert gen["limits"] == on_disk["limits"] == apply_lock_strain_limit(json.loads(json.dumps(gen)))["limits"]


# ---------------------------------------------------------------- item 3: Ø3 dowels


def test_item3_dowel_rows_govern():
    from px2_twin.effort import all_rows

    by = {r["id"]: r for r in all_rows()}
    for pin in ("crank_pin_bending", "lever_pivot_pin_bending"):
        lib, dw = by[f"{pin}_alloy_steel"], by[f"{pin}_dowel"]
        assert lib["active"] is False and lib["allowable"] == 620.4 and "superseded" in lib["note"]
        assert dw["active"] is True and dw["allowable"] == 1300.0 and "DESIGN_LOCK" in dw["note"]


# ---------------------------------------------------------------- items 5-8: the cycle payload


@pytest.fixture(scope="module")
def models(service):
    """The service's own cycle models (its default EA and timeline bolt), a bolt shot and a dry fire."""
    from px2_twin.sims.shot_dynamics.sim import TIMELINE_BOLT_GR
    from px2_twin.twin.build import load_definition

    g, ea = svc.validate_request(TIMELINE_BOLT_GR, False, None, load_definition("p2_pick"))
    return {"bolt": service.cycle_model("p2_pick", g, ea), "dry": service.cycle_model("p2_pick", None, ea)}


def test_item5_nock_speed_is_the_sims(models):
    for mode, cm in models.items():
        tl = cm.shot.out["dry_fire_timeline" if mode == "dry" else "timeline"]
        nat = [(g, c) for g in cm.segs if g.meta.phase in ("launch", "after_shot") and g.meta.simulated for c in g.keys]
        assert len(nat) == len(tl)
        moving = 0
        for (g, c), t in zip(nat, tl):
            s = cm.sample_segment(g, c)
            v = s.scalars["v_nock_mps"]
            assert v.value == t["v_nock_mps"] and v.basis == "sim" and v.unit == "m/s"
            if mode == "bolt" and t["contact"]:
                assert v.value == t["v_bolt_mps"]
            moving += abs(v.value) > 1.0
        assert moving > 10
    dry = models["dry"]
    peak = max(abs(t["v_nock_mps"]) for t in dry.shot.out["dry_fire_timeline"])
    assert peak >= 0.95 * dry.shot.row["v_bolt_mps"]  # the brace-crossing speed of the point result


def test_item6_release_seam_is_marked(models):
    for cm in models.values():
        seams = [s for s in cm.timeline(n=31).seams if s.between == "release.release -> launch.launch"
                 and s.quantity == "string_x_B"]
        assert len(seams) == 1
        sm = seams[0]
        x0 = cm.lc.release.rows[0]["string_B"][0]
        assert sm.kind == "replayed_travel" and sm.after == cm.shot.out["latched_string_x_B"]
        assert sm.before == cm.lc.release.rows[-1]["string_B"][0] and sm.before > x0
        assert f"{x0 - sm.before:+.3f} mm is that travel replayed" in sm.note
        assert math.isclose((x0 - sm.before) + (sm.after - x0), sm.delta, abs_tol=1e-9)


def test_item7_sear_engagement_in_the_samples(models):
    cm = models["bolt"]
    g = next(s for s in cm.segs if s.meta.name == "trigger_pull")
    n = 0
    for i, fr in enumerate(cm.lc.trigger_pull.rows):
        s = cm.sample_segment(g, float(i))
        if fr.get("corner_true_st_mm") is None:
            assert "sear_trigger_engagement_mm" not in s.scalars
            continue
        e = s.scalars["sear_trigger_engagement_mm"]
        assert e.value == fr["corner_true_st_mm"] and e.unit == "mm" and e.basis == "sim"
        ns = s.scalars["nut_sear_engagement_mm"]
        assert ns.value == cm.lc.engagement["corner_R1_latch_mm"] and ns.basis == "held" and ns.provenance == "assumed"
        n += 1
    assert n > 10


def _seg_dist(p, a, b):
    ax, az, bx, bz = a[0], a[1], b[0], b[1]
    dx, dz = bx - ax, bz - az
    t = 0.0 if dx == dz == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - az) * dz) / (dx * dx + dz * dz)))
    return math.hypot(p[0] - ax - t * dx, p[1] - az - t * dz)


def _dist(p, poly):
    return min(_seg_dist(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def test_item8_sear_rings_carry_the_nut_contact(models):
    from px2_twin.core.cycle import place_rigid

    cm = models["bolt"]
    sear = next(p for p in cm.parts() if p.id == "sear")
    rings = sear.geometry_ref["sear_vs_nut_rings_rel_B"]
    assert rings and rings == cm.lc.geometry["sear_vs_nut_rings_rel_B"]
    g = next(s for s in cm.segs if s.meta.name == "trigger_pull")
    s = cm.sample_segment(g, 0.0)
    ns = next(c for c in s.contacts if c.id == "nut_sear")
    p = (ns.point_B[0], ns.point_B[2])
    pose = s.poses["sear"]
    outline = [(q[0], q[2]) for q in place_rigid(pose, sear.geometry_ref["poly_rel_B"], "XZ")]
    on_rings = min(_dist(p, [(q[0], q[2]) for q in place_rigid(pose, r, "XZ")]) for r in rings)
    assert on_rings < 0.05 < _dist(p, outline)
