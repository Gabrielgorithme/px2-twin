"""HANDLE-DESIGN-1: the pictures. The shared renderer (../render.py: same cameras, light, size and names for all options) with
three additions that only this design needs: the bow's cheeks slimmed below z -5 (a proposal, see DESIGN.md), the red lock mark,
and a second motion with the left half and the left bar cheek cut open.

  python docs/handles/fold/option1/pictures.py            the eight stills + motion.gif + lock.gif -> pictures/
  python docs/handles/fold/option1/pictures.py rear34_down,side_down      only these stills
"""
import copy
import json
import math
import sys

import numpy as np
import trimesh
from shapely.geometry import Polygon

import hook as H  # noqa: F401  (puts ../ on the path)
import interface as I
import render as R

HERE = H.HERE
COVE_R, COVE_Z = 26.0, -5.0       # the cheeks' lower edge: one R26 round from z -5 down to the cut, 47 mm wide -> 30.4
R.PAGE = R.PAGE.replace("if (k === 'hand')", "if (k === 'mark') a = {hex:'#d01f1f', metalness:0, roughness:0.6};\n  if (k === 'hand')")


def cove(m, side):
    """What the slimming takes off one cheek."""
    a = np.linspace(0, math.radians(75), 60)
    y = 23.5 - COVE_R + COVE_R * np.cos(a)
    z = COVE_Z - COVE_R * np.sin(a)
    q = Polygon([(23.5, COVE_Z), *zip(y, z), (60, z[-1]), (60, COVE_Z)])
    t = trimesh.creation.extrude_polygon(q, 200)
    v = np.asarray(t.vertices)
    t = trimesh.Trimesh(np.c_[v[:, 2] - 400, side * v[:, 0], v[:, 1]], np.asarray(t.faces) if side < 0 else np.asarray(t.faces)[:, ::-1])
    if t.volume < 0:
        t.invert()
    m = trimesh.Trimesh(np.asarray(m.vertices), np.asarray(m.faces))
    m.merge_vertices(digits_vertex=4)
    return trimesh.boolean.difference([m, t], check_volume=False)


_write = R._write


def write(name, m, objs, **kw):
    if name in ("HandleLeft#1 cut", "HandleRight#1 cut"):
        m = cove(I.bow()[name[:-4]], 1 if "Left" in name else -1)
        m = trimesh.intersections.slice_mesh_plane(m, [0, 0, 1], [0, 0, I.CHEEK_CUT_Z])
    _write(name, m, objs, **kw)


R._write = write


def main(only=None, gifs=True):
    d = HERE / "model" / "design.json"
    out = HERE / "pictures"
    R.render(d, out, only, gifs)
    if not gifs:
        return
    # the lock at work: same bow, left half and left bar cheek cut away, camera of the latch pictures
    c = json.loads(d.read_text(encoding="utf-8"))
    c["parts"] = [p for p in c["parts"] if p["node"] not in ("half left", "lock mark", "bar cheek left", "lever pin", "M6x20 3")]
    for p in c["parts"]:
        if p["node"] == "tooth plate":
            p["material"] = "mark"
    f = HERE / "model" / "cutaway.json"
    f.write_text(json.dumps(c, indent=1) + "\n", encoding="utf-8", newline="\n")
    keep = copy.deepcopy(R.CAMS)
    R.CAMS["rear34"] = {"target": [-338, 0, -12], "dir": [-0.16, 0.97, 0.05], "dist": 400, "fov": 26}
    tmp = HERE / "pictures" / "lock"
    R.render(f, tmp, ["rear34_down", "rear34_folded"], True)
    R.CAMS.update(keep)
    for a, b in (("rear34_down.png", "cutaway_down.png"), ("rear34_folded.png", "cutaway_folded.png"), ("motion.gif", "lock.gif")):
        (tmp / a).replace(out / b)
    tmp.rmdir()


if __name__ == "__main__":
    a = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    main(a, a is None)
