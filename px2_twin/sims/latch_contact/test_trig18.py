"""TRIG-18: the speed-ups of the polygon contact searches return exactly what the code they replace returned.

_overlap must be the sign of the depth _deepest returns, at every pose; sd_single over the edges picked by
edges_within must return the same three floats as over all edges; and a contact search (_first_contact) must stop at
the same angle, bit for bit, as the search written with _deepest. Whole-run comparisons (every output field of every
shipped preset before and after) are in docs/trigger_v3/test_time.md.
"""
import math
import random

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.latch_contact import sim as S

PRESETS = ("frozen_2026_11_29", "trigger_v3_candidate")


@pytest.fixture(scope="module", params=PRESETS)
def latch(request):
    return S._LatchSim(S._build_latch_cfg(load_preset(request.param), load_snapshot()))


def _deepest_sign(A, B) -> bool:
    ct = S._deepest(A, B)
    return (ct["depth"] if ct else 0.0) > 0.0


def _first_contact_with_deepest(sim, B, A, B_is_first, d, ref):
    """_first_contact as it was before TRIG-18: the same search, each overlap test made with _deepest."""
    def pen(a):
        B.set(a)
        ct = S._deepest(B, A) if B_is_first else S._deepest(A, B)
        return ct["depth"] if ct else 0.0

    back = sim.PULL_BACKOFF_DEG
    while pen(ref - d * back) > 0.0:
        back *= 2.0
        if back > 16.0:
            return None
    free = ref - d * back
    n = int(math.ceil((back + sim.PULL_FREE_DEG) / sim.PULL_SCAN_DEG))
    hit = None
    for i in range(1, n + 1):
        a = ref - d * back + d * i * sim.PULL_SCAN_DEG
        if pen(a) > 0.0:
            hit = a
            break
        free = a
    if hit is None:
        return None
    while abs(hit - free) > sim.PULL_ANGLE_TOL_DEG:
        mid = 0.5 * (free + hit)
        if pen(mid) > 0.0:
            hit = mid
        else:
            free = mid
    B.set(free)
    return free


def _touching_pose(sim, trig_deg):
    """Trigger at trig_deg, sear on the trigger, nut on the sear (polygon contact), found with _deepest."""
    sim.trigB.set(sim._trigger_pose_deg(trig_deg))
    s = _first_contact_with_deepest(sim, sim.searB, sim.trigB, True, sim._sear_open_sign(), 0.0)
    n = _first_contact_with_deepest(sim, sim.nut, sim.searB, True, 1.0, 0.0)
    assert s is not None and n is not None
    return n, s


def test_overlap_is_the_sign_of_the_depth(latch):
    """Random walks around the touching pose (small steps, so that one candidate set serves many poses and then
    has to be rebuilt), far jumps, and every pair of bodies in both orders."""
    sim = latch
    rnd = random.Random(18)
    n0, s0 = _touching_pose(sim, 0.0)
    t0 = sim.trigB.deg
    home = {sim.nut: n0, sim.searB: s0, sim.trigB: t0}
    total = overlapping = 0
    for A, B in ((sim.searB, sim.trigB), (sim.trigB, sim.searB), (sim.nut, sim.searB), (sim.searB, sim.nut),
                 (sim.nut, sim.trigB)):
        store: dict = {}
        a, b = home[A], home[B]
        for i in range(1500):
            m = i % 5
            if i % 250 == 249:                      # far jump: bodies well apart or deep in each other
                a, b = home[A] + rnd.uniform(-4.0, 4.0), home[B] + rnd.uniform(-4.0, 4.0)
            elif i % 250 == 0:
                a, b = home[A], home[B]
            elif m == 0:
                a += rnd.uniform(-0.03, 0.03)       # of the order of a contact-search scan step
            elif m == 1:
                b += rnd.uniform(-0.03, 0.03)
            elif m == 2:
                a += rnd.uniform(-1e-6, 1e-6)       # of the order of the last bisection steps
            else:
                b += rnd.uniform(-1e-4, 1e-4)
            A.set(a)
            B.set(b)
            want = _deepest_sign(A, B)
            assert S._overlap(A, B, store) == want, (A.name, B.name, i, a, b)
            total += 1
            overlapping += want
    for body, deg in home.items():
        body.set(deg)
    assert 0.2 * total < overlapping < 0.8 * total      # the walk really straddles the touching pose


def test_stale_candidates_would_be_caught(latch, monkeypatch):
    """The test above has teeth: with the reuse limit removed (a candidate set kept whatever the motion), the
    short cut gives wrong answers on the same kind of walk."""
    sim = latch
    monkeypatch.setattr(S, "_OV_MOVE_MM", 1e9)
    _n0, s0 = _touching_pose(sim, 0.0)
    A, B = sim.searB, sim.trigB
    store: dict = {}
    wrong = 0
    A.set(s0 + 8.0)
    S._overlap(A, B, store)                             # candidates picked with the sear 8 deg off the trigger
    for k in range(400):
        A.set(s0 + 0.02 * (k - 200))
        wrong += S._overlap(A, B, store) != _deepest_sign(A, B)
    A.set(s0)
    assert wrong > 100


def test_contact_search_stops_at_the_same_angle(latch):
    """_first_contact (with _overlap) against the same search written with _deepest: identical floats, for the
    sear on the trigger and the nut on the sear, along a pull."""
    sim = latch
    d = sim._sear_open_sign()
    n_ref, s_ref = _touching_pose(sim, 0.0)
    for k in range(12):
        deg = 0.3 * k
        sim.trigB.set(sim._trigger_pose_deg(deg))
        want_s = _first_contact_with_deepest(sim, sim.searB, sim.trigB, True, d, s_ref)
        got_s = sim._first_contact(sim.searB, sim.trigB, True, d, s_ref)
        assert (got_s is None) == (want_s is None)
        if want_s is None:
            break
        assert got_s.hex() == want_s.hex(), (deg, got_s, want_s)
        want_n = _first_contact_with_deepest(sim, sim.nut, sim.searB, True, 1.0, n_ref)
        got_n = sim._first_contact(sim.nut, sim.searB, True, 1.0, n_ref)
        assert (got_n is None) == (want_n is None)
        if want_n is None:
            break
        assert got_n.hex() == want_n.hex(), (deg, got_n, want_n)
        n_ref, s_ref = want_n, want_s


def test_sd_single_on_nearby_edges_matches_all_edges(latch):
    sim = latch
    rnd = random.Random(7)
    for g in (sim.nut.g, sim.searB.g, sim.trigB.g, sim.slider_prep):
        bb = g.bb
        sizes = []
        for j in range(120):
            if j % 3:
                v = g.poly[rnd.randrange(len(g.poly))]
                x0, y0 = float(v[0]) + rnd.uniform(-0.4, 0.4), float(v[1]) + rnd.uniform(-0.4, 0.4)
            else:
                x0, y0 = rnd.uniform(bb[0] - 1.0, bb[2] + 1.0), rnd.uniform(bb[1] - 1.0, bb[3] + 1.0)
            rho = rnd.choice((0.05, 0.5, 0.5, 2.0))
            sub = g.edges_within(x0, y0, rho)
            sizes.append(len(sub))
            for k in range(12):
                ang, r = rnd.uniform(0.0, 2.0 * math.pi), rho * (1.0 if k % 2 else rnd.random()) * 0.999999
                x, y = (x0, y0) if k == 0 else (x0 + r * math.cos(ang), y0 + r * math.sin(ang))
                got, want = g.sd_single(x, y, sub), g.sd_single(x, y)
                assert [float(v).hex() for v in got] == [float(v).hex() for v in want], (x, y, rho)
        assert sum(sizes) / len(sizes) < 0.6 * len(g.edges_list)        # and it is a real subset


def test_string_position_of_a_pull_pose_is_unchanged(latch):
    """_pull_pose puts the string on the nut by bisection over 42 distance queries, now on nearby edges only:
    same string position as with all edges."""
    sim = latch
    n0, s0 = _touching_pose(sim, 0.0)
    rs = float(sim.cfg["string"]["r"])
    # a string position in contact with the nut at the string's height, found with all edges
    sy = float(sim.cfg["string"]["y0"])
    xs = [-12.0 + 0.05 * i for i in range(480)]
    dep = [sim.nut_contact(x, sy, rs)["depth"] for x in xs]
    i = next(i for i in range(1, len(xs)) if dep[i - 1] > 0.0 >= dep[i])
    ref = {"nut": n0, "sear": s0, "sx": xs[i] - 0.2, "sy": sy}
    assert sim._pull_pose(0.0, ref)
    got = sim.sx
    lo, hi = ref["sx"] - 0.5, ref["sx"] + 0.5
    full = lambda x: sim.nut_contact(x, sy, rs)["depth"]
    assert full(lo) > 0.0 >= full(hi)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if full(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    assert got.hex() == hi.hex()
