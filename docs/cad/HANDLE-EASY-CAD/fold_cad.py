"""HANDLE-EASY-CAD: the whole fold (HANDLE-MILL-PLAN's fold.py, 47 positions, exact meshes) with the SAVED key, bow piece, long links, short link, body middle and both grip halves in place of the planned solids -> fold_cad.json. simulated, geometry.
The outer walnut is the planned one (halves.py): the knurl alone is a million triangles; the lever is the planned one (its solid there carries the button). Run: python fold_cad.py [reserve] [neck] [fold]"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "docs/handles/fold/mill/plan")]
import compare as K  # noqa: E402
import fold as F  # noqa: E402

CAD = ROOT / "scratch/easy_cad"
P = {k: np.array(v) for k, v in json.loads((CAD / "px2_after.json").read_text())["Preload"].items()}      # places read in PX2, frame B, handle down


def place(comp):
    """part's own frame -> the fold's frame: frame B, 21 lower, the handle's middle (y -0.05) at 0"""
    t = P["A. Handles-1/" + comp]
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = t[:9].reshape(3, 3).T, t[9:12] * 1e3 + [0, 0.05, -21.0]
    return T


HALF = np.array([[F.Q.M.X[0], 0, F.Q.M.Zv[0], F.Q.M.O[0]], [0, 1, 0, 0], [F.Q.M.X[1], 0, F.Q.M.Zv[1], F.Q.M.O[1]], [0, 0, 0, 1]], float)      # the halves' own frame, as halves.to_fold

SWAP = {"bone left": ("HandleBoneLeft", "HandleBoneLeft-1"), "bone right": ("HandleBoneRight", "HandleBoneRight-1"), "key": ("HandleKey", "HandleKey-1"), "bow piece": ("HandleBowPiece", "HandleBowPiece-1"), "long link left": ("HandleLinkLong_Left", "HandleLinkLong-1"), "long link right": ("HandleLinkLong_Right", "HandleLinkLong-2"),
        "short link": ("HandleLinkShort", "HandleLinkShort-1"), "body middle": ("HandleMiddle", "HandleMiddle-1")}

if __name__ == "__main__":
    f = HERE / "fold_cad.json"
    N, _ = F.parts()
    o = {"label": "simulated, exact meshes of the saved parts", "swapped": {}}
    for n, (step, comp) in SWAP.items():
        K.CAD = CAD
        m, v = K.solid(CAD / f"{step}.step")
        m.apply_transform(HALF if n.startswith("bone") else place(comp))
        q = F.C.W.A.man(m)
        o["swapped"][n] = {"volume_cad": round(q.volume(), 1), "volume_planned": round(N[n].volume(), 1), "cad_outside_planned": round((q - N[n]).volume(), 2), "planned_outside_cad": round((N[n] - q).volume(), 2)}
        print(n, o["swapped"][n], flush=True)
        N[n] = q
    C = F.C
    C.MOVES |= {n: ("bow piece", "short link", "long link left", "long link right", "body left", "body middle", "body right", "cheek left", "cheek right", "M6 left", "M6 right", "M6 middle") for n in ("bone left", "bone right")}
    C.MOVES |= {"lever": ("bone left", "wood left", "long link left", "key"), "long link left": ("body left", "cheek left", "key"), "long link right": ("body right", "cheek right", "key")}
    C.MOVES = {a: tuple(b for b in bs if b in N) for a, bs in C.MOVES.items() if a in N}
    for w in sys.argv[1:] or ("reserve", "neck", "fold"):
        o[w] = {"fold": F.every_pair, "reserve": F.reserve, "neck": F.neck}[w](N)
        print(w, json.dumps(o[w]), flush=True)
        f.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
