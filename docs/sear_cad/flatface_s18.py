"""SEAR-CAD session 18 (Gabriel 12-19 ~15:20, "Move coil + stiffer spring"): the sear-spring coil (pin D) moved ~3 mm
in the slider plates (session 18's pick B(-210.50, 12.25), 2.51 mm; spring_s18.py) and a stiffer stock torsion spring, so the stop block has
room for x1.25 at 98A's softest (42.3 MPa). Same machinery as session 17 (flatface_s17.py: real 0.3 mm clearances
to every neighbour and to the sear's own swing, a backer that survives, ONE block judged on both shots), with:
  - pin D's set (the OD 7 coil seated on the Ø3 pin: coil axis 0.6 mm off it along the legs' push) at the new place; the old pin D hole removed from the plates'
    holes (the hole moves; the read-back footprints carry no small holes there), the new Ø3 hole covered by the set;
  - the spring's S1 leg (wire Ø1.4 grown to R 0.7, length L from the new coil axis) swept over the sear's travel
    0 .. -48.5 deg added as an obstacle (conservative: the coil plane overlaps the loaded layers);
  - the room end stays -48.5 deg (not extended, though the longer leg reaches past it).
    python docs/sear_cad/flatface_s18.py bound   -> flatface_s18.json "bound" (flat face, free-thickness, real clearances)
Labels: room simulated (2D, session 15's read-back plates and environment); law estimate; 98A band sourced / estimate.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
for p in ("docs/trig_stops", "docs/trigger_hw"):
    sys.path.insert(0, str(ROOT / p))
import flatface_s17 as F  # noqa: E402
import pind_s15 as P  # noqa: E402

PIN_D1 = (-210.5, 12.25)
SPRING = {"d": 1.4, "D": 5.6, "n": 3.0, "Rm": 2100.0}     # stock d 1.4 x OD 7 x 3 turns, 180 deg (Amazon.fr B0CZYLVJ4M family; Rm assumed, 65Mn)
L_LEG = 9.4
PIN_DIA = 3.0
OUT = HERE / "flatface_s18.json"


def coil_axis(pin=None, sp=None):
    pin, sp = pin or PIN_D1, sp or SPRING
    u = (math.cos(math.radians(258.4)), math.sin(math.radians(258.4)))
    off = (sp["D"] - sp["d"] - PIN_DIA) / 2
    return (pin[0] + off * u[0], pin[1] + off * u[1])


def leg_sweep(L=None, sp=None):
    L, sp = L or L_LEG, sp or SPRING
    import sear_session4 as S4
    pd = coil_axis(sp=sp)
    rows = [r for r in S4.track(L, pd) if r["sear_deg"] >= F.REACH - 0.01]
    segs = [LineString([pd, (pd[0] + L * math.cos(math.radians(r["leg_deg"])),
                             pd[1] + L * math.sin(math.radians(r["leg_deg"])))]).buffer(sp["d"] / 2, 16) for r in rows]
    return unary_union(segs), rows[-1]["sear_deg"]


_setup17 = F.setup


def setup():
    SC, PS, base, sear0, pre = _setup17()
    PLs = P.plates()
    inner = None
    for g in PLs.values():
        sh = Polygon(g.exterior.coords)
        inner = sh if inner is None else inner.intersection(sh)
    holes = [Polygon(h.coords) for g in PLs.values() for h in g.interiors]
    kept = [h for h in holes if h.centroid.distance(Point(P.PIN_D0)) > 0.5]
    print("plate holes", len(holes), "kept", len(kept), flush=True)
    from shapely.geometry import box
    base["plates_outside_or_holes"] = box(-240, -20, -170, 40).difference(inner).union(unary_union(kept))
    base["pinD_set"] = Point(coil_axis()).buffer((SPRING["D"] + SPRING["d"]) / 2, 64).union(Point(PIN_D1).buffer(PIN_DIA / 2, 32))
    base["S1_leg_sweep"], reach = leg_sweep()
    print("leg tracked to", reach, flush=True)
    return SC, PS, base, sear0, pre


F.setup = setup

if __name__ == "__main__" and (sys.argv[1:2] or ["bound"])[0] == "bound":
    mode = sys.argv[1] if len(sys.argv) > 1 else "bound"
    out = json.loads(OUT.read_text()) if OUT.exists() else {}
    out["_labels"] = __doc__.split("Labels: ")[1].strip()
    out["pin_D"] = list(PIN_D1)
    out["spring"] = SPRING
    out["L_leg"] = L_LEG
    if mode == "bound":
        out["bound"] = F.bound(variants=(("real_b2.5", 2.5, F.CL, False), ("real_b3.0", 3.0, F.CL, False),
                                         ("real_b2.0", 2.0, F.CL, False)))
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


def quick(pin, L, b=2.5, thetas=np.arange(122.5, 142.51, 2.5)):
    """Fast joint-scan version of bound + block_rows for one pin (real clearances only, backer b): best free-thickness
    block (trapezoid rule, k = 1, both shots) at the soft end."""
    global PIN_D1, L_LEG
    PIN_D1, L_LEG = pin, L
    SC, PS, base, sear0, pre = setup()
    obst = unary_union(list(base.values()) + [pre.buffer(-0.02).simplify(0.005)])
    rs = np.arange(4.0, 12.01, 0.25)
    E = F.E98["soft_gent"]
    best = None
    for th in thetas:
        t0 = F.depth_profile(PS, obst, float(th), rs) - b
        for i in range(len(rs)):
            for j in range(i + 3, len(rs) + 1):
                tt, rr = t0[i:j], rs[i:j]
                if (tt <= 0.3).any():
                    break
                I2 = float(np.trapezoid(rr ** 2 / tt, rr))
                m = min(0.5 * E * 8.1 * min(c * float(np.min(tt / rr)), math.sin(F.ROOM)) ** 2 * I2 / U
                        for c, U in ((0.40, F.U408), (0.60, F.U600)))
                if best is None or m > best[0]:
                    best = (round(m, 3), float(th), float(rr[0]), float(rr[-1]))
    return best


def block_rows(pin=None):
    """The real block of the best bound variant: rubber t(r) = k (depth(r) - b) at every radius of the span (the printed
    back follows the room; the backer follows the back), the law integrated on that profile at every 98A modulus and
    both shots: strain, deepest angle, force, moment; the energy ratios at the soft end."""
    out = json.loads(OUT.read_text())
    SC, PS, base, sear0, pre = setup()
    obst = unary_union(list(base.values()) + [pre.buffer(-0.02).simplify(0.005)])
    rows = {}
    for tag, B in out["bound"].items():
        rs = np.arange(B["r1"], B["r2"] + 1e-9, 0.25)
        dep = F.depth_profile(PS, obst, B["theta_deg"], rs)
        t = B["k_of_room"] * (dep - B["backer_mm"])
        I2 = float(np.trapezoid(rs ** 2 / t, rs))
        d = {"r": [round(float(v), 2) for v in rs], "t": [round(float(v), 3) for v in t], "backer_mm": B["backer_mm"]}
        for name, E in F.E98.items():
            d[name] = {"E_c_MPa": E}
            for lab, U, cap in (("408", F.U408, 0.40), ("600", F.U600, 0.60)):
                s = math.sqrt(2.0 * U / (E * 8.1 * I2))
                e = rs * s / t
                smax = min(cap * float(np.min(t / rs)), math.sin(F.ROOM))
                d[name][lab] = {"strain_max": round(float(e.max()), 3),
                                "deepest_deg": round(F.A0 - math.degrees(math.asin(min(s, 1.0))), 2),
                                "F_N": round(E * 8.1 * float(np.trapezoid(e, rs)), 1),
                                "M_Nmm": round(E * 8.1 * float(np.trapezoid(e * rs, rs)), 1),
                                "ratio": round(0.5 * E * 8.1 * smax * smax * I2 / U, 3)}
        rows[tag] = d
        print(tag, json.dumps({n: {l: d[n][l] for l in ("408", "600")} for n in ("soft_gent", "stiff_gent", "stiff_secant")}), flush=True)
    out["blocks"] = rows
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "quick":
    # python flatface_s18.py quick X Y L  -> one line (scratch/s18/quick_<X>_<Y>.json)
    x, y, L = (float(v) for v in sys.argv[2:5])
    if len(sys.argv) > 5:
        PIN_DIA = float(sys.argv[5])
    r = quick((x, y), L)
    print("quick", x, y, L, r, flush=True)
    (ROOT / f"scratch/s18/quick_{x}_{y}.json").write_text(json.dumps({"pin": [x, y], "L": L, "pin_dia": PIN_DIA, "best": r}) + "\n",
                                                          encoding="utf-8", newline="\n")
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "blocks":
    block_rows()


def pick(variant="real_b2.5"):
    """The drawn block of `variant` for the FE and the card: face line, lug (session 17's rule: the smallest sector
    behind the face that joins the sear, swept rest -> room end clear of every neighbour by 0.3 mm), the rubber
    profile, backer, clearances; backer bending (hand, session 17's simply supported bar) at every modulus."""
    out = json.loads(OUT.read_text())
    B, blk = out["bound"][variant], out["blocks"][variant]
    SC, PS, base, sear0, pre = setup()
    r, t = blk["r"], blk["t"]
    F.BACKERS["bar"] = B["backer_mm"]
    ev = F.evaluate(SC, PS, base, sear0, pre, B["theta_deg"], r[0], r[-1], t[0], t[-1], "bar", 8.1)
    pk = {"variant": variant, "theta_deg": B["theta_deg"], "r1": r[0], "r2": r[-1], "t1": t[0], "t2": t[-1],
          "t_profile": t, "backer_mm": B["backer_mm"], "beta_deg": ev["beta_deg"] if ev else None,
          "key": "p%.2f_%.2f_th%.1f_r%.2f-%.2f" % (PIN_D1[0], PIN_D1[1], B["theta_deg"], r[0], r[-1])}
    if ev:
        pk["clear_block_linear_approx"] = ev["clear_block"]
        pk["clear_lug_sweep"] = ev["clear_lug_sweep"]
    H = r[-1] - r[0]
    pk["backer_bending_MPa"] = {n: {ld: F.backer_bending(blk[n][ld]["F_N"], B["backer_mm"], H) for ld in ("408", "600")}
                                for n in F.E98}
    out["pick"] = pk
    print(json.dumps(pk, indent=0)[:2500], flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "pick":
    pick()
