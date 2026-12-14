"""tools/fe adaptive-refinement checks (FE-AUTOREF): cases with no hand-placed refinement.

Kept apart from cases.py so the closed-form checks' cache keys (their py geometry hashes cases.py) do not change.

    step_fillet: half of a stepped flat bar in tension, D 60 / d 40, shoulder fillet r 5, thickness 1 (plane stress).
                 Peterson (Pilkey, chart 3.1 curve fit, t/r = 2, 2t/D = 1/3): Kt = 2.09 on the narrow section.
    step_sharp:  the same bar with a sharp step (r = 0): the re-entrant corner is singular, stress ~ r^-0.46.
"""

from __future__ import annotations

import math

from .case import fix, plane, pressure


def step_geo(gmsh, D=60.0, d=40.0, r=5.0, t=1.0, Lw=60.0, Ln=80.0):
    occ = gmsh.model.occ
    w = occ.addRectangle(0, 0, 0, Lw, D / 2)
    n = occ.addRectangle(Lw - 1.0, 0, 0, Ln + 1.0, d / 2)
    parts = [(2, n)]
    if r > 0:
        sq = occ.addRectangle(Lw, d / 2, 0, r, r)
        dk = occ.addDisk(Lw + r, d / 2 + r, 0, r, r)
        fil, _ = occ.cut([(2, sq)], [(2, dk)])
        parts += fil
    occ.fuse([(2, w)], parts)
    occ.synchronize()
    occ.extrude(gmsh.model.getEntities(2), 0, 0, t)
    occ.synchronize()


def peterson_flat_shoulder_tension(D: float, d: float, r: float) -> float:
    """Kt of a stepped flat bar in tension (shoulder fillet), Peterson's SCF (Pilkey) chart 3.1 curve fit,
    valid 0.1 <= t/r <= 2, t = (D - d) / 2; nominal stress on the narrow section."""
    t = (D - d) / 2.0
    q = t / r
    s = math.sqrt(q)
    C1 = 1.007 + 1.000 * s - 0.031 * q
    C2 = -0.114 - 0.585 * s + 0.314 * q
    C3 = 0.241 - 0.992 * s - 0.271 * q
    C4 = -0.134 + 0.577 * s - 0.012 * q
    x = 2.0 * t / D
    return C1 + C2 * x + C3 * x**2 + C4 * x**3


def step_fillet(r=5.0, name="check_step_fillet"):
    D, d, t, Lw, Ln, s = 60.0, 40.0, 1.0, 60.0, 80.0, 100.0
    case = dict(name=name, geometry={"py": "tools.fe.adapt_cases:step_geo", "args": {"r": r}}, material="steel",
                h=5.0, allowable=1000.0,
                fix=[fix(plane("x", 0), "x"), fix(plane("y", 0), "y"), fix(plane("z", 0), "z")],
                loads=[pressure(plane("x", Lw + Ln), -s)],
                peak_in={"box": [[Lw - 2.0, d / 2 - 2.0, -1.0], [Lw + 12.0, d / 2 + 8.0, t + 1.0]]})
    kt = peterson_flat_shoulder_tension(D, d, r) if r > 0 else math.inf
    return case, dict(sigma=s, kt=kt)


def step_sharp():
    return step_fillet(r=0.0, name="check_step_sharp")
