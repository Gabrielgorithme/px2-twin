"""GUIDE-PAD: room between the carriage's ten plastic sliders ("pads") and every part they pass, from the rear stop to stowed.

    python -m tools.pad_room --mesh px2_2027-01-01_rear              # a twin mesh set
    python -m tools.pad_room --npz scratch/gp/after.npz --out docs/cad/GUIDE-PAD/room_after.json     # his CAD (docs/cad/GUIDE-PAD/tess.py)

CUSHION-ONE-OP's room.py with the pads read from the CAD instead of typed in, all six shapes, and usable by the tests: GUIDE-HOLD, GUIDE-GLUE
and PLATE-CAD left the pads out of their room checks, and PLATE-CAD's deeper guide then ran 0.12 mm into the front pair (GUIDE-LUG, 12-27).
tests/test_twin_cushions.py runs it on every mesh set the twin draws, docs/cad/PLATE-CAD/check.py on the guide's and plates' STEP files.

A pad is one or two straight prisms along its pin (slot body, flange), outlines taken from the triangles of its end faces. The other parts are points
at most ``H`` apart on their triangles, so a gap to a flat reads exact and one to an edge at most 0.03 mm too large. The pads lie along their slots
(px2_twin.core.cycle_smooth.cushion_poses), the lever and midarm turn with the carriage. Nominal: no play, no tilt. Negative = overlap, its depth.
Simulated on CAD geometry. Frame B, mm."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import shapely
from scipy.spatial import cKDTree

from px2_twin.core.cycle_adapters import lever_joint
from px2_twin.core.cycle_smooth import cushion_poses

REPO = Path(__file__).resolve().parents[1]
# the carriage's path, as docs/cad/CUSHION-ONE-OP/room.py and tests/test_twin_motion_check.py
PIVOT, CRANK, MIDARM, FRONT, CLOSER, ARC = (-229.89, 6.0), 86.4, 125.4, (20.0, 11.0), (5.32, 11.0), (-15.2097, 0.0)
STOP, STOWED, H, NEAR = -183.52, 104.0001, 0.25, 2.0
GUIDE_ROOM = 0.30       # least room of a pad to the bolt guide (GUIDE-PAD's acceptance)
CARRIAGE = ("PlateSliderV3", "3x33 Dowel", "5x33 Dowel", "3x7.5", "M2.5x16", "M3 4mm", "M5 4mm", "SliderSpacer")
MIDARM_PARTS = ("PlateMidarm", "3x27", "M3x8")
LEVER_PARTS = ("PlateArm", "ArmSpacer")


def on_arc(deg: float):
    """(rear pin x, tilt deg) with the front pin ``deg`` along the stow arc"""
    p = math.radians(deg)
    h = 17 * math.cos(p) - 6
    fx = ARC[0] + 17 * math.sin(p)
    rx = fx - math.sqrt(math.hypot(*FRONT) ** 2 - h * h)
    return rx, math.degrees(math.atan2(h, fx - rx) - math.atan2(FRONT[1], FRONT[0]))


_PATH = [on_arc(a) for a in np.linspace(0, STOWED, 1500)]
_CLOSER = np.array([(rx + CLOSER[0] * math.cos(math.radians(t)) - CLOSER[1] * math.sin(math.radians(t)),
                     6 + CLOSER[0] * math.sin(math.radians(t)) + CLOSER[1] * math.cos(math.radians(t))) for rx, t in _PATH])


def poses(step: float = 0.5):
    """(rear pin x, tilt): every ``step`` mm along the straight slot, every ``step`` deg round the arc, both ends included"""
    return [(x, 0.0) for x in np.arange(STOP, _PATH[0][0], step)] + [on_arc(a) for a in np.arange(0, STOWED, step)] + [_PATH[-1]]


def frames(rx: float, tilt: float) -> dict:
    j = lever_joint(PIVOT, CRANK, MIDARM, (rx, 6.0))
    c = cushion_poses((rx, 6.0), tilt, FRONT, CLOSER, ARC, 17.0, _CLOSER)
    return {"static": (0.0, 0.0, 0.0), "carriage": (rx, 6.0, tilt), "lever": (*PIVOT, math.degrees(math.atan2(j[1] - PIVOT[1], j[0] - PIVOT[0]))),
            "midarm": (*j, math.degrees(math.atan2(6 - j[1], rx - j[0]))), **{k[8:]: (*p, a) for k, (p, a) in c.items()}}


def xf(p, frm, to):
    """(x, z) points carried from pose (x, z, deg) to another"""
    a = math.radians(to[2] - frm[2])
    c, s = math.cos(a), math.sin(a)
    q = p - np.array(frm[:2])
    return np.stack([q[:, 0] * c - q[:, 1] * s + to[0], q[:, 0] * s + q[:, 1] * c + to[1]], 1)


def group(name: str) -> str:
    s = name.replace("~", "/").split("/")[-1]
    return ("midarm" if s.startswith(MIDARM_PARTS) and ("Midarm" in s or "A. Arm" in name) else "lever" if s.startswith(LEVER_PARTS) else
            "carriage" if s.startswith(CARRIAGE) and "A. Arm" not in name else "static")


def sample(tri, y0: float, y1: float, way, reach: float):
    """points at most H apart on the triangles, those with y0 <= |y| <= y1 and within ``reach`` of the points ``way`` in (x, z)"""
    way = cKDTree(way)
    tri, out = np.asarray(tri, float), [np.zeros((0, 3))]
    while len(tri):
        a = np.abs(tri[..., 1])
        tri = tri[(a.max(1) >= y0) & ((a.min(1) <= y1) | (tri[..., 1].min(1) * tri[..., 1].max(1) < 0))]
        if not len(tri):
            break
        e = np.linalg.norm(tri - np.roll(tri, -1, axis=1), axis=2)
        near = way.query(tri.mean(1)[:, [0, 2]])[0] < reach + e.max(1)
        tri, e = tri[near], e[near]
        big = e.max(1) > H
        out.append(tri[~big].reshape(-1, 3))
        t = tri[big]
        i, k = np.arange(len(t)), e[big].argmax(1)
        p, q, r = t[i, k], t[i, (k + 1) % 3], t[i, (k + 2) % 3]
        m = (p + q) / 2
        tri = np.concatenate([np.stack([p, m, r], 1), np.stack([m, q, r], 1)])
    p = np.concatenate(out)
    p = p[(np.abs(p[:, 1]) >= y0) & (np.abs(p[:, 1]) <= y1)]
    k = (np.round(p / 0.05).astype(np.int64) + 2**20) @ np.array([2**42, 2**21, 1])
    p = p[np.unique(k, return_index=True)[1]]
    return p[way.query(p[:, [0, 2]])[0] < reach] if len(p) else p


def pad(tri) -> dict:
    """{pin, side, axis, prisms}: outlines (bore filled) about the pin, long axis along x, each with its |y| range"""
    tri = np.asarray(tri, float)
    side = 1 if tri[..., 1].mean() > 0 else -1
    y = np.round(tri[..., 1] * side, 3)
    flat = np.ptp(y, axis=1) < 2e-3
    lev = sorted(set(y[flat][:, 0]))
    lev = [lev[0], *[v for a, v in zip(lev, lev[1:]) if v - a > 0.01]]
    assert len(lev) in (2, 3), f"a pad is a body, with a flange or without: {lev}"

    def cap(v):
        g = shapely.union_all([shapely.Polygon(t[:, [0, 2]]).buffer(1e-3) for t in tri[flat & (np.abs(y[:, 0] - v) < 5e-3)]])
        assert g.geom_type == "Polygon" and len(g.interiors) == 1, "end face in pieces"
        return g.simplify(1e-3)

    ends = [cap(lev[0]), cap(lev[-1])] if len(lev) == 3 else [cap(lev[0])]
    body = min(ends, key=lambda g: g.area)                      # the other one is the flange
    hole = shapely.Polygon(body.interiors[0]).centroid
    r = shapely.get_coordinates(shapely.Polygon(body.exterior).minimum_rotated_rectangle)
    e = max((r[1] - r[0], r[2] - r[1]), key=lambda v: float(np.hypot(*v)))
    return dict(pin=(hole.x, hole.y), side=side, axis=math.degrees(math.atan2(e[1], e[0])),
                prisms=[(shapely.Polygon(g.exterior), a, b) for g, a, b in zip(ends, lev, lev[1:])])


def turned(parts: dict) -> list[str]:
    """The rear-pin pads drawn end for end (PAD-TURN): their long end (5.53 from the pin, the other 3.53) has to point to the front, or it meets the
    slot's end 2 mm before the rear stop. A set without the four of them is a fault too. parts: as room()."""
    rear, out, n = frames(*_PATH[-1])["rear"][:2], [], 0
    for name, tri in parts.items():
        if "Oblong Slider" not in name:
            continue
        d = pad(tri)
        if math.dist(rear, d["pin"]) > 0.1:
            continue
        n += 1
        x0, _, x1, _ = shapely.union_all([g for g, *_ in d["prisms"]]).bounds
        if (x1 - d["pin"][0]) - (d["pin"][0] - x0) < 1.0:
            out.append(f"{name}: turned end for end, long end to the rear")
    return out + ([] if n == 4 else [f"{n} pads on the rear pin, 4 expected"])


def gaps(prisms, q, y):
    """signed gap of points (x, z) = q, |y| = y to the pad"""
    best = np.full(len(q), 99.0)
    P = shapely.points(q)
    for g, a, b in prisms:
        d2 = np.where(shapely.contains(g, P), -1.0, 1.0) * shapely.distance(g.exterior, P)
        dy = np.maximum(a - y, y - b)
        out = np.hypot(np.maximum(d2, 0), np.maximum(dy, 0))
        best = np.minimum(best, np.where((d2 < 0) & (dy < 0), np.maximum(d2, dy), out))
    return best


def room(parts: dict, ps=None, only=None) -> list[dict]:
    """Least gap of every pad to every other part it comes within NEAR of. parts: {name: triangles in frame B, stowed};
    only: test of a neighbour's name. Nothing is left out: the parts a pad touches by design read about 0."""
    ps = ps or poses()
    F0, Fs = frames(*_PATH[-1]), [(p, frames(*p)) for p in ps]
    pads = {n: pad(t) for n, t in parts.items() if "Oblong Slider" in n}
    rows = []
    for n, d in pads.items():
        pin = min(("rear", "front", "closer"), key=lambda k: math.dist(F0[k][:2], d["pin"]))
        off = math.dist(F0[pin][:2], d["pin"])
        assert off < 0.1, f"{n}: its bore is {off:.2f} mm from the {pin} pin of the path"
        turn = 0.0 if pin == "rear" else (d["axis"] - F0[pin][2] + 90) % 180 - 90       # drawn upright: laid along its slot
        own = (*d["pin"], F0[pin][2] + turn)
        prisms = [(shapely.Polygon(xf(shapely.get_coordinates(g.exterior), own, (0.0, 0.0, 0.0))), a, b) for g, a, b in d["prisms"]]
        for g, *_ in prisms:
            shapely.prepare(g)
        ya, yb = prisms[0][1], prisms[-1][2]
        R = max(float(np.hypot(*shapely.get_coordinates(g.exterior).T).max()) for g, *_ in prisms) + NEAR
        for m, t in parts.items():
            if m in pads or (only and not only(m)):
                continue
            g, best = group(m), (NEAR, None)
            way = np.array([xf(np.array([F[pin][:2]]), F[g], F0[g])[0] for _, F in Fs])     # the pin's way past this part
            P = sample(t, max(ya - NEAR, 0), yb + NEAR, way, 1.42 * R)
            P = P[P[:, 1] * d["side"] > 0]
            if not len(P):
                continue
            y, T = np.abs(P[:, 1]), cKDTree(P[:, [0, 2]])
            for ((rx, tilt), F), w in zip(Fs, way):
                k = np.array(T.query_ball_point(w, R), int)
                if len(k):
                    q = xf(xf(P[k][:, [0, 2]], F0[g], F[g]), F[pin], (0.0, 0.0, 0.0))
                    v = gaps(prisms, q, y[k])
                    i = int(v.argmin())
                    if v[i] < best[0]:
                        best = (float(v[i]), dict(rear_pin_x=round(float(rx), 2), tilt=round(tilt, 1), point=np.round([q[i][0], P[k[i]][1], q[i][1]], 2).tolist()))
            if best[1]:
                rows.append(dict(pad=n.replace("~", "/"), pin=pin, part=m.replace("~", "/"), moves_with=g, gap=round(best[0], 3), at_point_in_pad_frame=best[1]))
    return sorted(rows, key=lambda r: r["gap"])


def mesh_parts(mesh_id: str) -> dict:
    """{node: triangles} of a twin mesh set, stowed"""
    import trimesh

    sc = trimesh.load(REPO / "data" / "meshes" / mesh_id / "px2.glb", force="scene")
    out = {}
    for n in sc.graph.nodes_geometry:
        T, g = sc.graph[n]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        out[n] = np.asarray(m.triangles)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh")
    ap.add_argument("--npz")
    ap.add_argument("--part", help="only neighbours whose name holds this")
    ap.add_argument("--step", type=float, default=0.5)
    ap.add_argument("--out")
    a = ap.parse_args()
    parts = mesh_parts(a.mesh) if a.mesh else dict(np.load(a.npz))
    ps = poses(a.step)
    rows = room(parts, ps, (lambda n: a.part in n) if a.part else None)
    for r in rows:
        print(json.dumps(r))
    bad = turned(parts)
    print("rear-pin pads:", bad or "the right way round")
    if a.out:
        Path(a.out).write_text(json.dumps(dict(label="simulated on CAD geometry, nominal, mm; negative = overlap, its depth", source=a.mesh or Path(a.npz).name, poses=len(ps), rear_pads_turned=bad,
                                               rear_pin_x=[STOP, round(_PATH[-1][0], 3)], rows=rows), indent=1) + "\n", encoding="utf-8", newline="\n")
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
