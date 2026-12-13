"""DRY-FIX continuation 2: Tensioner rework for an unstopped dry fire (Gabriel 12-13 10:15: no stops, cam and
Tensioner rework only). TENS-ROOT2's exact OCC part (WL = today's design, CAD-A3) and linear TET10 model
(docs/tens_root/root_fe.py, clamp support, bearing + cable-height couple), with the wing and the lower root block
made thicker downward (z_wb: bottom face, today 12.9; the knob seat face) and optionally the nose round the
leg end grown. Per-kN stresses, scaled to DRY-LOADS' true dry-fire peaks (dry_loads.json, simulated).

    python docs/dryfire/dry_fix_tens.py <variant> <level>   -> docs/dryfire/dry_fix_tens.jsonl
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TR = ROOT / "docs" / "tens_root"
sys.path.insert(0, str(TR))
sys.path.insert(0, str(ROOT / "docs" / "tens_opt"))
import geom_occ  # noqa: E402
import root2  # noqa: E402
import root_fe  # noqa: E402

OUT = HERE / "dry_fix_tens.jsonl"
CASES = [dict(name="c brace", knob=root2.KC, d=root2.DC["brace"]),
         dict(name="c leg2 brace", knob=root2.K2, d=root2.DC["brace"]),
         dict(name="b brace", knob=root2.KB, d=root2.DB["brace"])]
WL = {**root2.ROOT_FIX, "nose_r": [7.45, 7.45, 9.45]}
VARIANTS = {
    "T0": dict(z_wb=12.9, geom=WL),                                            # today (TENS-ROOT2 WL)
    "T1": dict(z_wb=11.4, geom=WL),                                            # wing + lower block 1.5 mm thicker
    "T2": dict(z_wb=10.4, geom={**WL, "nose_r": [7.45, 7.45, 11.45]}),         # 2.5 mm thicker, nose R11.45 at L
    "T3": dict(z_wb=10.9, geom=WL),                                            # 2.0 mm thicker
    # T2's wing and the central plate + top root block 1.5 mm taller (top face z 23 -> 24.5): the root (plate bending
    # at the rear block's front face) did not move with the wing (T1, T2)
    "T4": dict(z_wb=10.4, z_ct=24.5, geom={**WL, "nose_r": [7.45, 7.45, 11.45]}),
    # Gabriel 12-13 11:50, card (a): the wing (and the lower block flush with it) 2.5 mm thicker, nothing else.
    # One dimension in his CAD (Boss-Extrude5 D1 5.0 -> 7.5); T2's nose R11.45 does not build in his Sketch10.
    "T5": dict(z_wb=10.4, geom=WL),
    # T5 + the leg-end round R10.45 (the largest his Sketch10 builds: D3 9.45 -> 10.45; R10.95 self-intersects)
    "T6": dict(z_wb=10.4, geom={**WL, "nose_r": [7.45, 7.45, 10.45]}),
}
# L1 balls: WLf's L1 centres (TENS-ROOT2) at the top face and the same xy on the new bottom face
BALLS_TOP = [[-201.12, 12.46, 18.18], [-218.06, 11.51, 18.47], [-203.63, 39.76, 18.0], [-215.51, 21.0, 18.0],
             [-187.76, 36.29, 18.0]]


def main(name, level):
    v = VARIANTS[name]
    geom_occ.Z_WB = v["z_wb"]
    geom_occ.Z_CT = v.get("z_ct", 23.0)
    root_fe.Z_BOT = v["z_wb"]
    root_fe.Z_MID = 0.5 * (root_fe.Z_TOP + v["z_wb"])  # cable stays at z 20: the couple's arm grows with the wing
    balls = []
    if level == 1:
        balls = [[x, y, z, 3.0, 0.3] for x, y, z in BALLS_TOP] + \
                [[x, y, v["z_wb"], 3.0, 0.3] for x, y, z in BALLS_TOP] + [[*root2.KL, 18.0, 4.0, 0.3]]
    tag = f"{name}|L{level}"
    job = dict(tag=tag, variant=name, z_wb=v["z_wb"], z_ct=v.get("z_ct", 23.0), level=level, geometry={"occ": v["geom"]}, knob=root2.KC,
               cases=CASES, h_root=0.6, balls=balls, support="clamp", out=str(OUT))
    r = root_fe.run(job)
    with open(OUT, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(r) + "\n")
    for n, c in r["cases"].items():
        print(tag, n, r["n_tet"], r["secs"], {k: (p[0]["vm"], p[0]["at"]) for k, p in c["regions"].items() if p},
              flush=True)
    print("mass_g_half_or_whole", geom_occ.mass_g(v["geom"], rho=2.81e-3), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
