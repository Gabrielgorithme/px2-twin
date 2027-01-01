"""CAD-STR: full line/arc paths of every PX2 string and cable, from docs/cad/CAD-A3/string_paths.py (frame B, mm).

string_paths.py holds the inputs (cam pitch outline, poses, knob positions, throats, tail) and the lengths; this module
expands them into the complete chain of true lines and arcs that the SolidWorks builder (sw_build_strings.py) draws.
Every chain is checked here against string_paths.py's lengths before anything is drawn.

Parts (one per string and per cable, per pose):
    <Pose>PrimaryString_ext   one sketch plane z_primary: main chain throat(-y) -> centre -> throat(+y), two eyes
    <Pose>Cable{P,M}_ext      plane z_cable: R11 wrap, lead, H1 eye; plane z_knob: the knob eye;
                              3D sketch Path_SpanFree: the straight span, from the knob eye's throat at z_knob
                              to the R11 tangent point at z_cable (CAD-GAB3, 12-11: it rises 1.22 mm over about
                              120 mm; before, the 1.2 mm step was taken at the knob throat, so the span sat
                              1.2 mm above the knob eye there, Gabriel's screenshot)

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

# CAD-GND (12-04): PX2 is grounded on frame B (mate FrameB_X) and Preload now sits at frame B like Load, so the
# Preload parts are drawn in B too (was -231.72384: LeftCam origin -302.22864 vs axle -70.5048, cad_read, CAD-STR).
PRELOAD_DX = 0.0
ang = sp.ang


def unit(a, b):
    d = math.dist(a, b)
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


def L(p0, p1):
    return {"k": "L", "p0": list(p0), "p1": list(p1)}


def A(c, r, p0, p1, ccw):
    return {"k": "A", "c": list(c), "r": r, "p0": list(p0), "p1": list(p1), "ccw": bool(ccw)}


def seg_len(s):
    if s["k"] in ("L", "L3"):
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


def leave_point(c10, post, a0, r10=10.0):
    """string_paths.primary's leave point on R10 (tail tangent, 19.82 long, throat 12.0 from the post centre)."""
    def f(a):
        Lp = (c10[0] + r10 * math.cos(a), c10[1] + r10 * math.sin(a)); t = (-math.sin(a), math.cos(a))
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
    dp = sp.D_PRIM  # STR-MODEL: every track radius on the sized cord's centreline (string_paths.py)
    r8, r6, r33, r10 = 8.0 - dp, 6.0 - dp, 33.0 - dp, 10.0 - dp
    segs = []
    if pose_name == "Load" and sp.SIZED:
        sx, ky, rk, C, P1, T, th = sp.nut_seat(pose, c8, r8)
        segs += [L((sx, 0.0), (sx, ky)), A(C, rk, (sx, ky), P1, False), L(P1, T)]
    elif pose_name == "Load":
        K = (pose["string_x"], pose["kink_y"])
        T = min((sp.tangent_from_point(K, c8, 8.0, True), sp.tangent_from_point(K, c8, 8.0, False)), key=lambda q: q[1])
        d2 = unit(K, T)
        th = math.acos(d2[1]); rb = pose["bend_r"]; tcut = rb * math.tan(th / 2)
        P1 = (K[0], K[1] - tcut); P2 = (K[0] + tcut * d2[0], K[1] + tcut * d2[1])
        turn_ccw = d2[0] < 0  # heading +y, turning towards -x is counter-clockwise
        cb = (P1[0] + (-rb if turn_ccw else rb), P1[1])
        segs += [L((K[0], 0.0), P1), A(cb, rb, P1, P2, turn_ccw), L(P2, T)]
    else:
        T = (c8[0] + r8, c8[1])
        segs += [L((T[0], 0.0), T)]
    # the pitch outline rebuilt exactly from its centres and radii (string_paths' junction points are 4-decimal CAD
    # reads, 1e-5 rad off tangent): R8 -> common tangent -> R6 -> common tangent -> R33 -> R10 (internally tangent)
    c6, c33, c10 = out[2][2], out[4][2], out[5][2]
    a1, b1 = ccw_tangent(c8, r8, c6, r6)
    a2, b2 = ccw_tangent(c6, r6, c33, r33)
    # R10 internally tangent to R33: its centre exactly 33 - 10 from R33's (the 4-decimal reads give 23.000045)
    u = unit(c33, c10); J = (c33[0] + r33 * u[0], c33[1] + r33 * u[1]); c10 = (c33[0] + 23.0 * u[0], c33[1] + 23.0 * u[1])
    segs += [A(c8, r8, T, a1, True), L(a1, b1), A(c6, r6, b1, a2, True), L(a2, b2), A(c33, r33, b2, J, True)]
    res = sp.primary(pose_name)
    Lv, Th = leave_point(c10, sp.to_b(sp.POST_C, pose), ang(c10, J), r10)
    segs += [A(c10, r10, J, Lv, True), L(Lv, Th)]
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
    if not sp.SIZED:
        return {"sketches": [{"name": "Path_Main", "z": z, "segs": main},
                             {"name": "Path_EyePlus", "z": z, "segs": eye_p},
                             {"name": "Path_EyeMinus", "z": z, "segs": eye_m}],
                "check": {"Lp_drawn_half": res["Lp_drawn"], "fixed_to_throat": res["fixed_to_throat"],
                          "eye_loop": res["eye_loop"]}}
    sk = [{"name": n, "z": z, "segs": g, "d": sp.CORD_D[k], "zone": k} for n, k, g in zone_primary(main)]
    sk += [{"name": "Path_EyePlus", "z": z, "segs": eye_p, "d": sp.CORD_D["primary_loop"], "zone": "primary_loop"},
           {"name": "Path_EyeMinus", "z": z, "segs": eye_m, "d": sp.CORD_D["primary_loop"], "zone": "primary_loop"}]
    return {"sketches": sk,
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
    free = {"k": "L3", "p0": [Kt[0], Kt[1], pose["z_knob"]], "p1": [S[0], S[1], pose["z_cable"]]}
    lead = unit(F, Ht)
    h_ccw = (lead[0] * (H[1] - Ht[1]) - lead[1] * (H[0] - Ht[0])) > 0
    k_in = unit(S, Kt)
    k_ccw = (k_in[0] * (knob[1] - Kt[1]) - k_in[1] * (knob[0] - Kt[0])) > 0
    dd = sp.CORD_D or {}
    return {"sketches": [{"name": "Path_Span", "z": pose["z_cable"], "segs": span[1:], "d": dd.get("cable_body", 3.0), "zone": "cable_body"},
                         {"name": "Path_EyeH1", "z": pose["z_cable"], "segs": eye(Ht, H, sp.R_H1, h_ccw),
                          "d": dd.get("cable_eye_cam", 3.0), "zone": "cable_eye_cam"},
                         {"name": "Path_EyeKnob", "z": pose["z_knob"], "segs": eye(Kt, knob, sp.KNOB_R, k_ccw),
                          "d": dd.get("cable_eye_knob", 3.0), "zone": "cable_eye_knob"},
                         # 3D sketch: its ends are joined by coincident relations to Path_EyeKnob's first point
                         # (the knob throat) and Path_Span's first point (the R11 tangent point)
                         {"name": "Path_SpanFree", "sketch3d": True, "segs": [free], "d": dd.get("cable_body", 3.0),
                          "zone": "cable_body", "joins": [["Path_EyeKnob", "p0"], ["Path_Span", "p0"]]}],
            "check": {"knobcentre_to_fixedpoint": res["knobcentre_to_fixedpoint"],
                      "knobcentre_to_cam_throat": res["knobcentre_to_cam_throat"],
                      "cam_eye_loop": res["cam_eye_loop"], "knob_eye_loop": res["knob_eye_loop"]}}


def split_at(segs, at):
    """Split a chain at arc length `at` (mm from its start): (before, after), the cut segment split in two."""
    run = 0.0
    for i, g in enumerate(segs):
        lg = seg_len(g)
        if run + lg >= at - 1e-12:
            f = (at - run) / lg
            if g["k"] == "L":
                q = [g["p0"][0] + f * (g["p1"][0] - g["p0"][0]), g["p0"][1] + f * (g["p1"][1] - g["p0"][1])]
                a, b = L(g["p0"], q), L(q, g["p1"])
            else:
                a0 = ang(g["c"], g["p0"]); da = lg / g["r"] * f * (1 if g["ccw"] else -1)
                q = [g["c"][0] + g["r"] * math.cos(a0 + da), g["c"][1] + g["r"] * math.sin(a0 + da)]
                a, b = A(g["c"], g["r"], g["p0"], q, g["ccw"]), A(g["c"], g["r"], q, g["p1"], g["ccw"])
            return segs[:i] + [a], [b] + segs[i + 1:]
        run += lg
    raise ValueError("split beyond the chain")


def zone_primary(main):
    """STR-MODEL: the primary's main chain (throat -y -> centre -> throat +y) cut into its build zones (STR-SIZE):
    end serving 139 from each throat, centre serving +-50 about the centre plane, bare between. Same chain, five
    sketches, one diameter each."""
    tot = sum(seg_len(g) for g in main)
    e, c = sp.SERVING_MM["end"], sp.SERVING_MM["centre"] / 2.0
    cuts = [e, tot / 2.0 - c, tot / 2.0 + c, tot - e]
    zones, rest, done = [], main, 0.0
    for at in cuts:
        a, rest = split_at(rest, at - done)
        zones.append(a); done = at
    zones.append(rest)
    names = ["Path_EndMinus", "Path_BareMinus", "Path_Main", "Path_BarePlus", "Path_EndPlus"]
    kinds = ["primary_end", "primary_bare", "primary_centre", "primary_bare", "primary_end"]
    return list(zip(names, kinds, zones))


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
                t[k] = [t[k][0] + dx] + list(t[k][1:])
        o.append(t)
    return o


def build(knob_key="cad"):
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
                assert g["k"] in ("L", "L3") or max(abs(math.dist(g["c"], g[e]) - g["r"]) for e in ("p0", "p1")) < 1e-9, (name, g)
            sk["segs"] = shift(sk["segs"], dx)
        byname = {k["name"]: k for k in p["sketches"]}
        for sk in p["sketches"]:  # a 3D path's ends sit on the first points of the sketches it joins
            for (other, end), q in zip(sk.get("joins", []), (sk["segs"][0]["p0"], sk["segs"][-1]["p1"])):
                o = byname[other]
                assert math.dist(o["segs"][0][end][:2], q[:2]) < 1e-9 and abs(o["z"] - q[2]) < 1e-9, (name, sk["name"], other)
        p["config"] = name.split("Primary")[0].split("Cable")[0]
    return parts


def lengths(parts):
    """String lengths in STR-03 section 8's conventions, from the drawn segments."""
    out = {}
    for name, p in parts.items():
        sk = {s["name"]: s for s in p["sketches"]}
        if "Primary" in name:
            if "Path_EndMinus" in sk:  # SIZED: the five zones rejoined into the main chain
                main = [g for z in ("Path_EndMinus", "Path_BareMinus", "Path_Main", "Path_BarePlus", "Path_EndPlus")
                        for g in sk[z]["segs"]]
            else:
                main = sk["Path_Main"]["segs"]
            n = len(main)
            half = main[n // 2:]  # centre line is main[n//2]; half of it belongs to each side
            c = half[0]
            lp = math.dist([c["p0"][0], 0.0], c["p1"]) + sum(seg_len(s) for s in half[1:-2])
            out[name] = {"Lp_half": lp, "fixed_to_throat": seg_len(half[-2]) + seg_len(half[-1]),
                         "eye_loop": sk["Path_EyePlus"]["len"], "finished_with_eyes": sum(seg_len(g) for g in main)
                         + sk["Path_EyePlus"]["len"] + sk["Path_EyeMinus"]["len"]}
        else:
            span = sk["Path_Span"]["segs"]; fr = sk["Path_SpanFree"]["segs"][0]
            # string_paths.py's lengths are plan (xy) lengths: compare on the plan length of the free span, and
            # give the 3D excess (the 1.2 mm rise) separately
            plan = math.dist(fr["p0"][:2], fr["p1"][:2])
            t = plan + sp.THROAT_KNOB + seg_len(span[0])
            out[name] = {"knob_centre_to_fixed_point": t, "knob_centre_to_H1_throat": t + seg_len(span[1]),
                         "span_rise_mm": fr["p1"][2] - fr["p0"][2], "span_3d_excess_mm": seg_len(fr) - plan,
                         "H1_eye_loop": sk["Path_EyeH1"]["len"], "knob_eye_loop": sk["Path_EyeKnob"]["len"]}
    return out


if __name__ == "__main__":
    key = sys.argv[1] if len(sys.argv) > 1 else "cad"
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
