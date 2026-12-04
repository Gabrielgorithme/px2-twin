"""TWIN-6: request limits and the no-physics rule of px2_twin/twin/service.py (fast, no solve)."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from px2_twin.twin.build import load_definition
from px2_twin.twin.service import EA_KN_ALLOWED, validate_request

DEFN = load_definition("p2_pick")


def test_limits():
    assert validate_request(100, False, None, DEFN) == (100.0, 300.0)
    assert validate_request(600.0, False, 1200, DEFN) == (600.0, 1200.0)
    assert validate_request(999, True, 75, DEFN) == (None, 75.0)  # dry fire: no bolt
    for bad in ((99, False, None), (601, False, None), (250.5, False, None), (250, False, 299.0), (None, False, None)):
        with pytest.raises(ValueError):
            validate_request(*bad, DEFN)
    assert EA_KN_ALLOWED == (75.0, 300.0, 1200.0)


def test_service_holds_no_physics():
    """service.py imports no numeric library and calls the sims only through these functions (TWIN-PLAN 3.2.1)."""
    tree = ast.parse((Path(__file__).parent / "service.py").read_text(encoding="utf-8"))
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            mods |= {f"{node.module}.{a.name}" for a in node.names}
        elif isinstance(node, ast.Import):
            mods |= {a.name for a in node.names}
    assert not any(m.split(".")[0] in ("numpy", "scipy", "math") for m in mods)
    sim_calls = {m for m in mods if m.startswith("px2_twin.sims.")}
    assert sim_calls <= {"px2_twin.sims.shot_dynamics.sim.family_setup", "px2_twin.sims.shot_dynamics.sim.rerun_shot",
                         "px2_twin.sims.shot_dynamics.sim.SIM", "px2_twin.sims.shot_dynamics.sim.TIMELINE_BOLT_GR"}
