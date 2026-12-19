"""SEAR-CAD A5: the close stop on the trigger halves, done properly.

SEAR-7075D's close_ear.py (copied here, constants unchanged: it already ran at v -1.00, latch 5.49, rest -1.55) found
the sear cheeks meeting the trigger halves at +9.43 deg at B(-205.10, 2.49) and a 0.30 mm pad bringing the stop to
7.71 deg. This script, per pad thickness d (the pad drawn 0.40 and the pads that give a measured latched gap of 0.35 /
0.45 mm after filing): closing angle, latched gap, and the pad's clearance to the sear plates over the coupled states
S1 / S2 / S3 (hook.py), nominal; the stacked rows use ONE stack for every clearance between trigger and sear, 0.276 mm
(design_point.STACK), and the RSS 0.107 beside it.

    python docs/sear_cad/close_cad.py     -> docs/sear_cad/close_cad.json
Labels: geometry simulated (2D, frame B, CAD read-backs), clearances simulated (2D sweeps), stack hand.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import close_ear as CE  # noqa: E402
import design_point as DP  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Point  # noqa: E402
from shapely.ops import nearest_points, unary_union  # noqa: E402

RSS = math.sqrt(2 * 0.05 ** 2 + 4 * 0.04 ** 2 + 2 * 0.008 ** 2)


def main():
    import hw_geom as H
    import hook as HK
    P = HK.sear_plates()
    C = unary_union([P["cheek_m"], P["cheek_p"]])
    S = unary_union(list(P.values()))
    Tt = H.trigger_faces()["-5.25"]
    Tt = max(getattr(Tt, "geoms", [Tt]), key=lambda g: g.area)
    rest, latch = DP.TH_REST, DP.A_LATCH
    Tr = affinity.rotate(Tt, -rest, origin=CE.PT)
    a_bare = CE.first_contact(C, Tr, latch - 1.0, 14.0, 0.01)
    a, b = nearest_points(affinity.rotate(C, -a_bare + 0.02, origin=CE.PS), Tr)
    cp = affinity.rotate(b, rest, origin=CE.PT)
    st = HK.states()
    st = {k: [v[0], [latch if k == "S1" else max(v[1][0], CE.A_LEG), latch]] for k, v in st.items()}
    st["S1"][0] = [rest, st["S1"][0][1]]
    st["S2"][0] = [rest, st["S2"][0][1]]
    out = {"_labels": __doc__.split("Labels:")[1].strip(), "latch_deg": latch, "rest_deg": rest, "bare_close_deg": a_bare,
           "contact_B": [round(cp.x, 3), round(cp.y, 3)], "stack_linear_mm": DP.STACK, "stack_bore_datum_mm": DP.STACK_BD, "stack_rss_mm": round(RSS, 3),
           "pads": {}}
    for d in (0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.55, 0.60, 0.65, 0.675, 0.70, 0.725, 0.75, 0.80):
        pad = Tt.buffer(d, 32).intersection(Point(cp.x, cp.y).buffer(1.5, 64)).difference(Tt)
        T2 = affinity.rotate(unary_union([Tt, pad]), -rest, origin=CE.PT)
        ac = CE.first_contact(C, T2, latch - 1.0, 14.0, 0.005)
        gap = float(affinity.rotate(C, -latch, origin=CE.PS).distance(T2))
        cl = {}
        for k, ((t0, t1), (a0, a1)) in st.items():
            best = 99.0
            for th in np.arange(t0, t1 + 0.01, 0.25):
                pr = affinity.rotate(pad, -th, origin=CE.PT)
                for aa in np.arange(a0, a1 + 0.01, 0.25):
                    best = min(best, float(pr.distance(affinity.rotate(S, -aa, origin=CE.PS))))
            cl[k] = round(best, 3)
        out["pads"][f"{d:.3f}"] = {"close_deg": ac, "close_minus_latch_deg": round(ac - latch, 3), "latched_gap_mm": round(gap, 3),
                                   "clear_nominal_mm": cl,
                                   "clear_minus_0.276_mm": {k: round(v - DP.STACK, 3) for k, v in cl.items()},
                                   "clear_minus_0.156_bore_datum_mm": {k: round(v - DP.STACK_BD, 3) for k, v in cl.items()},
                                   "clear_minus_rss_mm": {k: round(v - RSS, 3) for k, v in cl.items()},
                                   "clear_minus_latched_gap_mm": {k: round(v - gap, 3) for k, v in cl.items()}}
        print(d, json.dumps(out["pads"][f"{d:.3f}"]), flush=True)
    (HERE / "close_cad.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
