"""BOLT-GUIDE-REAL: the guide the rail model uses is his CAD's, and the roll-out check on known cases."""
from __future__ import annotations

import json
import math

import numpy as np
import pytest

from px2_twin import cad_outline as co
from px2_twin.sims.bolt import guide_real as gr
from px2_twin.sims.bolt.design import bolts_from, load_designs
from px2_twin.sims.bolt.rail import Trough, bolt_body, pitch_run
from px2_twin.sims.bolt.test_rail import _hist


@pytest.fixture(scope="module")
def guide():
    return gr.load()


def test_guide_is_the_cad_the_twin_draws():
    """The guide in MESH_SET is the same CAD file as in the set the twin draws: a new BoltGuide in a later export
    must be cut again (and the roll-out study re-run)."""
    sets = json.loads((co.REPO / "px2_twin/web/3d/meshes/index.json").read_text(encoding="utf-8"))
    rows = json.loads((co.REPO / "data/cad_sync/derived.json").read_text(encoding="utf-8"))["rows"]

    def sha(name: str) -> str:
        src = [s for r in rows if r["derived"] == f"data/meshes/{name}" for s in r["sources"]]
        return next(s["sha256"] for s in src if s["cad"] == "Components/BoltGuide.SLDPRT")

    newest = max(p.name for p in (co.REPO / "data/meshes").iterdir() if p.name[-2:].isdigit())
    assert newest in json.dumps(sets)
    assert sha(gr.MESH_SET) == sha(newest)


def test_guide_profile_within_0_05_of_the_cad(guide):
    # floor: SolidWorks' own read of the part's place in the assembly (the trough's bottom is the part's z 0), not the
    # mesh. CAD-E read 23.614 + 0.003196 x; since the read of 12-27 the guide sits 0.008 lower: 23.606 + 0.003196 x
    rec = json.loads((co.REPO / "data/cad_sync/records/2026-12-27_resyncmount.json").read_text(encoding="utf-8"))
    T = rec["parts"]["BoltGuide"]["instances"][0]["transform"]
    slope = T[2] / T[0]
    z0 = T[11] - slope * T[9]
    assert (z0, slope) == pytest.approx((23.606, 0.003196), abs=5e-4)
    xs = np.linspace(guide.x_rear, guide.x_front, 200)
    assert np.abs(guide.floor(xs) - (z0 + slope * xs)).max() < 0.005
    assert guide.floor_dev < 0.01 and guide.R == pytest.approx(3.0, abs=0.02)
    assert (guide.x_rear, guide.x_front) == pytest.approx((-171.14, -12.81), abs=0.06)
    # wall top: another cut of the same export (trimesh's plane section through the wall), both ways
    import trimesh

    m = trimesh.Trimesh(guide.tri.reshape(-1, 3), np.arange(3 * len(guide.tri)).reshape(-1, 3))
    x0, x1 = -170.5, -13.0
    cut = m.section([0, 1, 0], [0, gr.WALL_Y, 0]).discrete
    pts = np.vstack([co.densify(np.asarray(p)[:, [0, 2]], closed=False) for p in cut])  # before the ends are cut off
    top = pts[(pts[:, 0] > x0) & (pts[:, 0] < x1) & (pts[:, 1] > guide.floor(pts[:, 0]))]
    top = top[np.argsort(top[:, 0], kind="stable")]
    x = np.arange(x0, x1, 0.05)
    sim = np.c_[x, guide.floor(x) + guide.wall(x)]
    # between and ahead of the two lugs (at each lug's root a plan relief cuts the bar at |y| 3.1 down to 2.8)
    for lo, hi in ((-160.0, -42.0), (-30.0, x1 - 0.1)):
        co.assert_outline_matches(sim, top, region=((lo, 22.0), (hi, 26.0)), what="BoltGuide wall", closed=False)
    # BOLT-GUIDE-WALL-CAD's read: 1.98 high (1.78 before 12-23). The slopes stayed, so 1.35 or more still runs over
    # BOLTGUIDE-WALLS' 6.04 mm centred at x -19.18
    w = guide.wall(x)
    held = x[w >= 1.35]
    assert w.max() == pytest.approx(1.98, abs=0.01)
    assert held[-1] - held[0] == pytest.approx(6.04, abs=0.1) and held.mean() == pytest.approx(-19.18, abs=0.05)


def test_string_clears_the_rear_part_of_todays_guide(guide):
    gc = gr.RealClearance(guide)
    ys = np.arange(-4.8, 4.81, 0.4)

    def worst(xs):
        return min(25.389 - gc.z_needed(x, y) for x in xs for y in ys)

    # everywhere the design bolt's string goes (190 gr, simulated), and on to the start of the round at the slope's foot
    assert gr.SHOT_STRING_X < gr.FOOT_X[0]
    assert 0.2 < worst([*np.arange(-171.0, gr.FOOT_X[0], 4.0), gr.SHOT_STRING_X, gr.FOOT_X[0]]) < 0.4
    # a pin of the guide's shape on the round, not a clearance limit: GUIDE-LUG's R20 (12-27, was R2) leaves 0.10 mm at
    # x -27 where there was 0.21. On today's model an ordinary shot's string gets this far with a 250 or 400 gr bolt
    # (string_front.json); whether it touches and how hard is task STRING-FRONT's
    assert worst([-27.0]) == pytest.approx(0.103, abs=0.01)
    assert min(25.389 - gr.RealClearance(gr.load(gr.FOOT_R2_SET)).z_needed(-27.0, y) for y in ys) == pytest.approx(0.21, abs=0.01)


def test_need_and_hold_ratio():
    assert gr.need_wall(3.0) == pytest.approx(1.342, abs=0.001)
    # seated, no lift: the shaft rolls up the R3 side to the edge (BOLTGUIDE-WALLS: 2.25 at 1.78, 1.52 at 1.35)
    assert gr.hold_ratio(1.78, 0.0, 3.0) == pytest.approx(2.25, abs=0.01)
    assert gr.hold_ratio(1.35, 0.0, 3.0) == pytest.approx(1.52, abs=0.01)
    # lifted clear of the trough's side: the edge's own angle, and nothing once the shaft is level with the wall top
    assert gr.hold_ratio(1.78, 0.6, 3.0) == pytest.approx(math.tan(math.acos((2.5 + 0.6 - 1.78) / 2.5)))
    assert gr.hold_ratio(1.78, 1.78, 3.0) == pytest.approx(0.0, abs=1e-6)
    r = gr.hold_ratio(1.78, np.linspace(0, 1.78, 50), 3.0)
    assert np.all(np.diff(r) <= 1e-9)


def test_roll_out_takes_the_best_place_and_the_worst_instant():
    xs = np.linspace(-24.0, -14.0, 101)
    wall = np.where(np.abs(xs + 19.0) <= 2.0, 1.78, 0.5)
    lift = np.array([0.1, 0.4, 0.2])[:, None] + 0.01 * (xs + 19.0)[None, :]  # nose up: less lift at the rear
    cov = np.ones_like(lift, bool)
    r = gr.roll_out(wall, xs, lift, cov, -21.0)
    assert r["instant"] == 1 and r["x"] == pytest.approx(-21.0) and r["left"] == pytest.approx(1.78 - 0.38)
    assert r["margin"] == pytest.approx(0.05)
    cov[1] = False  # the shaft has left the cradle at that instant
    assert gr.roll_out(wall, xs, lift, cov, -21.0)["instant"] == 2
    # a shaft below the floor line (contact penetration) gains no wall
    assert gr.roll_out(wall, xs, lift - 5.0, cov, -21.0)["left"] == pytest.approx(1.78)


def test_shaft_gap_is_the_rail_models_own_lift(guide):
    b = bolts_from(load_designs())[0]
    body = bolt_body(b)
    tr = Trough(guide.x_rear, guide.x_front, guide.z0, guide.slope)
    x0 = -181.6
    pr = pitch_run(body, _hist(100.0, m=body.mass_g * 1e-3), lambda t: tr.z(x0) + 2.0, x0, tr, None, 0.2, 0.2, record_every=1)
    h = {k: np.array(v) for k, v in pr.hist.items()}
    ok = np.isfinite(h["gap_front_mm"]) & (x0 + h["travel_mm"] + body.shaft_xi[1] > guide.x_front + 0.5)
    assert ok.sum() > 10 and h["gap_front_mm"][ok].max() > 0.05
    gap, cov = gr.shaft_gap(np.array([guide.x_front]), x0 + h["travel_mm"][ok], h["z_mm"][ok],
                            np.radians(h["theta_deg"][ok]) + math.atan(tr.slope), body.xi_g, 2.5, body.shaft_xi, guide)
    assert cov.all() and np.abs(gap[:, 0] - h["gap_front_mm"][ok]).max() < 2e-3


def test_raised_wall_keeps_the_cad_shape(guide):
    xs = np.arange(-25.4, -13.0, 0.01)
    # the raise was sized on the 1.78 mm wall and drawn 12-23 with the R2 foot, which `raised` keeps
    today, r2, guide = guide, gr.load(gr.FOOT_R2_SET), gr.load(gr.WALL_178_SET)
    for g in (r2, guide):
        assert np.abs(gr.raised(g, 0.0, xs) - g.wall(xs)).max() < 0.02
    assert np.abs(gr.raised(guide, 0.2, xs) - r2.wall(xs)).max() < 0.02  # and is what his CAD had until 12-27
    # today: the same wall ahead of the foot's R20 round (GUIDE-LUG), and inside the round the R20 arc between the flat
    # strip and the 20 deg slope
    ahead = xs > gr.FOOT_X[1]
    assert np.abs(gr.raised(guide, 0.2, xs) - today.wall(xs))[ahead].max() < 0.02
    x = np.arange(gr.FOOT_X[0], gr.FOOT_X[1], 0.01)
    flat = float(today.wall(-31.0)[0])
    arc = flat + 20.0 - np.sqrt(20.0 ** 2 - (x - gr.FOOT_X[0]) ** 2)
    assert np.abs(today.wall(x) - arc).max() < 0.05
    assert (today.wall(x) - r2.wall(x)).min() > -0.02  # metal added only
    up = gr.raised(guide, 0.2, xs)
    assert up.max() == pytest.approx(guide.wall(xs).max() + 0.2)
    assert (up - guide.wall(xs)).min() > -0.02  # metal added only, slopes where they were
    assert np.degrees(np.arctan(np.abs(np.gradient(up[::10], xs[::10])))).max() < 20.5
