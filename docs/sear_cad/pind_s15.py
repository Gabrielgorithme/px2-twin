"""SEAR-CAD session 15 (coordinator 12-19 12:45, option (a) as a study): move the sear-spring coil (pin D) so that a
keyed TPU 95A stop block with ~5.3 mm of rubber under the tooth fits; re-bend the stock spring's legs so the sear sees
the same closing torque; plate walls round the new pin D hole; clearances. Nothing is saved in Gabriel's CAD.

Geometry: plates read back from Gabriel's CAD 12-19 (A. Slider.SLDASM opened read-only, faces tessellated,
scratch/s15/plates_tris.json -> docs/sear_cad/pind_s15_plates.json footprints); pin D B(-208.00, 12.00), pin C
B(-216.00, 13.20), stop dowel B(-202.50, 14.18), sear pivot B(-195.433, 9.590) read back the same day (A. Slider = B +
(-132.44, 0, 0)); SearSpring y 0.18..4.98, SearSpringSpacerA y -5.50..0.17 (Ø5 on pin D), sleeve y -5.50..+2.85: the
coil and spacer A share planes with the stop, so pin D's whole set (coil OD 6.0 + 0.3 seating offset) must clear the
block. Tensioner, trigger sweep, nut sweep, midarm: Run 1's 2D environment (sear_lobe_scan.env_all; the Tensioner is
not in A. Slider). Sear sweep: centre plate + -y cheek, 0 .. -41.5 deg and +2 deg.
Block: hull of today's front circle (stop law's ring, R 3.25 at B(-202.25, 14.50)) and a 1.0 mm TPU ring round the
Ø3 dowel moved back by s along the push direction (215 deg) + dphi; t_load = rubber from the front face to the dowel
along the load line. Rules: block's added rear part to every metal neighbour >= 0.3 mm (the
front face is today's, 0.236 mm to the Tensioner); pin D set to its neighbours >= 0.2 mm (Run 1's
coil rule) and to the block >= 0.3; pin D Ø3 hole wall in every plate it crosses >= 1.0 mm (the lug's ring rule used
for the sear axle; Run 1 had 1.92 at the stop dowel) to the plate's edge and every other hole.
Spring: sear_session4's wire model (stock d 1.2 OD 6 3 coils, Rm 2180) tracked from the new coil axis, leg S1 length
L chosen so the closing curve over the latch range matches today's; preload from today's acceptance rule (latch
closing >= 28.13 N mm and cocking balance >= 1.5), wire stress <= today's accepted 0.58 Rm, reach past the deepest stop.
    python docs/sear_cad/pind_s15.py [scan|spring]  -> docs/sear_cad/pind_s15.json
Labels: plate geometry measured (CAD read-back); environment simulated (Run 1 2D); spring assumed data on simulated
geometry (wire model); all clearances simulated 2D.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import MultiPoint, Point, Polygon, LineString
from shapely.ops import unary_union
from shapely import affinity

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in ("docs/sear_chk", "docs/trig_stops", "docs/trigger_hw", "docs/trig_stops2"):
    sys.path.insert(0, str(ROOT / p))

PIN_D0 = (-208.00, 12.00)
DOWEL0 = (-202.50, 14.18)
PUSH = 215.0
R_SET = 3.3            # coil OD 6.0 / 2 + 0.3 seating offset (bore 3.6 on Ø3)
CL_BLOCK, CL_SET, WALL = 0.3, 0.2, 1.0
OUT = HERE / "pind_s15.json"


def plates():
    f = HERE / "pind_s15_plates.json"
    if f.exists():
        d = json.loads(f.read_text())
        # the holes of pin D and of the stop dowel move with this study: the plates are taken without them
        keep = lambda r: not any(Polygon(r).contains(Point(q)) for q in (PIN_D0, DOWEL0))
        return {k: Polygon(v["shell"], [r for r in v["holes"] if keep(r)]) for k, v in d.items()}
    raw = json.loads((ROOT / "scratch/s15/plates_tris.json").read_text())
    out, ser = {}, {}
    for k, tris in raw.items():
        poly = unary_union([Polygon(t[1:]).buffer(1e-4) for t in tris if Polygon(t[1:]).area > 1e-9]).buffer(-1e-4)
        win = Polygon([(-228, -6), (-188, -6), (-188, 26), (-228, 26)])
        poly = poly.intersection(win)
        if poly.geom_type != "Polygon":
            poly = max(poly.geoms, key=lambda g: g.area)
        poly = poly.simplify(0.01)
        out[k] = poly
        ser[k] = {"shell": [[round(x, 3), round(y, 3)] for x, y in poly.exterior.coords],
                  "holes": [[[round(x, 3), round(y, 3)] for x, y in r.coords] for r in poly.interiors]}
    f.write_text(json.dumps(ser) + "\n", encoding="utf-8", newline="\n")
    return out


def env():
    import sear_lobe_scan as SL
    import sear_chk as SC
    E = SL.env_all()
    E.pop("spring_coil"); E.pop("spring_leg_sweep")
    sw = unary_union([affinity.rotate(SC.poly(n), -a, origin=SC.G.PS) for n in ("centre", "cheek_m")
                      for a in np.arange(2.0, -41.51, -0.5)])
    E["sear_sweep"] = sw
    return E, SC


def block(s, dphi, C=(-202.25, 14.50), R=3.25):
    a = math.radians(PUSH + dphi)
    D = (DOWEL0[0] + s * math.cos(a), DOWEL0[1] + s * math.sin(a))
    blk = MultiPoint(list(Point(C).buffer(R, 128).exterior.coords) + list(Point(D).buffer(2.5, 64).exterior.coords)).convex_hull
    # rubber along the load line (force on the sleeve points at PUSH): from the front face to the dowel surface
    u = (math.cos(math.radians(PUSH)), math.sin(math.radians(PUSH)))
    c_front = (C[0] - R * u[0], C[1] - R * u[1])     # contact point on the front face (opposite the push)
    line = LineString([c_front, (c_front[0] + 20 * u[0], c_front[1] + 20 * u[1])])
    hit = line.intersection(Point(D).buffer(1.5, 64))
    t = c_front and (Point(c_front).distance(hit) if not hit.is_empty else float("nan"))
    return blk, D, t


def scan():
    E, SC = env()
    P = plates()
    holes_other = []
    res = {"blocks": []}
    for s in np.arange(2.0, 4.61, 0.2):
        for dphi in (-30, -20, -10, 0, 10, 20, 30):
            blk, D, t = block(float(s), dphi)
            front = Point(-202.25, 14.50).buffer(3.30, 128)
            rear = blk.difference(front)
            # the front face is today's (0.236 mm to the Tensioner, accepted): the rule applies to what the block adds
            cl = {k: round(rear.distance(g), 3) for k, g in E.items() if k != "sear_sweep"}
            cl["sear_sweep_rear"] = round(rear.distance(E["sear_sweep"]), 3)
            if min(cl.values()) < CL_BLOCK:
                continue
            # dowel walls in the plates (the -y mid plate carries the block; the dowel crosses all four plates)
            dwall = {k: round(pl.boundary.distance(Point(D)) - 1.5, 3) if pl.contains(Point(D)) else -9.0
                     for k, pl in P.items() if "MidPlate2" not in k}
            res["blocks"].append({"s": round(float(s), 2), "dphi": dphi, "D": [round(D[0], 3), round(D[1], 3)],
                                  "t_load": round(t, 2), "clear": cl, "dowel_wall": dwall})
    print(len(res["blocks"]), "blocks clear of the environment", flush=True)
    # pin D positions: a free map computed once (vectorised), then each block
    import shapely
    xs, zs = np.arange(-222.0, -198.0, 0.25), np.arange(0.0, 22.0, 0.25)
    X, Z = np.meshgrid(xs, zs)
    pts = shapely.points(X.ravel(), Z.ravel())
    free = np.ones(len(pts), bool)
    for k, g in E.items():
        free &= shapely.distance(pts, g) - R_SET >= CL_SET
    wall = np.full(len(pts), 99.0)
    for k, pl in P.items():
        inside = shapely.contains(pl, pts)
        w = shapely.distance(pts, pl.boundary) - 1.5
        wall = np.minimum(wall, np.where(inside, w, -9.0))
    free &= wall >= WALL
    print("free pin D cells (no block):", int(free.sum()), flush=True)
    fits = []
    for b in res["blocks"]:
        blk, D, t = block(b["s"], b["dphi"])
        ok = free & (shapely.distance(pts, blk) - R_SET >= CL_BLOCK)
        dD = np.hypot(X.ravel() - D[0], Z.ravel() - D[1]) - 3.0
        ok &= dD >= WALL
        idx = np.nonzero(ok)[0]
        if len(idx):
            mv = np.hypot(X.ravel()[idx] - PIN_D0[0], Z.ravel()[idx] - PIN_D0[1])
            o = idx[np.argsort(mv)][:5]
            b["pin_D_options"] = int(len(idx))
            b["nearest"] = [{"pin_D": [float(X.ravel()[i]), float(Z.ravel()[i])],
                             "move_mm": round(float(np.hypot(X.ravel()[i] - PIN_D0[0], Z.ravel()[i] - PIN_D0[1])), 2),
                             "wall_min": round(float(min(wall[i], dD[i])), 3)} for i in o]
            fits.append(b)
            print(b["s"], b["dphi"], b["t_load"], len(idx), b["nearest"][0], flush=True)
    res["free_cells"] = [[float(X.ravel()[i]), float(Z.ravel()[i])] for i in np.nonzero(free)[0]]
    res["fits"] = fits
    res["blocks_n"] = len(res["blocks"])
    return res


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "scan"
    out = json.loads(OUT.read_text()) if OUT.exists() else {}
    out["_labels"] = __doc__.split("Labels: ")[1].strip()
    if mode == "scan":
        out["scan"] = scan()
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
