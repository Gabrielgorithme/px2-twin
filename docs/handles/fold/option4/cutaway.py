"""HANDLE-DESIGN-4: the lock laid open: left plate, left wood, stud and pad taken away, bolt drawn yellow, springs drawn in.
Same renderer as the other pictures (../render.py). -> pictures/cutaway.gif, cutaway_down.png, cutaway_folded.png
Run: python docs/handles/fold/option4/cutaway.py"""
import json
import math
import sys

import numpy as np
import trimesh

import shapes as S
from shapes import I

sys.path.insert(0, str(S.HERE.parent))
import render as R  # noqa: E402

TMP = I.ROOT / "scratch" / "opt4" / "cut"


def spring(y, a, b, r=2.2, wire=.35, turns=9):
    """Helix along the bolt from r = a to r = b, as a tube."""
    t = np.linspace(0, 1, turns * 14)
    d, n = np.array([S.D[0], 0, S.D[1]]), np.array([-S.D[1], 0, S.D[0]])
    o = np.array([S.P[0], y, S.P[1]])
    w = 2 * math.pi * turns * t
    pts = o + np.outer(a + (b - a) * t, d) + r * (np.outer(np.cos(w), n) + np.outer(np.sin(w), [0, 1, 0]))
    ph = np.linspace(0, 2 * math.pi, 9)
    return trimesh.creation.sweep_polygon(S.Polygon(np.c_[wire * np.cos(ph), wire * np.sin(ph)]), pts)


def main():
    TMP.mkdir(parents=True, exist_ok=True)
    des = json.loads((S.HERE / "design.json").read_text(encoding="utf-8"))
    gone = ("plate left", "wood left", "stud", "thumb pad", "yellow mark", "M5 1 left", "M5 2 left")
    ps = []
    for p in des["parts"]:
        if p["node"] in gone:
            continue
        p["mesh"] = str((S.HERE / p["mesh"]).as_posix())
        if p["node"] == "bolt":
            p["material"] = "iglidur"
        ps.append(p)
    for i, y in enumerate((-2.9, 2.9)):
        spring(y, S.WINDOW[0] + .4, S.DOWEL_R - S.DOWEL_D / 2 - .4).export(TMP / f"spring{i}.stl")
        ps.append({"mesh": f"spring{i}.stl", "material": "spring", "group": "moving"})
    des["parts"] = ps
    (TMP / "design.json").write_text(json.dumps(des), encoding="utf-8", newline="\n")
    cam = {"target": [-345, 0, -28], "dir": [-0.16, 1, -0.16], "dist": 1000, "fov": 15.5}
    R.CAMS["rear34"] = cam
    R.CAMS["latch_down"] = {"target": [-307, 0, -42], "dir": [-0.16, 1, -0.16], "dist": 600, "fov": 13}
    R.CAMS["latch_folded"] = {"target": [-366, 0, -12], "dir": [-0.16, 1, -0.16], "dist": 600, "fov": 13}
    R.render(TMP / "design.json", TMP, ["latch_down", "latch_folded"], True)
    out = S.HERE / "pictures"
    out.mkdir(exist_ok=True)
    for a, b in (("motion.gif", "cutaway.gif"), ("latch_down.png", "cutaway_down.png"), ("latch_folded.png", "cutaway_folded.png")):
        (out / b).write_bytes((TMP / a).read_bytes())


if __name__ == "__main__":
    main()
