"""The strip's saved shape as closed mesh, made outside SolidWorks from its STEP exports: the print file (configuration Print) and the pressed shape for the clash check.
python docs/cad/HANDLE-REAR-CAD/seal_stl.py"""
import sys
from pathlib import Path

import build123d as b
import trimesh

R = Path(__file__).resolve().parents[3]


def mesh(f):
    s = b.import_step(f)
    assert len(s.solids()) == 1, len(s.solids())
    v, t = s.solids()[0].tessellate(.01, .15)
    m = trimesh.Trimesh([(p.X, p.Y, p.Z) for p in v], t)
    m.merge_vertices(digits_vertex=4)
    m.update_faces(m.nondegenerate_faces())
    print(Path(f).name, "closed", m.is_watertight, "mm3", round(m.volume, 2), "exact", round(s.volume, 2), "box", m.bounds.round(2).tolist())
    assert m.is_watertight
    return m


out = Path(sys.argv[1]) if len(sys.argv) > 1 else R / "scratch/rear"
mesh(R / "scratch/cad/HandleSeal_Print.step").export(out / "HandleSeal_print.stl")
m = mesh(R / "scratch/cad/HandleSeal_InBow.step")
m.apply_translation([-300, -.05, -3.474])
m.export(R / "scratch/rear/drawn/HandleSeal.stl")
