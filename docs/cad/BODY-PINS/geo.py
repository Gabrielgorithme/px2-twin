"""BODY-PINS: his bow as triangles (mesh set of 27 December, read from his CAD by CAD-RESYNC-MOUNT) plus the new folding handle, and the lever's motion.
Frame B, mm. Simulated on CAD geometry, nominal. """
import glob
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools import pad_room as pr  # noqa: E402

REPO = HERE.parents[2]
MESH = next(p for p in (REPO / "data/meshes/px2_2026-12-27/px2.glb", REPO / "scratch/mesh1227/px2.glb") if p.exists())      # not on main yet: git show run2/CAD-RESYNC-MOUNT:data/meshes/px2_2026-12-27/px2.glb > scratch/mesh1227/px2.glb
NEW_HANDLE = Path("C:/PX2work/scratch/handle_6_solids")          # the folding handle as solved, folded; the mesh set still has the old one
OLD_HANDLE = ("HandleLeft", "HandleRight", "HandleSwivel")


def parts(handle=True):
    """{name: triangles, frame B, stowed}"""
    sc = trimesh.load(MESH, force="scene")
    out = {}
    for n in sc.graph.nodes_geometry:
        T, g = sc.graph[n]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        if handle and n.startswith(OLD_HANDLE):
            continue
        out[n] = np.asarray(m.triangles)
    if handle:
        for f in sorted(glob.glob(str(NEW_HANDLE / "*.stl"))):
            out["new handle: " + os.path.basename(f)[:-4]] = np.asarray(trimesh.load(f).triangles)
    return out


def group(n):
    return "static" if n.startswith("new handle") else pr.group(n.replace("#", " #")) if not n.startswith("3x33 Dowel#2") else "static"


def lever_group(n):
    """pad_room's groups; the mesh set's names carry no assembly, so the arm's own screws and pins are named here"""
    if n.startswith(("PlateArm", "ArmSpacer", "3x27", "M3x25#3", "M3x25#4")):
        return "lever"
    if n.startswith("PlateMidarm") or n in ("M3x8#5", "M3x8#6"):
        return "midarm"
    if n.startswith(("PlateSliderV3", "SliderSpacer", "3x33 Dowel#1", "5x33", "3x7.5", "M2.5x16", "M3 4mm", "M5 4mm")):
        return "carriage"
    if "Oblong Slider" in n:
        return "pad"
    return "static"


def sample(tri, h=0.3, x0=-250.0, x1=30.0):
    """points at most about h apart on the triangles that reach into x0..x1 and |y| < 32"""
    t, out = np.asarray(tri, float), []
    t = t[(t[..., 0].max(1) > x0) & (t[..., 0].min(1) < x1) & (np.abs(t[..., 1]).min(1) < 32)]
    while len(t):
        t = t[(t[..., 0].max(1) > x0) & (t[..., 0].min(1) < x1)]
        e = np.linalg.norm(t - np.roll(t, -1, axis=1), axis=2)
        big = e.max(1) > h
        out.append(t[~big].reshape(-1, 3))
        t = t[big]
        i, k = np.arange(len(t)), e[big].argmax(1)
        p, q, r = t[i, k], t[i, (k + 1) % 3], t[i, (k + 2) % 3]
        m = (p + q) / 2
        t = np.concatenate([np.stack([p, m, r], 1), np.stack([m, q, r], 1)])
    p = np.concatenate(out + [np.zeros((0, 3))])
    k = (np.round(p / (h / 3)).astype(np.int64) + 2**20) @ np.array([2**42, 2**21, 1])
    return p[np.unique(k, return_index=True)[1]]


def disc_gap(P, c, r, y0, y1):
    """least distance of points P to the solid disc |xz - c| <= r, y0 <= y <= y1 (0 inside)"""
    d = np.maximum(np.hypot(P[:, 0] - c[0], P[:, 2] - c[1]) - r, 0)
    y = np.maximum(np.maximum(y0 - P[:, 1], P[:, 1] - y1), 0)
    g = np.hypot(d, y)
    i = int(g.argmin())
    return float(g[i]), P[i]


def dump(name, d):
    (HERE / name).write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
