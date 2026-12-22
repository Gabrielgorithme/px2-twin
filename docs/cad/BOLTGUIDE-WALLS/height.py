"""BOLTGUIDE-WALLS: how low the BoltGuide's front walls must be for a dry fire's string to pass, and what is left to hold
the bolt sideways. Reads the CAD export (checked against his CAD's hash) and the twin's own string path (p2_sized,
EA 222.5 kN, to the settle test). Writes height.json and the card. No SolidWorks.

    python docs/cad/BOLTGUIDE-WALLS/height.py          (about 1 min)
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
CAD = Path("C:/Users/gabri/OneDrive/PX2/Components/BoltGuide.SLDPRT")
MESH = REPO / "data/meshes/px2_2026-12-21/px2.glb"
CLEAR = 0.2  # ledger #19, guideline
R_TROUGH, R_BOLT = 3.0, 2.5  # CAD; Ø5 shaft
X_CUT, X_REAR, X_FRONT = -20.0, -26.0, -10.0


def section_loops(mesh, x: float) -> list[np.ndarray]:
    return [np.asarray(e)[:, 1:] for e in mesh.section([1, 0, 0], [x, 0, 0]).discrete]


def top(loops, y: float) -> float:
    z = []
    for e in loops:
        for a, b in zip(e[:-1], e[1:]):
            if (a[0] - y) * (b[0] - y) <= 0 and a[0] != b[0]:
                z.append(a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]))
    return max(z)


def string_paths() -> dict:
    """Per shot: farthest forward string centre, and its height where it is over the front cradle (|y| <= 6)."""
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app
    from px2_twin.twin import service as svc

    svc.SERVICE.warm("p2_sized")
    c, out = TestClient(app), {}
    for tag, kw in (("dry_fire", {"dry_fire": True}), ("bolt_190gr", {"bolt_gr": 190}), ("bolt_250gr", {"bolt_gr": 250})):
        r = c.post("/api/twin/timeline", json={"build": "p2_sized", "ea_kN": 222.5, "ringdown": True, "n": None,
                                               "include_shapes": True, **kw})
        r.raise_for_status()
        far, z, over = -math.inf, [], []
        for s in r.json()["samples"]:
            if s["phase"] not in ("launch", "after_shot"):
                continue
            hit = False
            for sid, sh in (s.get("shapes") or {}).items():
                p = np.asarray(sh.get("points_B") or [], float)
                if "primary" not in sid or len(p) < 2:
                    continue
                d = np.vstack([a + (b - a) * np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / 0.25)))[:, None]
                               for a, b in zip(p[:-1], p[1:])])
                d = d[np.abs(d[:, 1]) <= 6]
                if len(d):
                    far = max(far, float(d[:, 0].max()))
                    q = d[(d[:, 0] > X_REAR) & (d[:, 0] < X_FRONT)]
                    z += list(q[:, 2])
                    hit |= bool(len(q)) or bool(d[:, 0].max() > X_FRONT)
            over.append(hit)
        out[tag] = {"farthest_forward_x": round(far, 2), "z_min": round(min(z), 3) if z else None, "z_max": round(max(z), 3) if z else None,
                    "times_it_goes_past_the_cradle_start": int(sum(b and not a for a, b in zip(over, over[1:])))}
    return out


def hold(d: float) -> dict:
    """Sideways force over the bolt's weight that lifts the shaft over a wall d high: BOLT-G's check
    (`guide_g.lateral_escape`) and the same for a shaft that has first rolled against the R3 trough's edge."""
    e = math.sqrt(max(R_TROUGH ** 2 - (R_TROUGH - d) ** 2, 0.0))
    g = math.inf if e >= R_BOLT else math.tan(math.acos((R_BOLT - d) / R_BOLT))
    return {"wall_mm": round(d, 2), "bolt_g_F_over_W": None if math.isinf(g) else round(g, 2),
            "rolled_F_over_W": round(math.tan(math.acos((R_TROUGH - d) / R_TROUGH)), 2)}


def card(loops, z_new: float, z_str: float, r_s: float, old: float, new: float) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon, Rectangle

    fig, ax = plt.subplots(figsize=(12, 8), dpi=100)
    body = Polygon(loops[0], closed=True, fc="#aab4be", ec="#44505c", lw=2, zorder=2)
    ax.add_patch(body)
    cut = Rectangle((-5, z_new), 10, 4, fc="#f2a29b", ec="#c0392b", hatch="//", lw=1.5, zorder=3)
    ax.add_patch(cut)
    cut.set_clip_path(body)
    ax.add_patch(Rectangle((-6.6, z_str - r_s), 13.2, 2 * r_s, fc="#2e86de", alpha=0.45, ec="none", zorder=4))
    ax.add_patch(Circle((0, 23.6073 + 0.003043 * X_CUT + R_BOLT), R_BOLT, fc="none", ec="#222", lw=2.5, ls="--", zorder=5))
    kw = dict(fontsize=17, va="center", zorder=6)
    ax.text(0, 26.7, "bolt", ha="center", **kw)
    ax.text(-6.5, z_str + 1.35, "string in a dry fire", color="#1b5fa8", **kw)
    ax.annotate("to cut away (red)", (3.15, 25.2), (4.3, 26.6), color="#c0392b", arrowprops=dict(arrowstyle="->", color="#c0392b", lw=2), **kw)
    ax.text(0, 21.9, "bolt guide", ha="center", **kw)
    ax.text(0, 29.45, f"Wall beside the bolt: {old:.1f} mm now, {new:.1f} mm after", ha="center", fontsize=24, weight="bold")
    ax.set_title("Letting the string pass leaves almost nothing\nto hold the bolt's front sideways", fontsize=25, pad=12)
    ax.set_xlim(-7, 7.6)
    ax.set_ylim(20.6, 30.1)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(REPO / "docs/cards/BOLTGUIDE-WALLS_hold.png", facecolor="white", bbox_inches="tight")


def main() -> None:
    import trimesh

    from px2_twin.twin.string_spec import string_spec

    sha = hashlib.sha256(CAD.read_bytes()).hexdigest()
    rows = [c for c in _cad_rows(json.loads((REPO / "data/cad_sync/derived.json").read_text(encoding="utf-8")))]
    assert sha in rows, "BoltGuide.SLDPRT changed since the export"
    sc = trimesh.load(MESH, force="scene")
    T, g = sc.graph["BoltGuide#1"]
    m = sc.geometry[g].copy()
    m.apply_transform(T)
    m.merge_vertices(merge_norm=True, merge_tex=True)
    r_s = string_spec()["runs"]["string_primary"]["d_mm"] / 2
    paths = string_paths()
    z_s = paths["dry_fire"]["z_min"]
    z_new = z_s - r_s - CLEAR
    loops = section_loops(m, X_CUT)
    floor = 23.614 + 0.003196 * X_CUT  # CAD-E's read-back of the trough bottom (the mesh facets sit up to 0.012 higher)
    old, new = top(loops, 3.2) - floor, z_new - floor
    out = {"label": "simulated string path on CAD geometry", "cad_sha256": sha, "mesh": MESH.parent.name, "string_d_mm": 2 * r_s,
           "paths": paths, "at_x": X_CUT, "trough_bottom_z": round(floor, 3), "wall_top_z_now": round(top(loops, 3.2), 3),
           "string_underside_z": round(z_s - r_s, 3), "overlap_now_mm": round(floor + old - z_s + r_s, 2),
           "wall_top_z_needed": round(z_new, 3), "hold_now": hold(old), "hold_after": hold(new), "between": []}
    for d in (0.44, 0.88, 1.35):
        out["between"].append({**hold(d), "string_overlap_mm": round(floor + d - z_s + r_s, 2)})
    Path(__file__).with_name("height.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
    card(loops, z_new, z_s, r_s, old, new)


def _cad_rows(o):
    if isinstance(o, dict):
        if o.get("cad") == "Components/BoltGuide.SLDPRT":
            yield o.get("sha256")
        for v in o.values():
            yield from _cad_rows(v)
    elif isinstance(o, list):
        for v in o:
            yield from _cad_rows(v)


if __name__ == "__main__":
    main()
