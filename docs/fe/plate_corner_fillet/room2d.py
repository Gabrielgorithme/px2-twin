"""PLATE-CORNER-FILLET: the same room, in plane. The coating (|y| 7.5-8.0) and MidPlateV2 (3.5-7.5) are flat plates, so only
the round's outline at their outer face counts: at |y| 8.0 it stands d(0.1) off the head wall, at |y| 7.5 d(0.6), with
d(h) = r - sqrt(r^2 - (r - h)^2). Signed in-plane gap (negative = overlap) over the stow arc, the largest radius for a
wanted gap, how far the coating's pocket edge has to be cut back, and the cord's distance to the round.

    python docs/fe/plate_corner_fillet/room2d.py   -> room2d.json
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import MultiPoint, Point, Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import room as Rm  # noqa: E402

LAYERS = {"IgliCoating": ("IgliCoating#2", 7.9, 0.1), "MidPlateV2": ("MirrorSliderBody_MidPlateV2#1", 7.4, 0.6)}
RADII = (0.5, 0.75, 1.0, 1.1, 1.15, 1.2, 1.25, 1.3, 1.5, 2.0, 2.5)


def d_of(r, h):
    return r - math.sqrt(max(r * r - (r - h) ** 2, 0.0)) if h < r else 0.0


def section(node, y):
    s = Rm.part_mesh(node).section([0, 1, 0], [0, -y, 0])
    rings = [Polygon(np.asarray(p)[:, [0, 2]]).buffer(0) for p in s.discrete if len(p) > 3]
    out = Polygon()
    for p in sorted(rings, key=lambda q: -q.area):
        out = out.symmetric_difference(p)
    return out


def world(P, da, rp, r0):
    c, s = math.cos(da), math.sin(da)
    return (P - r0) @ np.array([[c, s], [-s, c]]) + rp


def main():
    r0, ps = Rm.poses(); ps = [p for p in ps if p[0].startswith("stow arc")]
    ch = Rm.chain(0.05); names = np.array([c[0] for c in ch]); W = np.array([c[1] for c in ch]); N = np.array([c[2] for c in ch])
    wid = np.array([Rm.width(p, n) for _, p, n in ch])
    out = dict(task="PLATE-CORNER-FILLET", label="simulated sweep on CAD outlines (measured geometry)", units="mm", gaps={}, largest_radius={}, trim={})
    secs = {k: section(n, y) for k, (n, y, _) in LAYERS.items()}
    def gap(k, r, sel):
        h = LAYERS[k][2]; best = (9e9, None, None)
        for lab, da, rp in ps:
            d = np.minimum(d_of(r, h), wid)[:, None]
            # the round's end face at the window wall as well (it is flush with that wall): the first chain point, walked outwards
            Q = [(W + d * N)[sel]] + ([W[0] + np.linspace(0, d_of(r, h), 6)[:, None] * N[0]] if sel[0] else [])
            Q = shapely.points(world(np.vstack(Q), da, rp, r0))
            g = np.where(shapely.contains(secs[k], Q), -1, 1) * shapely.distance(secs[k].boundary, Q)
            if g.min() < best[0]:
                best = (float(g.min()), lab, [round(float(v), 2) for v in shapely.get_coordinates(Q)[g.argmin()]])
        return best
    edges = ("window 0.69", "kink 2.88", "R3 end 3.93")
    for k in LAYERS:
        out["gaps"][k] = {f"r{r:g}": {e: dict(zip(("gap_mm", "pose", "at_B_xz"), (lambda b: (round(b[0], 3), b[1], b[2]))(gap(k, r, names == e)))) for e in edges} for r in RADII}
        out["largest_radius"][k] = {}
        for want in (0.0, 0.2, 0.3):
            row = {}
            for e in edges:
                lo, hi = 0.1, 4.0
                for _ in range(9):
                    m = (lo + hi) / 2
                    lo, hi = (m, hi) if gap(k, m, names == e)[0] >= want else (lo, m)
                row[e] = round(lo, 2)
            out["largest_radius"][k][f"gap_{want:g}"] = row
        print(k, json.dumps(out["largest_radius"][k]), {r: {e: v[e]["gap_mm"] for e in edges} for r, v in out["gaps"][k].items()}, flush=True)
    # coating to cut away so the round clears it by 0.3: the round's outline at |y| 8.0 swept over the arc, grown 0.3, over the coating
    for r in (1.25, 1.5):
        sw = []
        for lab, da, rp in ps:
            d = np.minimum(d_of(r, 0.1), wid)[:, None]
            a = world(np.vstack([W, (W + d * N)[::-1]]), da, rp, r0)
            sw.append(Polygon(a).buffer(0.3))
        cut = shapely.unary_union(sw).intersection(secs["IgliCoating"])
        parts = [g for g in (cut.geoms if hasattr(cut, "geoms") else [cut]) if g.area > 0.01]
        depth = max(secs["IgliCoating"].boundary.distance(Point(q)) for g in parts for q in g.exterior.coords)
        b = shapely.union_all(parts).bounds
        out["trim"][f"r{r:g}"] = dict(area_mm2=round(sum(g.area for g in parts), 2), max_depth_mm=round(depth, 2), bounds_B_xz=[round(v, 2) for v in b],
                                      outline_B_xz=[[[round(float(v), 3) for v in q] for q in g.exterior.simplify(0.02).coords] for g in parts])
        print("trim", r, {k: v for k, v in out["trim"][f"r{r:g}"].items() if "outline" not in k}, flush=True)
    M = json.loads((Rm.REPO / "docs/fe/cocking/geom_meta.json").read_text())["carriage"]
    Rc, t = np.array(M["R_c2b"]), np.array(M["t_c2b"])
    C = (W - t) @ Rc
    out["chain_frame_C_xz"] = {e: [C[names == e][0].round(2).tolist(), C[names == e][-1].round(2).tolist()] for e in edges}
    # cord (d 2.85, centre z_C 19.389) from the tooth's R1.5 round centred |y| 4.40, x_C 0.215: leg angle from full draw's rear stop
    # (0.939, 0.343) to lateral; distance from its axis to the round's end face at the window (x_C, |y| 8.1 - r .. 8.1)
    out["cord"] = {}
    for r in (1.25, 1.5):
        q = np.array([[C[0][0] + 0.0, 8.1 - f] for f in np.linspace(0, r, 6)])
        g = []
        for a in np.radians(np.arange(20.1, 90.1, 1.0)):
            u = np.array([math.cos(a), math.sin(a)]); s0 = np.array([0.215, 4.40]) + 2.925 * np.array([-u[1], u[0]])
            g.append((np.abs((q - s0) @ np.array([-u[1], u[0]])).min() - 1.425))
        out["cord"][f"r{r:g}"] = dict(min_gap_mm=round(float(min(g)), 2), at_leg_angle_deg_from_x=round(20.1 + int(np.argmin(g)), 1))
    print(out["chain_frame_C_xz"], out["cord"])
    (HERE / "room2d.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
