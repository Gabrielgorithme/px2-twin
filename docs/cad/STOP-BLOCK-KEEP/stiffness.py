"""STOP-BLOCK-KEEP: does the clip change the block's stiffness? One coarse linear solve each, old and new block.

Back glued flat to the rigid bar (as the shot presses it), landing face pushed in 0.5 mm, free or gripped sideways; the
clip's own seat on the bar is left free or held (the two extremes). E 100 MPa, nu 0.48 (assumed): only the ratio is used.
    python docs/cad/STOP-BLOCK-KEEP/stiffness.py   ->  stiffness.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
from tools import fe  # noqa: E402
import shape as s  # noqa: E402


def back(lo, hi):
    """Faces on the bar's front plane between two corners."""
    return {"box": [[-0.1, lo[0] - 0.05, lo[1] - 0.05], [8.2, hi[0] + 0.05, hi[1] + 0.05]], "normal": [0, *s.N], "centroid": True}


def case(clip, grip, held, push=0.5):
    fix = [fe.fix(back(s.F0, s.F1)), fe.fix(fe.plane("z", 0.0), "z", value=push)]
    if grip:
        fix.append(fe.fix(fe.plane("z", 0.0), "xy"))
    if held:
        fix.append(fe.fix(back(s.F1, s.F)))
        fix.append(fe.fix({"box": [[-0.1, s.S[0] - 0.05, s.F[1] - 0.05], [8.2, s.F[0] + 0.05, s.S[1] + 0.05]],
                           "normal": [0, -s.U[0], -s.U[1]], "centroid": True}))
    name = f"stopblock_{'new' if clip else 'old'}_{'grip' if grip else 'free'}{'_held' if held else ''}_{round(push * 100)}"
    return dict(name=name, geometry={"py": "shape:build", "args": {"clip": clip}}, material={"E": 100.0, "nu": 0.48, "Sy": 50.0},
                fix=fix, h=0.5, converge=False)


rows = {"_label": "simulated, one density (h 0.5 mm); E and nu assumed, use the ratios only"}
for push in (0.5,):
    for grip in (False, True):
        old = None
        for clip, held in ((False, False), (True, False), (True, True)):
            r = fe.solve(case(clip, grip, held, push), quiet=True)
            aud = r.reaction_audit
            f = abs(aud["per_fix"]["FIX1"]["force_N"][2])
            old = old or f
            rows[r["name"]] = {"fe_key": r.key, "force_N": round(f, 1), "vs_old_pct": round(100 * (f / old - 1), 2)}
            print(r["name"], rows[r["name"]], flush=True)
(HERE / "stiffness.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8", newline="\n")
