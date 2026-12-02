"""TRIG-14: net-section stress in the as-built sear tail, with the d1.6 blind hole (spring seat) and without it.

The sear tail is a cantilever from the pivot to the sear-trigger contact. A plane cut square to the plan view, along
a line t in the (x, z) plane, crosses the solid at every y; the cut face is integrated over y from
asbuilt_geometry sections (section(y).polygon(): the outer face outline, the blind hole cut as 2 sqrt(0.8^2 - y^2)
x 2.5 for |y| < 0.8, the d3 bore). Area A, centroid c, second moment I about the cut face's neutral axis (in-plane
bending: the axis is along y). The free body beyond the cut (toward the contact) carries the contact force F only
(the sear spring and the nut-sear force act on the other side of the pivot or are ignored: stated). Then
    sigma_max = |N| / A + |M| * e_max / I        (N = F . n_cut, M = (C - c) x F, e_max = farthest fibre)
evaluated on a sweep of cuts square to the pivot-contact line, from the pivot boss to the contact, and on cuts
through the hole (mouth, mid, floor). With the hole and, as a comparison, without it (section(y) at |y| >= 0.8
used for every y).

    python docs/trigger_v3/sear_tail_section.py <runs.jsonl> <out.json>

Contact point and force: from the as-built runs (design asbuilt16 / asbuilt17), latched frame: contact_st_B and
fn_st_B (unit normal on the sear from the trigger, B), N_st; friction mu * N_st along the tangent added in the sense
that increases |M| (worse case; stated). Rule compared: R9(d) of the brief (7075 tooth/lever root bending
SF >= 2 on 503 MPa at 600 N, i.e. 251.5 MPa): the rule the sear body already carries. The CAD assigns 6061-T6 to
Sear-1 (Sy 276, SF 2 -> 138 MPa); both are given and the lower governs. Nothing is changed.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))

SY_7075 = 503.0           # MPa, 7075-T6 yield (brief R9(d) basis, the design basis), assumed handbook value
SY_6061 = 276.0           # MPa, 6061-T6 yield: the material the CAD assigns to Sear-1 (CAD-02 `materials`), assumed handbook value
SF_R9D = 2.0
NY = 211                  # y samples over -5.25..5.25 (dy 0.05 mm)
_SEC = {}
_CUT = {}


MOUTH, FLOOR = np.array([-206.527, 12.534]), np.array([-204.779, 10.746])   # stack.blind_hole (CAD-02), B
HOLE_R = 0.8


def variant_poly(P, y, hole_depth=None, grow=0.0):
    """Sear section at y for a TRIG-09 alternative (derived geometry, not CAD): the outline without the hole, offset
    outward by `grow` mm (a wider tail; mitred), minus the d1.6 hole as a slot from the as-built mouth along the as-built
    axis to depth `hole_depth` (None = no hole: the spring seat moved off the load path). With grow 0 and the as-built
    depth 2.5005 this equals section(y).polygon() to 0.0021 mm2."""
    from shapely.geometry import Polygon
    poly = P.section(0.9).polygon()
    if grow:
        poly = poly.buffer(grow, join_style=2)
    if hole_depth is None or abs(y) >= HOLE_R:
        return poly
    a = (FLOOR - MOUTH) / np.linalg.norm(FLOOR - MOUTH)
    n = np.array([-a[1], a[0]])
    h = math.sqrt(HOLE_R ** 2 - y * y)
    m0 = MOUTH - a * (0.5 + grow)                   # start outside the (possibly grown) surface
    m1 = MOUTH + a * hole_depth
    return poly.difference(Polygon([m0 + n * h, m1 + n * h, m1 - n * h, m0 - n * h]))


def cut_props(P, p0, n_cut, with_hole=True, variant=None):
    """Cut face of the sear through point p0 (B x,z) with in-plane unit normal n_cut (along the arm).
    Returns A, centroid (x,z), I about the y axis through it, e_max, and chord intervals at y 0.
    variant: None = the CAD sections; or {"hole_depth": d or None, "grow": g} (variant_poly)."""
    t = np.array([-n_cut[1], n_cut[0]])
    line = LineString([tuple(p0 - 8 * t), tuple(p0 + 8 * t)])
    ys = np.linspace(-5.25 + 1e-4, 5.25 - 1e-4, NY)
    dy = ys[1] - ys[0]
    strips = []                                     # (y, s0, s1) along t from p0
    for y in ys:
        if variant is None:
            yy = y if with_hole else (0.9 if abs(y) < 0.8 else y)
            key = round(yy, 6) if abs(yy) < 0.8 else 0.9 * (1 if yy > 0 else -1)   # outside the hole band every y is the same face
            if key not in _SEC:
                _SEC[key] = P.section(key).polygon()
            poly = _SEC[key]
        else:
            vk = (variant.get("hole_depth"), variant.get("grow", 0.0), round(y, 6) if abs(y) < HOLE_R else 0.9)
            if vk not in _SEC:
                _SEC[vk] = variant_poly(P, vk[2], variant.get("hole_depth"), variant.get("grow", 0.0))
            poly = _SEC[vk]
        g = poly.intersection(line)
        parts = [g] if g.geom_type == "LineString" else list(getattr(g, "geoms", []))
        for seg in parts:
            if seg.is_empty or seg.length < 1e-9:
                continue
            (ax, az), (bx, bz) = seg.coords[0], seg.coords[-1]
            s0, s1 = sorted(((np.array([ax, az]) - p0) @ t, (np.array([bx, bz]) - p0) @ t))
            strips.append((y, s0, s1))
    # keep the connected piece that contains p0's chord at the nearest y to 0 (the tail, not a far part of the sear)
    A = sum((s1 - s0) * dy for _, s0, s1 in strips)
    if A <= 0:
        return None
    sc = sum((s1 * s1 - s0 * s0) / 2 * dy for _, s0, s1 in strips) / A
    I = sum(((s1 - sc) ** 3 - (s0 - sc) ** 3) / 3 * dy for _, s0, s1 in strips)
    e = max(max(abs(s0 - sc), abs(s1 - sc)) for _, s0, s1 in strips)
    c = p0 + sc * t
    return {"A": A, "c": c, "I": I, "e": e, "t": t, "strips_at_0": [(round(s0, 4), round(s1, 4)) for y, s0, s1 in strips if abs(y) < dy / 2]}


def stress(props, C, F):
    n = np.cross(np.append(props["t"], 0), [0, 0, 1])[:2]   # in-plane normal of the cut (unused sign)
    N = abs(float(F @ (np.array([props["t"][1], -props["t"][0]]))))
    r = C - props["c"]
    M = abs(float(r[0] * F[1] - r[1] * F[0]))
    return {"N": N, "M": M, "sigma_axial": N / props["A"], "sigma_bend": M * props["e"] / props["I"],
            "sigma": N / props["A"] + M * props["e"] / props["I"]}


def main(runs, out):
    from px2_twin.sims.latch_contact.asbuilt_geometry import load_asbuilt
    P = load_asbuilt()["Sear-1"]
    S = np.array(P.pivot_B, float)
    hole = next(f for b in P.bands for f in b.features if "blind" in f.key) if any(
        "blind" in f.key for b in P.bands for f in b.features) else None
    mouth, floor = MOUTH, FLOOR
    rows = [json.loads(l) for l in open(runs)]
    rows = [r for r in rows if r.get("design") in ("asbuilt16", "asbuilt17") and r.get("step_div") == 1.0
            and not (r.get("kw") or {}) and r.get("latched_frame") and r["latched_frame"].get("contact_st_B")]
    res = []
    for r in rows:
        lf = r["latched_frame"]
        C = np.array(lf["contact_st_B"], float)
        nvec = np.array(lf["fn_st_B"], float)
        nvec = nvec / np.linalg.norm(nvec)
        u = (C - S) / np.linalg.norm(C - S)
        best = {}
        for fr_sign in (+1, -1):
            F = r["N_st"] * (nvec + fr_sign * r["mu"] * np.array([-nvec[1], nvec[0]]))
            for hole_on in (True, False):
                cuts = [("sweep", S + u * s) for s in np.arange(2.5, np.linalg.norm(C - S) - 0.3, 0.25)]
                cuts += [("hole mouth", mouth), ("hole mid", (mouth + floor) / 2), ("hole floor", floor)]
                for name, p0 in cuts:
                    ck = (tuple(np.round(p0, 6)), tuple(np.round(u, 6)), hole_on)
                    if ck not in _CUT:
                        _CUT[ck] = cut_props(P, p0, u, hole_on)
                    pr = _CUT[ck]
                    if pr is None:
                        continue
                    s = stress(pr, C, F)
                    k = ("hole" if hole_on else "no hole", name if name != "sweep" else "sweep max")
                    if k not in best or s["sigma"] > best[k]["sigma"]:
                        best[k] = {**s, "A": pr["A"], "I": pr["I"], "e": pr["e"],
                                   "at_B": [round(float(v), 3) for v in p0], "friction_sign": fr_sign}
        res.append({"design": r["design"], "mu": r["mu"], "F_N": r["F_N"], "N_st": r["N_st"], "contact_st_B": lf["contact_st_B"],
                    "cuts": {f"{a} / {b}": {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()}
                             for (a, b), v in sorted(best.items())}})
        print(r["design"], r["mu"], r["F_N"], r["N_st"], {f"{a}/{b}": round(v["sigma"], 1) for (a, b), v in sorted(best.items())}, flush=True)
    allow = {"7075-T6 (design basis)": SY_7075 / SF_R9D, "6061-T6 (CAD assignment)": SY_6061 / SF_R9D}
    Path(out).write_text(json.dumps({"rule": "R9(d): 7075 tooth/lever root bending SF >= 2 on Sy at 600 N (brief section 3)",
                                     "allowable_MPa_by_material": allow, "governs": min(allow.values()), "rows": res,
                                     "alternatives_for_TRIG09": alternatives(P, S, rows, res, min(allow.values()))},
                                    indent=1), encoding="utf-8", newline="\n")


def _max_sigma(P, S, C, F, u, variant):
    """(largest sigma over the sweep and the three hole cuts, where; largest over the three hole cuts only) for one
    variant and one force vector."""
    best, hole = None, 0.0
    cuts = [(False, S + u * s) for s in np.arange(2.5, np.linalg.norm(C - S) - 0.3, 0.25)]
    cuts += [(True, MOUTH), (True, (MOUTH + FLOOR) / 2), (True, FLOOR)]
    for at_hole, p0 in cuts:
        pr = cut_props(P, p0, u, True, variant)
        if pr is None:
            continue
        sg = stress(pr, C, F)["sigma"]
        if at_hole:
            hole = max(hole, sg)
        if best is None or sg > best[0]:
            best = (sg, [round(float(v), 3) for v in p0])
    return best[0], best[1], hole


def alternatives(P, S, rows, res, allow_min):
    """TRIG-09 options, on the governing as-built row (largest sigma with the hole), every option on the same contact,
    force (both friction senses) and cuts: as built; shallower holes; no hole on the tail (spring seat moved off the
    load path); tail outline grown outward until the largest sigma is under the lower allowable, with the hole as built
    and without it. The option geometry is derived (outline offsets and hole depths), not CAD."""
    gi = max(range(len(res)), key=lambda i: max(v["sigma"] for k, v in res[i]["cuts"].items() if k.startswith("hole /")))
    r = rows[gi]
    lf = r["latched_frame"]
    C = np.array(lf["contact_st_B"], float)
    nvec = np.array(lf["fn_st_B"], float) / np.linalg.norm(lf["fn_st_B"])
    u = (C - S) / np.linalg.norm(C - S)
    Fs = [r["N_st"] * (nvec + sg * r["mu"] * np.array([-nvec[1], nvec[0]])) for sg in (+1, -1)]
    L0 = float(np.linalg.norm(FLOOR - MOUTH))

    def worst(variant):
        w = [_max_sigma(P, S, C, F, u, variant) for F in Fs]
        a = max(w, key=lambda b: b[0])
        return a[0], a[1], max(b[2] for b in w)

    def entry(name, v):
        sg, at, sh = worst(v)
        print("alternative:", name, round(sg, 1), round(sh, 1), flush=True)
        return {"option": name, **v, "sigma_max_MPa": round(sg, 1), "at_B": at, "sigma_hole_cuts_MPa": round(sh, 1),
                "SF_6061": round(SY_6061 / sg, 2), "SF_7075": round(SY_7075 / sg, 2), "passes_lower": bool(sg <= allow_min)}

    out = [entry("as built (d1.6 hole, 2.50 deep)", {"hole_depth": L0, "grow": 0.0}),
           entry("hole 1.5 deep", {"hole_depth": 1.5, "grow": 0.0}),
           entry("hole 1.0 deep", {"hole_depth": 1.0, "grow": 0.0}),
           entry("no hole on the tail (spring seat moved off the load path)", {"hole_depth": None, "grow": 0.0})]
    for hd in (L0, None):
        g = 0.0
        while g < 2.0:
            g = round(g + 0.05, 2)
            if worst({"hole_depth": hd, "grow": g})[0] <= allow_min:
                break
        out.append(entry(f"tail outline offset outward {g} mm, " + ("hole as built" if hd else "no hole"),
                         {"hole_depth": hd, "grow": g}))
    return {"governing_row": {"design": r["design"], "mu": r["mu"], "F_N": r["F_N"], "N_st": r["N_st"]},
            "allowable_lower_MPa": allow_min, "options": out,
            "note": "option geometry derived (outline offsets, hole depths), not CAD; sigma = N/A + M e/I as above"}


if __name__ == "__main__":
    main(*sys.argv[1:])
