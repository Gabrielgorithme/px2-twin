"""tools/fe: the project's FE tool. CalculiX (C3D10, contact, plasticity) run on Winder or here, from one call.

How-to: docs/fe/CALCULIX.md. Units mm, N, MPa.

    from tools import fe
    r = fe.solve({"name": "beam", "geometry": {"box": [0, 0, 0, 100, 10, 10]}, "material": "7075-T6",
                  "fix": [fe.fix(fe.plane("x", 0))], "loads": [fe.force(fe.plane("x", 100), [0, 0, -100])]})
"""

from .api import Result, build_reaction_audit, check_convergence, checkpoint_solve, load, solve
from .case import (
    MATERIALS,
    FEError,
    ball,
    bearing,
    box,
    case_key,
    contact,
    cyl,
    fix,
    fix_field,
    force,
    is_cached,
    nodes,
    plane,
    point,
    pressure,
    rot_inertia,
    stabilize,
    stabilize_321,
    tie,
)
from .ccx import winder_ok
from .twin import describe, export_all, fe_surface, manifest_entries, map_to_twin, mask_not_converged

__all__ = [
    "solve", "load", "Result", "FEError", "MATERIALS",
    "plane", "box", "cyl", "ball", "point",
    "fix", "nodes", "fix_field", "stabilize", "stabilize_321",
    "force", "pressure", "bearing", "rot_inertia", "contact", "tie",
    "case_key", "is_cached", "check_convergence", "checkpoint_solve", "build_reaction_audit",
    "map_to_twin", "export_all", "fe_surface", "describe", "mask_not_converged", "manifest_entries", "winder_ok",
]
