"""TRIG-03 rework (audit TRIG-03.1): what the current nut leaves room for, in numbers.

Hand calcs with `assumed` constants on `simulated` loads (N_ns from r9c_runs.py, audit-reproduced). Nothing validated.

  1. Tip step (the submitted fix): bearing flat on the shoulder (audit F1) against 7075 bearing under the thinned tip
     at the end of the release slide (audit F2), as functions of the step height h. Same models as the audit
     (C:/PX2work/run/AUD-W2.scratch/shoulder.py), here as a closed form.
  2. Bond alone (no wall credit, so no stiffness model, audit F3) against blade length.
  3. How far the blade can run inboard in the current nut: the land above the pocket must be open for the proud
     blade, cut with the Ø2 end mill in the side setup (axis along y), with the nut bore wall >= 1.5 (R11).
  4. Keyed blade (7075 rib in a groove ground across the blade back, inboard of the contact zone): length needed.

    python docs/trigger_v3/trig03_options.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))

W = 6.6                         # blade width = nut thickness (D2)
T = 0.65                        # blade thickness
LIMIT_BOND, LIMIT_BEAR = 10.0, 250.0
N_PEAK = {517: 823.8, 600: 956.0}      # peak held N_ns at mu 0.30, N (simulated, r9c_runs.py, reproduced in TRIG-03.1)
MU = 0.30
HERTZ_HALF = 0.049              # half Hertz width, Ø3 on flat steel at 956 N over 6.6 (audit: 0.098 full)
BREAK = 0.05                    # smallest credible deburr on each mating corner of a wall (assumed)
T_BOND_MAX = 0.08               # D12: 0.05 +- 0.03
BORE_R = 1.525                  # Ø3.05 nut pivot bore
R11 = 1.5
TOOL_R = 1.05                   # Ø2 end mill, as the generator
BLADE_PROUD = 0.15              # blade face above the body land (0.65 - 0.50 pocket)
CLEAR = 0.05                    # 7075 above the blade's inboard top corner


def tip_step():
    F = MU * N_PEAK[600]
    rows = []
    for h in (0.15, 0.20, 0.22, 0.25, 0.274, 0.30, 0.35):
        flat = h - 2 * BREAK
        bear_flat = F / (W * flat) if flat > 0 else math.inf
        t_tip = T - h
        on_steel = HERTZ_HALF + t_tip + 0.10    # 45 deg spread truncated at the blade end, contact 0.1 from it
        bear_tip = N_PEAK[600] / (W * on_steel)
        rows.append({"h": h, "tip_t": round(t_tip, 3), "flat_mm": round(flat, 3),
                     "shoulder_bearing_all_drag_MPa": round(bear_flat, 1), "tip_bearing_end_of_slide_MPa": round(bear_tip, 1),
                     "both_ok": bear_flat <= LIMIT_BEAR and bear_tip <= LIMIT_BEAR})
    h_min_flat = F / (W * LIMIT_BEAR) + 2 * BREAK
    h_max_tip = T - (N_PEAK[600] / (W * LIMIT_BEAR) - HERTZ_HALF - 0.10)
    return rows, {"h_min_for_flat": round(h_min_flat, 3), "h_max_for_tip": round(h_max_tip, 3),
                  "window_exists": h_min_flat <= h_max_tip}


def land_room():
    """Blade inboard end limit s_in (from the latched contact, toward the pivot) in the current nut."""
    from px2_twin.sims.latch_contact import trigger_v3 as G
    cand = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text(encoding="utf-8"))
    p = {**G.DEFAULTS, **cand["parameters"]}
    L = G.derive(p)
    N, C, d = L["N"], L["C_ns"], L["d_ns"]
    t_in = np.array([d[1], -d[0]])
    t_in = t_in if np.dot(t_in, N - C) > 0 else -t_in
    s_N, h_N = float(np.dot(N - C, t_in)), float(np.dot(N - C, d))    # pivot in (s inboard, h toward the dowel)
    h_land = -BLADE_PROUD
    # side setup: cutter centre runs at h_land + TOOL_R; its edge must stay >= BORE_R + R11 from the pivot
    hc = h_land + TOOL_R
    s_c = s_N - math.sqrt((BORE_R + R11 + TOOL_R) ** 2 - (h_N - hc) ** 2)
    # the land is flat to s_c, then follows the cutter arc; blade top + CLEAR must stay under it
    rise = BLADE_PROUD + CLEAR
    s_in_max = s_c + math.sqrt(TOOL_R ** 2 - (TOOL_R - rise) ** 2)
    return {"pivot_s_h": [round(s_N, 3), round(h_N, 3)], "land_flat_to_s": round(s_c, 3),
            "blade_inboard_end_max_s": round(s_in_max, 3), "today_s_in": p["ns_blade_len_in_mm"],
            "contact_to_outboard_end": round(p["ns_R_periphery_mm"] - float(np.linalg.norm(C - N)) - 0.05, 4)}


def main():
    rows, win = tip_step()
    print("1. Tip step: shoulder flat (breaks 0.05 + 0.05) vs 7075 under the thinned tip, 600 N mu 0.30")
    for r in rows:
        print(f"   h {r['h']:.3f}: tip {r['tip_t']:.3f}, flat {r['flat_mm']:.3f} -> {r['shoulder_bearing_all_drag_MPa']} MPa; "
              f"tip at end of slide {r['tip_bearing_end_of_slide_MPa']} MPa; both <= 250: {r['both_ok']}")
    print(f"   flat needs h >= {win['h_min_for_flat']}, tip needs h <= {win['h_max_for_tip']}: window {win['window_exists']}")
    room = land_room()
    out = room["contact_to_outboard_end"]
    print("\n3. Room inboard in the current nut (side-milled land, R11 >= 1.5):", room)
    print("\n2. Bond alone (no wall credit), mu 0.30:")
    for s_in in (1.6, 2.4, room["blade_inboard_end_max_s"], 3.2, 3.55):
        A = (s_in + out) * W
        print(f"   s_in {s_in:.3f} (blade {s_in + out:.3f}): 517 N {MU * N_PEAK[517] / A:.2f} MPa, 600 N {MU * N_PEAK[600] / A:.2f} MPa")
    need = MU * N_PEAK[600] / LIMIT_BOND / W
    print(f"   bond alone <= 10 at 600 N needs blade >= {need:.3f} (s_in >= {need - out:.3f}); "
          f"with 15 % margin (8.5 MPa) >= {MU * N_PEAK[600] / 8.5 / W:.3f}")
    print("\n4. Keyed blade: groove across the blade back, 7075 rib in it, inboard of the contact zone")
    F = MU * N_PEAK[600]
    for rib_h, groove in ((0.35, 0.43), (0.40, 0.48)):
        flat = rib_h - T_BOND_MAX - 2 * BREAK
        print(f"   rib {rib_h} / groove {groove}: ligament {T - groove:.2f}, worst flat {flat:.2f} -> "
              f"{F / (W * flat):.0f} MPa (all drag)")
    seg_b = HERTZ_HALF + T + 0.05          # full-thickness blade under the 45 deg spread of the contact, + creep
    print(f"   contact zone kept on the floor to s = {seg_b:.2f}; rib 0.8; deep slot inboard of the rib >= 2.0 for "
          f"the Ø2 cutter in the edge setup -> s_in >= {seg_b + 0.8 + 2.0:.2f} (room: {room['blade_inboard_end_max_s']})")


if __name__ == "__main__":
    main()
