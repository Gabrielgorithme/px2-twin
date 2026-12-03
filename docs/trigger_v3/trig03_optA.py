"""TRIG-03 option A (Gabriel 2026-12-01): hardened ground insert 1.0 thick, tip step 0.35 (tip 0.65), longer blade.

Checks, for each parameter file given (default: the decided s_in 2.88 and the s_in 3.2 variant):
  geometry from the generator (nominal): blade length and bond area, tip thickness, no 7075 left on the blade face
  (no lip, no closed slot), 7075 backing behind the blade back (R5 >= 1.0), nut bore wall (R11 >= 1.5),
  inboard and outboard walls;
  R9b on the outboard shoulder flat with all the drag, against the step height tolerance and the edge breaks;
  R9b under the tip at the end of the release slide (45 deg spread truncated at the blade end, audit TRIG-03.1 F2);
  R9b under the deep section at the latched contact;
  R9c bond alone (no wall credit) from the true runs (r9c_runs.py output), and the wall stiffness the bond needs from
  the wall to stay <= 10 MPa, against a lower bound of that stiffness (audit F3);
  seating (audit F4): rebate depth vs step height, which floor sets the face, bond line under the tip;
  tip bending if the tip were carried by its bond line only (beam on an elastic foundation).

Loads are `simulated` (2D latch twin, TRIG-01 solver). Every stress is an `assumed` hand calc. Nothing is validated.

    python docs/trigger_v3/trig03_optA.py [runs_A.json runs_A2.json]   (defaults: audit_out/r9c_optA*.json)
Writes docs/trigger_v3/trig03_optA_tables.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent

W = 6.6
LIMIT_BOND, LIMIT_BEAR, R11, R5_BACK = 10.0, 250.0, 1.5, 1.0
HERTZ_HALF = 0.049              # half Hertz width, Ø3 dowel on flat steel at 956 N over 6.6 (audit TRIG-03.1)
TIP_SLIDE_END = 0.10            # contact at the end of the release slide: start of the 0.1 catch-edge break
# assumed build spec (handoff): every number here is `assumed`
STEP_H = (0.33, 0.35, 0.37)     # milled step height, nominal 0.35 +- 0.02
REBATE = (0.37, 0.38, 0.39)     # ground rebate depth 0.38 +- 0.01: always deeper than the step (seat on the deep floor)
BREAKS = (0.03, 0.05, 0.06, 0.08, 0.10, 0.20)
E_A, NU_A = (2.0, 3.0), 0.38    # toughened epoxy (assumed)
T_BOND = (0.02, 0.08)           # D12 bond line 0.05 +- 0.03
E_ST = 210e3


def _M(e):
    return e * 1e3 * (1 - NU_A) / ((1 + NU_A) * (1 - 2 * NU_A))


def geometry(params):
    from shapely.geometry import LineString, Point, Polygon
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G
    cand = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text(encoding="utf-8"))
    p = {**G.DEFAULTS, **cand["parameters"], **params}
    L = G.derive(p)
    nut, feats = G._nut(p, L, load_snapshot().latch.nut_poly_rel)
    blade = L["_nut_blade"]
    body = nut.difference(blade)
    N, C, d = L["N"], L["C_ns"], L["d_ns"]
    t = np.array([-d[1], d[0]])
    t = t if np.dot(t, C - N) > 0 else -t                 # + = outboard
    tb = float(p.get("ns_blade_t_mm") or p["blade_t_mm"])
    proud = p["blade_t_mm"] - p["blade_pocket_depth_mm"]
    out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(C - N)) - 0.05
    s_in = p["ns_blade_len_in_mm"]
    step = p.get("ns_blade_end_step") or {"len_mm": 0.0, "h_mm": 0.0}
    s_sh = out_len - step["len_mm"]                       # shoulder position
    # 7075 on the dowel side of the land, over the blade's length: must be nothing (no lip, no closed slot)
    strip = Polygon([C - t * s_in - d * (proud - 0.01), C + t * out_len - d * (proud - 0.01),
                     C + t * out_len + d * 0.6, C - t * s_in + d * 0.6])
    lip = body.intersection(strip).area
    # 7075 behind the blade back along -d, per s
    back = []
    for s in np.linspace(-s_in + 0.06, out_len - 0.06, 60):
        q0 = C + t * s - d * ((tb if s < s_sh else tb - step["h_mm"]) + 1e-3)
        x = LineString([q0, q0 - d * 10]).intersection(body)
        segs = [x] if x.geom_type == "LineString" else list(getattr(x, "geoms", []))
        segs = [g for g in segs if g.length > 0 and Point(q0).distance(g) < 0.01]
        back.append((float(s), segs[0].length if segs else 0.0))
    deep = [b for s, b in back if s < s_sh]
    tipb = [(round(s, 2), round(b, 2)) for s, b in back if s >= s_sh]
    return {"blade_len_mm": round(s_in + out_len, 4), "bond_area_mm2": round((s_in + out_len) * W, 3),
            "contact_to_inboard_end_mm": s_in, "contact_to_outboard_end_mm": round(out_len, 4),
            "insert_t_mm": tb, "tip_t_mm": round(tb - step["h_mm"], 3), "shoulder_s_mm": round(s_sh, 4),
            "inboard_wall_h_mm": round(tb - proud, 3), "lip_area_mm2": round(lip, 5),
            "R5_backing_min_deep_mm": round(min(deep), 3), "backing_under_tip_mm": tipb[::4],
            "R11_bore_wall_mm": round(nut.exterior.distance(Point(*N)) - 1.525, 3),
            "pocket_to_bore_mm": round(blade.distance(Point(*N)) - 1.525, 3),
            "features": [f for f in feats if "blade" in f["feature"] or "relief" in f["feature"]]}


def shoulder(F):
    rows = []
    for h in STEP_H:
        for br in BREAKS:
            flat = h - 2 * br
            rows.append({"step_h": h, "break_each": br, "flat_mm": round(flat, 3),
                         "MPa_all_drag": round(F / (W * flat), 1) if flat > 0 else None})
    worst_h = min(STEP_H)
    br_max = (worst_h - F / (W * LIMIT_BEAR)) / 2
    return rows, round(br_max, 3)


def tip(N, tip_t):
    return {"end_of_slide_MPa": round(N / (W * (HERTZ_HALF + tip_t + TIP_SLIDE_END)), 1),
            "mid_tip_MPa": round(N / (W * (2 * HERTZ_HALF + 2 * tip_t)), 1)}


def bond_rows(runs, area):
    out = []
    for r in json.loads(Path(runs).read_text()):
        held = [f for f in r["frames"] if f["phase"] in ("pull_away", "trigger_pull") and f["N_ns"] > 0]
        Nmax = max(f["N_ns"] for f in held)
        F = r["mu"] * Nmax
        tau = F / area
        # wall stiffness needed so that the bond carries <= LIMIT_BOND: k_w >= k_b (F/(LIMIT*A) - 1), worst k_b
        G_a = max(E_A) / (2 * (1 + NU_A)) * 1e3
        k_b = G_a * area / min(T_BOND)
        need = max(0.0, k_b * (F / (LIMIT_BOND * area) - 1))
        out.append({"mu": r["mu"], "F_N": r["F"], "N_ns_max": Nmax, "drag_N": round(F, 1),
                    "bond_alone_MPa": round(tau, 2), "k_wall_needed_N_per_mm": round(need, 0)})
    return out


def wall_lower_bound(area_w, gap=0.10):
    """Softest credible wall: an adhesive-filled gap of `gap` (twice the nominal bond line) in series with a strip
    contact of 1.05e5 N/mm (audit TRIG-03.1 F3, its lower estimate). `assumed`."""
    k_gap = _M(min(E_A)) * area_w / gap
    return round(1.0 / (1.0 / k_gap + 1.0 / 1.05e5), 0)


def seating():
    rows = []
    for h in STEP_H:
        for rb in REBATE:
            extra = rb - h
            rows.append({"step_h": h, "rebate": rb, "tip_floats_extra_mm": round(extra, 3),
                         "seat": "deep floor" if extra >= 0 else "ROCKS ON THE STEP",
                         "tip_bond_line_mm": [round(min(T_BOND) + extra, 3), round(max(T_BOND) + extra, 3)]})
    return rows


def tip_bending(N, tip_t, line):
    """Tip carried by its bond line only (no metal contact), load at the end of the slide: semi-infinite beam on an
    elastic foundation, end load. M_max = 0.3224 P / beta. `assumed`, order of magnitude."""
    EI = E_ST * W * tip_t ** 3 / 12
    k = _M(min(E_A)) * W / line
    beta = (k / (4 * EI)) ** 0.25
    M = 0.3224 * N / beta
    return {"bond_line_mm": line, "beta_per_mm": round(beta, 3), "sigma_nominal_MPa": round(M / (W * tip_t ** 2 / 6), 0)}


def shear_lag(F, s_in, out_len, t_ins=1.0, t_al=3.0):
    """Peak / average bond shear with the bond alone: 1D shear lag, drag F on the insert at the contact (s = 0),
    free ends at -s_in and +out_len, 7075 backing taken as a t_al strip. `assumed`, order of magnitude."""
    E_al = 71.7e3
    rows = []
    for e, ta in ((3.0, 0.02), (3.0, 0.05), (2.0, 0.08)):
        G_a = e * 1e3 / (2 * (1 + NU_A))
        lam = math.sqrt(G_a / ta * (1 / (E_ST * t_ins) + 1 / (E_al * t_al)))
        J = F / W * (1 / (E_ST * t_ins) + 1 / (E_al * t_al))
        ca, cb, sa, sb = (math.cosh(lam * s_in), math.cosh(lam * out_len), math.sinh(lam * s_in), math.sinh(lam * out_len))
        w0 = J / (lam * (sa + ca / cb * sb)) * ca
        peak, avg = G_a / ta * w0, F / (W * (s_in + out_len))
        rows.append({"E_a": e, "bond_line": ta, "lambda": round(lam, 3), "peak_MPa": round(peak, 2),
                     "avg_MPa": round(avg, 2), "ratio": round(peak / avg, 2)})
    return rows


def main(runs=None):
    files = {"A (s_in 2.88, decided)": "trig03_optA_params.json", "A2 (s_in 3.20)": "trig03_optA2_params.json"}
    runs = runs or [str(ROOT / "audit_out/r9c_optA.json"), str(ROOT / "audit_out/r9c_optA2.json")]
    rep = {"status": ("state of audit TRIG-03.2 (variants A, A2; step since clipped to the R_p periphery, audit F1). "
                      "Superseded in rework 2 by variant A4: docs/trigger_v3/trig03_rework2.md. The seating rows (rebate "
                      "0.38 +- 0.01) and the shoulder rows here are NOT the build spec any more"),
           "provenance": "loads simulated (2D latch twin); stresses assumed hand calcs; nothing validated",
           "limits": {"R9c_MPa": LIMIT_BOND, "R9b_MPa": LIMIT_BEAR, "R11_mm": R11, "R5_backing_mm": R5_BACK},
           "variants": {}}
    F600 = 0.30 * 956.0
    for (name, f), rf in zip(files.items(), runs):
        params = json.loads((HERE / f).read_text(encoding="utf-8"))
        g = geometry(params)
        v = {"params": params, "geometry": g}
        if Path(rf).exists():
            v["bond"] = bond_rows(rf, g["bond_area_mm2"])
        rep["variants"][name] = v
    tip_t = 0.65
    rows, br_max = shoulder(F600)
    rep["shoulder_all_drag_600N_mu030"] = {"F_N": F600, "rows": rows, "max_break_each_at_step_h_min": br_max}
    rep["tip"] = {"600": tip(956.0, tip_t), "517": tip(823.8, tip_t),
                  "as_released_0.65_blade_600": tip(956.0, 0.65)}
    rep["latched_deep_section_600_MPa"] = round(956.0 / (W * (2 * HERTZ_HALF + 2 * 1.0)), 1)
    rep["latched_released_0.65_600_MPa"] = round(956.0 / (W * (2 * HERTZ_HALF + 2 * 0.65)), 1)
    rep["wall_lower_bound_N_per_mm"] = {"inboard (0.85 - 2x0.05) x 6.6": wall_lower_bound(0.75 * W),
                                        "outboard shoulder flat 0.23 x 6.6": wall_lower_bound(0.23 * W)}
    rep["seating"] = seating()
    rep["shear_lag_bond_alone_600_mu030"] = {k: shear_lag(F600, v["geometry"]["contact_to_inboard_end_mm"],
                                                          v["geometry"]["contact_to_outboard_end_mm"])
                                             for k, v in rep["variants"].items()}
    rep["tip_bending_if_bond_only"] = [tip_bending(956.0, tip_t, ln) for ln in (0.05, 0.14)]
    (HERE / "trig03_optA_tables.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")

    for name, v in rep["variants"].items():
        g = v["geometry"]
        print(f"\n== {name}: blade {g['blade_len_mm']} x {W} x {g['insert_t_mm']} (tip {g['tip_t_mm']}), bond {g['bond_area_mm2']} mm2")
        print(f"   lip area {g['lip_area_mm2']} mm2; R5 backing deep floor min {g['R5_backing_min_deep_mm']}; "
              f"R11 bore wall {g['R11_bore_wall_mm']} (pocket to bore {g['pocket_to_bore_mm']}); inboard wall {g['inboard_wall_h_mm']}")
        print(f"   backing under the tip (s, mm): {g['backing_under_tip_mm']}")
        for b in v.get("bond", []):
            print(f"   mu {b['mu']:.2f} F {b['F_N']:.0f}: N_max {b['N_ns_max']} drag {b['drag_N']} -> bond alone "
                  f"{b['bond_alone_MPa']} MPa; wall needed >= {b['k_wall_needed_N_per_mm']:.0f} N/mm")
    print("\nshoulder flat, all the drag (600 N mu 0.30, 286.8 N):")
    for r in rows:
        if r["break_each"] in (0.03, 0.05, 0.06, 0.10, 0.20):
            print(f"   h {r['step_h']} breaks {r['break_each']}: flat {r['flat_mm']} -> {r['MPa_all_drag']} MPa")
    print(f"   at h {min(STEP_H)} each break must be <= {br_max} for <= 250 MPa")
    print("tip (0.65):", rep["tip"])
    print("latched, deep section 1.0:", rep["latched_deep_section_600_MPa"], "MPa (0.65 blade:", rep["latched_released_0.65_600_MPa"], ")")
    print("wall lower bound:", rep["wall_lower_bound_N_per_mm"])
    print("seating:", [(s["step_h"], s["rebate"], s["seat"], s["tip_bond_line_mm"]) for s in rep["seating"]])
    print("shear lag, bond alone:", rep["shear_lag_bond_alone_600_mu030"])
    print("tip bending if carried by the bond line only:", rep["tip_bending_if_bond_only"])


if __name__ == "__main__":
    main(sys.argv[1:] or None)
