"""CAD snapshot ingestion, conversion to Body frame B, and snapshot diffing."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from px2_twin.core.frames import (
    DEFAULT_NUT_ORIGIN_B,
    latch_local_to_c,
    n_pts_to_b,
    n_to_b,
)
from px2_twin.core.paths import HANDOFF_DIR, SNAPSHOTS_DIR
from px2_twin.core.schema import (
    ArcSeg,
    CadPoseRef,
    CadSnapshot,
    CamGeometry,
    LatchCadGeometry,
    LimbCadGeometry,
    LineSeg,
)


def _n_rel_poly_to_b_rel(poly_n_rel: list[list[float]]) -> list[list[float]]:
    """Convert polygon vertices relative to a pivot in N (x rearward, y up) to B (x forward, z up)."""
    return [[-float(pt[0]), float(pt[1])] for pt in poly_n_rel]


def _arc_poly(cx: float, cy: float, r: float, a0: float, a1: float, step: float) -> list[list[float]]:
    n = max(1, int(math.ceil(abs(a1 - a0) / step)))
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        out.append([round(cx + r * math.cos(a), 3), round(cy + r * math.sin(a), 3)])
    return out


def _path_dir_2d(pts: list[list[float]], pt: tuple[float, float]) -> tuple[float, float]:
    best = 1e30
    d_out = (-1.0, 0.0)
    for i in range(1, len(pts)):
        ax, ay = pts[i - 1]
        ex, ey = pts[i][0] - ax, pts[i][1] - ay
        l2 = ex * ex + ey * ey
        if l2 <= 0.0:
            continue
        t = max(0.0, min(1.0, ((pt[0] - ax) * ex + (pt[1] - ay) * ey) / l2))
        d = math.hypot(pt[0] - ax - t * ex, pt[1] - ay - t * ey)
        if d < best:
            best = d
            l = math.sqrt(l2)
            d_out = (ex / l, ey / l)
    return d_out


def _solve_step_baseline_pose_n(pin_lower: list[float], pin_upper_local: list[float]) -> tuple[float, float, float, list[list[float]], list[list[float]]]:
    """Reproduce Kin(baseline).pose(0) in N frame for extracting bushUpper/bushLower local coords."""
    up = _arc_poly(-10.1, -14.1, 14.1, 79.08, 90.0, 2.0) + [[-156.1, 0.0]] + _arc_poly(-156.1, -11.0, 11.0, 95.0, 161.0, 6.0)
    lo = [[-1.866, -11.0], [-155.745, -11.0]]
    up_arr = np.asarray(up, dtype=float)
    diffs = np.diff(up_arr, axis=0)
    cum = np.concatenate([[0.0], np.cumsum(np.hypot(diffs[:, 0], diffs[:, 1]))])
    L = math.hypot(pin_upper_local[0], pin_upper_local[1])
    a0 = math.atan2(pin_upper_local[1], pin_upper_local[0])

    def path_at(s: float) -> np.ndarray:
        if s <= 0:
            return up_arr[0]
        if s >= cum[-1]:
            return up_arr[-1]
        i = int(np.searchsorted(cum, s, side="right"))
        f = (s - cum[i - 1]) / (cum[i] - cum[i - 1] or 1.0)
        return up_arr[i - 1] + f * (up_arr[i] - up_arr[i - 1])

    def lower_for(u: float) -> np.ndarray | None:
        U = path_at(u)
        dy = -11.0 - U[1]
        disc = L * L - dy * dy
        if disc < 0:
            return None
        sq = math.sqrt(disc)
        cands = []
        for x in (U[0] - sq, U[0] + sq):
            if -155.745 - 1e-6 <= x <= -1.866 + 1e-6 and (x - U[0]) > 0:
                cands.append(np.array([x, -11.0]))
        if not cands:
            return None
        return max(cands, key=lambda p: p[0])

    found = None
    for u in np.arange(0.0, cum[-1], 0.05):
        if lower_for(float(u)) is not None:
            found = float(u)
            break
    if found is None:
        return pin_lower[0], pin_lower[1], 0.0, up, lo
    if found > 0:
        a, b = found - 0.05, found
        for _ in range(24):
            m = 0.5 * (a + b)
            if lower_for(m) is not None:
                b = m
            else:
                a = m
        found = b
    U = path_at(found)
    Lw = lower_for(found)
    phi = math.atan2(U[1] - Lw[1], U[0] - Lw[0]) - a0
    return float(Lw[0]), float(Lw[1]), float(phi), up, lo


def build_baseline_snapshot(handoff_dir: Path | None = None) -> CadSnapshot:
    """Construct the 2026-11-29 baseline CadSnapshot from Handoff_2026-11-29/data/."""
    hdir = handoff_dir or HANDOFF_DIR
    data_dir = hdir / "data"

    plate_json = json.loads((data_dir / "plateslider_outline_carriage_frame.json").read_text(encoding="utf-8"))
    outer_pts = [r["pts"] for r in plate_json["plate"] if r["outer"]][0]
    hole_pts = [r["pts"] for r in plate_json["plate"] if not r["outer"]]

    latch_geom = json.loads((data_dir / "latch_geom_nut_frame.json").read_text(encoding="utf-8"))
    slider_preload = json.loads((data_dir / "slider_geometry_preload_world.json").read_text(encoding="utf-8"))

    # Transform latch geometries into canonical Body/Carriage coordinates
    px, py, phi, up_track_n, lo_track_n = _solve_step_baseline_pose_n(
        latch_geom["pinLower"], latch_geom["pinUpperLocal"]
    )
    c_phi, s_phi = math.cos(phi), math.sin(phi)
    ux_l, uy_l = latch_geom["pinUpperLocal"]
    up_n_x = px + ux_l * c_phi - uy_l * s_phi
    up_n_y = py + ux_l * s_phi + uy_l * c_phi

    # bushUpper relative to old upper pin in C frame (x forward, z up):
    bush_upper_plate_c: list[list[float]] = []
    for pt in latch_geom["bushUpper"]:
        dx = pt[0] - up_n_x
        dy = pt[1] - up_n_y
        lx = dx * c_phi + dy * s_phi
        ly = -dx * s_phi + dy * c_phi
        bush_upper_plate_c.append([round(-lx, 4), round(ly, 4)])

    # bushUpper in upper-track frame (N, matching defaults.js bushFrame(..., {pin:1, follow:'track'}))
    du = _path_dir_2d(up_track_n, (up_n_x, up_n_y))
    au = math.atan2(du[1], du[0])
    cu, su = math.cos(-au), math.sin(-au)
    bush_upper_track_n = [
        [round((pt[0] - up_n_x) * cu - (pt[1] - up_n_y) * su, 3), round((pt[0] - up_n_x) * su + (pt[1] - up_n_y) * cu, 3)]
        for pt in latch_geom["bushUpper"]
    ]

    # bushLower in lower-track frame (N, matching defaults.js bushFrame(..., {pin:0, follow:'track'}))
    dl = _path_dir_2d(lo_track_n, (px, py))
    al = math.atan2(dl[1], dl[0])
    cl, sl = math.cos(-al), math.sin(-al)
    bush_lower_track_n = [
        [round((pt[0] - px) * cl - (pt[1] - py) * sl, 3), round((pt[0] - px) * sl + (pt[1] - py) * cl, 3)]
        for pt in latch_geom["bushLower"]
    ]

    plx, ply = latch_geom["pinLower"]
    bush_lower_track_c: list[list[float]] = []
    for pt in latch_geom["bushLower"]:
        bush_lower_track_c.append([round(-(pt[0] - plx), 4), round(pt[1] - ply, 4)])

    slider_poly_c = latch_local_to_c(latch_geom["slider"]).tolist()
    pin_upper_c = latch_local_to_c(latch_geom["pinUpperLocal"]).tolist()

    sear_pivot_b = n_to_b(*latch_geom["searPivot"], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    trigger_pivot_b = n_to_b(*latch_geom["triggerPivot"], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    step_pin_lower_b = n_to_b(*latch_geom["pinLower"], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    step_string_b = n_to_b(*latch_geom["string"], nut_origin_b=DEFAULT_NUT_ORIGIN_B)

    cam = CamGeometry(
        primary_fixed_cam=(0.439, -32.507),
        primary_arcs=[
            ArcSeg(center=(0.439, 0.493), radius=33.0, a0_deg=270.0, a1_deg=180.0),
            ArcSeg(center=(-26.561, 7.372), radius=6.0, a0_deg=180.0, a1_deg=61.9),
        ],
        primary_flat=LineSeg(p0=(-32.561, 0.493), p1=(-32.561, 7.372)),
        secondary_fixed_cam=(5.534, -14.684),
        secondary_arcs=[
            ArcSeg(center=(12.835, -11.415), radius=8.0, a0_deg=204.1, a1_deg=326.7),
            ArcSeg(center=(-3.877, -0.429), radius=28.0, a0_deg=-33.3, a1_deg=56.5),
        ],
    )

    limb = LimbCadGeometry()
    load_pose = CadPoseRef(
        axle_B=(-69.259, 47.317),
        phi_deg=math.degrees(math.atan2(0.984568, 0.175003)),
        pin_x_B=-182.143,
    )
    preload_pose = CadPoseRef(
        axle_B=(-73.498 + 5.24, 115.511),
        phi_deg=math.degrees(math.atan2(-0.742223, -0.670153)),
        pin_x_B=None,
    )

    latch_cad = LatchCadGeometry(
        nut_pivot_cad_B=(-185.99, 16.0),
        nut_pivot_sim_B=(-185.99, 17.0),
        sear_pivot_B=sear_pivot_b,
        trigger_pivot_B=trigger_pivot_b,
        nut_poly_rel=_n_rel_poly_to_b_rel(latch_geom["nut"]),
        sear_poly_rel=_n_rel_poly_to_b_rel(latch_geom["sear"]),
        trigger_poly_rel=_n_rel_poly_to_b_rel(latch_geom["trigger"]),
        slider_poly_C=[[round(float(x), 4), round(float(z), 4)] for x, z in slider_poly_c],
        bush_upper_plate_C=bush_upper_plate_c,
        bush_lower_track_C=bush_lower_track_c,
        bush_upper_track_N=bush_upper_track_n,
        bush_lower_track_N=bush_lower_track_n,
        step_pin_lower_B=step_pin_lower_b,
        step_pin_upper_C=(round(float(pin_upper_c[0]), 4), round(float(pin_upper_c[1]), 4)),
        step_string_B=step_string_b,
    )

    return CadSnapshot(
        version="2026-11-29_baseline",
        source_note="Extracted from PX2.SLDASM & Nut_Slider_study.step via Handoff_2026-11-29/data/",
        cam=cam,
        limb=limb,
        load_pose=load_pose,
        preload_pose=preload_pose,
        secondary_post_B=(-188.187, 27.677),
        hook_pin_y_B=5.352,
        hook_pin_r_mm=1.5,
        plate_outer_C=[[round(float(x), 4), round(float(z), 4)] for x, z in outer_pts],
        plate_holes_C=[[[round(float(x), 4), round(float(z), 4)] for x, z in h] for h in hole_pts],
        legacy_stations_Y=slider_preload["stations_Y"],
        latch=latch_cad,
    )


def load_snapshot(name_or_path: str | Path = "2026-11-29_baseline") -> CadSnapshot:
    p = Path(name_or_path)
    if not p.exists():
        cand = SNAPSHOTS_DIR / f"{name_or_path}.json"
        if not cand.exists():
            cand = SNAPSHOTS_DIR / str(name_or_path)
        p = cand
    return CadSnapshot.model_validate_json(p.read_text(encoding="utf-8"))


def _flatten(d: Any, prefix: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {}
    if isinstance(d, dict):
        for k, v in d.items():
            key = f"{prefix}.{k}" if prefix else str(k)
            out.update(_flatten(v, key))
    elif isinstance(d, list):
        if len(d) <= 6 and all(not isinstance(x, (dict, list)) for x in d):
            out[prefix] = d
        else:
            out[prefix] = f"<list len={len(d)}>"
    else:
        out[prefix] = d
    return out


def diff_snapshots(snap_a: CadSnapshot, snap_b: CadSnapshot) -> dict[str, tuple[Any, Any]]:
    """Return changed leaf fields between two CadSnapshots."""
    fa = _flatten(snap_a.model_dump())
    fb = _flatten(snap_b.model_dump())
    diffs: dict[str, tuple[Any, Any]] = {}
    for k in sorted(set(fa) | set(fb)):
        va = fa.get(k, "<missing>")
        vb = fb.get(k, "<missing>")
        if va != vb:
            diffs[k] = (va, vb)
    return diffs
