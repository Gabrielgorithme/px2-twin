"""tools/inside_corners.py: finds the inside corners a cutter cannot make, and nothing else (Gabriel 12-23)."""
from pathlib import Path

import numpy as np
import pytest

from tools.inside_corners import inside_corners

gmsh = pytest.importorskip("gmsh")
REPO = Path(__file__).resolve().parents[1]


def _plate(tmp_path, r):
    """An L-shaped plate, its inside corner at (10, 10) sharp (r = 0) or rounded, with a 1 mm hole at (5, 5)."""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        o = gmsh.model.occ
        body, _ = o.cut([(3, o.addBox(0, 0, 0, 20, 20, 4))], [(3, o.addBox(10, 10, -1, 20, 20, 6))])
        o.synchronize()
        if r:
            e = [k for _, k in gmsh.model.getEntities(1) if all(abs(v - 10) < 1e-3 for i, v in enumerate(o.getBoundingBox(1, k)) if i % 3 != 2)]
            assert len(e) == 1
            body = o.fillet([body[0][1]], e, [r])
        o.cut(body, [(3, o.addCylinder(5, 5, -1, 0, 0, 6, 0.5))])
        o.synchronize()
        f = tmp_path / f"plate_{r}.step"
        gmsh.write(str(f))
        return f
    finally:
        gmsh.finalize()


@pytest.mark.parametrize("r, sharp, small", [(0, 1, 0), (0.5, 0, 1), (2.0, 0, 0)])
def test_plate(tmp_path, r, sharp, small):
    res = inside_corners(_plate(tmp_path, r))
    assert (len(res["sharp"]), len(res["small"]), len(res["holes"])) == (sharp, small, 1), res
    if sharp:
        assert res["sharp"][0]["at"] == pytest.approx([10, 10], abs=0.01) and res["sharp"][0]["opening_deg"] == pytest.approx(90, abs=1)


def test_named_tool_is_kept_with_its_reason(tmp_path):
    res = inside_corners(_plate(tmp_path, 0), allow=[(10, 10, "T-cutter D6")])
    assert not res["sharp"] and res["named"][0]["tool"] == "T-cutter D6"


def test_saved_dry_fire_cam_has_the_six_corners_gabriel_saw():
    res = inside_corners(REPO / "docs/fe/inputs/LeftCam_2026-12-23_dp4.step")
    for p in ((10.84, -1.89), (-7.46, 8.08), (4.30, 12.30), (3.83, 6.45), (7.75, -4.38), (-1.11, 17.31)):
        assert any(abs(q["at"][0] - p[0]) < 0.02 and abs(q["at"][1] - p[1]) < 0.02 for q in res["sharp"]), p


def test_redrawn_cam_has_no_corner_a_cutter_cannot_make():
    res = inside_corners(REPO / "docs/cam_flow/geom/f4.step")
    assert not res["sharp"] and not res["small"] and not res["named"], res


def test_leaning_notches_are_seen_on_f4_and_gone_on_the_new_cam():
    """CAM-FLOW's audit found three by horizontal sections; the straight-edge reading cannot see them."""
    res = inside_corners(REPO / "docs/cam_flow/geom/f4.step")
    for a, b in (((-9.6, 5.4), (-10.4, 4.35)), ((-12.3, 3.8),) * 2, ((-16.8, 24.0), (-15.7, 24.0))):
        ends = [(np.array(e)[:2], np.array(f)[:2]) for e, f in (q["ends"] for q in res["leaning"])]
        assert any(_off(a, *e) < 0.35 or _off(b, *e) < 0.35 for e in ends), (a, b, res["leaning"])
    new = inside_corners(REPO / "docs/cam_tracks/geom/t5.step")
    assert not new["sharp"] and not new["leaning"] and not new["small"] and not new["named"], new


def _off(p, a, b):
    """Distance from p to the segment a-b."""
    t = np.clip((p - a) @ (b - a) / max((b - a) @ (b - a), 1e-12), 0, 1)
    return float(np.linalg.norm(p - a - t * (b - a)))
