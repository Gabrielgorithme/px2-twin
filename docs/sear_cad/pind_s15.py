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
    python docs/sear_cad/pind_s15.py scan                       -> pind_s15.json "scan" (plates from the read-back)
    python docs/sear_cad/pind_s15.py stop 2.8 -30 29.9,36.5 ext -> scratch/s15/stop_*.json (one pick, a few moduli)
    python docs/sear_cad/pind_s15.py spring                     -> scratch/s15/spring.json
    python docs/sear_cad/pind_s15.py merge                      -> pind_s15.json "stop" and "spring"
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


def stop(out, picks=((2.8, -30), (3.0, -20)), Es=(16.4, 23.0, 29.9, 36.5, 43.1, 50.0, 66.9, 77.0, 111.0, 121.0), ext=True):
    """Stop rows on the candidate blocks: block95a's column law (TRIG-STOPS2 ring law, local wall = straight TPU column
    from the front face to the moved dowel; ESTIMATE, over-states a thick column's gain) at the 7075 design energies,
    tooth on the converged read-back rate (0.4592 MPa/N), across the sourced 95A band (tpu95a_band.json)."""
    import block95a as BK
    import sear_chk as SC
    S2 = SC.S2
    rb = json.loads((HERE / "tooth3d_rb_R0.5_n8.json").read_text())["per_N_of_total_stop_force"]["tooth"]
    Bl = [(SC.poly("cheek_m"), SC.G.W_CHEEK), (SC.poly("centre"), SC.G.W_CENTRE)]
    rows = {}
    # angle table extended past TRIG-STOPS2's -48 deg end to read where a soft block would stop (the sear's room ends
    # at the spring leg's reach, REACH; today -48.5 deg)
    ang = np.concatenate([S2.ANG, np.arange(-48.25, -60.01, -0.25)]) if ext else S2.ANG
    for s, dphi in picks:
        blk, D, t = block(s, dphi)
        key = f"s{s:.1f}_dphi{dphi}"
        rr = []
        for Ec in Es:
            R = S2.ring() if s == 0.0 else BK.block_ring(S2.ring(), D)
            law = S2.law(R, Bl, Ec, angles=ang)
            row = {"E_c_MPa": Ec}
            for ld in ("408.0", "600.0"):
                r = S2.at_energy(law, SC.S2J["design_energy_J"][ld] * BK.F_E)
                if r.get("F_N"):
                    r["u_tooth"] = round(rb * r["F_N"] / BK.LIM[ld]["tooth"], 3)
                r["u_strain"] = round(r["strain"] / BK.LIM[ld]["strain"], 3)
                row[ld[:3]] = r
            rr.append(row)
            print(key, Ec, json.dumps(row), flush=True)
        rows[key] = {"REACH_deg": S2.REACH, "D": [round(D[0], 3), round(D[1], 3)], "t_load": round(t, 2), "rows": rr}
    if out is not None:
        out["stop"] = rows
    return rows


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "stop":
    # python pind_s15.py stop S DPHI E1,E2 [ext]: one pick and a few moduli per process (up to four side by side);
    # each writes scratch/s15/stop_<S>_<DPHI>_<Es>.json, merged into pind_s15.json by "merge"
    s_, d_ = float(sys.argv[2]), int(sys.argv[3])
    Es = tuple(float(v) for v in sys.argv[4].split(","))
    ext = len(sys.argv) > 5 and sys.argv[5] == "ext"
    rows = stop(None, [(s_, d_)], Es, ext)
    (ROOT / f"scratch/s15/stop_{s_:.1f}_{d_}_{sys.argv[4]}.json").write_text(json.dumps(rows, indent=1) + "\n",
                                                                           encoding="utf-8", newline="\n")
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "merge":
    out = json.loads(OUT.read_text())
    out["stop"] = {}
    for f in sorted((ROOT / "scratch/s15").glob("stop_*.json")):
        for k, v in json.loads(f.read_text()).items():
            if k in out["stop"]:
                out["stop"][k]["rows"] += v["rows"]
            else:
                out["stop"][k] = v
    for v in out["stop"].values():
        v["rows"].sort(key=lambda r: r["E_c_MPa"])
    sp = ROOT / "scratch/s15/spring.json"
    if sp.exists():
        out["spring"] = json.loads(sp.read_text())
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


def spring(pins=((-211.0, 11.75), (-211.5, 12.25))):
    """Re-bent stock spring from a moved pin D (sear_session4's wire model and acceptance: preload for the 1.5 cocking
    balance, never below 28.13 N mm closing at the latch). Coil axis seated 0.3 mm off the pin along the legs' push
    (258.4 deg at the latch, sear_session4.json; re-used for the moved pin, assumed). Leg S1 length L scanned; the
    pick is the L whose latch closing and closing curve over 0 .. -5 deg are nearest today's (39.16 N mm)."""
    import sear_session4 as S4
    u = (math.cos(math.radians(258.4)), math.sin(math.radians(258.4)))
    off = (S4.DI_STOCK - S4.PIN_D_NEW) / 2
    pd0 = (S4.PD0[0] + off * u[0], S4.PD0[1] + off * u[1])
    rows0 = S4.track(S4.LEG, pd0)
    fin0, cur0 = S4.tune(S4.STOCK, rows0, S4.balance_T0(S4.STOCK, rows0))
    ref = {c["sear_deg"]: c["closing_Nmm"] for c in cur0}
    res = {"today": {"pin_D": list(PIN_D0), "coil_axis": [round(v, 3) for v in pd0], "L": S4.LEG, **fin0}, "moved": {}}
    print("today", fin0, flush=True)
    for pin in pins:
        pd = (pin[0] + off * u[0], pin[1] + off * u[1])
        for L in np.arange(8.5, 10.01, 0.25):
            rows = S4.track(float(L), pd)
            if not rows or not any(r["sear_deg"] == 0.0 for r in rows) or rows[-1]["sear_deg"] > -31.0:
                print(pin, L, "no contact over the latch-to-cocking range", flush=True)
                continue
            fin, cur = S4.tune(S4.STOCK, rows, S4.balance_T0(S4.STOCK, rows))
            # the other way round: preload for today's latch closing, what cocking balance is left
            s0 = next(r for r in rows if r["sear_deg"] == 0.0)
            same, _ = S4.tune(S4.STOCK, rows, fin0["latch_closing_Nmm"] / s0["ratio"])
            fin["at_today_latch_closing"] = {k: same[k] for k in ("latch_closing_Nmm", "cocking_worst", "sigma_over_Rm")}
            dev = [round(c["closing_Nmm"] / ref[c["sear_deg"]] - 1, 3) for c in cur
                   if c["sear_deg"] in ref and -5.0 <= c["sear_deg"] <= 0.0]
            fin["closing_dev_0_to_-5"] = [min(dev), max(dev)] if dev else None
            short = S4.track(float(L) - S4.LEG_TOL, pd)
            fin["reach_shortest_leg_deg"] = short[-1]["sear_deg"] if short else None
            key = "pin(%.2f,%.2f)_L%.1f" % (pin[0], pin[1], L)
            res["moved"][key] = {"pin_D": list(pin), "coil_axis": [round(v, 3) for v in pd], "L": float(L), **fin}
            print(key, json.dumps({k: fin[k] for k in ("latch_closing_Nmm", "cocking_worst", "sigma_over_Rm", "reach_deg",
                  "reach_shortest_leg_deg", "installed_included_deg", "free_included_deg", "S2_deg", "closing_dev_0_to_-5", "at_today_latch_closing")}), flush=True)
    return res


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "spring":
    r = spring()
    (ROOT / "scratch/s15/spring.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
