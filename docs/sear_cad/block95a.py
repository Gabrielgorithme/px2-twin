"""SEAR-CAD session 13, first concept for a 95A-only sear stop that keeps Gabriel's sear as saved: a keyed TPU block.

The tooth (R3.30 hollow) still meets the same R3.25 front face, but the Ø3 dowel moves back, away from the tooth, so the
TPU column under the tooth grows from 2.15 mm to t_load. The block is the hull of the front circle and a 1.0 mm TPU
ring round the moved dowel, keyed against turning by the mid-plate pocket (session 12's idea, moved with it).

Stop law: TRIG-STOPS2's ring law (Winkler layer, the bench test 0b modulus E_c) with the local wall of each radius
replaced by the straight TPU column from the front face to the moved dowel's surface. ESTIMATE: for columns thicker than
the contact width a Winkler layer under-reads the stiffness (half-space behaviour), so this over-states the gain; a 3D
hyperelastic FE (CalculiX) must confirm before any CAD.
Room: TRIG-STOPS' environment (Tensioner, pin C, nut sweep, trigger sweep) + design S's coil on pin D (scan_od8), the
sear's sweep from the latch to the stop; leg S1 is in another plane (y +3.65..+4.85).

    python docs/sear_cad/block95a.py   -> docs/sear_cad/block95a.json
Labels: geometry simulated (2D, Run 1 environment, to be re-read from Gabriel's CAD); law estimate; E_c band from
tpu95a_band.json (sourced datasheets, assumed spread, estimated calibration); tooth rate simulated (0.4592 MPa/N).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import MultiPoint, Point
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in ("docs/sear_chk", "docs/trig_stops", "docs/trigger_hw", "docs/trig_stops2"):
    sys.path.insert(0, str(ROOT / p))

F_E = 1.0040437560960789
LIM = {"408.0": {"tooth": 369.8, "strain": 0.40}, "600.0": {"tooth": 460.0, "strain": 0.60}}
TPU_RING = 1.0          # TPU kept round the moved dowel
CLEAR = 0.3             # to every neighbour


def block_ring(R, D):
    """R: S2.ring() (front circle centre R.c, radius R.R_o). Local wall = column from the front face to dowel D's surface."""
    P = np.c_[R.c[0] + R.R_o * R.cos, R.c[1] + R.R_o * R.sin]
    tw = np.hypot(P[:, 0] - D[0], P[:, 1] - D[1]) - 1.5
    R.tw = np.maximum(tw, 0.3)
    R.t = float(min(R.tw.max(), R.R_o))           # interference never deeper than the front radius
    R.r = np.linspace(R.R_o - R.t, R.R_o, len(R.r))
    return R


def main():
    import sear_chk as SC
    import sear_lobe_scan as SL
    from shapely import affinity
    S2 = SC.S2
    rb = json.loads((HERE / "tooth3d_rb_R0.5_n8.json").read_text())["per_N_of_total_stop_force"]["tooth"]
    E = SL.env_all()
    E.pop("spring_coil"); E.pop("spring_leg_sweep")
    E["coil_designS"] = Point(-208.06, 11.71).buffer(3.0, 64)
    B = [(SC.poly("cheek_m"), SC.G.W_CHEEK), (SC.poly("centre"), SC.G.W_CENTRE)]
    R0 = S2.ring()
    C = tuple(R0.c)
    sweep = unary_union([affinity.rotate(SC.poly("centre"), -a, origin=SC.G.PS) for a in np.arange(0.0, -41.5, -0.5)]
                        + [affinity.rotate(SC.poly("cheek_m"), -a, origin=SC.G.PS) for a in np.arange(0.0, -41.5, -0.5)])
    # load direction at the stop (54.3, deepest of 408 N) on today's sleeve
    r54 = S2.at_energy(S2.law(R0, B, 54.3), SC.S2J["design_energy_J"]["408.0"] * F_E)
    from ring_law import load, place
    st = load(R0, [(place(g, SC.G.PS, r54["deepest_deg"]), w) for g, w in B], SC.G.PS, 54.3, S2.KB)
    fx, fz = st["F_vec_N"]
    back = math.degrees(math.atan2(fz, fx))        # force on the sear points away from the sleeve; dowel moves along -F_sleeve
    print("force on sear dir", round(back, 1), "deg; strain", st["strain"], flush=True)
    front = Point(C).buffer(R0.R_o, 128)
    cands = []
    for s in np.arange(0.4, 4.01, 0.2):
        for dphi in range(-60, 61, 10):
            ang = math.radians(back + 180.0 + dphi)     # opposite the force on the sear = the way the sear pushes the block
            D = (C[0] + s * math.cos(ang), C[1] + s * math.sin(ang))
            blk = MultiPoint(list(front.exterior.coords) + list(Point(D).buffer(1.5 + TPU_RING, 64).exterior.coords)).convex_hull
            cl = {k: round(blk.distance(g), 3) for k, g in E.items()}
            rear = blk.difference(Point(C).buffer(R0.R_o + 0.05, 128))
            cl["sear_sweep_rear"] = round(rear.distance(sweep), 3) if not rear.is_empty else 9.0
            if min(cl.values()) < CLEAR:
                continue
            R = block_ring(S2.ring(), D)
            cands.append({"D": [round(D[0], 3), round(D[1], 3)], "s": round(float(s), 2), "dphi": dphi,
                          "t_min_front": round(float(R.tw[np.argmax(R.cos * math.cos(ang) + R.sin * math.sin(ang) < -0.99)]), 2),
                          "t_toward_sear": round(float(R.tw[np.argmin(R.cos * math.cos(ang) + R.sin * math.sin(ang))]), 2),
                          "clear": cl, "block_area_mm2": round(blk.area, 1)})
    cands.sort(key=lambda c: -c["t_toward_sear"])
    print(len(cands), "candidates; best", json.dumps(cands[:3]), flush=True)
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "force_dir_deg": round(back, 1), "today_54.3": r54,
           "candidates_top": cands[:8], "rows": {}}
    picks = cands[:1] + [c for c in cands if c["s"] <= 0.41][:1]
    for c in picks:
        key = "D(%.2f,%.2f)" % tuple(c["D"])
        rows = []
        for Ec in (16.4, 30.0, 43.1, 77.0, 111.0):
            law = S2.law(block_ring(S2.ring(), c["D"]), B, Ec)
            row = {"E_c_MPa": Ec}
            for ld in ("408.0", "600.0"):
                r = S2.at_energy(law, SC.S2J["design_energy_J"][ld] * F_E)
                if r.get("F_N"):
                    r["u_tooth"] = round(rb * r["F_N"] / LIM[ld]["tooth"], 3)
                r["u_strain"] = round(r["strain"] / LIM[ld]["strain"], 3)
                row[ld[:3]] = r
            rows.append(row)
            print(key, json.dumps(row), flush=True)
        out["rows"][key] = {"candidate": c, "rows": rows}
    (HERE / "block95a.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
