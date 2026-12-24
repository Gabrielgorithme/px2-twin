"""HANDLE-DESIGN-3: the 3D checks on the drawn solids (GLB of build.py), geometry only.
  1 overlaps between the parts and with the bow: locked down and folded, latch opening in ten steps, swing every 5 deg
  2 distance of every part to the arm's whole sweep, folded and down; hand room
  3 grip width, depth and girth beside today's; thinnest metal and wood
  4 the lock: which flank touches first, play, how far the bar can sink, the push that a sliding hand gives the ledge
  5 the slip zone (pulled before the bar has dropped in), with the catalogue's half-lock engine when it is on this PC
Run: python docs/handles/fold/option3/checks.py [slip] -> checks.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import Point
from shapely.ops import unary_union

import build as B
import interface as I

P, D, Q = B.P, B.D, B.Q
MOVING = ("half_left", "half_right", "wood_left", "wood_right", "pin_caps", "screws")
LATCH = ("bar", "arm", "ledge")
FIXED = ("cover", "folding_pin", "m6")
RIDE = (B.HUB_R + 0.05 - (B.RC - 3)) / B.TRAVEL          # bar drawn just clear of the wheel
rnd = lambda v, n=2: round(float(v), n)


def load():
    s = trimesh.load(B.OUT / "option3.glb")
    return {n: s.geometry[s.graph[n][1]].copy() for n in s.graph.nodes_geometry}


def fold_T(a):
    return trimesh.transformations.rotation_matrix(math.radians(a), [0, 1, 0], [P[0], 0, P[1]])


def solid(m):
    import manifold3d as m3
    o = m3.Manifold(m3.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
    assert not o.is_empty(), "not a solid"
    return o


def posed(o, a=0.0, s=0.0):
    t = trimesh.transformations.translation_matrix([B.MOVE[0] * s, 0, B.MOVE[1] * s])
    return o.transform((fold_T(a) @ t)[:3])


def bow_solids():
    """Bow parts near the handle; the three handles cut at z -24."""
    out, bad = {}, []
    for n, m in I.bow().items():
        if n in I.REPLACED or n in I.ARM or n.startswith(("PlateMidarm", "Trigger", "Preload")) or m.bounds[0][0] > -240 or m.bounds[1][0] < -480:
            continue
        m = m.copy()
        m.merge_vertices()
        if m.volume < 0:
            m.invert()
        try:
            o = solid(m)
            if n in ("HandleLeft#1", "HandleRight#1", "HandleMiddle#1"):
                o = o.trim_by_plane((0, 0, 1), I.CHEEK_CUT_Z)
            out[n] = o
        except Exception:
            bad.append(n)
    return out, bad


def overlaps(S, bow):
    poses = [("locked, down", 0, 0), ("locked, folded", I.FOLD, 0)]
    poses += [(f"opening {k * 10} %, down", 0, k / 10) for k in range(1, 11)] + [(f"opening {k * 10} %, folded", I.FOLD, k / 10) for k in range(1, 11)]
    poses += [(f"swing {a}", a, RIDE) for a in range(5, 150, 5)] + [(f"swing {a}, fully drawn", a, 1.0) for a in (1, 2, 40, 80, 120, 148, 149)]
    rows, worst = [], {}
    for nm, a, s in poses:
        mv = {n: posed(S[n], a) for n in MOVING} | {n: posed(S[n], a, s) for n in LATCH}
        fx = {n: S[n] for n in FIXED} | bow
        pairs = [(m, f) for m in mv for f in fx if not (m == "pin_caps" and f == "folding_pin")]
        if not nm.startswith("swing"):
            pairs += [(l, m) for l in LATCH for m in MOVING]
        for x, y in pairs:
            A, C = mv[x], fx.get(y) or mv[y]
            ba, bc = A.bounding_box(), C.bounding_box()
            if any(ba[i] > bc[i + 3] or bc[i] > ba[i + 3] for i in range(3)):
                continue
            v = (A ^ C).volume()
            if v > 0.05:
                worst[(x, y)] = max(worst.get((x, y), (0, "")), (v, nm))
                if v > 0.5:
                    rows.append([nm, x, y, rnd(v)])
    stay = []
    for i, x in enumerate((*FIXED, *[q for q in MOVING])):
        for y in (*FIXED, *MOVING)[i + 1:]:
            if (x in FIXED) == (y in FIXED):
                v = (S[x] ^ S[y]).volume()
                if v > 0.5:
                    stay.append([x, y, rnd(v)])
    for x in FIXED:
        for n, o in bow.items():
            v = (S[x] ^ o).volume()
            if v > 0.5:
                stay.append([x, n, rnd(v)])
    return {"poses": len(poses), "above_0.5_mm3": rows, "largest_below": sorted(([rnd(v, 3), x, y, nm] for (x, y), (v, nm) in worst.items() if v <= 0.5), reverse=True)[:6], "parts_that_stay": stay}


def outline(m, ymax=None):
    return I.side(m) if ymax is None else I.cut(m, ymax)


def room(G):
    sw, out = I.sweep(), {}
    f = {n: I.fold(outline(G[n], I.ARM_BAND + 2)) for n in (*MOVING, *LATCH)}
    out["folded_to_arm_sweep_mm"] = {n: rnd(q.distance(sw), 1) for n, q in f.items() if not q.is_empty}
    out["cover_to_arm_sweep_mm"] = {n: rnd(outline(G[n], I.ARM_BAND + 2).distance(sw), 1) for n in ("cover", "folding_pin", "m6")}
    all_f = unary_union(list(f.values()))
    out["folded_to_bow_mm_side_view"] = rnd(all_f.distance(I.body(46)), 1)
    out["folded_reach_x_z"] = [rnd(v, 1) for v in all_f.bounds]
    hz = I.fold(I.hand_zone())
    fx = unary_union([outline(G[n]) for n in FIXED])
    out["hand_folded_to_cover_mm"] = rnd(hz.distance(fx), 1)
    out["hand_folded_to_bow_mm"] = rnd(hz.distance(I.body(46)), 1)
    # usable length: from where the neck's underside meets the spine to the toe
    m = trimesh.util.concatenate([G[n] for n in ("half_left", "half_right")])
    s = I.cut(m, 6.0)
    us = [u for u in np.arange(0, 60, 0.25) if s.intersects(Point(I.g(u, -10)).buffer(0.01))]
    out["grip_length_for_the_hand_mm"] = rnd(I.U_END - (max(us) if us else 0), 1)
    return out


def girth(ms, u):
    p = I.W0 + I.AX * u
    ys, vs = [], []
    for m in ms:
        s = m.section(plane_origin=[p[0], 0, p[1]], plane_normal=[I.AX[0], 0, I.AX[1]])
        if s is not None:
            for e in s.discrete:
                ys.append(e[:, 1])
                vs.append((e[:, [0, 2]] - I.W0) @ I.NRM)
    from shapely.geometry import MultiPoint
    h = MultiPoint(np.c_[np.concatenate(vs), np.concatenate(ys)]).convex_hull
    a = h.bounds
    return {"width": rnd(a[3] - a[1], 1), "depth": rnd(a[2] - a[0], 1), "girth": rnd(h.length, 1)}


def sizes(G):
    new = [G[n] for n in ("half_left", "half_right", "wood_left", "wood_right")]
    b = I.bow()
    old = [b[n] for n in ("HandleLeft#1", "HandleRight#1", "HandleSwivel#1")]
    return {"u_mm_down_the_grip": {str(u): {"new": girth(new, u), "today": girth(old, u)} for u in (30, 50, 70, 90)}}


def thinnest(G):
    """Shortest inward ray through the metal, faces of 0.02 mm2 and more; slivers at edges (under 60 deg between faces) left out."""
    out = {}
    for n in ("half_left", "half_right", "wood_left", "wood_right", "cover"):
        m = G[n]
        rng = np.random.default_rng(1)
        pts, fi = trimesh.sample.sample_surface(m, 6000, seed=int(rng.integers(1e6)))
        d = -m.face_normals[fi]
        hit = [m.ray.intersects_location(pts[i:i + 400] + d[i:i + 400] * 1e-3, d[i:i + 400], multiple_hits=False) for i in range(0, len(pts), 400)]
        loc, ray, tri = np.vstack([h[0] for h in hit]), np.concatenate([h[1] + 400 * i for i, h in enumerate(hit)]), np.concatenate([h[2] for h in hit])
        t = np.linalg.norm(loc - pts[ray], axis=1)
        ok = np.einsum("ij,ij->i", m.face_normals[tri], -m.face_normals[fi[ray]]) > 0.9       # opposite, nearly parallel walls
        k = np.argsort(np.where(ok, t, 1e9))[:3]
        out[n] = [{"mm": rnd(t[i]), "at": [rnd(v, 1) for v in pts[ray[i]]]} for i in k]
    return out


def lock():
    bar = B.flat(B.bar_pts())
    base = I.body(17)
    out = {}
    G = load()
    hub = I.cut(G["cover"], 5.5)
    stop = {"down": unary_union([base]), "folded": outline(G["cover"])}
    hand = {n: I.cut(G[n], 17) for n in ("half_left",)}["half_left"]
    for nm, a0 in (("down", 0.0), ("folded", I.FOLD)):
        r = {}
        for sg, w in ((1, "folding_way_deg"), (-1, "unfolding_way_deg")):
            hit = lambda q, f, tol: next((rnd(a) for a in np.arange(0, 2, 0.02) if B.turned(q, a0 + sg * a).intersection(f).area > tol), None)
            r[w] = {"bar_on_wheel": hit(bar, hub, 0.02), "stop": hit(hand, stop[nm].buffer(-0.02), 0.4)}
        side = 1 if nm == "down" else -1                       # sinking takes up play on the loaded flank
        r["bar_can_sink_mm"] = next((rnd(t) for t in np.arange(0, 4, 0.05) if B.turned(affinity.translate(bar, *(-D * t + Q * side * B.K * t)), a0).intersection(hub).area > 0.03), None)
        r["takes_up_mm_at_the_lock"] = rnd((r["bar_can_sink_mm"] or 0) * B.K, 2)
        out[nm] = r
    along = -np.array(I.AX)                                    # folded, a hand slides towards the hinge = up the grip
    out["ledge"] = {"travel_mm": B.TRAVEL, "part_of_a_push_towards_the_hinge_that_opens": rnd(along @ D),
                    "105_N_that_way_pushes_it_shut_with_N": rnd(-105 * (along @ D), 0)}
    m = {n: v["mass_g"] for n, v in json.loads((B.OUT / "numbers.json").read_text(encoding="utf-8")).items() if isinstance(v, dict)}
    g = sum(m[n] for n in LATCH)
    acc = 408 / 2.0 * 3                                        # the concept's shot jerk, m/s2 along x (assumed x 3)
    out["ledge"] |= {"moving_g": rnd(g, 1), "shot_throws_it_open_with_N": rnd(g / 1000 * acc * abs(D[0]), 1)}
    return out


def slip(edge=0.2):
    """Slip zone with the catalogue's engine (check/halflock): bar and notches of this design."""
    p = "C:/PX2work/scratch/handle_catalogue"
    sys.path[:0] = [p + "/check/halflock", p + "/kit", p + "/cards/knife_work"]
    import os
    here = os.getcwd()
    (B.TMP / "slip").mkdir(exist_ok=True)
    os.chdir(B.TMP / "slip")
    import engine as E
    E.EDGE = edge
    hub = I.cut(load()["cover"], 5.5)
    bar = B.flat(B.bar_pts())
    k = (SPRING[1] - SPRING[0]) / B.TRAVEL
    mk = lambda a0, sg: E.Lock([(E.brk(bar, edge), E.brk(hub, edge))], lambda x: E.Ro(-(a0 + sg * math.degrees(x / 138.4)), tuple(P)),
                               E.slider(D)[0], 6.0, lambda v: SPRING[0] + k * v, E.slider(D)[1], b=11.8)
    r = E.run(f"option3_{edge}", {"folded": mk(I.FOLD, -1), "down": mk(0.0, 1)})
    os.chdir(here)
    return {e: {q: v["sum"][q] for q in ("D_to", "C", "C_from_Nm", "band0.08", "band0.15", "band0.3", "close0.08", "close0.15", "close0.3")} for e, v in r.items()}


SPRING = (10.0, 26.0)                                          # N, two springs together, locked and fully drawn (hand calc.)


def main():
    f = B.HERE / "checks.json"
    out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if "slip" in sys.argv:
        out["slip_zone_mm_short_at_the_grip_end"] = {f"edges_{e}": slip(e) for e in (0.1, 0.2)}
    else:
        G = load()
        S = {n: solid(m) for n, m in G.items() if n != "mark"}
        bow, bad = bow_solids()
        out["bow_parts_checked"], out["bow_parts_not_closed"] = len(bow), bad
        out["overlap"] = overlaps(S, bow)
        out["room"], out["grip"], out["thinnest"], out["lock"] = room(G), sizes(G), thinnest(G), lock()
    f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
