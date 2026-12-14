"""TRIG-STOPS: release kinematics tables from the latch outlines (frame B, mm, deg; simulated geometry).

g(theta): string-centre x where the Ø3 string (centre z 25.0831, the CAD groove arm 9.0831, kept at that height)
          touches the opening nut, measured from its latched position; None once the string clears the horn.
p(theta): sear opening angle (deg, + = opening, = -twin sear angle) when the sear (|y| <= 3.33 + nose dowel, as the
          nut sees it) rests on the nut at nut opening angle theta (twin deg).
Outlines: docs/trigger_hw/hw_geom.py (TRIG-FIX sear, TRIG-NUT one-piece steel nut = the frozen NutV2 outline).
    python docs/trig_stops/geom_tables.py  -> docs/trig_stops/geom_tables.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "trigger_hw"))
import hw_geom as H  # noqa: E402
from shapely.geometry import Point  # noqa: E402
from shapely.ops import nearest_points  # noqa: E402

ZS, RS = 25.0831, 1.5           # string centre z (CAD groove centre, px2_twin latch_contact CAD_STRING_GROOVE_Z_B), Ø3
NUT_STOP = (-191.0, 20.2)       # TRIG-HW Ø2 stop pins (frame B)
SEAR_STOP = (-200.05, 14.44)
RHO_STEEL = 7.85e-6             # kg/mm3


def rg2(P, piv, h=0.03):
    minx, minz, maxx, maxz = P.bounds
    X, Z = np.meshgrid(np.arange(minx, maxx, h), np.arange(minz, maxz, h))
    ins = shapely.contains_xy(P, X.ravel(), Z.ravel())
    r2 = ((X.ravel() - piv[0]) ** 2 + (Z.ravel() - piv[1]) ** 2)[ins]
    return float(ins.sum() * h * h), float(r2.mean())


def main():
    N, S, Sn = H.nut_B(), H.sear_B(), H.sear_vs_nut_B()
    PN, PS = np.array(H.PIV["nut"]), np.array(H.PIV["sear"])
    Bpts = np.array(N.segmentize(0.01).exterior.coords)

    def g(th, xprev):
        c, s = math.cos(math.radians(-th)), math.sin(math.radians(-th))
        q = Bpts - PN
        q = np.c_[c * q[:, 0] - s * q[:, 1], s * q[:, 0] + c * q[:, 1]] + PN
        dz = q[:, 1] - ZS
        m = np.abs(dz) < RS
        xt = q[m, 0] - np.sqrt(RS ** 2 - dz[m] ** 2)
        xt = xt[xt >= xprev - 0.3]
        return float(xt.min()) if xt.size else None

    th_g, x_g = [], []
    xp = -183.5
    for th in np.arange(0.0, 40.0, 0.1):
        x = g(th, xp)
        if x is None:
            break
        th_g.append(round(float(th), 2)); x_g.append(x); xp = x
    x0 = x_g[0]

    def sear_open(th):
        n = H.place(N, "nut", th)
        lo, hi = -45.0, 2.03
        if not H.place(Sn, "sear", hi).intersects(n):
            return -hi
        for _ in range(32):
            m = 0.5 * (lo + hi)
            if H.place(Sn, "sear", m).intersects(n):
                hi = m
            else:
                lo = m
        return -lo
    th_p = [round(float(t), 2) for t in np.arange(0.0, 60.01, 0.1)]
    p = [sear_open(t) for t in th_p]

    # stop contact points (at the TRIG-HW static angles)
    n = H.place(N, "nut", 51.61)
    cn, _ = nearest_points(n.boundary, Point(NUT_STOP))
    s = H.place(S, "sear", -34.69)
    cs, _ = nearest_points(s.boundary, Point(SEAR_STOP))

    def lever(c, piv, pin):
        # moment arm of the contact normal (pin centre -> contact point) about the part pivot
        nx, nz = c.x - pin[0], c.y - pin[1]
        L = math.hypot(nx, nz); nx, nz = nx / L, nz / L
        rx, rz = c.x - piv[0], c.y - piv[1]
        return abs(rx * nz - rz * nx), math.hypot(rx, rz)
    an, rn = lever(cn, PN, NUT_STOP)
    as_, rs = lever(cs, PS, SEAR_STOP)
    An, rgn = rg2(N, PN)
    As, rgs = rg2(S, PS)
    out = {
        "provenance": "simulated geometry on the twin latch outlines (hw_geom.py); string kept at the groove height (assumed)",
        "string": {"z_B": ZS, "r": RS, "x0_B": x0, "theta_deg": th_g, "dx_mm": [x - x0 for x in x_g],
                   "theta_clear_deg": round(th_g[-1] + 0.1, 2)},
        "sear": {"theta_deg": th_p, "open_deg": p},
        "nut_stop": {"pin_B": NUT_STOP, "theta_deg": 51.61, "contact_B": [cn.x, cn.y], "arm_mm": an, "r_mm": rn},
        "sear_stop": {"pin_B": SEAR_STOP, "open_deg": 34.69, "contact_B": [cs.x, cs.y], "arm_mm": as_, "r_mm": rs},
        "nut_outline": {"area_mm2": An, "rg2_mm2": rgn},
        "sear_outline": {"area_mm2": As, "rg2_mm2": rgs},
    }
    (HERE / "geom_tables.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print("string clears horn at", out["string"]["theta_clear_deg"], "deg; dx", round(out["string"]["dx_mm"][-1], 3))
    print("nut stop arm", round(an, 3), "r", round(rn, 3), "| sear stop arm", round(as_, 3), "r", round(rs, 3))


if __name__ == "__main__":
    main()
