"""Sim outlines built from a CAD export, and the test that keeps them on the CAD (audit 12-21, a06 F5).

Two stale-geometry misses in Run 3 had the same cause: a 2D outline typed or frozen once, then left behind by a CAD
edit (12-18, the 12-03 trigger outline ~1 mm off after SEAR-BUSH; 12-21, TRIG-INSERT, the trigger contact outline
0.8 mm off the CAD insert). The standard: a sim outline is **built from a CAD export** (one source), and a test
asserts it **within 0.05 mm of the CAD** (machined-length precision, Gabriel 12-21 answer 6). The export file has a
row in ``data/cad_sync/derived.json`` with the CAD hash it was read from, so ``python -m px2_twin.cad_stale`` sees when
the CAD moves on, and the loader calls ``require_current(..., governing=True)`` when the outline decides a margin.

The pattern for a sim (copy it):

    from px2_twin import cad_outline as co
    from px2_twin.cad_stale import require_current

    EXPORT = "docs/cad/<TASK>/trigL_faces_<date>.json"          # CAD-D3 faces format, rows in derived.json

    def trigger_outline_B():                                    # what the sim uses
        require_current(EXPORT, governing=True)
        cad = co.outline_from_faces(co.load(EXPORT), plane="-5.25")
        return co.transform(cad, rot_deg=..., offset=..., mirror_x=...)   # part frame -> frame B, from the mates

    def test_trigger_outline_matches_cad():                     # tests/test_<sim>_outline.py
        co.assert_outline_matches(trigger_outline_B(), co.transform(co.outline_from_faces(...), ...), tol=0.05)

When the sim cannot use the export directly (a parametric generator, a simplified contact profile), keep the
generator and add the test against the export: ``assert_outline_matches(sim_pts, cad_pts, tol=0.05, region=...)``;
``region`` limits the comparison to the contact zone that matters (a box in the outline's frame), and the message
names the worst point so the fix is obvious. Numbers are in mm. Numpy only, no SolidWorks.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
TOL_MM = 0.05


def load(path: str | Path) -> dict:
    p = Path(path)
    return json.loads((p if p.is_absolute() else REPO / p).read_text(encoding="utf-8"))


def _dedupe(pts: np.ndarray, eps: float = 1e-9) -> np.ndarray:
    keep = [0]
    for i in range(1, len(pts)):
        if np.hypot(*(pts[i] - pts[keep[-1]])) > eps:
            keep.append(i)
    out = pts[keep]
    if len(out) > 1 and np.hypot(*(out[0] - out[-1])) <= eps:
        out = out[:-1]
    return out


def outline_from_faces(export: dict, plane: str | float | None = None, outer: bool = True,
                       index: int = 0) -> np.ndarray:
    """Closed outline (N, 2) from a CAD-D3 faces export: {"faces": {"<plane offset>": [{"outer": bool, "edges":
    [[[x, y], ...], ...]}, ...]}}. ``plane``: the offset key (None = the only plane); ``outer``: the face's outer loop
    or an inner one; ``index``: which matching face. Edges are joined in order, repeated points dropped."""
    faces = export["faces"]
    if plane is None:
        if len(faces) != 1:
            raise ValueError(f"export has planes {sorted(faces)}: name one")
        key = next(iter(faces))
    else:
        want = float(plane)
        keys = [k for k in faces if abs(float(k) - want) < 1e-6]
        if not keys:
            raise ValueError(f"no plane {plane!r} in the export (planes: {sorted(faces)})")
        key = keys[0]
    loops = [f for f in faces[key] if bool(f.get("outer", True)) == outer]
    if index >= len(loops):
        raise ValueError(f"plane {key}: {len(loops)} {'outer' if outer else 'inner'} loop(s), asked for #{index}")
    pts = [p for e in loops[index]["edges"] for p in e]
    return _dedupe(np.asarray(pts, dtype=float)[:, :2])


def transform(pts, rot_deg: float = 0.0, offset=(0.0, 0.0), mirror_x: bool = False, scale: float = 1.0) -> np.ndarray:
    """Part frame -> sim frame: optional mirror (x -> -x), rotation about the origin, scale, then offset."""
    p = np.asarray(pts, dtype=float).copy()
    if mirror_x:
        p[:, 0] = -p[:, 0]
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    p = p @ np.array([[c, s], [-s, c]]) * scale
    return p + np.asarray(offset, dtype=float)


def densify(pts, step: float = TOL_MM / 2, closed: bool = True) -> np.ndarray:
    p = np.asarray(pts, dtype=float)
    q = np.vstack([p, p[:1]]) if closed else p
    out = []
    for a, b in zip(q[:-1], q[1:]):
        n = max(1, int(math.ceil(np.hypot(*(b - a)) / step)))
        out.append(a + (b - a) * np.linspace(0.0, 1.0, n, endpoint=False)[:, None])
    if not closed:
        out.append(q[-1:])
    return np.vstack(out)


def _dist_to_polyline(pts: np.ndarray, poly: np.ndarray, closed: bool = True) -> np.ndarray:
    """Distance from each point to the polyline (segments), chunked to bound memory."""
    q = np.vstack([poly, poly[:1]]) if closed else poly
    a, b = q[:-1], q[1:]
    ab = b - a
    L2 = np.maximum((ab ** 2).sum(1), 1e-30)
    out = np.empty(len(pts))
    for i in range(0, len(pts), 512):
        P = pts[i:i + 512, None, :]
        t = np.clip(((P - a) * ab).sum(2) / L2, 0.0, 1.0)
        d = np.hypot(*(P - (a + t[..., None] * ab)).transpose(2, 0, 1))
        out[i:i + 512] = d.min(1)
    return out


def _in_region(pts: np.ndarray, region) -> np.ndarray:
    if region is None:
        return np.ones(len(pts), bool)
    (x0, y0), (x1, y1) = region
    return (pts[:, 0] >= min(x0, x1)) & (pts[:, 0] <= max(x0, x1)) & (pts[:, 1] >= min(y0, y1)) & (pts[:, 1] <= max(y0, y1))


def outline_deviation(sim, cad, step: float = TOL_MM / 2, region=None, closed: bool = True) -> dict:
    """Largest and mean distance both ways between two outlines (each densified to ``step``), optionally only for
    points inside ``region`` ((x0, y0), (x1, y1)). Returns the worst points too."""
    s, c = np.asarray(sim, float), np.asarray(cad, float)
    ds, dc = densify(s, step, closed), densify(c, step, closed)
    ms, mc = _in_region(ds, region), _in_region(dc, region)
    if not ms.any() and not mc.any():
        raise ValueError(f"no outline point inside region {region}")
    res = {}
    for name, pts, mask, other in (("sim_to_cad", ds, ms, c), ("cad_to_sim", dc, mc, s)):
        if mask.any():
            d = _dist_to_polyline(pts[mask], other, closed)
            k = int(d.argmax())
            res[name] = {"max": float(d.max()), "mean": float(d.mean()), "at": pts[mask][k].round(4).tolist()}
        else:
            res[name] = {"max": 0.0, "mean": 0.0, "at": None}
    res["max"] = max(res["sim_to_cad"]["max"], res["cad_to_sim"]["max"])
    return res


def assert_outline_matches(sim, cad, tol: float = TOL_MM, region=None, what: str = "sim outline",
                           closed: bool = True) -> dict:
    """AssertionError when the sim outline and the CAD outline differ by more than ``tol`` mm anywhere (both ways,
    so a missing feature on either side fails). Returns the deviation report."""
    r = outline_deviation(sim, cad, region=region, closed=closed)
    if r["max"] > tol:
        worst = max(("sim_to_cad", "cad_to_sim"), key=lambda k: r[k]["max"])
        side = "a sim point is off the CAD" if worst == "sim_to_cad" else "a CAD point is missing from the sim"
        raise AssertionError(f"{what}: {r[worst]['max']:.3f} mm from the CAD (tolerance {tol} mm): {side} at "
                             f"{r[worst]['at']} (mean {r[worst]['mean']:.3f} mm). Build it from the CAD export, "
                             "don't adjust it by hand.")
    return r
