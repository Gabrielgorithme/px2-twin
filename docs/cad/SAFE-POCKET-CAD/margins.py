"""SAFE-POCKET-CAD: SAFE-REAL's margins on the pocket as exported from the CAD, the walls round it, and what else changed.

    python docs/cad/SAFE-POCKET-CAD/margins.py <new TriggerLeft.step> [out.json]
Runs docs/safe_new/safe_real.py unchanged, on the given STEP instead of TRIG-STOP-TRIM's. Break angles: SAFE-REAL's rows
(audit_out/safe_real/rows.jsonl). Stop angles computed from CAD, break simulated (2D), bands assumed.
"""
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "docs" / "safe_new")]
import safe_real as S  # noqa: E402

RAW = ROOT / "scratch" / "spc"
OLD_STEP = S.STEP


def load(step, tag):
    """Section of a STEP at y 4.1 (safe_real.part), and the mesh behind it."""
    import trimesh
    S.STEP, S.B.RAW = Path(step), RAW / tag
    S.part.cache_clear()
    p = S.part()
    m = trimesh.load(RAW / tag / "tl.glb", force="mesh")
    m.apply_scale(1000.0)
    return p, m


def wall(m, centre, r):
    """Least material (mm) from the pocket's wall to any other edge of the part, at three heights; [mm, part x, part y]. The
    pocket is the circle(s) `centre`, r; the slot, waist and pocket's own edges are left out."""
    out = {}
    for z in (-4.0, -2.625, -1.0):                  # part z, inside the plate
        s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        pts = np.vstack([np.asarray(LineString(d[:, :2]).segmentize(0.02).coords) for d in s.discrete])
        rad, ang = np.hypot(*pts.T), np.degrees(np.arctan2(pts[:, 1], pts[:, 0]))
        own = (np.abs(rad - S.R_ARM) < 1.55) & (ang < 16.0)
        for c in centre:
            own |= np.hypot(*(pts - c).T) < r + 0.05
            own |= (np.hypot(*(pts - c).T) < r + 0.7) & (ang < 6.0)     # the R0.3 waist
        own |= ang < -5.0                           # past the slot: its mouth in the tooth top, not a wall of the pocket
        q = pts[~own]
        d = np.min([np.hypot(*(q - c).T) for c in centre], axis=0) - r
        out[f"z {z}"] = [round(float(v), 3) for v in (d.min(), *q[d.argmin()])]
    return out


def main():
    new_step = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    old, m_old = load(OLD_STEP, "old")
    f_old = S.free(old)
    new, m_new = load(new_step, "new")
    f_new = S.free(new)
    res = {"labels": "stop angles computed from CAD; break simulated (2D, mu 0.05); bands assumed", "step": new_step.name,
           "free_from_drawn_pose_deg": {"old": f_old, "new": f_new},
           "wall_pocket_to_nearest_edge_mm_x_y": {"old": wall(m_old, np.array([[6.298, 1.847], [6.350, 1.659]]), 2.08),
                                                  "new": wall(m_new, np.array([[6.308, 1.814]]), 2.15)},
           "mesh_volume_mm3": [m_old.volume, m_new.volume]}
    d = old.symmetric_difference(new).buffer(-0.004).buffer(0.004)      # mesh facets are 0.0002-0.002 mm
    res["changed_section"] = {"area_added_mm2": round(new.difference(old).area, 4), "area_removed_mm2": round(old.difference(new).area, 4),
                              "farthest_change_from_bolt_mm": round(float(max(np.hypot(*(np.array(g.exterior.coords) - S.Q).T).max()
                                                                          for g in getattr(d, "geoms", [d]) if not g.is_empty)), 3)}
    for tag, band in (("0.05", 0.05), ("0.1", 0.1)):
        v = S.variant(band=band)
        for k in ("stop_end_moved_mm", "closed_end_moved_mm", "pocket_radius_mm"):
            v.pop(k)                                # those name safe_real's rebuilt keyholes; this is the exported part
        ref = json.loads((ROOT / "docs/safe_new/safe_real.json").read_text(encoding="utf-8"))["variants"]["pick" + ("" if band == 0.05 else "_0.1")]
        res["band_" + tag] = v
        rows = [(abs(v[F][k] - ref[F][k]), F, k) for F in ("331N", "408N", "517N", "600N")
                for k in ("nominal", "SAFE-NEW_stack_nominal_break", "own_features_worst", "everything_worst")]
        res["largest_margin_difference_from_SAFE-REAL_deg_" + tag] = max(rows)
    txt = json.dumps(res, indent=1, default=float) + "\n"
    if out:
        out.write_text(txt, encoding="utf-8", newline="\n")
    print(txt)


if __name__ == "__main__":
    main()
