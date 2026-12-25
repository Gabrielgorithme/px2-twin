"""STRETCH-TIDY step 5: does the bolt guide's wall margin move when the shot energy counts the strings' stretch?

BOLT-GUIDE-WALL-CAD's shots (margins.py: design bolts, the 154 gr row, the string low at the latch) on p2_sized at limb
E 37, once with the limbs' energy alone and once with the strings' too, judged on his wall today (1.98 mm).
    python docs/strings/STRETCH-TIDY/guide_energy.py      -> docs/strings/STRETCH-TIDY/guide_energy.json
Simulated on assumed inputs. Margin: least wall left beside the lifted bolt over the 1.35 mm guideline, less 0.05 mm machining.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from px2_twin.sims.bolt import guide_real as gr  # noqa: E402
from px2_twin.sims.bolt import guide_real_study as gs  # noqa: E402
from px2_twin.sims.draw_force import stretch  # noqa: E402


def main():
    G = gr.load()
    wall = np.maximum(G.wall(gs.XS), 0.0)
    x_held = float(gs.XS[wall > wall.max() - 0.01][0])
    C, seen, whole = None, [], stretch.stored_J
    try:                                        # the limbs' share, noted while the chain asks for the whole
        stretch.stored_J = lambda df, p: seen.append(float(p.U_J)) or whole(df, p)
        C = gs.BuildChain("p2_sized", 37.0, G)
    finally:
        stretch.stored_J = whole
    limb = seen[0] - seen[1]                    # latched, then brace: the order of E_shot's own line
    full = float(C.E_shot)
    B = {b.id: b for b in gs.design_bolts(C)}
    z0 = C.zs_cut
    out = {"label": __doc__.strip().splitlines()[-1], "E_limbs_only_J": limb, "E_with_strings_J": full, "wall_top_mm": float(wall.max()), "rows": []}
    for tag, i, z in [("regression" if k == "B154" else "design", k, None) for k in B] + [("string 24.93 at latch", "B190-short", 24.93)]:
        C.zs_cut = z0 if z is None else np.where(C.st_tr == 0.0, z, z0)
        r = {"case": tag, "bolt": i}
        for k, e in (("limbs_only", limb), ("with_strings", full)):
            C.E_shot = e
            row, gap, cov, tr = gs.poses(C, B[i], 0.1, "hold")
            q = gr.roll_out(wall, gs.XS, gap, cov, x_held)
            r[k] = {"v_mps": row["v_mps"], "nose_lift_mm": row["nose_lift_mm"], "margin_after_0.05_mm": q["margin"] - gs.TOL}
        out["rows"].append(r)
        print(r, flush=True)
    (HERE / "guide_energy.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
