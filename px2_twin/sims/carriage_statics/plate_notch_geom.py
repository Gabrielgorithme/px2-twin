"""STR-16: PlateSliderV3 geometry for the notch FE, read from the CAD exports, carriage frame C (mm).

Sources (CAD geometry, read only):
- Outline and holes: `data/cad_exports/2026-12-01_CAD-09_raw/part2_PlateSliderV3.json`, the two planar faces of
  the part (normal along the part z = plate normal, area 352.347 mm^2 each) as tessellated by SolidWorks for CAD-09.
  Their union is the extruded body's section: it includes Boss-FrontPinArm, Cut-Extrude1/3, every fillet and the
  M3 tapped hole, which CAD-11's `hooks.hook_profile_C` (Sketch1 only) does not. Arcs are re-sampled exactly from
  the same export's cylindrical faces (centre and radius), so the notch is not the tessellation's chords.
- Part frame -> C: fitted on three CAD points that both exports give: the rear pin (C(0, 0)), the 3x7.5 dowel
  stubs (C(5.3225, 11.0)) and the channel's lower R1.5 arc centre (C(-2.6559, 18.6692)), all from the merged
  snapshot `data/cad_snapshots/2026-12-01_cam_grooves_hooks.json` (CAD-11). Residual is checked (< 1e-3 mm).
- Seats, the channel axis, SliderSpacer outline and screw: the same CAD-11 snapshot (merged).

Thickness coordinate s (mm): s = 0 at the inner face (|y_B| 8.1, against the SliderSpacer), s = 1.9 at the outer
face (|y_B| 10.0, where the cord turns forward round the sharp edge). Same for the +y plate (V3) and the -y plate
(V3_M, mirrored); only the screw hole differs (M3 tapped 2.5 in V3, 3.0 + countersink in V3_M).
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from shapely.geometry import MultiPoint, Point, Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[3]
CAD09_PART = ROOT / "data" / "cad_exports" / "2026-12-01_CAD-09_raw" / "part2_PlateSliderV3.json"
CAD11_SNAP = ROOT / "data" / "cad_snapshots" / "2026-12-01_cam_grooves_hooks.json"

T_PLATE = 1.9  # D1@Boss-Extrude1, CAD-11 hooks.plates thickness


def _snap() -> dict:
    return json.loads(CAD11_SNAP.read_text(encoding="utf-8"))


def _part() -> dict:
    return json.loads(CAD09_PART.read_text(encoding="utf-8"))


def _fit_part_to_C(src: np.ndarray, dst: np.ndarray):
    """Least-squares rigid map (rotation, possibly with reflection) + translation, src -> dst, 2D."""
    cs, cd = src.mean(0), dst.mean(0)
    H = (src - cs).T @ (dst - cd)
    U, _, Vt = np.linalg.svd(H)
    R = (U @ Vt).T
    t = cd - R @ cs
    res = np.abs((src @ R.T + t) - dst).max()
    return R, t, float(res)


@lru_cache(maxsize=1)
def plate_geometry() -> dict:
    """Section of PlateSliderV3 in C (x_C, z_C): shapely polygon with holes, arcs re-sampled, plus CAD points."""
    part = _part()
    snap = _snap()
    faces = part["faces"]
    planar = [f for f in faces if f["type"] == "plane" and abs(abs(f["n"][2]) - 1.0) < 1e-9]
    f0 = planar[0]
    tri = np.array(f0["pts"]).reshape(-1, 3, 3)[:, :, :2]
    poly_p = unary_union([Polygon(t).buffer(1e-9) for t in tri]).buffer(0)
    cyl = [f for f in faces if f["type"] == "cyl" and abs(abs(f.get("ax", [0, 0, 1])[2]) - 1.0) < 1e-9]

    # Three matched points, part (cylinder centres) -> C (CAD-11 snapshot)
    def cyl_centre(r, near):
        best = min((c for c in cyl if abs(c["r"] - r) < 1e-6),
                   key=lambda c: math.hypot(c["o"][0] - near[0], c["o"][1] - near[1]))
        return np.array(best["o"][:2])

    hp = snap["hooks"]
    src = np.array([cyl_centre(3.5, (6.11, 0.0)),          # Fillet1 round end = rear pin centre
                    [-6.11, 0.0],                           # Sketch1 Arc1 (dowel stubs), model coords
                    cyl_centre(1.5, (-9.5385, -10.5223))])  # Arc13: lower R1.5 of the channel
    dst = np.array([[0.0, 0.0], [5.3225, 11.0], hp["channel_C"]["axis_from_bottom"]])
    R, t, res = _fit_part_to_C(src, dst)
    if res > 1e-3:
        raise ValueError(f"part -> C fit residual {res:.2e} mm")

    def to_C(p):
        return np.asarray(p, float) @ R.T + t

    # Re-sample arcs: every boundary edge whose two ends lie on the same cylinder is replaced by the exact arc.
    circles = [(to_C(c["o"][:2]), float(c["r"])) for c in cyl]

    def resample_ring(coords):
        pts = to_C(np.asarray(coords)[:-1])
        out = []
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            out.append(a)
            for c, r in circles:
                if abs(np.linalg.norm(a - c) - r) < 2e-3 and abs(np.linalg.norm(b - c) - r) < 2e-3:
                    ta = math.atan2(a[1] - c[1], a[0] - c[0])
                    tb = math.atan2(b[1] - c[1], b[0] - c[0])
                    d = (tb - ta + math.pi) % (2 * math.pi) - math.pi
                    m = max(1, int(abs(d) * r / 0.02))  # 0.02 mm chords
                    for k in range(1, m):
                        th = ta + d * k / m
                        out.append(c + r * np.array([math.cos(th), math.sin(th)]))
                    break
        return np.array(out)

    shell = resample_ring(poly_p.exterior.coords)
    holes = [resample_ring(h.coords) for h in poly_p.interiors]
    poly = Polygon(shell, holes)
    if not poly.is_valid:
        poly = poly.buffer(0)

    hole_info = []
    for h in holes:
        hp_ = Polygon(h)
        c = np.array(hp_.centroid.coords[0])
        r = float(np.mean(np.linalg.norm(h - c, axis=1)))
        hole_info.append(dict(centre_C=c.round(4).tolist(), r=round(r, 4)))

    spacer = snap["between_and_behind_hook_plates"]["parts_between_plates"]["SliderSpacer-1"]
    seg_pts = np.array([p for s in spacer["outline_segments_C"] for p in s])
    # Each R3 corner arc joins the two free segment ends that lie 3.0 from its centre; keep the arc points on the
    # outer side of the chord between them (the outline is convex: four straight sides, two R3 corners).
    arc_pts = []
    for cc in spacer["R3_corner_centres_C"]:
        cc = np.array(cc)
        ends = [p for p in seg_pts if abs(np.linalg.norm(p - cc) - 3.0) < 0.02]
        a, b = ends[0], ends[1]
        chord_n = np.array([-(b - a)[1], (b - a)[0]])
        if np.dot(chord_n, cc - a) > 0:
            chord_n = -chord_n
        for th in np.linspace(0, 2 * math.pi, 721)[:-1]:
            p = cc + 3.0 * np.array([math.cos(th), math.sin(th)])
            if np.dot(chord_n, p - a) >= 0:
                arc_pts.append(p)
    hull = MultiPoint([tuple(p) for p in seg_pts] + [tuple(p) for p in arc_pts]).convex_hull
    footprint = hull.intersection(poly)

    return dict(
        poly=poly, holes=hole_info, part_to_C=dict(R=R.round(9).tolist(), t=t.round(6).tolist(), residual_mm=res),
        area=poly.area, spacer_footprint=footprint, screw_C=spacer["screw"],
        channel=hp["channel_C"], seat_points=hp["seat_points"], area_cad=f0["area"],
    )


def hole_near(geom: dict, c, tol: float = 0.3) -> dict:
    for h in geom["holes"]:
        if math.hypot(h["centre_C"][0] - c[0], h["centre_C"][1] - c[1]) < tol:
            return h
    raise KeyError(f"no hole near {c}")


def channel_contact(seat: str, geom: dict) -> dict:
    """Where the cord bears on the plate's notch surface, in C, for the cord pulled along C +x.

    channel_bottom: cord concentric in the lower R1.5 arc (CAD-11 seat for mu < 0.1795); it bears on the arc,
      centred at 0 deg (C(-1.156, 18.669)), spread as cos(theta) over theta in [-60, +10.18] deg (the arc ends where
      the leaning forward wall starts, 10.18 deg).
    no_sliding: cord centre C(-2.7851, 19.3888) on the channel axis 0.731 up (CAD-09 seat for mu > 0.1795); it touches
      the straight forward wall along a line; spread over `wall_w` = 1.0 mm of wall (assumed cord flattening).
    """
    ch = geom["channel"]
    c0 = np.array(ch["axis_from_bottom"])
    nrm = np.array(ch["forward_wall_normal_C"])
    if seat == "channel_bottom":
        return dict(kind="arc", centre=c0, r=1.5, th_lo=math.radians(-60.0), th_hi=math.radians(10.178),
                    th_peak=0.0)
    if seat == "no_sliding":
        cc = np.array(geom["seat_points"]["no_sliding_seat_CAD09_C"])
        p = cc + 1.5 * nrm
        tang = np.array([-nrm[1], nrm[0]])
        return dict(kind="wall", point=p, normal=nrm, tangent=tang, half_w=0.5)
    raise KeyError(seat)
