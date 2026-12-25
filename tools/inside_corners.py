"""Inside corners a cutter cannot make, read from a STEP export of a plate part (Gabriel 12-23: no sharp vertical inside corner on a
milled part, checked by script and not by eye).

The cutter stands along `axis` (z by default). Three lists come back, part mm:
  sharp   straight edges along the axis where the two walls meet at an inside angle (more than `tol_deg` off tangent)
  leaning any other edge that climbs along the axis (more than `rise_deg` out of the plane, straight or curved) and is a sharp inside corner in
          the plane square to the axis: a notch no standing mill leaves. Read at five points of the edge, face by face
  small   concave rounds standing along the axis with a radius under `r_min` (default 1.1; the lock's strict minimum is 0.6)
Closed holes (a full turn of the same radius on one axis) are drilled, not profiled: they go to `holes`, never to `small`.
A corner made by a named tool is passed in `allow` as (x, y, reason): it moves to `named` with its reason, it is not dropped.

  python -m tools.inside_corners part.step [--axis z] [--r-min 1.1]      exit code 1 when anything is left in sharp, leaning or small
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import numpy as np


def _read(gmsh, axis, tol_deg, r_min, rise_deg=5.0):
    k = "xyz".index(axis)
    a = np.eye(3)[k]
    ij = [i for i in range(3) if i != k]
    model, cos = gmsh.model, math.cos(math.radians(tol_deg))
    sharp, small, holes, leaning = [], [], [], []

    side: dict[tuple, float] = {}

    def outward(vol, f):
        """+1 or -1: what turns the surface's own normal into the outward one. Read well inside the face, away from its edges."""
        if (vol, f) not in side:
            lo, hi = model.getParametrizationBounds(2, f)
            votes = 0
            for u in (0.5, 0.37, 0.63, 0.21, 0.79, 0.11, 0.89, 0.04, 0.96):
                for v in (0.5, 0.33, 0.71, 0.13, 0.87, 0.04, 0.96):
                    uv = [lo[0] + u * (hi[0] - lo[0]), lo[1] + v * (hi[1] - lo[1])]
                    if not model.isInside(2, f, uv, True):
                        continue
                    p, n = np.array(model.getValue(2, f, uv)), np.array(model.getNormal(f, uv))
                    inside = [model.isInside(3, vol, list(p + s * 1e-3 * n)) for s in (1, -1)]
                    votes += (inside[1] > 0) - (inside[0] > 0)
                if abs(votes) > 2:
                    break
            side[vol, f] = float(np.sign(votes))
        return side[vol, f]

    def on_face(f, p):
        q = np.array(model.getClosestPoint(2, f, list(p))[0])
        return np.linalg.norm(q - p) < 2e-3 and bool(model.isInside(2, f, list(q)))

    def along_wall(f, p):
        """Unit vector from the edge point p into wall f, square to the axis; None when it cannot be told."""
        t = np.cross(a, np.array(model.getNormal(f, model.getParametrization(2, f, p))))
        for s in (2e-3, 1e-2, 5e-2):
            on = [on_face(f, p + q * s * t) for q in (1, -1)]
            if on[0] != on[1]:
                return t if on[0] else -t
        return None

    def notch(vol, e, fs, u):
        """Opening angle (deg) of the inside corner edge e makes in the plane square to the axis at parameter u; None when there is none."""
        p, d = np.array(model.getValue(1, e, [u])), np.array(model.getDerivative(1, e, [u]))
        if abs(d @ a) < math.sin(math.radians(rise_deg)) * np.linalg.norm(d):
            return None
        t = []
        for f in fs:
            q = along_wall(f, p)
            if q is None or np.linalg.norm(q) < math.sin(math.radians(rise_deg)):       # a floor, not a wall
                return None
            t.append(q / np.linalg.norm(q))
        c, w = float(np.clip(t[0] @ t[1], -1, 1)), t[0] + t[1]
        if c < -cos or c > 0.9999 or model.isInside(3, vol, list(p + 3e-3 * w / np.linalg.norm(w))):
            return None
        return p, math.degrees(math.acos(c))

    for _, vol in model.getEntities(3):
        faces = [t for _, t in model.getBoundary([(3, vol)], oriented=False)]
        by_edge: dict[int, list[int]] = {}
        for f in faces:
            for _, e in model.getBoundary([(2, f)], oriented=False):
                by_edge.setdefault(abs(e), []).append(f)
        for e, fs in by_edge.items():
            lo, hi = model.getParametrizationBounds(1, e)
            P = np.array(model.getValue(1, e, [lo[0], (lo[0] + hi[0]) / 2, hi[0]])).reshape(3, 3)
            d = P[2] - P[0]
            L = float(np.linalg.norm(d))
            straight = abs(d @ a) >= 0.9999 * L and np.linalg.norm(P[1] - (P[0] + P[2]) / 2) <= 1e-3 * L + 1e-6
            if not straight and len(set(fs)) == 2 and model.occ.getMass(1, e) > 0.1:
                hit = [q for w in (0.1, 0.3, 0.5, 0.7, 0.9) if (q := notch(vol, e, fs, lo[0] + w * (hi[0] - lo[0])))]
                if hit:
                    X = np.array([q[0] for q in hit])
                    leaning.append(dict(at=[round(float(v), 3) for v in X[len(X) // 2][ij]], ends=np.round(P[[0, 2]], 2).tolist(),
                                        opening_deg=round(min(q[1] for q in hit), 1)))
            if L < 0.02 or len(set(fs)) != 2 or abs(d @ a) < 0.9999 * L or np.linalg.norm(P[1] - (P[0] + P[2]) / 2) > 1e-3 * L + 1e-6:
                continue
            p = P[1]
            row = dict(at=[round(float(p[i]), 3) for i in ij], along=[round(float(v), 3) for v in sorted((P[0][k], P[2][k]))])
            t = [along_wall(f, p) for f in fs]
            if t[0] is None or t[1] is None:
                sharp.append(dict(row, why="walls could not be read: look at it"))
                continue
            c = float(np.clip(t[0] @ t[1], -1, 1))
            if c < -cos:                                                # one wall runs on into the other
                continue
            w = (t[0] + t[1]) / np.linalg.norm(t[0] + t[1])             # between the two walls: air there = inside corner
            if not model.isInside(3, vol, list(p + 3e-3 * w)):
                sharp.append(dict(row, opening_deg=round(math.degrees(math.acos(c)), 1)))
        cyl: dict[tuple, dict] = {}
        for f in faces:
            if model.getType(2, f) == "Plane":
                continue
            lo, hi = model.getParametrizationBounds(2, f)
            uv = [lo[i] + w * (hi[i] - lo[i]) for w in (0.35, 0.5, 0.65) for i in (0, 1)]
            n = np.array(model.getNormal(f, uv)).reshape(-1, 3)
            if np.abs(n @ a).max() > 1e-4:                              # not a wall standing along the axis
                continue
            c = float(np.max(model.getCurvature(2, f, uv)))
            if c < 1e-6 or 1 / c >= r_min:
                continue
            R, p = 1 / c, np.array(model.getValue(2, f, uv[2:4]))
            o = next((q for q in (p + R * n[1], p - R * n[1]) if model.getType(2, f) != "Cylinder" or _on_axis(model, f, q, R, a, lo, hi)), p + R * n[1])
            s = outward(vol, f)
            if s and s * n[1] @ (o - p) < 0:                            # metal on the axis side: an outside round
                continue
            area = model.occ.getMass(2, f)
            b = model.getBoundingBox(2, f)
            key = (*np.round(o[ij], 2), round(R, 3))
            q = cyl.setdefault(key, dict(area=0.0, z=[b[k], b[k + 3]], p=p))
            q["area"] += area
            q["z"] = [min(q["z"][0], b[k]), max(q["z"][1], b[k + 3])]
        for (x, y, R), q in cyl.items():
            turn = q["area"] / (R * max(q["z"][1] - q["z"][0], 1e-6))
            row = dict(at=[round(float(q["p"][i]), 3) for i in ij], centre=[float(x), float(y)], r=float(R), along=[round(float(v), 3) for v in q["z"]])
            (holes if turn > 2 * math.pi * 0.98 else small).append(row)
    return sharp, small, holes, leaning


def _on_axis(model, f, o, R, a, lo, hi):
    """Is o on the axis of cylinder f (every wall point R away from it)?"""
    P = np.array(model.getValue(2, f, [lo[0], lo[1], hi[0], hi[1], lo[0] * .8 + hi[0] * .2, lo[1] * .8 + hi[1] * .2])).reshape(-1, 3) - o
    return bool(np.abs(np.linalg.norm(P - np.outer(P @ a, a), axis=1) - R).max() < 1e-3 * max(R, 1))


def inside_corners(step, axis: str = "z", r_min: float = 1.1, tol_deg: float = 3.0, allow=(), near: float = 0.3) -> dict:
    """See the module text. `step`: path of a STEP (or BREP) file with one or more solids, mm."""
    import gmsh

    from px2_twin.sims.carriage_statics.plate_notch_round import _restore_process_env
    mine, env0 = not gmsh.isInitialized(), dict(os.environ)
    if mine:
        gmsh.initialize()               # cuts the Windows PATH short behind os.environ's back: git is then not found
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("inside_corners")
    try:
        gmsh.model.occ.importShapes(str(step))
        gmsh.model.occ.synchronize()
        assert gmsh.model.getEntities(3), f"no solid in {step}"
        sharp, small, holes, leaning = _read(gmsh, axis, tol_deg, r_min)
    finally:
        gmsh.model.remove()
        if mine:
            gmsh.finalize()
            _restore_process_env(env0)
    named, out = [], dict(sharp=[], leaning=[], small=[])
    for k, rows in (("sharp", sharp), ("leaning", leaning), ("small", small)):
        for r in rows:
            why = next((w for x, y, w in allow if math.hypot(r["at"][0] - x, r["at"][1] - y) < near), None)
            (named if why else out[k]).append(dict(r, kind=k, tool=why) if why else r)
    return dict(out, named=named, holes=holes)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", type=Path)
    ap.add_argument("--axis", default="z", choices="xyz")
    ap.add_argument("--r-min", type=float, default=1.1)
    q = ap.parse_args()
    res = inside_corners(q.step, q.axis, q.r_min)
    for k, v in res.items():
        print(k, len(v))
        for r in v:
            print("  ", json.dumps(r))
    sys.exit(1 if res["sharp"] or res["leaning"] or res["small"] else 0)
