"""tools/sw/round_outline.py: rounds a computed outline before the solve, within its tolerance, and says by how much it moved."""
import json
import math
from pathlib import Path

import pytest

from tools.sw.round_outline import area, distance, round_outline

LOOPS = Path(__file__).parents[1] / "docs/cad/CAM-DRYPROOF-CAD/loops.json"
ODD = [(0.013, 0.021, None), (20.017, -0.012, None), (19.988, 9.983, None), (0.009, 10.022, None)]


def test_rectangle_lands_on_round_values():
    r = round_outline(ODD, tol=0.05)
    new = r["loop"]
    assert all(abs(v - round(v / 0.05) * 0.05) < 1e-6 for x, y, _c in new for v in (x, y))
    assert distance(ODD, new) <= 0.05 + 1e-6


def test_distance_and_area_are_independent_of_the_rounding():
    sq = [(0, 0, None), (10, 0, None), (10, 10, None), (0, 10, None)]
    moved = [(0, 0, None), (10.3, 0, None), (10.3, 10, None), (0, 10, None)]
    assert distance(sq, moved) == pytest.approx(0.3, abs=1e-3)
    assert abs(area(sq)) == pytest.approx(100)


def test_real_cam_outlines_stay_within_tolerance():
    data = json.loads(LOOPS.read_text(encoding="utf-8"))
    for key in ("neckwall", "rib2"):
        old = data[key][0]["loop"]
        new = round_outline(old, tol=0.05)["loop"]
        assert distance(old, new) <= 0.05 + 1e-3
        assert math.isfinite(area(new))
