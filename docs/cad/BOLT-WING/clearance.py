"""BOLT-WING: where a vane can go on the bolt without touching the frame, the nut, the BoltHold arm or the string.

    C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/cad/BOLT-WING/clearance.py

Frame B (x forward, y left, z up), mm. Provenance: part geometry read from the CAD export 2026-12-07_p2 (CAD-Z,
Load pose = string latched, carriage stowed; display tessellation); string path simulated (draw_force on the
STR-03 pick preset); bolt axis from BOLT-G (trough bottom line + 2.5, assumed design value). Writes clearance.json
and clearance.txt next to this file.

Method. The bolt only moves forward along its axis. A vane point at bolt-local polar position (r, phi) whose rear
end sits at x_v at the latch sweeps every x >= x_v at that (y, z). For each part, X_last(y, z) = the largest x where
the part's surface crosses the line {(x, y, z)}: the vane point is clear of that part iff x_v > X_last. phi is
measured from straight up (+z), positive towards +y (left). The rails and plates are symmetric in y, so +phi and
-phi read the same except where noted.
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
EXP = REPO / "data" / "cad_exports" / "2026-12-07_p2"

X_R = -181.635  # tang rear face at the latch, B250 (BOLT-G)
FLOOR_Z0, FLOOR_SLOPE = 23.5543, 0.003043  # trough bottom line (BOLT-G, CAD)
R_SHAFT = 2.5


def axis_z(x):
    return FLOOR_Z0 + FLOOR_SLOPE * np.asarray(x) + R_SHAFT


def stl(path: Path) -> np.ndarray:
    b = path.read_bytes()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)


def parts(pose: str = "Load"):
    tr = json.loads((EXP / "transforms.json").read_text(encoding="utf-8"))["components"]
    for name, c in tr.items():
        p = c.get(pose, {})
        if not c.get("mesh") or p.get("suppressed") or p.get("hidden"):
            continue
        R = np.array(p["R_rowvec"]).reshape(3, 3)
        T = np.array(p["T_mm"])
        yield name, stl(EXP / c["mesh"]) @ R + T


def to_bolt(tri: np.ndarray) -> np.ndarray:
    """B -> bolt-local (x, y, z - axis_z(x)); the axis tilt is 0.17 deg, applied as a shear."""
    t = tri.copy()
    t[..., 2] = t[..., 2] - axis_z(t[..., 0])
    return t


def x_last(tri: np.ndarray, Y: np.ndarray, Z: np.ndarray) -> np.ndarray:
    """max x where the lines {(x, Y, Z)} cross the triangles; -inf where none does. Y, Z flat arrays."""
    out = np.full(Y.shape, -np.inf)
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    for i in range(len(tri)):
        ymin, ymax = min(a[i, 1], b[i, 1], c[i, 1]), max(a[i, 1], b[i, 1], c[i, 1])
        zmin, zmax = min(a[i, 2], b[i, 2], c[i, 2]), max(a[i, 2], b[i, 2], c[i, 2])
        m = (Y >= ymin) & (Y <= ymax) & (Z >= zmin) & (Z <= zmax)
        if not m.any():
            continue
        y, z = Y[m], Z[m]
        (y0, z0), (y1, z1), (y2, z2) = a[i, 1:], b[i, 1:], c[i, 1:]
        det = (y1 - y0) * (z2 - z0) - (y2 - y0) * (z1 - z0)
        if abs(det) < 1e-12:
            continue
        l1 = ((y - y0) * (z2 - z0) - (y2 - y0) * (z - z0)) / det
        l2 = ((y1 - y0) * (z - z0) - (y - y0) * (z1 - z0)) / det
        l0 = 1 - l1 - l2
        ok = (l0 >= -1e-9) & (l1 >= -1e-9) & (l2 >= -1e-9)
        xs = l0 * a[i, 0] + l1 * b[i, 0] + l2 * c[i, 0]
        idx = np.flatnonzero(m)[ok]
        out[idx] = np.maximum(out[idx], xs[ok])
    return out


PHIS = [0, 30, 45, 60, 90, 120, 135, 150, 180, -30, -45, -60, -90, -120, -135, -150]
RADII = np.round(np.arange(2.6, 16.01, 0.2), 2)  # vane root at the shaft surface (2.5) to 16 from the axis


def ray_points():
    P = []
    for ph in PHIS:
        for r in RADII:
            P.append((ph, r, r * math.sin(math.radians(ph)), r * math.cos(math.radians(ph))))
    return P


def obstacle_scan(pad: float = 0.5):
    """X_last for each part at the ray points and at 8 points round each one at distance ``pad`` (clearance)."""
    P = ray_points()
    ang = np.linspace(0, 2 * math.pi, 8, endpoint=False)
    Y = np.array([p[2] + dy for p in P for dy in [0.0, *(pad * np.cos(ang))]])
    Z = np.array([p[3] + dz for p in P for dz in [0.0, *(pad * np.sin(ang))]])
    k = 9
    res = {}
    for name, tri in parts("Load"):
        if "Strings-1" in name:
            continue  # strings and cables: separate check
        t = to_bolt(tri)
        keep = (t[..., 0].max(1) > X_R - 5) & (np.abs(t[..., 1]).min(1) < 17) & (t[..., 2].max(1) > -17) & (t[..., 2].min(1) < 17)
        if not keep.any():
            continue
        xl = x_last(t[keep], Y, Z).reshape(len(P), k).max(1)
        if np.isfinite(xl).any():
            res[name] = xl
    return P, res


def strings_box():
    """z range (bolt-local) and nearest |y| to the bolt axis of the CAD strings and cables in Load and Preload."""
    out = {}
    for pose in ("Load", "Preload"):
        for name, tri in parts(pose):
            if "Strings-1" not in name:
                continue
            v = to_bolt(tri).reshape(-1, 3)
            near = v[(v[:, 0] > X_R - 5) & (v[:, 0] < 40)]
            d = np.hypot(near[:, 1], near[:, 2]) if len(near) else np.array([np.inf])
            out[f"{pose}:{name.split('/')[-1]}"] = {
                "z_local_min": float(v[:, 2].min()), "z_local_max": float(v[:, 2].max()),
                "x_min": float(v[:, 0].min()), "x_max": float(v[:, 0].max()),
                "min_dist_to_axis_in_bolt_x_range": float(d.min()),
            }
    return out


def main():
    P, res = obstacle_scan()
    rows = []
    for j, (ph, r, y, z) in enumerate(P):
        gov = max(res, key=lambda n: res[n][j])
        rows.append({"phi": ph, "r": r, "y": round(y, 3), "z_local": round(z, 3),
                     "x_last_all": float(res[gov][j]) if np.isfinite(res[gov][j]) else None,
                     "governing": gov if np.isfinite(res[gov][j]) else None,
                     "per_part": {n: float(v[j]) for n, v in res.items() if np.isfinite(v[j])}})
    sb = strings_box()
    (HERE / "clearance.json").write_text(json.dumps({"rows": rows, "strings": sb}, indent=1), encoding="utf-8", newline="\n")
    lines = ["BOLT-WING clearance scan (CAD 2026-12-07_p2 Load; pad 0.5 mm round each vane point). x_last = the vane's",
             "rear end at the latch must be ahead of this x (B) at that ray point; tang rear face x -181.635, shaft from -163.635.", ""]
    for ph in PHIS:
        lines.append(f"phi {ph:+4d} deg:")
        for row in rows:
            if row["phi"] != ph or round(row["r"] * 10) % 10 != 0 and row["r"] not in (2.6,):
                continue
            g = row["governing"].split("/")[-1] if row["governing"] else "-"
            xl = f"{row['x_last_all']:8.2f}" if row["x_last_all"] is not None else "    free"
            lines.append(f"  r {row['r']:5.1f} (y {row['y']:+6.2f}, z {row['z_local']:+6.2f}) x_last {xl}  {g}")
    lines.append("")
    lines.append("strings and cables (bolt-local z, x range, nearest distance to the bolt axis between x -186.6 and 40):")
    for k, v in sb.items():
        lines.append(f"  {k:40s} z {v['z_local_min']:+7.2f}..{v['z_local_max']:+7.2f}  x {v['x_min']:8.1f}..{v['x_max']:7.1f}  "
                     f"min dist {v['min_dist_to_axis_in_bolt_x_range']:.2f}")
    (HERE / "clearance.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
