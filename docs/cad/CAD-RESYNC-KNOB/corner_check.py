"""CAD-RESYNC-KNOB: why the bar's rear corner reads 322 MPa with knob B (KNOB-B-CHECK) and 357 in the solve behind the Effort row of 30 December.
TENSIONER-EDGE-CAD's own submodels (joint.py: same boxes, same 0.25 mm), driven here by knob B's solves. Simulated, 5050 N, one density. Small: on this PC.

    python docs/cad/CAD-RESYNC-KNOB/corner_check.py      -> corner_check.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
import numpy as np  # noqa: E402

from docs.dryfire.parts import chamfer as C  # noqa: E402

T, DS, G = C.T, C.DS, C.G
SHAPE = dict(C.NOW, step="docs/cad/TENSIONER-EDGE-CAD/Tensioner_drawn.step")
SUB = {"rear_top": ([-219.2, 12.86, 22.0], [-224.3, 6.0, -213.0, 19.0]), "low_edge": ([-219.5, 11.8, 17.4], [-224.3, 6.0, -213.0, 19.0]), "root_rear": C.SUB["root_rear"]}
KEYS = {"P, coarse": "f72e4d72a1485efa", "P_fine": "c56f16834d2d846d"}


def main():
    from tools import fe
    old = json.loads((REPO / "docs/cad/TENSIONER-EDGE-CAD/fe.json").read_text(encoding="utf-8"))["joint_contact_5050N_new_shape"]["sub"]
    out = {"label": "simulated, 5050 N, one density (0.25 mm)", "M8 knob, 30 December": {k: old[k]["0.25"][:2] for k in SUB}}
    for n, key in KEYS.items():
        row = {}
        for k, (at, box) in SUB.items():
            with C.new_wing(SHAPE):
                planes = DS.cuts(box)
            fix = [fe.fix(fe.plane(a, v), "y") if abs(v - G.Y_SYM) < 1e-9 else fe.fix_field(fe.plane(a, v), key) for a, v in planes]
            r = fe.solve(dict(name=f"KNOBCORNER_{key[:4]}_{k}", material=T.case("x", **C.DR.BASE)["material"][0], fix=fix, loads=[], h=1.2, refine=[dict(at=at, r=1.5, h=0.25)], curvature=0,
                              peak_in={"ball": [*at, 2.5]}, converge=False, second_order_linear=1, high_order_optimize=0,
                              geometry={"py": "docs.dryfire.parts.chamfer:sub_build", "cache_tag": "c1", "args": {"box": box, "shape": SHAPE, "sha": C.sha(SHAPE)}}), where="local", timeout_s=900, quiet=True)
            f = np.load(DS.CACHE / r["key"] / "fields.npz")
            row[k] = T.top(f["nodes"], f["vm"], np.linalg.norm(f["nodes"] - at, axis=1) < 2.0, 1)[0]
        out[n] = row
        print(n, row, flush=True)
    (HERE / "corner_check.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, default=float))


main()
