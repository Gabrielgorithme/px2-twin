"""TENS-BAR-CAD: the sculpted part of the approved bar as one plain solid, for his CAD (his part's own axes, mm). Outside SolidWorks: PYTHONPATH=scratch/ocp python docs/cad/TENS-BAR-CAD/skin.py
From docs/tens_topo/result/Tensioner_final.step: everything in front of the mount (x > 21.8), its own surfaces untouched; the knob holes, the two tapped holes and the cross screw's hole are closed
(each surface simply runs on across its hole), so that his own sketches cut them again in SolidWorks. The window stays: lines and arcs would be up to 0.09 off it. Writes Skin_Arms.step."""
import sys
from pathlib import Path

import build123d as b
from nanocct.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeSolid, BRepBuilderAPI_Sewing
from nanocct.BRep import BRep_Tool
from nanocct.ShapeFix import ShapeFix_Solid
from build123d.topology.utils import TopoDS

JOINT = 21.8
HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / "tens_topo/result/Tensioner_final.step"
ALL = (-99, 99)
HOLES = [(49.8, 64.2, *ALL, 31.3, 45.8), (49.8, 64.2, *ALL, -45.8, -31.3), (25.0, 27.7, *ALL, -1.3, 1.3), (33.7, 36.3, *ALL, -1.3, 1.3), (18.9, 23.3, -7.5, -3.1, -10.3, 10.3)]      # knobs, taps, cross screw: x, y, z


def in_hole(s):
    q = s.bounding_box()
    return any(all(h[2 * i] < a and c < h[2 * i + 1] for i, (a, c) in enumerate(zip(q.min, q.max))) for h in HOLES)


def filled(s):
    sew, gone = BRepBuilderAPI_Sewing(1e-4), 0
    for f in s.faces():
        if in_hole(f):
            gone += 1
            continue
        inner = [w for w in f.inner_wires() if not in_hole(w)]
        if len(inner) != len(f.inner_wires()):
            m = BRepBuilderAPI_MakeFace(BRep_Tool.Surface_s(f.wrapped), f.outer_wire().wrapped, True)
            for w in inner:
                m.Add(w.wrapped)
            assert m.IsDone()
            f = b.Face(m.Face())
        sew.Add(f.wrapped)
    sew.Perform()
    sh = b.Shell(TopoDS.Shell(sew.SewedShape()))
    x = ShapeFix_Solid(BRepBuilderAPI_MakeSolid(sh.wrapped).Solid())
    x.Perform()
    print("hole faces out", gone, "free edges", sew.NbFreeEdges())
    return b.Solid(x.Solid())


if __name__ == "__main__":
    s = b.import_step(str(SRC)).solids()[0]
    joint = [q.min.X for q in (f.bounding_box() for f in s.faces()) if q.size.X < 1e-3 and 24 < q.min.X < 25]
    J = s.vertices().filter_by(lambda v: abs(v.X - 24.887) < 2e-3)
    JX = sum(v.X for v in J) / len(J)
    print("joint x", JX, min(v.X for v in J), max(v.X for v in J), joint[:2])
    t = filled(s)
    print("filled valid", t.is_valid, "mm3", t.volume, s.volume)
    a = t & b.Pos(JOINT + 100, 0, 0) * b.Box(200, 200, 200)
    a = a.solids()
    print("arms", len(a), [(x.is_valid, round(x.volume, 2), len(x.faces())) for x in a], a[0].bounding_box())
    out = HERE / "Skin_Arms.step"
    b.export_step(a[0], str(out))
    out.write_bytes(out.read_bytes().replace(b"\r\n", b"\n"))
