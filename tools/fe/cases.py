"""tools/fe: the three closed-form checks (and examples of cases). Each function returns (case, closed form).

    cantilever: 100 x 10 x 10 steel beam, 100 N at the tip; tip deflection vs Timoshenko (bending + shear).
    kirsch:     quarter of a 100 x 200 x 1 plate with a d 10 hole in tension; Kt = 3.03 (d/W 0.1, Heywood), 3.0 at d/W 0.
    hertz:      steel cylinder R 10 pressed on a steel block, plane strain (half model); peak pressure vs Hertz
                p0 = sqrt(P' E* / (pi R)) at the line load P' read from the reaction.
    tie:        two parallel steel bars 100 x 10 x 10, both clamped at x 0, their free ends tied (fe.tie), 1000 N
                along x on one end: each bar carries half, end displacement F L / (2 E A).
"""

from __future__ import annotations

import math

from .case import MATERIALS, box, contact, cyl, fix, force, plane, pressure, tie


def cantilever():
    E, nu = MATERIALS["steel"]["E"], MATERIALS["steel"]["nu"]
    L, b, P = 100.0, 10.0, 100.0
    I = b**4 / 12.0
    G = E / (2 * (1 + nu))
    delta = P * L**3 / (3 * E * I) + P * L / (5.0 / 6.0 * G * b * b)
    case = dict(name="check_cantilever", geometry={"box": [0, 0, 0, L, b, b]}, material="steel", h=2.0,
                fix=[fix(plane("x", 0))], loads=[force(plane("x", L), [0, 0, -P])], converge=False, allowable=500.0)
    return case, dict(tip_uz=-delta)


def kirsch_geo(gmsh, W=100.0, L=200.0, d=10.0, t=1.0):
    occ = gmsh.model.occ
    r = occ.addRectangle(0, 0, 0, L / 2, W / 2)
    h = occ.addDisk(0, 0, 0, d / 2, d / 2)
    occ.cut([(2, r)], [(2, h)])
    occ.synchronize()
    occ.extrude(gmsh.model.getEntities(2), 0, 0, t)


def kirsch():
    W, L, d, t, s = 100.0, 200.0, 10.0, 1.0, 100.0
    case = dict(name="check_kirsch", geometry={"py": "tools.fe.cases:kirsch_geo"}, material="steel", h=4.0, h_peak=0.15,
                refine=[dict(at=[0, d / 2, 0.5], r=1.5, h=0.4)], allowable=1000.0,
                fix=[fix(plane("x", 0), "x"), fix(plane("y", 0), "y"), fix(plane("z", 0), "z")],
                loads=[pressure(plane("x", L / 2), -s)], peak_in={"ball": [0, d / 2, 0.5, 2.0]})
    dW = d / W
    kt = (2 + (1 - dW) ** 3) / (1 - dW)
    return case, dict(sigma=s, kt_finite=kt, kt_inf=3.0, at=[0.0, d / 2])


def hertz_geo(gmsh, R=10.0, t=0.6, B=20.0):
    occ = gmsh.model.occ
    occ.addBox(0, -B, 0, B, B, t)                         # body 0: the block, top face y = 0
    c = occ.addCylinder(0, R, 0, 0, 0, t, R)              # body 1: quarter cylinder x >= 0, y <= R
    q = occ.addBox(0, 0, 0, R, R, t)
    occ.intersect([(3, c)], [(3, q)])


def hertz(delta=0.012, h_c=0.06, t=0.4):
    R = 10.0
    st = MATERIALS["steel"]
    near = box([0, -0.01, -1], [1.5, 0.2, t + 1])          # contact surfaces only where they can touch (a ~ 0.3 mm)
    case = dict(name="check_hertz", geometry={"py": "tools.fe.cases:hertz_geo", "args": {"t": t}}, material="steel",
                h=2.0, curvature=40, refine=[dict(at=[0, 0, t / 2], r=0.8, h=h_c)], converge=False, allowable=2000.0,
                fix=[fix(plane("x", 0), "x"), fix(plane("z", 0), "z"), fix(plane("z", t), "z"),
                     fix(plane("y", -20.0), "y"), fix(plane("y", R, body=1), "y", value=-delta)],
                contacts=[contact({**cyl([0, R, 0], [0, 0, 1], R, body=1, tol=0.02), "box": near["box"]},
                                  {**plane("y", 0, body=0), "box": near["box"]}, mu=0.0)],
                first_inc=0.5)
    Es = st["E"] / (2 * (1 - st["nu"] ** 2))
    return case, dict(R=R, t=t, E_star=Es, p0=lambda P_per_mm: math.sqrt(P_per_mm * Es / (math.pi * R)),
                      a=lambda P_per_mm: math.sqrt(4 * P_per_mm * R / (math.pi * Es)))


def lame_geo(gmsh, ri=5.0, ro=10.0, t=1.0):
    occ = gmsh.model.occ
    occ.cut([(3, occ.addCylinder(0, 0, 0, 0, 0, t, ro))], [(3, occ.addCylinder(0, 0, -1, 0, 0, t + 2, ri))])
    occ.synchronize()


def lame(p=100.0):
    """Thick tube ri 5, ro 10, plane strain, internal pressure p, outer face held radially only (fix(..., cyl=...)):
    the check of the cylindrical holds. u_r(ri) = C2 (1/ri - ri/ro^2), C2 = p / (k (1/ro^2 + (1 - 2 nu)/ri^2))."""
    ri, ro, t = 5.0, 10.0, 1.0
    st = MATERIALS["steel"]
    E, nu = st["E"], st["nu"]
    k = E / ((1 + nu) * (1 - 2 * nu))
    ax = [[0.0, 0.0, 0.0], [0.0, 0.0, 1.0]]
    outer = cyl([0, 0, 0], [0, 0, 1], ro, tol=0.02)
    case = dict(name="check_lame", geometry={"py": "tools.fe.cases:lame_geo"}, material="steel", h=0.6, curvature=0,
                converge=False, allowable=1000.0,
                fix=[fix(outer, "x", cyl=ax), fix({**outer, "box": [[9.5, -0.5, -1], [10.5, 0.5, 2]], "centroid": True}, "y", cyl=ax),
                     fix(plane("z", 0), "z"), fix(plane("z", t), "z")],
                loads=[pressure(cyl([0, 0, 0], [0, 0, 1], ri, tol=0.02), p)])
    C2 = p / (k * (1 / ro**2 + (1 - 2 * nu) / ri**2))
    return case, dict(ri=ri, ro=ro, ur_inner=C2 * (1 / ri - ri / ro**2))


def two_bars_geo(gmsh, L=100.0, b=10.0, gap=10.0):
    occ = gmsh.model.occ
    occ.addBox(0, 0, 0, L, b, b)                          # body 0
    occ.addBox(0, b + gap, 0, L, b, b)                    # body 1
    occ.synchronize()


def tied_bars():
    E = MATERIALS["steel"]["E"]
    L, b, F = 100.0, 10.0, 1000.0
    end0 = plane("x", L, body=0)
    end1 = plane("x", L, body=1)
    case = dict(name="check_tie", geometry={"py": "tools.fe.cases:two_bars_geo"}, material="steel", h=2.5,
                fix=[fix(plane("x", 0))], loads=[force(end0, [F, 0, 0])], ties=[tie(end0, end1)],
                converge=False, allowable=500.0)
    return case, dict(ux=F * L / (2 * E * b * b))
