"""TEST-TRUTH: string_clearance's depth is not capped at the string's radius on a mesh as the GLB stores it (every face
with its own vertices), and a mesh too open to tell inside from outside says so (None) instead of "outside"."""

from __future__ import annotations

import math
from importlib import import_module

import numpy as np
import pytest
import trimesh

SC = import_module("px2_twin.web.3d.checks.string_clearance")
R = 1.0


def _split_box(drop: int = 0) -> trimesh.Trimesh:
    """A 20 mm cube as the GLB stores it: three own vertices per triangle; `drop` triangles left out."""
    m = trimesh.creation.box((20.0, 20.0, 20.0))
    tri = np.asarray(m.triangles)[: len(m.faces) - drop]
    return trimesh.Trimesh(tri.reshape(-1, 3), np.arange(3 * len(tri)).reshape(-1, 3), process=False)


@pytest.mark.parametrize(("z", "want", "inside"), [
    (10.5, 0.5, False),  # centre 0.5 mm outside the face: r - d
    (9.5, 1.5, True),    # 0.5 mm inside: r + d
    (6.0, 5.0, True),    # 4 mm inside, beyond the search reach: still the true depth
])
def test_depth_is_not_capped_on_a_split_mesh(z, want, inside):
    raw = _split_box()
    assert not raw.is_watertight  # as every node of the CAD GLB: the old gate read it as "never inside"
    tri, wt = SC.closed_mesh(raw)
    assert wt
    depth, k, centre_in = SC.worst_depth(tri, wt, np.array([[1.0, 2.0, z]]), R)
    assert depth[k] == pytest.approx(want, abs=1e-9) and centre_in is inside


def test_open_mesh_says_unknown_not_outside():
    tri, wt = SC.closed_mesh(_split_box(drop=2))  # one whole face missing
    assert not wt
    depth, k, centre_in = SC.worst_depth(tri, wt, np.array([[0.0, 0.0, 0.0]]), R)
    assert centre_in is None and depth[k] <= R


def test_hairline_open_cad_part_still_tells_inside():
    """PlateSliderV3 stays open at one edge after the merge: its winding number is still a whole number."""
    sc = trimesh.load(SC.REPO / "data" / "meshes" / "px2_2026-12-14" / "px2.glb", force="scene")
    T, g = sc.graph["PlateSliderV3#1"]
    m = sc.geometry[g].copy()
    m.apply_transform(T)
    tri, wt = SC.closed_mesh(m)
    assert not wt
    c = tri[int(np.argmax(np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)))]  # biggest face
    n = np.cross(c[1] - c[0], c[2] - c[0])
    p = c.mean(0)
    n = n / np.linalg.norm(n)
    got = {SC.worst_depth(tri, wt, (p + s * 0.3 * n)[None], R)[2] for s in (1.0, -1.0)}
    assert got == {True, False}


def test_winding_carried_along_a_line_equals_computed():
    """The shortcut (a point far from every face keeps its neighbour's answer) against each point on its own."""
    tri, _ = SC.closed_mesh(_split_box())
    pts = np.c_[np.arange(-15.0, 15.0, 0.25), np.full(120, 1.0), np.full(120, 2.0)]
    pts = np.r_[pts, pts[::40]]  # and jumps
    _, w = SC.distance_winding(tri, pts, R)
    assert w == pytest.approx([SC.winding(tri, p) for p in pts], abs=1e-9)
    assert 0 < int((np.abs(w) > 0.5).sum()) < len(pts)


def test_wanted_contact_is_only_as_deep_as_its_reason():
    """The cable on its groove floor is explained; the same place 0.1 mm deep, unknown or centre inside is not (STRING-RUB)."""
    for node in ("LeftCam#1", "MirrorLeftCam#1"):
        assert SC.wanted("cable_secondary", node, 0.028, False)
        assert SC.wanted("cable_secondary", node, 0.1, False) is None
        assert SC.wanted("cable_secondary", node, 0.028, True) is None and SC.wanted("cable_secondary", node, 0.028, None) is None
        assert SC.wanted("string_primary", node, 0.028, False) is None
    assert SC.wanted("cable_secondary", "PlateSliderV3#1", 0.028, False) is None


def test_cable_end_past_brace_is_the_tangent_to_its_disc():
    """Past brace the cable's drawn end stays on its disc and square to the radius; at brace it is the sim's own point."""
    from px2_twin.core.cycle_adapters import cable_end_past_brace

    post, c0, r = (-190.5, 38.5), (-69.0, 130.5), 10.621
    d = math.dist(post, c0)
    for side in (1, -1):
        a = math.atan2(post[1] - c0[1], post[0] - c0[0]) + side * math.acos(r / d)
        brace = {"axle_xy": c0, "secondary_tangent_xy": (c0[0] + r * math.cos(a), c0[1] + r * math.sin(a))}
        assert cable_end_past_brace(post, c0, brace) == pytest.approx(brace["secondary_tangent_xy"], abs=1e-9)
        for axle in ((-68.0, 131.5), (-70.5, 129.0)):
            t = cable_end_past_brace(post, axle, brace)
            n = np.subtract(t, axle)
            assert np.linalg.norm(n) == pytest.approx(r, abs=1e-9)
            assert float(np.dot(n, np.subtract(post, t))) == pytest.approx(0.0, abs=1e-6)
            assert math.dist(t, brace["secondary_tangent_xy"]) < 2.5  # the same side of the disc


def test_string_round_the_jaws():
    """STRING-JAW: round the jaw the string is one kink radius off the arc's centre, leaves it on the tangent, and ends up on
    the sim's straight line; the nock and the cam end never move. Play's copy carries the seat's own numbers."""
    import re

    from px2_twin.core import cycle_smooth as CS
    from px2_twin.core.string_seat import seat

    n = seat("nut")
    nock, xj, cam = (-181.744, 0.0, 24.985), -181.968, (-54.75, 59.55, 25.51)
    p = np.array(CS.jaw_half(nock, xj, cam, n.kink_y_B, n.kink_r_mm, 1.0))
    assert tuple(p[0]) == nock and tuple(p[-1]) == cam
    c = np.array([xj + n.kink_r_mm, n.kink_y_B])
    assert np.linalg.norm(p[1:-1, :2] - c, axis=1) == pytest.approx(n.kink_r_mm, abs=1e-9)
    assert p[1, 0] == pytest.approx(xj, abs=1e-9)
    assert float(np.dot(p[-2, :2] - c, p[-1, :2] - p[-2, :2])) == pytest.approx(0.0, abs=1e-6)
    flat = np.array(CS.jaw_half(nock, xj, cam, n.kink_y_B, n.kink_r_mm, 1e-9))
    u = np.subtract(cam, nock)[:2] / math.dist(cam[:2], nock[:2])
    assert np.abs((flat[:, 0] - nock[0]) * u[1] - (flat[:, 1] - nock[1]) * u[0]).max() < 1e-6
    w = [CS.jaw_weight(s, 3.0) for s in (0.0, 3.0, 3.0 + CS.JAW_EASE_MM / 2, 3.0 + CS.JAW_EASE_MM, 60.0)]
    assert w == pytest.approx([1.0, 1.0, 0.5, 0.0, 0.0])
    js = (SC.REPO / "px2_twin/web/3d/toy/shot_live.js").read_text(encoding="utf-8")
    got = [float(v) for v in re.search(r"JAW = \{ easeMm: (\S+), arcN: (\S+), kinkY: (\S+), kinkR: (\S+) \}", js).groups()]
    assert got == pytest.approx([CS.JAW_EASE_MM, CS.JAW_ARC_N, n.kink_y_B, n.kink_r_mm])
