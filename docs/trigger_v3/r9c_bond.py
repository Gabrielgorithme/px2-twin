"""TRIG-03 (review B3): R9c on the nut catch blade, both sliding directions, 517 N and 600 N, from true latch runs.

Inputs: the run file of r9c_runs.py (nut-sear contact per frame, N_ns) and the generator (blade, pocket, step).
For each (mu, string force):
  - where the nose dowel slides on the blade while it is loaded: creep (trigger pull, from the solved contact points
    in the nut frame: inward, then outward) and release (after the break the sear swings out and the dowel slides
    outward over the catch edge under the latched load: kinematic, the twin's frames stop at the break);
  - the friction drag on the blade, mu x N_ns, in each direction (N_ns = largest over every held frame, latched
    pull_away and trigger_pull; the latched load also bounds the release slide);
  - bond shear if the bond alone held the blade (the review's figure), and with the 7075 wall that backs the blade
    in that direction (inboard: pocket end wall, full pocket depth; outboard: the step of ns_blade_end_step, if any),
    the drag shared between bond (shear) and wall (bearing) in proportion to their stiffness.

Stiffness model (hand calc, every constant `assumed`):
  bond   k_b = G_a A_b / t_b                  A_b = blade back face (length x width), t_b = bond line
  wall   1/k_w = 1/k_7075 + g / (M_a A_w)     A_w = wall face (height x width), g = adhesive-filled gap at the wall
         k_7075 = G_al A_base / h             the wall as a block sheared on its base (soft side of the truth)
  share to the bond = k_b / (k_b + k_w);      M_a = confined adhesive modulus E(1-nu)/((1+nu)(1-2nu))

    python docs/trigger_v3/r9c_bond.py <runs.json> <out.json> [params_override.json]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))

W = 6.6                      # blade width = nut thickness (D2), mm
LIMIT_BOND = 10.0            # R9c, MPa
LIMIT_BEAR = 250.0           # R9b, MPa (7075 bearing, ~Sy/2)
# assumed constants (nothing here is measured): toughened epoxy (DP460 / EA 9492 class), 7075-T6
E_A = (2.0, 3.0)             # adhesive Young's modulus range, GPa (assumed)
NU_A = 0.38                  # adhesive Poisson ratio (assumed)
G_AL = 26.9                  # 7075-T6 shear modulus, GPa
T_BOND = (0.02, 0.08)        # bond line, mm: 0.05 +- 0.03 (D12 band)
GAPS = (0.0, 0.01, 0.02, 0.05)   # adhesive-filled gap between blade end / shoulder and the wall, mm
WALL_BREAK = 0.05            # edge break on each mating corner of a wall (step top edge, blade shoulder), mm (assumed spec)
INBOARD_BASE_MM = 3.0        # nut body behind the inboard pocket wall, taken as a 3 mm block (assumed, conservative)


def _geometry(params):
    from px2_twin.sims.latch_contact import trigger_v3 as G
    p = {**G.DEFAULTS, **params}
    L = G.derive(p)
    r_c = float(np.linalg.norm(L["C_ns"] - L["N"]))
    out_len = p["ns_R_periphery_mm"] - r_c - 0.05
    length = p["ns_blade_len_in_mm"] + out_len
    tb = float(p.get("ns_blade_t_mm") or p["blade_t_mm"])       # nut insert thickness (option A: 1.0)
    depth = tb - (p["blade_t_mm"] - p["blade_pocket_depth_mm"])  # pocket depth below the land at the inboard end
    step = p.get("ns_blade_end_step")
    g = {"blade_len_mm": round(length, 4), "contact_to_outboard_end_mm": round(out_len, 4),
         "contact_to_inboard_end_mm": p["ns_blade_len_in_mm"], "bond_area_mm2": round(length * W, 3),
         "inboard_wall": {"h_mm": depth, "area_mm2": round((depth - 2 * WALL_BREAK) * W, 3), "base_len_mm": INBOARD_BASE_MM}}
    if step:
        # bearing area = the flat left between the edge breaks of both mating corners (audit TRIG-03.1 F1)
        flat = float(step["h_mm"]) - 2 * WALL_BREAK
        g["outboard_wall"] = {"h_mm": float(step["h_mm"]), "flat_mm": round(flat, 3), "area_mm2": round(flat * W, 3),
                              "base_len_mm": float(step["len_mm"]),
                              "shoulder_to_contact_mm": round(out_len - float(step["len_mm"]), 4),
                              "blade_tip_thick_mm": round(tb - float(step["h_mm"]), 3)}
    else:
        g["outboard_wall"] = None
    return g


def _share(F, A_b, wall, e_a, t_b, gap):
    """(bond shear MPa, wall bearing MPa, bond share) with the drag F shared by stiffness."""
    G_a = e_a / (2 * (1 + NU_A)) * 1e3
    M_a = e_a * (1 - NU_A) / ((1 + NU_A) * (1 - 2 * NU_A)) * 1e3
    k_b = G_a * A_b / t_b
    k_al = G_AL * 1e3 * wall["base_len_mm"] * W / wall["h_mm"]
    k_w = 1.0 / (1.0 / k_al + (gap / (M_a * wall["area_mm2"]) if gap > 0 else 0.0))
    s = k_b / (k_b + k_w)
    return s * F / A_b, (1 - s) * F / wall["area_mm2"], s


def main(runs, out, override=None):
    cand = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text())
    params = {**cand["parameters"], **(json.loads(Path(override).read_text()) if override else {})}
    geo = _geometry(params)
    rows = []
    for r in json.loads(Path(runs).read_text()):
        N0 = np.asarray(r["nut_pivot_B"], float)
        C = np.asarray(r["C_rel"], float)
        t = np.asarray(r["t_out"], float)
        held = [f for f in r["frames"] if f["phase"] in ("pull_away", "trigger_pull") and f["N_ns"] > 0]
        s = []
        for f in held:
            if f["phase"] != "trigger_pull":
                continue
            # contact point back into the nut's rest frame: rotate by +nut_deg (sim N-frame angle; with this sign the
            # point lies on the blade face plane within 0.001 mm in every frame, the other sign does not)
            a = math.radians(f["nut_deg"])
            w = np.asarray(f["c_B"], float) - N0
            q = np.array([w[0] * math.cos(a) - w[1] * math.sin(a), w[0] * math.sin(a) + w[1] * math.cos(a)])
            if abs(float(np.dot(q - C, np.asarray(r["d_ns"], float)))) > 0.002:
                raise RuntimeError(f"contact off the blade face plane at {f['phase']} trigger {f['trigger_deg']}")
            s.append(float(np.dot(q - C, t)))
        ds = np.diff(s)
        Nmax = max(f["N_ns"] for f in held)
        F = r["mu"] * Nmax
        row = {"mu": r["mu"], "F_string_N": r["F"], "break_deg": r["break_deg"], "N_ns_max_N": Nmax,
               "N_ns_latched_N": r["latched_N_ns"], "drag_N": round(F, 1),
               "creep_slide_mm": {"inward": round(float(-ds[ds < 0].sum()), 4), "outward": round(float(ds[ds > 0].sum()), 4),
                                  "s_start": round(s[0], 4), "s_min": round(min(s), 4), "s_at_break": round(s[-1], 4)},
               "release_slide_mm": {"outward": round(geo["contact_to_outboard_end_mm"] - s[-1], 3),
                                    "note": "kinematic: from the contact at the break to the catch edge"},
               "bond_alone_MPa": round(F / geo["bond_area_mm2"], 2)}
        for name, wall in (("inward", geo["inboard_wall"]), ("outward", geo["outboard_wall"])):
            if wall is None:
                row[name] = {"wall": None, "bond_MPa_worst": row["bond_alone_MPa"], "note": "no 7075 wall: bond alone"}
                continue
            cases = []
            for gap in GAPS:
                res = [_share(F, geo["bond_area_mm2"], wall, e, tb, gap) for e in E_A for tb in T_BOND]
                lo, hi = min(res, key=lambda x: x[0]), max(res, key=lambda x: x[0])
                cases.append({"gap_mm": gap, "bond_MPa": [round(lo[0], 2), round(hi[0], 2)],
                              "bond_share": [round(lo[2], 3), round(hi[2], 3)],
                              "wall_bearing_MPa": [round(hi[1], 1), round(lo[1], 1)]})
            row[name] = {"wall_h_mm": wall["h_mm"], "wall_bearing_all_drag_MPa": round(F / wall["area_mm2"], 1),
                         "by_gap": cases}
        rows.append(row)
    rep = {"geometry": geo, "params_override": override,
           "assumed": {"E_adhesive_GPa": E_A, "nu_adhesive": NU_A, "G_7075_GPa": G_AL, "bond_line_mm": T_BOND,
                       "gaps_mm": GAPS, "inboard_wall_base_mm": INBOARD_BASE_MM},
           "limits": {"R9c_bond_MPa": LIMIT_BOND, "R9b_bearing_MPa": LIMIT_BEAR}, "rows": rows}
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rep, indent=1))
    print(json.dumps(geo, indent=1))
    for row in rows:
        c = row["creep_slide_mm"]
        print(f"mu {row['mu']:.2f} F {row['F_string_N']:.0f}: N_max {row['N_ns_max_N']:.1f} drag {row['drag_N']:.1f} N; "
              f"creep in {c['inward']:.4f} out {c['outward']:.4f} (s {c['s_start']} -> {c['s_min']} -> {c['s_at_break']}); "
              f"release out {row['release_slide_mm']['outward']:.3f}; bond alone {row['bond_alone_MPa']:.2f} MPa")
        for name in ("inward", "outward"):
            w = row[name]
            if "by_gap" not in w:
                print(f"   {name:7s}: NO 7075 WALL, bond alone {w['bond_MPa_worst']} MPa")
            else:
                print(f"   {name:7s}: wall {w['wall_h_mm']} high, bearing with all the drag {w['wall_bearing_all_drag_MPa']} MPa; "
                      "bond MPa by gap " + ", ".join(f"{x['gap_mm']}: {x['bond_MPa'][0]}-{x['bond_MPa'][1]}" for x in w["by_gap"]))


if __name__ == "__main__":
    main(*sys.argv[1:])
