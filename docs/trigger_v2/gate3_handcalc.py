"""Gate 3 hand calculations on the final trigger_v3 geometry (R9 stresses, R11 bore walls, R5 backing).

Loads come from the twin (latch_contact, candidate preset) at mu 0.05 / 0.15 / 0.30, string 517 N; the 600 N
overload case scales them by 600/517 (the latch statics are linear in the string force: rigid parts).
Geometry comes from the generator (as built, nominal). Formulas: Hertz line contact (steel/steel), 45 deg spread
through the 0.65 insert for the 7075 bearing, plain beam bending of the minimum section. Provenance: ASSUMED.
Run from DigitalTwin/:  python docs/trigger_v2/gate3_handcalc.py"""
import json, math, sys
from pathlib import Path
import numpy as np
from shapely.geometry import LineString, Point
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.latch_contact import trigger_v3 as G

E_STAR = 1.0 / (2 * (1 - 0.30**2) / 210000.0)
ALLOW_HERTZ, SY_7075, BEARING_MAX, BOND_MAX = 3000.0, 503.0, 250.0, 10.0
OVER = 600.0 / 517.0


def hertz(F, L, r):
    q = F / L
    return math.sqrt(q * E_STAR / (math.pi * r)), math.sqrt(4 * q * r / (math.pi * E_STAR))


def min_section(poly, a, b, n=60):
    """Minimum width of poly across the segment a->b (cuts perpendicular to it), with the cut's distance from b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b - a) / np.linalg.norm(b - a); nrm = np.array([-u[1], u[0]])
    best = (1e9, None)
    for t in np.linspace(0.15, 0.85, n):
        c = a + (b - a) * t
        cut = LineString([c - nrm * 20, c + nrm * 20]).intersection(poly)
        segs = [g for g in getattr(cut, "geoms", [cut]) if g.length > 0 and g.distance(Point(*c)) < 1e-6]
        if segs and segs[0].length < best[0]:
            best = (segs[0].length, float(np.linalg.norm(b - c)))
    return best


def main():
    spec = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text())
    p = {**G.DEFAULTS, **spec["parameters"]}
    L = G.derive(p); cad = load_snapshot().latch
    nut, _ = G._nut(p, L, cad.nut_poly_rel)
    G._sear(p, L)
    trig, _ = G._trigger(p, L, cad.trigger_poly_rel, L["_sear_no_tail_dowel"])
    loads = {}
    for mu in (0.05, 0.15, 0.30):
        d = load_preset("trigger_v3_candidate"); d.latch.mu = mu; d.solver.latch_convergence_check = False
        o = TwinEngine().run(d, targets=["latch_contact"]).sims["latch_contact"]
        loads[mu] = (o["latched_N_ns_N"], o["latched_N_st_N"])
    Nns = max(v[0] for v in loads.values()) * OVER
    Nst = max(v[1] for v in loads.values()) * OVER
    rt = (p["tail_dowel_d_mm"] or p["dowel_d_mm"]) / 2; rn = p["dowel_d_mm"] / 2
    out = {"loads_517N": {str(k): {"N_ns": v[0], "N_st": v[1]} for k, v in loads.items()},
           "worst_600N": {"N_ns": round(Nns, 1), "N_st": round(Nst, 1)}}
    # R9a Hertz: nose Ø3 dowel on the nut blade (6.6 nut, 0.1 breaks); tail Ø2x6 dowel on the trigger blade
    L_ns, L_st = p.get("nut_w", 6.6) - 0.2, 6.0 - 2 * 0.3
    p_ns, b_ns = hertz(Nns, L_ns, rn); p_st, b_st = hertz(Nst, L_st, rt)
    out["R9a_hertz"] = {"ns_MPa": round(p_ns), "ns_SF": round(ALLOW_HERTZ / p_ns, 2), "st_MPa": round(p_st),
                        "st_SF": round(ALLOW_HERTZ / p_st, 2), "lengths_mm": [L_ns, L_st]}
    # R9b 7075 under the inserts: contact width + 45 deg spread through the insert
    t = p["blade_t_mm"]
    out["R9b_7075_bearing"] = {"nut_blade_MPa": round(Nns / ((2 * b_ns + 2 * t) * L_ns), 1),
                               "trigger_blade_MPa": round(Nst / ((2 * b_st + 2 * t) * L_st), 1),
                               "tail_seat_MPa": round(Nst / (2 * rt * 6.0), 1),
                               "cheek_holes_MPa": round(Nns / (2 * 2 * rn * 1.75), 1)}
    # R9c bond: both loads press the inserts into their pockets; friction is the only shear
    nut_blade_area = (p["ns_blade_len_in_mm"] + 1.45) * 6.6
    trig_blade_area = (p["st_blade_len_below_mm"] + p["st_engagement_mm"] + p["edge_break_mm"]) * 7.0
    out["R9c_bond_shear_mu0.30_MPa"] = {"nut": round(0.30 * Nns / nut_blade_area, 1), "trigger": round(0.30 * Nst / trig_blade_area, 1),
                                         "note": "nut > 10 MPa: the pocket's square end wall takes the friction (bearing below)",
                                         "nut_end_wall_bearing_MPa": round(0.30 * Nns / (0.5 * 6.6), 1)}
    # R9d roots, SF on 503 MPa at 600 N
    w_tail, arm = min_section(L["_sear_centre"], L["S"], L["P_t"])
    s_tail = 6 * Nst * arm / (7.0 * w_tail**2)
    w_ch, arm_c = min_section(L["_sear_cheek"], L["S"], L["P_n"])
    s_ch = 6 * (Nns / 2) * arm_c / (1.75 * w_ch**2)
    out["R9d_roots_600N"] = {"sear_tail_arm": {"min_width_mm": round(w_tail, 2), "lever_mm": round(arm, 2), "MPa": round(s_tail), "SF": round(SY_7075 / s_tail, 1)},
                             "sear_cheek_arm": {"min_width_mm": round(w_ch, 2), "lever_mm": round(arm_c, 2), "MPa": round(s_ch), "SF": round(SY_7075 / s_ch, 1)},
                             "cross_dowel_bending_MPa": round(Nns * 6.6 / 4 * 32 / (math.pi * 3.0**3) / 2)}
    # R11 bore walls: hole centre to the part's outline, minus the radius
    def wall(poly, c, r):
        return round(float(poly.exterior.distance(Point(*c))) - r, 3)
    out["R11_bore_walls_mm"] = {"nut_pivot": wall(nut, L["N"], 1.5), "sear_pivot_centre": wall(L["_sear_centre"], L["S"], 1.5),
                                "sear_pivot_cheek": wall(L["_sear_cheek"], L["S"], 1.5), "trigger_pivot": wall(trig, L["T"], 1.5),
                                "nose_dowel_hole_cheek": wall(L["_sear_cheek"], L["P_n"], rn)}
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
