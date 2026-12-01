"""As-built carriage plate outline (PlateSliderV3) in carriage frame C, read from the CAD-09 raw export.

Not used by the stow_kinematics sim (whose outputs stay bit-identical on the shipped presets).
Used by docs/stow/ to set the sim's plate input against the CAD as built (STOW-01).

Source: data/cad_exports/2026-12-01_CAD-09_raw/part2_PlateSliderV3.json, face 10 (the planar face at
part z 1.9, 582 tessellation vertices = 194 triangles, area 352.35 mm2). The face is rebuilt as the union
of its triangles. Part (x, y) -> C (x, z) is the rigid transform that puts the three d3.0 holes
(cylindrical faces r 1.5) on the carriage pins of the as-built snapshot:
rear pin C(0, 0), closer rod C(5.3225, 11.0), front pin C(20.0, 11.0)
(data/cad_snapshots/2026-12-01_asbuilt.json linkage.front_pin_C / closer_rod_C).
Arcs are tessellated: the outline is exact at the vertices and inside the face by the chord error between them.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "cad_exports" / "2026-12-01_CAD-09_raw" / "part2_PlateSliderV3.json"
PINS_C = {"rear": (0.0, 0.0), "closer": (5.3225, 11.0), "front": (20.0, 11.0)}


def _hole_centres(faces: list[dict]) -> list[tuple[float, float]]:
    out = []
    for f in faces:
        if f.get("type") == "cyl" and abs(float(f["r"]) - 1.5) < 1e-6 and abs(float(f["area"]) - 2 * math.pi * 1.5 * 1.9) < 0.05:
            out.append((float(f["o"][0]), float(f["o"][1])))
    return out


def part_to_c_transform(faces: list[dict]) -> tuple[np.ndarray, np.ndarray, float, dict]:
    """Rotation R (2x2, det +-1) and translation t with C = R @ p + t; max residual on the three pins (mm)."""
    holes = _hole_centres(faces)
    if len(holes) != 3:
        raise RuntimeError(f"expected three d3.0 holes in PlateSliderV3, found {len(holes)}")
    # identify by distances: rear-closer 12.22, closer-front 14.68, rear-front 22.83
    names = {}
    best = None
    import itertools

    for perm in itertools.permutations(range(3)):
        r, c, f = (np.array(holes[i]) for i in perm)
        err = abs(np.linalg.norm(r - c) - math.hypot(5.3225, 11.0)) + abs(np.linalg.norm(c - f) - 14.6775) + abs(np.linalg.norm(r - f) - math.hypot(20.0, 11.0))
        if best is None or err < best[0]:
            best = (err, perm)
    perm = best[1]
    names = {"rear": holes[perm[0]], "closer": holes[perm[1]], "front": holes[perm[2]]}
    P = np.array([names[k] for k in ("rear", "closer", "front")])
    Q = np.array([PINS_C[k] for k in ("rear", "closer", "front")])
    pc, qc = P.mean(axis=0), Q.mean(axis=0)
    H = (P - pc).T @ (Q - qc)
    U, _, Vt = np.linalg.svd(H)
    R = Vt.T @ U.T  # reflection allowed: the part sketch may be mirrored relative to the side view
    t = qc - R @ pc
    resid = float(np.max(np.linalg.norm((R @ P.T).T + t - Q, axis=1)))
    return R, t, resid, names


def load_asbuilt_plate_C(path: Path = RAW) -> tuple[Polygon, dict]:
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    faces = d["faces"]
    big = [f for f in faces if f.get("type") == "plane" and f.get("n") and abs(abs(f["n"][2]) - 1.0) < 1e-9]
    face = max(big, key=lambda f: (f["area"], f["p"][2]))
    pts = np.asarray(face["pts"], dtype=float)[:, :2]
    tris = [Polygon(pts[i : i + 3]) for i in range(0, len(pts) - 2, 3)]
    poly = unary_union([t.buffer(0) for t in tris if t.area > 1e-12])
    if poly.geom_type != "Polygon":
        poly = max(poly.geoms, key=lambda g: g.area)
    R, t, resid, names = part_to_c_transform(faces)

    def tf(coords):
        a = np.asarray(coords, dtype=float)
        return (R @ a.T).T + t

    poly_c = Polygon(tf(poly.exterior.coords), [tf(i.coords) for i in poly.interiors])
    meta = {
        "source": str(Path(path).relative_to(ROOT)).replace("\\", "/"),
        "face_area_mm2_raw": float(face["area"]),
        "face_area_mm2_rebuilt": float(poly.area),
        "n_triangles": len(tris),
        "pin_fit_residual_mm": resid,
        "det": float(np.linalg.det(R)),
        "holes_part_xy": names,
        "provenance": "CAD (tessellated face of PlateSliderV3, placed in C by its three pin holes)",
    }
    return poly_c, meta
