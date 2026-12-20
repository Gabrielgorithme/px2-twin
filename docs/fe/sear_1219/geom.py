"""FE-SEAR-1219: the sear as Gabriel's CAD holds it on 12-20 (SEAR-CAD's flat stop lug, two 7075-T6 halves), in frame B.

Source: docs/fe/inputs/Sear_2026-12-20.step, a byte copy of CAD-RESYNC-1219's read-only STEP export of
Components/Sear.SLDPRT (SHA-256 65772b22...; STEP SHA-256 2bab70a7..., docs/cad/CAD-RESYNC-1219/sw_export_2026-12-20.json),
two bodies "Combine foot R1.5 +Y" 471.4734 mm3 and "-Y" 476.0552 mm3.
Frame: the sear model frame -> frame B at the twin's export pose (px2_2026-12-20 Sear#1): CAD-RESYNC-1219's
B(x, z) = pivot - (x_m, y_m), y_B = 5.25 - z_m, then turned 2.7908 deg about the pivot axis: a rigid fit of the STEP's
232 B-rep vertices onto the twin's Sear#1 vertices (all 232 within 1 um after the fit, median 0.007 um; FE-SEAR-1219,
scratch fit). The angle is the CAD's own placement of the sear in the assembly.
The two halves are fused into one body (their split faces bonded: under the symmetric latched load this is the
symmetry-plane condition SEAR-CAD's half models used, here with each half's own outline; the halves differ by up to
1.4 mm at the nose arm's layer step).
Labels: geometry measured (CAD STEP).
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STEP = ROOT / "docs" / "fe" / "inputs" / "Sear_2026-12-20.step"
STEP_SHA256 = "2bab70a7d77d961f4c03f30593c5de5eec36fe3a8d416ff228202f3f29003c3c"
PS = (-195.4327, 9.5901)
FIT_DEG = 2.7907889
FIT_T = (-195.432737, 5.249998, 9.590099)


def geo(gmsh, fuse=True):
    occ = gmsh.model.occ
    vols = [d for d in occ.importShapes(str(STEP)) if d[0] == 3]
    c, s = math.cos(math.radians(FIT_DEG)), math.sin(math.radians(FIT_DEG))
    occ.affineTransform(vols, [-c, -s, 0.0, FIT_T[0],
                               0.0, 0.0, -1.0, FIT_T[1],
                               s, -c, 0.0, FIT_T[2]])
    if fuse and len(vols) > 1:
        occ.fuse(vols[:1], vols[1:])
    occ.synchronize()
