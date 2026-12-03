"""TRIG-FIX: frame-B feature geometry of every trigger part and the hand calculations that go with the redesign.

    python docs/trigger_fix/trigfix_parts.py      -> docs/trigger_fix/trigfix_parts.json (and a printed summary)

Reads docs/trigger_fix/trigfix_spec.json (the generated outlines) and docs/trigger_fix/trigfix_tables.json (the true
runs: run-maximum N_ns / N_st). Every load is `simulated` (2D twin), every stress `assumed` (hand calculation), every
material property `assumed`. Nothing is measured.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_chk1", HERE):
    sys.path.insert(0, str(q))

from shapely.geometry import LineString, Point, Polygon  # noqa: E402

SPEC = HERE / "trigfix_spec.json"
TABLES = HERE / "trigfix_tables.json"
OUT = HERE / "trigfix_parts.json"

R2 = lambda v: [round(float(v[0]), 4), round(float(v[1]), 4)]


def tilt_chain():
    """Line-contact misalignment about the contact tangent (rad). Pins h5 (2.996-3.000) run in H6 bores (3.000-3.006)
    line-reamed through each assembled plate stack, both sides in one pass; each pin is bonded into its moving part
    with the latch assembled and latched under a light string load while the compound cures (the contact lines seat
    on each other first). What is left: each pin's play in its plate bores over the span between the two stacks'
    bearing centres, plus a residual of the bond-in-place."""
    c_max = 0.006 + 0.004                      # H6 / h5 diametral clearance, max (assumed: ISO 286)
    span = {"nut": 16.0, "sear": 18.0, "trigger": 18.0}   # bearing centres |y| 8.0 (plates 3.5..12.5) / 9.0 (5.5..12.5)
    t = {k: c_max / v for k, v in span.items()}
    resid = 0.0001                               # bond-in-place residual (assumed)
    ns = [t["nut"], t["sear"], resid]
    st = [t["sear"], t["trigger"], resid]
    out = {"pin_play_rad": {k: round(v, 6) for k, v in t.items()}, "bond_in_place_residual_rad": resid,
           "ns_worst_rad": round(sum(ns), 6), "st_worst_rad": round(sum(st), 6),
           "ns_rss_rad": round(math.sqrt(sum(x * x for x in ns)), 6), "st_rss_rad": round(math.sqrt(sum(x * x for x in st)), 6),
           "judged_at_rad": 0.0013,
           "without_bond_in_place": {
               "note": "pins fixed in the plates, parts turning on them (H6/h5 over the part bore length) + reaming "
                       "wander 0.005 mm per pin over its span",
               "ns_worst_rad": round(c_max / 6.6 + c_max / 10.5 + 0.005 / 16 + 0.005 / 18, 6),
               "st_worst_rad": round(c_max / 10.5 + c_max / 10.5 + 2 * 0.005 / 18, 6)}}
    return out


def roller(nst600, nst517):
    """Tail roller: hardened tire Ø6.0 x 5.0 (bore 4.0, 58-62 HRC), 9 loose needles Ø1 x 4.8 (ISO 3096 G2), axle Ø2
    hardened dowel (ISO 8734, ~60 HRC), in a fork slot 5.2 wide in the 4140 centre plate (walls 0.9 each)."""
    L_tire, wall, span = 5.0, 0.9, 5.0 + 0.2 + 0.9          # axle span: wall centre to wall centre
    res = {}
    for F, N in (("600", nst600), ("517", nst517)):
        Mmax = N / 2 * span / 2 - N / 2 * L_tire / 4         # simply supported, load spread over the tire width
        sig_ax = Mmax / (math.pi * 2.0 ** 3 / 32)
        tau_ax = 4 / 3 * (N / 2) / (math.pi * 1.0 ** 2)
        Z = 9
        Q = 4.6 * N / Z                                       # heaviest needle (Stribeck, line contact)
        Es = 115385.0
        R_in = 0.5 * 1.0 / (0.5 + 1.0)                        # needle Ø1 on axle Ø2
        p_in = math.sqrt(Q / 4.8 * Es / (math.pi * R_in))
        bear_wall = N / 2 / (2.0 * wall)
        res[F] = {"N_st_N": N, "axle_bending_MPa": round(sig_ax, 1), "axle_shear_MPa": round(tau_ax, 1),
                  "needle_Q_max_N": round(Q, 1), "needle_on_axle_p0_MPa": round(p_in, 0),
                  "fork_wall_bearing_MPa": round(bear_wall, 1)}
    res["limits"] = {"axle": "hardened dowel, Sut ~2000 (assumed): static 1000 (Sut/2), fatigue 763.5 (TRIG-03 basis)",
                     "needle_static": "ISO 76 line contact 4000 MPa", "fork_wall": "R9b 250"}
    res["friction"] = {"needle_mu_at_bore": [0.0025, 0.015], "d_over_D": 2.0 / 6.0,
                       "mu_st_equivalent": [round(0.0025 * 2 / 6, 4), round(0.015 * 2 / 6, 4)],
                       "judged_band": [0.001, 0.005],
                       "note": "0.0025: SKF needle roller bearing coefficient (assumed); 0.015 = 6x for breakaway and "
                               "loose needles without cage (assumed). Referred to the tire OD: x d_axle / D_tire."}
    return res


def heel_hook(lift):
    """7075 hook over a 0.40 x 1.00 ground step on the insert heel (s 2.90..3.90). The hook face bears on the step."""
    w, ell, t_hook = 6.55, 1.00, 0.95       # insert width, step length, hook thickness above the step to the land line
    bearing = lift / (w * ell)
    shear_root = lift / (w * t_hook)        # hook root, plane of the inboard wall
    M = lift * ell / 2
    bend = 6 * M / (w * t_hook ** 2)        # conservative: cantilever from the inboard wall only (the hook also joins
    return {"lift_N": round(lift, 1), "bearing_MPa": round(bearing, 1),  # the notch fillet above it)
            "root_shear_MPa": round(shear_root, 1), "root_bending_cantilever_MPa": round(bend, 1),
            "insert_under_step_mm": 0.85, "limits": "R9b 250 (bearing); 7075-T6 Sy 503, shear 331 (assumed)"}


def nut_checks(spec):
    piv = np.array(spec["pivots_B"]["nut"])
    nut = Polygon([tuple(piv + q) for q in spec["profiles_rel_B"]["nut"]]).buffer(0)
    base = json.loads((ROOT / "docs" / "trigger_v3" / "trigger_v3_trig03_final_spec.json").read_text())
    nut0 = Polygon([tuple(piv + q) for q in base["profiles_rel_B"]["nut"]]).buffer(0)
    bore = Point(*piv).buffer(1.525, quad_segs=64)           # Ø3.05 max pin, TRIG-03 basis
    # pocket deep floor and inboard wall (TRIG-03 handoff 4.2)
    floor = LineString([(-188.1174, 12.6135), (-191.0599, 12.4850)])
    removed = nut0.difference(nut)
    pieces = list(removed.geoms) if removed.geom_type == "MultiPolygon" else [removed]
    rows = []
    for g in pieces:
        if g.area < 1e-3:
            continue
        b = g.bounds
        rows.append({"area_mm2": round(g.area, 4), "bbox_B": [round(x, 3) for x in b],
                     "ligament_to_pocket_floor_mm": round(g.distance(floor), 3),
                     "to_bore_mm": round(g.distance(bore), 3)})
    added = nut.difference(nut0)
    add = [{"area_mm2": round(g.area, 4), "bbox_B": [round(x, 3) for x in g.bounds]}
           for g in (list(added.geoms) if added.geom_type == "MultiPolygon" else [added]) if g.area > 1e-3]
    bore_wall = nut.exterior.distance(Point(*piv)) - 1.525
    # closing relief alone: the bottom periphery piece; its deepest point below the TRIG-03 outline
    reli = [g for g in pieces if g.bounds[3] < 11.0 and g.area > 1e-3]
    depth = max((nut0.exterior.distance(Point(x, z)) for g in reli for x, z in g.exterior.coords if nut.distance(Point(x, z)) < 1e-6), default=0.0)
    return {"removed": rows, "added": add, "bore_wall_min_mm": round(bore_wall, 3),
            "closing_relief": {"area_mm2": round(sum(g.area for g in reli), 4), "max_depth_mm": round(depth, 3),
                               "bbox_B": [round(x, 3) for x in reli[0].bounds] if reli else None}}


def thin_sections(spec):
    """Parts of each outline thinner than 2.0 mm (lost by a 1.0 inward offset and not restored by the 1.0 outward)."""
    out = {}
    for k in ("nut", "sear", "trigger"):
        piv = np.array(spec["pivots_B"][k])
        P = Polygon([tuple(piv + q) for q in spec["profiles_rel_B"][k]]).buffer(0)
        core = P.buffer(-1.0, quad_segs=16).buffer(1.0, quad_segs=16)
        thin = P.difference(core.buffer(0.02))
        g = list(thin.geoms) if thin.geom_type == "MultiPolygon" else [thin]
        out[k] = sorted([{"centroid_B": R2(x.centroid.coords[0]), "area_mm2": round(x.area, 3),
                          "bbox_B": [round(v, 2) for v in x.bounds]} for x in g if x.area > 0.05],
                        key=lambda r: -r["area_mm2"])[:12]
    return out


def features(spec):
    from px2_twin.sims.latch_contact import trigger_v3 as G
    p = {**G.DEFAULTS, **spec["parameters"]}
    L = G.derive(p)
    cf = G.contact_features(spec["parameters"])
    T, S, N = np.array(p["trigger_pivot_B"]), L["S"], L["N"]
    ab = lambda q, o: R2(np.asarray(q) + o)
    st = []
    for prim in cf["sear_trigger"]["blade"]["chain_rel_trigger_B"]:
        d = {"type": prim["type"], "name": prim["name"], "start_B": ab(prim["p0"], T), "end_B": ab(prim["p1"], T)}
        if prim["type"] == "arc":
            d.update({"centre_B": ab(prim["c"], T), "R": prim["r"]})
        st.append(d)
    ns = []
    for prim in cf["nut_sear"]["blade"]["chain_rel_nut_B"]:
        d = {"type": prim["type"], "name": prim["name"], "start_B": ab(prim["p0"], N), "end_B": ab(prim["p1"], N)}
        if prim["type"] == "arc":
            d.update({"centre_B": ab(prim["c"], N), "R": prim["r"]})
        ns.append(d)
    d_t = L["d_t"]
    return {"pivots_B": {"nut": R2(N), "sear": R2(S), "trigger": R2(T)},
            "sear": {"nose_dowel_centre_B": R2(L["P_n"]), "nose_dowel_d": p["dowel_d_mm"],
                     "roller_axle_centre_B": R2(L["P_t"]), "roller_D": p["tail_dowel_d_mm"],
                     "lug_R_about_axle": p["tail_dowel_d_mm"] / 2 + p["dowel_seat_wall_mm"],
                     "lock_pin_B": R2(S + p["sear_lock_pin"]["r"] * np.array([math.cos(math.radians(p["sear_lock_pin"]["dir_deg"])),
                                                                             math.sin(math.radians(p["sear_lock_pin"]["dir_deg"]))])),
                     "front_keepout_arc": p["sear_front_arc"], "boss_R": p["boss_r_mm"]},
            "trigger_block": {"chain": st, "contact_at_latch_B": R2(L["C_st"]), "normal_into_block": R2(d_t),
                              "thick_mm": p["st_blade_t_mm"], "proud_mm": round(p["st_blade_t_mm"] - p["st_blade_pocket_depth_mm"], 3),
                              "len_below_contact_mm": p["st_blade_len_below_mm"], "engagement_mm": p["st_engagement_mm"]},
            "nut_catch": {"chain": ns, "contact_at_latch_B": R2(L["C_ns"])},
            "layout": {"st_r_trig_mm": p["st_r_trig_mm"], "st_hold_deg": p["st_hold_deg"]}}


def main():
    spec = json.loads(SPEC.read_text())
    tab = json.loads(TABLES.read_text())
    rm = tab["run_max"]
    n_ns5, n_ns6, n_st5, n_st6 = rm["517"]["N_ns"], rm["600"]["N_ns"], rm["517"]["N_st"], rm["600"]["N_st"]
    res = {"provenance": "loads simulated (2D twin run maxima, trigfix_tables.json); stresses assumed (hand calc); "
                         "nothing measured"}
    res["tilt"] = tilt_chain()
    res["roller"] = roller(n_st6, n_st5)
    lift6 = 442.0 * n_ns6 / 1011.5         # TRIG-CHK2's 442 N at N_ns 1011.5 (600 N, mu 0.30), on the run maximum
    res["heel_hook"] = {"600": heel_hook(lift6), "517": heel_hook(381.0 * n_ns5 / 871.6)}
    W = 6.55
    # R9c bond lines (drag 0.30 N_ns, shear along the catch face, no wall credit):
    #   floors: TRIG-03 segment rule at the worst top chamfer ch 0.30 (4.8686, trig03_final_tables.json)
    #           minus the 0.3 x 45 deg chamfer on the inboard bottom corner (clears the R0.5 pocket corner)
    #   hook face: heel step face 1.00 long minus the 0.3 x 45 deg chamfer on the inboard top corner,
    #              parallel to the catch face, bonded, clamped by the hook (shear + compression)
    L_trig03, ch_corner, step_len = 4.8686, 0.30, 1.00
    L_floors = L_trig03 - ch_corner
    L_hook_face = step_len - ch_corner
    L_bond = L_floors + L_hook_face
    res["insert"] = {
        "width_mm": [6.55, 6.60], "tip_mm": [0.80, 0.81], "shoulder_b_mm": [0.02, 0.05],
        "R9c_bond_len_floors_mm": round(L_floors, 4),
        "R9c_bond_len_hook_face_mm": round(L_hook_face, 4),
        "R9c_bond_len_total_mm": round(L_bond, 4),
        "R9c_bond_alone_600_mu030_MPa": round(0.30 * n_ns6 / (W * L_bond), 2),
        "R9c_bond_alone_517_mu030_MPa": round(0.30 * n_ns5 / (W * L_bond), 2),
        "R9c_floors_only_600_mu030_MPa": round(0.30 * n_ns6 / (W * L_floors), 2),
        "R9c_floors_only_517_mu030_MPa": round(0.30 * n_ns5 / (W * L_floors), 2),
        "R9c_TRIG03_length_no_corner_chamfer_600_mu030_MPa": round(0.30 * n_ns6 / (W * L_trig03), 2),
        "tip_FE_517_fatigue_MPa": round(831.8 * n_ns5 / 1000 * 6.6 / W, 1),
        "tip_FE_517_with_audit_face_mesh_factor_MPa": round(831.8 * 836.9 / 843.2 * n_ns5 / 1000 * 6.6 / W, 1),
        "tip_FE_600_static_MPa": round(831.8 * n_ns6 / 1000 * 6.6 / W, 1),
        "root_lost_FE_517_MPa": round(761.5 * n_ns5 / 1000 * 6.6 / W, 1),
        "R9b_FE_shoulder_flat_0.24_600_MPa": round(0.3492 * n_ns6 / (6.4 * 0.24), 1),
        "R9b_drag_flat_0.24_600_MPa": round(0.30 * n_ns6 / (6.4 * 0.24), 1),
        "basis": "R9c: bond floors = TRIG-03 4.8686 (worst ch 0.30) - 0.30 inboard corner chamfer, plus the hook-face bond "
                 "line 1.00 - 0.30 = 0.70 (parallel to the catch face, shear + compression); TRIG-03 FE (h 0.45, nominal tip 0.80, r 0.12): tip_away_intact 831.8 MPa/kN, root_lost 761.5 "
                 "MPa/kN at W 6.6, scaled to W 6.55 and the run-maximum N_ns; R9b FE reaction 349.2 N/kN "
                 "(TRIG-CHK1 restatement); flat >= 0.24 with b 0.02-0.05 (TRIG-CHK1 section 5)",
        "limits": {"R9c": 10.0, "tip_fatigue": 763.5, "static": 1000.0, "R9b": 250.0}}
    res["nut"] = nut_checks(spec)
    res["thin_sections_lt_2mm"] = thin_sections(spec)
    res["features"] = features(spec)
    res["run_max"] = rm
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in res.items() if k not in ("features", "thin_sections_lt_2mm")}, indent=1))
    print(json.dumps(res["thin_sections_lt_2mm"], indent=0)[:3000])


if __name__ == "__main__":
    main()
