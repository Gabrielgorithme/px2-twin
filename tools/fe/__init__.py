"""tools/fe: the project's FE tool. CalculiX (C3D10, contact, plasticity) run on Winder or here, from one call.

How-to: docs/fe/CALCULIX.md. Units mm, N, MPa.

    from tools import fe
    r = fe.solve({"name": "beam", "geometry": {"box": [0, 0, 0, 100, 10, 10]}, "material": "7075-T6",
                  "fix": [fe.fix(fe.plane("x", 0))], "loads": [fe.force(fe.plane("x", 100), [0, 0, -100])]})
"""

from .api import Result, load, solve
from .case import MATERIALS, FEError, ball, bearing, box, contact, cyl, fix, force, plane, pressure, rot_inertia, tie
from .ccx import winder_ok
from .twin import describe, export_all, map_to_twin

__all__ = ["solve", "load", "Result", "FEError", "MATERIALS", "plane", "box", "cyl", "ball", "fix", "force", "pressure",
           "bearing", "rot_inertia", "contact", "tie", "map_to_twin", "export_all", "describe", "winder_ok"]
