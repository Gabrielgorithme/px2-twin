"""FE-RISER loads: limb-root reactions on the riser parts, taken from the existing sims (never re-derived).

Sources (all `simulated` unless marked):
* Bending pair at the root, per limb (STR-10 two-support root on the STR-03 pick, as-drawn R100 crown):
  docs/strings/clamp_edge_pick_results.json, results asis_E35 / asis_E40, states brace / full / rear_stop
  (px2_twin/sims/draw_force/root.py via px2_twin/sims/string_opt/clamp_edge.py, STR-08).
  crown_R  = CylLimbRetainer crown on the limb's compression (-n) face; the limb pushes the retainer along -n.
  rear_R   = RearLimbHolder flat on the limb's tension (+n) face; the limb pushes the holder along +n.
* Axial push of the limb along -s (root.py: "axial reaction assumed at the butt, s = -58"): half the tip-clamp
  force of one cam (two limbs per cam).
  - static full draw: BAL-04 "tip clamp axial 663.8 N" (draw_force, E35), docs/handoffs/BAL-04.md section 2;
  - brace: DRY-PAST case (b) brace pose axial_clamp_N 68.87 N (docs/twin/DRY-PAST/dry_past.json);
  - 154 gr shot peak: BAL-04 clamp 1407 N (lumped, E35), at the release snap, before the bow moves;
  - dry fire: DRY-PAST case (b) EA 300 kN tip on limb 3789 N (docs/handoffs/DRY-PAST.md), at the past-brace pose.
  E35 values go to E40 by the exact E scaling of draw_force (forces proportional to E at fixed geometry).
* Why the bending pair of the shot peak and the dry fire is not scaled up: the root moment follows the limb's
  curvature (M = 2 E I eps / t). At the release snap the limbs have not moved yet (BAL-04: "the axle and clamp
  peaks come in the first milliseconds, before the bow has moved"), so the pair stays the full-draw pair; after
  departure the root strain never exceeds the full-draw strain (BAL-04 section 1: largest same-sign strain after
  departure 0.30 % against 0.770 %). The extra tip load is along the limb and goes into the butt. In the dry fire
  the peak (DRY-PAST b) is at beta -5.93 mm, 6 mm past brace, where the static limb is less bent than at brace:
  the brace pair bounds it. `assumed` model choice, recorded in docs/handoffs/FE-RISER.md Decisions.

Frame (root.py, CAD-09 limb_root): per left limb s along the root axis at 15.000 deg in B from the clamp point
B(-286.43, 72.74), n = s rotated +90 deg. Right limbs: mirror y.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
CLAMP_EDGE = REPO / "docs" / "strings" / "clamp_edge_pick_results.json"
DRY_PAST = REPO / "docs" / "twin" / "DRY-PAST" / "dry_past.json"

CLAMP_PT = (-286.43, 72.74)
ANG = math.radians(15.0)
T0 = (math.cos(ANG), math.sin(ANG), 0.0)
N0 = (-math.sin(ANG), math.cos(ANG), 0.0)
POST_S, POST_N = 15.3429, -7.00  # CylLimbRetainer post axis (crown apex n -2.15 = -7.00 + 4.85)
CROWN_APEX_N = -2.15
REAR_FLAT_N, REAR_FLAT_S = 2.5, (-56.3, -43.0)
BUTT_S = -58.0
LIMB_T = 5.0

# limb z bands (twin 12-04, '25mm Limb#1..4' nodes: the STR-03 30 mm limb in the CAD)
Z_UPPER = (30.0, 60.0)
Z_LOWER = (-13.2, 16.8)

# tip-clamp force of one cam (both limbs), N, with its E and source
CLAMP_N = {
    "brace": (68.87191, 35.0, "DRY-PAST case (b) brace pose axial_clamp_N (dry_past.json cases.b.poses[0])"),
    "full": (663.8, 35.0, "BAL-04 static full draw 'tip clamp axial 663.8 N' (draw_force, E35)"),
    "rear_stop": (688.7, 35.0, "BAL-04 static rear stop 'clamp 688.7 N' (draw_force, E35)"),
    "shot_154gr": (1407.0, 35.0, "BAL-04 154 gr lumped shot peak 'tip-on-limb 1407 N' (E35)"),
    "dry_fire_EA300_b": (3789.0, 35.0, "DRY-PAST case (b) EA 300 kN peak 'tip on limb 3789 N'"),
}


def B(s: float, n: float, z: float = 0.0) -> list[float]:
    """Left-limb root frame (s, n) -> frame B (x, y, z)."""
    return [CLAMP_PT[0] + s * T0[0] + n * N0[0], CLAMP_PT[1] + s * T0[1] + n * N0[1], z]


def root_pair(state: str, e_gpa: float) -> dict:
    """Per-limb crown / rear reactions (N) and contact abscissae from the STR-08 as-drawn pick results."""
    d = json.loads(CLAMP_EDGE.read_text(encoding="utf-8"))
    st = d["results"][f"asis_E{int(e_gpa)}"]["states"][state]
    return dict(crown_N=float(st["crown_R_N_per_limb"]), rear_N=float(st["rear_R_N_per_limb"]),
                crown_s=float(st["crown_s"]), strain_root_pct=float(st["strain_root_pct"]),
                source=f"docs/strings/clamp_edge_pick_results.json results.asis_E{int(e_gpa)}.states.{state}")


def axial_per_limb(event: str, e_gpa: float) -> tuple[float, str]:
    """Half the cam's clamp force. Static states scale exactly with E; the dry fire (DRY-PAST, a dynamic peak on the
    pick at its own E) is taken as published, not scaled (assumed)."""
    v, e_ref, src = CLAMP_N[event]
    if event.startswith("dry_fire") or e_gpa == e_ref:
        return 0.5 * v, src + (" (not E-scaled)" if event.startswith("dry_fire") else "")
    return 0.5 * v * e_gpa / e_ref, src + f", x {e_gpa:g}/{e_ref:g} (E scaling)"


def load_cases() -> dict:
    """The FE-RISER load cases, per limb, E40 (the hard-limit E) and E35 for reference."""
    out = {}
    spec = (
        # name, case_group, bending pair (state), axial event, why
        ("brace_E40", "brace", "brace", "brace", "static brace"),
        ("latched_E40", "latched", "full", "full", "full draw on the nut (STR-03: latched = full draw)"),
        ("rear_stop_E40", "latched", "rear_stop", "rear_stop", "cocking peak at the rear stop (hooks)"),
        ("shot_154gr_E40", "shot_peak", "full", "shot_154gr",
         "release snap: full-draw bending pair (limb not yet moved) + 154 gr clamp peak along the limb"),
        ("dry_fire_EA300_E40", "dry_fire", "brace", "dry_fire_EA300_b",
         "DRY-PAST (b) EA 300 peak 6 mm past brace: brace pair bounds the bending, 3789 N tip push along the limb"),
    )
    for e in (40.0, 35.0):
        for name, grp, st, ev, why in spec:
            nm = name.replace("E40", f"E{int(e)}")
            pair = root_pair(st, e)
            ax, ax_src = axial_per_limb(ev, e)
            out[nm] = dict(name=nm, case_group=grp, E_GPa=e, why=why, **pair, axial_N=ax, axial_source=ax_src,
                           clamp_N_cam=2.0 * ax)
    return out


if __name__ == "__main__":
    for k, v in load_cases().items():
        print(f"{k:22s} crown {v['crown_N']:7.1f}  rear {v['rear_N']:7.1f}  axial {v['axial_N']:7.1f} N  "
              f"crown_s {v['crown_s']:.2f}  strain {v['strain_root_pct']:.3f} %")
