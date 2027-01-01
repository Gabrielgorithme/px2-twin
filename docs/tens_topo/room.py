"""TENS-TOPO-SETUP: everything that stands or moves near the Tensioner, over the twin's whole cycle (rest, draw, latch, lever folded, trigger, launch, ring-down), as outlines. Mesh set px2_2027-01-01, frame B, mm.

Parts inside the bow's body only turn about y and move in x-z, so their shape seen from the side is swept there (XZ). Handles, riser and cables are cut level, every 0.5 mm of height (XY).
Both hands are folded onto +y. Between two samples a part is moved in steps of 0.75 mm at most.

    python -m docs.tens_topo.room        -> scratch/tens_topo/room.pkl (about 40 s)"""
from __future__ import annotations

import json
import pickle
from argparse import Namespace

import numpy as np
from shapely import linestrings, polygonize, union_all
from shapely import polygons as polys
from shapely.affinity import affine_transform, scale
from shapely.geometry import LineString, box
from shapely.ops import unary_union

from docs.dryfire.parts.geom import REPO

SET, YM = "px2_2027-01-01", -0.05
OUT = REPO / "scratch/tens_topo"
OWN = ("Tensioner#", "CableKnob#", "M6x10 Countersunk#")
SCREWS = ("M4x12 Countersunk#", "M3x8 Countersunk#", "M3x6 Countersunk#", "M4x30#3", "M4 Nut#1")      # they sit in the bar's own holes
ZS = np.arange(9.25, 23, 0.5)
W = box(-262, YM, -150, 75)
R_CABLE = 1.5


def fold(g):
    return unary_union([g, scale(g, 1, -1, origin=(0, YM))]).intersection(W)


def level(V, F):
    """The closed surface cut at each height of ZS: {z: area in XY, folded}."""
    T, out = V[F], {}
    for z in ZS:
        d = T[:, :, 2] - z
        k = (d.min(1) < 0) & (d.max(1) > 0)
        if not k.any():
            continue
        t, e, L = T[k], d[k], []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            q = t[:, a] + (e[:, a] / (e[:, a] - e[:, b] + 1e-300))[:, None] * (t[:, b] - t[:, a])
            q[e[:, a] * e[:, b] >= 0] = np.nan
            L.append(q[:, :2])
        L = np.stack(L, 1)
        ok = ~np.isnan(L[:, :, 0])
        two = ok.sum(1) == 2
        ls = union_all(linestrings(np.round(L[two][ok[two]].reshape(-1, 2, 2), 4)))
        g = fold(unary_union([*polygonize([ls]).geoms, ls.buffer(0.02)]))
        if not g.is_empty:
            out[float(z)] = g
    return out


def side(V, F):
    """The part seen along y: area in XZ."""
    t = V[F][:, :, [0, 2]]
    u, v = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    a = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0])
    return union_all(polys(t[a > 1e-6])).buffer(0.005)


def moves(P, pm):
    """For each moving part: its poses as (R, t) in the XZ plane, applied to the part as drawn."""
    from tools import twin_motion_check as tm
    last, out = {}, {}
    for s in P["samples"]:
        poses = s.get("poses") or {}
        for pid, p in pm["parts"].items():
            pose, cad, ride = poses.get(pid), p["cad_pose"], p.get("ride_with")
            if pose is None and ride:
                pose, cad = poses.get(ride), pm["parts"][ride]["cad_pose"]
            if pose is None or abs(pose["axis_B"][1]) < 0.9:     # cams and limb tips turn about z, 90 mm and more away
                continue
            o, a = np.array(pose["origin_B"], float), pose["angle_deg"]
            o0, a0 = last.get(pid, (o, a))
            step = max(np.linalg.norm(o - o0), abs(a - a0) * np.pi / 180 * 60)
            if pid in last and step < 1e-4:
                continue
            last[pid] = (o, a)
            n = max(1, int(np.ceil(step / 0.75)))
            for k in range(1, n + 1):
                q = dict(pose, origin_B=(o0 + (o - o0) * k / n).tolist(), angle_deg=a0 + (a - a0) * k / n)
                x = tm._place(q, cad, np.array([[0, 0, 0], [1, 0, 0], [0, 0, 1.0]]))
                out.setdefault(pid, []).append([x[1, 0] - x[0, 0], x[2, 0] - x[0, 0], x[1, 2] - x[0, 2], x[2, 2] - x[0, 2], x[0, 0], x[0, 2]])
    return out


def main():
    from tools import twin_motion_check as tm
    from tools.fe.twin import part_mesh
    P = tm._payload(Namespace(payload=None, build="p2_pick", bolt_gr=190.0, ea_kN=300.0, dry_fire=True, smooth=True))
    pm, _ = tm._mesh_files(SET)
    names = [p["node"] for p in json.loads((REPO / f"data/meshes/{SET}/parts.json").read_text(encoding="utf-8"))["parts"]]
    M = {n: part_mesh(n, SET) for n in names if not n.startswith(OWN + SCREWS)}
    mv, near = moves(P, pm), box(-262, 5, -150, 24)
    rider = {n: pid for pid, p in pm["parts"].items() for n in p["nodes"]}
    xz, xy = {}, {}                                              # name: (moving, y reach, area) / (moving, {z: area})
    for n, m in M.items():
        b = m.bounds
        if n in rider and rider[n] in mv:
            g = side(m.vertices, m.faces)
            sw = unary_union([h for q in mv[rider[n]] if (h := affine_transform(g, q).intersection(near)).area > 0])
            if not sw.is_empty:
                xz[n] = (True, [float(abs(m.vertices[:, 1]).min()), float(abs(m.vertices[:, 1]).max())], sw)
        elif n not in rider and b[0, 0] < -150 and b[1, 0] > -262 and b[0, 2] < 23 and b[1, 2] > 9 and "Limb" not in n:
            if n.startswith(("Riser", "Handle", "LoadCable")):
                xy[n] = (False, level(m.vertices, m.faces))
            elif abs(b[:, 1]).max() < 12.6:
                xz[n] = (False, [float(max(0, b[0, 1], -b[1, 1])), float(abs(b[:, 1]).max())], side(m.vertices, m.faces).intersection(near))
            else:
                print("left out: ", n, b.round(1).tolist())
    cab, seen = {}, set()
    for s in P["samples"]:
        for c, sh in (s.get("shapes") or {}).items():
            L = np.asarray(sh.get("points_B", []), float)
            if not c.startswith("cable") or len(L) < 2 or (key := L.round(2).tobytes()) in seen:
                continue
            seen.add(key)
            z = L[:, 2].mean()
            assert np.ptp(L[:, 2]) < 0.3
            line = LineString(L[:, :2]).intersection(box(-262, -75, -140, 75))
            for h in ZS:
                if abs(h - z) < R_CABLE:
                    cab.setdefault(float(h), []).append(fold(line.buffer(float(np.sqrt(R_CABLE**2 - (h - z) ** 2)))))
    xy["cables over the cycle"] = (True, {h: unary_union(g) for h, g in cab.items()})
    limb = min(float(L[L[:, 0] < -150][:, 1].min()) for s in P["samples"] if "limb_left_lower" in (s.get("shapes") or {}) for L in [np.asarray(s["shapes"]["limb_left_lower"]["points_B"], float)])
    OUT.mkdir(parents=True, exist_ok=True)
    info = dict(samples=len(P["samples"]), stages=list(dict.fromkeys(f"{s['phase']}.{s['segment']}" for s in P["samples"])), limb_middle_line_y_min=round(limb, 2), limb_half_thickness=2.16)
    (OUT / "room.pkl").write_bytes(pickle.dumps((xz, xy, info)))
    print(info)
    for n, (mo, y, g) in xz.items():
        print("XZ", "moves" if mo else "fixed", n, "y", np.round(y, 1).tolist(), np.round(g.bounds, 1).tolist())
    for n, (mo, d) in xy.items():
        print("XY", "moves" if mo else "fixed", n, min(d, default=0), max(d, default=0))


if __name__ == "__main__":
    main()
