"""TENS-ROOT: hand check of the wing plate at the FE's wing peak (the empty end of the knob slot), per kN of cable.

Independent of the FE: the wing plate (z 12.9..18.0, t 5.1, outline and slot from docs/tens_opt/wing_geom.py) is cut
by straight lines through the FE peak point P (on the slot wall at the slot's empty end) at every angle; for each cut
the piece that holds the knob's bearing wall is a free body loaded by the cable resultant F (in plane, direction d,
at the knob centre K, height z 20.0 = 4.55 above the wing mid-plane 15.45). On the net section (the cut's material
segments) the nominal stress at P is
    sigma_P = | N / A + Mz (s_P - s_G) / I |  +  6 |Mb| / (sum(w) t^2)
(axial + in-plane bending at P, plus the cable-height couple's plate bending, taken additive: an upper-side nominal).
The critical cut is the angle with the largest sigma_P. FE peak / nominal = the effective stress concentration of the
slot end, compared with Peterson's for a semicircular slot end (about 1.5-2.5): a ratio in that band says the FE
peak is a real notch stress, not a singularity.

    python docs/tens_root/wing_hand.py   -> docs/tens_root/wing_hand.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import split

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT / "docs" / "tens_opt"))
import wing_geom as W  # noqa: E402

T, H = 5.1, 20.0 - 15.45
# knob K, cable directions (TENS-OPT), FE wing peak P (fe_runs.jsonl, finest level) and FE per kN (brace, rear stop)
CASES = {
    "a (today wing)": dict(geo="today", K=W.A, d={"brace": (0.7213, 0.6926), "rear stop": (0.8826, 0.4701)},
                           P=(-194.97, 28.48), fe={"brace": 255.0, "rear stop": 226.3}),
    "c (new wing, N4)": dict(geo="new", K=W.C, d={"brace": (0.7703, 0.6377), "rear stop": (0.9334, 0.3588)},
                             P=(-203.63, 39.76), fe={"brace": 300.9, "rear stop": 273.2}),
    # TENS-ROOT2: the wing grown to R9.45 about the leg end (fe_runs2.jsonl: brace WLf L2; rear stop WLf L1, the
    # leg-end peak there, at L2 the rear-stop wing peak is elsewhere, at the root line)
    "c (WL wing, TENS-ROOT2)": dict(geo="WL", K=W.C, d={"brace": (0.7703, 0.6377), "rear stop": (0.9334, 0.3588)},
                                    P=(-203.63, 39.76), fe={"brace": 240.7, "rear stop": 209.3}),
}


def plate(geo):
    if geo == "today":
        o, s = W.today_outline()
    elif geo == "WL":  # TENS-ROOT2: nose R9.45 about the leg end L, R7.45 about F and C
        o, s = W.new_outline((7.45, 7.45, 9.45))
    else:
        o, s = W.new_outline()
    return o.difference(s), s


def cut(poly, K, d, P, phi):
    e = np.array([math.cos(phi), math.sin(phi)])
    P = np.asarray(P)
    line = LineString([tuple(P - 60 * e), tuple(P + 60 * e)])
    bear = Point(np.asarray(K) + 3.2 * np.asarray(d))  # just past the slot wall the shank bears on
    pieces = [g for g in split(poly, line).geoms]
    fb = pieces  # the piece nearest the bearing point (at C, the dog-leg corner, the wall is up to 1 mm past R3.2)
    if len(pieces) < 2 or not fb:
        return None
    fb = min(fb, key=lambda g: g.distance(bear))
    if fb.area > 0.8 * poly.area:  # the cut must separate the knob's piece from the root
        return None
    segs = line.intersection(poly.buffer(1e-6))
    segs = [g for g in getattr(segs, "geoms", [segs]) if g.length > 0.05 and g.distance(fb) < 1e-3]
    if not segs:
        return None
    s_of = lambda q: float((np.asarray(q) - P) @ e)
    iv = [sorted(s_of(c) for c in g.coords) for g in segs]
    w = sum(b - a for a, b in iv)
    sG = sum((b * b - a * a) / 2 for a, b in iv) / w
    I = T * sum(((b - sG) ** 3 - (a - sG) ** 3) / 3 for a, b in iv)
    n = np.array([-e[1], e[0]])
    if (np.asarray(fb.centroid.coords[0]) - P) @ n < 0:
        n = -n  # outward from the root side, into the free body
    F = 1000.0 * np.asarray(d) / math.hypot(*d)
    G = P + sG * e
    r = np.asarray(K) - G
    Nf = F @ n
    Mz = r[0] * F[1] - r[1] * F[0]
    Mvec = H * np.array([-F[1], F[0]])  # (0, 0, H) x F, in-plane components
    Mb = Mvec @ e
    s_ax = Nf / (w * T)
    s_ip = Mz * (0.0 - sG) / I  # P is at s = 0 on the cut
    s_pb = 6 * abs(Mb) / (w * T * T)
    # the sign of the bending term at P is not tracked: the larger of axial +/- bending (upper side)
    sP = max(abs(s_ax + s_ip), abs(s_ax - s_ip)) + s_pb
    return dict(phi_deg=round(math.degrees(phi), 1), net_w=round(w, 2), axial=round(s_ax, 1),
                in_plane_at_P=round(abs(s_ip), 1), plate_bending=round(s_pb, 1), sigma_P=round(sP, 1),
                segments=[[round(a, 2), round(b, 2)] for a, b in iv])


def main():
    out = {}
    for lab, c in CASES.items():
        poly, slot = plate(c["geo"])
        out[lab] = {"P_to_slot_wall_mm": round(slot.exterior.distance(Point(c["P"])), 2)}
        for dn, d in c["d"].items():
            best = None
            for k in range(180):
                r = cut(poly, c["K"], d, c["P"], math.radians(k))
                if r and (best is None or r["sigma_P"] > best["sigma_P"]):
                    best = r
            best["FE_per_kN"] = c["fe"][dn]
            best["FE_over_nominal"] = round(c["fe"][dn] / best["sigma_P"], 2)
            out[lab][dn] = best
            print(lab, dn, best)
    (HERE / "wing_hand.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
