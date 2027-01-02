"""PLATE-BAR-FIT: cuts through the bar and the plate near the clash, as points in frame B -> scratch/pbf/<what>_<y>.npy.
    python docs/cad/PLATE-BAR-FIT/slice.py bar|plate_before|plate_after <y> ...      (bar: y 5 to 8 and -5 to -8 in steps of 0.5; plates: 6.5)
scratch/pbf/bar.step is SolidWorks' STEP of Tensioner.SLDPRT 6bccc96a; the places are those read in PX2.SLDASM on 2027-01-02."""
import sys
from pathlib import Path

import gmsh
import numpy as np

HERE, S = Path(__file__).resolve().parent, Path(__file__).resolve().parents[3] / "scratch/pbf"
what, ys = sys.argv[1], [float(v) for v in sys.argv[2:]]
gmsh.initialize(interruptible=False)
gmsh.option.setNumber("General.Terminal", 0)
o = gmsh.model.occ
t = o.importShapes(str(S / "bar.step" if what == "bar" else HERE / f"{what}.step"), highestDimOnly=True)
o.affineTransform(t, [1, 0, 0, -247.486682, 0, 0, -1, -0.05, 0, 1, 0, 22.999837] if what == "bar" else [0, 1, 0, -235.886735, 0, 0, -1, 7.5, -1, 0, 0, 0])
t, _ = o.intersect(t, [(3, o.addBox(-256, min(ys) - 1, 9, 62, max(ys) - min(ys) + 2, 14.5))])       # only the neighbourhood: quick cuts
for y in ys:
    a = [o.addPoint(x, y, z) for x, z in ((-255, 9.5), (-195, 9.5), (-195, 23.3), (-255, 23.3))]
    s = o.addPlaneSurface([o.addCurveLoop([o.addLine(a[i], a[(i + 1) % 4]) for i in range(4)])])
    r, _ = o.intersect([(2, s)], t, removeObject=True, removeTool=False)
    o.synchronize()
    P = []
    for f in r:
        for c in gmsh.model.getBoundary([f], oriented=False):
            u0, u1 = gmsh.model.getParametrizationBounds(1, c[1])
            P.append(gmsh.model.getValue(1, c[1], np.linspace(u0[0], u1[0], 150)).reshape(-1, 3))
    np.save(S / f"{what}_{y:+.2f}.npy", np.vstack(P))
gmsh.finalize()
