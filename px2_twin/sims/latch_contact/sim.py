"""Latch contact plugin: vectorized Python port of Nut Latch Bench engine.js."""

from __future__ import annotations

import hashlib
import importlib
import json
import math
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np

from px2_twin.core.frames import DEFAULT_NUT_ORIGIN_B, b_to_n, c_to_latch_local, n_pts_to_b, n_to_b
from px2_twin.core.paths import SNAPSHOTS_DIR
from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec, LatchSpec
from px2_twin.sims.draw_force.schema import DrawForceOutput
from px2_twin.sims.latch_contact.schema import LatchContactOutput, LatchEvent, LatchFrame, TriggerPullSample
from px2_twin.sims.stow_kinematics.schema import StowKinematicsOutput

DEG = math.pi / 180.0
# TRIG-12: arm of the string force about the nut pivot for the CAD NutV2 string groove. The groove is a concave arc
# (R 2.75 at the y +-3.4 faces, R 2.25 at the slot walls) about B(-184.1053, 25.0831); the Load string (d 3, centre
# z 25.389, CAD) pulled forward settles at the groove's deepest point, so the force is horizontal at z 25.0831.
# About the CAD bore B(-185.9867, 16.0): 9.0831 mm (CAD, 2026-12-01_asbuilt.json, saved pose; +-0.033 mm per deg of
# nut rotation). Recomputed from the snapshot in test_trig12.py.
CAD_STRING_SEAT_ARM_MM = 9.0831
# TRIG-23 (Gabriel, option b): the force line is the CAD groove's z, fixed in B whatever the nut's pivot (TRIG-14: with
# nut_base cad_nutv2 the groove stays where the CAD has it for a bore at z 16 or z 17). The cad_seat arm of a design is
# CAD_STRING_GROOVE_Z_B - the z of the pivot its nut outline is drawn about: 9.0831 about the z 16.0 bore, 8.0831 about
# z 17 (v3c17, as-built z 17). Pivot play on top of that (tolerance samples) moves the groove with the nut and leaves the
# arm alone. Never refused: on a simulator-base nut (whose own seat moves with the pivot) it is still the CAD groove
# reference.
CAD_STRING_GROOVE_Z_B = 25.0831
CAD_BORE_Z_B = 16.0
assert abs(CAD_STRING_GROOVE_Z_B - CAD_BORE_Z_B - CAD_STRING_SEAT_ARM_MM) < 1e-9


def cad_seat_arm_mm(nut_pivot_z_b: float) -> float:
    """Arm (mm) of the string force about a nut pivot at B z nut_pivot_z_b, the force horizontal at the CAD NutV2
    groove's deepest point z 25.0831 (TRIG-12, TRIG-23). Written from the bore so that z 16.0 gives the TRIG-12 constant
    bit for bit."""
    return CAD_STRING_SEAT_ARM_MM - (float(nut_pivot_z_b) - CAD_BORE_Z_B)


# The simulated string seat counts as the CAD's when its contact arm is within this of CAD_STRING_SEAT_ARM_MM (and the
# string is off the floor): 0.05 mm is 0.55 % of the arm, above the +-0.033 mm/deg the CAD arm moves with the nut over
# the +-0.16 deg the nut turns in the pull, and far below the 2.75 mm gap of today's v3 seat (TRIG-12 rework, F2).
SEAT_MATCH_TOL_MM = 0.05
TOL = 0.004
# Speed only (TRIG-18): none of these enters a result (see _overlap).
_OV_PAD = 1                 # cells (of 0.25 mm) by which the `near` grid is widened to pick candidate points
_OV_MOVE_MM = 0.20          # a candidate set is reused while no point can have moved more than this (< _OV_PAD cells)
_OV_BAND_MM = 0.25          # half height of the y band of a candidate point (checked for every point, every call)
_OV_ON_EDGE_MM2 = 1e-20     # a point this close (squared distance) to an edge is decided by _deepest itself


def _clamp(v: float, a: float, b: float) -> float:
    return a if v < a else (b if v > b else v)


def _poly_area(p: np.ndarray) -> float:
    x = p[:, 0]
    y = p[:, 1]
    return float(0.5 * np.sum(np.roll(x, 1) * y - x * np.roll(y, 1)))


def _ensure_ccw(poly: list[list[float]] | np.ndarray) -> np.ndarray:
    arr = np.asarray(poly, dtype=float).copy()
    if _poly_area(arr) < 0.0:
        arr = arr[::-1].copy()
    return arr


def _rot_pt(p: tuple[float, float] | np.ndarray, a: float) -> tuple[float, float]:
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


class _PolyPrep:
    __slots__ = (
        "poly", "ax", "ay", "ex", "ey", "l2", "inv_l2", "elen",
        "xi", "yi", "xj", "yj", "dy_edge", "dx_edge",
        "pts", "bb", "near", "gx", "gy", "h", "edges_list", "rings",
        "near_rows", "near_wide", "e_ylo", "e_yhi",
    )

    def __init__(self, poly: np.ndarray | list[np.ndarray]) -> None:
        # One ring (N x 2 array) or a list of disjoint rings (a part made of several plates in different y
        # layers, seen by one neighbour). Edges never join two rings; inside = even-odd over all edges.
        rings = [np.asarray(r, dtype=float) for r in poly] if isinstance(poly, list) else [np.asarray(poly, dtype=float)]
        self.rings = rings
        poly = np.vstack(rings)
        self.poly = poly
        n = len(poly)
        a = np.vstack([np.roll(r, 1, axis=0) for r in rings])
        b = poly
        self.ax = a[:, 0].copy()
        self.ay = a[:, 1].copy()
        self.ex = (b[:, 0] - a[:, 0]).copy()
        self.ey = (b[:, 1] - a[:, 1]).copy()
        self.l2 = self.ex * self.ex + self.ey * self.ey
        self.inv_l2 = np.where(self.l2 > 0.0, 1.0 / np.where(self.l2 > 0.0, self.l2, 1.0), 0.0)
        self.elen = np.sqrt(self.l2)

        self.xi = poly[:, 0].copy()
        self.yi = poly[:, 1].copy()
        self.xj = a[:, 0].copy()
        self.yj = a[:, 1].copy()
        self.dy_edge = self.yj - self.yi
        self.dx_edge = self.xj - self.xi

        self.edges_list = [
            (
                float(self.ax[i]),
                float(self.ay[i]),
                float(self.ex[i]),
                float(self.ey[i]),
                float(self.inv_l2[i]),
                float(self.elen[i]),
                float(self.xi[i]),
                float(self.yi[i]),
                float(self.xj[i]),
                float(self.yj[i]),
            )
            for i in range(n)
        ]

        pts_list: list[np.ndarray] = []
        for i in range(n):
            p0 = a[i]
            p1 = b[i]
            seg_len = math.hypot(float(p1[0] - p0[0]), float(p1[1] - p0[1]))
            m = max(1, int(math.ceil(seg_len / 0.3)))
            ks = np.arange(m, dtype=float)[:, None] / m
            pts_list.append(p0 + (p1 - p0) * ks)
        self.pts = np.vstack(pts_list)

        xmin, ymin = float(poly[:, 0].min()), float(poly[:, 1].min())
        xmax, ymax = float(poly[:, 0].max()), float(poly[:, 1].max())
        self.bb = (xmin, ymin, xmax, ymax)
        h = 0.25
        self.h = h
        gx = max(1, int(math.ceil((xmax - xmin) / h)))
        gy = max(1, int(math.ceil((ymax - ymin) / h)))
        self.gx = gx
        self.gy = gy

        xs = xmin + (np.arange(gx, dtype=float) + 0.5) * h
        ys = ymin + (np.arange(gy, dtype=float) + 0.5) * h
        grid_x, grid_y = np.meshgrid(xs, ys)
        d_arr, _, _ = self.sd_batch(grid_x.ravel(), grid_y.ravel())
        self.near = (d_arr < 0.18).reshape(gy, gx)

        # Speed only (TRIG-18), no result depends on these: see _overlap and edges_within.
        self.near_rows = [row.tobytes() for row in self.near]       # near[iy][ix] without an array lookup
        # near_wide[j + PAD, i + PAD] = some `near` cell within _OV_PAD cells of cell (i, j), cells outside the box
        # included: a point that is not in a near_wide cell cannot be in a near cell after moving < _OV_PAD * h.
        k = _OV_PAD
        wide = np.zeros((gy + 4 * k, gx + 4 * k), dtype=bool)
        wide[2 * k:2 * k + gy, 2 * k:2 * k + gx] = self.near
        acc = np.zeros((gy + 2 * k, gx + 2 * k), dtype=bool)
        for dj in range(2 * k + 1):
            for di in range(2 * k + 1):
                acc |= wide[dj:dj + gy + 2 * k, di:di + gx + 2 * k]
        self.near_wide = acc
        self.e_ylo = np.minimum(self.yi, self.yj)
        self.e_yhi = np.maximum(self.yi, self.yj)

    def edges_within(self, x: float, y: float, rho: float) -> list[tuple]:
        """The edges (same tuples and order as edges_list) that decide sd_single at every point within rho of
        (x, y): any edge that can be the nearest one there, and any edge a horizontal ray from there can cross.
        sd_single over this list returns the same three floats as over all edges (TRIG-18, speed only).

        Nearest: with dmin the distance from (x, y) to the outline, a point within rho is at most dmin + rho from
        the outline and at least d - rho from an edge at distance d; edges with d > dmin + 2 rho + 0.001 are left
        out, they are farther than the nearest by 0.001 mm at least. Crossings: an edge is crossed only if its y
        range contains the point's y; edges whose y range misses [y - rho, y + rho] by 0.001 mm are left out."""
        dx = x - self.ax
        dy = y - self.ay
        t = np.clip((dx * self.ex + dy * self.ey) * self.inv_l2, 0.0, 1.0)
        d = np.hypot(dx - t * self.ex, dy - t * self.ey)
        keep = (d <= float(d.min()) + 2.0 * rho + 1e-3) | ((self.e_yhi >= y - rho - 1e-3) & (self.e_ylo <= y + rho + 1e-3))
        el = self.edges_list
        return [el[i] for i in np.nonzero(keep)[0].tolist()]

    def inside_batch(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        x_col = x[:, None]
        y_col = y[:, None]
        cond1 = (self.yi[None, :] > y_col) != (self.yj[None, :] > y_col)
        denom = np.where(self.dy_edge != 0.0, self.dy_edge, 1.0)[None, :]
        x_int = self.dx_edge[None, :] * (y_col - self.yi[None, :]) / denom + self.xi[None, :]
        return (np.sum(cond1 & (x_col < x_int), axis=1) & 1) == 1

    def sd_batch(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        x_col = x[:, None]
        y_col = y[:, None]
        dx = x_col - self.ax[None, :]
        dy = y_col - self.ay[None, :]
        t = (dx * self.ex[None, :] + dy * self.ey[None, :]) * self.inv_l2[None, :]
        t = np.clip(t, 0.0, 1.0)
        cx = self.ax[None, :] + t * self.ex[None, :]
        cy = self.ay[None, :] + t * self.ey[None, :]
        d2 = (x_col - cx) ** 2 + (y_col - cy) ** 2
        bi = np.argmin(d2, axis=1)
        idx = np.arange(len(x))
        best_d = np.sqrt(d2[idx, bi])
        bx = cx[idx, bi]
        by = cy[idx, bi]
        inside = self.inside_batch(x, y)

        nx = np.empty_like(best_d)
        ny = np.empty_like(best_d)
        far = best_d > 1e-7
        nx[far] = (x[far] - bx[far]) / best_d[far]
        ny[far] = (y[far] - by[far]) / best_d[far]
        neg = far & inside
        nx[neg] = -nx[neg]
        ny[neg] = -ny[neg]
        if not np.all(far):
            nf = ~far
            bi_nf = bi[nf]
            el = np.where(self.elen[bi_nf] > 0.0, self.elen[bi_nf], 1.0)
            nx[nf] = self.ey[bi_nf] / el
            ny[nf] = -self.ex[bi_nf] / el
        signed_d = np.where(inside, -best_d, best_d)
        return signed_d, nx, ny

    def sd_single(self, x: float, y: float, edges: list[tuple] | None = None) -> tuple[float, float, float]:
        """Signed distance and outward normal at one point. `edges`: a list from edges_within that covers (x, y)
        (same result, fewer edges to visit)."""
        if edges is None:
            edges = self.edges_list
        best = 1e30
        bx = 0.0
        by = 0.0
        be = edges[0]
        inside = False
        for e in edges:
            ax, ay, ex, ey, inv_l2, _el, xi, yi, xj, yj = e
            t = ((x - ax) * ex + (y - ay) * ey) * inv_l2 if inv_l2 > 0.0 else 0.0
            if t < 0.0:
                t = 0.0
            elif t > 1.0:
                t = 1.0
            cx = ax + t * ex
            cy = ay + t * ey
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 < best:
                best = d2
                bx = cx
                by = cy
                be = e
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                inside = not inside
        d = math.sqrt(best)
        if d > 1e-7:
            nx = (x - bx) / d
            ny = (y - by) / d
            if inside:
                nx = -nx
                ny = -ny
        else:
            _, _, ex, ey, _, el, *_ = be
            el = el or 1.0
            nx = ey / el
            ny = -ex / el
        return (-d if inside else d), nx, ny


class _Body:
    def __init__(self, name: str, px: float, py: float, deg: float, poly: np.ndarray) -> None:
        self.name = name
        self.px = float(px)
        self.py = float(py)
        self.g = _PolyPrep(poly)
        self.max_r = float(np.max(np.hypot(poly[:, 0], poly[:, 1])))
        self.deg = 0.0
        self.c = 1.0
        self.s = 0.0
        self.upper: list[_Body] = []
        self.lower: list[_Body] = []
        self.cfg: dict[str, Any] = {}
        self.cache: dict[str, dict[tuple, dict | None]] = {}
        # geometry seen by a specific neighbour (name -> (_PolyPrep, max_r)); e.g. a forked sear whose cheeks sit
        # outside the nut's y band: the nut only meets the centre plate and the cross dowel.
        self.alt: dict[str, tuple[_PolyPrep, float]] = {}
        self.set(deg)

    def geom_for(self, other: str) -> tuple["_PolyPrep", float]:
        return self.alt.get(other, (self.g, self.max_r))

    def set(self, deg: float) -> None:
        self.deg = float(deg)
        rad = self.deg * DEG
        self.c = math.cos(rad)
        self.s = math.sin(rad)


def _apart(A: _Body, B: _Body, gA: _PolyPrep, rA: float, gB: _PolyPrep, rB: float) -> bool:
    """True when the two bodies cannot touch: pivot distance against the radii, then the rotated bounding boxes."""
    dx_ab = A.px - B.px
    dy_ab = A.py - B.py
    rmax = rA + rB
    if dx_ab * dx_ab + dy_ab * dy_ab > rmax * rmax:
        return True

    # Exact rotated world-AABB rejection before array transforms
    ax0, ay0, ax1, ay1 = gA.bb
    ac, as_ = A.c, A.s
    if ac >= 0.0:
        axx0, axx1 = ax0 * ac, ax1 * ac
        ayy0, ayy1 = ay0 * ac, ay1 * ac
    else:
        axx0, axx1 = ax1 * ac, ax0 * ac
        ayy0, ayy1 = ay1 * ac, ay0 * ac
    if as_ >= 0.0:
        axx0 -= ay1 * as_
        axx1 -= ay0 * as_
        ayy0 += ax0 * as_
        ayy1 += ax1 * as_
    else:
        axx0 -= ay0 * as_
        axx1 -= ay1 * as_
        ayy0 += ax1 * as_
        ayy1 += ax0 * as_
    bx0, by0, bx1, by1 = gB.bb
    bc, bs = B.c, B.s
    if bc >= 0.0:
        bxx0, bxx1 = bx0 * bc, bx1 * bc
        byy0, byy1 = by0 * bc, by1 * bc
    else:
        bxx0, bxx1 = bx1 * bc, bx0 * bc
        byy0, byy1 = by1 * bc, by0 * bc
    if bs >= 0.0:
        bxx0 -= by1 * bs
        bxx1 -= by0 * bs
        byy0 += bx0 * bs
        byy1 += bx1 * bs
    else:
        bxx0 -= by0 * bs
        bxx1 -= by1 * bs
        byy0 += bx1 * bs
        byy1 += bx0 * bs
    if (A.px + axx1 < B.px + bxx0) or (A.px + axx0 > B.px + bxx1) or (A.py + ayy1 < B.py + byy0) or (A.py + ayy0 > B.py + byy1):
        return True
    return False


def _deepest(A: _Body, B: _Body) -> dict | None:
    gA, rA = A.geom_for(B.name)
    gB, rB = B.geom_for(A.name)
    if _apart(A, B, gA, rA, gB, rB):
        return None

    b_cache = B.cache.setdefault(A.name, {})
    ckey = (A.deg, B.deg, A.px, A.py)
    if ckey in b_cache:
        return b_cache[ckey]

    best: dict | None = None
    for p_idx in (0, 1):
        P = B if p_idx else A
        Q = A if p_idx else B
        gP = gB if p_idx else gA
        gQ = gA if p_idx else gB
        pts = gP.pts
        bb = gQ.bb
        # Transform P.pts into Q local frame
        wx = P.px + pts[:, 0] * P.c - pts[:, 1] * P.s - Q.px
        wy = P.py + pts[:, 0] * P.s + pts[:, 1] * P.c - Q.py
        lx = wx * Q.c + wy * Q.s
        ly = -wx * Q.s + wy * Q.c

        mask = (lx >= bb[0]) & (lx < bb[2]) & (ly >= bb[1]) & (ly < bb[3])
        if not np.any(mask):
            continue
        lx_m = lx[mask]
        ly_m = ly[mask]
        wx_m = wx[mask]
        wy_m = wy[mask]

        ix = np.clip(((lx_m - bb[0]) / gQ.h).astype(int), 0, gQ.gx - 1)
        iy = np.clip(((ly_m - bb[1]) / gQ.h).astype(int), 0, gQ.gy - 1)
        near_mask = gQ.near[iy, ix]
        if not np.any(near_mask):
            continue
        lx_n = lx_m[near_mask]
        ly_n = ly_m[near_mask]
        wx_n = wx_m[near_mask]
        wy_n = wy_m[near_mask]

        inside_mask = gQ.inside_batch(lx_n, ly_n)
        if not np.any(inside_mask):
            continue
        lx_i = lx_n[inside_mask]
        ly_i = ly_n[inside_mask]
        wx_i = wx_n[inside_mask]
        wy_i = wy_n[inside_mask]

        sd, nx_l, ny_l = gQ.sd_batch(lx_i, ly_i)
        neg_mask = sd < 0.0
        if not np.any(neg_mask):
            continue
        depths = -sd[neg_mask]
        k = int(np.argmax(depths))
        depth = float(depths[k])
        if best is None or depth > best["depth"]:
            nx = float(nx_l[neg_mask][k])
            ny = float(ny_l[neg_mask][k])
            best = {
                "depth": depth,
                "x": float(wx_i[neg_mask][k] + Q.px),
                "y": float(wy_i[neg_mask][k] + Q.py),
                "nx": nx * Q.c - ny * Q.s,
                "ny": nx * Q.s + ny * Q.c,
                "inB": p_idx == 0,
            }

    if len(b_cache) > 64:
        b_cache.clear()
    b_cache[ckey] = best
    return best


def _overlap_candidates(P: _Body, Q: _Body, gP: _PolyPrep, gQ: _PolyPrep) -> tuple | None:
    """Sample points of P that lie in or near Q at this pose (in a near_wide cell of Q); with each, the y band
    it may be in while the set is in use and the edges of Q whose y range reaches that band."""
    pts = gP.pts
    wx = P.px + pts[:, 0] * P.c - pts[:, 1] * P.s - Q.px
    wy = P.py + pts[:, 0] * P.s + pts[:, 1] * P.c - Q.py
    lx = wx * Q.c + wy * Q.s
    ly = -wx * Q.s + wy * Q.c
    k, h, bb = _OV_PAD, gQ.h, gQ.bb
    jx = np.floor((lx - bb[0]) / h).astype(int) + k
    jy = np.floor((ly - bb[1]) / h).astype(int) + k
    idx = np.nonzero((jx >= 0) & (jx < gQ.gx + 2 * k) & (jy >= 0) & (jy < gQ.gy + 2 * k))[0]
    idx = idx[gQ.near_wide[jy[idx], jx[idx]]]
    if len(idx) == 0:
        return None
    el = gQ.edges_list
    y0 = ly[idx]
    reach = (gQ.e_yhi[None, :] >= (y0 - _OV_BAND_MM)[:, None]) & (gQ.e_ylo[None, :] <= (y0 + _OV_BAND_MM)[:, None])
    # the points as Python floats (same values as the array elements), in the order of gP.pts
    return [(x, y, yc - _OV_BAND_MM + 1e-6, yc + _OV_BAND_MM - 1e-6, [el[i] for i in np.nonzero(row)[0].tolist()])
            for x, y, yc, row in zip(pts[idx, 0].tolist(), pts[idx, 1].tolist(), y0.tolist(), reach)]


def _overlap(A: _Body, B: _Body, store: dict) -> bool:
    """Exactly `(_deepest(A, B) or {"depth": 0.0})["depth"] > 0.0`, for the contact searches of the pull statics,
    which ask it about 40 times per pose and only use the sign (TRIG-18: speed, same results).

    _deepest transforms every sample point of each body into the other's axes, keeps those that fall in the box, in
    a `near` cell and inside the outline, and returns a positive depth when one of them has a negative signed
    distance, that is, when it is inside and not exactly on an edge. Here the same test is made point by point on
    a few candidates only: the sample points within _OV_PAD cells of a near cell at a reference pose. The set is
    kept while the two bodies have turned so little since that no point can have moved more than _OV_MOVE_MM, so
    no other point can have reached a near cell. For each candidate the coordinates are computed with the same
    operations in the same order as in _deepest (same floats), then the same box and cell tests, then the same
    crossing count over the edges that can be crossed (those whose y range contains the point). Whenever the
    short cut cannot be guaranteed (a point outside the y band its edges were chosen for, or inside and within
    1e-10 mm of an edge) the answer is taken from _deepest."""
    gA, rA = A.geom_for(B.name)
    gB, rB = B.geom_for(A.name)
    if _apart(A, B, gA, rA, gB, rB):
        return False
    key = (A.name, B.name)
    ent = store.get(key)
    if ent is not None:
        ref = ent[0]
        if (ref[2] != A.px or ref[3] != A.py or ref[4] != B.px or ref[5] != B.py or ref[7] is not gA or ref[8] is not gB
                or abs(A.deg - ref[0]) + abs(B.deg - ref[1]) > ref[6]):
            ent = None
    if ent is None:
        reach = math.hypot(A.px - B.px, A.py - B.py) + rA + rB      # no point is farther than this from either pivot
        ent = ((A.deg, B.deg, A.px, A.py, B.px, B.py, _OV_MOVE_MM / (reach * DEG), gA, gB),
               _overlap_candidates(A, B, gA, gB), _overlap_candidates(B, A, gB, gA))
        store[key] = ent
    for p_idx in (0, 1):
        cand = ent[1 + p_idx]
        if cand is None:
            continue
        P = B if p_idx else A
        Q = A if p_idx else B
        gQ = gA if p_idx else gB
        b0, b1, b2, b3 = gQ.bb
        h, gx1, gy1, near = gQ.h, gQ.gx - 1, gQ.gy - 1, gQ.near_rows
        ppx, ppy, pc, ps = P.px, P.py, P.c, P.s
        qpx, qpy, qc, qs = Q.px, Q.py, Q.c, Q.s
        for x, y, y_lo, y_hi, edges in cand:
            wx = ppx + x * pc - y * ps - qpx
            wy = ppy + x * ps + y * pc - qpy
            lx = wx * qc + wy * qs
            ly = -wx * qs + wy * qc
            if not (lx >= b0 and lx < b2 and ly >= b1 and ly < b3):
                continue
            ix = int((lx - b0) / h)
            iy = int((ly - b1) / h)
            if not near[gy1 if iy > gy1 else (0 if iy < 0 else iy)][gx1 if ix > gx1 else (0 if ix < 0 else ix)]:
                continue
            if not (y_lo <= ly <= y_hi):
                return _overlap_full(A, B)
            inside = False
            for _ax, _ay, _ex, _ey, _inv, _el, xi, yi, xj, yj in edges:
                if (yi > ly) != (yj > ly) and lx < (xj - xi) * (ly - yi) / (yj - yi) + xi:
                    inside = not inside
            if not inside:
                continue
            # inside: the signed distance is negative unless the point is exactly on an edge
            for ax, ay, ex, ey, inv_l2, _el, _xi, _yi, _xj, _yj in edges:
                t = ((lx - ax) * ex + (ly - ay) * ey) * inv_l2
                if t < 0.0:
                    t = 0.0
                elif t > 1.0:
                    t = 1.0
                dx = lx - (ax + t * ex)
                dy = ly - (ay + t * ey)
                if dx * dx + dy * dy < _OV_ON_EDGE_MM2:
                    return _overlap_full(A, B)
            return True
    return False


def _overlap_full(A: _Body, B: _Body) -> bool:
    ct = _deepest(A, B)
    return bool(ct) and ct["depth"] > 0.0


class _ExactST:
    """Exact sear-trigger contact for the pull statics (TRIG-01): the sear tail dowel as a true circle against the
    trigger blade as a chain of true lines and arcs (face, release-edge break, spine), both taken from the
    generator's features (trigger_v3.contact_features), in each body's local N axes.

    The exported outlines facet these arcs, so the polygon contact normal jumps by 5-7 deg from facet to facet and
    spikes at vertex-vertex transitions; here the normal is continuous along the whole roll-over."""

    def __init__(self, dowel_c: tuple[float, float], r: float, chain: list[dict[str, Any]]) -> None:
        self.c = (float(dowel_c[0]), float(dowel_c[1]))
        self.r = float(r)
        self.chain = chain

    @staticmethod
    def _closest(prim: dict[str, Any], q: tuple[float, float]) -> tuple[float, float]:
        p0, p1 = prim["p0"], prim["p1"]
        if prim["type"] == "arc":
            c, r = prim["c"], prim["r"]
            vx, vy = q[0] - c[0], q[1] - c[1]
            a0 = (p0[0] - c[0], p0[1] - c[1])
            a1 = (p1[0] - c[0], p1[1] - c[1])
            turn = a0[0] * a1[1] - a0[1] * a1[0]
            n = math.hypot(vx, vy)
            if n > 1e-12 and (a0[0] * vy - a0[1] * vx) * turn >= 0.0 and (vx * a1[1] - vy * a1[0]) * turn >= 0.0:
                return (c[0] + r * vx / n, c[1] + r * vy / n)
            d0 = math.hypot(q[0] - p0[0], q[1] - p0[1])
            d1 = math.hypot(q[0] - p1[0], q[1] - p1[1])
            return (p0[0], p0[1]) if d0 <= d1 else (p1[0], p1[1])
        ex, ey = p1[0] - p0[0], p1[1] - p0[1]
        l2 = ex * ex + ey * ey
        t = _clamp(((q[0] - p0[0]) * ex + (q[1] - p0[1]) * ey) / l2, 0.0, 1.0) if l2 > 0.0 else 0.0
        return (p0[0] + t * ex, p0[1] + t * ey)

    def _local(self, sear: _Body, trig: _Body) -> tuple[tuple[float, float], float, tuple[float, float], int]:
        """(dowel centre, distance, closest point, chain index), all in the chain body's local axes."""
        wx = sear.px + self.c[0] * sear.c - self.c[1] * sear.s - trig.px
        wy = sear.py + self.c[0] * sear.s + self.c[1] * sear.c - trig.py
        q = (wx * trig.c + wy * trig.s, -wx * trig.s + wy * trig.c)     # dowel centre in trigger local axes
        best = None
        for i, prim in enumerate(self.chain):
            cp = self._closest(prim, q)
            dist = math.hypot(q[0] - cp[0], q[1] - cp[1])
            if best is None or dist < best[0]:
                best = (dist, cp, i)
        dist, cp, i = best
        return q, dist, cp, i

    def flat_distance(self, sear: _Body, trig: _Body) -> dict[str, Any]:
        """TRIG-20 (Gabriel's decision A, 2026-12-01): the distance along the flat (chain[0], the ground face) from
        the exact contact point to the nearer tangent point where an edge break starts (p1: the release / catch edge
        break in the chain; p0: the break at the other end of the face, which the generator also builds), on the
        true features. 0 when the contact is not on the flat (it is on the edge break or beyond). With the feature in
        contact, which end governs, and the gap of the exact contact at this pose."""
        q, dist, cp, i = self._local(sear, trig)
        flat = self.chain[0]
        if i == 0:
            d1 = math.hypot(cp[0] - flat["p1"][0], cp[1] - flat["p1"][1])
            d0 = math.hypot(cp[0] - flat["p0"][0], cp[1] - flat["p0"][1])
            d, end = (d1, "p1") if d1 <= d0 else (d0, "p0")
        else:
            d, end = 0.0, "off_flat"
        return {"dist_mm": d, "end": end, "feature": self.chain[i].get("name", str(i)), "gap": dist - self.r}

    def eval(self, sear: _Body, trig: _Body) -> dict[str, Any]:
        """gap (mm, > 0 = clear), contact point on the blade (world N), unit normal from the blade to the dowel
        centre (world N), the feature in contact, and on_end = the closest point is a free end of the chain (the
        dowel has left the modelled features)."""
        q, dist, cp, i = self._local(sear, trig)
        first, last = self.chain[0]["p0"], self.chain[-1]["p1"]
        on_end = (math.hypot(cp[0] - first[0], cp[1] - first[1]) < 1e-12
                  or math.hypot(cp[0] - last[0], cp[1] - last[1]) < 1e-12)
        ux, uy = ((q[0] - cp[0]) / dist, (q[1] - cp[1]) / dist) if dist > 1e-12 else (0.0, 0.0)
        return {
            "gap": dist - self.r,
            "x": trig.px + cp[0] * trig.c - cp[1] * trig.s,
            "y": trig.py + cp[0] * trig.s + cp[1] * trig.c,
            "ux": ux * trig.c - uy * trig.s,
            "uy": ux * trig.s + uy * trig.c,
            "feature": self.chain[i].get("name", str(i)),
            "on_end": on_end,
        }


class _Kin:
    def __init__(self, cfg: dict[str, Any]) -> None:
        self.cfg = cfg
        pins = cfg["slider"]["pins"]
        self.pL = pins[0]["p"]
        self.pU = pins[1]["p"]
        self.L = math.hypot(self.pU[0] - self.pL[0], self.pU[1] - self.pL[1])
        self.a0 = math.atan2(self.pU[1] - self.pL[1], self.pU[0] - self.pL[0])
        self.up = np.asarray(cfg["tracks"]["upper"], dtype=float)
        self.lo = np.asarray(cfg["tracks"]["lower"], dtype=float)
        diffs = np.diff(self.up, axis=0)
        self.cum = np.concatenate([[0.0], np.cumsum(np.hypot(diffs[:, 0], diffs[:, 1]))])
        total = float(self.cum[-1])

        found = -1.0
        u = 0.0
        while u <= total:
            if self.lower(u) is not None:
                found = u
                break
            u += 0.05
        if found < 0.0:
            self.ok = False
            self.uMin = 0.0
            self.tAvail = 0.0
            return
        if found > 0.0:
            a, b = found - 0.05, found
            for _ in range(20):
                m = 0.5 * (a + b)
                if self.lower(m) is not None:
                    b = m
                else:
                    a = m
            found = b
        self.ok = True
        self.uMin = found
        end = found
        u = found
        while u <= total:
            if self.lower(u) is not None:
                end = u
            else:
                break
            u += 0.25
        self.tAvail = end - found

    def _path_at(self, s: float) -> tuple[float, float]:
        if s <= 0.0:
            return float(self.up[0, 0]), float(self.up[0, 1])
        if s >= self.cum[-1]:
            return float(self.up[-1, 0]), float(self.up[-1, 1])
        i = int(np.searchsorted(self.cum, s, side="right"))
        f = (s - self.cum[i - 1]) / (self.cum[i] - self.cum[i - 1] or 1.0)
        return (
            float(self.up[i - 1, 0] + f * (self.up[i, 0] - self.up[i - 1, 0])),
            float(self.up[i - 1, 1] + f * (self.up[i, 1] - self.up[i - 1, 1])),
        )

    def lower(self, u: float) -> tuple[float, float] | None:
        ux, uy = self._path_at(u)
        best: tuple[float, float] | None = None
        rear = -1.0 if self.cfg["slider"].get("lowerPinAhead") else 1.0
        r = self.L
        for i in range(1, len(self.lo)):
            x0, y0 = float(self.lo[i - 1, 0]), float(self.lo[i - 1, 1])
            dx, dy = float(self.lo[i, 0] - x0), float(self.lo[i, 1] - y0)
            ax, ay = x0 - ux, y0 - uy
            A = dx * dx + dy * dy
            B = 2.0 * (ax * dx + ay * dy)
            C = ax * ax + ay * ay - r * r
            D = B * B - 4.0 * A * C
            if A == 0.0 or D < 0.0:
                continue
            sq = math.sqrt(D)
            for k in (-1.0, 1.0):
                t = (-B + k * sq) / (2.0 * A)
                if -1e-9 <= t <= 1.0 + 1e-9:
                    px = x0 + t * dx
                    py = y0 + t * dy
                    if (px - ux) * rear > 0.0 and (best is None or (px - best[0]) * rear > 0.0):
                        best = (px, py)
        return best

    def pose(self, t: float) -> dict[str, float]:
        u = self.uMin + _clamp(t, 0.0, self.tAvail)
        ux, uy = self._path_at(u)
        lw = self.lower(u) or (float(self.lo[0, 0]), float(self.lo[0, 1]))
        phi = math.atan2(uy - lw[1], ux - lw[0]) - self.a0
        return {
            "x": lw[0],
            "y": lw[1],
            "phi": phi,
            "c": math.cos(phi),
            "s": math.sin(phi),
            "px": float(self.pL[0]),
            "py": float(self.pL[1]),
        }


def _to_world(ps: dict[str, float], p: tuple[float, float] | list[float]) -> tuple[float, float]:
    x = p[0] - ps["px"]
    y = p[1] - ps["py"]
    return (ps["x"] + x * ps["c"] - y * ps["s"], ps["y"] + x * ps["s"] + y * ps["c"])


def _to_local(ps: dict[str, float], w: tuple[float, float]) -> tuple[float, float]:
    x = w[0] - ps["x"]
    y = w[1] - ps["y"]
    return (ps["px"] + x * ps["c"] + y * ps["s"], ps["py"] - x * ps["s"] + y * ps["c"])


def _path_dir(pts: list[list[float]], pt: tuple[float, float]) -> tuple[float, float]:
    best = 1e30
    d_out = (-1.0, 0.0)
    for i in range(1, len(pts)):
        ax, ay = pts[i - 1]
        ex, ey = pts[i][0] - ax, pts[i][1] - ay
        l2 = ex * ex + ey * ey
        if l2 <= 0.0:
            continue
        t = _clamp(((pt[0] - ax) * ex + (pt[1] - ay) * ey) / l2, 0.0, 1.0)
        d = math.hypot(pt[0] - ax - t * ex, pt[1] - ay - t * ey)
        if d < best:
            best = d
            l = math.sqrt(l2)
            d_out = (ex / l, ey / l)
    return d_out


def _bush_frame(cfg: dict[str, Any], ps: dict[str, float], b: dict[str, Any]) -> tuple[float, float, float]:
    pins = cfg["slider"]["pins"]
    pin = pins[b["pin"]] if b["pin"] < len(pins) else pins[0]
    w = _to_world(ps, pin["p"])
    if b["follow"] == "plate":
        a = ps["phi"]
    else:
        d = _path_dir(cfg["tracks"]["lower" if b["pin"] == 0 else "upper"], w)
        a = math.atan2(d[1], d[0])
    return w[0], w[1], a


class _LatchSim:
    def __init__(self, cfg: dict[str, Any]) -> None:
        self.cfg = cfg
        self.nut: _Body
        self.searB: _Body | None = None
        self.trigB: _Body | None = None
        self.bush: list[_Body] = []
        self.slider_prep: _PolyPrep
        self.kin: _Kin
        self.tMax = 0.0
        self.minPush = 0.0
        self.minPush_st = 0.0
        self.t = 0.0
        self.dir = 0
        self.fired = False
        self.act = False
        self.pull = 0.0
        self.trig_pull_override_deg: float | None = None
        self.held = False
        self.latched = False
        self.sear = False
        self.sx = 0.0
        self.sy = 0.0
        self.braceX = -1e9
        self.holder = "slider"
        self.pose: dict[str, float] = {}
        self.events: list[dict[str, Any]] = []
        self.blocked: dict[tuple, bool] = {}
        self.metrics: dict[str, Any] = {}
        self.lastTh: float | None = None
        self.push: float | None = None
        self.interf = 0.0
        self.interfWhat = ""
        self.pinGap = 1e9
        self.build()
        self.reset()

    @property
    def th(self) -> float:
        return self.nut.deg

    @th.setter
    def th(self, v: float) -> None:
        self.nut.set(v)

    def build(self) -> None:
        c = self.cfg
        self.blocked = {}
        self._ov: dict = {}     # candidate points of _overlap, per pair of bodies (speed only)
        nut_poly = _ensure_ccw(c["nut"]["poly"])
        slider_poly = _ensure_ccw(c["slider"]["poly"])
        self.slider_prep = _PolyPrep(slider_poly)

        self.nut = _Body("nut", c["nut"]["pivot"][0], c["nut"]["pivot"][1], 0.0, nut_poly)
        self.searB = None
        self.trigB = None
        parts = c.get("parts", {})
        if parts.get("sear"):
            self.searB = _Body("sear", parts["sear"]["pivot"][0], parts["sear"]["pivot"][1], 0.0, _ensure_ccw(parts["sear"]["poly"]))
            if parts["sear"].get("poly_vs_nut"):
                rings = [_ensure_ccw(r) for r in parts["sear"]["poly_vs_nut"]]
                self.searB.alt["nut"] = (_PolyPrep(rings), float(max(np.max(np.hypot(r[:, 0], r[:, 1])) for r in rings)))
        if parts.get("trigger"):
            self.trigB = _Body("trigger", parts["trigger"]["pivot"][0], parts["trigger"]["pivot"][1], 0.0, _ensure_ccw(parts["trigger"]["poly"]))

        self.nut.lower = [self.searB] if self.searB else ([self.trigB] if self.trigB else [])
        if self.searB:
            self.searB.lower = [self.trigB] if self.trigB else []
        if self.trigB:
            self.trigB.lower = []
        self.nut.upper = []
        if self.searB:
            self.searB.upper = [self.nut]
        if self.trigB:
            self.trigB.upper = [self.searB, self.nut] if self.searB else [self.nut]

        # CLOSER-IN-SIM: the midarm turns on the rear pin; its plate stops the closing nut. Not a bushing: it is on the lever.
        m = c.get("midarm")
        self.midarm = _Body("midarm", 0.0, 0.0, 0.0, _ensure_ccw(m["poly"])) if m else None

        self.bush = []
        for b in c.get("bushings", []):
            body = _Body(b.get("name", "bushing"), 0.0, 0.0, 0.0, _ensure_ccw(b["poly"]))
            body.cfg = b
            self.bush.append(body)

        ex = parts.get("st_exact")
        self.st_exact = _ExactST(ex["dowel_c"], ex["r"], ex["chain"]) if (ex and self.searB and self.trigB) else None
        ex = parts.get("ns_exact")
        self.ns_exact = _ExactST(ex["dowel_c"], ex["r"], ex["chain"]) if (ex and self.searB) else None

        self.kin = _Kin(c)
        self.tMax = min(float(c["travelMax"]), self.kin.tAvail)
        self.minPush = math.atan(float(c.get("mu", 0.15))) / DEG
        # TRIG-FIX: friction cone of the sear-trigger pair in the kinematic resolution (reset, re-engage). TRIG-CHK1's
        # mu_st reached the statics only; without it set this is minPush (every result before is unchanged).
        self.minPush_st = math.atan(float(c["mu_st"])) / DEG if c.get("mu_st") is not None else self.minPush

    def set_pose(self) -> None:
        self.pose = self.kin.pose(self.t)
        for body in self.bush:
            fx, fy, fa = _bush_frame(self.cfg, self.pose, body.cfg)
            body.px = fx
            body.py = fy
            body.set(fa / DEG)
        if self.midarm is not None:
            m = self.cfg["midarm"]
            x, y = self.pose["x"], self.pose["y"]
            dx, dy = m["pivot"][0] - x, m["pivot"][1] - y
            D, r, L = math.hypot(dx, dy), m["crank_r"], m["length"]
            # the angle at the rear pin between the lever pivot and the lever joint, which stands below the line of the two
            # (N: x rearward, y up); at the ends of the reach the three are in line
            b = math.acos(_clamp((D * D + L * L - r * r) / (2.0 * D * L), -1.0, 1.0))
            self.midarm.px, self.midarm.py = x, y
            self.midarm.set((math.atan2(dy, dx) - b) / DEG)

    def reset(self) -> None:
        c = self.cfg
        self.t = self.tMax
        self.dir = 0
        self.fired = False
        self.act = False
        self.pull = 0.0
        self.trig_pull_override_deg: float | None = None
        self.held = False
        self.latched = False
        self._st_mode: str | None = None    # sear-trigger contact of the current pull pose: "exact" / "poly"
        self.peak_models: dict[str, float] = {}
        self.st_exact_poses = 0
        self.st_fallback_poses = 0
        self._ns_mode: str | None = None    # nut-sear contact of the current pull pose: "exact" / "poly" (TRIG-11)
        self.ns_exact_poses = 0
        self.ns_fallback_poses = 0
        self.set_pose()
        s = _to_world(self.pose, c["string"]["seat"])
        self.sx, self.sy = s[0], s[1]

        if c["nut"]["start"] == "open":
            self.th = float(c["nut"]["thMax"])
        elif c["nut"]["start"] == "latched":
            self.th = min(float(c["sear"]["engageAt"]) if c["sear"]["enabled"] else 0.0, float(c["nut"]["thMax"]))
        else:
            self.th = _clamp(float(c["nut"].get("startAngle", 0.0)), float(c["nut"]["thMin"]), float(c["nut"]["thMax"]))

        if self.searB:
            target = self.nut.deg
            self.nut.set(0.0)
            self.searB.set(0.0)
            if self.trigB:
                self.trigB.set(0.0)
            if target > 0.0:
                self.pull = 1.0
                for _ in range(4000):
                    if self.nut.deg >= target - 1e-6:
                        break
                    if self.trigB:
                        tl = self.limits_of(self.trigB)
                        self.trigB.set(_clamp(self.trigB.deg, tl[0], tl[1]))
                    self.try_turn(self.nut, min(0.15, target - self.nut.deg))
                    self.resolve(self.nut, self.searB)
                    if self.trigB:
                        self.resolve(self.searB, self.trigB)
                        self.resolve(self.nut, self.trigB)
                self.pull = 0.0

        self.sear = False
        self.events = []
        self.metrics = {
            "maxInterf": 0.0,
            "interfAt": None,
            "interfWhat": "",
            "minPinGap": 1e9,
            "minPinGapAt": None,
            "minMidarmGap": 1e9,
            "minMidarmGapAt": None,
            "maxLift": 0.0,
            "latchT": None,
            "maxStringX": -1e9,
            "minPush": 90.0,
            "minPushAt": None,
        }
        self.lastTh = None
        self.braceX = -1e9
        self.holder = "slider"
        self.relax(80)
        self.braceX = self.sx - 0.02

    def kinematic_circles(self) -> list[dict[str, Any]]:
        out = []
        for i, p in enumerate(self.cfg["slider"]["pins"]):
            wx, wy = _to_world(self.pose, p["p"])
            out.append({"x": wx, "y": wy, "r": p["r"], "nut": p.get("hitsNut", True), "name": p.get("name", f"pin {i+1}")})
        return out

    def nut_contact(self, x: float, y: float, r: float, check_only: bool = False,
                    edges: list[tuple] | None = None) -> dict[str, float] | None:
        B = self.nut
        dx, dy = x - B.px, y - B.py
        qx = dx * B.c + dy * B.s
        qy = -dx * B.s + dy * B.c
        if check_only:
            xmin, ymin, xmax, ymax = B.g.bb
            if qx < xmin - r or qx > xmax + r or qy < ymin - r or qy > ymax + r:
                return None
        sd_val, sd_nx, sd_ny = B.g.sd_single(qx, qy, edges)
        cpx = qx - sd_nx * sd_val
        cpy = qy - sd_ny * sd_val
        lever = cpx * (-sd_ny) - cpy * (-sd_nx)
        denom = math.hypot(cpx, cpy) or 1.0
        return {
            "depth": r - sd_val,
            "lever": lever,
            "nx": sd_nx * B.c - sd_ny * B.s,
            "ny": sd_nx * B.s + sd_ny * B.c,
            "gap": sd_val - r,
            "push": math.asin(min(1.0, abs(lever) / denom)) / DEG,
        }

    def limits_of(self, B: _Body) -> tuple[float, float]:
        c = self.cfg
        if B is self.nut:
            lo, hi = float(c["nut"]["thMin"]), float(c["nut"]["thMax"])
            if self.act:
                lo = min(hi, max(lo, float(c["actuator"]["angle"])))
            if self.sear:
                hi = max(lo, min(hi, float(c["sear"]["engageAt"])))
            return lo, hi
        p = c["parts"]["sear"] if B is self.searB else c["parts"]["trigger"]
        lo, hi = float(p["min"]), float(p["max"])
        if B is self.trigB and (self.trig_pull_override_deg is not None or self.pull > 0.0 or self.act):
            if self.trig_pull_override_deg is not None:
                f = float(self.trig_pull_override_deg)
            else:
                f = (1.0 if self.act else self.pull) * float(p["pullTo"])
            if p["spring"] <= 0:
                lo = min(hi, max(lo, f))
            else:
                hi = max(lo, min(hi, -f))
        return lo, hi

    def free(self, lever: float, rx: float, ry: float, min_push: float | None = None) -> bool:
        mp = self.minPush if min_push is None else min_push
        return abs(lever) > 0.05 and (math.asin(min(1.0, abs(lever) / (math.hypot(rx, ry) or 1.0))) / DEG) > mp

    def try_turn(self, B: _Body, d: float, depth: float = 0.0) -> bool:
        lo, hi = self.limits_of(B)
        old = B.deg
        na = _clamp(old + d, lo, hi)
        if abs(na - old) < 1e-7:
            return False
        before = [(_deepest(u, B) or {}).get("depth", 0.0) for u in B.upper]
        B.set(na)
        for idx, u in enumerate(B.upper):
            v = _deepest(u, B)
            if v and v["depth"] > TOL and v["depth"] > before[idx] + 1e-6:
                B.set(old)
                if abs(d) > 0.3 and not depth:
                    return self.try_turn(B, d / 4.0, 0.5)
                return False
        for C in B.lower:
            ct = _deepest(B, C)
            guard = 0
            while ct and ct["depth"] > TOL and guard < 4:
                guard += 1
                rx, ry = ct["x"] - C.px, ct["y"] - C.py
                lever = (-1.0 if ct["inB"] else 1.0) * (rx * ct["ny"] - ry * ct["nx"])
                if depth > 3 or not self.free(lever, rx, ry):
                    break
                want = _clamp(ct["depth"] / lever / DEG, -3.0, 3.0)
                lvl = int(depth) + 1
                if not self.try_turn(C, want, lvl) and not self.try_turn(C, want / 3.0, lvl):
                    break
                ct = _deepest(B, C)
            if ct and ct["depth"] > TOL:
                B.set(old)
                if B is self.nut and d > 0.0:
                    self.held = True
                return False
        return True

    def turn(self, B: _Body, d: float) -> bool:
        key = (
            B.name,
            d > 0.0,
            round(self.nut.deg, 7),
            round(self.searB.deg, 7) if self.searB else None,
            round(self.trigB.deg, 7) if self.trigB else None,
            self.pull,
            self.act,
            self.sear,
        )
        if key in self.blocked:
            if self.blocked[key]:
                self.held = True
            return False
        was = self.held
        big = abs(d) > 0.02
        self.held = False
        dd = d
        for _ in range(4):
            if self.try_turn(B, dd):
                self.held = was or self.held
                return True
            dd /= 3.0
        if len(self.blocked) > 40:
            self.blocked.clear()
        if big:
            self.blocked[key] = self.held
        self.held = was or self.held
        return False

    def resolve(self, A: _Body, B: _Body) -> None:
        ct = _deepest(A, B)
        if not ct or ct["depth"] <= TOL:
            return
        rx, ry = ct["x"] - B.px, ct["y"] - B.py
        lever = (-1.0 if ct["inB"] else 1.0) * (rx * ct["ny"] - ry * ct["nx"])
        st_pair = (A is self.searB and B is self.trigB) or (A is self.trigB and B is self.searB)
        if self.free(lever, rx, ry, self.minPush_st if st_pair else None):
            self.turn(B, _clamp(ct["depth"] / lever / DEG, -3.0, 3.0))
        ct = _deepest(A, B)
        if not ct or ct["depth"] <= TOL or not A.lower:
            return
        rx, ry = ct["x"] - A.px, ct["y"] - A.py
        lever = (1.0 if ct["inB"] else -1.0) * (rx * ct["ny"] - ry * ct["nx"])
        if abs(lever) > 0.05:
            lo, hi = self.limits_of(A)
            A.set(_clamp(A.deg + _clamp(ct["depth"] / lever / DEG, -3.0, 3.0), lo, hi))
            if A is self.nut:
                self.held = True

    def _bush_gap(self, B: _Body) -> float:
        pts = B.g.pts
        wx = B.px + pts[:, 0] * B.c - pts[:, 1] * B.s - self.nut.px
        wy = B.py + pts[:, 0] * B.s + pts[:, 1] * B.c - self.nut.py
        mask = (wx * wx + wy * wy) <= 400.0
        if not np.any(mask):
            return 1e9
        wx_m = wx[mask]
        wy_m = wy[mask]
        lx = wx_m * self.nut.c + wy_m * self.nut.s
        ly = -wx_m * self.nut.s + wy_m * self.nut.c
        d_arr, _, _ = self.nut.g.sd_batch(lx, ly)
        return float(np.min(d_arr))

    def _midarm_gap(self) -> float:
        """Least gap of the nut to the midarm (mm), each outline's points against the other when they are near."""
        gap = self._bush_gap(self.midarm)
        if gap > 1.0:
            return gap
        n, a = self.nut, self.midarm
        pts = n.g.pts
        wx = n.px + pts[:, 0] * n.c - pts[:, 1] * n.s - a.px
        wy = n.py + pts[:, 0] * n.s + pts[:, 1] * n.c - a.py
        return min(gap, float(np.min(a.g.sd_batch(wx * a.c + wy * a.s, -wx * a.s + wy * a.c)[0])))

    def relax(self, iters: int) -> None:
        c = self.cfg
        kc = self.kinematic_circles()
        nut, sear, trig = self.nut, self.searB, self.trigB
        rs = float(c["string"]["r"])
        floor = float(c["string"]["floor"])
        y0 = float(c["string"]["y0"])
        real = sear is not None
        push_seen: float | None = None

        def nut_vs_kin():
            nonlocal push_seen
            for pin in kc:
                if not pin["nut"]:
                    continue
                ct = self.nut_contact(pin["x"], pin["y"], pin["r"], check_only=True)
                if ct is None:
                    continue
                if ct["depth"] > 0.0 and (push_seen is None or ct["push"] < push_seen):
                    push_seen = ct["push"]
                if ct["depth"] > 0.0 and abs(ct["lever"]) > 0.05 and ct["push"] > self.minPush:
                    self.turn(nut, _clamp(ct["depth"] / ct["lever"] / DEG, -3.0, 3.0))
            for body in self.bush:
                if body.cfg.get("hitsNut") is False:
                    continue
                d = _deepest(body, nut)
                if not d or d["depth"] <= TOL:
                    continue
                rx, ry = d["x"] - nut.px, d["y"] - nut.py
                lever = (-1.0 if d["inB"] else 1.0) * (rx * d["ny"] - ry * d["nx"])
                pa = math.asin(min(1.0, abs(lever) / (math.hypot(rx, ry) or 1.0))) / DEG
                if push_seen is None or pa < push_seen:
                    push_seen = pa
                if self.free(lever, rx, ry):
                    self.turn(nut, _clamp(d["depth"] / lever / DEG, -3.0, 3.0))
            # the midarm last: where the closer asks for more than it allows, the nut rests on the metal arm and the overlap
            # is left at the closer's plastic bushing
            for _ in range(4 if self.midarm is not None else 0):
                d = _deepest(self.midarm, nut)
                if not d or d["depth"] <= TOL:
                    break
                rx, ry = d["x"] - nut.px, d["y"] - nut.py
                lever = (-1.0 if d["inB"] else 1.0) * (rx * d["ny"] - ry * d["nx"])
                if not self.free(lever, rx, ry) or not self.turn(nut, _clamp(d["depth"] / lever / DEG, -3.0, 3.0)):
                    break

        def string_vs_kin():
            lx, ly = _to_local(self.pose, (self.sx, self.sy))
            bb = self.slider_prep.bb
            if not (lx < bb[0] - rs or lx > bb[2] + rs or ly < bb[1] - rs or ly > bb[3] + rs):
                sd_val, sd_nx, sd_ny = self.slider_prep.sd_single(lx, ly)
                if sd_val < rs:
                    nx, ny = _rot_pt((sd_nx, sd_ny), self.pose["phi"])
                    push = rs - sd_val
                    self.sx += nx * push
                    self.sy += ny * push
            for pin in kc:
                dx = self.sx - pin["x"]
                dy = self.sy - pin["y"]
                dd = math.hypot(dx, dy)
                need = rs + pin["r"]
                if dd < need and dd > 1e-9:
                    self.sx += dx / dd * (need - dd)
                    self.sy += dy / dd * (need - dd)
            if self.sy < floor:
                self.sy = floor
            if self.sx < self.braceX:
                self.sx = self.braceX

        self.held = False
        for it_idx in range(iters):
            prev_n = nut.deg
            prev_sr = sear.deg if sear else 0.0
            prev_tr = trig.deg if trig else 0.0
            prev_sx = self.sx
            prev_sy = self.sy
            prev_held = self.held
            prev_sear = self.sear
            if trig:
                lo, hi = self.limits_of(trig)
                if trig.deg < lo:
                    trig.set(min(lo, trig.deg + 1.5))
                elif trig.deg > hi:
                    trig.set(max(hi, trig.deg - 1.5))
                elif c["parts"]["trigger"]["spring"]:
                    self.try_turn(trig, float(c["parts"]["trigger"]["spring"]))
            if sear and c["parts"]["sear"]["spring"]:
                self.try_turn(sear, float(c["parts"]["sear"]["spring"]))
            if (not real) and c["sear"]["enabled"] and (not self.fired) and (not self.act) and self.th <= c["sear"]["engageAt"] + 0.02:
                if not self.sear:
                    self.log("sear engaged")
                self.sear = True
            if real or self.fired or self.act or (not c["sear"]["enabled"]):
                self.sear = False

            lo_n, hi_n = self.limits_of(nut)
            if self.act and nut.deg < lo_n:
                self.try_turn(nut, min(1.5, lo_n - nut.deg))
            elif c["nut"]["bias"] == "latched":
                self.try_turn(nut, -1.0)
            elif c["nut"]["bias"] == "open":
                self.try_turn(nut, 1.0)
            if nut.deg > hi_n:
                nut.set(hi_n)

            nut_vs_kin()
            if sear:
                self.resolve(nut, sear)
            if sear and trig:
                self.resolve(sear, trig)
            if trig:
                self.resolve(nut, trig)

            self.sx -= 0.08
            self.sy += (y0 - self.sy) * 0.04
            string_vs_kin()
            ct = self.nut_contact(self.sx, self.sy, rs, check_only=True)
            if ct is not None and ct["depth"] > 0.0:
                if abs(ct["lever"]) > 0.05 and ct["push"] > self.minPush:
                    self.turn(nut, _clamp(ct["depth"] / ct["lever"] / DEG, -3.0, 3.0))
                    nut_vs_kin()
                ct = self.nut_contact(self.sx, self.sy, rs, check_only=True)
                if ct is not None and ct["depth"] > 0.0:
                    self.sx += ct["nx"] * ct["depth"]
                    self.sy += ct["ny"] * ct["depth"]
                string_vs_kin()
            if it_idx >= 1 and (
                abs(nut.deg - prev_n) < 1e-7
                and abs((sear.deg if sear else 0.0) - prev_sr) < 1e-7
                and abs((trig.deg if trig else 0.0) - prev_tr) < 1e-7
                and abs(self.sx - prev_sx) < 1e-7
                and abs(self.sy - prev_sy) < 1e-4
                and self.held == prev_held
                and self.sear == prev_sear
            ):
                break

        m = self.metrics
        worst = 0.0
        what = ""
        gap = 1e9
        self.push = push_seen

        for pin in kc:
            if not pin["nut"]:
                continue
            ct = self.nut_contact(pin["x"], pin["y"], pin["r"])
            if ct["depth"] > worst:
                worst = ct["depth"]
                what = pin["name"] + " into nut" + (
                    f" (wedged, push only {ct['push']:.0f} deg off axis)" if ct["push"] <= self.minPush else ""
                )
            gap = min(gap, ct["gap"])
            if ct["gap"] < 0.05 and (self.push is None or ct["push"] < self.push):
                self.push = ct["push"]

        for body in self.bush:
            if body.cfg.get("hitsNut") is False:
                continue
            d = _deepest(body, nut)
            if d:
                rx, ry = d["x"] - nut.px, d["y"] - nut.py
                pa = math.asin(min(1.0, abs(rx * d["ny"] - ry * d["nx"]) / (math.hypot(rx, ry) or 1.0))) / DEG
                if self.push is None or pa < self.push:
                    self.push = pa
                if d["depth"] > worst:
                    worst = d["depth"]
                    what = body.name + " into nut" + (
                        f" (wedged, push only {pa:.0f} deg off axis)" if pa <= self.minPush else ""
                    )
                gap = min(gap, -d["depth"])
            else:
                gap = min(gap, self._bush_gap(body))

        if self.midarm is not None:
            d = _deepest(self.midarm, nut)
            arm_gap = -d["depth"] if d else self._midarm_gap()
            if -arm_gap > worst:
                worst = -arm_gap
                what = "midarm into nut"
            if arm_gap < m["minMidarmGap"]:
                m["minMidarmGap"] = arm_gap
                m["minMidarmGapAt"] = self.t

        ct = self.nut_contact(self.sx, self.sy, rs)
        lx, ly = _to_local(self.pose, (self.sx, self.sy))
        ss_val, _, _ = self.slider_prep.sd_single(lx, ly)
        sq = max(ct["depth"], rs - ss_val)
        if sq > worst:
            worst = sq
            what = "string squeezed between nut and slider"

        self.interf = worst if worst > 0.03 else 0.0
        self.interfWhat = what if self.interf else ""
        self.pinGap = gap
        if self.interf > m["maxInterf"]:
            m["maxInterf"] = self.interf
            m["interfAt"] = self.t
            m["interfWhat"] = what
        if gap < m["minPinGap"]:
            m["minPinGap"] = gap
            m["minPinGapAt"] = self.t
        if self.push is not None and abs(self.th - (self.th if self.lastTh is None else self.lastTh)) > 0.02 and self.push < m["minPush"]:
            m["minPush"] = self.push
            m["minPushAt"] = self.t
        self.lastTh = self.th
        lift = abs(self.sy - y0)
        if lift > m["maxLift"]:
            m["maxLift"] = lift
        if self.sx > m["maxStringX"]:
            m["maxStringX"] = self.sx

        prev = self.holder
        if self.sx <= self.braceX + 0.05:
            self.holder = "slider" if (rs - ss_val > -0.06) else "brace"
        elif ct["gap"] < 0.06 and ct["nx"] > 0.2:
            self.holder = "nut"
        elif ss_val - rs < 0.06:
            self.holder = "slider"
        else:
            self.holder = "free"
        if self.holder != prev:
            self.log("string now held by " + self.holder)
        if real:
            was_l = self.latched
            self.latched = (self.holder == "nut") and self.held
            if self.latched and not was_l:
                self.log("sear holds the nut")

    def log(self, msg: str) -> None:
        self.events.append({"t": float(self.t), "msg": msg})

    def captured(self) -> bool:
        if self.searB:
            return bool(self.latched) and self.pull == 0.0 and self.sx > self.braceX + 1.0
        return self.holder == "nut" and self.sear and abs(self.th - self.cfg["sear"]["engageAt"]) < 1.0

    def _snapshot_frame(self, phase: str, force_info: dict[str, Any] | None = None) -> LatchFrame:
        rp_b = n_to_b(self.pose["x"], self.pose["y"], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
        str_b = n_to_b(self.sx, self.sy, nut_origin_b=DEFAULT_NUT_ORIGIN_B)
        bush_polys_b: list[list[list[float]]] = []
        for body in self.bush:
            pts_n = np.empty_like(body.g.poly)
            pts_n[:, 0] = body.px + body.g.poly[:, 0] * body.c - body.g.poly[:, 1] * body.s
            pts_n[:, 1] = body.py + body.g.poly[:, 0] * body.s + body.g.poly[:, 1] * body.c
            pts_b = n_pts_to_b(pts_n, nut_origin_b=DEFAULT_NUT_ORIGIN_B)
            bush_polys_b.append([[round(float(x), 3), round(float(z), 3)] for x, z in pts_b])
        fi = force_info or {}
        # Note: in N frame, phi is CCW in (x rearward, y up); in B frame (x forward, z up),
        # carriage tilt_deg is -phi/DEG (nose-up positive).
        return LatchFrame(
            phase=phase,
            t_mm=round(float(self.t), 3),
            rear_pin_B=(round(rp_b[0], 3), round(rp_b[1], 3)),
            carriage_tilt_deg=round(-self.pose["phi"] / DEG, 3),
            nut_deg=round(float(self.nut.deg), 3),
            sear_deg=round(float(self.searB.deg), 3) if self.searB else None,
            trigger_deg=round(float(self.trigB.deg), 3) if self.trigB else None,
            string_B=(round(str_b[0], 3), round(str_b[1], 3)),
            holder=self.holder,
            bushings_B=bush_polys_b,
            F_trigger_N=round(float(fi.get("F_trig", 0.0)), 2),
            N_ns_N=round(float(fi.get("N_ns", 0.0)), 1),
            N_st_N=round(float(fi.get("N_st", 0.0)), 1),
            contact_ns_B=fi.get("c_ns_B"),
            contact_st_B=fi.get("c_st_B"),
            fn_ns_B=fi.get("fn_ns_B"),
            fn_st_B=fi.get("fn_st_B"),
            **self._true_corner(fi, phase),
        )

    def _true_corner(self, fi: dict[str, Any], phase: str) -> dict[str, Any]:
        """TRIG-20: true-feature corner distances (R1 nut-sear on the nut catch blade, R3 / R4 sear-trigger on the
        trigger blade) at this pose, for held trigger-pull frames whose contact is the exact one (the statics pose:
        |gap| <= ST_GUARD_MM). Other frames carry None and the corner measure does not read them."""
        out: dict[str, Any] = {}
        if phase != "trigger_pull":
            return out
        for key, ex, chain_body in (("ns", self.ns_exact, self.nut), ("st", self.st_exact, self.trigB)):
            if ex is None or chain_body is None or fi.get(f"c_{key}_B") is None:
                continue
            r = ex.flat_distance(self.searB, chain_body)
            if abs(r["gap"]) > self.ST_GUARD_MM:
                continue
            out[f"corner_true_{key}_mm"] = float(r["dist_mm"])
            out[f"corner_true_{key}_at"] = f"{r['feature']}:{r['end']}"
        return out

    def move_to(
        self,
        target: float,
        phase: str,
        frames: list[LatchFrame] | None,
        travel_step: float = 0.025,
        f_string: float = 0.0,
        lt_spec: LatchSpec | None = None,
    ) -> None:
        c = self.cfg
        target = _clamp(target, 0.0, self.tMax)
        guard = 0
        dist_since_frame = 0.0
        fine_step = min(travel_step, 0.05)
        while abs(target - self.t) > 1e-9 and guard < 50000:
            guard += 1
            in_contact = self.t <= 8.0 or abs(target - self.t) <= 0.25
            step_mag = fine_step if in_contact else 0.25
            frame_spacing = 0.05 if self.t <= 3.0 else (0.15 if in_contact else 1.0)
            step = _clamp(target - self.t, -step_mag, step_mag)
            self.dir = -1 if step < 0.0 else 1
            self.t += step
            dist_since_frame += abs(step)
            was = self.act
            self.act = bool(c["actuator"]["enabled"] and self.dir < 0 and self.t <= c["actuator"]["onAt"] and self.t >= c["actuator"]["offAt"])
            if self.act != was:
                self.log("tilts open the nut" if self.act else "tilts let go")
            self.set_pose()
            self.relax(20 if self.searB else 14)
            if self.captured() and self.metrics["latchT"] is None:
                self.metrics["latchT"] = self.t
            if frames is not None and dist_since_frame >= frame_spacing - 1e-9:
                dist_since_frame = 0.0
                # TRIG-12 rework (audit TRIG-12.2): the latch taking the load is a held state too; its frames carry
                # the string torque of governing_keys, not the flat 8.5 arm alone (_settling_forces)
                fi = self._settling_forces(f_string, float(c.get("mu", 0.15)), lt_spec) if (lt_spec and self.latched) else None
                frames.append(self._snapshot_frame(phase, fi))

    def fire(self) -> None:
        self.fired = True
        self.sear = False
        self.pull = 1.0
        self.log("trigger pulled")

    def release(self) -> None:
        if self.fired or self.pull:
            self.log("trigger released")
        self.fired = False
        self.pull = 0.0
        self.trig_pull_override_deg = None

    # ---- Trigger pull as contact-constrained statics (rule R14, review B4, task TRIG-01) ----
    # The relax() loop moves the sear only when the sear-trigger penetration exceeds TOL (0.004 mm) and ignores
    # friction at that contact, so the sear advanced in jerks and the break fell wherever the jitter let it slip:
    # 3.375 deg at 0.125 deg steps, 2.656 deg at 0.03125 (review B4), even while the contact was still on the flat.
    # Here every trigger angle gets its own pose, independent of the path and of the step:
    #   trigger at the pulled angle; sear rotated open until it first touches the trigger; nut rotated open until it
    #   first touches the sear; string moved forward until it touches the nut.
    # The sear is held while the finger still has to push the trigger: _static_hold balances nut, sear and trigger
    # along the release motion with Coulomb friction (mu) opposing the sliding at both contacts and the trigger return
    # spring; a negative finger torque means the trigger runs away and the sear breaks. Geometric loss of contact
    # also breaks. The break is the first angle on a fixed 2^-12 deg lattice that is not held, found by integer
    # bisection inside the first failing step, so step, half and quarter step give the same number.
    PULL_SCAN_DEG = 0.02        # contact search: rotation increment (sear tip moves ~0.004 mm at r 10 mm)
    PULL_BACKOFF_DEG = 0.1      # contact search starts this far on the closed side of the last pose
    PULL_FREE_DEG = 4.0         # no contact within this much opening rotation past the last pose = free
    PULL_ANGLE_TOL_DEG = 1e-6   # touching angle resolution
    PULL_PROBE_DEG = 0.01       # overlap used to read the contact point and normal of a touching pair
    BREAK_LATTICE_DEG = 2.0 ** -12  # break resolution (0.000244 deg); grid steps 0.25 / 2^n sit on it exactly
    HOLD_SCAN_DEG = 2.0 ** -6   # hold-test lattice (0.0156 deg); the trigger output step is a multiple of it.
    # With the exact sear-trigger contact the break is the same at 2^-6, 2^-8 and 2^-10 in all 24 (case, mu) of
    # docs/trigger_v3/convergence.md section 3. (With faceted outlines 2^-6 stepped over one-point force spikes at
    # facet transitions that 2^-8 hit: neither was right. Specs without exact features still have them.)
    PULL_DIFF_DEG = 2.0 ** -9   # trigger increment for the release-motion derivatives (0.002 deg)
    # String torque on the nut in the pull statics (TRIG-12, docs/trigger_v3/pull_model.md): "contact" takes it
    # from the solved string contact, consistent with the string travel of the pose solve (work balance).
    string_torque_mode = "contact"
    # String torque of the hold test (the break): None = the rule of _hold_string_mode (TRIG-12 rework 2)
    hold_string_mode: str | None = None
    # Exact sear-trigger contact (_ExactST): at the exact touching pose the faceted outlines, which are inscribed in
    # the true features, must not overlap. More overlap than the export's chord tolerance (trigger_v3.SIMPLIFY_MM)
    # means another feature of the two parts touches first; that pose then falls back to the polygon contact and is
    # counted (st_fallback_poses), never hidden.
    ST_GUARD_MM = 0.003

    def _first_contact_exact(self, d: float, ref: float) -> float | None:
        """Sear angle at which the tail dowel (true circle) first touches the trigger blade (true lines and arcs),
        rotating from the closed side of `ref` in direction d. Same search as _first_contact, on the exact gap,
        bisected to machine precision so the pose does not depend on `ref`."""
        sear, trig, ex = self.searB, self.trigB, self.st_exact
        return self._first_contact_gap(sear, lambda: ex.eval(sear, trig)["gap"], d, ref)

    def _first_contact_gap(self, B: _Body, gap_now, d: float, ref: float) -> float | None:
        """Rotate B from the closed side of `ref` in direction d until the exact gap gap_now() (evaluated at B's
        current angle) closes; bisected to machine precision. None when B is free over PULL_FREE_DEG."""

        def gap(a: float) -> float:
            B.set(a)
            return gap_now()

        back = self.PULL_BACKOFF_DEG
        while gap(ref - d * back) <= 0.0:
            back *= 2.0
            if back > 16.0:
                return None
        free = ref - d * back
        n = int(math.ceil((back + self.PULL_FREE_DEG) / self.PULL_SCAN_DEG))
        hit = None
        for i in range(1, n + 1):
            a = ref - d * back + d * i * self.PULL_SCAN_DEG
            if gap(a) <= 0.0:
                hit = a
                break
            free = a
        if hit is None:
            return None
        for _ in range(80):
            mid = 0.5 * (free + hit)
            if mid == free or mid == hit:
                break
            if gap(mid) <= 0.0:
                hit = mid
            else:
                free = mid
        B.set(free)
        return free

    def _nut_on_sear(self, ref_nut: float) -> float | None:
        """Touching angle of the nut on the sear (TRIG-11): the nose cross dowel (true circle) on the nut's catch
        blade (true face line, catch edge break, insert end) when the features are known and nothing else touches
        first, the polygon contact otherwise. Sets self._ns_mode. The nut turns in +1 (closing on the sear), as in
        the polygon search."""
        nut, sear = self.nut, self.searB
        self._ns_mode = "poly"
        if self.ns_exact is not None:
            ex = self.ns_exact
            n = self._first_contact_gap(nut, lambda: ex.eval(sear, nut)["gap"], 1.0, ref_nut)
            if n is not None:
                e = ex.eval(sear, nut)
                ct = _deepest(nut, sear)
                if not e["on_end"] and not (ct and ct["depth"] > self.ST_GUARD_MM):
                    self._ns_mode = "exact"
                    self.ns_exact_poses += 1
                    return n
        n = self._first_contact(nut, sear, True, 1.0, ref_nut)
        if n is not None and self.ns_exact is not None:
            self.ns_fallback_poses += 1
        return n

    def _sear_on_trigger(self, ref_sear: float) -> float | None:
        """Touching angle of the sear on the trigger: exact dowel-on-blade contact when the features are known and
        nothing else touches first, the polygon contact otherwise. Sets self._st_mode."""
        sear, trig = self.searB, self.trigB
        d = self._sear_open_sign()
        self._st_mode = "poly"
        if self.st_exact is not None:
            s = self._first_contact_exact(d, ref_sear)
            if s is not None:
                e = self.st_exact.eval(sear, trig)
                ct = _deepest(sear, trig)
                if not e["on_end"] and not (ct and ct["depth"] > self.ST_GUARD_MM):
                    self._st_mode = "exact"
                    self.st_exact_poses += 1
                    return s
        s = self._first_contact(sear, trig, True, d, ref_sear)
        if s is not None and self.st_exact is not None:
            self.st_fallback_poses += 1
        return s

    def _sear_open_sign(self) -> float:
        # the sear spring closes the sear (pushes it toward the nut); opening is the other way
        return -1.0 if float(self.cfg["parts"]["sear"]["spring"]) >= 0.0 else 1.0

    def _trigger_pose_deg(self, deg: float) -> float:
        return deg if float(self.cfg["parts"]["trigger"]["spring"]) <= 0.0 else -deg

    def _first_contact(self, B: _Body, A: _Body, B_is_first: bool, d: float, ref: float) -> float | None:
        """Rotate B from just on the closed side of `ref` in direction d (+-1) until it first overlaps A.
        Returns the touching angle (largest angle along d with no overlap), or None when B rotates
        PULL_FREE_DEG past ref without touching (geometrically free)."""
        store = self._ov

        def pen(a: float) -> bool:
            # overlap or not: _overlap gives exactly the sign of the depth _deepest returns
            B.set(a)
            return _overlap(B, A, store) if B_is_first else _overlap(A, B, store)

        back = self.PULL_BACKOFF_DEG
        while pen(ref - d * back):
            back *= 2.0
            if back > 16.0:
                return None
        free = ref - d * back
        n = int(math.ceil((back + self.PULL_FREE_DEG) / self.PULL_SCAN_DEG))
        hit = None
        for i in range(1, n + 1):
            a = ref - d * back + d * i * self.PULL_SCAN_DEG
            if pen(a):
                hit = a
                break
            free = a
        if hit is None:
            return None
        while abs(hit - free) > self.PULL_ANGLE_TOL_DEG:
            mid = 0.5 * (free + hit)
            if pen(mid):
                hit = mid
            else:
                free = mid
        B.set(free)
        return free

    def _pull_pose(self, deg: float, ref: dict[str, float]) -> bool:
        """Set the trigger to `deg` and the sear, nut and string to their touching positions. False if the
        sear or the nut is geometrically free (nothing left to hold it)."""
        nut, sear, trig = self.nut, self.searB, self.trigB
        trig.set(self._trigger_pose_deg(deg))
        s = self._sear_on_trigger(ref["sear"])
        if s is None:
            return False
        n = self._nut_on_sear(ref["nut"])
        if n is None:
            return False
        # string: pulled forward (-x in N) onto the nut at its latched height
        rs = float(self.cfg["string"]["r"])
        self.sy = ref["sy"]
        lo, hi = ref["sx"] - 0.5, ref["sx"] + 0.5
        # every query below is at (x, sy) with lo <= x <= hi: within 0.5 mm of the middle one, in the nut's axes too
        mx, my = ref["sx"] - nut.px, self.sy - nut.py
        near = nut.g.edges_within(mx * nut.c + my * nut.s, -mx * nut.s + my * nut.c, 0.5 + 1e-6)
        dep = lambda x: self.nut_contact(x, self.sy, rs, edges=near)["depth"]
        if dep(lo) > 0.0 >= dep(hi):
            for _ in range(40):
                mid = 0.5 * (lo + hi)
                if dep(mid) > 0.0:
                    lo = mid
                else:
                    hi = mid
            self.sx = hi
        else:
            self.sx = ref["sx"]
        return True

    def _contact_force_dir(self, A: _Body, B: _Body, probe: tuple[_Body, float]) -> tuple[tuple[float, float], tuple[float, float]] | None:
        """Contact point and unit direction of the normal force on A from B, read with a small probe overlap."""
        body, dd = probe
        old = body.deg
        body.set(old + dd)
        ct = _deepest(A, B)
        body.set(old)
        if ct is None:
            return None
        sg = 1.0 if ct["inB"] else -1.0     # inB: A's vertex inside B, normal is B's outward normal (B -> A)
        return (ct["x"], ct["y"]), (sg * ct["nx"], sg * ct["ny"])

    def cad_seat_arm(self) -> float:
        """cad_seat arm of this design (TRIG-23): CAD groove z minus the z of the pivot the nut outline is drawn about
        (_nut_outline_pivot_z_b); a hand-built cfg without it falls back to the placed pivot."""
        arm = self.cfg["nut"].get("cad_seat_arm_mm")
        if arm is not None:
            return float(arm)
        return cad_seat_arm_mm(float(self.cfg["nut"]["pivot"][1]) + DEFAULT_NUT_ORIGIN_B[1])

    def _string_torque(self, f_string: float, mode: str | None = None) -> tuple[float, dict]:
        """Torque of the string on the nut (TRIG-12), N.mm, positive in the sense the old formula used.

        mode "contact" (default): the string (circle r) is pulled forward (-x in N) with f_string and bears on the
          nut along the solved contact normal n; when n points down the string floor carries the vertical part.
          Frictionless at the string. Torque = cross(r_cp, -(f/n_x) n): the same number as f_string times the
          string travel per radian of nut rotation that the pose solve produces (virtual work).
        mode "flat": f_string x (string height - nut pivot height), the old evaluator's formula; right only where
          the nut face under the string is vertical (horizontal normal).
        mode "cad_seat": f_string x the arm of the CAD NutV2 string groove about this nut's pivot (TRIG-12, TRIG-23:
          25.0831 - pivot z, 9.0831 about the z 16.0 bore)."""
        mode = mode or self.string_torque_mode
        nut = self.nut
        flat = max(0.0, (self.sy - nut.py) * f_string)
        rs = float(self.cfg["string"]["r"])
        c = self.nut_contact(self.sx, self.sy, rs)
        nx, ny = float(c["nx"]), float(c["ny"])
        info = {"tau_flat": flat, "n_str": (nx, ny), "floor_on": abs(self.sy - float(self.cfg["string"]["floor"])) < 1e-9}
        if nx > 1e-6:
            cpx, cpy = self.sx - rs * nx, self.sy - rs * ny
            rx, ry = cpx - nut.px, cpy - nut.py
            n_s = f_string / nx
            tau_c = -n_s * (rx * ny - ry * nx)
            info.update(tau_contact=tau_c, N_string_nut=n_s, R_floor=-n_s * ny, arm_contact=tau_c / max(f_string, 1e-12))
        else:
            tau_c = flat
            info.update(tau_contact=None)
        info["arm_cad_seat"] = self.cad_seat_arm()
        info["tau_cad_seat"] = f_string * info["arm_cad_seat"]
        tau = {"contact": tau_c, "flat": flat, "cad_seat": info["tau_cad_seat"]}[mode]
        info["string_mode"] = mode
        return max(0.0, tau), info

    def _finger_torque(self, deg: float, f_string: float, mu: float, lt: LatchSpec,
                       string_mode: str | None = None, fric: tuple[float, float] | None = None,
                       spring_scale: tuple[float, float] = (1.0, 1.0)) -> tuple[float | None, dict]:
        """Can the trigger run away ahead of the finger at this pose?  The bodies are at _pull_pose(deg).
        Release is a 1-DOF motion: trigger forward (pull direction), with the sear and the nut following the
        contact-constrained path (the same path the pull follows), so n' = dnut/dtrig and s' = dsear/dtrig come from
        the pose at deg + PULL_DIFF_DEG. With Coulomb friction (mu) at both contacts acting against the sliding of
        that motion, the moment balances give N_ns (nut), N_st (sear) and the finger torque (trigger). The finger
        can only push in the pull direction: a negative finger torque means the trigger is driven forward by the
        sear against its return spring and friction, i.e. the sear has broken.

        TRIG-12 comparison handles (defaults = the settled model): string_mode (see _string_torque); fric = signs
        imposed on the friction at (nut-sear, sear-trigger) instead of the slip signs; spring_scale = factors on the
        (sear, trigger) spring torques."""
        nut, sear, trig = self.nut, self.searB, self.trigB
        sg_open = self._sear_open_sign()
        tg = 1.0 if float(self.cfg["parts"]["trigger"]["spring"]) <= 0.0 else -1.0   # pull direction of trigger.deg
        if self._ns_mode == "exact":
            e = self.ns_exact.eval(sear, nut)              # true point; (ux, uy) = chain (nut) -> dowel = force on the sear,
            # negated: c_ns carries the force ON THE NUT, as _contact_force_dir(nut, sear, ...) does
            c_ns = ((e["x"], e["y"]), (-e["ux"], -e["uy"]))
        else:
            c_ns = self._contact_force_dir(nut, sear, (nut, self.PULL_PROBE_DEG))
        if self._st_mode == "exact":
            e = self.st_exact.eval(sear, trig)             # true contact point and normal, no probe overlap
            c_st = ((e["x"], e["y"]), (e["ux"], e["uy"]))
        else:
            c_st = self._contact_force_dir(sear, trig, (sear, sg_open * self.PULL_PROBE_DEG))
        if c_ns is None or c_st is None:
            return None, {}
        n0, s0, t0 = nut.deg, sear.deg, trig.deg
        sx0, sy0, mode0, nmode0 = self.sx, self.sy, self._st_mode, self._ns_mode
        h = self.PULL_DIFF_DEG
        if not self._pull_pose(deg + h, self._pose_ref()):
            self.nut.set(n0); self.searB.set(s0); self.trigB.set(t0); self.sx, self.sy = sx0, sy0
            self._st_mode, self._ns_mode = mode0, nmode0
            return None, {}
        dn, ds, dt = (nut.deg - n0) / h, (sear.deg - s0) / h, (trig.deg - t0) / h
        nut.set(n0); sear.set(s0); trig.set(t0); self.sx, self.sy = sx0, sy0
        self._st_mode, self._ns_mode = mode0, nmode0

        cross = lambda r, v: r[0] * v[1] - r[1] * v[0]
        vel = lambda w, r: (-w * r[1], w * r[0])          # omega x r, per unit trigger rotation
        (px, py), u = c_ns                                 # u: normal force direction on the nut from the sear
        t = (-u[1], u[0])
        rn, rs = (px - nut.px, py - nut.py), (px - sear.px, py - sear.py)
        (qx, qy), u2 = c_st                                # u2: normal force direction on the sear from the trigger
        t2 = (-u2[1], u2[0])
        rss, rt = (qx - sear.px, qy - sear.py), (qx - trig.px, qy - trig.py)
        vn, vs1 = vel(dn, rn), vel(ds, rs)
        vs2, vt = vel(ds, rss), vel(dt, rt)
        slip_ns = (vn[0] - vs1[0]) * t[0] + (vn[1] - vs1[1]) * t[1]       # nut relative to sear, along t
        slip_st = (vs2[0] - vt[0]) * t2[0] + (vs2[1] - vt[1]) * t2[1]     # sear relative to trigger, along t2
        sgn = lambda x: (x > 0.0) - (x < 0.0)
        g_ns, g_st = (sgn(slip_ns), sgn(slip_st)) if fric is None else fric
        Fn = (u[0] - mu * g_ns * t[0], u[1] - mu * g_ns * t[1])    # per unit N_ns, on the nut
        mu_s = _mu_st(mu, lt)                              # TRIG-CHK1: sear-trigger friction (None -> mu)
        Fs = (u2[0] - mu_s * g_st * t2[0], u2[1] - mu_s * g_st * t2[1])  # per unit N_st, on the sear
        tau_str, sinfo = self._string_torque(f_string, string_mode)
        ln = cross(rn, Fn)
        info = {"dn": dn, "ds": ds, "dt": dt, "tau_str": tau_str, "tg": tg, "slip_ns": slip_ns, "slip_st": slip_st,
                "string": sinfo, "c_ns": c_ns, "c_st": c_st,
                # normal approach rates per unit trigger rotation: ~0 when the pose derivatives respect both contacts
                "appr_ns": (vn[0] - vs1[0]) * u[0] + (vn[1] - vs1[1]) * u[1],
                "appr_st": (vs2[0] - vt[0]) * u2[0] + (vs2[1] - vt[1]) * u2[1]}
        if ln >= 0.0:
            return None, info                              # the sear cannot hold the nut against the string
        n_ns = -tau_str / ln
        tau_spr = spring_scale[0] * lt.sear_spring_torque_Nmm * (-sg_open)
        info["tau_spr"] = tau_spr
        ls = cross(rss, Fs)
        rest = n_ns * cross(rs, (-Fn[0], -Fn[1])) + tau_spr
        if abs(ls) < 1e-9:
            return None, info
        n_st = -rest / ls
        tau_ret = -tg * spring_scale[1] * lt.trigger_spring_torque_Nmm
        # the balance is affine in the string torque at a fixed pose: kept so that other string torques can be
        # evaluated on the same solve (_finger_for_tau_str)
        info.update(N_ns=n_ns, N_st=n_st, tau_ret=tau_ret,
                    lin={"ln": ln, "a": cross(rs, (-Fn[0], -Fn[1])), "ls": ls, "b": cross(rt, (-Fs[0], -Fs[1])),
                         "tau_spr": tau_spr, "tau_ret": tau_ret, "tg": tg})
        # the same balance for each of the four friction senses (TRIG-12 rework, audit TRIG-12.1 F3): in a held state
        # the friction at both contacts is static and its sense depends on the history (settling onto the sear,
        # pulling, easing off), so the contact forces of a held pose lie between these four (force_envelope)
        senses = {}
        for gn, gs in ((1.0, 1.0), (-1.0, 1.0), (1.0, -1.0), (-1.0, -1.0)):
            fn_ = (u[0] - mu * gn * t[0], u[1] - mu * gn * t[1])
            fs_ = (u2[0] - mu_s * gs * t2[0], u2[1] - mu_s * gs * t2[1])
            senses[(gn, gs)] = {"ln": cross(rn, fn_), "a": cross(rs, (-fn_[0], -fn_[1])), "ls": cross(rss, fs_),
                                "tau_spr": tau_spr}
        info["lin_senses"] = senses
        if n_st < 0.0:
            return math.inf * tg, info                     # sear held by nut friction and its spring alone
        tau_finger = -(tau_ret + n_st * cross(rt, (-Fs[0], -Fs[1])))
        return tau_finger, info

    @staticmethod
    def _finger_for_tau_str(info: dict, tau_str: float) -> tuple[float, float, float] | None:
        """(finger torque in the pull sense, N_ns, N_st) of the same solve with another string torque."""
        L = info.get("lin")
        if L is None:
            return None
        n_ns = -tau_str / L["ln"]
        n_st = -(n_ns * L["a"] + L["tau_spr"]) / L["ls"]
        if n_st < 0.0:
            return math.inf, n_ns, n_st
        return -(L["tau_ret"] + n_st * L["b"]) * L["tg"], n_ns, n_st

    def pull_models(self, info: dict, f_string: float, lt: LatchSpec, legacy: dict | None = None) -> dict[str, dict]:
        """TRIG-12: finger force at r_finger, N_ns, N_st of each pull model at the current pose, from one solve.
        statics (settled, string torque from the solved string contact), statics_cad_seat (string torque from the
        CAD NutV2 groove arm), statics_flat (TRIG-01 as merged: F x string height above the pivot) and legacy."""
        r = max(1.0, lt.trigger_finger_radius_mm)
        si = info["string"]
        taus = {"statics": si["tau_contact"] if si.get("tau_contact") is not None else si["tau_flat"],
                "statics_cad_seat": si["tau_cad_seat"], "statics_flat": si["tau_flat"]}
        out = {}
        for k, t in taus.items():
            v = self._finger_for_tau_str(info, max(0.0, t))
            if v is not None:
                out[k] = {"F": v[0] / r, "N_ns": v[1], "N_st": v[2], "tau_str": t}
        if legacy is not None:
            out["legacy"] = {"F": float(legacy["F_trig"]), "N_ns": float(legacy["N_ns"]), "N_st": float(legacy["N_st"])}
        return out

    @staticmethod
    def seat_is_cad(sinfo: dict | None) -> bool:
        """True when the simulated string seat is the CAD's (TRIG-12 rework, audit TRIG-12.1 F2): the string torque
        arm from the solved string contact equals the design's cad_seat arm (arm_cad_seat, 25.0831 - pivot z, TRIG-23;
        CAD_STRING_SEAT_ARM_MM when absent) within SEAT_MATCH_TOL_MM and the string is
        off the (assumed, hard-coded) string floor. Today false on every preset (v3: 6.329 on the floor; as-built:
        8.475); TRIG-14 (CAD NutV2 outline about the CAD bore) is what can make it true."""
        if not sinfo or sinfo.get("arm_contact") is None or sinfo.get("floor_on", True):
            return False
        return abs(float(sinfo["arm_contact"]) - float(sinfo.get("arm_cad_seat", CAD_STRING_SEAT_ARM_MM))) <= SEAT_MATCH_TOL_MM

    @classmethod
    def governing_keys(cls, models: dict[str, dict], sinfo: dict | None = None) -> list[str]:
        """The pull models R8 and the reported forces are taken from. While the simulated string seat is not the
        CAD's: every model (the larger pull; a lower string torque is accepted only when the CAD geometry shows it,
        SUP 2026-12-01 05:50). When it is: the retained statics and the CAD-arm statics (legacy and the flat 8.5 arm
        are shown wrong by the work balance, docs/trigger_v3/pull_model.md). The rule is on the geometry, not on an
        audit verdict."""
        if cls.seat_is_cad(sinfo):
            return [k for k in ("statics", "statics_cad_seat") if k in models]
        return list(models)

    @classmethod
    def governing(cls, models: dict[str, dict], sinfo: dict | None = None) -> tuple[str, dict]:
        """(name, model) of the largest pull among governing_keys. sinfo None = seat unknown = every model."""
        keys = cls.governing_keys(models, sinfo)
        k = max((k for k in keys if math.isfinite(models[k]["F"])), key=lambda k: models[k]["F"], default=None)
        return (k, models[k]) if k is not None else ("statics", {"F": 0.0, "N_ns": 0.0, "N_st": 0.0})

    @classmethod
    def force_envelope(cls, info: dict, models: dict[str, dict], sinfo: dict | None = None) -> dict:
        """Largest N_ns and N_st a held pose can carry (TRIG-12 rework): over the four friction senses at both
        contacts (static friction in a held state: its sense depends on how the pose was reached) and over the string
        torques of governing_keys, plus legacy while it is one of them. This is what the stress checks (Hertz, R9)
        must read; the pull (R8) is the advancing sense only (governing)."""
        keys = cls.governing_keys(models, sinfo)
        best = {"N_ns": (-math.inf, ""), "N_st": (-math.inf, "")}

        def take(q: str, v: float, src: str) -> None:
            if math.isfinite(v) and v > best[q][0]:
                best[q] = (v, src)

        for k in keys:
            m = models[k]
            take("N_ns", float(m["N_ns"]), k)
            take("N_st", float(m["N_st"]), k)
            tau = m.get("tau_str")
            if tau is None:
                continue
            for (gn, gs), L in (info.get("lin_senses") or {}).items():
                if L["ln"] >= 0.0 or abs(L["ls"]) < 1e-9:
                    continue                               # no hold with that friction state
                n_ns = -max(0.0, tau) / L["ln"]
                n_st = -(n_ns * L["a"] + L["tau_spr"]) / L["ls"]
                src = f"{k} senses ({gn:+.0f},{gs:+.0f})"
                take("N_ns", n_ns, src)
                if n_st > 0.0:
                    take("N_st", n_st, src)
        return {"N_ns": max(0.0, best["N_ns"][0]), "N_st": max(0.0, best["N_st"][0]),
                "N_ns_from": best["N_ns"][1], "N_st_from": best["N_st"][1], "seat_is_cad": cls.seat_is_cad(sinfo)}

    def _settling_forces(self, f_string: float, mu: float, lt: LatchSpec) -> dict[str, Any]:
        """Forces of a held frame that the pull statics do not solve: the latch taking the load and settling while the
        carriage moves away (TRIG-12 rework, audit TRIG-12.2). The legacy evaluator, whose nut-sear friction is in the
        settling sense (the nut driven open onto the sear), with the string torque of governing_keys: the largest of
        the flat formula, the solved string contact and the CAD groove arm while the simulated seat is not the CAD's;
        the contact and CAD arms once it is. With the flat formula alone these frames read up to 949.2 N at 600 N,
        mu 0.30 on v3 (its arm is 8.807 mm when the latch first takes the load, 8.500 once settled), where the CAD arm
        gives 979.0 N."""
        tau_c, s = self._string_torque(f_string, "contact")
        taus = {"flat": s["tau_flat"], "contact": tau_c if s.get("tau_contact") is not None else None,
                "cad_seat": s["tau_cad_seat"]}
        keys = ("contact", "cad_seat") if self.seat_is_cad(s) else ("flat", "contact", "cad_seat")
        k = max((k for k in keys if taus[k] is not None), key=lambda k: taus[k])
        fi = _eval_trigger_forces(self, f_string, mu, lt, tau_str=taus[k])
        return {**fi, "model": f"legacy_settling, string arm {k}"}

    def _hold_string_mode(self, f_string: float) -> str:
        """String torque of the hold test, i.e. of the break (TRIG-12 rework 2). The solved string contact once the
        simulated seat is the CAD's (seat_is_cad, TRIG-14); until then the flat formula, as on main (TRIG-01 / TRIG-11
        as audited). The contact arm of today's simulated seat depends on the facet resolution of the exported nut
        outline (v3: 6.329 mm at k 1, 6.073 converged, so the break moves by up to 0.0076 deg against TRIG-11's
        0.001 deg), and the CAD arm on the simulated kinematics would move the break 0.01 deg earlier than main,
        shrinking the R4 / R6 windows: neither is decided here (docs/trigger_v3/pull_model.md section 0b). Only the
        break uses this; R8 and the reported forces read every model (governing, force_envelope). hold_string_mode
        set on an instance forces a mode (comparison studies).

        Step bound (TRIG-23, traced with docs/trigger_v3/break_step_trace.py, simulated): on v3b16 at mu 0.30 the
        break moves by up to 0.0039 deg (16 x 2^-12) between solver step /1, /2, /4. The pull statics are not the
        cause (nut and sear angles are bit-identical across steps); the latching phase is: it leaves the string height
        sy at 7.89996 / 7.90186 / 7.90430 mm (/1, /2, /4) on mc777_193 (travel-step dependent, ~TOL). The string contact
        on the faceted NutV2 groove switches facet at a trigger angle that moves with sy, its arm jumps 9.34 -> 9.12 mm,
        i.e. into CAD arm +- SEAT_MATCH_TOL_MM, and this rule switches the hold torque flat -> contact pose by pose:
        break 4.36548 (/1, /2) vs 4.36157 deg (/4). With the hold forced flat (as before this rule) the break is the
        same at /1 and /4: 4.36548 (mc777_193), 4.33179 deg (mc777_102, its pre-merge value). Effect: R7 (break
        2..4) those runs fail at 4.24-4.48 deg, margin >= 0.24 deg = 60 x the spread; R4 (>= 0.3 mm at 50 % of break) moves <= 0.0006 mm, fails at 0.20-0.24;
        R8 pull <= 0.02 N; R6 not moved. No status depends on it."""
        if self.hold_string_mode is not None:
            return self.hold_string_mode
        _, s = self._string_torque(f_string, "contact")
        return "contact" if self.seat_is_cad(s) else "flat"

    def _static_hold(self, deg: float, f_string: float, mu: float, lt: LatchSpec) -> bool:
        tau, info = self._finger_torque(deg, f_string, mu, lt, string_mode=self._hold_string_mode(f_string))
        self._last_hold = (tau, info)
        return tau is not None and info["tg"] * tau >= 0.0

    def _held_at(self, deg: float, ref: dict[str, float], f_string: float, mu: float, lt: LatchSpec) -> bool:
        return self._pull_pose(deg, ref) and self._static_hold(deg, f_string, mu, lt)

    def _pose_ref(self) -> dict[str, float]:
        return {"nut": self.nut.deg, "sear": self.searB.deg, "sx": self.sx, "sy": self.sy}

    def _static_pull(self, trig_step: float, n_trig: int, f_string: float, mu: float, lt: LatchSpec,
                     frames: list[LatchFrame], curve: list[TriggerPullSample], peak: float) -> tuple[float | None, float]:
        ref = self._pose_ref()
        last_ok: float | None = None
        last_ref = dict(ref)
        brk: float | None = None
        fail_deg = None

        def models_here() -> tuple[dict, dict, dict]:
            # pull models at the current (held) pose, from the hold test's own solve (TRIG-12)
            fi = _eval_trigger_forces(self, f_string, mu, lt)
            tau, info = getattr(self, "_last_hold", (None, {}))
            m = self.pull_models(info, f_string, lt, fi) if "lin" in info else {
                "legacy": {"F": float(fi["F_trig"]), "N_ns": float(fi["N_ns"]), "N_st": float(fi["N_st"])}}
            for k, v in m.items():
                if math.isfinite(v["F"]):
                    self.peak_models[k] = max(self.peak_models.get(k, 0.0), v["F"])
            return fi, m, info

        def held_forces() -> tuple[dict, str, dict, dict]:
            # pull: the governing model; forces: the envelope over friction senses and models (never below any)
            fi, m, info = models_here()
            gk, g = self.governing(m, info.get("string"))
            env = self.force_envelope(info, m, info.get("string"))
            fi = {**fi, "F_trig_legacy": fi["F_trig"], "F_trig": g["F"], "N_ns": env["N_ns"], "N_st": env["N_st"]}
            return fi, gk, g, m

        def record(deg: float) -> None:
            nonlocal peak
            self.holder, self.held, self.latched = "nut", True, True
            fi, gk, g, m = held_forces()
            peak = max(peak, float(g["F"]))
            curve.append(TriggerPullSample(
                trigger_deg=round(float(self.trigB.deg), 4), sear_deg=round(float(self.searB.deg), 4),
                nut_deg=round(float(self.nut.deg), 4), N_ns_N=round(float(fi["N_ns"]), 1),
                N_st_N=round(float(fi["N_st"]), 1), F_trigger_N=round(float(fi["F_trig"]), 2), sear_held=True,
                neutral_deg=round(float(fi["neutral_deg"]), 3) if fi["N_st"] > 0 else None,
                pull_model=gk, F_models_N={k: round(float(v["F"]), 3) for k, v in m.items() if math.isfinite(v["F"])}))
            frames.append(self._snapshot_frame("trigger_pull", fi))

        # hold is tested on a fixed scan lattice nested in the output grid (<= HOLD_SCAN_DEG), so that a short
        # run-away window between two output steps is found at every step size; samples and frames are recorded
        # on the output grid only
        sub = max(1, int(math.ceil(trig_step / self.HOLD_SCAN_DEG - 1e-9)))
        scan = trig_step / sub
        for j in range(n_trig * sub - sub + 1):
            deg = j * scan
            if self._held_at(deg, ref, f_string, mu, lt):
                ref = self._pose_ref()
                last_ok, last_ref = deg, dict(ref)
                if j % sub == 0:
                    record(deg)
                else:
                    # peak pull on the scan lattice too, not only on the output grid: the peak can sit between
                    # two output steps (mc777_102: +2.0 to +3.6 N at quarter step with output-grid sampling)
                    self.holder, self.held, self.latched = "nut", True, True
                    _fi, _m, _info = models_here()
                    peak = max(peak, float(self.governing(_m, _info.get("string"))[1]["F"]))
                continue
            fail_deg = deg
            break
        if fail_deg is None:
            self._st_mode = self._ns_mode = None
            return None, peak
        if last_ok is None:
            brk = 0.0
        else:
            q = self.BREAK_LATTICE_DEG
            lo, hi = int(math.floor(last_ok / q + 1e-9)), int(math.ceil(fail_deg / q - 1e-9))
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if self._held_at(mid * q, last_ref, f_string, mu, lt):
                    lo = mid
                else:
                    hi = mid
            brk = hi * q
            # an exact sample at the R4/R6 window edge (D10/D11), so the windowed checks do not depend on where
            # the step grid falls
            edge = R4_HELD_FRACTION * brk
            if edge > 0.0 and all(abs(s.trigger_deg - edge) > 1e-9 for s in curve):
                n_before = sum(1 for s in curve if s.trigger_deg < edge)
                f_before = sum(1 for f in frames if f.phase == "trigger_pull" and (f.trigger_deg or 0.0) < edge)
                idx_f = next(i for i, f in enumerate(frames) if f.phase == "trigger_pull") + f_before if f_before else \
                    next((i for i, f in enumerate(frames) if f.phase == "trigger_pull"), len(frames))
                base_ref = dict(ref)
                if self._held_at(edge, base_ref, f_string, mu, lt):
                    tail_c, tail_f = curve[n_before:], frames[idx_f:]
                    del curve[n_before:], frames[idx_f:]
                    record(edge)
                    curve.extend(tail_c)
                    frames.extend(tail_f)
            # leave the bodies at the last held pose, as the stepping loop did, and keep it as a frame: it is the
            # pre-break pose (the output grid alone stops up to one step earlier) and the firing frames start from
            # it. Frame only: the pull curve stays on the output grid (plus the window-edge sample).
            if self._pull_pose(last_ok, last_ref) and abs(curve[-1].trigger_deg - round(float(self.trigB.deg), 4)) > 1e-9:
                self.holder, self.held, self.latched = "nut", True, True
                # TRIG-12 rework (audit TRIG-12.2): the same pull and forces as every other held pull frame, not the
                # legacy evaluator. The pose was tested on the scan lattice already: re-solving its statics must not
                # count it again in the contact-model diagnostics, and its models are already in peak_models.
                cnt = (self.ns_exact_poses, self.ns_fallback_poses, self.st_exact_poses, self.st_fallback_poses)
                pm = dict(self.peak_models)
                fi = (held_forces()[0] if self._static_hold(last_ok, f_string, mu, lt) or "lin" in self._last_hold[1]
                      else _eval_trigger_forces(self, f_string, mu, lt))
                self.ns_exact_poses, self.ns_fallback_poses, self.st_exact_poses, self.st_fallback_poses = cnt
                self.peak_models = pm
                frames.append(self._snapshot_frame("trigger_pull", fi))
        curve.append(TriggerPullSample(
            trigger_deg=round(float(fail_deg), 4), sear_deg=round(float(self.searB.deg), 4),
            nut_deg=round(float(self.nut.deg), 4), N_ns_N=0.0, N_st_N=0.0, F_trigger_N=0.0, sear_held=False,
            neutral_deg=None))
        self.trig_pull_override_deg = fail_deg
        self.pull = 0.0
        self._st_mode = self._ns_mode = None
        for _ in range(6):
            self.relax(2)
            frames.append(self._snapshot_frame("fire"))
        return brk, peak

    def auto_test(
        self,
        travel_step: float = 0.025,
        f_string: float = 517.0,
        lt_spec: LatchSpec | None = None,
        trigger_step_deg: float = 0.25,
    ) -> tuple[dict[str, Any], list[LatchFrame], list[TriggerPullSample]]:
        if lt_spec is None:
            lt_spec = LatchSpec()
        mu = float(self.cfg.get("mu", 0.15))
        self.reset()
        frames: list[LatchFrame] = [self._snapshot_frame("approach")]
        self.move_to(0.0, "approach", frames, travel_step=travel_step, f_string=f_string, lt_spec=lt_spec)
        self.relax(60)
        frames.append(self._snapshot_frame("rear_stop"))
        overtravel = self.sx
        th_rear = self.th

        self.move_to(self.tMax, "pull_away", frames, travel_step=travel_step, f_string=f_string, lt_spec=lt_spec)
        self.relax(60)
        cap = self.captured()
        if cap and self.searB is not None and self.trigB is not None:
            # latched pose from the same contact-constrained solve as the pull (R14): the relax() loop leaves
            # up to TOL (0.004 mm) of overlap that depends on the travel step
            ref = self._pose_ref()
            if not self._pull_pose(0.0, ref):
                self.nut.set(ref["nut"]); self.searB.set(ref["sear"]); self.trigB.set(0.0)
                self.sx, self.sy = ref["sx"], ref["sy"]
        cap_x = self.sx
        th_latched = self.th
        self.latched_ref = self._pose_ref() if cap and self.searB is not None and self.trigB is not None else None
        latched_fi = _eval_trigger_forces(self, f_string, mu, lt_spec) if cap else _eval_trigger_forces(self, 0.0, mu, lt_spec)
        self.peak_models = {}
        latched_models: dict[str, dict] = {}
        if cap and self.searB is not None and self.trigB is not None:
            # TRIG-12: latched forces from the pull statics (same pose, trigger at 0), every model kept
            tau0, info0 = self._finger_torque(0.0, f_string, mu, lt_spec)
            if "lin" in info0:
                latched_models = self.pull_models(info0, f_string, lt_spec, latched_fi)
                gk, g = self.governing(latched_models, info0["string"])
                env = self.force_envelope(info0, latched_models, info0["string"])
                latched_fi = {**latched_fi, "F_trig_legacy": latched_fi["F_trig"], "F_trig": g["F"],
                              "N_ns": env["N_ns"], "N_st": env["N_st"], "model": gk, "string": info0["string"],
                              "envelope": env, "governing_keys": self.governing_keys(latched_models, info0["string"])}
                for k, v in latched_models.items():
                    if math.isfinite(v["F"]):
                        self.peak_models[k] = v["F"]
        frames.append(self._snapshot_frame("pull_away", latched_fi))

        trigger_curve: list[TriggerPullSample] = []
        sear_break_deg: float | None = None
        peak_trigger_pull = float(latched_fi["F_trig"])
        released = None

        if cap:
            # Move carriage forward out of string path (represents stowed carriage before firing)
            self.t = min(self.kin.tAvail, 120.0)
            self.set_pose()

            # Incremental trigger pull 0 -> sear break -> release
            self.fired = True
            self.sear = False
            self.log("trigger pulled")
            trig_step = max(1e-3, float(trigger_step_deg))
            n_trig = int(math.floor(14.0 / trig_step + 1e-9)) + 1  # 0 .. 14 deg (legacy: 57 x 0.25)
            if self.searB is not None and self.trigB is not None:
                sear_break_deg, peak_trigger_pull = self._static_pull(
                    trig_step, n_trig, f_string, mu, lt_spec, frames, trigger_curve, peak_trigger_pull)
                n_trig = 0  # the iterative loop below is only for the legacy sear-less latch
            for k in range(n_trig):
                deg = k * trig_step
                self.trig_pull_override_deg = deg
                self.pull = 0.0
                pre_break = (
                    self.nut.deg,
                    self.searB.deg if self.searB else None,
                    self.trigB.deg if self.trigB else None,
                    self.sx,
                    self.sy,
                    self.holder,
                    self.held,
                    self.latched,
                )
                self.relax(12)
                fi = _eval_trigger_forces(self, f_string, mu, lt_spec)
                if fi["F_trig"] > peak_trigger_pull:
                    peak_trigger_pull = float(fi["F_trig"])
                still_held = bool(self.holder == "nut" and self.nut.deg <= th_latched + 2.0)
                trigger_curve.append(
                    TriggerPullSample(
                        trigger_deg=round(float(self.trigB.deg if self.trigB else deg), 3),
                        sear_deg=round(float(self.searB.deg if self.searB else 0.0), 3),
                        nut_deg=round(float(self.nut.deg), 3),
                        N_ns_N=round(float(fi["N_ns"]), 1),
                        N_st_N=round(float(fi["N_st"]), 1),
                        F_trigger_N=round(float(fi["F_trig"]), 2),
                        sear_held=still_held,
                        neutral_deg=round(float(fi["neutral_deg"]), 3) if fi["N_st"] > 0 else None,
                    )
                )
                if still_held:
                    frames.append(self._snapshot_frame("trigger_pull", fi))
                else:
                    sear_break_deg = float(deg)
                    self.nut.set(pre_break[0])
                    if self.searB and pre_break[1] is not None:
                        self.searB.set(pre_break[1])
                    if self.trigB and pre_break[2] is not None:
                        self.trigB.set(pre_break[2])
                    self.sx, self.sy, self.holder, self.held, self.latched = pre_break[3:]
                    for _ in range(6):
                        self.relax(2)
                        frames.append(self._snapshot_frame("fire"))
                    break

            self.trig_pull_override_deg = None
            self.pull = 1.0
            for _ in range(45):
                self.relax(4)
                frames.append(self._snapshot_frame("fire"))
                if self.sx <= self.braceX + 0.3 or (self.holder == "free" and self.sx < -22.0):
                    break

            for _ in range(60):
                if self.sx <= self.braceX + 0.3:
                    break
                self.relax(40)
            released = self.sx <= self.braceX + 0.3
            self.release()
            self.relax(60)

        m = self.metrics
        res = {
            "captured": cap,
            "released": released,
            "thRear": th_rear,
            "thLatched": th_latched,
            "maxInterf": m["maxInterf"],
            "interfAt": m["interfAt"],
            "interfWhat": m["interfWhat"],
            "minPinGap": m["minPinGap"],
            "minPinGapAt": m["minPinGapAt"],
            "minMidarmGap": m["minMidarmGap"],
            "minMidarmGapAt": m["minMidarmGapAt"],
            "maxLift": m["maxLift"],
            "minPush": m["minPush"],
            "minPushAt": m["minPushAt"],
            "overtravel": (overtravel - cap_x) if cap else None,
            "latchT": m["latchT"],
            "latched_fi": latched_fi,
            "latched_models": latched_models,
            "peak_models": dict(self.peak_models),
            "peak_trigger_pull": peak_trigger_pull,
            "sear_break_deg": sear_break_deg,
            "st_exact_poses": self.st_exact_poses,
            "st_fallback_poses": self.st_fallback_poses,
            "ns_exact_poses": self.ns_exact_poses,
            "ns_fallback_poses": self.ns_fallback_poses,
            "ok": bool(cap and released and m["maxInterf"] < 0.05),
        }
        return res, frames, trigger_curve


    def pull_from_latched(self, f_string: float, lt: LatchSpec, trigger_step_deg: float) -> tuple[float | None, float] | None:
        """PULL-CHECK-ALIGN: (break deg, peak pull N) of a second pull from the latched pose the last auto_test
        solved, at another string force, friction (lt.mu, lt.mu_st) and spring set. The latched pose is geometric (no
        force enters it), so this is auto_test's own _static_pull without the carriage travel: the same numbers as a
        full auto_test at that load with cfg["mu"] = lt.mu (auto_test takes its nut-sear friction from the cfg). None = the run did not latch. Moves the bodies and logs events: call it after
        the run's results are read."""
        ref = getattr(self, "latched_ref", None)
        if ref is None:
            return None
        self.trig_pull_override_deg = None
        self.pull = 0.0
        self.nut.set(ref["nut"]); self.searB.set(ref["sear"]); self.trigB.set(0.0)
        self.sx, self.sy = ref["sx"], ref["sy"]
        self.peak_models = {}
        step = max(1e-3, float(trigger_step_deg))
        return self._static_pull(step, int(math.floor(14.0 / step + 1e-9)) + 1, float(f_string), float(lt.mu), lt, [], [], 0.0)


ST_EXACT_REACH_MM = 0.01


def _mu_st(mu: float, lt: LatchSpec | None) -> float:
    """Sear-trigger friction: LatchSpec.mu_st when set (TRIG-CHK1: nut-sear dry, sear-trigger oiled), else mu."""
    v = getattr(lt, "mu_st", None) if lt is not None else None
    return float(mu) if v is None else float(v)


def _eval_trigger_forces(
    sim: _LatchSim,
    f_string: float,
    mu: float,
    lt: LatchSpec,
    tau_str: float | None = None,
) -> dict[str, Any]:
    """Quasi-static nut -> sear -> trigger equilibrium with Coulomb friction in N frame. tau_str: string torque on the
    nut (N.mm); None = the old formula f_string x (string height - nut pivot height) (TRIG-12: the legacy model)."""
    zero = {
        "N_ns": 0.0,
        "N_st": 0.0,
        "F_trig": 0.0,
        "neutral_deg": 0.0,
        "mu_min": 0.0,
        "c_ns_B": None,
        "c_st_B": None,
        "fn_ns_B": None,
        "fn_st_B": None,
    }
    if sim.searB is None or sim.trigB is None or sim.holder != "nut":
        return zero

    # Nut-sear contact (TRIG-11): the exact nose-dowel-on-catch-blade contact when its features are known and the
    # dowel is on them (within ST_EXACT_REACH_MM), unless the pull statics found that another feature touches first
    # at this pose (_ns_mode "poly"); the polygon probe otherwise.
    exn = getattr(sim, "ns_exact", None)
    e_ns = exn.eval(sim.searB, sim.nut) if (exn is not None and getattr(sim, "_ns_mode", None) != "poly") else None
    if e_ns is not None and (e_ns["on_end"] or e_ns["gap"] > ST_EXACT_REACH_MM):
        e_ns = None
    if e_ns is not None:
        n_ns = (e_ns["ux"], e_ns["uy"])                 # nut -> sear: force on the sear from the nut
        c_ns = (e_ns["x"], e_ns["y"])
    else:
        old_n = sim.nut.deg
        sim.nut.set(old_n + 0.05)
        ct_ns = _deepest(sim.nut, sim.searB)
        sim.nut.set(old_n)
        if ct_ns is None:
            return zero

        sgn_ns = -1.0 if ct_ns["inB"] else 1.0
        n_ns = (sgn_ns * ct_ns["nx"], sgn_ns * ct_ns["ny"])
        c_ns = (ct_ns["x"], ct_ns["y"])
    rn = (c_ns[0] - sim.nut.px, c_ns[1] - sim.nut.py)
    rs = (c_ns[0] - sim.searB.px, c_ns[1] - sim.searB.py)

    t_ns = (-n_ns[1], n_ns[0])
    if (rs[1] * t_ns[0] - rs[0] * t_ns[1]) < 0.0:
        t_ns = (-t_ns[0], -t_ns[1])

    tau_str = max(0.0, (sim.sy - sim.nut.py) * f_string if tau_str is None else float(tau_str))
    f_sn =(-n_ns[0] + mu * t_ns[0], -n_ns[1] + mu * t_ns[1])
    lever_n = -(rn[0] * f_sn[1] - rn[1] * f_sn[0])
    if lever_n <= 0.1:
        return zero
    n_ns_val = tau_str / lever_n

    tau_nut_on_sear = n_ns_val * (rs[0] * (n_ns[1] - mu * t_ns[1]) - rs[1] * (n_ns[0] - mu * t_ns[0]))
    tau_need_from_trig = max(0.0, -tau_nut_on_sear - lt.sear_spring_torque_Nmm)

    c_ns_b = n_to_b(c_ns[0], c_ns[1], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    fn_ns_b = (-n_ns[0], n_ns[1])

    # Sear-trigger contact: the exact dowel-on-blade contact when its features are known and the dowel is on them
    # (within ST_EXACT_REACH_MM, about the overlap the 0.05 deg polygon probe below creates), unless the pull
    # statics found that another feature touches first at this pose (_st_mode "poly").
    ex = getattr(sim, "st_exact", None)
    e_st = ex.eval(sim.searB, sim.trigB) if (ex is not None and getattr(sim, "_st_mode", None) != "poly") else None
    if e_st is not None and (e_st["on_end"] or e_st["gap"] > ST_EXACT_REACH_MM):
        e_st = None
    if e_st is not None:
        n_st = (-e_st["ux"], -e_st["uy"])
        c_st = (e_st["x"], e_st["y"])
    else:
        old_s = sim.searB.deg
        sim.searB.set(old_s - 0.05)
        ct_st = _deepest(sim.searB, sim.trigB)
        sim.searB.set(old_s)
        if ct_st is None:
            return {
                **zero,
                "N_ns": float(n_ns_val),
                "c_ns_B": (round(c_ns_b[0], 3), round(c_ns_b[1], 3)),
                "fn_ns_B": (round(fn_ns_b[0], 4), round(fn_ns_b[1], 4)),
            }

        sgn_st = -1.0 if ct_st["inB"] else 1.0
        n_st = (sgn_st * ct_st["nx"], sgn_st * ct_st["ny"])
        c_st = (ct_st["x"], ct_st["y"])
    r_st_s = (c_st[0] - sim.searB.px, c_st[1] - sim.searB.py)
    rt = (c_st[0] - sim.trigB.px, c_st[1] - sim.trigB.py)

    t_st = (-n_st[1], n_st[0])
    if (-rt[1] * t_st[0] + rt[0] * t_st[1]) < 0.0:
        t_st = (-t_st[0], -t_st[1])

    mu_s = _mu_st(mu, lt)                                  # TRIG-CHK1: sear-trigger friction (None -> mu)
    f_ts = (-n_st[0] + mu_s * t_st[0], -n_st[1] + mu_s * t_st[1])
    lever_s = r_st_s[0] * f_ts[1] - r_st_s[1] * f_ts[0]
    if lever_s <= 0.1:
        return zero
    n_st_val = tau_need_from_trig / lever_s

    rt_cross_n = rt[0] * n_st[1] - rt[1] * n_st[0]
    rt_dot_n = abs(rt[0] * n_st[0] + rt[1] * n_st[1])
    neutral_deg = math.degrees(math.atan2(rt_cross_n, max(1e-6, rt_dot_n)))
    mu_min = max(0.0, rt_cross_n / max(1e-6, rt_dot_n))

    tau_sear_on_trig = n_st_val * (rt[0] * (n_st[1] - mu_s * t_st[1]) - rt[1] * (n_st[0] - mu_s * t_st[0]))
    tau_finger = max(0.0, lt.trigger_spring_torque_Nmm - tau_sear_on_trig)
    f_trig = tau_finger / max(1.0, lt.trigger_finger_radius_mm)

    c_st_b = n_to_b(c_st[0], c_st[1], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    fn_st_b = (-n_st[0], n_st[1])
    return {
        "N_ns": float(n_ns_val),
        "N_st": float(n_st_val),
        "F_trig": float(f_trig),
        "neutral_deg": float(neutral_deg),
        "mu_min": float(mu_min),
        "c_ns_B": (round(c_ns_b[0], 3), round(c_ns_b[1], 3)),
        "c_st_B": (round(c_st_b[0], 3), round(c_st_b[1], 3)),
        "fn_ns_B": (round(fn_ns_b[0], 4), round(fn_ns_b[1], 4)),
        "fn_st_B": (round(fn_st_b[0], 4), round(fn_st_b[1], 4)),
    }


def _arc_n(cx: float, cy: float, r: float, a0: float, a1: float, step: float) -> list[list[float]]:
    n = max(1, int(math.ceil(abs(a1 - a0) / step)))
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        out.append([round(cx + r * math.cos(a), 3), round(cy + r * math.sin(a), 3)])
    return out


def resolve_profile_spec_path(spec_file: str) -> Path:
    """Resolve a latch profile_spec_file the same way for loading and for cache keys."""
    p = Path(spec_file)
    if not p.exists():
        cand = SNAPSHOTS_DIR / spec_file
        if not cand.exists() and not spec_file.endswith(".json"):
            cand = SNAPSHOTS_DIR / f"{spec_file}.json"
        p = cand
    if not p.exists():
        raise FileNotFoundError(f"Latch profile spec not found: {spec_file}")
    return p


def profile_spec_sha256(spec_file: str | None) -> str | None:
    """sha256 of the resolved spec file CONTENTS (None when the CAD baseline geometry is used)."""
    if not spec_file:
        return None
    return hashlib.sha256(resolve_profile_spec_path(spec_file).read_bytes()).hexdigest()


# TRIG-11: export resolutions, as refinement factors of the generator's export (arcs in trigger_v3.QS * k segments,
# chord tolerance trigger_v3.SIMPLIFY_MM / simplify_div).
#
# EXPORT_FACET_K: the outlines the mechanics run on (contact searches, relax, interference). 1 = the committed spec
# file. Break, hold, pull, N_ns and N_st are identical at k = 1, 2, 4, 8, 16, 32 in all 24 (case, mu) of nominal and
# the reviewer's worst 20 (both contacts of the pull statics are exact): docs/trigger_v3/convergence.md 8.2 / 8.7.
#
# CORNER_EXPORT_K: the outlines the corner measure of R1 / R3 / R4 is read on. The measure (distance to the nearest
# vertex on a convex corner, CORNER_TURN_DEG within CORNER_WINDOW_MM) is unchanged; it reads VERTICES, so it is only
# as good as the export. With the chord tolerance refined as 1/k (the TRIG-01 levels) the simplification still drops
# the vertex at an edge break's tangent point at some k and the value jumps by up to 0.0086 mm between k = 8, 16
# and 32 (mc777_55, mc777_163, mc777_95). Refined as 1/k^2 (simplify_div = k^2) the arc vertices are kept and the
# measure converges (convergence.md 8.7): its limit is the distance to the tangent point, because for an edge break
# of radius <= 0.5 * CORNER_WINDOW_MM / radians(CORNER_TURN_DEG) = 0.239 mm the tangent-point vertex already sees
# >= 30 deg of turn in its half window. This changes the export, not the measure, the thresholds or the window.
EXPORT_FACET_K: float = 1
CORNER_EXPORT_K: float = 16
_SPEC_GEOM_CACHE: dict[tuple[str, float, float], tuple[dict[str, Any], dict[str, Any]]] = {}


def _spec_geometry(spec_file: str, facet_k: float | None = None,
                   simplify_div: float | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    """(spec with the outlines to use, export info) for a latch profile spec file, at refinement facet_k (default
    EXPORT_FACET_K) and chord-tolerance divisor simplify_div (default facet_k).

    A generator-backed spec whose committed outlines are exactly the generator's export of its parameters (k = 1,
    within profile_spec.GEOM_TOL_MM; pivots are not compared, as-built instances move them) gets the generator's
    export of the same parameters at that resolution, with the spec's own pivots. Any other spec (no generator, a
    generator without simplify_div, committed outlines that differ from the generator's) keeps its committed
    outlines."""
    k = float(EXPORT_FACET_K if facet_k is None else facet_k)
    sdiv = float(k if simplify_div is None else simplify_div)
    p = resolve_profile_spec_path(spec_file)
    data = p.read_bytes()
    key = (hashlib.sha256(data).hexdigest(), k, sdiv)
    if key in _SPEC_GEOM_CACHE:
        return _SPEC_GEOM_CACHE[key]
    raw = json.loads(data.decode("utf-8"))
    info: dict[str, Any] = {"facet_k": 1.0, "simplify_div": 1.0, "source": "spec file"}
    ref = str(raw.get("generator", ""))
    if (k != 1 or sdiv != 1) and ref.startswith("px2_twin.") and "parameters" in raw:
        import inspect

        from px2_twin.sims.latch_contact import profile_spec as PS

        fn = PS.load_generator(ref)
        if "simplify_div" in inspect.signature(fn).parameters:
            if PS.compare(raw, {**fn(raw["parameters"]), "pivots_B": raw["pivots_B"]}):
                info["source"] = "spec file (outlines differ from the generator's k = 1 export; not refined)"
            else:
                fine = fn(raw["parameters"], facet_k=k, simplify_div=sdiv)
                raw = {**raw, "profiles_rel_B": fine["profiles_rel_B"]}
                info = {"facet_k": k, "simplify_div": sdiv, "source": f"generator {ref}"}
    if len(_SPEC_GEOM_CACHE) > 32:
        _SPEC_GEOM_CACHE.clear()
    _SPEC_GEOM_CACHE[key] = (raw, info)
    return raw, info


def _corner_geometry(design: DesignSpec, geom: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Outlines for the corner measure: the spec's export at CORNER_EXPORT_K (chord tolerance / k^2), same pivots as
    the mechanics; or the mechanics' own outlines when the spec cannot be refined (CAD polygons, frozen presets)."""
    spec_file = design.latch.profile_spec_file
    if not spec_file:
        return geom, {"facet_k": 1.0, "simplify_div": 1.0, "source": "cad snapshot"}
    if CORNER_EXPORT_K == 1:
        return geom, _spec_geometry(spec_file)[1]
    raw, info = _spec_geometry(spec_file, CORNER_EXPORT_K, CORNER_EXPORT_K ** 2)
    if info["source"].startswith("spec file"):
        return geom, _spec_geometry(spec_file)[1]
    prof = raw["profiles_rel_B"]
    return ({**geom, "nut_poly": prof["nut"], "sear_poly": prof["sear"], "trigger_poly": prof["trigger"],
             "sear_vs_nut": prof.get("sear_vs_nut") or geom.get("sear_vs_nut")}, info)


# Corner-contact rules (brief v2 section 5.2, thresholds frozen at Gate 0 = R1 / R4):
# a contact point closer than this to a convex corner of either body FAILs.
CORNER_CONTACT_MIN_MM = {"ns": 1.0, "st": 0.3}
# A "convex corner" is any stretch of boundary that turns >= CORNER_TURN_DEG (convex) within
# CORNER_WINDOW_MM of arc length: catches sharp vertices AND discretised edge breaks / small tip radii
# (radius below ~CORNER_WINDOW_MM / radians(CORNER_TURN_DEG) = 0.48 mm). Matches latch_audit's 30 deg.
CORNER_TURN_DEG = 30.0
CORNER_WINDOW_MM = 0.25


def _place_b(piv: tuple[float, float], poly_rel: list[list[float]], deg_n: float) -> np.ndarray:
    """Body outline in Frame B at sim angle deg_n (same convention as tools/latch_audit.place)."""
    a = math.radians(-deg_n)
    c, s = math.cos(a), math.sin(a)
    arr = np.asarray(poly_rel, dtype=float)
    return np.column_stack([piv[0] + arr[:, 0] * c - arr[:, 1] * s, piv[1] + arr[:, 0] * s + arr[:, 1] * c])


def convex_corner_points(poly: np.ndarray) -> np.ndarray:
    """Vertices lying on a convex corner (windowed turning, see CORNER_TURN_DEG / CORNER_WINDOW_MM).

    TRIG-11: each vertex's window is located with searchsorted on the arc-length coordinate (with a margin), then
    tested with the same expressions as before (|s_j - s_i|, perim - |s_j - s_i|, against half the window) and the
    turns summed in the same index order, so the result is bit-identical to the all-pairs version
    (_convex_corner_points_all_pairs, compared in test_trig11) at O(n log n) instead of O(n^2)."""
    pts = _ensure_ccw(poly)
    n = len(pts)
    prev = np.roll(pts, 1, axis=0)
    nxt = np.roll(pts, -1, axis=0)
    v1 = pts - prev
    v2 = nxt - pts
    turn = np.degrees(np.arctan2(v1[:, 0] * v2[:, 1] - v1[:, 1] * v2[:, 0], np.sum(v1 * v2, axis=1)))
    seg = np.hypot(v2[:, 0], v2[:, 1])
    s_arc = np.concatenate([[0.0], np.cumsum(seg)[:-1]])
    perim = float(np.sum(seg))
    out = []
    lim = 0.5 * CORNER_WINDOW_MM + 1e-12
    pad = 1e-9 * max(1.0, perim)
    for i in np.nonzero(turn > 0.0)[0]:
        si = float(s_arc[i])
        lo = int(np.searchsorted(s_arc, si - lim - pad, side="left"))
        hi = int(np.searchsorted(s_arc, si + lim + pad, side="right"))
        if perim <= 2.0 * (lim + pad):
            idx = np.arange(n)
        elif si - lim - pad <= 0.0 or si + lim + pad >= perim:              # the window wraps past the start
            a = int(np.searchsorted(s_arc, si + lim + pad - perim, side="right"))
            b = int(np.searchsorted(s_arc, si - lim - pad + perim, side="left"))
            idx = np.unique(np.concatenate([np.arange(0, a), np.arange(lo, hi), np.arange(b, n)]))
        else:
            idx = np.arange(lo, hi)
        d = np.abs(s_arc[idx] - si)
        d = np.minimum(d, perim - d)
        w = float(np.sum(turn[idx[d <= lim]]))
        if w >= CORNER_TURN_DEG:
            out.append(pts[i])
    return np.asarray(out).reshape(-1, 2)


def _convex_corner_points_all_pairs(poly: np.ndarray) -> np.ndarray:
    """The O(n^2) version of convex_corner_points as it was before TRIG-11, kept as the reference for its test."""
    pts = _ensure_ccw(poly)
    n = len(pts)
    prev = np.roll(pts, 1, axis=0)
    nxt = np.roll(pts, -1, axis=0)
    v1 = pts - prev
    v2 = nxt - pts
    turn = np.degrees(np.arctan2(v1[:, 0] * v2[:, 1] - v1[:, 1] * v2[:, 0], np.sum(v1 * v2, axis=1)))
    seg = np.hypot(v2[:, 0], v2[:, 1])
    s_arc = np.concatenate([[0.0], np.cumsum(seg)[:-1]])
    perim = float(np.sum(seg))
    out = []
    half = 0.5 * CORNER_WINDOW_MM
    for i in range(n):
        if turn[i] <= 0.0:
            continue
        d = np.abs(s_arc - s_arc[i])
        d = np.minimum(d, perim - d)
        w = float(np.sum(turn[d <= half + 1e-12]))
        if w >= CORNER_TURN_DEG:
            out.append(pts[i])
    return np.asarray(out).reshape(-1, 2)


def contact_corner_distances(frame: LatchFrame, geom: dict[str, Any]) -> dict[str, dict[str, float]]:
    """Distance (mm) from each contact point to the nearest convex corner of each body in that contact."""
    res: dict[str, dict[str, float]] = {}
    placed = {"nut": _place_b(geom["nut_pivot_B"], geom["nut_poly"], frame.nut_deg)}
    if frame.sear_deg is not None:
        placed["sear"] = _place_b(geom["sear_pivot_B"], geom["sear_poly"], frame.sear_deg)
    if frame.trigger_deg is not None:
        placed["trigger"] = _place_b(geom["trigger_pivot_B"], geom["trigger_poly"], frame.trigger_deg)
    if frame.sear_deg is not None and geom.get("sear_vs_nut"):
        placed["sear@ns"] = [_place_b(geom["sear_pivot_B"], r, frame.sear_deg) for r in geom["sear_vs_nut"]]
    for key, pair in (("ns", ("nut", "sear")), ("st", ("sear", "trigger"))):
        c = frame.contact_ns_B if key == "ns" else frame.contact_st_B
        if c is None or any(b not in placed for b in pair):
            continue
        res[key] = {}
        for b in pair:
            g = placed.get("sear@ns", placed[b]) if (key == "ns" and b == "sear") else placed[b]
            rings = g if isinstance(g, list) else [g]
            cp = np.vstack([convex_corner_points(r) for r in rings] + [np.empty((0, 2))])
            res[key][b] = float(np.min(np.hypot(cp[:, 0] - c[0], cp[:, 1] - c[1]))) if len(cp) else 1e9
    return res


def _export_info(design: DesignSpec) -> dict[str, Any]:
    spec_file = design.latch.profile_spec_file
    if not spec_file:
        return {"export_facet_k": 1.0, "export_source": "cad snapshot"}
    info = _spec_geometry(spec_file)[1]
    return {"export_facet_k": info["facet_k"], "export_source": info["source"]}


def _resolve_latch_geometry(
    design: DesignSpec,
    cad: CadSnapshot,
) -> tuple[
    tuple[float, float],
    tuple[float, float],
    list[list[float]],
    list[list[float]],
    list[list[float]],
]:
    """Return active (sear_pivot_B, trigger_pivot_B, nut_poly_rel, sear_poly_rel, trigger_poly_rel)."""
    lc = cad.latch
    spec_file = design.latch.profile_spec_file
    if not spec_file:
        return (
            lc.sear_pivot_B,
            lc.trigger_pivot_B,
            lc.nut_poly_rel,
            lc.sear_poly_rel,
            lc.trigger_poly_rel,
        )

    raw, _ = _spec_geometry(spec_file)
    piv = raw["pivots_B"]
    prof = raw["profiles_rel_B"]
    sear_piv = (float(piv["sear"][0]), float(piv["sear"][1]))
    trig_piv = (float(piv["trigger"][0]), float(piv["trigger"][1]))
    nut_poly = _ensure_ccw(prof["nut"]).tolist()
    sear_poly = _ensure_ccw(prof["sear"]).tolist()
    trig_poly = _ensure_ccw(prof["trigger"]).tolist()
    return sear_piv, trig_piv, nut_poly, sear_poly, trig_poly


def _resolve_sear_vs_nut(design: DesignSpec) -> list[list[list[float]]] | None:
    """Optional sear outline seen by the nut (rings, relative to the sear pivot, B axes): a forked sear whose
    cheeks straddle the nut meets it only with its centre plate and cross dowel. None = same as the sear outline."""
    spec_file = design.latch.profile_spec_file
    if not spec_file:
        return None
    raw, _ = _spec_geometry(spec_file)
    rings = raw.get("profiles_rel_B", {}).get("sear_vs_nut")
    if not rings:
        return None
    return [_ensure_ccw(r).tolist() for r in rings]


ST_FEATURE_FIT_MM = 0.005


def _exact_from_features(f: dict[str, Any] | None, chain_key: str, chain_outline: Any,
                         dowel_rings: list[Any]) -> dict[str, Any] | None:
    """Exact circle-on-chain contact features in N axes (relative to each pivot), kept only where they lie on the
    spec's own outlines within ST_FEATURE_FIT_MM. The chain is kept up to the first feature that is not on the
    outline (with a 7075 body milled oversize, the body can stand proud of an insert feature, which is then not
    the surface); the dowel reaching the end of the kept chain is reported by _ExactST (on_end) and that pose uses
    polygons. At least the flat and the edge break next to it must fit, and the dowel circle must lie on one of the
    rings it belongs to."""
    if not f:
        return None
    prep = _PolyPrep(_ensure_ccw(chain_outline))
    chain = []
    for prim in f["blade"][chain_key]:
        p0, p1 = np.asarray(prim["p0"], float), np.asarray(prim["p1"], float)
        if prim["type"] == "arc":
            c = np.asarray(prim["c"], float)
            a0, a1 = math.atan2(*(p0 - c)[::-1]), math.atan2(*(p1 - c)[::-1])
            da = (a1 - a0 + math.pi) % (2.0 * math.pi) - math.pi
            pts = [c + prim["r"] * np.array([math.cos(a0 + da * k / 8), math.sin(a0 + da * k / 8)]) for k in range(9)]
        else:
            pts = [p0 + (p1 - p0) * k / 8 for k in range(9)]
        pts = np.asarray(pts)
        sd_t, _, _ = prep.sd_batch(pts[:, 0].copy(), pts[:, 1].copy())
        if float(np.max(np.abs(sd_t))) > ST_FEATURE_FIT_MM:
            break
        chain.append(prim)
    dc, r = np.asarray(f["dowel"]["c_rel_sear_B"], float), float(f["dowel"]["r"])
    ang = np.radians(np.arange(0.0, 360.0, 5.0))
    on_ring = 0.0
    for ring in dowel_rings:
        sd_s, _, _ = _PolyPrep(_ensure_ccw(ring)).sd_batch(dc[0] + r * np.cos(ang), dc[1] + r * np.sin(ang))
        on_ring = max(on_ring, float(np.mean(np.abs(sd_s) <= ST_FEATURE_FIT_MM)))
    if len(chain) < 2 or on_ring < 0.2:   # flat + the edge break next to it at least
        return None
    mir = lambda q: [-float(q[0]), float(q[1])]
    return {"dowel_c": mir(dc), "r": r,
            "chain": [{**{k: v for k, v in prim.items() if k not in ("p0", "p1", "c")},
                       **{k: mir(prim[k]) for k in ("p0", "p1", "c") if k in prim}} for prim in chain]}


def _spec_contact_features(design: DesignSpec) -> tuple[dict[str, Any], dict[str, Any]] | None:
    """(spec, contact_features(parameters)) when the spec comes from a px2_twin generator that offers them."""
    spec_file = design.latch.profile_spec_file
    if not spec_file:
        return None
    raw, _ = _spec_geometry(spec_file)
    mod_name = str(raw.get("generator", "")).partition(":")[0]
    if not mod_name.startswith("px2_twin.") or "parameters" not in raw:
        return None
    fn = getattr(importlib.import_module(mod_name), "contact_features", None)
    if fn is None:
        return None
    f = dict(fn(raw["parameters"]) or {})
    cad = raw.get("cad_contact")
    if cad and cad.get("sear_trigger"):
        # TRIG-INSERT: the spec's trigger and sear outlines are the CAD's (cad_contact.py); so are the roller and the
        # release block's arcs the exact sear-trigger contact runs on
        f["sear_trigger"] = cad["sear_trigger"]
    return raw, f


def _resolve_st_exact(design: DesignSpec) -> dict[str, Any] | None:
    """Exact sear-trigger contact features (TRIG-01): the sear tail dowel (circle) on the trigger blade chain.
    Used only when the generator module offers contact_features(parameters) AND the features lie on the spec's
    own outlines within ST_FEATURE_FIT_MM (so a spec whose outlines do not come from these parameters keeps the
    polygon contact)."""
    got = _spec_contact_features(design)
    if got is None:
        return None
    raw, f = got
    prof = raw["profiles_rel_B"]
    return _exact_from_features(f.get("sear_trigger"), "chain_rel_trigger_B", prof["trigger"], [prof["sear"]])


def _resolve_ns_exact(design: DesignSpec) -> dict[str, Any] | None:
    """Exact nut-sear contact features (TRIG-11): the sear nose cross dowel (circle) on the nut catch blade chain
    (ground face, catch edge break, insert outer end). Same conditions as _resolve_st_exact; the dowel circle must
    lie on the sear outline the nut meets (sear_vs_nut rings when the spec has them)."""
    got = _spec_contact_features(design)
    if got is None:
        return None
    raw, f = got
    prof = raw["profiles_rel_B"]
    rings = prof.get("sear_vs_nut") or [prof["sear"]]
    return _exact_from_features(f.get("nut_sear"), "chain_rel_nut_B", prof["nut"], rings)


def _spec_stops(design: DesignSpec) -> dict[str, float]:
    """The CAD's sear close stop and nut open stop (deg) when the profile spec carries them (cad_contact.py open_stops);
    empty for every other spec, which keeps the sim's own 2.0 deg and the design's nut_th_max_deg."""
    if not design.latch.profile_spec_file:
        return {}
    raw, _ = _spec_geometry(design.latch.profile_spec_file)
    return {k: float(v) for k, v in ((raw.get("cad_contact") or {}).get("stops_deg") or {}).items()}


def _spec_closer(design: DesignSpec) -> dict[str, Any] | None:
    """CLOSER-IN-SIM: the closer pin, its bushing and the midarm as drawn (cad_contact.closer_parts), when the profile spec
    carries them; None for every other spec and for the frozen presets, which keep the 2026-11-29 STEP's closer and no midarm."""
    if not design.latch.profile_spec_file:
        return None
    raw, _ = _spec_geometry(design.latch.profile_spec_file)
    return (raw.get("cad_contact") or {}).get("closer")


def closer_pin_C(design: DesignSpec, closer: dict[str, Any]) -> tuple[float, float]:
    """The drawn closer pin in the level carriage frame C (mm): it is kept relative to the line from the rear to the front pin."""
    cg = design.carriage
    a = math.atan2(cg.zF - cg.zR, cg.dx)
    x, z = closer["pin_rel_pins"]
    return x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)


def _nut_outline_pivot_z_b(design: DesignSpec) -> float:
    """B z of the pivot the nut outline is drawn about (TRIG-23): the spec's pivots_B["nut"] when the latch runs on a
    profile spec (outline relative to it), else the design's nut_pivot_B. A design pivot offset on top of it (the
    tolerance samples' pivot play, gate3 `_piv`) moves the outline, groove included, rigidly with the pivot, so it
    leaves the groove arm unchanged."""
    spec_file = design.latch.profile_spec_file
    if spec_file:
        raw, _ = _spec_geometry(spec_file)
        p = (raw.get("pivots_B") or {}).get("nut")
        if p is not None:
            return float(p[1])
    return float(design.latch.nut_pivot_B[1])


def _build_latch_cfg(design: DesignSpec, cad: CadSnapshot) -> dict[str, Any]:
    lt = design.latch
    cg = design.carriage
    lc = cad.latch
    sear_pivot_b, trig_pivot_b, nut_poly_rel_b, sear_poly_rel_b, trig_poly_rel_b = _resolve_latch_geometry(design, cad)

    # Convert B-frame geometries into reference N frame (origin = DEFAULT_NUT_ORIGIN_B = (-185.99, 17.0))
    nut_pivot_n = list(b_to_n(lt.nut_pivot_B[0], lt.nut_pivot_B[1], nut_origin_b=DEFAULT_NUT_ORIGIN_B))
    sear_pivot_n = list(b_to_n(sear_pivot_b[0], sear_pivot_b[1], nut_origin_b=DEFAULT_NUT_ORIGIN_B))
    trig_pivot_n = list(b_to_n(trig_pivot_b[0], trig_pivot_b[1], nut_origin_b=DEFAULT_NUT_ORIGIN_B))

    nut_poly_n = [[-p[0], p[1]] for p in nut_poly_rel_b]
    sear_poly_n = [[-p[0], p[1]] for p in sear_poly_rel_b]
    trig_poly_n = [[-p[0], p[1]] for p in trig_poly_rel_b]
    sear_vs_nut_b = _resolve_sear_vs_nut(design)
    sear_vs_nut_n = [[[-q[0], q[1]] for q in ring] for ring in sear_vs_nut_b] if sear_vs_nut_b else None
    slider_poly_n = c_to_latch_local(lc.slider_poly_C).tolist()
    bush_upper_plate_n = c_to_latch_local(lc.bush_upper_plate_C).tolist()
    bush_upper_track_n = lc.bush_upper_track_N if lc.bush_upper_track_N else bush_upper_plate_n
    bush_lower_track_n = lc.bush_lower_track_N if lc.bush_lower_track_N else c_to_latch_local(lc.bush_lower_track_C).tolist()

    step_pin_n = b_to_n(lc.step_pin_lower_B[0], lc.step_pin_lower_B[1], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    step_str_n = b_to_n(lc.step_string_B[0], lc.step_string_B[1], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    seat_n = [round(step_str_n[0] - step_pin_n[0], 3), round(step_str_n[1] - step_pin_n[1], 3)]

    drawn = _spec_closer(design)
    dz = cg.zF - cg.zR
    x0_n, y_low_n = b_to_n(cg.rear_stop_x_B, cg.zR, nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    y_up_n = y_low_n + dz

    if lt.rear_curve_enabled:
        pins = [
            {"name": "lower rod", "p": [0.0, 0.0], "r": 1.5, "hitsNut": True},
            {"name": "upper rod", "p": [-lc.step_pin_upper_C[0], lc.step_pin_upper_C[1]], "r": 1.5, "hitsNut": True},
        ]
        upper_track = _arc_n(-10.1, -14.1, 14.1, 79.08, 90.0, 2.0) + [[-156.1, 0.0]] + _arc_n(-156.1, -11.0, 11.0, 95.0, 161.0, 6.0)
        lower_track = [[-1.866, -11.0], [-155.745, -11.0]]
        bushings = [
            {"name": "upper bushing", "pin": 1, "follow": "track", "hitsNut": True, "poly": bush_upper_track_n},
            {"name": "lower bushing", "pin": 0, "follow": "track", "hitsNut": True, "poly": bush_lower_track_n},
        ]
    else:
        pins = [
            {"name": "rear pin", "p": [0.0, 0.0], "r": 1.5, "hitsNut": True},
            {"name": "front pin", "p": [-cg.dx, dz], "r": 1.5, "hitsNut": True},
        ]
        if cg.has_closer_rod and drawn:
            cx, cz = closer_pin_C(design, drawn)
            pins.append({"name": "closer rod", "p": [-cx - lt.closer_offset_B[0], cz + lt.closer_offset_B[1]], "r": 1.5, "hitsNut": True})
            bush_upper_plate_n = [[-x, z] for x, z in drawn["bush_rel_pin"]]
        elif cg.has_closer_rod:
            cx_l = -(lc.step_pin_upper_C[0] + (cg.closer_rod_C[0] - 5.32)) - lt.closer_offset_B[0]
            cz_l = lc.step_pin_upper_C[1] + (cg.closer_rod_C[1] - 11.0) + lt.closer_offset_B[1]
            pins.append({"name": "closer rod", "p": [cx_l, cz_l], "r": 1.5, "hitsNut": True})
        upper_track = [[x0_n - cg.dx, y_up_n], [-200.0 - cg.dx, y_up_n]]
        lower_track = [[x0_n, y_low_n], [-200.0, y_low_n]]
        bushings = []
        if cg.has_closer_rod:
            bushings.append({"name": "closer bushing", "pin": 2, "follow": "plate", "hitsNut": True, "poly": bush_upper_plate_n})
        bushings.append({"name": "rear bushing", "pin": 0, "follow": "track", "hitsNut": True, "poly": bush_lower_track_n})

    midarm = None
    if drawn and not lt.rear_curve_enabled:
        lv = design.lever
        if abs(lv.midarm_length_mm - drawn["midarm_joint_mm"]) > 0.05:
            raise ValueError(f"midarm: the build's {lv.midarm_length_mm} mm is not the drawn {drawn['midarm_joint_mm']} mm")
        midarm = {"poly": [[x, -z] for x, z in drawn["midarm_rel_eye"]], "crank_r": lv.crank_radius_mm, "length": lv.midarm_length_mm,
                  "pivot": list(b_to_n(lv.pivot_B[0], lv.pivot_B[1], nut_origin_b=DEFAULT_NUT_ORIGIN_B))}

    stops = _spec_stops(design)
    return {
        "name": design.name,
        "travelMax": lt.travel_max_mm,
        "mu": lt.mu,
        # TRIG-FIX: sear-trigger friction for the kinematic pushes too (written only when set: cfg unchanged otherwise)
        **({"mu_st": lt.mu_st} if getattr(lt, "mu_st", None) is not None else {}),
        "nut": {
            "pivot": nut_pivot_n,
            "cad_seat_arm_mm": cad_seat_arm_mm(_nut_outline_pivot_z_b(design)),
            "poly": nut_poly_n,
            "thMin": lt.nut_th_min_deg,
            "thMax": stops.get("nut_open", lt.nut_th_max_deg),
            "bias": "none",
            "start": "open",
            "startAngle": 0.0,
        },
        "sear": {"enabled": False, "engageAt": 0.0},
        "parts": {
            "sear": {"pivot": sear_pivot_n, "poly": sear_poly_n, "poly_vs_nut": sear_vs_nut_n, "min": -45.0, "max": stops.get("sear_close", 2.0), "spring": 1.0},
            "trigger": {"pivot": trig_pivot_n, "poly": trig_poly_n, "min": 0.0, "max": 45.0, "spring": -1.0, "pullTo": 12.0},
            "st_exact": _resolve_st_exact(design),
            "ns_exact": _resolve_ns_exact(design),
        },
        "slider": {"poly": slider_poly_n, "pins": pins},
        "framePins": [],
        "tracks": {"lower": lower_track, "upper": upper_track},
        "string": {"r": cad.hook_pin_r_mm, "y0": step_str_n[1], "floor": 7.5, "seat": seat_n},
        "actuator": {"enabled": False, "onAt": 14.0, "offAt": 1.5, "angle": 42.0},
        "bushings": bushings,
        **({"midarm": midarm} if midarm else {}),
    }


# Rule decision D10 (trigger agent, delegated by Gabriel 2026-11-30): R1/R4 apply at latch and at every held
# trigger position up to this fraction of the break travel (a half-pulled, held trigger). Beyond it the dowel is
# rolling over the release edge, which every sear must do; that part is reported, not checked.
R4_HELD_FRACTION = 0.5


def _worst_corner_contact(frames: list[LatchFrame], geom: dict[str, Any], break_deg: float | None = None,
                          held_fraction: float | None = None) -> dict[str, Any]:
    """Worst contact-to-convex-corner distance over the latched frame and the held trigger-pull frames
    (all of them, or those with trigger angle <= held_fraction * break_deg)."""
    held = [f for f in frames if f.phase == "trigger_pull"]
    edge_pair = None
    if held_fraction is not None and break_deg:
        edge = held_fraction * break_deg
        inside = [f for f in held if (f.trigger_deg or 0.0) <= edge + 1e-9]
        beyond = sorted((f for f in held if (f.trigger_deg or 0.0) > edge + 1e-9 and f.contact_st_B is not None),
                        key=lambda f: f.trigger_deg or 0.0)
        if inside and beyond:
            edge_pair = (max(inside, key=lambda f: f.trigger_deg or 0.0), beyond[0], edge)
        held = inside
    latched = [f for f in frames if f.phase == "pull_away" and f.contact_ns_B is not None]
    cand = (latched[-1:] if latched else []) + held
    worst: dict[str, Any] = {"ns": None, "st": None}

    def consider(key, dist, body, f, trig, c):
        if worst[key] is None or dist < worst[key]["dist_mm"]:
            worst[key] = {"dist_mm": dist, "body": body, "phase": f.phase, "trigger_deg": trig, "contact_B": c}

    for f in cand:
        d = contact_corner_distances(f, geom)
        for key in ("ns", "st"):
            if key not in d:
                continue
            body, dist = min(d[key].items(), key=lambda kv: kv[1])
            consider(key, dist, body, f, f.trigger_deg, f.contact_ns_B if key == "ns" else f.contact_st_B)
    # The window ends at held_fraction * break, which generally falls between two trigger steps: the distance at
    # the window edge is interpolated between the last step inside and the first step beyond it, so the result
    # doesn't depend on where the step grid happens to fall (R14 convergence).
    if edge_pair is not None:
        f0, f1, edge = edge_pair
        d0, d1 = contact_corner_distances(f0, geom), contact_corner_distances(f1, geom)
        t0, t1 = f0.trigger_deg or 0.0, f1.trigger_deg or 0.0
        w = (edge - t0) / (t1 - t0) if t1 > t0 else 0.0
        for key in ("ns", "st"):
            if key in d0 and key in d1:
                b0, v0 = min(d0[key].items(), key=lambda kv: kv[1])
                v1 = min(d1[key].values())
                consider(key, v0 + w * (v1 - v0), b0, f0, round(edge, 4), f0.contact_ns_B if key == "ns" else f0.contact_st_B)
    return worst


# TRIG-20, Gabriel 2026-12-01 10:29 (request SUP-1796117341, decision A on ops/parked/TRIG-11-corner-measure.md):
# wherever the spec carries the generator's true contact features, R1 / R3 / R4 are measured as the distance along
# the flat from the exact contact point to the tangent point where the edge break starts (_ExactST.flat_distance).
# The nearest-convex-corner-vertex measure (contact_corner_distances, on the CORNER_EXPORT_K export) is used only for
# specs without features (cad_baseline, the frozen presets, any spec whose features are not on its outlines), and
# is still reported beside it (corner_vertex_* outputs). The limits (CORNER_CONTACT_MIN_MM), the D10 window and the
# window-edge interpolation are unchanged: only how the distance is measured.
CORNER_TRUE_BODY = {"ns": "nut", "st": "trigger"}


def _worst_true_corner(frames: list[LatchFrame], break_deg: float | None = None,
                       held_fraction: float | None = None) -> dict[str, Any]:
    """_worst_corner_contact on the true-feature distance: held trigger-pull frames whose contact is exact (they
    carry corner_true_*), the latched pose being the trigger-pull frame at 0 deg (the statics pose; the pull_away
    frame is posed on the faceted outlines). Same window and same window-edge interpolation as the vertex measure;
    a frame at the window edge itself (the sim samples it exactly; frame angles are rounded to 0.001 deg) counts as
    inside. A key whose frames carry no true distance is None (the caller falls back to the vertex measure)."""
    held = [f for f in frames if f.phase == "trigger_pull"]
    worst: dict[str, Any] = {"ns": None, "st": None}
    if not held:
        return worst
    edge = held_fraction * break_deg if (held_fraction is not None and break_deg) else None
    edge_r = round(edge, 3) if edge is not None else None

    def inside(f: LatchFrame) -> bool:
        t = f.trigger_deg or 0.0
        return edge is None or t <= edge + 1e-9 or abs(t - edge_r) < 1e-9

    def entry(key: str, d: float, f: LatchFrame, trig: float | None) -> dict[str, Any]:
        return {"dist_mm": d, "body": CORNER_TRUE_BODY[key], "phase": f.phase, "trigger_deg": trig,
                "contact_B": f.contact_ns_B if key == "ns" else f.contact_st_B,
                "at": getattr(f, f"corner_true_{key}_at"), "measure": "true_feature"}

    for key in ("ns", "st"):
        fld = f"corner_true_{key}_mm"
        cand = [f for f in held if getattr(f, fld) is not None]
        ins = [f for f in cand if inside(f)]
        for f in ins:
            d = getattr(f, fld)
            if worst[key] is None or d < worst[key]["dist_mm"]:
                worst[key] = entry(key, d, f, f.trigger_deg)
        beyond = sorted((f for f in cand if not inside(f)), key=lambda f: f.trigger_deg or 0.0)
        if edge is not None and ins and beyond:
            f0, f1 = max(ins, key=lambda f: f.trigger_deg or 0.0), beyond[0]
            t0, t1 = f0.trigger_deg or 0.0, f1.trigger_deg or 0.0
            if t0 < edge - 1e-9 and t1 > t0:
                w = (edge - t0) / (t1 - t0)
                v = getattr(f0, fld) + w * (getattr(f1, fld) - getattr(f0, fld))
                if v < worst[key]["dist_mm"]:
                    worst[key] = entry(key, v, f0, round(edge, 4))
    return worst


def _true_corner_latch(frames: list[LatchFrame]) -> dict[str, float]:
    """R1 / R3 at the latched pose on the true features: the trigger-pull frame at 0 deg."""
    f0 = next((f for f in frames if f.phase == "trigger_pull" and abs(f.trigger_deg or 0.0) < 1e-9), None)
    if f0 is None:
        return {}
    return {k: getattr(f0, f"corner_true_{k}_mm") for k in ("ns", "st") if getattr(f0, f"corner_true_{k}_mm") is not None}


def _corner_measure(frames: list[LatchFrame], geom: dict[str, Any], break_deg: float | None,
                    held_fraction: float | None, vert: dict[str, Any] | None = None) -> dict[str, Any]:
    """The corner measure latch_corner_contact reads: per contact, the true-feature distance where the frames carry
    it, else the vertex measure (each entry says which, 'measure'). The vertex measure (the expensive part: corner
    search on the CORNER_EXPORT_K outlines at every frame) is computed only if a contact lacks the true distance,
    or taken from `vert` when the caller has it for the same frames, break and window."""
    true = _worst_true_corner(frames, break_deg, held_fraction)
    if vert is None and any(true[k] is None for k in ("ns", "st")):
        vert = _worst_corner_contact(frames, geom, break_deg, held_fraction)
    out: dict[str, Any] = {}
    for key in ("ns", "st"):
        if true[key] is not None:
            out[key] = true[key]
        elif vert is not None and vert[key] is not None:
            out[key] = {**vert[key], "measure": "vertex"}
        else:
            out[key] = None
    return out


# R6 (rule decision D11, delegated by Gabriel 2026-11-30; one-sided since Gabriel 12-14, run2/DESIGN_LOCK.md section 3,
# TRIG-HOLD): hold angle at latch at most R6_HOLD_MAX_DEG (the old -5 deg end is dropped: a firmer hold is preferred,
# bounded by the pull cap and the creep window instead), and never self-opening (> 0) at any held trigger position.
R6_HOLD_MAX_DEG = -2.0


def _hold_angle_check(sim_name: str, out: LatchContactOutput) -> CheckResult:
    latch = out.trigger_neutral_angle_deg
    brk = out.sear_break_deg or 0.0
    all_held = [s for s in out.trigger_curve if s.sear_held and s.neutral_deg is not None]
    # same window as R4 (D10): beyond it the dowel rolls over the release edge and the normal swings by design
    held = [s.neutral_deg for s in all_held if s.trigger_deg <= R4_HELD_FRACTION * brk + 1e-9] if brk else [s.neutral_deg for s in all_held]
    worst = max(held) if held else latch
    roll = max((s.neutral_deg for s in all_held), default=latch)
    in_band = latch <= R6_HOLD_MAX_DEG
    status = "FAIL" if (worst > 0.0 or not out.captured) else ("PASS" if in_band else "WARN")
    return CheckResult(
        id="latch_hold_angle",
        sim=sim_name,
        name="Hold angle: <= -2 deg at latch, never self-opening while held (R6)",
        value=round(latch, 2),
        limit=f"<= {R6_HOLD_MAX_DEG} at latch; max held <= 0",
        unit="deg",
        margin=round(-worst, 2),
        status=status,
        validation_level="simulated",
        fix_id="#31",
        note=(f"latch {latch:+.2f} deg; least self-closing while held (<= {R4_HELD_FRACTION:.0%} of break) {worst:+.2f} deg over "
              f"{len(held)} positions; including the release-edge roll-over {roll:+.2f} deg (+ = self-opening)."),
    )


def _corner_check(sim_name: str, corner: dict[str, Any], corner_all: dict[str, Any] | None = None,
                  break_deg: float | None = None) -> CheckResult:
    items = [(k, v) for k, v in corner.items() if v is not None]
    if not items:
        return CheckResult(
            id="latch_corner_contact", sim=sim_name, name="Contact distance to nearest convex corner",
            value="no contact", limit=min(CORNER_CONTACT_MIN_MM.values()), unit="mm", status="WARN",
            note="No nut-sear / sear-trigger contact found in latched or held frames.",
        )
    # Worst = smallest margin to its own threshold (R1 nut-sear 1.0 mm, R4 sear-trigger 0.3 mm)
    key, w = min(items, key=lambda kv: kv[1]["dist_mm"] - CORNER_CONTACT_MIN_MM[kv[0]])
    lim = CORNER_CONTACT_MIN_MM[key]
    parts = []
    for k, v in items:
        lbl = "nut-sear" if k == "ns" else "sear-trigger"
        how = (f"along the {v['body']} flat to the edge-break tangent point (true features, {v.get('at')})"
               if v.get("measure") == "true_feature" else f"to {v['body']} corner vertex")
        parts.append(
            f"{lbl}: {v['dist_mm']:.3f} mm (min {CORNER_CONTACT_MIN_MM[k]}) {how} at {v['phase']}"
            + (f" trig {v['trigger_deg']:.2f} deg" if v["trigger_deg"] is not None else "")
            + (f", contact B {tuple(v['contact_B'])}" if v.get("contact_B") is not None else "")
        )
    missing = [("nut-sear" if k == "ns" else "sear-trigger") for k, v in corner.items() if v is None]
    if missing:
        parts.append("no contact found: " + ", ".join(missing))
    status = "FAIL" if any(v["dist_mm"] < CORNER_CONTACT_MIN_MM[k] for k, v in items) else ("WARN" if missing else "PASS")
    return CheckResult(
        id="latch_corner_contact",
        sim=sim_name,
        name="Contact distance to nearest convex corner (nominal)",
        value=round(w["dist_mm"], 3),
        limit=lim,
        unit="mm",
        margin=round(w["dist_mm"] - lim, 3),
        status=status,
        validation_level="simulated",
        fix_id="#31",
        note=(
            "; ".join(parts)
            + ". Measure (TRIG-20, Gabriel's decision A): distance along the true flat to the tangent point where the"
            " edge break starts, where the spec carries the generator's features; else the nearest corner vertex,"
            f" corner = convex turn >= {CORNER_TURN_DEG:.0f} deg within {CORNER_WINDOW_MM} mm of boundary."
            f" Checked at latch and held trigger positions <= {R4_HELD_FRACTION:.0%} of the break"
            + (f" ({break_deg:.2f} deg)" if break_deg else "")
            + (f"; over the whole creep the minimum is ns {corner_all['ns']['dist_mm']:.3f} / st {corner_all['st']['dist_mm']:.3f} mm"
               " (release-edge roll-over)" if corner_all and corner_all.get('ns') and corner_all.get('st') else "")
            + ". Nominal only (R1 nut-sear 1.0 mm, R4 sear-trigger 0.3 mm); tolerance cases go through tools/latch_audit."
        ),
    )


# Convergence (R14): discrete outcomes must be identical; the half-step sear-break interval must nest
# inside the full-step one; continuous results must agree within these resolution tolerances.
# latch_nut_sear_stress default limit: a 7075-T6 nut (the value every preset ran with). A build with another nut
# passes its own (run(..., nut_sear_contact_limit=)), TWIN-1B.
NUT_SEAR_LIMIT_7075_MPA = 450.0
# Trigger pull (Gabriel 12-21, run2/lock/3_trigger.md; rows 1 and 2 of run2/lock/0_rules_and_sources.md): 10 N hard
# minimum (real limit), 15 N target, 45 N cap (guideline, brief R8). The minimum is judged at the lightest case of the
# bow as built, not at the run's own load: 331 N latched, mu 0.05, finger at r 38 mm, and the lightest end of the bought
# springs' accepted bands with an oiled roller (TRIG-REAL-LOAD's mu 0.05 column, docs/trig_real_load/real_load.py
# SPRINGS). A design whose own springs or roller friction already give a lighter pull keeps them.
TRIGGER_PULL_MIN_N = 10.0
TRIGGER_PULL_TARGET_N = 15.0
TRIGGER_PULL_CAP_N = 45.0
PULL_JUDGED_F_N = 331.0
# STRETCH-ON: the same lightest bow with strings that stretch, for a design that has them (limbs_strings.string_ea_draw_N):
# 331 x 379.8 / 389.7 (latched force at E 37 with and without, docs/handoffs/DRAW-STRETCH.md). Lighter pull: the stricter case
PULL_JUDGED_F_STRETCH_N = 322.6
PULL_JUDGED_MU = 0.05
PULL_JUDGED_R_MM = 38.0
PULL_JUDGED_MU_ST = 0.001
PULL_JUDGED_TRIGGER_SPRING_NMM = 134.4  # S1, soft end
PULL_JUDGED_SEAR_SPRING_NMM = 43.1      # P02, stiff end
CAD_BENCH_REST_DEG = -0.80  # rest-bush setting the CAD trigger is drawn at = twin trigger angle 0 (TRIG-INSERT section 4)

CONV_TOL = {
    "thLatched": 0.02,          # deg
    "N_ns": 0.01,               # relative
    "N_st": 0.01,               # relative
    "peak_trigger_pull": 0.01,  # relative
    "neutral_deg": 0.05,        # deg
    "maxInterf": 0.005,         # mm
    "minPush": 0.2,             # deg
    "corner_mm": 0.02,          # mm
}


def _convergence_report(a: dict, b: dict, ca: dict, cb: dict, travel_step: float, trig_step: float) -> dict[str, Any]:
    fails: list[str] = []
    rows: list[str] = []
    for k in ("captured", "released"):
        if a[k] != b[k]:
            fails.append(f"{k} {a[k]} vs {b[k]}")
    ba, bb = a["sear_break_deg"], b["sear_break_deg"]
    if (ba is None) != (bb is None):
        fails.append(f"sear_break {ba} vs {bb}")
    elif ba is not None:
        rows.append(f"break {ba:.3f}/{bb:.3f} deg")
        # half <= full plus one tick of the break bisection (_LatchSim.BREAK_LATTICE_DEG, the solver's own
        # resolution): Gabriel 12-20 ~14:55, "I don't understand, for me the goal is to get things realistically
        # done, don't get hung up on a decimal approximation, if tests become obsolete tweak them" (the root-table
        # fill moved the full-step break by one tick, 3.552734 -> 3.552490 deg; run2/lock/2_build.md)
        tick = _LatchSim.BREAK_LATTICE_DEG
        if not (ba - trig_step - 1e-9 < bb <= ba + tick + 1e-9):
            fails.append(f"sear_break {bb:.6f} deg (half step) not in ({ba - trig_step:.6f}, {ba + tick:.6f}] "
                         f"(full step + one bisection tick)")
    if (a["latchT"] is None) != (b["latchT"] is None):
        fails.append("latchT presence differs")
    elif a["latchT"] is not None and abs(a["latchT"] - b["latchT"]) > travel_step + 1e-9:
        fails.append(f"latchT {a['latchT']:.3f} vs {b['latchT']:.3f} mm")

    def cmp(name: str, va: float, vb: float, tol: float, rel: bool) -> None:
        d = abs(va - vb) / max(abs(va), 1e-9) if rel else abs(va - vb)
        rows.append(f"{name} {va:.4g}/{vb:.4g}")
        if d > tol:
            fails.append(f"{name} {va:.4g} vs {vb:.4g} ({'rel ' if rel else ''}d={d:.3g} > {tol})")

    cmp("thLatched", a["thLatched"], b["thLatched"], CONV_TOL["thLatched"], False)
    cmp("maxInterf", a["maxInterf"], b["maxInterf"], CONV_TOL["maxInterf"], False)
    cmp("minPush", a["minPush"], b["minPush"], CONV_TOL["minPush"], False)
    fa, fb = a["latched_fi"], b["latched_fi"]
    for k in ("N_ns", "N_st"):
        cmp(k, fa[k], fb[k], CONV_TOL[k], True)
    cmp("neutral_deg", fa["neutral_deg"], fb["neutral_deg"], CONV_TOL["neutral_deg"], False)
    cmp("peak_pull", a["peak_trigger_pull"], b["peak_trigger_pull"], CONV_TOL["peak_trigger_pull"], True)
    for k in ("ns", "st"):
        if (ca.get(k) is None) != (cb.get(k) is None):
            fails.append(f"corner {k} contact presence differs")
        elif ca.get(k) is not None:
            cmp(f"corner_{k}", ca[k]["dist_mm"], cb[k]["dist_mm"], CONV_TOL["corner_mm"], False)
    return {"fails": fails, "rows": rows, "travel_step": travel_step, "trig_step": trig_step}


def _convergence_check(sim_name: str, conv: dict[str, Any]) -> CheckResult:
    ok = not conv["fails"]
    return CheckResult(
        id="latch_convergence",
        sim=sim_name,
        name="Latch results at solver step vs half step (R14)",
        value="converged" if ok else f"{len(conv['fails'])} mismatch(es)",
        limit="converged",
        status="PASS" if ok else "FAIL",
        validation_level="simulated",
        fix_id="#31",
        note=(
            f"steps {conv['travel_step']} mm / {conv['trig_step']} deg vs half. "
            + ("Mismatch: " + "; ".join(conv["fails"]) + ". " if not ok else "")
            + "Full/half: " + ", ".join(conv["rows"])
        ),
    )


def _judged_pull_spec(lt: LatchSpec) -> LatchSpec:
    """The design's latch at the pull minimum's judged case (friction, springs, finger radius); geometry unchanged."""
    return lt.model_copy(update={
        "mu": PULL_JUDGED_MU,
        "mu_st": None if lt.mu_st is None else min(float(lt.mu_st), PULL_JUDGED_MU_ST),
        "trigger_spring_torque_Nmm": min(float(lt.trigger_spring_torque_Nmm), PULL_JUDGED_TRIGGER_SPRING_NMM),
        "sear_spring_torque_Nmm": max(float(lt.sear_spring_torque_Nmm), PULL_JUDGED_SEAR_SPRING_NMM),
        "trigger_finger_radius_mm": PULL_JUDGED_R_MM,
    })


def pull_judged_force(design: DesignSpec) -> float:
    """The lightest latched force of the bow as built, on the strings the design is solved with (N)."""
    return PULL_JUDGED_F_N if design.limbs_strings.string_ea_draw_N is None else PULL_JUDGED_F_STRETCH_N


def _rest_text(lt: LatchSpec) -> str:
    """The trigger rest setting the pull is judged at, named (Gabriel 12-21)."""
    if lt.profile_spec_file and _spec_geometry(lt.profile_spec_file)[0].get("cad_contact"):
        return f"bench rest {CAD_BENCH_REST_DEG:.2f} deg (the CAD trigger as drawn, twin angle 0)"
    return "rest as this preset's trigger outline is drawn (twin angle 0; no bench setting)"


def _pull_min_status(pull_N: float) -> str:
    """FAIL under the 10 N minimum, WARN up to the 15 N target, PASS from it."""
    return "FAIL" if pull_N < TRIGGER_PULL_MIN_N else ("WARN" if pull_N < TRIGGER_PULL_TARGET_N else "PASS")


def _pull_min_check(sim_name: str, lt: LatchSpec, judged: tuple[float | None, float] | None,
                    f_N: float = PULL_JUDGED_F_N) -> CheckResult:
    """latch_trigger_pull_min: lt = the judged latch spec (_judged_pull_spec), judged = pull_from_latched there at f_N."""
    pull = float(judged[1]) if judged is not None else 0.0
    return CheckResult(
        id="latch_trigger_pull_min",
        sim=sim_name,
        name="Lightest trigger pull (10 N minimum, 15 N target)",
        value=round(pull, 1),
        limit=TRIGGER_PULL_MIN_N,
        unit="N",
        margin=round(pull - TRIGGER_PULL_MIN_N, 1),
        status=_pull_min_status(pull),
        validation_level="simulated",
        fix_id="#31",
        note=(("" if judged is not None else "The trigger never latched: no pull to judge. ")
              + f"FAIL under {TRIGGER_PULL_MIN_N:.0f} N, WARN under the {TRIGGER_PULL_TARGET_N:.0f} N target (Gabriel 12-21). "
              f"Judged at the bow's lightest latched force {f_N:.0f} N{'' if f_N == PULL_JUDGED_F_N else ' (331 N before string stretch)'}, nut-sear mu {lt.mu}, finger at r "
              f"{lt.trigger_finger_radius_mm:.0f} mm, {_rest_text(lt)}; springs at their lightest-pull ends (assumed): trigger "
              f"{lt.trigger_spring_torque_Nmm:g} / sear {lt.sear_spring_torque_Nmm:g} N.mm, sear-trigger mu {_mu_st(lt.mu, lt):g}. "
              f"This run's own load is in latch_trigger_pull."),
    )


class LatchContactSim(SimModule):
    name = "latch_contact"
    label = "Nut Latch & Closer Bushing (XZ)"
    plane = "XZ"
    # TWIN-1B 2.3.0: optional run(..., nut_sear_contact_limit=) for latch_nut_sear_stress; default 450 MPa unchanged.
    # PULL-CHECK-ALIGN 2.7.0: new row latch_trigger_pull_min (10 N minimum / 15 N target at 331 N, mu 0.05, r 38 mm);
    # latch_trigger_pull keeps this run's pull against the 45 N cap only. Outputs unchanged.
    # CLOSER-IN-SIM 2.8.0: the closer as drawn and the midarm as the nut's stop, from the latch spec's cad_contact; specs
    # without them unchanged.
    # STRETCH-ON 2.9.0: latch_trigger_pull_min judged at 322.6 N where the strings stretch (331 N unchanged elsewhere).
    version = "2.9.0"  # 2.6.0 TRIG-HOLD: R6 one-sided (hold <= -2 deg at latch, Gabriel 12-14), check row only; outputs unchanged. 2.5.0 STR-HAND: attach_handover (per-frame contact set and support forces from px2_twin.core.string_handover); default run unchanged. 2.4.0 STR-SEAT: optional f_string_N (the nut-held force at the latched x from a build); default unchanged. 2.3.0
    requires = ["draw_force", "stow_kinematics"]
    design_sections = ("carriage", "plates_sliders", "lever", "latch", "limits", "solver")
    OutputModel = LatchContactOutput

    def design_cache_slice(self, design_dict: dict) -> dict:
        sv = design_dict.get("solver", {})
        ps = design_dict.get("plates_sliders", {})
        return {
            "carriage": design_dict["carriage"],
            "plates_sliders": {
                "t_mid_mm": ps.get("t_mid_mm", 4.0),
                "mid_outer_y_mm": ps.get("mid_outer_y_mm", 7.5),
            },
            "latch": design_dict["latch"],
            # the midarm that stops the nut (CLOSER-IN-SIM)
            "lever": {k: (design_dict.get("lever") or {}).get(k) for k in ("pivot_B", "crank_radius_mm", "midarm_length_mm")},
            # Content hash, not just the file name: editing a spec must invalidate the cache.
            "profile_spec_sha256": profile_spec_sha256(design_dict["latch"].get("profile_spec_file")),
            "string_ea_draw_N": design_dict.get("limbs_strings", {}).get("string_ea_draw_N"),  # the pull minimum's judged force
            "export_facet_k": EXPORT_FACET_K,
            "corner_export_k": CORNER_EXPORT_K,
            "limits": design_dict["limits"],
            "solver": {
                "latch_travel_step_mm": sv.get("latch_travel_step_mm", 0.05),
                "latch_frame_spacing_mm": sv.get("latch_frame_spacing_mm", 0.5),
                "latch_trigger_step_deg": sv.get("latch_trigger_step_deg", 0.25),
                "latch_convergence_check": sv.get("latch_convergence_check", True),
            },
        }

    def run(
        self,
        design: DesignSpec,
        cad: CadSnapshot,
        upstream: dict,
        nut_sear_contact_limit: dict | None = None,
        f_string_N: float | None = None,
    ) -> tuple[LatchContactOutput, list[CheckResult]]:
        """f_string_N (STR-SEAT): the string force the nut holds, from a build that solves it on the nut seat at the
        latched x (px2_twin.core.string_seat). None = draw_force points[-1].hook_N, the full-draw force on the
        `points` holder (default, unchanged). nut_sear_contact_limit (TWIN-1B): {"value": MPa, "basis": text} for the latch_nut_sear_stress row, from a
        build whose nut is not 7075 (the one-piece hardened steel nut: R9a 3000 MPa, TRIG-NUT). None = 450 MPa, the
        7075 nut's value (default, unchanged)."""
        df: DrawForceOutput = upstream["draw_force"]
        _stow: StowKinematicsOutput = upstream["stow_kinematics"]
        ns_lim = NUT_SEAR_LIMIT_7075_MPA if nut_sear_contact_limit is None else float(nut_sear_contact_limit["value"])
        ns_basis = (None if nut_sear_contact_limit is None else str(nut_sear_contact_limit.get("basis", "")))
        f_string = float(df.points[-1].hook_N) if df.points else float(df.peak_hook_N)
        if f_string_N is not None:
            f_string = float(f_string_N)

        cfg = _build_latch_cfg(design, cad)
        sim = _LatchSim(cfg)
        travel_step = float(design.solver.latch_travel_step_mm)
        trig_step = float(design.solver.latch_trigger_step_deg)
        res, frames, trigger_curve = sim.auto_test(
            travel_step=travel_step,
            f_string=f_string,
            lt_spec=design.latch,
            trigger_step_deg=trig_step,
        )

        if design.latch.nut_thickness_mm is not None:
            w_nut = float(design.latch.nut_thickness_mm)
        else:
            # Legacy: narrowed nut width fits inside the 2*(mid_outer - t_mid) gap with 0.5 mm clearance
            w_nut = max(2.0, 2.0 * (design.plates_sliders.mid_outer_y_mm - design.plates_sliders.t_mid_mm) - 0.5)
        lfi = res["latched_fi"]
        n_ns = float(lfi["N_ns"])
        n_st = float(lfi["N_st"])
        line_load = n_ns / w_nut
        # Hertzian line contact (nut 7075-T6 vs steel sear, nu=0.33/0.30)
        e_nut = design.latch.nut_material_E_MPa
        e_sear = 210000.0
        e_star = 1.0 / ((1.0 - 0.33**2) / e_nut + (1.0 - 0.30**2) / e_sear)
        r_c = max(0.1, design.latch.nut_sear_contact_radius_mm)
        hertz_mpa = math.sqrt(max(0.0, line_load * e_star / (math.pi * r_c)))

        sear_pivot_b, trig_pivot_b, nut_poly_rel_b, sear_poly_rel_b, trig_poly_rel_b = _resolve_latch_geometry(design, cad)
        geom = {
            "nut_pivot_B": design.latch.nut_pivot_B, "nut_poly": nut_poly_rel_b,
            "sear_pivot_B": sear_pivot_b, "sear_poly": sear_poly_rel_b,
            "trigger_pivot_B": trig_pivot_b, "trigger_poly": trig_poly_rel_b,
            "sear_vs_nut": _resolve_sear_vs_nut(design),
        }
        # TRIG-11: the corner measure reads vertices, so it is read on the converged export (CORNER_EXPORT_K).
        geom, corner_export = _corner_geometry(design, geom)
        # TRIG-20: the check reads _corner_measure (true features where the spec has them, else vertices); the
        # vertex measure is still computed and reported (corner_vertex_*).
        corner_v = _worst_corner_contact(frames, geom, res["sear_break_deg"], R4_HELD_FRACTION)
        corner = _corner_measure(frames, geom, res["sear_break_deg"], R4_HELD_FRACTION, vert=corner_v)
        corner_all = _corner_measure(frames, geom, None, None)
        latched_fr = [f for f in frames if f.phase == "pull_away" and f.contact_ns_B is not None]
        corner_latch_v = contact_corner_distances(latched_fr[-1], geom) if latched_fr else {}
        corner_latch_t = _true_corner_latch(frames)
        v_r1 = min(corner_latch_v["ns"].values()) if corner_latch_v.get("ns") else None
        v_r3 = (corner_latch_v.get("st") or {}).get("trigger")
        is_true = lambda key: (corner.get(key) or {}).get("measure") == "true_feature"
        corner_latch = {"R1": corner_latch_t.get("ns") if is_true("ns") else v_r1,
                        "R3": corner_latch_t.get("st") if is_true("st") else v_r3}

        conv = None
        if design.solver.latch_convergence_check:
            sim_h = _LatchSim(_build_latch_cfg(design, cad))
            res_h, frames_h, _ = sim_h.auto_test(
                travel_step=travel_step / 2.0,
                f_string=f_string,
                lt_spec=design.latch,
                trigger_step_deg=trig_step / 2.0,
            )
            conv = _convergence_report(res, res_h, corner,
                                       _corner_measure(frames_h, geom, res_h["sear_break_deg"], R4_HELD_FRACTION),
                                       travel_step, trig_step)

        out = LatchContactOutput(
            captured=bool(res["captured"]),
            released=res["released"],
            ok=bool(res["ok"]),
            th_rear_deg=float(res["thRear"]),
            th_latched_deg=float(res["thLatched"]),
            latch_t_mm=float(res["latchT"]) if res["latchT"] is not None else None,
            overtravel_mm=float(res["overtravel"]) if res["overtravel"] is not None else None,
            max_interf_mm=float(res["maxInterf"]),
            interf_at_mm=float(res["interfAt"]) if res["interfAt"] is not None else None,
            interf_what=str(res["interfWhat"]),
            min_pin_gap_mm=float(res["minPinGap"]),
            min_pin_gap_at_mm=float(res["minPinGapAt"]) if res["minPinGapAt"] is not None else None,
            min_midarm_gap_mm=float(res["minMidarmGap"]) if sim.midarm is not None else None,
            min_midarm_gap_at_mm=float(res["minMidarmGapAt"]) if sim.midarm is not None else None,
            max_string_lift_mm=float(res["maxLift"]),
            min_push_deg=float(res["minPush"]),
            min_push_at_mm=float(res["minPushAt"]) if res["minPushAt"] is not None else None,
            min_push_limit_deg=float(sim.minPush),
            F_string_N=round(f_string, 1),
            nut_width_mm=round(w_nut, 2),
            latched_N_ns_N=round(n_ns, 1),
            latched_N_st_N=round(n_st, 1),
            nut_sear_line_load_Nmm=round(line_load, 1),
            nut_sear_hertz_MPa=round(hertz_mpa, 1),
            trigger_neutral_angle_deg=round(float(lfi["neutral_deg"]), 2),
            mu_min_self_hold=round(float(lfi["mu_min"]), 4),
            peak_trigger_pull_N=round(float(res["peak_trigger_pull"]), 2),
            peak_pull_models_N={k: round(float(v), 3) for k, v in res["peak_models"].items()},
            latched_pull_models={k: {q: round(float(w), 3) for q, w in v.items()} for k, v in res["latched_models"].items()},
            pull_model_governing=(max((k for k in lfi.get("governing_keys", res["peak_models"]) if k in res["peak_models"]),
                                      key=res["peak_models"].get, default=None) if res["peak_models"] else "legacy"),
            string_seat_is_cad=(bool(lfi["envelope"]["seat_is_cad"]) if "envelope" in lfi else None),
            latched_force_envelope=({k: (round(float(v), 1) if isinstance(v, float) else v)
                                     for k, v in lfi["envelope"].items()} if "envelope" in lfi else {}),
            string_arm_mm=({"flat": round(lfi["string"]["tau_flat"] / max(f_string, 1e-9), 4),
                            "contact": (round(lfi["string"]["arm_contact"], 4) if lfi["string"].get("arm_contact") is not None else None),
                            "cad_seat": round(lfi["string"].get("arm_cad_seat", CAD_STRING_SEAT_ARM_MM), 4)}
                           if "string" in lfi else {}),
            sear_break_deg=res["sear_break_deg"],
            st_contact_model=("polygon" if not res["st_exact_poses"] else ("exact" if not res["st_fallback_poses"] else "mixed")),
            st_exact_poses=int(res["st_exact_poses"]),
            st_fallback_poses=int(res["st_fallback_poses"]),
            ns_contact_model=("polygon" if not res["ns_exact_poses"] else ("exact" if not res["ns_fallback_poses"] else "mixed")),
            ns_exact_poses=int(res["ns_exact_poses"]),
            ns_fallback_poses=int(res["ns_fallback_poses"]),
            **_export_info(design),
            corner_export_facet_k=float(corner_export["facet_k"]),
            corner_export_source=str(corner_export["source"]),
            corner_R1_latch_mm=corner_latch["R1"],
            corner_R3_latch_mm=corner_latch["R3"],
            corner_R4_mm=(corner["st"]["dist_mm"] if corner.get("st") else None),
            corner_R1_window_mm=(corner["ns"]["dist_mm"] if corner.get("ns") else None),
            corner_measure_R1=((corner.get("ns") or {}).get("measure")),
            corner_measure_R3_R4=((corner.get("st") or {}).get("measure")),
            corner_vertex_R1_latch_mm=v_r1,
            corner_vertex_R3_latch_mm=v_r3,
            corner_vertex_R4_mm=(corner_v["st"]["dist_mm"] if corner_v.get("st") else None),
            corner_vertex_R1_window_mm=(corner_v["ns"]["dist_mm"] if corner_v.get("ns") else None),
            corner_vertex_R1_body=(corner_v["ns"]["body"] if corner_v.get("ns") else None),
            corner_vertex_R4_body=(corner_v["st"]["body"] if corner_v.get("st") else None),
            nut_pivot_B=design.latch.nut_pivot_B,
            sear_pivot_B=sear_pivot_b,
            trigger_pivot_B=trig_pivot_b,
            nut_poly_rel_B=nut_poly_rel_b,
            sear_poly_rel_B=sear_poly_rel_b,
            trigger_poly_rel_B=trig_poly_rel_b,
            sear_vs_nut_rings_rel_B=geom["sear_vs_nut"],
            slider_poly_C=cad.latch.slider_poly_C,
            trigger_curve=trigger_curve,
            events=[LatchEvent(t_mm=round(e["t"], 3), msg=e["msg"]) for e in sim.events],
            frames=frames,
        )

        lim = design.limits
        nut_z = design.latch.nut_pivot_B[1]
        cad_nut_z = cad.latch.nut_pivot_cad_B[1]
        f_trig = out.peak_trigger_pull_N
        # the run's own load against the cap (guideline); the minimum has its own row at its own load case
        trig_status = ("PASS" if 0.0 < f_trig <= TRIGGER_PULL_CAP_N
                       else ("FAIL" if f_trig > 70.0 or f_trig <= 0.0 else "WARN"))
        judged_lt = _judged_pull_spec(design.latch)
        judged_f = pull_judged_force(design)
        judged_pull = sim.pull_from_latched(judged_f, judged_lt, trig_step)
        stress_status = "PASS" if hertz_mpa <= ns_lim else "WARN"
        self_hold_status = (
            "FAIL"
            if out.mu_min_self_hold >= _mu_st(design.latch.mu, design.latch)
            else ("WARN" if out.trigger_neutral_angle_deg > 0.0 else "PASS")
        )
        checks = [
            CheckResult(
                id="latch_capture",
                sim=self.name,
                name="String captured & held by nut/sear",
                value=res["captured"],
                limit=True,
                status="PASS" if res["captured"] else "FAIL",
                validation_level="simulated",
                fix_id="#37",
                note=f"Captured at t={res['latchT']:.2f} mm" if res["latchT"] is not None else "Did not latch.",
            ),
            CheckResult(
                id="latch_release",
                sim=self.name,
                name="String released on trigger pull",
                value=bool(res["released"]),
                limit=True,
                status="PASS" if res["released"] else "FAIL",
                validation_level="simulated",
                fix_id="#37",
                note=f"Sear break at {out.sear_break_deg:.2f} deg" if out.sear_break_deg is not None else "",
            ),
            CheckResult(
                id="latch_interference",
                sim=self.name,
                name="Max polygon overlap during latch cycle",
                value=round(res["maxInterf"], 3),
                limit=lim.latch_max_interf_mm,
                unit="mm",
                margin=round(lim.latch_max_interf_mm - res["maxInterf"], 3),
                status="PASS" if res["maxInterf"] < lim.latch_max_interf_mm else "FAIL",
                validation_level="simulated",
                fix_id="#37",
                note=res["interfWhat"],
            ),
            CheckResult(
                id="latch_push_angle",
                sim=self.name,
                name="Min push angle above wedging limit",
                value=round(res["minPush"], 1),
                limit=round(sim.minPush, 1),
                unit="deg",
                margin=round(res["minPush"] - sim.minPush, 1),
                status="PASS" if res["minPush"] > sim.minPush else "FAIL",
                validation_level="simulated",
                fix_id="#40",
            ),
            CheckResult(
                id="latch_nut_sear_stress",
                sim=self.name,
                name="Nut/sear Hertzian contact stress",
                value=round(hertz_mpa, 1),
                limit=ns_lim,
                unit="MPa",
                margin=round(ns_lim - hertz_mpa, 1),
                status=stress_status,
                validation_level="assumed",
                fix_id="#31",
                note=(
                    f"Hand formula, ASSUMED crown r={r_c} mm: N_ns={n_ns:.0f} N on w_nut={w_nut:.1f} mm "
                    f"({line_load:.0f} N/mm). Meaningless if the contact sits on a corner (see latch_corner_contact)."
                    + (f" Limit {ns_lim:g} MPa from the build: {ns_basis} (the 7075 nut's {NUT_SEAR_LIMIT_7075_MPA:g} "
                       f"MPa stays the default)." if ns_basis is not None else "")
                ),
            ),
            CheckResult(
                id="latch_trigger_pull",
                sim=self.name,
                name="Peak trigger pull force",
                value=round(f_trig, 1),
                limit=TRIGGER_PULL_CAP_N,
                unit="N",
                margin=round(TRIGGER_PULL_CAP_N - f_trig, 1),
                status=trig_status,
                validation_level="simulated",
                fix_id="#31",
                note=(f"Cap {TRIGGER_PULL_CAP_N:.0f} N (guideline: WARN above, FAIL above 70 N); the 10 N minimum is judged at its own "
                      f"load in latch_trigger_pull_min. String force held by the nut {f_string:.0f} N (this run's). "
                      f"N_st={n_st:.0f} N (envelope), mu={design.latch.mu}, r_finger={design.latch.trigger_finger_radius_mm} mm, "
                      f"springs trigger {design.latch.trigger_spring_torque_Nmm} / sear {design.latch.sear_spring_torque_Nmm} N.mm. "
                      f"Pull model {out.pull_model_governing} (TRIG-12: the largest pull of every model while the "
                      f"simulated string seat is not the CAD's: contact arm {out.string_arm_mm.get('contact')} vs CAD "
                      f"{out.string_arm_mm.get('cad_seat')} +- {SEAT_MATCH_TOL_MM} mm and string off the floor, TRIG-14; seat is CAD: "
                      f"{out.string_seat_is_cad}; peaks "
                      + ", ".join(f"{k} {v:.1f}" for k, v in out.peak_pull_models_N.items()) + " N)."),
            ),
            _pull_min_check(self.name, judged_lt, judged_pull, judged_f),
            CheckResult(
                id="latch_self_hold",
                sim=self.name,
                name="Min friction to hold trigger without spring",
                value=round(out.mu_min_self_hold, 3),
                limit=_mu_st(design.latch.mu, design.latch),
                margin=round(_mu_st(design.latch.mu, design.latch) - out.mu_min_self_hold, 3),
                status=self_hold_status,
                validation_level="simulated",
                fix_id="#31",
                note=f"Trigger neutral angle {out.trigger_neutral_angle_deg:+.2f} deg (+ = self-opening tendency).",
            ),
            CheckResult(
                id="latch_nut_pivot_discrepancy",
                sim=self.name,
                name="Nut pivot z vs CAD NutV2 (16 vs 17 mm)",
                value=round(nut_z, 2),
                limit=cad_nut_z,
                unit="mm",
                margin=round(abs(nut_z - cad_nut_z), 2),
                status="PASS" if abs(nut_z - cad_nut_z) < 0.05 else "WARN",
                validation_level="simulated",
                fix_id="#40",
                note="CAD NutV2 pivot is z=16.00; STEP-derived bench used z=17.00. Verify in CAD.",
            ),
            _corner_check(self.name, corner, corner_all, res["sear_break_deg"]),
            _hold_angle_check(self.name, out),
            *([_convergence_check(self.name, conv)] if conv is not None else []),
            CheckResult(
                id="latch_physical_validation",
                sim=self.name,
                name="Physical rear-end latch test",
                value="pending",
                limit="tested",
                status="WARN",
                validation_level="simulated",
                fix_id="#42",
                note="Simulator uses wedging rule only (no sliding friction or bushing deflection).",
            ),
        ]
        return out, checks


SIM = LatchContactSim()


def nut_over_deg(out: LatchContactOutput) -> float:
    """STR-HAND: how far this sim's nut stands over-closed when the cord comes forward onto it (its largest nut angle
    in the pull-away minus its latched angle, the last pull-away frame's)."""
    pa = [f for f in out.frames if f.phase == "pull_away"]
    if not pa:
        return 0.0
    return max(0.0, max(f.nut_deg for f in pa) - pa[-1].nut_deg)


def attach_handover(out: LatchContactOutput, table: dict, hx: float) -> LatchContactOutput:
    """STR-HAND: put the hand-over model's contact set, tension, support forces and nut torque on every frame (the one
    model: px2_twin.core.string_handover; no second copy here). approach / rear_stop: the carriage holds the string
    (the table's forces start at the rear stop; the approach's are draw_force's hook draw). pull_away: the table at
    the frame's carriage centre-run x (rear pin + hx). trigger_pull: latched on the nut until the fire; fire: free."""
    from px2_twin.core import string_handover as SH

    last = table["poses"][-1]
    for f in out.frames:
        xc = float(f.rear_pin_B[0]) + float(hx)
        if f.phase == "approach":
            f.handover_phase, f.contact_set = "carriage", ["carriage"]
            continue
        if f.phase in ("rear_stop", "pull_away"):
            r = SH.at(table, xc)
        elif f.phase == "trigger_pull":
            r = last
        else:
            f.handover_phase, f.contact_set = "free", []
            continue
        f.handover_phase, f.contact_set = r["phase"], list(r["contact_set"])
        f.string_Tp_N = round(float(r["Tp_N"]), 4)
        f.F_carriage_string_N = round(float(r["F_carriage_N"]), 4)
        f.F_nut_string_N = round(float(r["F_nut_N"]), 4)
        f.nut_string_torque_Nmm = round(float(r["nut_torque_Nmm"]), 3)
    out.handover = table
    return out

