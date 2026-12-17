"""SEAR-BUSH session 4: the detent wire against the eccentric bush's rim notch, old (straight 1.0 x 0.8 band) and
new (the band swept 40 deg), over the bush turn beta (down from the rear).

Geometry read from the CAD (A. Slider, 2026-12-16; frame B = A. Slider x + 141.3626):
- bush axis along y through B(-222.8967, 6.5), OD 3.25, bore R2.0 offset 0.20 toward the offset direction
  (-cos beta, -sin beta) in (x, z); notch zone y 11.7..12.5 (0.8 deep from the outer face y 12.5);
- wire: straight leg R0.25 along x at y 12.25, z 8.35, from x -224.6006 to -218.0006 (vertical leg at -218.0 is
  1.65 mm outside the bush OD);
- the bush's notch in its own frame (a toward the anchor at beta 0, b up at beta 0): old = band 1.3 <= b <= 2.3
  (the +b band; the -b band sits at the bottom and never meets the wire); new = that band swept 40 deg clockwise
  in (a, b), i.e. 1.3 <= p.n(t) <= 2.3 for some t in [0, 40 deg], n(t) = (sin t, cos t), with the R3.5 closure
  (outside the OD) and the far side bounded by the swept band's top line.

The wire lies wholly inside the notch zone in y, so the overlap is V = int w(z) L(z) dz with w the wire's chord in y
and L the length of x inside bush material at height z. Checked against the CAD's IInterferenceDetectionMgr volumes
(session 2 for the old notch, session 4 for the new one). Writes notch_sweep.json beside this file.
"""
import json
import math
from pathlib import Path

import numpy as np

XC, ZC = -222.8967, 6.5          # bush axis, frame B (CAD)
R_OD, R_BORE, OFF = 3.25, 2.0, 0.20
WIRE_Z, WIRE_R = 8.35, 0.25
WIRE_X0, WIRE_X1 = -224.6006, -218.0006
SWEEP = math.radians(40.0)


def in_notch(a, b, new):
    """Points (a, b) in the bush frame inside the +b notch (old band or the 40 deg sweep of it)."""
    if not new:
        return (b >= 1.3) & (b <= 2.3)
    r = np.hypot(a, b)
    th = np.arctan2(b, a)
    # anchor side of the band (p.t >= 0) and far side (p.t < 0), swept t in [0, SWEEP]
    with np.errstate(invalid="ignore"):
        lo = np.arcsin(np.clip(1.3 / r, -1, 1))
        hi = np.where(r > 2.3, np.arcsin(np.clip(2.3 / r, -1, 1)), math.pi / 2)
    # p.n(t) = r sin(th + t); band: th + t in [lo, hi] (anchor side) or [pi - hi, pi - lo] (far side)
    anchor = (th + SWEEP >= lo) & (th <= hi)
    far = (th + SWEEP >= math.pi - hi) & (th <= math.pi - lo)
    return (r >= 1.3) & (anchor | far)


def overlap(beta_deg, new, nz=161, nx=6601):
    be = math.radians(beta_deg)
    zs = np.linspace(WIRE_Z - WIRE_R, WIRE_Z + WIRE_R, nz)
    xs = np.linspace(WIRE_X0, WIRE_X1, nx)
    dx = xs[1] - xs[0]
    X, Z = np.meshgrid(xs, zs)
    px, pz = X - XC, Z - ZC                      # plate frame, relative to the bush axis
    # bush frame: rotate by -beta (the bush turned +beta, counter-clockwise in (x, z))
    a = px * math.cos(be) + pz * math.sin(be)
    b = -px * math.sin(be) + pz * math.cos(be)
    r = np.hypot(a, b)
    bore = np.hypot(a + OFF, b) < R_BORE         # bore centre at (-OFF, 0) in the bush frame
    mat = (r <= R_OD) & ~bore & ~in_notch(a, b, new)
    L = mat.sum(axis=1) * dx
    w = 2.0 * np.sqrt(np.clip(WIRE_R**2 - (zs - WIRE_Z) ** 2, 0, None))
    return float(np.trapezoid(w * L, zs))


def main():
    grid = [-8, -6, -5, -4, -2, 0, 5, 6.2, 10, 12, 15, 16.2, 20, 21.9, 22.8, 25, 26.22, 30, 35, 39, 40, 42, 44,
            45, 46, 47, 48, 50]
    rows = []
    for be in grid:
        rows.append({"beta_deg": be, "old_mm3": round(overlap(be, False), 4), "new_mm3": round(overlap(be, True), 4)})
    cad_old = {6.2: 0.0001, 16.2: 0.189, 21.9: 0.342, 22.8: 0.356, 26.22: 0.405}   # session 2, sum of pieces
    cad_new = {-8: 0.01695, -6: 0.00203, -5: 0.00003, -4: 0.0, 0: 0.0, 22.8: 0.0, 40: 0.0, 45: 0.0, 46: 0.0,
               47: 0.0021, 48: 0.0093, 50: 0.0398}                                    # session 4
    out = {"what": "detent wire vs EccentricBush rim, overlap volume (mm3) by bush turn beta (deg down from the rear)",
           "label": "CAD geometry (measured from the SolidWorks model), volumes by numeric integration; checked "
                    "against the CAD interference volumes",
           "rows": rows, "cad_old_session2": cad_old, "cad_new_session4": cad_new}
    Path(__file__).with_name("notch_sweep.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf8",
                                                            newline="\n")
    for r in rows:
        be = r["beta_deg"]
        print(f"{be:7.2f}  old {r['old_mm3']:.4f} (CAD {cad_old.get(be, '-')})  new {r['new_mm3']:.4f} "
              f"(CAD {cad_new.get(be, '-')})")


if __name__ == "__main__":
    main()
