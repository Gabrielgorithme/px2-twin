"""CUSHION-ONE-OP: gap of the changed flanges to every other part through the carriage's whole travel (rear stop to stowed).
Neighbours: tessellation of his CAD in the stowed pose (tess.py), the lever, midarm and carriage moved by the slot / crank geometry
of tests/test_twin_motion_check.py; old flange = circle, new = circle and body joined by straight tangent sides.
    python docs/cad/CUSHION-ONE-OP/room.py scratch/cu/px2.npz
-> room.json"""
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin.core.cycle_adapters import lever_joint  # noqa: E402
from px2_twin.core.cycle_smooth import cushion_poses  # noqa: E402

PIVOT, CRANK, MIDARM, FRONT, CLOSER, ARC = (-229.89, 6.0), 86.4, 125.4, (20.0, 11.0), (5.32, 11.0), (-15.2097, 0.0)
STOP, STOWED, H, NEAR = -183.52, 104.0001, 0.25, 4.0
# flange: circle radius, body end circles (x along the slot, radius), y slab (inner, outer), pin
SHAPES = {"2x1": (3.0, [(-1.5, 2.05), (1.5, 2.05)], (2.5, 3.5), "front"),
          "2x2 Default": (3.0, [(-1.5, 2.05), (1.5, 2.05)], (12.5, 14.5), "front"),
          "2x2 RearPin_D5": (4.0, [(-2.5, 3.05), (0.5, 3.05)], (12.5, 14.5), "rear")}

OWN = {"front": ("3x33 Dowel", "M3 4mm"), "rear": ("5x33 Dowel", "M5 4mm")}


def on_arc(deg):
    p = math.radians(deg)
    fx, fz = ARC[0] + 17 * math.sin(p), 17 * math.cos(p)
    h = fz - 6
    rx = fx - math.sqrt(math.hypot(*FRONT) ** 2 - h * h)
    return rx, math.degrees(math.atan2(h, fx - rx) - math.atan2(FRONT[1], FRONT[0]))


def flat_gap(q, R, ends, new):
    """signed distance in the slot plane from points q to the flange outline (round flange, or that and the body ends in tangent sides)"""
    d = np.hypot(q[:, 0], q[:, 1]) - R
    for x, r in ends if new else ():
        if abs(x) <= R - r:                         # the body end is inside the round flange
            continue
        L, u, v = abs(x), q[:, 0] * math.copysign(1, x), np.abs(q[:, 1])
        b = (R - r) / L
        a = math.sqrt(1 - b * b)
        k = a * u - b * v                           # place along the straight side: 0 at the round flange, a L at the body end
        d = np.minimum(d, np.where(k < 0, np.hypot(u, v) - R, np.where(k > a * L, np.hypot(u - L, v) - r, b * u + a * v - R)))
    return d


def xf(pts, frm, to):
    """points (x, z) carried from pose (x, z, deg) to another"""
    a = math.radians(to[2] - frm[2])
    c, s = math.cos(a), math.sin(a)
    q = pts - np.array(frm[:2])
    return np.stack([q[:, 0] * c - q[:, 1] * s + to[0], q[:, 0] * s + q[:, 1] * c + to[1]], 1)


def sample(tri, y0, y1):
    """points at most H apart on the triangles that reach |y| in y0..y1"""
    tri = tri.astype(float)
    out = []
    while len(tri):
        a = np.abs(tri[..., 1])
        tri = tri[(a.max(1) >= y0) & (a.min(1) <= y1)]
        if not len(tri):
            break
        e = np.linalg.norm(tri - np.roll(tri, -1, axis=1), axis=2)
        big = e.max(1) > H
        out.append(tri[~big].reshape(-1, 3))
        t, i = tri[big], np.arange(int(big.sum()))
        if not len(t):
            break
        k = e[big].argmax(1)
        p, q, r = t[i, k], t[i, (k + 1) % 3], t[i, (k + 2) % 3]
        m = (p + q) / 2
        tri = np.concatenate([np.stack([p, m, r], 1), np.stack([m, q, r], 1)])
    p = np.concatenate(out) if out else np.zeros((0, 3))
    return p[np.unique(np.round(p / 0.05).astype(int), axis=0, return_index=True)[1]] if len(p) else p


def group(n):
    s = n.split("~")[-1]
    if "Oblong" in s:
        return None                                 # cushions: compared apart, below
    if n.startswith("A. Arm"):
        return "midarm" if s.startswith(("PlateMidarm", "3x27", "M3x8")) else "lever" if not s.startswith("3x33") else "static"
    if s.startswith(("PlateSliderV3", "3x33 Dowel", "5x33 Dowel", "3x7.5", "M2.5x16", "M3 4mm", "M5 4mm", "SliderSpacer")):
        return "carriage"
    return "static"


path = [on_arc(a) for a in np.linspace(0, STOWED, 1500)]
clo = np.array([(rx + CLOSER[0] * math.cos(math.radians(t)) - CLOSER[1] * math.sin(math.radians(t)),
                 6 + CLOSER[0] * math.sin(math.radians(t)) + CLOSER[1] * math.cos(math.radians(t))) for rx, t in path])
poses = [(x, 0.0) for x in np.arange(STOP, path[0][0], 0.5)] + [on_arc(a) for a in np.arange(0, STOWED, 0.5)] + [path[-1]]


def frames(rx, tilt):
    j = lever_joint(PIVOT, CRANK, MIDARM, (rx, 6.0))
    c = cushion_poses((rx, 6.0), tilt, FRONT, CLOSER, ARC, 17.0, clo)
    return {"static": (0, 0, 0), "carriage": (rx, 6.0, tilt),
            "lever": (*PIVOT, math.degrees(math.atan2(j[1] - PIVOT[1], j[0] - PIVOT[0]))),
            "midarm": (*j, math.degrees(math.atan2(6 - j[1], rx - j[0]))),
            "front": (*c["cushion_front"][0], c["cushion_front"][1]), "rear": (*c["cushion_rear"][0], c["cushion_rear"][1])}


F0 = frames(*path[-1])
Z = np.load(sys.argv[1])
rows = []
for shape, (R, ends, (ya, yb), pin) in SHAPES.items():
    for n in Z.files:
        g = group(n)
        if g is None or n.split("~")[-1].startswith(OWN[pin]):      # its own pin, and the spacer stacked on its end face: touching, as before
            continue
        P = sample(Z[n], ya - 1.0, yb + 1.0)
        if "SliderBody_" in n and len(P):           # the plate face the flange slides on, and what lies behind it
            P = P[np.abs(P[:, 1]) > ya + 0.02] if ya > 10 else P[np.abs(P[:, 1]) < yb - 0.02]
        if not len(P):
            continue
        for side in (1, -1):
            Q = P[P[:, 1] * side > 0]
            if not len(Q):
                continue
            y = np.abs(Q[:, 1])
            dy = np.maximum(np.maximum(ya - y, y - yb), 0)
            best = {"old": (99, None), "new": (99, None)}
            for rx, tilt in poses:
                F = frames(rx, tilt)
                q = xf(xf(Q[:, [0, 2]], F0[g], F[g]), F[pin], (0, 0, 0))
                near = (np.abs(q[:, 0]) < R + 2 + NEAR) & (np.abs(q[:, 1]) < R + NEAR)
                if not near.any():
                    continue
                for k in best:
                    d2 = flat_gap(q[near], R, ends, k == "new")
                    gap = np.where(d2 > 0, np.hypot(np.maximum(d2, 0), dy[near]), np.where(dy[near] > 0, dy[near], d2))
                    i = int(gap.argmin())
                    if gap[i] < best[k][0]:
                        best[k] = (float(gap[i]), (round(float(rx), 2), round(tilt, 1), Q[near][i].round(2).tolist()))
            if best["new"][0] < NEAR:
                rows.append(dict(cushion=shape, side="+y" if side > 0 else "-y", part=n.replace("~", "/"), moves_with=g,
                                 old_mm=round(best["old"][0], 2), new_mm=round(best["new"][0], 2),
                                 at_rear_pin_x_tilt_point=best["new"][1]))
                print(rows[-1], flush=True)
rows.sort(key=lambda r: r["new_mm"])
Path(__file__).with_name("room.json").write_text(json.dumps(
    {"label": "simulated geometry (CAD tessellation, points at most 0.25 mm apart)", "left_out": "own pin and spacer (touching by design), plate face it slides on, the strings; parts over 4 mm away are not listed",
     "poses": len(poses), "rear_pin_x_mm": [STOP, round(path[-1][0], 3)],
     "rows": rows}, indent=1) + "\n", encoding="utf-8", newline="\n")
