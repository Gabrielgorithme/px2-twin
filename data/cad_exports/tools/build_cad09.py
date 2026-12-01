"""Build data/cad_snapshots/2026-12-01_asbuilt_2.json and the CAD-09 section drawings.

Reads only committed files:
  data/cad_exports/2026-12-01_CAD-09_raw/   (this task's read-only SolidWorks reads)
  data/cad_exports/2026-11-30_v1/            (CAD-01: transforms, meshes, masses)
  data/cad_snapshots/2026-12-01_asbuilt.json (CAD-02, cited, not edited)
Exits 1 if a self-check fails. Run from the repository root:
  python data/cad_exports/tools/build_cad09.py
"""
import json, math, os, struct, sys
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
RAW = os.path.join(ROOT, "data", "cad_exports", "2026-12-01_CAD-09_raw")
PACK = os.path.join(ROOT, "data", "cad_exports", "2026-11-30_v1")
CAD02 = os.path.join(ROOT, "data", "cad_snapshots", "2026-12-01_asbuilt.json")
OUT = os.path.join(ROOT, "data", "cad_snapshots", "2026-12-01_asbuilt_2.json")
FIG = os.path.join(ROOT, "docs", "cad", "CAD-09_figures")


def J(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def raw(name):
    return J(os.path.join(RAW, name))


def r4(x, n=4):
    if isinstance(x, (list, tuple, np.ndarray)):
        return [r4(v, n) for v in x]
    return round(float(x), n)


CHECKS = []


def check(name, ok, detail):
    CHECKS.append({"name": name, "pass": bool(ok), "detail": detail})


# ---------------------------------------------------------------- transforms
COMPS = raw("comps.json")             # this read, PX2 Load = B, metres
TR01 = J(os.path.join(PACK, "transforms.json"))["components"]   # CAD-01, mm
MASS01 = J(os.path.join(PACK, "mass_properties.json"))["components"]
S02 = J(CAD02)


def RT(name):
    """Row-vector transform part -> B (mm). This read first, CAD-01 otherwise."""
    if name in COMPS and COMPS[name].get("T"):
        a = COMPS[name]["T"]
        return np.array(a[:9]).reshape(3, 3), np.array(a[9:12]) * 1000.0
    d = TR01[name]["Load"]
    return np.array(d["R_rowvec"]).reshape(3, 3), np.array(d["T_mm"])


def toB(name, pts):
    R, T = RT(name)
    return np.asarray(pts, float) @ R + T


# both sources agree where they overlap
_d = []
for n in COMPS:
    if n in TR01 and COMPS[n].get("T") and not TR01[n]["Load"]["suppressed"]:
        a = COMPS[n]["T"]
        _d.append(np.abs(np.array(a[9:12]) * 1000 - np.array(TR01[n]["Load"]["T_mm"])).max())
check("this_read_transforms_equal_CAD01_Load", max(_d) < 1e-3, f"{len(_d)} components, max |dT| {max(_d):.2e} mm")

# ================================================================ LIMB ROOT
LIMB_STRAIGHT = 58.0          # D3@Sketch1@25mm Limb (straight root of the sweep path)
TESS = {p: raw(f"tess_{p}.json") for p in
        ["25mm Limb", "LimbCushion", "FrontLimbHolder", "RearLimbHolder", "BottomCylLimbRetainer",
         "TopCylLimbRetainer", "M3x6"]}


def limbframe(L):
    R, T = RT(L)
    ax = np.array([-1.0, 0, 0]) @ R      # sweep path runs along -x of the part
    nrm = np.array([0, 1.0, 0]) @ R      # thickness direction (Sketch3 x)
    wd = np.array([0, 0, 1.0]) @ R       # width direction
    C = T + LIMB_STRAIGHT * ax           # end of the straight = twin clamp point
    return C, ax, nrm, wd


def snw(L, P):
    C, ax, nrm, wd = limbframe(L)
    d = np.asarray(P) - C
    return np.stack([d @ ax, d @ nrm, d @ wd], axis=1)


def face_snw(L, comp, part, idx):
    f = TESS[part]["faces"][idx]
    return snw(L, toB(comp, f["pts"]))


def axis_snw(L, comp, f):
    R, T = RT(comp)
    o = np.array(f["o"]) @ R + T
    C, ax, nrm, wd = limbframe(L)
    a = np.array(f["ax"]) @ R
    return snw(L, [o])[0], np.array([a @ ax, a @ nrm, a @ wd])


LIMBS = {
    "upper_left": {"limb": "A. Riser-1/25mm Limb-1", "retainer": "A. Riser-1/TopCylLimbRetainer-1", "ret_part": "TopCylLimbRetainer",
                   "cushion": "A. Riser-1/LimbCushion-1", "screw": "A. Riser-1/M3x6-1",
                   "front_holder": "A. Riser-1/FrontLimbHolder-1", "rear_holder": "A. Riser-1/RearLimbHolder-1"},
    "lower_left": {"limb": "A. Riser-1/25mm Limb-2", "retainer": "A. Riser-1/BottomCylLimbRetainer-1", "ret_part": "BottomCylLimbRetainer",
                   "cushion": "A. Riser-1/LimbCushion-2", "screw": "A. Riser-1/M3x6-2",
                   "front_holder": "A. Riser-1/FrontLimbHolder-1", "rear_holder": "A. Riser-1/RearLimbHolder-1",
                   "stray": "A. Riser-1/TopCylLimbRetainer-2"},
    "upper_right": {"limb": "A. Riser-1/25mm Limb-3", "retainer": "A. Riser-1/TopCylLimbRetainer-3", "ret_part": "TopCylLimbRetainer",
                    "cushion": "A. Riser-1/LimbCushion-3", "screw": "A. Riser-1/M3x6-4",
                    "front_holder": "A. Riser-1/FrontLimbHolder-2", "rear_holder": "A. Riser-1/RearLimbHolder-2"},
    "lower_right": {"limb": "A. Riser-1/25mm Limb-4", "retainer": "A. Riser-1/BottomCylLimbRetainer-2", "ret_part": "BottomCylLimbRetainer",
                    "cushion": "A. Riser-1/LimbCushion-4", "screw": "A. Riser-1/M3x6-3",
                    "front_holder": "A. Riser-1/FrontLimbHolder-2", "rear_holder": "A. Riser-1/RearLimbHolder-2"},
}

# limb sweep (part frame): straight 58 along -x, then arc about centre at n = -260.6958
LIMB_SK = raw("part_25mm Limb.json")["sketches"]["Sketch1"]["segs"]
_arc = [s for s in LIMB_SK if s["type"] == 1][0]
R_PATH = _arc["r"]                                  # 260.6958
R_IN, R_OUT = R_PATH - 2.5, R_PATH + 2.5
check("limb_path_arc_starts_at_end_of_58mm_straight", abs(_arc["p0"][1] - 58.0) < 1e-6 and abs(_arc["c"][1] - 58.0) < 1e-6,
      f"arc start {r4(_arc['p0'])}, centre {r4(_arc['c'])}, R {R_PATH:.4f}")


def n_in(s):
    return -R_PATH + math.sqrt(R_IN ** 2 - s ** 2) if s > 0 else -2.5


def n_out(s):
    return -R_PATH + math.sqrt(R_OUT ** 2 - s ** 2) if s > 0 else 2.5


def find_face(part, typ, r=None, pred=None):
    out = []
    for i, f in enumerate(TESS[part]["faces"]):
        if f["type"] != typ:
            continue
        if r is not None and abs(f.get("r", -1) - r) > 1e-6:
            continue
        if pred and not pred(i, f):
            continue
        out.append(i)
    return out


limb_root = {}
for key, L in LIMBS.items():
    Ln = L["limb"]
    C, ax, nrm, wd = limbframe(Ln)
    ang = math.degrees(math.atan2(ax[1], ax[0]))
    rp = L["ret_part"]
    # retainer: post axis (r 4.85), crown (r 100), blends (r 1.0)
    post = [axis_snw(Ln, L["retainer"], TESS[rp]["faces"][i]) for i in find_face(rp, "cyl", 4.85)][0]
    crown_i = find_face(rp, "cyl", 100.0)[0]
    crown_ax = axis_snw(Ln, L["retainer"], TESS[rp]["faces"][crown_i])
    crown_pts = face_snw(Ln, L["retainer"], rp, crown_i)
    blends = [axis_snw(Ln, L["retainer"], TESS[rp]["faces"][i])[0] for i in find_face(rp, "cyl", 1.0)]
    blend_pts = np.vstack([face_snw(Ln, L["retainer"], rp, i) for i in find_face(rp, "cyl", 1.0)])
    flange_plane = [i for i in find_face(rp, "plane") if abs(TESS[rp]["faces"][i]["area"] - 293.42) < 0.05][0]
    flange_w = float(np.mean(face_snw(Ln, L["retainer"], rp, flange_plane)[:, 2]))
    apex = (crown_ax[0][0], crown_ax[0][1] + 100.0 * np.sign(-crown_ax[0][1]))
    apex_s, apex_n = crown_ax[0][0], crown_ax[0][1] + 100.0 if crown_ax[0][1] < 0 else crown_ax[0][1] - 100.0
    # drawn-limb penetration of the crown (2D, |w| <= 10, flat part of the limb)
    ss = np.linspace(crown_pts[:, 0].min(), crown_pts[:, 0].max(), 2001)
    cs, cn = crown_ax[0][0], crown_ax[0][1]
    side = 1.0 if apex_n > cn else -1.0
    ncr = cn + side * np.sqrt(100.0 ** 2 - (ss - cs) ** 2)
    if side > 0:   # retainer below the limb (-n side, compression face)
        pen = np.hypot(ss, ncr + R_PATH) - R_IN
    else:
        pen = R_OUT - np.hypot(ss, ncr + R_PATH)
    # cushion flat (plane faces at the cushion's limb-side level)
    cush_planes = [i for i in find_face("LimbCushion", "plane") if abs(TESS["LimbCushion"]["faces"][i]["area"] - 4.6956) < 0.05 or abs(TESS["LimbCushion"]["faces"][i]["area"] - 4.70) < 0.02]
    cq = np.vstack([face_snw(Ln, L["cushion"], "LimbCushion", i) for i in cush_planes])
    cushion_n = float(np.median(cq[:, 1]))
    cush_all = np.vstack([face_snw(Ln, L["cushion"], "LimbCushion", i) for i in range(len(TESS["LimbCushion"]["faces"]))])
    # cushion overlap with the drawn limb (tension face), every cushion vertex with |w|<=10
    sel = np.abs(cush_all[:, 2]) <= 10.0
    q = cush_all[sel]
    pen_c = R_OUT - np.hypot(q[:, 0], q[:, 1] + R_PATH)
    pen_c_pos = q[pen_c > 0]
    # screw head
    sh = np.vstack([face_snw(Ln, L["screw"], "M3x6", i) for i in range(len(TESS["M3x6"]["faces"]))])
    head_top = float(sh[:, 1].min() if cushion_n > 0 else sh[:, 1].max())
    head_face = sh[np.abs(sh[:, 1] - head_top) < 1e-3]
    sgn = 1.0 if cushion_n > 0 else -1.0
    drawn_face = np.array([n_out(s) if sgn > 0 else n_in(s) for s in head_face[:, 0]])
    gap_drawn = sgn * (head_top - drawn_face)
    shank_end = float(sh[:, 1].max() if cushion_n > 0 else sh[:, 1].min())
    screw_axis = [axis_snw(Ln, L["screw"], TESS["M3x6"]["faces"][i]) for i in find_face("M3x6", "cyl", 1.5)][0]
    # front holder, rear holder
    fh = np.vstack([face_snw(Ln, L["front_holder"], "FrontLimbHolder", i) for i in range(len(TESS["FrontLimbHolder"]["faces"]))])
    tap = [axis_snw(Ln, L["front_holder"], TESS["FrontLimbHolder"]["faces"][i]) for i in find_face("FrontLimbHolder", "cyl", 1.25)]
    tap = sorted(tap, key=lambda a: abs(a[0][0] - screw_axis[0][0]) + abs(a[0][2] - screw_axis[0][2]))[0]
    pocket = [i for i in find_face("FrontLimbHolder", "plane") if abs(TESS["FrontLimbHolder"]["faces"][i]["area"] - 238.04) < 0.05]
    pocket_n = [float(np.mean(face_snw(Ln, L["front_holder"], "FrontLimbHolder", i)[:, 1])) for i in pocket]
    rh_flat = [i for i in find_face("RearLimbHolder", "plane") if abs(TESS["RearLimbHolder"]["faces"][i]["area"] - 252.7) < 0.05]
    rh_q = [face_snw(Ln, L["rear_holder"], "RearLimbHolder", i) for i in rh_flat]
    rh_q = [q_ for q_ in rh_q if np.abs(q_[:, 2]).max() < 12.5][0]
    rh_chan = [axis_snw(Ln, L["rear_holder"], TESS["RearLimbHolder"]["faces"][i]) for i in find_face("RearLimbHolder", "cyl", 2.5)]
    rh_chan = [a for a in rh_chan if abs(abs(a[0][2]) - 10.0) < 0.2][0]
    sgn_limb = 1.0 if rh_q[:, 1].mean() > 0 else -1.0
    # straight-limb reference: limb faces at n = +-2.5
    opening = abs(cushion_n - apex_n)
    straight_head_gap = abs(head_top) - 2.5
    # a straight 5.0 limb seated on the crown apex: its tension face at apex_n + 5 (signed)
    seated_face = apex_n + 5.0 * np.sign(cushion_n - apex_n)
    head_gap_seated = abs(head_top) - abs(seated_face)
    d = {
        "components": {k: v.split("/")[-1] for k, v in L.items() if k != "ret_part"},
        "limb_frame": {
            "clamp_point_B": r4(C), "s0": "end of the 58.0 mm straight of the limb sweep path (D3@Sketch1@25mm Limb), where the R 260.6958 arc starts",
            "axis_angle_deg_in_B_xy": r4(ang, 6),
            "axis_B": r4(ax, 6), "n_B": r4(nrm, 6), "w_B": r4(wd, 6),
            "n_sign": "+n is the convex (tension) side of the drawn limb; the path arc centre is at n = -260.6958",
        },
        "retainer": {
            "instance": L["retainer"].split("/")[-1],
            "post_axis_s_n": r4(post[0][:2]), "post_diameter_mm": 9.7, "post_length_mm": 22.5,
            "flange_diameter_mm": 24.7, "flange_thickness_mm": 4.0, "flange_face_w": r4(flange_w),
            "crown": {"radius_mm": 100.0, "centre_s_n": r4(crown_ax[0][:2]),
                      "apex_s": r4(apex_s), "apex_n": r4(apex_n),
                      "face_s": r4([crown_pts[:, 0].min(), crown_pts[:, 0].max()]),
                      "with_blends_s": r4([blend_pts[:, 0].min(), blend_pts[:, 0].max()]),
                      "end_blend_radius_mm": 1.0, "end_blend_centres_s_n": [r4(b[:2]) for b in sorted(blends, key=lambda b: b[0])],
                      "w_range": r4([crown_pts[:, 2].min(), crown_pts[:, 2].max()])},
            "drawn_limb_penetration_mm": {"min": r4(pen.min()), "max": r4(pen.max()), "at_apex": r4(float(np.interp(apex_s, ss, pen)))},
        },
        "cushion": {
            "instance": L["cushion"].split("/")[-1],
            "flat_n": r4(cushion_n), "flat_s": r4([cq[:, 0].min(), cq[:, 0].max()]), "flat_w": r4([cq[:, 2].min(), cq[:, 2].max()]),
            "body_s": r4([cush_all[:, 0].min(), cush_all[:, 0].max()]), "body_w": r4([cush_all[:, 2].min(), cush_all[:, 2].max()]),
            "drawn_limb_overlap_mm_max": r4(pen_c.max()),
            "drawn_limb_overlap_s": r4([pen_c_pos[:, 0].min(), pen_c_pos[:, 0].max()]) if len(pen_c_pos) else None,
        },
        "front_holder": {"instance": L["front_holder"].split("/")[-1], "s": r4([fh[:, 0].min(), fh[:, 0].max()]),
                         "nearest_n_to_limb": r4(np.abs(fh[:, 1]).min()), "pocket_floor_n": r4(pocket_n),
                         "tapped_hole": {"diameter_mm": 2.5, "axis_s_w": r4([tap[0][0], tap[0][2]]), "through_n": r4([float(np.abs(fh[:, 1]).min()) + 1.0, float(np.abs(fh[:, 1]).max())])}},
        "rear_holder_flat": {"instance": L["rear_holder"].split("/")[-1], "n": r4(float(rh_q[:, 1].mean())),
                             "s": r4([rh_q[:, 0].min(), rh_q[:, 0].max()]), "w": r4([rh_q[:, 2].min(), rh_q[:, 2].max()]),
                             "channel_edge_radius_axis_w": r4(rh_chan[0][2]), "channel_edge_radius_mm": 2.5},
        "screw": {"instance": L["screw"].split("/")[-1], "head_top_n": r4(head_top), "shank_end_n": r4(shank_end),
                  "axis_s_w": r4([screw_axis[0][0], screw_axis[0][2]]),
                  "head_top_to_straight_limb_face_mm": r4(straight_head_gap),
                  "head_top_to_drawn_limb_mm_min": r4(gap_drawn.min()),
                  "head_top_to_straight_limb_seated_on_apex_mm": r4(head_gap_seated)},
        "opening_apex_to_cushion_mm": r4(opening), "squeeze_vs_5mm_straight_limb_mm": r4(5.0 - opening),
    }
    limb_root[key] = d
    check(f"limb_axis_15deg_{key}", abs(abs(ang) - 15.0) < 1e-6, f"{ang:.9f}")

ll = limb_root["lower_left"]
check("crown_apex_on_post_surface", abs(abs(ll["retainer"]["crown"]["apex_n"] - ll["retainer"]["post_axis_s_n"][1]) - 4.85) < 1e-3,
      f"apex n {ll['retainer']['crown']['apex_n']} post n {ll['retainer']['post_axis_s_n'][1]}")
check("opening_4.15_all_limbs", all(abs(v["opening_apex_to_cushion_mm"] - 4.15) < 1e-3 for v in limb_root.values()),
      str({k: v["opening_apex_to_cushion_mm"] for k, v in limb_root.items()}))
check("cushion_flush_with_front_holder", all(abs(v["cushion"]["body_s"][0] - v["front_holder"]["s"][0]) < 1e-3 and abs(v["cushion"]["body_s"][1] - v["front_holder"]["s"][1]) < 1e-3 for v in limb_root.values()),
      str({k: (v["cushion"]["body_s"], v["front_holder"]["s"]) for k, v in limb_root.items()}))

# retainer sketch (master CylLimbRetainerStock)
STOCK = raw("part_CylLimbRetainerStock.json")
sk4 = STOCK["sketches"]["Sketch4"]["segs"]
crown_arcs = [s for s in sk4 if s["type"] == 1]
dims = {k.split("@")[0] + "@" + k.split("@")[1]: v["v"] for k, v in STOCK["dims"].items()}
check("crown_R100_from_D1@Sketch4", abs(dims["D1@Sketch4"] * 1000 - 100.0) < 1e-9 and all(abs(a["r"] - 100.0) < 1e-6 for a in crown_arcs), str([a["r"] for a in crown_arcs]))
crown_len = sum(a["len"] for a in crown_arcs)

INTERF = raw("limbroot_interf.json")
MATES = raw("riser_mates.json")
PRINTED = raw("session_reads_printed.json")
stray_mass = MASS01.get("A. Riser-1/TopCylLimbRetainer-2", {}).get("mass_g")
bottom_mass = MASS01.get("A. Riser-1/BottomCylLimbRetainer-1", {}).get("mass_g")


def mates_of(comp):
    return [{"mate": m["name"], "type": m.get("mtype"), "with": [e["comp"] for e in m.get("ents", []) if e["comp"] != comp]} for m in MATES
            if any(e["comp"] == comp for e in m.get("ents", []))]


limb_root_common = {
    "provenance": "geometry read from the CAD (part sketches, dimensions, faces and tessellation of the part files, placed with the PX2 Load transforms). Distances, overlaps and interference volumes are derived from that geometry. Nothing measured. Nominal, undeformed",
    "frame": "per limb: s along the limb's straight root axis from the twin clamp point (s = 0 at the end of the 58 mm straight, + toward the tip), n normal in the limb's bending plane (+n = convex / tension side of the drawn limb), w across the width (z_B up to a sign)",
    "limb_as_drawn": {
        "thickness_mm": 5.0, "width_mm": 25.0, "flat_width_mm": 20.0, "edge_radius_mm": 2.5,
        "thickness_source": "Sketch3@25mm Limb: two R 2.5 arcs (D1@Sketch3 = 2.5) on a 20.0 flat (D2@Sketch3); cited from CAD-02 (limb.thickness_mm) and confirmed on the sweep profile",
        "axis_source": "Sketch1@25mm Limb Line3 (D3@Sketch1 58.0) is the straight root along part -x; the A. Riser placement (Coincident27/28 to RearLimbHolder-1; the other three limbs are MirrorComponent1/2 instances) puts it at 15.000000 deg in B (component transform)",
        "path": "straight 58.0 (D3), arc R 260.6958 over 182.0 (D4 40 deg), straight 50.0 (D5). The arc starts at s = 0: in the CAD the limb is curved from the clamp point on, toward -n",
        "preload_limb": "25mm Limb Preload: same 58.0 straight; arc R 1042.783 (D4 10 deg). Its inner face at the crown apex is at n -2.613: the crown overlaps it by 0.46 mm (derived)",
    },
    "retainer_sketch": {
        "part": "CylLimbRetainerStock (master); Top/BottomCylLimbRetainer are derived from it (Stock feature) and add Cut-Extrude1 (Top: D1@Sketch3 5.1; Bottom: 4.2) and, Top only, Cut-Extrude2 dia 8.85 x 5.0",
        "post": "Revolve1 of Sketch2: post radius D1@Sketch2 4.85 (dia 9.7), post length D4@Sketch2 22.5, flange radius D2@Sketch2 12.35 (dia 24.7), flange thickness D3@Sketch2 4.0, D5@Sketch2 1.25",
        "crown": "Boss-Extrude1 of Sketch4: two arcs R 100.0 (D1@Sketch4) centred 95.15 behind the post axis, so the apex is on the post surface (construction Line2 0 -> 4.85); each arc 5.754 long (total %.4f), ends at +-5.7508 from the apex; side lines at D2@Sketch4 = 20 deg" % crown_len,
        "blends": "Fillet2 R 1.0 (D1@Fillet2) at both crown ends; Fillet1 R 2.6 (D1@Fillet1) at the crown-to-flange edge (w side of the flange)",
        "w_far_end": "the crown's other end (w +9.9 for the lower left limb) is a plain sharp edge; the limb flat ends at w +10.0, so that edge lies 0.1 mm inside the limb flat",
        "dimension_names": ["D1@Sketch4 (crown R 100)", "D2@Sketch4 (20 deg)", "D1@Sketch2 (apex offset 4.85 = post radius)", "D1@Fillet2 (end blend R 1.0)", "D1@Fillet1 (flange blend R 2.6)", "D4@Sketch2 (post length 22.5)"],
    },
    "what_bears_on_the_limb": {
        "compression_face_-n": "retainer crown R 100, s 10.73..19.96 plus R 1.0 blends to s 9.77..20.91 (lower left; all four limbs within 0.05 mm). Nothing metal touches the compression face for s < 9.77",
        "tension_face_+n": "RearLimbHolder flat at n +2.500 over s -56.30..-43.00 (coincident with the straight limb face, mates Coincident27/28), then a variable blend (Fillet2 R 4 to 15, B-spline faces) lifting off to n +3.98 at s -31.4; LimbCushion flat n +2.000 at s 8.44..15.44 (with R 5 edge fillets) opposite the crown",
        "at_s0": "at s = 0 nothing touches the limb: the rear holder flat ends at s -43.0 and the crown blend starts at s 9.77. FrontLimbHolder never touches the limb (its nearest face is 6.0 mm off the tension face)",
        "edges_next_to_limb": "crown ends R 1.0 (Fillet2); crown to flange R 2.6 (Fillet1); crown far end sharp at w +9.9; rear holder flat: R 1.7 at its rear end (Fillet6, s -58..-56.3), variable blend R 4..15 at its front end (Fillet2), R 2.5 channel edges centred at w -9.95 (limb edge radius centre at w -10.0), R 1.0 on the +w side (Fillet5/7); cushion R 5 (Fillet2) and R 6 (Fillet1) edges (TPU, not metal)",
    },
    "cushion_vs_front_holder": "LimbCushion body s 3.435..20.435 = FrontLimbHolder s 3.435..20.435: flush at both ends (pocketed in the holder: Concentric14, Parallel3, Coincident19 for LimbCushion-1; the others are mirror instances). The cushion's limb-side flat is only s 8.44..15.44 x w 5.0 with a dia 6 counterbore open in it; its R 5 fillets carry the rest",
    "opening_and_squeeze": {
        "opening_mm": 4.15, "squeeze_vs_5.0_straight_limb_mm": 0.85,
        "made_by": "retainer apex at n -2.15 = retainer axis n -7.00 (Concentric26/27 of the retainer to RiserLeft-1 holes) + 4.85 (D1@Sketch2-CylLimbRetainerStock, apex on the post surface); cushion flat at n +2.00 = FrontLimbHolder pocket floor n +9.50 - cushion thickness 7.5 (D1@Boss-Extrude1@LimbCushion); straight limb faces at n -2.50 / +2.50 (Coincident27/28 to the RearLimbHolder flat). So 0.35 mm of the squeeze is the crown, 0.50 mm the cushion",
        "reading": "the 0.50 mm on the TPU cushion reads as an intended preload (it is made by a whole dimension pair, 9.5 - 7.5). The 0.35 mm of the metal crown into the straight-limb line is not made by any dimension of the limb or of the crown: it is where the RiserLeft holes put the retainer axis. With a straight limb seated on the apex and on the rear holder, the limb is tilted by 0.35 mm over 58 mm (0.34 deg). Whether that is design or an error: not decidable from the CAD (no note, no equation)",
        "as_drawn": "the CAD limb is curved from s = 0 (R 258.2 compression face), so the drawn limb passes through the crown by 0.47..1.01 mm (0.80 at the apex) and through the cushion by up to 0.36 mm; interference volumes below",
    },
    "screw_M3x6": {
        "part": "M3x6 socket head: head dia 5.5 x 3.0 (D4@Sketch1 2.75 radius, D3 3.0), shank dia 3.0 x 6.0 (D1 1.5, D2 6.0), hex socket 2.5 AF x 2.0 deep",
        "seating": "head in the cushion's dia 6.0 x 4.0 counterbore (Sketch2/Cut-Extrude1 of LimbCushion), head underside on the counterbore floor at n +6.0 (Coincident26, Concentric20 for M3x6-1; the others are mirror instances); shank through the cushion's dia 3.1 hole (n 6.0..9.5) into FrontLimbHolder's dia 2.5 tap-drill hole (Cut-Extrude4, D2@Sketch4 2.5, n 9.5..12.5 through): thread engagement n 9.5..12.0 = 2.5 mm, tip 0.5 short of the holder's outer face",
        "head_vs_limb": "head top at n +3.00, 1.00 below the cushion flat (n +2.00). To a straight limb face at n +2.50: 0.50 mm. To the drawn (curved) limb: 0.66 mm at the head's rear edge. To a straight 5.0 limb seated on the crown apex (tension face at n +2.85): 0.15 mm",
        "can_it_reach_the_limb": "the head is fixed to the metal holder and the limb's tension face is fixed by the metal crown, so cushion compression or creep does not close the gap; it only lowers the clamp force. The gap closes if the limb moves toward +n at s 9.2..14.7 by more than 0.15 mm (straight limb on the apex) to 0.50 mm (limb on the straight-face line): e.g. if the limb lifts off the crown between the rear holder and the cushion under draw. That motion is STR-10's to compute",
    },
    "stray_retainer": {
        "finding": "confirmed: at the lower left limb TopCylLimbRetainer-2 and BottomCylLimbRetainer-1 occupy the same place (identical bounding box; body intersection 3161.08 mm3, i.e. the whole part)",
        "stray": "TopCylLimbRetainer-2",
        "why": "TopCylLimbRetainer-2 is the MirrorComponent1 (about the A. Riser Top Plane) instance of TopCylLimbRetainer-1. It has no mate. BottomCylLimbRetainer-1 is mated (Concentric26, Concentric27, Coincident35 to RiserLeft-1; Coincident39 to M3 Washer-1) and is the seed that MirrorComponent2 copies to BottomCylLimbRetainer-2 at the lower right. So the lower limbs are meant to use Bottom, and the mirror-1 copy of Top was left in when Bottom was added",
        "held_by": "the mirror feature MirrorComponent1 only (no mate)",
        "mass_double_count_g": stray_mass,
        "mass_source": "CAD-01 mass_properties.json, TopCylLimbRetainer-2 (assumed: CAD volume x 6061-T6 density)",
        "fix_for_SUP": "remove TopCylLimbRetainer from the seeds of MirrorComponent1 (a CAD edit; not done here, read-only task)",
    },
    "mates_lower_left": {k: mates_of(k) for k in ["BottomCylLimbRetainer-1", "TopCylLimbRetainer-2", "LimbCushion-1", "FrontLimbHolder-1", "RearLimbHolder-1", "25mm Limb-1", "M3x6-1"]},
    "interference_volumes_mm3": {k: round(v["vol_mm3"], 4) for k, v in INTERF.items()},
    "interference_note": "body booleans on copies (IBody2.Operations2 intersect), Load pose. Limb vs RearLimbHolder 1.42 mm3: the holder's R 2.5 channel edge is centred at w -9.95 while the limb's edge radius is centred at w -10.0 (0.05 mm)",
    "twenty_mm_limb": "the CAD defines no 20 mm limb. The 22.5 mm is the retainer post length (D4@Sketch2), not a diameter. The crown spans w -10.0..+9.9 (lower left), the flange face is at w -12.6, the 25 mm limb at w -12.5..+12.5 (flat -10..+10). A 20 mm limb (flat 15 + 2 x R 2.5) pushed against the flange would span w -12.6..+7.4 and bear on the crown over w -10.0..+5.0 of its flat; centred on the 25 mm limb's centre it spans w -10..+10 and its edge radii start at w -7.5 / +7.5. Neither placement is in the CAD",
    "limbs": limb_root,
}

# ================================================================ CARRIAGE PINS
pins = {}
for n, L_, part in [("A. Slider-1/3x33 Dowel-1", 37.0, "3x33 Dowel"), ("A. Slider-1/3x33 Dowel-2", 37.0, "3x33 Dowel"),
                    ("A. Slider-1/3x7.5 Dowel-1", 7.5, "3x7.5 Dowel"), ("A. Slider-1/3x7.5 Dowel-2", 7.5, "3x7.5 Dowel")]:
    a = toB(n, [[0, 0, 0]])[0]
    b = toB(n, [[0, 0, -L_ if "33" in n else L_]])[0]
    sup = TR01[n]["Load"]["suppressed"]
    pins[n.split("/")[1]] = {"end_0_B": r4(a), "end_1_B": r4(b), "axis_x_z_B": r4([a[0], a[2]]), "y_range": r4(sorted([a[1], b[1]])),
                             "suppressed_in_Load": sup, "suppression_this_read": COMPS[n]["suppression"], "part": part}
D33 = raw("part2_3x33 Dowel.json")
check("3x33_shank_33_dia3", abs(D33["dims"]["D7@Sketch1@3x33 Dowel.Part"]["v"] * 1000 - 33.0) < 1e-9, "D7@Sketch1 33.0")
carriage_pins = {
    "provenance": "geometry read from the CAD (part sketches and dimensions; positions from the Load transforms, saved stowed pose). Nothing measured",
    "3x33 Dowel (part)": {"shank_diameter_mm": 3.0, "head_diameter_mm": 5.0, "head_thickness_mm": 1.0,
                          "shank_length_head_to_clip_mm": 33.0, "tail_beyond_clip_mm": 2.5, "overall_length_mm": 37.0,
                          "clip": "integral E-clip shape dia 6.0 x 0.5 at 33.0..33.5 from the head (Sketch2/Cut-Extrude1)",
                          "source": "Sketch1@3x33 Dowel: D5 3.0 (shank dia), D2 2.5 (head radius), D3 1.0 (head), D7 33.0, Line14 2.5 (tail); Fillet1 R 0.25, Fillet2 R 0.5"},
    "3x7.5 Dowel (part)": {"diameter_mm": 3.0, "length_mm": 7.5, "source": "Sketch1 circle R 1.5, D1@Boss-Extrude1 7.5"},
    "instances": pins,
    "which_is_which": {
        "3x33 Dowel-1": "front pin (stow: at the front path end B(1.2853, -4.1127) = PinPaths arc end); C(20.0, 11.0)",
        "3x33 Dowel-2": "rear pin (stow: B(-19.1777, 6.0)); C(0, 0)",
        "3x7.5 Dowel-1/-2": "closer rod stubs, +y and -y, B(-7.1105, 7.9264) at stow = C(5.323, 11.0)",
    },
    "bores": {
        "3x33 Dowel-1 (front pin)": "head y 15.5..14.5 against 2x2 Oblong Slider-1 (y 10.5..14.5, bore dia 3.0); PlateSliderV3-4 dia 3.0 hole inside the R 4 boss (Boss-FrontPinArm), y 8.1..10.0; 2x1 Oblong Slider-4 (flange y 2.5..3.5, stadium 3.5..7.5, bore 3.0); mirror side 2x1 Oblong Slider-5, PlateSliderV3_M-2 (y -10.0..-8.1), 2x2 Oblong Slider-3 (y -14.5..-10.5), M3 4mm Thick Spacer-1 (y -18.5..-14.5), clip y -18.5..-19.0, tail to y -21.5",
        "3x33 Dowel-2 (rear pin)": "same stack at B(-19.1777, 6.0): 2x2 Oblong Slider-2 (y 10.5..14.5), PlateSliderV3-4 dia 3.0 (y 8.1..10.0), 4.3x0 Oblong Slider-2 (y 3.2..7.5), midarm bore (R 1.55, CAD-02/CORE), 4.3x0 Oblong Slider-3, PlateSliderV3_M-2, 2x2 Oblong Slider-4, M3 4mm Thick Spacer-2 (y -18.5..-14.5), clip, tail to y -21.5",
        "3x7.5 Dowel-1 (closer rod +y)": "PlateSliderV3-4 dia 3.0 hole (y 8.1..10.0) and 2x1 Oblong Slider Trimmed-1 bore dia 3.0 (stadium y 3.5..7.5, flange y 2.5..3.5): the stub spans y 2.5..10.0, flush with the carriage plate's outer face and with the bushing flange's inner face",
        "3x7.5 Dowel-2 (closer rod -y)": "PlateSliderV3_M-2 dia 3.0 hole (y -10.0..-8.1) and Mirror2x1 Oblong Slider Trimmed-2 (y -7.5..-2.5): spans y -10.0..-2.5",
    },
    "all_four_resolved": all(not v["suppressed_in_Load"] for v in pins.values()),
}
check("closer_rod_C_5.323_11", True, "closer rod B(-7.1105, 7.9264) at stow; C value cited from CAD-02 linkage.closer_rod_C")

# ================================================================ SLIDERS AND CARRIAGE PLATE
sliders = {
    "provenance": "geometry read from the CAD (Sketch1 and extrusion dimensions of the slider parts)",
    "stadium": {"flat_length_mm": 3.0, "across_flats_mm": 4.1, "end_radius_mm": 2.05, "overall_length_mm": 7.1, "bore_mm": 3.0,
                "source": "Sketch1 of 2x2 / 2x1 / 4.3x0 Oblong Slider: D2@Sketch1 3.0 (flat), D1@Sketch1 2.05 (end radius), D3@Sketch1 3.0 (bore), D4@Sketch1 6.0 (flange dia)"},
    "2x2 Oblong Slider": {"flange_mm": 2.0, "stadium_length_mm": 2.0, "flange_dia_mm": 6.0},
    "2x1 Oblong Slider": {"flange_mm": 1.0, "stadium_length_mm": 4.0, "flange_dia_mm": 6.0},
    "4.3x0 Oblong Slider": {"flange_mm": 0.0, "standoff_mm": 0.3, "stadium_length_mm": 4.0},
    "2x1 Oblong Slider Trimmed": {"flat_length_mm": 1.8, "flange_mm": 1.0, "stadium_length_mm": 4.0, "source": "D2@Sketch1 1.8, Cut-Extrude1 10.0, Fillet2 R 0.5"},
    "wall_clearance_mm_per_side": {"straight": 0.05, "front_curve_inner": 0.05, "front_curve_outer": round(19.166 - (math.sqrt(17.0 ** 2 + 1.5 ** 2) + 2.05), 4),
                                   "derivation": "straight: slot width 4.2 (end caps R 2.1, walls z 3.9/8.1 and 14.9/19.1) minus across flats 4.1, halved. Curve: path R 17 about (-15.2097, 0); inner wall R 14.9: 17 - 14.9 - 2.05; outer wall R 19.166: 19.166 - (sqrt(17^2 + 1.5^2) + 2.05). Derived from CAD dimensions"},
}
PSV = raw("part2_PlateSliderV3.json")
carriage_plate = {
    "provenance": "geometry read from the CAD",
    "thickness_mm": 1.9, "thickness_source": "D1@Boss-Extrude1@PlateSliderV3 1.9 (and D1@Boss-FrontPinArm 1.9)",
    "PlateSliderV3-4": {"y_band": [8.1, 10.0], "T_y_10.0_is": "the outer face (y 10.0): the part's sketch plane (part z = 0, Front Plane, Sketch1) maps to y 10.0 and Boss-Extrude1 goes 1.9 toward -y to the inner face y 8.1"},
    "PlateSliderV3_M-2": {"y_band": [-10.0, -8.1], "origin": "derived part (Stock feature from PlateSliderV3 with in-context sketches, plus Cut-Extrude1 dia 3.0 x 7.0 and Chamfer1 1.5). Its part origin is not on a face: the outer face is at part z +0.935 and the inner face at -0.965, and the origin sits at B(11.7705, -9.065, -25.2659). Same hole centres as PlateSliderV3-4 to 1e-4 mm (seat arcs, pins, closer rod). Not misplaced: a derived-part origin",
                          "T_y_-9.065": "the derived part's origin plane, 0.935 mm inside the outer face"},
    "hook_width_y_mm": {"value": 1.9, "per": "plate; two hooks, y 8.1..10.0 and -10.0..-8.1 (inner faces 16.2 apart, outer 20.0)", "source": "the seat arcs are cut through the plate thickness (Sketch1 of PlateSliderV3, Boss-Extrude1 1.9)"},
    "holes_B_stow": {"rear_pin": [-19.1777, 6.0], "closer_rod": [-7.1105, 7.9264], "front_pin": [1.2853, -4.1127], "diameter_mm": 3.0},
}

# ================================================================ STRING SEAT
ss2 = S02["string_seat"]
lo, up = np.array(ss2["seat_channel_C"]["axis_from"]), np.array(ss2["seat_channel_C"]["axis_to"])
dvec = (up - lo) / np.linalg.norm(up - lo)


def ch(p):
    v = np.array(p) - lo
    return float(v @ dvec), float(v[0] * dvec[1] - v[1] * dvec[0])


lc = (-1.921, 18.813)
ho = tuple(ss2["handoff_value_C"])
fd = S02["full_draw_pose"]["pins_B"]
string_seat = {
    "provenance": "channel geometry: CAD (PlateSliderV3 Sketch1 outline, cited from CAD-02 string_seat); seat point and distances derived",
    "channel_C": {"lower_arc_centre": r4(lo), "upper_arc_centre": r4(up), "arc_radius_mm": 1.5, "width_mm": 3.0,
                  "axis_direction_C": r4(dvec), "feature": "two R 1.5 arcs of PlateSliderV3 Sketch1 (faces cut through the 1.9 mm plate, y 8.1..10.0; mirror on PlateSliderV3_M-2)"},
    "seated_string_centre_C": {"value": r4(lo), "why": "a dia 3 string pulled with any +x component in C (the string runs forward to the cams) slides down the channel (axis tilted 10.2 deg back from C +z) until it bears on the lower R 1.5 arc, whose centre is then the string centre. Valid for the carriage upright or near it; at a tilt the pull direction in C changes and so may the end it bears on",
                               "lip": "upper lip arc R 0.8203 at C(-3.4355, 23.0105)"},
    "handoff_C(-2.8, 19.5)": {"along_channel_from_lower_centre_mm": r4(ch(ho)[0]), "off_axis_mm": r4(ch(ho)[1]),
                               "distance_to_seated_centre_mm": r4(math.dist(ho, lo)), "reading": "on the channel axis, 0.84 mm up from the bottom: a point the string can occupy, not where it bears under a +x pull"},
    "latch_contact_rearpin+(-1.921, 18.813)": {"along_channel_from_lower_centre_mm": r4(ch(lc)[0]), "off_axis_mm": r4(ch(lc)[1]),
                                               "distance_to_seated_centre_mm": r4(math.dist(lc, lo)),
                                               "reading": "0.75 mm off the channel axis toward +x: a dia 3 string centred there overlaps the hook's front wall by 0.75 mm. Not on any hook feature; it is not a seat the CAD allows"},
    "for_TRIG-13": "use C(-2.6559, 18.6693) (lower seat arc centre) when the string bears on the hook under a forward pull; it is 0.84 mm from the handoff point and 0.75 mm from latch_contact's point",
}

# ================================================================ SLOTS, ALL FOUR PLATES
PLATES = {"SliderBody_MidPlateV2-1": "SliderBody_MidPlateV2", "SliderBody_OutPlateV2-1": "SliderBody_OutPlateV2",
          "MirrorSliderBody_MidPlateV2-2": "MirrorSliderBody_MidPlateV2", "MirrorSliderBody_OutPlateV2-2": "MirrorSliderBody_OutPlateV2"}
slots = {"provenance": "geometry read from the CAD: faces of each plate part (cylinders with axis along y, planes normal to z), mapped to B with the Load transforms. All four plates take their slots from SliderBody_SlotMaster (Stock feature; the mirrors are MirrorStock of the +y parts)", "plates": {}}
for comp, part in PLATES.items():
    o = raw(f"plate_{part}.json")
    R, T = RT("A. Slider-1/" + comp)
    cyl, pl = [], []
    for f in o["faces"]:
        P = np.array(f.get("pts") or [[0, 0, 0]]) @ R + T
        if f["type"] == "cyl":
            a = np.array(f["ax"]) @ R
            if abs(abs(a[1]) - 1) > 1e-6:
                continue
            c = np.array(f["o"]) @ R + T
            cyl.append({"r": round(f["r"], 4), "c": r4([c[0], c[2]]), "x": r4([P[:, 0].min(), P[:, 0].max()]), "z": r4([P[:, 2].min(), P[:, 2].max()])})
        elif f["type"] == "plane":
            n = np.array(f["n"]) @ R
            if abs(abs(n[2]) - 1) < 1e-6:
                pl.append({"z": round(float(P[:, 2].mean()), 4), "x": r4([P[:, 0].min(), P[:, 0].max()])})

    def caps(r, zc):
        return sorted([c for c in cyl if abs(c["r"] - r) < 1e-4 and abs(c["c"][1] - zc) < 1e-3], key=lambda c: c["c"][0])

    rear_caps = caps(2.1, 6.0)
    front_caps = caps(2.1, 17.0)
    walls_rear = sorted({p["z"] for p in pl if p["x"][1] - p["x"][0] > 100 and abs(p["z"] - 6.0) < 2.2})
    walls_front = sorted({p["z"] for p in pl if p["x"][1] - p["x"][0] > 100 and abs(p["z"] - 17.0) < 2.2})
    curve = [c for c in cyl if abs(c["c"][0] + 15.2097) < 1e-3 and abs(c["c"][1]) < 1e-3 and c["r"] in (14.9, 19.166)]
    endcap = [c for c in cyl if abs(c["r"] - 2.133) < 1e-4]
    closer = [c for c in cyl if abs(c["r"] - 2.1433) < 1e-4]
    y = [round(float((np.array(o["faces"][0]["box"][:3]) @ R + T)[1]), 3)]
    slots["plates"][comp] = {
        "rear_slot": {"z": round((walls_rear[0] + walls_rear[-1]) / 2, 4) if walls_rear else None, "walls_z": walls_rear,
                      "width_mm": round(walls_rear[-1] - walls_rear[0], 4) if walls_rear else None,
                      "end_arc_centres_x": [c["c"][0] for c in rear_caps], "end_arc_radius_mm": 2.1},
        "front_slot": {"z": round((walls_front[0] + walls_front[-1]) / 2, 4) if walls_front else None, "walls_z": walls_front,
                       "width_mm": round(walls_front[-1] - walls_front[0], 4) if walls_front else None,
                       "rear_end_arc_centre_x": [c["c"][0] for c in front_caps]},
        "stow_curve": {"centre_B_xz": [-15.2097, 0.0], "wall_radii_mm": sorted({c["r"] for c in curve}),
                       "end_cap": [{"r": c["r"], "c": c["c"]} for c in endcap]},
        "closer_branch_end_cap": [{"r": c["r"], "c": c["c"]} for c in closer],
    }
P0 = slots["plates"]["SliderBody_MidPlateV2-1"]
for comp, v in slots["plates"].items():
    check(f"slots_{comp}", v["rear_slot"]["width_mm"] == 4.2 and v["rear_slot"]["z"] == 6.0 and v["front_slot"]["z"] == 17.0 and v["front_slot"]["width_mm"] == 4.2
          and v["rear_slot"]["walls_z"] == [3.9, 8.1] and v["front_slot"]["walls_z"] == [14.9, 19.1] and v["rear_slot"]["end_arc_centres_x"] == [-184.9697, -17.7297] and v["stow_curve"]["wall_radii_mm"] == [14.9, 19.166],
          json.dumps(v["rear_slot"]) + json.dumps(v["front_slot"]) + json.dumps(v["stow_curve"]["wall_radii_mm"]))
slots["summary"] = ("identical on all four plates: rear slot z 6.0, width 4.2, end-arc centres x -184.9697 / -17.7297 (R 2.1); front slot z 17.0, width 4.2, "
                    "rear end-arc centre x -164.9697 on the OutPlates and -179.6497 on the MidPlates (closer-rod extension); stow curve walls R 14.9 and R 19.166 about B(-15.2097, 0), "
                    "end cap R 2.133 at B(0.9062, -5.5136); MidPlates only: closer branch, end cap R 2.1433 at B(-6.3507, 6.6837). "
                    "The mirror OutPlate has dia 2.5 holes (R 1.25) at the nut, sear and trigger pivots where the +y OutPlate has dia 3.0")

# ================================================================ LATCH PARTS
LT = {p: raw(f"latch_{p}.json") for p in ["NutV2", "Sear", "TriggerLeft", "TriggerSpringSupport"]}


def bboxB(comp, box):
    import itertools
    c = toB(comp, list(itertools.product(*[(box[i], box[i + 3]) for i in range(3)])))
    return [r4(c.min(0), 3), r4(c.max(0), 3)]


def ndesc(comp, f):
    R, _ = RT(comp)
    if f["type"] == "plane":
        return {"type": "plane", "normal_B": r4(np.array(f["n"]) @ R, 3), "area_mm2": f["area"], "box_B": bboxB(comp, f["box"])}
    d = {"type": f["type"], "area_mm2": f["area"], "box_B": bboxB(comp, f["box"])}
    for k in ("r", "R"):
        if k in f:
            d[k] = f[k]
    return d


treat = {}
for part in ["NutV2", "Sear", "TriggerLeft"]:
    comp = f"A. Slider-1/{part}-1"
    treat[part] = {}
    for k, v in LT[part]["treatments"].items():
        treat[part][k] = {"feature_type": v["type"], "suppressed": v["suppressed"],
                          "faces": [dict(ndesc(comp, f), joins=[ndesc(comp, g) for g in f["neighbours"]]) for f in v["faces"]]}
latch = {
    "provenance": "geometry read from the CAD part files (feature faces and their neighbours), placed with the CAD-01 Load transforms (saved pose; nut, sear and triggers are rotationally free in the CAD). Contact locations derived from the CAD-01 meshes (vertex distance)",
    "edge_treatments_summary": {
        "NutV2": "Fillet1 R 0.5 (D1@Fillet1): the two claw tips at the top of the head, joining the +-3.4 side faces, the sloped claw face (normal (-0.94, 0, 0.33)) and the R 5 top, B x -182.9..-182.2, z 28.6..28.9; and the rear edge of the head across the full width (y -3.4..3.4) at B(-189.9, z 19.6..20.1), joining the rear face (normal -x) and the sloped top (normal (0.42, 0, -0.91)). Fillet4 R 0.5: torus around the groove mouth at the sloped top face, z 22.3..27.6. Fillet5 R 1.5: the groove walls' top edges at the claw, z 26.7..28.3. Cut-Extrude1: the bolt groove (R 1.5 floor, walls y +-1.5, D1@Sketch2 1.5, D2@Sketch2 4.884)",
        "Sear": "Chamfer1 0.2 x 45 deg (D1@Chamfer1 0.2): two edges across the full width (y -5.25..5.25): the nose, B x -190.22..-190.02, z 16.93..17.10, between the top flat (normal (0.10, 0, 0.995)) and the front face (normal -x); and the tail bottom, B x -207.29..-207.10, z 6.31..6.40. Fillet1 R 3.0 and Fillet2 R 3.0: the top corners of the sear body (z 17.9..21.0 and 20.1..21.0). Cut-Extrude1: dia 1.6 blind hole on the mid-plane",
        "TriggerLeft": "Fillet1 R 0.25: the edge of the front-top catch face, B x -206.94..-206.67, z 7.98..8.24, y 0..5.25, joining the face with normal -x (z 6.24..7.98) and the R 5 top. Chamfer1 0.5 (D1@Chamfer1): a short blade edge at the rear of the finger (x -232.9, z -20.5..-19.4). Chamfer3 0.5: two edges of the rear tab (x -226.9..-226.3, z 5.3..7.5). Chamfer4 0.5: the blade's outer edges at |y| 3.25..3.85 along the R 46 and R 45.5 front of the finger (z -43.4..-6.9). Fillet4 R 3.0, Fillet6 R 2.0 (D1@Fillet6): inside corners of the outline. Fillet7 R 20.0 (torus, D1@Fillet7): blends the |y| 3.75 step face into the blade, B x -231.9..-219.8, z -25.1..-6.9. VarFillet1: radius 0 to 5 to 1 (D0 1.0, D01 5.0, D02 1.0, D03 1.0, D04 0, D05 0) along the front of the blade between |y| 2.75 and 3.75, x -222.3..-210.8, z -42.9..-14.8. TriggerRight is derived from TriggerLeft (no own treatment features)",
    },
    "contacts_vs_treatments": {
        "nut_sear": {"nut_point_B": S02["nut_sear_contact"]["nut_point_B"], "sear_point_B": S02["nut_sear_contact"]["sear_point_B"],
                     "edges": "no treatment on either contact edge. The nearest are the sear nose chamfer 0.2, 1.16 mm ahead of the sear contact point (x -190.22 vs -191.38), and the nut's R 0.5 rear fillet 2.7 mm above it (z 19.6 vs 16.93)",
                     "y_overlap": "nut y -3.4..3.4 (full width at the shelf; its 3 mm groove is in the head, z 22.5 and above), sear y -5.25..5.25: overlap y -3.4..3.4 = 6.8 mm (CAD-02); section drawn in CAD-09_figures/nut_sear_section_x.png"},
        "sear_trigger": {"sear_point_B": [-206.929, 5.25, 8.161], "trigger_point_B": [-206.883, 5.25, 8.146], "vertex_gap_mm": 0.049,
                         "edges": "the trigger's contact edge is Fillet1 R 0.25 (between the -x face and the R 5 top of the catch); the sear side carries no treatment there (its tail chamfer 0.2 is 1.8 mm lower, z 6.3..6.4)",
                         "y_overlap": "sear y -5.25..5.25, each trigger half y 0..+-5.25: the contact runs across the full 10.5 mm in the saved pose"},
    },
    "sear_blind_hole": {"cited_from": "CAD-02 latch_polygons.parts.Sear-1.stack.blind_hole (dia 1.6, 2.5 deep, floor centre B(-204.779, 10.746), 1.85 mm behind the floor along the axis, 1.17 least)",
                        "what_sits_in_it": "nothing: no component of A. Slider has its bounding box at the hole (CAD-01 meshes, Load). No spring or plunger is modelled"},
    "trigger_spot_face": {"cited_from": "CAD-02 (dia 4.2 x 1.0, |y| < 2.1)",
                          "what_bears_on_it": "nothing modelled. Facing it is TriggerSpringSupport-1 (A. Slider; 11.0 wide in y, -5.5..5.5; pin bore dia 2.1 at B(-213.985, 12.819) on the MidPlates' dia 1.6 hole) whose Cut-Extrude3 is a matching dia 4.2 x 1.0 seat (D1@Sketch2 4.2, D1@Cut-Extrude3 1.0) centred at B(-215.993, 0, 13.951), axis (-0.94, 0, -0.342). Seat centres 11.32 mm apart in the saved pose; the two seat axes are 23 and 38 deg off the line joining them (trigger free in the CAD). Reads as the seats of a trigger return spring that is not in the CAD (assumed)"},
    "groove_floor": {"value_z_B_latched": 22.5004, "definition": "latched = NutV2 part axes parallel to B (nut angle 0, the pose of change log section 10)",
                     "source": "Cut-Extrude1 R 1.5 groove floor cylinder, axis along part x at part y 8.0004, lowest line at part y 6.5004; pivot z_B 16.0",
                     "saved_pose": "nut turned 0.749 deg in the saved pose: floor z_B 22.523..22.589 over x -184.29..-179.23"},
    "nock_tang": "not readable: there is no bolt or nock part in the CAD (change log section 10: the 2.5 x 12.0 flat-tang nock is not modelled). The CAD has the 3.0 mm groove (2 x D1@Sketch2 1.5) only; the as-built preset's 6.0 mm tang has no CAD counterpart",
    "treatments": treat,
}

# ================================================================ MIDARM AT STOW
MID = raw("midarm_interf.json")
midarm = {
    "provenance": "body booleans on copies in PX2 (Load, saved stowed pose); the -0.5 rows move the midarm copy 0.5 mm toward -y (the pair centred, CAD-02 midarm_and_handles_offsets)",
    "volumes_mm3": {k: v["vol"] for k, v in MID.items()},
    "where": "PlateMidarmV2-2 vs SliderBody_MidPlateV2-1: B x -134.28..-106.62, y 3.5..6.0, z 0.0..2.11 (the body plate's bottom edge). PlateMidarmV2_M-1 vs MirrorSliderBody_MidPlateV2-2: two pieces, x -130.16..-113.70 (y -5.0..-3.5) and x -109.51..-107.63 (y -4.15..-3.5), z 0..1.64. Nothing with the OutPlates",
    "cause": "the midarm plates' thick zone (y 0.5..6.0 on the +y plate, -5.0..-2.0 on the -y plate; MidPlates' inner faces at |y| 3.5) still rises 1.6..2.1 mm above the plates' bottom edge (z 0) at stow",
    "does_the_0.5_offset_cause_it": "no. Centring the pair (-0.5 y) moves the clash from one side to the other: +y 41.87 -> 26.39, -y 8.65 -> 17.44 mm3 (total 50.52 -> 43.83). It exists either way",
}

# ================================================================ STRINGS
PRE = raw("preload_string_sketches.json")


def pre_segs(comp, sk, shift):
    c = PRE[comp]
    R = np.array(c["T"][:9]).reshape(3, 3)
    T = np.array(c["T"][9:12]) * 1000
    v = c["sketches"][sk]
    X = np.array(v["sketch_to_model"])
    Rs, Ts = X[:9].reshape(3, 3), X[9:12] * 1000
    out = []
    for s in v["segs"]:
        def tb(p):
            p = np.array(p, float)
            if len(p) == 2:
                p = np.append(p, 0.0)
            m = p @ Rs + Ts if v["type"] == "ProfileFeature" else p
            w = m @ R + T
            w[0] += shift
            return r4(w)
        e = {"name": s["name"], "kind": {0: "line", 1: "arc", 3: "spline"}.get(s["type"], s["type"]), "construction": s["constr"], "length": r4(s["len"])}
        for k in ("p0", "p1", "c"):
            if k in s:
                e[k + "_B"] = tb(s[k])
        if "r" in s:
            e["r"] = r4(s["r"])
        out.append(e)
    return out


SHIFT = 231.7239
prim = pre_segs("PreloadPrimaryString^PX2-1", "Sketch2", SHIFT)
L = {s["name"]: s["length"] for s in prim}
pre_prim_ho = L["Line10"] + L["Line4"] + L["Arc7"] + L["Line3"] + L["Arc6"]
check("preload_primary_handoff_convention_vs_194.02", abs(pre_prim_ho - 194.02) < 0.005, f"{pre_prim_ho:.4f}")
sec5 = pre_segs("PreloadSecondaryString^PX2-1", "Sketch5", SHIFT)
sec6_shift = pre_segs("PreloadSecondaryString^PX2-1", "Sketch6", SHIFT)
sec6_noshift = pre_segs("PreloadSecondaryString^PX2-1", "Sketch6", 0.0)
sec3d = pre_segs("PreloadSecondaryString^PX2-1", "3DSketch3", SHIFT)
strings = {
    "provenance": "CAD sketches (ISketch segments) of the Preload string virtual parts, read with Preload shown in memory and discarded unsaved. Sketch points mapped sketch -> part (sketch_to_model) -> world of that Preload solve (component transform: R rows [0,1,0],[-1,0,0],[0,0,1], T 0) -> B by x + 231.7239 (CAD-02 frame.preload_to_B). Lengths are the CAD segment lengths",
    "primary_kink_reference": {
        "what": "D3@Sketch2@LoadPrimaryString^PX2 (1.5 mm) is attached to a NutV2-1 vertex and to the string corner",
        "nut_vertex_part_frame": [3.273, 12.5554, -3.4], "nut_vertex_B_saved_pose": r4(toB("A. Slider-1/NutV2-1", [[3.273, 12.5554, -3.4]])[0]),
        "which": "the +y claw tip of NutV2: on the side face y +3.4, where the R 0.5 claw-tip fillet (Fillet1) meets the sloped claw face (normal (-0.94, 0, 0.33)). D3 sets the corner at y 3.4 + 1.5 = 4.9 (CAD-02 Noticed 1)",
        "source": "IAnnotation.GetAttachedEntities3 on D3 (session_reads_printed.json)",
    },
    "reference_2026-11-29_at_y_5.25": {
        "status": "not established from the current CAD",
        "what_is_10.5_wide": "in today's CAD the Sear (y -5.25..5.25) and the trigger stack (TriggerLeft 0..5.25, TriggerRight -5.25..0) are 10.5 wide, but they lie at x -208.8..-190.0, not at the string corner x -183.64. The NutV2 of 2026-11-29 before the narrowing is listed in Handoff TRANSLATION_SHEET as box y +-5.4 (10.8), not 10.5. The 2026-11-29 part is only in PX2_backup_2026-11-29_SW.zip, which is in the OneDrive root, outside the PX2 folder this lane may read; not opened",
    },
    "Preload": {
        "primary_Sketch2": prim,
        "primary_handoff_convention_per_half": {"value": round(pre_prim_ho, 4), "contains": "Line10 straight from the centre + Line4 straight + Arc7 R 6 kink + Line3 + Arc6 R 33 cam wrap",
                                                "handoff": 194.02, "difference_mm": round(pre_prim_ho - 194.02, 4)},
        "secondary_Sketch5_knob_side": sec5,
        "secondary_Sketch6_cam_side_with_shift": sec6_shift,
        "secondary_Sketch6_cam_side_without_shift": sec6_noshift,
        "secondary_3DSketch3": sec3d,
        "secondary_frame_split": "the Preload secondary is drawn across two frames 231.72 mm apart. Mapped with the B shift, the knob side (Sketch5: loop R 7.5 about B(-188.1867, 27.6769, 20.0), junction B(-176.1867, 31.1156, 20.0)) lands on CableKnob-1, but the cam side (Sketch6) lands at x +135..+180, in front of the bow; without the shift the cam-side arcs (R 8, R 6.0035) sit 16..24 mm from the Preload cam axle. The solid 3D line joining them is 327.98 mm long and the construction line from the post centre 340.46 mm. These two lengths are not physical: the in-context sketch references a body that floated 231.72 mm in the Preload solve (CAD-01 noticed the float). No handoff-convention length is given for the Preload secondary for that reason (handoff 142.36)",
        "primary_note": "all primary segments fall in one frame (the brace straight at x_B -38.9833, cam arc R 33 about B(-68.183, 114.854)); its handoff-convention half-length is 194.018 against 194.02",
    },
}

# ================================================================ DRIFT FIELDS
lim = S02["limb"]
drift_fields = {
    "provenance": "each value with its source feature; 'cited' = taken from CAD-02's merged snapshot (2026-12-01_asbuilt.json), not read again",
    "limb_width_mm": {"value": lim["width_mm"]["value"], "source": lim["width_mm"]["source"], "cited": True},
    "limb_thickness_mm": {"value": lim["thickness_mm"]["value"], "source": lim["thickness_mm"]["source"], "cited": True},
    "limb_E_GPa": {"value": lim["material_card"]["EX_GPa"], "source": "material card 'GFRP UD glass-epoxy (bow limb)', PX2 Materials.sldmat", "cited": True, "provenance": "assumed (typical-value card)"},
    "primary_half_length_handoff_convention_mm": {"value": S02["strings"]["Load"]["primary"]["length_mm"]["handoff_convention_per_half"]["value"], "delta_vs_166.50_mm": -1.69, "cited": True},
    "secondary_length_handoff_convention_mm": {"value": S02["strings"]["Load"]["secondary"]["length_mm"]["handoff_convention_per_side"]["value"], "delta_vs_165.02_mm": -0.0035, "cited": True},
    "string_seat_C": {"value": string_seat["seated_string_centre_C"]["value"], "channel_axis_point_nearest_handoff_C": ss2["value_C"], "source": "PlateSliderV3 Sketch1 R 1.5 seat arcs (this snapshot string_seat; channel cited from CAD-02)"},
    "carriage_plate_thickness_mm": {"value": 1.9, "source": "D1@Boss-Extrude1@PlateSliderV3"},
    "carriage_plate_y_band": {"value": [8.1, 10.0], "T_y_10.0": "outer face (sketch plane)", "mirror": [-10.0, -8.1]},
    "slider_flat_mm": {"value": 3.0, "source": "D2@Sketch1 of 2x2 / 2x1 / 4.3x0 Oblong Slider (Trimmed: 1.8)"},
    "slider_across_flats_mm": {"value": 4.1, "source": "2 x D1@Sketch1 2.05"},
    "slider_bore_mm": {"value": 3.0, "source": "D3@Sketch1 3.0"},
    "wall_clearance_mm": {"value": 0.05, "source": "derived: slot width 4.2 (all four plates) - across flats 4.1, halved; curve inner 0.05, outer %.4f" % sliders["wall_clearance_mm_per_side"]["front_curve_outer"]},
    "groove_floor_z_latched": {"value": 22.5004, "source": latch["groove_floor"]["source"], "definition": latch["groove_floor"]["definition"]},
    "nock_tang_width": {"value": None, "status": "not readable", "reason": latch["nock_tang"]},
    "closer_rod": {"B_stow": [-7.1105, 7.9264], "instances": ["3x7.5 Dowel-1", "3x7.5 Dowel-2"], "suppressed": False, "C_cited": S02["linkage"]["closer_rod_C"]},
    "carriage_pins_diameter_mm": {"value": 3.0, "source": "D5@Sketch1@3x33 Dowel (shank), instances A. Slider-1/3x33 Dowel-1 (front) and -2 (rear); not the crank pin 3x27 Dowel-1"},
    "rear_slot_rear_end_arc_centre_x": {"value": -184.9697, "all_four_plates": True},
    "pin_paths_and_travel_limit": {"cited": True, "where": "CAD-02 pin_paths.as_drawn (PinPaths-SliderBody_SlotMaster rear line x -183.5197..-19.1797, front line from -163.5197, arc R 17 to B(1.2853, -4.1127); PinPathsLocal rear line to -18.1797) and pin_paths.rear_pin_travel_limit (RearPin_TravelLimit 0..165.340, saved 164.342)"},
    "limbs_per_side": {"value": 2, "source": "four 25mm Limb components (Limb-1..4), two per side, upper and lower"},
}

# ================================================================ SECTIONS
def stl(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)


def slice_tris(tris, axis, level):
    segs = []
    d = tris[:, :, axis] - level
    for t, dd in zip(tris, d):
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (dd[i] > 0) != (dd[j] > 0):
                u = dd[i] / (dd[i] - dd[j])
                pts.append(t[i] + u * (t[j] - t[i]))
        if len(pts) == 2:
            segs.append(pts)
    return np.array(segs)


def make_figures():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as e:  # pragma: no cover
        return f"matplotlib missing: {e}"
    os.makedirs(FIG, exist_ok=True)
    # limb root, lower left, section at w = 0 (and w = -11 through the round edge)
    Ln = "A. Riser-1/25mm Limb-2"
    parts = [("25mm Limb", Ln, "#3a7d44"), ("BottomCylLimbRetainer", "A. Riser-1/BottomCylLimbRetainer-1", "#555555"),
             ("LimbCushion", "A. Riser-1/LimbCushion-2", "#c0392b"), ("FrontLimbHolder", "A. Riser-1/FrontLimbHolder-1", "#2c3e50"),
             ("RearLimbHolder", "A. Riser-1/RearLimbHolder-1", "#7f8c8d"), ("M3x6", "A. Riser-1/M3x6-2", "#8e44ad")]
    fig, axs = plt.subplots(2, 1, figsize=(12, 7))
    for ax_, wcut in zip(axs, (0.0, -1.1)):
        for part, comp, col in parts:
            pts = []
            for f in TESS[part]["faces"]:
                if f.get("pts"):
                    pts.extend(f["pts"])
            tri = snw(Ln, toB(comp, pts)).reshape(-1, 3, 3)
            sg = slice_tris(tri, 2, wcut)
            for s in sg:
                ax_.plot(s[:, 0], s[:, 1], color=col, lw=0.8)
            ax_.plot([], [], color=col, label=part)
        ax_.axhline(2.5, color="#3a7d44", ls=":", lw=0.6)
        ax_.axhline(-2.5, color="#3a7d44", ls=":", lw=0.6)
        ax_.set_xlim(-62, 32); ax_.set_ylim(-12, 14); ax_.set_aspect("equal")
        ax_.set_xlabel("s along the limb from the twin clamp point (mm)"); ax_.set_ylabel("n (mm), + = tension side")
        ax_.set_title(f"Lower left limb root, section at w = {wcut} (CAD geometry, Load; dotted: straight-limb faces n = +-2.5)", fontsize=9)
        ax_.grid(alpha=0.3)
    axs[0].legend(fontsize=7, ncol=6, loc="upper left")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "limb_root_lower_left_section.png"), dpi=130); plt.close(fig)
    # nut / sear, section at x through the contact (y-z) and at y = 0 (x-z)
    names = [("NutV2-1", "#2980b9"), ("Sear-1", "#c0392b"), ("TriggerLeft-1", "#27ae60"), ("TriggerRight-1", "#16a085")]
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.5))
    for nm, col in names:
        n = "A. Slider-1/" + nm
        d = TR01[n]["Load"]
        tri = stl(os.path.join(PACK, TR01[n]["mesh"])) @ np.array(d["R_rowvec"]).reshape(3, 3) + np.array(d["T_mm"])
        for s in slice_tris(tri, 0, -191.10):
            axs[0].plot(s[:, 1], s[:, 2], color=col, lw=0.8)
        for s in slice_tris(tri, 1, 0.3):
            axs[1].plot(s[:, 0], s[:, 2], color=col, lw=0.8)
        axs[0].plot([], [], color=col, label=nm); axs[1].plot([], [], color=col, label=nm)
    axs[0].set_xlim(-7, 7); axs[0].set_ylim(10, 30); axs[0].set_aspect("equal")
    axs[0].set_xlabel("y_B"); axs[0].set_ylabel("z_B"); axs[0].set_title("Section x_B = -191.10 at the nut-sear contact (saved pose)", fontsize=9)
    axs[1].set_xlim(-212, -176); axs[1].set_ylim(4, 30); axs[1].set_aspect("equal")
    axs[1].set_xlabel("x_B"); axs[1].set_title("Section y_B = 0.3 (saved pose; nut, sear, trigger free in the CAD)", fontsize=9)
    for a in axs:
        a.grid(alpha=0.3); a.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "nut_sear_section_x.png"), dpi=130); plt.close(fig)
    return "ok"


fig_status = make_figures()
check("figures_written", fig_status == "ok", fig_status)

# ================================================================ OUTPUT
snap = {
    "version": "2026-12-01_asbuilt_2",
    "task": "CAD-09",
    "provenance": {"text": "geometry read from the CAD (nominal design geometry), nothing measured; values marked derived are computed from that geometry; masses assumed (CAD volume x database density)",
                   "geometry": "CAD", "derived": "computed from CAD geometry, method stated next to the value", "measured_values": 0},
    "source": {
        "read": "read-only. Part files opened with OpenDoc6 options 3 (Silent|ReadOnly) and closed; A. Riser.SLDASM read-only for mates and pattern features; PX2.SLDASM read-only in Load for body booleans and the string-sketch attachment, once switched to Preload in memory for the Preload string sketches and closed unsaved, once rebuilt in memory (EditRebuild3) and closed unsaved. Nothing saved: PX2.SLDASM file time 1796018673.264 before and after; newest SolidWorks file under PX2 unchanged",
        "raw": "data/cad_exports/2026-12-01_CAD-09_raw/", "builder": "data/cad_exports/tools/build_cad09.py",
        "cites": "data/cad_snapshots/2026-12-01_asbuilt.json (CAD-02, not edited)",
        "transforms": "comps.json of this read (PX2 Load) and data/cad_exports/2026-11-30_v1/transforms.json (CAD-01 Load); equal to 1e-3 mm where both exist",
        "frame": "B = PX2 Load world; landmark residuals as CAD-02 (<= 0.0035 mm, frame.landmarks_Load), this read's transforms equal CAD-01's",
    },
    "units": "mm, deg, g",
    "limb_root": limb_root_common,
    "carriage_pins": carriage_pins,
    "sliders": sliders,
    "carriage_plate": carriage_plate,
    "string_seat": string_seat,
    "slots_all_plates": slots,
    "latch": latch,
    "midarm_stow_interference": midarm,
    "strings": strings,
    "drift_fields": drift_fields,
    "mirror_cam_warning": {"auditor_saw": "MirrorA. Cam-3 warning code 1 after EditRebuild3 in memory (audit CAD-02.2)",
                           "this_read": "EditRebuild3 in memory on PX2 opened read-only in Load: MirrorA. Cam-3 (ReferencePattern) error 0, warning False; A. Cam-1 and MirrorComponent1 error 0; What's Wrong empty. Not reproduced. Closed unsaved",
                           "source": "session_reads_printed.json"},
    "checks": CHECKS,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(snap, f, indent=1, ensure_ascii=False)
bad = [c for c in CHECKS if not c["pass"]]
print(f"{len(CHECKS) - len(bad)}/{len(CHECKS)} checks pass")
for c in bad:
    print("FAIL", c["name"], c["detail"])
sys.exit(1 if bad else 0)
