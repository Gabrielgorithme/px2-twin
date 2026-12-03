"""TRIG-MFG: nut catch insert and its 7075 pocket as true lines and arcs, in the pass-3 local frame and in frame B.

Local frame (TRIG-CHK2 pass 3, docs/trigger_v3/trigchk2_peel.py): origin C_NS = B(-192.0682, 13.6922) on the catch
face, s along T_OUT (outboard, toward the catch edge), z = depth below the catch face (into the nut).
B = C_NS + s * T_OUT - z * D_NS.

Two parameter sets:
  OLD  TRIG-FIX + TRIG-CHK2 P3-3 (what pass 3 checked): heel 1.25 thick, step 0.40 x 1.00, slot 0.85 under the hook,
       pocket end R0.4, square deep-floor/shoulder corner, root notch.
  NEW  TRIG-MFG (end-mill rule, DESIGN_LOCK section 6): heel 1.85 thick (deep floor 1.85), step 0.45, slot 1.40 under
       the hook (Ø1 end mill), every pocket corner R0.60, insert corners R0.60 / R0.65, 0.15 x 45 deg chamfers on the
       two convex 7075 edges that face the insert's ground roots (hook tip, tip-floor edge) instead of the notch.

Everything the latch sees is common to both: catch face, R0.1 catch edge, tip 0.80, end chamfer, rebate root R0.12,
shoulder position S_SH, riser position S_HOOK, tip floor. Geometry only; no load in this file.
    python docs/trigger_mfg/nut_geom.py      -> prints the checks, writes scratch/trigger_mfg/nut_geom.png
"""
import json
import math
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
SPEC = ROOT / "docs" / "trigger_fix" / "trigfix_spec.json"

C_NS = np.array([-192.0682, 13.6922])
D_NS = np.array([-0.043619, 0.999048])          # catch-face outward normal (B)
T_OUT = np.array([-0.999048, -0.043619])        # outboard tangent (B)
PIV_B = np.array([-185.9867, 16.0])
R_PIN = 1.525                                   # Ø3.05 (largest pin, as pass 2/3 thin sections)

# common latch geometry (TRIG-03 / TRIG-FIX, unchanged)
S_SH, S_CH, S_OUT = -0.9547, 1.1953, 1.4454
Z_TIP, R_ROOT, R_EDGE = 0.80, 0.12, 0.10
S_HOOK = -2.90

OLD = dict(name="old", z_step=0.40, z_deep=1.25, s_ie=-3.90, s_e=-3.90, r_f=0.40, r_flo=0.40, r_i=None, r_ilo=None,
           ch_i=0.30, r_is=0.0, r_fs=0.0, notch=(0.10, 0.12), c_hook=0.10, c_tip=0.0)
NEW = dict(name="new", z_step=0.45, z_deep=1.85, s_ie=-4.05, s_e=-4.10, r_f=0.60, r_flo=0.80, r_i=0.60, r_ilo=0.80,
           ch_i=None, r_is=0.65, r_fs=0.60, notch=None, c_hook=0.15, c_tip=0.15)


# ---- design B (chosen): flush heel, round inboard end, shoulder relief; the 7075 lip keeps its 1.25 floor --------
NEWB = dict(name="newB", z_deep=1.25, s_e=-3.72, c_e=0.01, r_rel=0.60, c_tip=0.15, hook_break=0.05)
NEWC = dict(NEWB, name="newC", z_deep=1.55, r_sh=0.60, s_e=-3.65)
NEWD = dict(NEWB, name="newD", s_e=-3.80)        # chosen: B with the round end 0.08 further inboard (hook flat)


def b_centre(g, t=0.0):
    """Centre and radius of the inboard semicircle (insert: t = 0; pocket: R + t, same centre)."""
    r = g["z_deep"] / 2
    return (g["s_e"] + g["c_e"] + r, r), r


def insert_outline_b(g):
    o = Outline()
    (cs, cz), r = b_centre(g)
    zd = g["z_deep"]
    o.line((cs, 0.0), (S_OUT - R_EDGE, 0.0), "catch face (continues flush over the heel)")
    o.arc((S_OUT - R_EDGE, R_EDGE), R_EDGE, -90, 0, "catch edge R0.1")
    o.line((S_OUT, R_EDGE), (S_OUT, Z_TIP - (S_OUT - S_CH)), "outboard nose end")
    o.line((S_OUT, Z_TIP - (S_OUT - S_CH)), (S_CH, Z_TIP), "end-back chamfer")
    o.line((S_CH, Z_TIP), (S_SH + R_ROOT, Z_TIP), "tip back floor")
    o.arc((S_SH + R_ROOT, Z_TIP + R_ROOT), R_ROOT, -90, -180, "rebate root R0.12")
    if g.get("r_sh"):
        rs = g["r_sh"]
        o.line((S_SH, Z_TIP + R_ROOT), (S_SH, zd - rs), "shoulder face")
        o.arc((S_SH - rs, zd - rs), rs, 0, 90, "heel corner, conformal with the pocket fillet")
        o.line((S_SH - rs, zd), (cs, zd), "deep back floor")
    else:
        o.line((S_SH, Z_TIP + R_ROOT), (S_SH, zd), "shoulder face")
        o.line((S_SH, zd), (cs, zd), "deep back floor")
    o.arc((cs, cz), r, 90, 270, "inboard end, full round")
    return o


def pocket_outline_b(g, t=0.0, top=-0.5, far=2.6):
    o = Outline()
    (cs, cz), r = b_centre(g)
    R = r + t
    zd, sh, zt, hb = g["z_deep"] + t, S_SH + t, Z_TIP + t, g["hook_break"]
    rr = g["r_rel"]
    o.line((far, top), (S_HOOK, top), "above the catch face")
    o.line((S_HOOK, top), (S_HOOK, -t - hb), "")
    o.line((S_HOOK, -t - hb), (S_HOOK - hb, -t), "hook tip break 0.05 x 45 deg")
    o.line((S_HOOK - hb, -t), (cs, -t), "hook face (catch-face plane)")
    o.arc((cs, cz), R, 270, 90, "pocket inboard end, full round")
    if g.get("r_sh"):
        rs = g["r_sh"]
        o.line((cs, zd), (S_SH - rs, zd), "deep floor")
        o.arc((S_SH - rs, g["z_deep"] - rs), rs + t, 90, 0, "shoulder fillet, conformal")
        o.line((sh, g["z_deep"] - rs), (sh, zt + g["c_tip"]), "shoulder wall")
    else:
        o.line((cs, zd), (sh - 2 * rr, zd), "deep floor")
        o.arc((sh - rr, zd), rr, 180, 0, "shoulder relief")
        o.line((sh, zd), (sh, zt + g["c_tip"]), "shoulder wall")
    o.line((sh, zt + g["c_tip"]), (sh + g["c_tip"], zt), "tip-floor edge chamfer")
    o.line((sh + g["c_tip"], zt), (far, zt), "tip floor")
    o.line((far, zt), (far, top), "")
    return o


def to_B(s, z):
    return C_NS + s * T_OUT - z * D_NS


def to_loc(p):
    v = np.asarray(p, float) - C_NS
    return np.array([v @ T_OUT, -(v @ D_NS)])


def arc(c, r, a0, a1, n=None):
    """Points on an arc, centre c, radius r, from angle a0 to a1 (deg, in the (s, z) plane), endpoints included."""
    n = n or max(4, int(abs(a1 - a0) / 3) + 1)
    a = np.radians(np.linspace(a0, a1, n))
    return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in a]


class Outline:
    """Closed outline built from primitives; keeps the primitive list for the drawing table."""

    def __init__(self):
        self.prims, self.pts = [], []

    def line(self, p0, p1, tag=""):
        self.prims.append(("line", tuple(p0), tuple(p1), None, None, tag))
        self.pts += [tuple(p0), tuple(p1)]

    def arc(self, c, r, a0, a1, tag=""):
        pts = arc(c, r, a0, a1)
        self.prims.append(("arc", pts[0], pts[-1], tuple(c), r, tag))
        self.pts += pts

    def polygon(self):
        out = [self.pts[0]]
        for p in self.pts[1:]:
            if math.dist(p, out[-1]) > 1e-9:
                out.append(p)
        return Polygon(out).buffer(0)


def insert_outline(g):
    """Insert, local frame, catch face first (CCW in (s, z) with z down = CW on the drawing)."""
    o = Outline()
    zs, zd, sie = g["z_step"], g["z_deep"], g["s_ie"]
    o.line((S_HOOK, 0.0), (S_OUT - R_EDGE, 0.0), "catch face")
    o.arc((S_OUT - R_EDGE, R_EDGE), R_EDGE, -90, 0, "catch edge R0.1")
    o.line((S_OUT, R_EDGE), (S_OUT, Z_TIP - (S_OUT - S_CH)), "outboard nose end")
    o.line((S_OUT, Z_TIP - (S_OUT - S_CH)), (S_CH, Z_TIP), "end-back chamfer")
    o.line((S_CH, Z_TIP), (S_SH + R_ROOT, Z_TIP), "tip back floor")
    o.arc((S_SH + R_ROOT, Z_TIP + R_ROOT), R_ROOT, -90, -180, "rebate root R0.12")
    if g["r_is"]:
        o.line((S_SH, Z_TIP + R_ROOT), (S_SH, zd - g["r_is"]), "shoulder face")
        o.arc((S_SH - g["r_is"], zd - g["r_is"]), g["r_is"], 0, 90, "heel corner")
        o.line((S_SH - g["r_is"], zd), (sie + g["r_ilo"], zd), "deep back floor")
    else:
        o.line((S_SH, Z_TIP + R_ROOT), (S_SH, zd), "shoulder face")
        o.line((S_SH, zd), (sie + (g["ch_i"] or 0), zd), "deep back floor")
    if g["r_i"]:
        o.arc((sie + g["r_ilo"], zd - g["r_ilo"]), g["r_ilo"], 90, 180, "inboard lower corner")
        if zd - g["r_ilo"] > zs + g["r_i"] + 1e-9:
            o.line((sie, zd - g["r_ilo"]), (sie, zs + g["r_i"]), "inboard end")
        o.arc((sie + g["r_i"], zs + g["r_i"]), g["r_i"], 180, 270, "inboard upper corner")
        o.line((sie + g["r_i"], zs), (S_HOOK - R_ROOT, zs), "step face (under the hook)")
    else:
        c = g["ch_i"]
        o.line((sie + c, zd), (sie, zd - c), "inboard lower chamfer")
        o.line((sie, zd - c), (sie, zs + c), "inboard end")
        o.line((sie, zs + c), (sie + c, zs), "inboard upper chamfer")
        o.line((sie + c, zs), (S_HOOK - R_ROOT, zs), "step face (under the hook)")
    o.arc((S_HOOK - R_ROOT, zs - R_ROOT), R_ROOT, 90, 0, "step root R0.12")
    o.line((S_HOOK, zs - R_ROOT), (S_HOOK, 0.0), "riser")
    return o


def pocket_outline(g, t=0.0, top=-0.5, far=2.6):
    """7075 boundary of the pocket (the void), each contact face offset by t (FE layer; 0 for the drawing).
    Closed above the catch face (z = top) and past the tip (s = far): subtract it from the nut outline."""
    o = Outline()
    zs, zd, se, rf = g["z_step"] - t, g["z_deep"] + t, g["s_e"] - (t if g["name"] == "old" else 0.0), g["r_f"]
    rl = g["r_flo"]
    sh, sk, zt = S_SH + t, S_HOOK - t, Z_TIP + t
    ch = g["c_hook"]
    o.line((far, top), (sk, top), "above the catch face")
    o.line((sk, top), (sk, zs - ch), "hook end face (riser stop)")
    o.line((sk, zs - ch), (sk - ch, zs), "hook tip chamfer")
    o.line((sk - ch, zs), (se + rf, zs), "hook face")
    o.arc((se + rf, zs + rf), rf, 270, 180, "pocket end, upper fillet")
    if zd - rl > zs + rf + 1e-9:
        o.line((se, zs + rf), (se, zd - rl), "pocket inboard end")
    o.arc((se + rl, zd - rl), rl, 180, 90, "pocket end, lower fillet")
    if g["r_fs"]:
        o.line((se + rl, zd), (sh - g["r_fs"], zd), "deep floor")
        o.arc((sh - g["r_fs"], zd - g["r_fs"]), g["r_fs"], 90, 0, "shoulder fillet")
        o.line((sh, zd - g["r_fs"]), (sh, zt + g["c_tip"]), "shoulder wall")
    else:
        o.line((se + rl, zd), (sh, zd), "deep floor")
        o.line((sh, zd), (sh, (Z_TIP + 0.12 + t) if g["notch"] else (zt + g["c_tip"])), "shoulder wall")
    if g["notch"]:
        land, rise = g["notch"]
        o.line((sh, Z_TIP + 0.12 + t), (S_SH + land + t, Z_TIP + 0.12 + t), "root notch land")
        o.line((S_SH + land + t, Z_TIP + 0.12 + t), (S_SH + land + t, zt), "root notch riser")
        o.line((S_SH + land + t, zt), (far, zt), "tip floor")
    else:
        o.line((sh, zt + g["c_tip"]), (sh + g["c_tip"], zt), "tip-floor edge chamfer")
        o.line((sh + g["c_tip"], zt), (far, zt), "tip floor")
    o.line((far, zt), (far, top), "")
    return o


def nut_outline_local():
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    xy = np.asarray(spec["profiles_rel_B"]["nut"], float) + np.asarray(spec["pivots_B"]["nut"], float)
    return Polygon([to_loc(p) for p in xy]).buffer(0)


def bore_local(r=R_PIN):
    return Point(*to_loc(PIV_B)).buffer(r, quad_segs=64)


def outlines(g, t=0.0):
    if "c_e" in g:
        return insert_outline_b(g), pocket_outline_b(g, t)
    return insert_outline(g), pocket_outline(g, t)


def bodies(g, t=0.0):
    """(insert, 7075 nut) polygons, local frame. t = FE layer between the bodies on the contact faces."""
    io, po = outlines(g, t)
    ins, void = io.polygon(), po.polygon()
    nut = nut_outline_local().difference(void).difference(bore_local(1.5))
    return ins, nut


def checks(g):
    """Fit, clearances and ligaments of a parameter set (drawing values, t = 0)."""
    io, po = outlines(g)
    ins, void = io.polygon(), po.polygon()
    nut = nut_outline_local().difference(void)
    out = {"insert_area_mm2": round(ins.area, 4), "insert_inside_pocket_overlap_mm2": round(ins.difference(void).area, 6)}
    bore = bore_local()
    pocket_in_nut = void.intersection(nut_outline_local().buffer(0))
    out["ligament_pocket_to_bore_mm"] = round(pocket_in_nut.distance(bore), 4)
    # bottom ligament: pocket to the nut outline below z 1.0 (closing relief zone A and the R8 periphery)
    ext = nut_outline_local().exterior
    lo = [p for p in ext.coords if p[1] > 2.5 and -6.0 < p[0] < 0.5]
    from shapely.geometry import LineString
    out["ligament_pocket_to_bottom_outline_mm"] = round(pocket_in_nut.distance(LineString(lo)), 4)
    za = [to_loc(p) for p in ((-190.1401, 9.1628), (-189.9322, 9.0415), (-188.0715, 9.4427), (-187.9969, 9.5138),
                              (-187.8904, 9.8573))]
    out["ligament_pocket_to_zoneA_relief_mm"] = round(pocket_in_nut.distance(LineString(za)), 4)
    out["nut_7075_area_mm2"] = round(nut.difference(bore_local(1.5)).area, 4)
    return out


def flats(g, tol=True):
    """Straight bearing lengths (mm), worst case over the drawing tolerances when tol."""
    r_root = 0.13 if tol else R_ROOT
    if g["name"] == "old":
        return {"shoulder": 0.24, "riser": 0.40 - 0.12 - 0.02, "hook_face": 1.00 - 0.30 - 0.12, "inboard_end": 0.09}
    if "c_e" in g:
        (cs, cz), r = b_centre(g)
        # shoulder: 7075 wall from the 0.15 chamfer (>= root R0.13) to the floor; insert from the root (R0.13 max)
        # to its heel corner break (0.02): relief keeps the wall straight to the floor line
        return {"shoulder": round(min(g["z_deep"] - 0.02, g["z_deep"]) - max(Z_TIP + 0.13, Z_TIP + g["c_tip"]), 4),
                "hook_face_straight": round((S_HOOK - g["hook_break"]) - cs, 4),
                "inboard_end_projected": round(2 * r, 4)}
    rf = g["r_f"] + (0.03 if tol else 0.0)                 # pocket fillets R0.60 +0.03/-0
    rfs = g["r_fs"] + (0.03 if tol else 0.0)
    shoulder = min(g["z_deep"] - g["r_is"], g["z_deep"] - rfs) - max(Z_TIP + r_root, Z_TIP + g["c_tip"])
    riser = min(g["z_step"] - r_root, g["z_step"] - g["c_hook"]) - 0.02
    hook = (S_HOOK - max(r_root, g["c_hook"])) - max(g["s_ie"] + g["r_i"], g["s_e"] + rf)
    end = (g["z_deep"] - g["r_flo"]) - (g["z_step"] + rf)
    return {"shoulder": round(shoulder, 4), "riser": round(riser, 4), "hook_face": round(hook, 4),
            "inboard_end": round(end, 4)}


def drawing_rows(g):
    """Lines and arcs in frame B for the drawing table."""
    rows = []
    for name, o in zip(("insert", "pocket"), outlines(g)):
        for kind, p0, p1, c, r, tag in o.prims:
            if not tag:
                continue
            row = {"part": name, "feature": tag, "type": kind,
                   "start_B": [round(float(x), 4) for x in to_B(*p0)], "end_B": [round(float(x), 4) for x in to_B(*p1)]}
            if kind == "arc":
                row["centre_B"] = [round(float(x), 4) for x in to_B(*c)]
                row["R"] = round(r, 4)
            rows.append(row)
    return rows


def main():
    for g in (OLD, NEW, NEWB):
        print(g["name"], checks(g), flats(g))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(24, 7))
    for ax, g in zip(axs, (OLD, NEW, NEWB)):
        ins, nut = bodies(g)
        for poly, c in ((nut, "0.6"), (ins, "C0")):
            for q in getattr(poly, "geoms", [poly]):
                ax.fill(*q.exterior.xy, color=c, alpha=0.5, lw=0.5, ec="k")
        ax.add_patch(plt.Circle(tuple(to_loc(PIV_B)), R_PIN, fill=False))
        ax.set_aspect("equal"); ax.set_xlim(-7.5, 2.0); ax.set_ylim(5.0, -4.0); ax.grid(True, lw=0.3)
        ax.set_title(g["name"])
    out = ROOT / "scratch" / "trigger_mfg"
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "nut_geom.png", dpi=110)


if __name__ == "__main__":
    main()
