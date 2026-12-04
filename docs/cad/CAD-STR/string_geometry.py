"""CAD-STR: full line/arc paths of every PX2 string and cable, from docs/cad/CAD-A3/string_paths.py (frame B, mm).

string_paths.py holds the inputs (cam pitch outline, poses, knob positions, throats, tail) and the lengths; this module
expands them into the complete chain of true lines and arcs that the SolidWorks builder (sw_build_strings.py) draws.
Every chain is checked here against string_paths.py's lengths before anything is drawn.

Parts (one per string and per cable, per pose):
    <Pose>PrimaryString_ext   one sketch plane z_primary: main chain throat(-y) -> centre -> throat(+y), two eyes
    <Pose>Cable{P,M}_ext      plane z_cable: span from the knob throat, R11 wrap, lead, H1 eye;
                              plane z_knob: the knob eye (the 1.2 mm step is taken at the knob throat, as CAD-A3)

Coordinates written to the JSON are the part's own (= PX2 world in that configuration): B for Load, B shifted by
PRELOAD_DX in x for Preload (PX2's Preload world, CAD-A3 change log).

    python docs/cad/CAD-STR/string_geometry.py [knob_key]   -> docs/cad/CAD-STR/string_geometry.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "CAD-A3"))
import string_paths as sp  # noqa: E402

PRELOAD_DX = -231.72384  # PX2 Preload world x = B x + this (LeftCam origin -302.22864 vs axle -70.5048), cad_read
ang = sp.ang


def unit(a, b):
    d = math.dist(a, b)
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


def L(p0, p1):
    return {"k": "L", "p0": list(p0), "p1": list(p1)}


def A(c, r, p0, p1, ccw):
    return {"k": "A", "c": list(c), "r": r, "p0": list(p0), "p1": list(p1), "ccw": bool(ccw)}


def seg_len(s):
    if s["k"] == "L":
        return math.dist(s["p0"], s["p1"])
    return sp.arc_len(s["r"], ang(s["c"], s["p0"]), ang(s["c"], s["p1"]), s["ccw"])


def mirror_y(s):
    m = lambda p: [p[0], -p[1]]
    if s["k"] == "L":
        return L(m(s["p0"]), m(s["p1"]))
    return A(m(s["c"]), s["r"], m(s["p0"]), m(s["p1"]), not s["ccw"])


def reverse(s):
    if s["k"] == "L":
        return L(s["p1"], s["p0"])
    return A(s["c"], s["r"], s["p1"], s["p0"], not s["ccw"])


def eye(throat, centre, r, wrap_ccw):
    """Eye loop: leg throat -> tangent, wrap round the far side of (centre, r), leg back to the throat."""
    t_ccw = sp.tangent_from_point(throat, centre, r, True)
    t_cw = sp.tangent_from_point(throat, centre, r, False)
    for t0, t1 in ((t_ccw, t_cw), (t_cw, t_ccw)):  # the assignment that makes legs and wrap tangent
        segs = [L(throat, t0), A(centre, r, t0, t1, wrap_ccw), L(t1, throat)]
        if not check_chain(segs):
            return segs
    raise ValueError("no tangent eye")


def ccw_tangent(c1, r1, c2, r2):
    """Line leaving circle 1 and arriving on circle 2, both wrapped counter-clockwise (centres on the line's left)."""
    D = (c2[0] - c1[0], c2[1] - c1[1]); dist = math.hypot(*D); dr = r2 - r1
    t = math.sqrt(dist ** 2 - dr ** 2); a = math.atan2(D[1], D[0]) - math.atan2(dr, t)
    d = (math.cos(a), math.sin(a)); n = (-d[1], d[0])
    return (c1[0] - r1 * n[0], c1[1] - r1 * n[1]), (c2[0] - r2 * n[0], c2[1] - r2 * n[1])


def leave_point(c10, post, a0):
    """string_paths.primary's leave point on R10 (tail tangent, 19.82 long, throat 12.0 from the post centre)."""
    def f(a):
        Lp = (c10[0] + 10 * math.cos(a), c10[1] + 10 * math.sin(a)); t = (-math.sin(a), math.cos(a))
        Th = (Lp[0] + sp.TAIL * t[0], Lp[1] + sp.TAIL * t[1])
        return math.dist(Th, post) - sp.THROAT_POST, Lp, Th
    lo, hi = a0 + 1.2, a0 + 1.8
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if f(lo)[0] * f(mid)[0] <= 0:
            hi = mid
        else:
            lo = mid
    _, Lp, Th = f(0.5 * (lo + hi))
    return Lp, Th


def primary_half(pose_name):
    """+y half, from the centre plane to the eye throat, plus the +y eye (B, mm)."""
    pose = sp.POSES[pose_name]
    out = [(k, r, c and sp.to_b(c, pose), s and sp.to_b(s, pose), e and sp.to_b(e, pose)) for k, r, c, s, e in sp.OUTLINE]
    c8 = out[0][2]
    segs = []
    if pose_name == "Load":
        K = (pose["string_x"], pose["kink_y"])
        T = min((sp.tangent_from_point(K, c8, 8.0, True), sp.tangent_from_point(K, c8, 8.0, False)), key=lambda q: q[1])
        d2 = unit(K, T)
        th = math.acos(d2[1]); rb = pose["bend_r"]; tcut = rb * math.tan(th / 2)
        P1 = (K[0], K[1] - tcut); P2 = (K[0] + tcut * d2[0], K[1] + tcut * d2[1])
        turn_ccw = d2[0] < 0  # heading +y, turning towards -x is counter-clockwise
        cb = (P1[0] + (-rb if turn_ccw else rb), P1[1])
        segs += [L((K[0], 0.0), P1), A(cb, rb, P1, P2, turn_ccw), L(P2, T)]
    else:
        T = (c8[0] + 8.0, c8[1])
        segs += [L((T[0], 0.0), T)]
    # the pitch outline rebuilt exactly from its centres and radii (string_paths' junction points are 4-decimal CAD
    # reads, 1e-5 rad off tangent): R8 -> common tangent -> R6 -> common tangent -> R33 -> R10 (internally tangent)
    c6, c33, c10 = out[2][2], out[4][2], out[5][2]
    a1, b1 = ccw_tangent(c8, 8.0, c6, 6.0)
    a2, b2 = ccw_tangent(c6, 6.0, c33, 33.0)
    # R10 internally tangent to R33: its centre exactly 33 - 10 from R33's (the 4-decimal reads give 23.000045)
    u = unit(c33, c10); J = (c33[0] + 33.0 * u[0], c33[1] + 33.0 * u[1]); c10 = (c33[0] + 23.0 * u[0], c33[1] + 23.0 * u[1])
    segs += [A(c8, 8.0, T, a1, True), L(a1, b1), A(c6, 6.0, b1, a2, True), L(a2, b2), A(c33, 33.0, b2, J, True)]
    res = sp.primary(pose_name)
    Lv, Th = leave_point(c10, sp.to_b(sp.POST_C, pose), ang(c10, J))
    segs += [A(c10, 10.0, J, Lv, True), L(Lv, Th)]
    post = sp.to_b(sp.POST_C, pose)
    # the eye wraps the post in the sense the tail arrives with (cord comes in along the tail and goes round)
    tail = unit(Lv, Th)
    wrap_ccw = (tail[0] * (post[1] - Th[1]) - tail[1] * (post[0] - Th[0])) > 0
    return segs, eye(Th, post, sp.POST_R, wrap_ccw), res


def primary_part(pose_name):
    half, eye_p, res = primary_half(pose_name)
    neg = [reverse(mirror_y(s)) for s in reversed(half)]
    # join the two centre lines into one line through the centre plane
    c_neg, c_pos = neg[-1], half[0]
    main = neg[:-1] + [L(c_neg["p0"], c_pos["p1"])] + half[1:]
    eye_m = [mirror_y(s) for s in eye_p]
    z = sp.POSES[pose_name]["z_primary"]
    return {"sketches": [{"name": "Path_Main", "z": z, "segs": main},
                         {"name": "Path_EyePlus", "z": z, "segs": eye_p},
                         {"name": "Path_EyeMinus", "z": z, "segs": eye_m}],
            "check": {"Lp_drawn_half": res["Lp_drawn"], "fixed_to_throat": res["fixed_to_throat"],
                      "eye_loop": res["eye_loop"]}}


def cable_part(pose_name, knob, side):
    pose = sp.POSES[pose_name]; sg = 1 if side == "+y" else -1
    res = sp.cable(pose_name, knob, side)
    Ax = (pose["axle"][0], sg * pose["axle"][1]); H = sp.to_b(sp.R8_C, pose, sg)
    S, F = tuple(res["tangent"]), tuple(res["fixed_point"])
    Kt = (knob[0] + sp.THROAT_KNOB * unit(knob, S)[0], knob[1] + sp.THROAT_KNOB * unit(knob, S)[1])
    d = unit(knob, S)
    w_ccw = ((S[0] - Ax[0]) * d[1] - (S[1] - Ax[1]) * d[0]) > 0
    u = unit(H, F); Ht = (H[0] + sp.THROAT_H1 * u[0], H[1] + sp.THROAT_H1 * u[1])
    span = [L(Kt, S), A(Ax, sp.R11, S, F, w_ccw), L(F, Ht)]
    lead = unit(F, Ht)
    h_ccw = (lead[0] * (H[1] - Ht[1]) - lead[1] * (H[0] - Ht[0])) > 0
    k_in = unit(S, Kt)
    k_ccw = (k_in[0] * (knob[1] - Kt[1]) - k_in[1] * (knob[0] - Kt[0])) > 0
    return {"sketches": [{"name": "Path_Span", "z": pose["z_cable"], "segs": span},
                         {"name": "Path_EyeH1", "z": pose["z_cable"], "segs": eye(Ht, H, 8.0, h_ccw)},
                         {"name": "Path_EyeKnob", "z": pose["z_knob"], "segs": eye(Kt, knob, sp.KNOB_R, k_ccw)}],
            "check": {"knobcentre_to_fixedpoint": res["knobcentre_to_fixedpoint"],
                      "knobcentre_to_cam_throat": res["knobcentre_to_cam_throat"],
                      "cam_eye_loop": res["cam_eye_loop"], "knob_eye_loop": res["knob_eye_loop"]}}


def check_chain(segs, tol=1e-9):
    """Consecutive segments join, and every joint is tangent (except where the path is an eye's closing corner)."""
    bad = []
    for a, b in zip(segs, segs[1:]):
        if math.dist(a["p1"], b["p0"]) > tol:
            bad.append(("gap", a["p1"], b["p0"]))
        ta, tb = tangent_at(a, 1), tangent_at(b, 0)
        if abs(ta[0] * tb[1] - ta[1] * tb[0]) > 1e-7 or ta[0] * tb[0] + ta[1] * tb[1] < 0:
            bad.append(("kink", a["p1"]))
    return bad


def tangent_at(s, end):
    if s["k"] == "L":
        return unit(s["p0"], s["p1"])
    p = s["p1"] if end else s["p0"]; c = s["c"]
    r = (p[0] - c[0], p[1] - c[1]); n = math.hypot(*r)
    return (-r[1] / n, r[0] / n) if s["ccw"] else (r[1] / n, -r[0] / n)


def shift(segs, dx):
    o = []
    for s in segs:
        t = dict(s)
        for k in ("p0", "p1", "c"):
            if k in t:
                t[k] = [t[k][0] + dx, t[k][1]]
        o.append(t)
    return o


def build(knob_key="b"):
    kp, km = sp.KNOBS[knob_key]
    parts = {}
    for pose in ("Load", "Preload"):
        parts[f"{pose}PrimaryString_ext"] = primary_part(pose)
        parts[f"{pose}CableP_ext"] = cable_part(pose, kp, "+y")
        parts[f"{pose}CableM_ext"] = cable_part(pose, km, "-y")
    for name, p in parts.items():
        dx = PRELOAD_DX if name.startswith("Preload") else 0.0
        for sk in p["sketches"]:
            sk["len"] = sum(seg_len(s) for s in sk["segs"])
            assert not check_chain(sk["segs"]), (name, sk["name"], check_chain(sk["segs"]))  # joined and tangent
            for g in sk["segs"]:  # arc ends on the radius (SolidWorks refuses an arc whose ends are not)
                assert g["k"] == "L" or max(abs(math.dist(g["c"], g[e]) - g["r"]) for e in ("p0", "p1")) < 1e-9, (name, g)
            sk["segs"] = shift(sk["segs"], dx)
        p["config"] = name.split("Primary")[0].split("Cable")[0]
    return parts


def lengths(parts):
    """String lengths in STR-03 section 8's conventions, from the drawn segments."""
    out = {}
    for name, p in parts.items():
        sk = {s["name"]: s for s in p["sketches"]}
        if "Primary" in name:
            main = sk["Path_Main"]["segs"]; n = len(main)
            half = main[n // 2:]  # centre line is main[n//2]; half of it belongs to each side
            c = half[0]
            lp = math.dist([c["p0"][0], 0.0], c["p1"]) + sum(seg_len(s) for s in half[1:-2])
            out[name] = {"Lp_half": lp, "fixed_to_throat": seg_len(half[-2]) + seg_len(half[-1]),
                         "eye_loop": sk["Path_EyePlus"]["len"], "finished_with_eyes": sk["Path_Main"]["len"]
                         + sk["Path_EyePlus"]["len"] + sk["Path_EyeMinus"]["len"]}
        else:
            span = sk["Path_Span"]["segs"]
            t = seg_len(span[0]) + sp.THROAT_KNOB + seg_len(span[1])
            out[name] = {"knob_centre_to_fixed_point": t, "knob_centre_to_H1_throat": t + seg_len(span[2]),
                         "H1_eye_loop": sk["Path_EyeH1"]["len"], "knob_eye_loop": sk["Path_EyeKnob"]["len"]}
    return out


if __name__ == "__main__":
    key = sys.argv[1] if len(sys.argv) > 1 else "b"
    parts = build(key)
    lens = lengths(parts)
    for name, p in parts.items():  # the drawn chains reproduce string_paths.py exactly
        c, l = p["check"], lens[name]
        if "Primary" in name:
            pairs = [(l["Lp_half"], c["Lp_drawn_half"]), (l["fixed_to_throat"], c["fixed_to_throat"]),
                     (l["eye_loop"], c["eye_loop"])]
        else:
            pairs = [(l["knob_centre_to_fixed_point"], c["knobcentre_to_fixedpoint"]),
                     (l["knob_centre_to_H1_throat"], c["knobcentre_to_cam_throat"]),
                     (l["H1_eye_loop"], c["cam_eye_loop"]), (l["knob_eye_loop"], c["knob_eye_loop"])]
        assert all(abs(a - b) < 0.005 for a, b in pairs), (name, pairs)  # exact tangents vs 4-decimal reads
        p["check_diff_mm"] = [round(a - b, 6) for a, b in pairs]
    (HERE / "string_geometry.json").write_text(json.dumps({"knobs": key, "preload_dx": PRELOAD_DX, "parts": parts,
                                                           "lengths": lens}, indent=1), encoding="utf-8", newline="\n")
    for k, v in lens.items():
        print(k, {a: round(b, 3) for a, b in v.items()})
