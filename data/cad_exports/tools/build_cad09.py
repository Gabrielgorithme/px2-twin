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


def dim(obj, name):
    """One display dimension of a raw part read (name like 'D1@Sketch4'), lengths in mm, angles in rad."""
    hits = [v for k, v in obj["dims"].items() if k.startswith(name + "@")]
    if len(hits) != 1:
        raise KeyError(f"{name}: {len(hits)} dimensions")
    v = hits[0]["v"] if isinstance(hits[0], dict) else hits[0]
    return round(v * 1000.0, 6)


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
LIMB_PART = raw("part_25mm Limb.json")
STOCK = raw("part_CylLimbRetainerStock.json")
M3X6 = raw("part_M3x6.json")
CUSH = raw("part_LimbCushion.json")
FLH = raw("part_FrontLimbHolder.json")
LIMB_STRAIGHT = dim(LIMB_PART, "D3@Sketch1")     # 58.0, straight root of the sweep path
LIMB_T = 2 * dim(LIMB_PART, "D1@Sketch3")        # 5.0: two R 2.5 edge arcs
LIMB_FLAT = dim(LIMB_PART, "D2@Sketch3")         # 20.0
LIMB_W = LIMB_FLAT + LIMB_T                      # 25.0
R_POST = dim(STOCK, "D1@Sketch2")                # 4.85
R_CROWN = dim(STOCK, "D1@Sketch4")               # 100.0
R_BLEND = dim(STOCK, "D1@Fillet2")               # 1.0
HEAD_H = dim(M3X6, "D3@Sketch1")                 # 3.0 screw head height
CUSH_T = dim(CUSH, "D1@Boss-Extrude1")           # 7.5
M3_PITCH = 0.5                                   # ISO coarse pitch of M3; the thread is not modelled (assumed)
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
LIMB_SK = LIMB_PART["sketches"]["Sketch1"]["segs"]
_arc = [s for s in LIMB_SK if s["type"] == 1][0]
R_PATH = _arc["r"]                                  # 260.6958
R_IN, R_OUT = R_PATH - LIMB_T / 2, R_PATH + LIMB_T / 2
check("limb_path_arc_starts_at_end_of_58mm_straight", abs(_arc["p0"][1] - LIMB_STRAIGHT) < 1e-6 and abs(_arc["c"][1] - LIMB_STRAIGHT) < 1e-6,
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
    post = [axis_snw(Ln, L["retainer"], TESS[rp]["faces"][i]) for i in find_face(rp, "cyl", R_POST)][0]
    crown_i = find_face(rp, "cyl", R_CROWN)[0]
    crown_ax = axis_snw(Ln, L["retainer"], TESS[rp]["faces"][crown_i])
    crown_pts = face_snw(Ln, L["retainer"], rp, crown_i)
    blends = [axis_snw(Ln, L["retainer"], TESS[rp]["faces"][i])[0] for i in find_face(rp, "cyl", R_BLEND)]
    blend_pts = np.vstack([face_snw(Ln, L["retainer"], rp, i) for i in find_face(rp, "cyl", R_BLEND)])
    flange_plane = [i for i in find_face(rp, "plane") if abs(TESS[rp]["faces"][i]["area"] - 293.42) < 0.05][0]
    flange_w = float(np.mean(face_snw(Ln, L["retainer"], rp, flange_plane)[:, 2]))
    apex_s, apex_n = crown_ax[0][0], crown_ax[0][1] + R_CROWN if crown_ax[0][1] < 0 else crown_ax[0][1] - R_CROWN
    # drawn-limb penetration of the crown (2D, |w| <= 10, flat part of the limb)
    ss = np.linspace(crown_pts[:, 0].min(), crown_pts[:, 0].max(), 2001)
    cs, cn = crown_ax[0][0], crown_ax[0][1]
    side = 1.0 if apex_n > cn else -1.0
    ncr = cn + side * np.sqrt(R_CROWN ** 2 - (ss - cs) ** 2)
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
    straight_head_gap = abs(head_top) - LIMB_T / 2
    # a straight 5.0 limb seated on the crown apex: its tension face at apex_n + 5 (signed)
    seated_face = apex_n + LIMB_T * np.sign(cushion_n - apex_n)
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
            "post_axis_s_n": r4(post[0][:2]), "post_diameter_mm": round(2 * R_POST, 4), "post_length_mm": dim(STOCK, "D4@Sketch2"),
            "flange_diameter_mm": round(2 * dim(STOCK, "D2@Sketch2"), 4), "flange_thickness_mm": dim(STOCK, "D3@Sketch2"), "flange_face_w": r4(flange_w),
            "crown": {"radius_mm": R_CROWN, "centre_s_n": r4(crown_ax[0][:2]),
                      "apex_s": r4(apex_s), "apex_n": r4(apex_n),
                      "face_s": r4([crown_pts[:, 0].min(), crown_pts[:, 0].max()]),
                      "with_blends_s": r4([blend_pts[:, 0].min(), blend_pts[:, 0].max()]),
                      "end_blend_radius_mm": R_BLEND, "end_blend_centres_s_n": [r4(b[:2]) for b in sorted(blends, key=lambda b: b[0])],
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
                         "tapped_hole": {"diameter_mm": dim(FLH, "D2@Sketch4"), "axis_s_w": r4([tap[0][0], tap[0][2]]), "through_n": r4([float(np.abs(fh[:, 1]).min()) + 1.0, float(np.abs(fh[:, 1]).max())])}},
        "rear_holder_flat": {"instance": L["rear_holder"].split("/")[-1], "n": r4(float(rh_q[:, 1].mean())),
                             "s": r4([rh_q[:, 0].min(), rh_q[:, 0].max()]), "w": r4([rh_q[:, 2].min(), rh_q[:, 2].max()]),
                             "channel_edge_radius_axis_w": r4(rh_chan[0][2]), "channel_edge_radius_mm": 2.5},  # 2.5: the radius of the face selected above
        "screw": {"instance": L["screw"].split("/")[-1], "head_top_n": r4(head_top), "shank_end_n": r4(shank_end),
                  "axis_s_w": r4([screw_axis[0][0], screw_axis[0][2]]),
                  "head_top_to_straight_limb_face_mm": r4(straight_head_gap),
                  "head_top_to_drawn_limb_mm_min": r4(gap_drawn.min()),
                  "head_top_to_straight_limb_seated_on_apex_mm": r4(head_gap_seated),
                  "head_underside_n": r4(head_top + sgn * HEAD_H), "pocket_floor_n_at_screw": r4(sgn * max(abs(v) for v in pocket_n))},
        "opening_apex_to_cushion_mm": r4(opening), "squeeze_vs_5mm_straight_limb_mm": r4(LIMB_T - opening),
    }
    limb_root[key] = d
    check(f"limb_axis_15deg_{key}", abs(abs(ang) - 15.0) < 1e-6, f"{ang:.9f}")

ll = limb_root["lower_left"]
check("crown_apex_on_post_surface", abs(abs(ll["retainer"]["crown"]["apex_n"] - ll["retainer"]["post_axis_s_n"][1]) - R_POST) < 1e-3,
      f"apex n {ll['retainer']['crown']['apex_n']} post n {ll['retainer']['post_axis_s_n'][1]}")
check("opening_4.15_all_limbs", all(abs(v["opening_apex_to_cushion_mm"] - 4.15) < 1e-3 for v in limb_root.values()),
      str({k: v["opening_apex_to_cushion_mm"] for k, v in limb_root.items()}))
check("cushion_flush_with_front_holder", all(abs(v["cushion"]["body_s"][0] - v["front_holder"]["s"][0]) < 1e-3 and abs(v["cushion"]["body_s"][1] - v["front_holder"]["s"][1]) < 1e-3 for v in limb_root.values()),
      str({k: (v["cushion"]["body_s"], v["front_holder"]["s"]) for k, v in limb_root.items()}))

# retainer sketch (master CylLimbRetainerStock)
sk4 = STOCK["sketches"]["Sketch4"]["segs"]
crown_arcs = [s for s in sk4 if s["type"] == 1]
dims = {k.split("@")[0] + "@" + k.split("@")[1]: v["v"] for k, v in STOCK["dims"].items()}
check("crown_R100_from_D1@Sketch4", abs(dims["D1@Sketch4"] * 1000 - 100.0) < 1e-9 and all(abs(a["r"] - 100.0) < 1e-6 for a in crown_arcs), str([a["r"] for a in crown_arcs]))
crown_len = sum(a["len"] for a in crown_arcs)

# ---- screw M3x6: what seats it, and the ways its head can meet the limb (audit CAD-09.1 finding 1)
_sc, _cu = ll["screw"], ll["cushion"]
SC_UNDER = _sc["head_underside_n"]                      # 6.0: on the TPU counterbore floor
SC_POCKET = _sc["pocket_floor_n_at_screw"]              # 9.5: FrontLimbHolder pocket floor = back of the cushion
SC_TPU = round(SC_POCKET - SC_UNDER, 4)                 # 3.5 of TPU between head and metal
SC_THREAD = round(_sc["shank_end_n"] - SC_POCKET, 4)    # 2.5 of thread in the holder
SQ_LINE = round(LIMB_T / 2 - _cu["flat_n"], 4)          # 0.50: limb on the straight line
SQ_CROWN = round(ll["retainer"]["crown"]["apex_n"] + LIMB_T - _cu["flat_n"], 4)   # 0.85: straight limb on the crown
GAP_LINE, GAP_CROWN = _sc["head_top_to_straight_limb_face_mm"], _sc["head_top_to_straight_limb_seated_on_apex_mm"]
check("screw_head_seats_on_TPU_not_metal", abs(SC_UNDER - 6.0) < 1e-3 and abs(SC_POCKET - 9.5) < 1e-3 and abs(SC_THREAD - 2.5) < 1e-3
      and abs(dim(CUSH, "D1@Cut-Extrude1") - (SC_UNDER - _cu["flat_n"])) < 1e-3 and abs(CUSH_T - (SC_POCKET - _cu["flat_n"])) < 1e-3,
      f"head underside n {SC_UNDER}, pocket floor n {SC_POCKET}, TPU under the head {SC_TPU}, thread {SC_THREAD}, counterbore depth {dim(CUSH, 'D1@Cut-Extrude1')}, cushion {CUSH_T}")
check("limb_root_literals_equal_raw_dims",
      (LIMB_STRAIGHT, LIMB_T, LIMB_FLAT, R_POST, R_CROWN, R_BLEND, HEAD_H, CUSH_T) == (58.0, 5.0, 20.0, 4.85, 100.0, 1.0, 3.0, 7.5)
      and (dim(STOCK, "D1@Fillet1"), dim(STOCK, "D4@Sketch2"), dim(STOCK, "D2@Sketch2"), dim(STOCK, "D3@Sketch2"), dim(STOCK, "D5@Sketch2")) == (2.6, 22.5, 12.35, 4.0, 1.25)
      and (dim(M3X6, "D4@Sketch1"), dim(M3X6, "D1@Sketch1"), dim(M3X6, "D2@Sketch1"), dim(M3X6, "D1@Sketch2"), dim(M3X6, "D1@Cut-Extrude1")) == (2.75, 1.5, 6.0, 2.5, 2.0)
      and (dim(CUSH, "D1@Sketch2"), dim(CUSH, "D1@Cut-Extrude1"), dim(CUSH, "D4@Sketch1"), dim(CUSH, "D2@Sketch1"), dim(CUSH, "D1@Sketch1"), dim(CUSH, "D1@Fillet1"), dim(CUSH, "D1@Fillet2")) == (6.0, 4.0, 3.1, 17.0, 15.0, 6.0, 5.0)
      and dim(FLH, "D2@Sketch4") == 2.5 and dim(LIMB_PART, "D1@Fillet1") == 2.0 and dim(LIMB_PART, "D5@Sketch1") == 50.0,
      "every dimension quoted in the limb_root text strings is compared here with the raw part reads (part_*.json dims)")
_lf = [f for f in LIMB_PART["faces"] if f["type"] == "cyl" and abs(f["r"] - dim(LIMB_PART, "D1@Fillet1")) < 1e-6][0]
LIMB_FILLET_S = sorted([round(-LIMB_STRAIGHT - _lf["box"][3], 4), round(-LIMB_STRAIGHT - _lf["box"][0], 4)])   # part x 0..-2 -> s = -58 - x
LIMB_FILLET_N = [round(_lf["box"][1], 4), round(_lf["box"][4], 4)]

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
        "thickness_mm": LIMB_T, "width_mm": LIMB_W, "flat_width_mm": LIMB_FLAT, "edge_radius_mm": LIMB_T / 2,
        "thickness_source": "Sketch3@25mm Limb: two R 2.5 arcs (D1@Sketch3 = 2.5) on a 20.0 flat (D2@Sketch3); cited from CAD-02 (limb.thickness_mm) and confirmed on the sweep profile",
        "axis_source": "Sketch1@25mm Limb Line3 (D3@Sketch1 58.0) is the straight root along part -x; the A. Riser placement (Coincident27/28 to RearLimbHolder-1; the other three limbs are MirrorComponent1/2 instances) puts it at 15.000000 deg in B (component transform)",
        "path": "straight 58.0 (D3), arc R 260.6958 over 182.0 (D4 40 deg), straight 50.0 (D5). The arc starts at s = 0: in the CAD the limb is curved from the clamp point on, toward -n",
        "root_end_fillet": {"radius_mm": dim(LIMB_PART, "D1@Fillet1"), "s": LIMB_FILLET_S, "n": LIMB_FILLET_N,
                            "where": "Fillet1@25mm Limb R 2.0: the edge of the limb's butt end (part x = 0) on the tension (+n) side, across the width; it faces RearLimbHolder's R 1.7 (Fillet6) at the rear end of the holder flat. 56 mm behind the clamp point; not near the crown or the cushion"},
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
        "what_seats_the_screw": {
            "head": f"on TPU, not on metal: the head underside bears on the cushion's counterbore floor at n +{SC_UNDER:.1f}, with {SC_TPU:.1f} mm of TPU 95A between it and the FrontLimbHolder pocket floor (n {SC_UNDER:.1f}..{SC_POCKET:.1f})",
            "thread": f"{SC_THREAD:.1f} mm of M3 in FrontLimbHolder (n {SC_POCKET:.1f}..{_sc['shank_end_n']:.1f}); the hole is through, so nothing bottoms the screw. The thread is the only metal that locates it",
            "head_position": f"head top n +{_sc['head_top_n']:.2f} is the drawn position, head just on the uncompressed counterbore floor. Tightening compresses the TPU under the head and draws the head away from the limb; the CAD gives no torque or stop",
            "tpu_under_head_mm": SC_TPU, "thread_engagement_mm": SC_THREAD,
            "provenance": "geometry read from the CAD (mates Coincident26 / Concentric20 on the seed M3x6-1, part dimensions); distances derived",
        },
        "can_it_reach_the_limb": {
            "answer": "yes: the CAD geometry does not prevent it. Two paths, below. Which of them happens under load is not a CAD read (assumed mechanisms, for STR-10 and fix #17)",
            "gap_head_to_limb_mm": {"limb_on_the_straight_line": GAP_LINE, "straight_limb_seated_on_the_crown": GAP_CROWN},
            "path_1_back_out": {
                "text": f"the limb squeezes the cushion by {SQ_LINE:.2f} mm (limb on the straight line) to {SQ_CROWN:.2f} mm (straight limb on the crown) of its {CUSH_T:.1f} mm, i.e. {100 * SQ_LINE / CUSH_T:.0f} to {100 * SQ_CROWN / CUSH_T:.0f} %. The cushion is pushed toward the holder (and TPU creeps), which unloads the TPU seat under the head: the screw then carries no preload, and a screw without preload can turn out, toward the limb. The gap is {GAP_LINE:.2f} / {GAP_CROWN:.2f} mm = {GAP_LINE / M3_PITCH:.1f} / {GAP_CROWN / M3_PITCH:.1f} turn of M3",
                "cushion_squeeze_mm": [SQ_LINE, SQ_CROWN], "cushion_squeeze_fraction": [round(SQ_LINE / CUSH_T, 4), round(SQ_CROWN / CUSH_T, 4)],
                "turns_to_contact": [round(GAP_LINE / M3_PITCH, 2), round(GAP_CROWN / M3_PITCH, 2)],
                "thread_pitch_mm": M3_PITCH, "thread_pitch_provenance": "assumed: ISO coarse pitch of M3; the thread is not modelled (dia 2.5 tap-drill hole)",
                "provenance": "distances derived from CAD geometry; the loss of preload and the back-out are assumed (no simulation, no test)",
            },
            "path_2_limb_lift_off": f"the limb's tension face moves toward +n at s 9.2..14.7 by more than {GAP_CROWN:.2f} mm (straight limb on the apex) to {GAP_LINE:.2f} mm (limb on the straight-face line), e.g. if the limb lifts off the crown between the rear holder and the cushion under draw. That motion is STR-10's to compute",
            "note": "the earlier wording of this entry (head held by the metal holder, so compression or creep cannot close the gap) was wrong and is withdrawn (audit CAD-09.1 finding 1)",
        },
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
    "limb_clamp": "LimbClamp, named in the acceptance line, is the tip clamp (A. Cam), not a root part: see the key limb_tip_clamp",
    "left_right": {"clamp_point_y_B": {k: v["limb_frame"]["clamp_point_B"][1] for k, v in limb_root.items()},
                   "note": "the left and right clamp points are not mirror images about y = 0: |y| differs by %.4f mm, their midpoint is at y = %.4f (which plane A. Riser's MirrorComponent2 uses in PX2 coordinates was not read). The s, n, w numbers are the same on all four limbs" % (
                       abs(abs(limb_root["lower_left"]["limb_frame"]["clamp_point_B"][1]) - abs(limb_root["lower_right"]["limb_frame"]["clamp_point_B"][1])),
                       (limb_root["lower_left"]["limb_frame"]["clamp_point_B"][1] + limb_root["lower_right"]["limb_frame"]["clamp_point_B"][1]) / 2)},
    "limbs": limb_root,
}

# ================================================================ CARRIAGE PINS
D33 = raw("part2_3x33 Dowel.json")
D75 = raw("part2_3x7.5 Dowel.json")
_s33 = {s_["name"]: s_ for s_ in D33["sketches"]["Sketch1"]["segs"]}
P33 = {"shank_dia": dim(D33, "D5@Sketch1"), "head_dia": round(2 * dim(D33, "D2@Sketch1"), 6), "head_t": dim(D33, "D3@Sketch1"),
       "head_to_clip": dim(D33, "D7@Sketch1"), "clip_t": round(_s33["Line12"]["len"], 6), "clip_dia": round(2 * _s33["Line9"]["p1"][0], 6),
       "tail": round(_s33["Line14"]["len"], 6)}
P33["overall"] = round(P33["head_t"] + P33["head_to_clip"] + P33["clip_t"] + P33["tail"], 6)
P75 = {"dia": round(2 * D75["sketches"]["Sketch1"]["segs"][0]["r"], 6), "len": dim(D75, "D1@Boss-Extrude1")}
check("pin_dimensions_from_raw_sketch", P33 == {"shank_dia": 3.0, "head_dia": 5.0, "head_t": 1.0, "head_to_clip": 33.0, "clip_t": 0.5, "clip_dia": 6.0, "tail": 2.5, "overall": 37.0}
      and abs(_s33["Line2"]["len"] + _s33["Line6"]["len"] - P33["overall"]) < 1e-6 and abs(2 * _s33["Line4"]["p0"][0] - P33["shank_dia"]) < 1e-6
      and P75 == {"dia": 3.0, "len": 7.5}, f"3x33: {P33}; axis line 36.0 + head 1.0; 3x7.5: {P75}")
pins = {}
for n, L_, part in [("A. Slider-1/3x33 Dowel-1", P33["overall"], "3x33 Dowel"), ("A. Slider-1/3x33 Dowel-2", P33["overall"], "3x33 Dowel"),
                    ("A. Slider-1/3x7.5 Dowel-1", P75["len"], "3x7.5 Dowel"), ("A. Slider-1/3x7.5 Dowel-2", P75["len"], "3x7.5 Dowel")]:
    a = toB(n, [[0, 0, 0]])[0]
    b = toB(n, [[0, 0, -L_ if "33" in n else L_]])[0]
    sup = TR01[n]["Load"]["suppressed"]
    pins[n.split("/")[1]] = {"end_0_B": r4(a), "end_1_B": r4(b), "axis_x_z_B": r4([a[0], a[2]]), "y_range": r4(sorted([a[1], b[1]])),
                             "suppressed_in_Load": sup, "suppression_this_read": COMPS[n]["suppression"], "part": part}
carriage_pins = {
    "provenance": "geometry read from the CAD (part sketches and dimensions; positions from the Load transforms, saved stowed pose). Nothing measured",
    "3x33 Dowel (part)": {"shank_diameter_mm": P33["shank_dia"], "head_diameter_mm": P33["head_dia"], "head_thickness_mm": P33["head_t"],
                          "shank_length_head_to_clip_mm": P33["head_to_clip"], "tail_beyond_clip_mm": P33["tail"], "overall_length_mm": P33["overall"],
                          "clip": "integral E-clip shape dia 6.0 x 0.5 at 33.0..33.5 from the head (Sketch2/Cut-Extrude1)",
                          "source": "Sketch1@3x33 Dowel: D5 3.0 (shank dia), D2 2.5 (head radius), D3 1.0 (head), D7 33.0, Line14 2.5 (tail); Fillet1 R 0.25, Fillet2 R 0.5"},
    "3x7.5 Dowel (part)": {"diameter_mm": P75["dia"], "length_mm": P75["len"], "source": "Sketch1 circle R 1.5, D1@Boss-Extrude1 7.5"},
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
# closer rod in the carriage frame C, computed from this read's pin axes (stow) and compared with CAD-02
_rp = np.array(pins["3x33 Dowel-2"]["axis_x_z_B"]); _fp = np.array(pins["3x33 Dowel-1"]["axis_x_z_B"])
_cr = [np.array(pins[k]["axis_x_z_B"]) for k in ("3x7.5 Dowel-1", "3x7.5 Dowel-2")]
_fC = np.array(S02["linkage"]["front_pin_C"]["value"])                     # C(20, 11): defines the upright direction of C
_th = math.atan2(*(_fp - _rp)[::-1]) - math.atan2(_fC[1], _fC[0])           # carriage tilt at stow
_Rc = np.array([[math.cos(_th), math.sin(_th)], [-math.sin(_th), math.cos(_th)]])
CLOSER_C = [(_Rc @ (c - _rp)) for c in _cr]
_c02 = np.array(S02["linkage"]["closer_rod_C"]["value"])
check("closer_rod_C_computed_vs_CAD02", all(np.abs(c - _c02).max() < 1e-3 for c in CLOSER_C) and abs(np.linalg.norm(_fp - _rp) - np.linalg.norm(_fC)) < 1e-3
      and abs(math.degrees(_th) - S02["linkage"]["carriage_tilt_stow_deg"]["value"]) < 1e-3,
      f"3x7.5 Dowel-1/-2 at B{[r4(c) for c in _cr]} -> C{[r4(c) for c in CLOSER_C]} against CAD-02 linkage.closer_rod_C {_c02.tolist()}; tilt {math.degrees(_th):.4f} deg; pin pitch {np.linalg.norm(_fp - _rp):.4f}")
carriage_pins["which_is_which"]["3x7.5 Dowel-1/-2"] = "closer rod stubs, +y and -y, B(%.4f, %.4f) at stow = C(%.4f, %.4f) (computed here from the pin axes; CAD-02 gives C(%s, %s))" % (
    _cr[0][0], _cr[0][1], CLOSER_C[0][0], CLOSER_C[0][1], _c02[0], _c02[1])

# ================================================================ SLIDERS AND CARRIAGE PLATE
SL = {n: raw(f"part2_{n}.json") for n in ["2x2 Oblong Slider", "2x1 Oblong Slider", "4.3x0 Oblong Slider", "2x1 Oblong Slider Trimmed"]}


def _sl(n):
    o = SL[n]
    return {"flat_length_mm": dim(o, "D2@Sketch1"), "end_radius_mm": dim(o, "D1@Sketch1"), "across_flats_mm": round(2 * dim(o, "D1@Sketch1"), 6),
            "bore_mm": dim(o, "D3@Sketch1"), "flange_dia_mm": dim(o, "D4@Sketch1"),
            "flange_mm": dim(o, "D1@Boss-Extrude1"), "stadium_length_mm": dim(o, "D1@Boss-Extrude2")}


_sld = {n: _sl(n) for n in SL}
_std = _sld["2x2 Oblong Slider"]
check("slider_stadium_same_on_the_three_plain_sliders", all(all(_sld[n][k] == _std[k] for k in ("flat_length_mm", "end_radius_mm", "bore_mm", "flange_dia_mm")) for n in ["2x1 Oblong Slider", "4.3x0 Oblong Slider"])
      and (_std["flat_length_mm"], _std["across_flats_mm"], _std["bore_mm"], _std["flange_dia_mm"]) == (3.0, 4.1, 3.0, 6.0)
      and _sld["2x1 Oblong Slider Trimmed"]["flat_length_mm"] == 1.8 and _sld["2x1 Oblong Slider Trimmed"]["across_flats_mm"] == 4.1,
      json.dumps(_sld))
PATH_R = S02["pin_paths"]["front"]["arc"]["r"]          # 17.0, CAD-02 (PinPaths arc), cited
sliders = {
    "provenance": "geometry read from the CAD (Sketch1 and extrusion dimensions of the slider parts, part2_*Oblong Slider*.json dims)",
    "stadium": {"flat_length_mm": _std["flat_length_mm"], "across_flats_mm": _std["across_flats_mm"], "end_radius_mm": _std["end_radius_mm"],
                "overall_length_mm": round(_std["flat_length_mm"] + _std["across_flats_mm"], 6), "bore_mm": _std["bore_mm"],
                "source": "Sketch1 of 2x2 / 2x1 / 4.3x0 Oblong Slider: D2@Sketch1 (flat), D1@Sketch1 (end radius), D3@Sketch1 (bore), D4@Sketch1 (flange dia)"},
    "2x2 Oblong Slider": {k: _sld["2x2 Oblong Slider"][k] for k in ("flange_mm", "stadium_length_mm", "flange_dia_mm")},
    "2x1 Oblong Slider": {k: _sld["2x1 Oblong Slider"][k] for k in ("flange_mm", "stadium_length_mm", "flange_dia_mm")},
    "4.3x0 Oblong Slider": {"flange_mm": 0.0, "standoff_mm": _sld["4.3x0 Oblong Slider"]["flange_mm"], "stadium_length_mm": _sld["4.3x0 Oblong Slider"]["stadium_length_mm"],
                            "note": "D1@Boss-Extrude1 0.3 is a dia 6.0 stand-off, not a flange"},
    "2x1 Oblong Slider Trimmed": {"flat_length_mm": _sld["2x1 Oblong Slider Trimmed"]["flat_length_mm"], "flange_mm": _sld["2x1 Oblong Slider Trimmed"]["flange_mm"],
                                  "stadium_length_mm": _sld["2x1 Oblong Slider Trimmed"]["stadium_length_mm"],
                                  "source": "D2@Sketch1 1.8, D1@Cut-Extrude1 %s, D1@Fillet2 R %s" % (dim(SL["2x1 Oblong Slider Trimmed"], "D1@Cut-Extrude1"), dim(SL["2x1 Oblong Slider Trimmed"], "D1@Fillet2"))},
}
PSV = raw("part2_PlateSliderV3.json")
PSVM = raw("part2_PlateSliderV3_M.json")


def _yband(comp, o):
    """y_B of the two large faces normal to the part z axis (the plate's two sides)."""
    big = sorted([f for f in o["faces"] if f["type"] == "plane" and abs(abs(f["n"][2]) - 1) < 1e-6], key=lambda f: -f["area"])[:2]
    zs = [f["box"][2] for f in big]
    ys = [float(toB(comp, [[0, 0, z]])[0][1]) for z in zs]
    return zs, ys


_pz, _py = _yband("A. Slider-1/PlateSliderV3-4", PSV)
_mz, _my = _yband("A. Slider-1/PlateSliderV3_M-2", PSVM)
PLATE_T = dim(PSV, "D1@Boss-Extrude1")
PLATE_Y = r4(sorted(_py))
PLATE_M_Y = r4(sorted(_my))
_T_y = float(toB("A. Slider-1/PlateSliderV3-4", [[0, 0, 0]])[0][1])
_Tm = toB("A. Slider-1/PlateSliderV3_M-2", [[0, 0, 0]])[0]
check("carriage_plate_band_from_faces", PLATE_T == 1.9 and dim(PSV, "D1@Boss-FrontPinArm") == 1.9 and PLATE_Y == [8.1, 10.0] and PLATE_M_Y == [-10.0, -8.1]
      and abs(_T_y - max(_py)) < 1e-4 and abs(abs(_pz[0] - _pz[1]) - PLATE_T) < 1e-6 and abs(_Tm[1] + 9.065) < 1e-3 and sorted(round(z, 4) for z in _mz) == [-0.965, 0.935],
      f"PlateSliderV3-4 faces part z {r4(_pz)} -> y_B {r4(_py)}, T y {_T_y:.4f}; PlateSliderV3_M-2 faces part z {r4(_mz)} -> y_B {r4(_my)}, origin B {r4(_Tm)}")
check("carriage_holes_equal_CAD02_pins_at_stow", all(np.abs(np.array(a) - np.array(S02["linkage"]["pins_at_stow_B"][k]["value"])).max() < 1e-3 for a, k in ((_rp, "rear_pin"), (_fp, "front_pin"), (_cr[0], "closer_rod"))),
      f"rear {r4(_rp)}, front {r4(_fp)}, closer rod {r4(_cr[0])}")
carriage_plate = {
    "provenance": "geometry read from the CAD",
    "thickness_mm": PLATE_T, "thickness_source": "D1@Boss-Extrude1@PlateSliderV3 1.9 (and D1@Boss-FrontPinArm 1.9)",
    "PlateSliderV3-4": {"y_band": PLATE_Y, "T_y_10.0_is": "the outer face (y 10.0): the part's sketch plane (part z = 0, Front Plane, Sketch1) maps to y 10.0 and Boss-Extrude1 goes 1.9 toward -y to the inner face y 8.1"},
    "PlateSliderV3_M-2": {"y_band": PLATE_M_Y, "origin": "derived part (Stock feature from PlateSliderV3 with in-context sketches, plus Cut-Extrude1 dia 3.0 x 7.0 and Chamfer1 1.5). Its part origin is not on a face: the outer face is at part z +0.935 and the inner face at -0.965, and the origin sits at B(11.7705, -9.065, -25.2659). Same hole centres as PlateSliderV3-4 to 1e-4 mm (seat arcs, pins, closer rod). Not misplaced: a derived-part origin",
                          "T_y_-9.065": "the derived part's origin plane, 0.935 mm inside the outer face"},
    "hook_width_y_mm": {"value": PLATE_T, "per": "plate; two hooks, y 8.1..10.0 and -10.0..-8.1 (inner faces 16.2 apart, outer 20.0)", "source": "the seat arcs are cut through the plate thickness (Sketch1 of PlateSliderV3, Boss-Extrude1 1.9)"},
    "holes_B_stow": {"rear_pin": r4(_rp), "closer_rod": r4(_cr[0]), "front_pin": r4(_fp), "diameter_mm": P33["shank_dia"],
                     "source": "axes of 3x33 Dowel-2, 3x7.5 Dowel-1, 3x33 Dowel-1 (Load transforms); equal to CAD-02 linkage.pins_at_stow_B"},
}

# ================================================================ STRING SEAT
# Hook outline: PlateSliderV3 Sketch1 (raw read). Positions in C: the two R 1.5 arc centres are cited from CAD-02;
# the shape (which segments exist, their lengths and angles) is taken from the raw sketch (audit CAD-09.1 finding 2).
ss2 = S02["string_seat"]
lo, up = np.array(ss2["seat_channel_C"]["axis_from"]), np.array(ss2["seat_channel_C"]["axis_to"])
dvec = (up - lo) / np.linalg.norm(up - lo)          # along the wall, lower -> upper, in C
_SK = {s_["name"]: s_ for s_ in PSV["sketches"]["Sketch1"]["segs"]}
_alo, _aup, _wall, _lip = _SK["Arc13"], _SK["Arc14"], _SK["Line14"], _SK["Arc11"]
_slo, _sup = np.array(_alo["c"]), np.array(_aup["c"])
_sd = (_sup - _slo) / np.linalg.norm(_sup - _slo)
_rot = math.atan2(dvec[1], dvec[0]) - math.atan2(_sd[1], _sd[0])       # sketch -> C rotation
_Rs = np.array([[math.cos(_rot), -math.sin(_rot)], [math.sin(_rot), math.cos(_rot)]])


def skC(pt):
    """Sketch1 point -> C, anchored on the lower arc centre (CAD-02 value)."""
    return lo + _Rs @ (np.array(pt[:2]) - _slo)


def _arc_span(a):
    c = np.array(a["c"])
    return sorted(round(math.degrees(math.atan2(*(_Rs @ (np.array(a[k]) - c))[::-1])), 2) for k in ("p0", "p1"))


_w0, _w1 = skC(_wall["p0"]), skC(_wall["p1"])
_wn = (_w0 - lo) - ((_w0 - lo) @ dvec) * dvec        # from the string centre toward the wall
WALL_SIDE = _wn / np.linalg.norm(_wn)
WALL_TILT = math.degrees(math.atan2(abs(dvec[0]), abs(dvec[1])))     # wall against C +z
MU_LIMIT = math.tan(math.radians(WALL_TILT))


def ch(p_):
    v = np.array(p_) - lo
    return float(v @ dvec), float(v @ WALL_SIDE)       # along the wall from the lower centre; off the axis, + toward the wall


# everything of the outline that lies on the open (rear) side of the hook, opposite the wall, within one string diameter of the axis
_rear = []
for nm, sg in _SK.items():
    if sg["constr"] or nm in ("Arc13", "Arc14", "Line14"):
        continue
    if sg["type"] == 0:
        P = [skC(np.array(sg["p0"]) + t * (np.array(sg["p1"]) - np.array(sg["p0"]))) for t in np.linspace(0, 1, 201)]
    elif "r" in sg and sg["len"] < 2 * math.pi * sg["r"] - 1e-6:
        c_ = np.array(sg["c"]); a0_ = math.atan2(*(np.array(sg["p0"]) - c_)[::-1]); sw = sg["len"] / sg["r"] * (1 if sg.get("dir", 1) > 0 else -1)
        P = [skC(c_ + sg["r"] * np.array([math.cos(a0_ + t * sw), math.sin(a0_ + t * sw)])) for t in np.linspace(0, 1, 201)]
    else:
        continue
    for q_ in P:
        al, off = ch(q_)
        if -1e-9 <= al <= np.linalg.norm(up - lo) + 1e-9 and -3.0 < off < 0:
            _rear.append(nm)
            break
STRING_Z_B = S02["strings"]["anchors"]["primary"]["on_centreline_at_nut_B"][2]      # 25.3888, Load primary string centreline (CAD-02)
fd = S02["full_draw_pose"]["pins_B"]
_fdv = np.array(fd["front_pin"]) - np.array(fd["rear_pin"])
_zc = STRING_Z_B - fd["rear_pin"][1]                                  # string plane height in C, carriage upright
_u = (_zc - lo[1]) / dvec[1]
SEAT_NOSLIDE = lo + _u * dvec
check("hook_is_one_wall_two_quarter_arcs_open_to_the_rear",
      abs(_alo["r"] - 1.5) < 1e-6 and abs(_aup["r"] - 1.5) < 1e-6 and abs(np.linalg.norm(_sup - _slo) - _wall["len"]) < 1e-6
      and abs(abs(ch(_w0)[1]) - 1.5) < 1e-6 and abs(abs(ch(_w1)[1]) - 1.5) < 1e-6 and WALL_SIDE[0] > 0.9 and not _rear
      and abs(_alo["len"] / _alo["r"] - math.pi / 2) < 1e-6 and abs(_aup["len"] / _aup["r"] - math.pi / 2) < 1e-6,
      f"Arc13 R {_alo['r']:.4f} span {_arc_span(_alo)} deg, Arc14 R {_aup['r']:.4f} span {_arc_span(_aup)} deg (from C +x), Line14 {_wall['len']:.4f} long on the side {r4(WALL_SIDE)} of the string; outline segments opposite the wall on the rear side within 3.0 mm: {_rear}")
check("carriage_upright_at_full_draw", np.abs(_fdv - _fC).max() < 1e-3, f"front - rear pin at full draw {r4(_fdv)} against C(20, 11)")
check("string_seat_friction_limit", abs(MU_LIMIT - 0.180) < 5e-4 and abs(WALL_TILT - 10.18) < 5e-3 and abs(_u - 0.731) < 2e-3,
      f"wall tilt {WALL_TILT:.3f} deg, tan = {MU_LIMIT:.4f}; no-sliding seat C{r4(SEAT_NOSLIDE)} is {_u:.4f} up the wall")

lc = (-1.921, 18.813)
ho = tuple(ss2["handoff_value_C"])


def _cmp(p_):
    return {"along_wall_from_lower_centre_mm": r4(ch(p_)[0]), "off_axis_toward_wall_mm": r4(ch(p_)[1]),
            "distance_to_low_friction_seat_mm": r4(math.dist(p_, lo)), "distance_to_no_sliding_seat_mm": r4(math.dist(p_, SEAT_NOSLIDE))}


string_seat = {
    "provenance": "hook geometry: CAD (PlateSliderV3 Sketch1 outline, raw read part2_PlateSliderV3.json; arc centres in C cited from CAD-02 string_seat). The two seat points and the friction limit are derived from that geometry. Which seat applies is assumed (it depends on string-to-hook friction and on the pull direction, neither of which the CAD holds)",
    "hook_C": {
        "shape": "one straight wall on the front (+x) side of the string, with an R 1.5 quarter arc at each end; open to the rear. There is no rear wall, so it is not a 3.0 wide channel: 3.0 is the string diameter the two R 1.5 arcs fit",
        "lower_arc": {"centre_C": r4(lo), "radius_mm": round(_alo["r"], 4), "span_deg_from_C_+x": _arc_span(_alo), "sketch_entity": "Arc13@Sketch1@PlateSliderV3", "covers": "below and in front of the string"},
        "upper_arc": {"centre_C": r4(up), "radius_mm": round(_aup["r"], 4), "span_deg_from_C_+x": _arc_span(_aup), "sketch_entity": "Arc14@Sketch1@PlateSliderV3", "covers": "in front of and above the string"},
        "wall": {"from_C": r4(_w0), "to_C": r4(_w1), "length_mm": round(_wall["len"], 4), "sketch_entity": "Line14@Sketch1@PlateSliderV3",
                 "side_of_string_C": r4(WALL_SIDE), "tilt_from_C_z_deg": round(WALL_TILT, 3), "leans": "rearward at the top (upper centre is %.4f behind the lower one)" % (lo[0] - up[0])},
        "lip": "upper lip arc R %.4f at C(%s, %s) (Arc11)" % (_lip["r"], r4(skC(_lip["c"]))[0], r4(skC(_lip["c"]))[1]),
        "rear_side": "opposite the wall there is no outline segment within 3.0 mm behind the axis (checked on every non-construction segment of Sketch1). Below the string the lower arc is continued %.1f mm rearward by a tangent flat (Line13), then the hook's tip face (Line11, %.1f long) turns away; above it the upper arc ends over the string centre at the lip" % (_SK["Line13"]["len"], _SK["Line11"]["len"]),
        "plate": "cut through the %.1f mm plate, y %s (mirror on PlateSliderV3_M-2, y %s)" % (PLATE_T, PLATE_Y, PLATE_M_Y),
        "axis_direction_C": r4(dvec),
    },
    "friction_limit": {"mu": round(MU_LIMIT, 4), "meaning": "under a pull along C +x the string is pressed on the wall, which is tilted %.2f deg; it slides down the wall to the lower arc only if string-to-hook friction is below tan(%.2f deg) = %.3f. The North Star friction range goes to 0.30, so both seats below are possible" % (WALL_TILT, WALL_TILT, MU_LIMIT),
                       "provenance": "derived from CAD geometry for a pull along C +x with the carriage upright (assumed load direction)"},
    "seats": {
        "low_friction": {"string_centre_C": r4(lo), "condition": "mu < %.3f: the string slides down the wall and bears on the lower R 1.5 arc, whose centre is then the string centre" % MU_LIMIT,
                         "string_centre_z_B_at_full_draw": r4(lo[1] + fd["rear_pin"][1])},
        "no_sliding": {"string_centre_C": r4(SEAT_NOSLIDE), "condition": "mu > %.3f: the string stays on the wall at the height of the string plane (Load primary string centreline z_B %.4f, CAD-02; rear pin z_B %.1f; carriage upright at full draw)" % (MU_LIMIT, STRING_Z_B, fd["rear_pin"][1]),
                       "along_wall_from_lower_centre_mm": r4(_u), "string_centre_z_B_at_full_draw": r4(STRING_Z_B)},
        "z_B_difference_at_the_handover_to_the_nut_mm": r4(STRING_Z_B - (lo[1] + fd["rear_pin"][1])),
        "choice": {"provenance": "assumed", "text": "the CAD does not decide between the two. TRIG-13 should carry both, or pick by the friction case it runs: the low-friction seat below mu %.3f, the no-sliding seat above it" % MU_LIMIT},
    },
    "seated_string_centre_C": {"value": r4(lo), "valid_for": "mu < %.3f only (low-friction seat); see seats.no_sliding for the other case" % MU_LIMIT,
                               "why": "kept under this key because requests TRIG-1796095700 and CORE-1796095704 name it. The earlier text here (any +x pull slides the string down a 3.0 wide channel) was wrong above mu %.3f and is withdrawn (audit CAD-09.1 finding 2)" % MU_LIMIT},
    "handoff_C(-2.8, 19.5)": dict(_cmp(ho), reading="on the wall axis, %.3f mm from the no-sliding seat and %.3f from the low-friction seat: it is where the string sits when it does not slide, to about 0.11 mm" % (math.dist(ho, SEAT_NOSLIDE), math.dist(ho, lo))),
    "latch_contact_rearpin+(-1.921, 18.813)": dict(_cmp(lc), reading="%.3f mm off the wall axis toward the wall (+x): a dia 3 string centred there overlaps the hook's front wall by that much. Not on any hook feature; not a seat the CAD allows, at any friction" % ch(lc)[1]),
    "for_TRIG-13": "two seats: C(%s, %s) for mu < %.3f, C(%s, %s) for mu > %.3f (pull along C +x, carriage upright: assumed). They differ by %.2f mm in z at the handover to the nut. latch_contact's point is %.2f mm into the front wall in both cases" % (
        r4(lo)[0], r4(lo)[1], MU_LIMIT, r4(SEAT_NOSLIDE)[0], r4(SEAT_NOSLIDE)[1], MU_LIMIT, STRING_Z_B - (lo[1] + fd["rear_pin"][1]), ch(lc)[1]),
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

# wall clearance of the sliders in the slots, from the slot faces above and the slider dimensions
_P0 = slots["plates"]["SliderBody_MidPlateV2-1"]
SLOT_W = _P0["rear_slot"]["width_mm"]
R_WALL_IN, R_WALL_OUT = _P0["stow_curve"]["wall_radii_mm"]
_AF, _HF = _std["across_flats_mm"], _std["flat_length_mm"] / 2
sliders["wall_clearance_mm_per_side"] = {
    "straight": round((SLOT_W - _AF) / 2, 4), "front_curve_inner": round(PATH_R - R_WALL_IN - _AF / 2, 4),
    "front_curve_outer": round(R_WALL_OUT - (math.hypot(PATH_R, _HF) + _AF / 2), 5),
    "derivation": "straight: slot width %s (walls z 3.9/8.1 and 14.9/19.1, slot faces of all four plates) minus across flats %s, halved. Curve: path R %s about (-15.2097, 0) (CAD-02 pin_paths, cited); inner wall R %s: path R - wall R - end radius; outer wall R %s: wall R - (sqrt(path R^2 + half flat^2) + end radius), half flat %s. Derived from CAD dimensions" % (SLOT_W, _AF, PATH_R, R_WALL_IN, R_WALL_OUT, _HF),
}
check("wall_clearance_0.05_per_side", sliders["wall_clearance_mm_per_side"]["straight"] == 0.05 and sliders["wall_clearance_mm_per_side"]["front_curve_inner"] == 0.05
      and abs(sliders["wall_clearance_mm_per_side"]["front_curve_outer"] - 0.05) < 2e-4, json.dumps({k: v for k, v in sliders["wall_clearance_mm_per_side"].items() if k != "derivation"}))

# ================================================================ LATCH PARTS
def stl(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)


_MESH = {}


def meshB(comp):
    """CAD-01 mesh of a component in B: triangle centroids, outward unit normals, areas."""
    if comp not in _MESH:
        d = TR01[comp]
        R = np.array(d["Load"]["R_rowvec"]).reshape(3, 3)
        v = stl(os.path.join(PACK, d["mesh"])) @ R + np.array(d["Load"]["T_mm"])
        nn = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        if np.linalg.det(R) < 0:
            nn = -nn
        ar = np.linalg.norm(nn, axis=1)
        _MESH[comp] = (v.mean(1), nn / ar[:, None], ar / 2)
    return _MESH[comp]


NORMAL_SIGNS = []


def outward(comp, f):
    """Outward normal of a plane face in B. IFace2 PlaneParams gives the surface normal, whose sign is not the
    body's outward side; the sign is taken from the CAD-01 mesh triangles lying on that face (audit CAD-09.1 finding 3)."""
    R, _ = RT(comp)
    n = np.array(f["n"]) @ R
    c, nn, ar = meshB(comp)
    lo_, hi_ = [np.array(b) for b in bboxB(comp, f["box"])]
    m = np.all(c >= lo_ - 2e-3, axis=1) & np.all(c <= hi_ + 2e-3, axis=1) & (np.abs(nn @ n) > 0.9995)
    sg = float(np.sign((ar[m] * (nn[m] @ n)).sum())) if m.any() else 0.0
    NORMAL_SIGNS.append((comp, sg))
    return n * sg if sg else n, sg


def mesh_normal_near(comp, x, z, tol=0.12):
    """Area-weighted outward normal (x, z) of the mesh triangles within tol of a point of the side outline."""
    c, nn, ar = meshB(comp)
    m = (np.abs(c[:, 0] - x) < tol) & (np.abs(c[:, 2] - z) < tol) & (np.abs(nn[:, 1]) < 0.5)
    v = (nn[m] * ar[m][:, None]).sum(0)
    return v[[0, 2]] / np.linalg.norm(v[[0, 2]])


LT = {p: raw(f"latch_{p}.json") for p in ["NutV2", "Sear", "TriggerLeft", "TriggerSpringSupport"]}


def bboxB(comp, box):
    import itertools
    c = toB(comp, list(itertools.product(*[(box[i], box[i + 3]) for i in range(3)])))
    return [r4(c.min(0), 3), r4(c.max(0), 3)]


def ndesc(comp, f):
    R, _ = RT(comp)
    if f["type"] == "plane":
        n_, sg_ = outward(comp, f)
        return {"type": "plane", "normal_B": r4(n_, 3), "normal_is": "outward (sign from the CAD-01 mesh)" if sg_ else "surface normal, outward sign not determined",
                "area_mm2": f["area"], "box_B": bboxB(comp, f["box"])}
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
check("plane_normals_outward_sign_found_for_every_face", all(sg for _, sg in NORMAL_SIGNS), f"{len(NORMAL_SIGNS)} plane faces of the treatment tables, {sum(1 for _, sg in NORMAL_SIGNS if not sg)} without a sign")

# ---- the two latch contacts, described by the surfaces they sit on (audit CAD-09.1 finding 3)
NUT, SEAR, TRG = "A. Slider-1/NutV2-1", "A. Slider-1/Sear-1", "A. Slider-1/TriggerLeft-1"


def cyl_y(comp, faces):
    """Cylinder faces with their axis along y_B: (radius, centre (x, z) in B, face)."""
    R, T = RT(comp)
    out = []
    for f in faces:
        if f["type"] == "cyl" and abs(abs((np.array(f["ax"]) @ R)[1]) - 1) < 1e-6:
            out.append((f["r"], (np.array(f["o"]) @ R + T)[[0, 2]], f))
    return out


def plane_xz(comp, f):
    lo_, hi_ = [np.array(b) for b in bboxB(comp, f["box"])]
    return outward(comp, f)[0], lo_, hi_


def surface_at(comp, faces, P, tol=2e-3):
    """Which cylinder (axis along y) a side-outline point lies on, and whether it is concave there."""
    P = np.array(P, float)
    r_, c_, _ = min(cyl_y(comp, faces), key=lambda t: abs(np.linalg.norm(P - t[1]) - t[0]))
    res = float(abs(np.linalg.norm(P - c_) - r_))
    nrm = mesh_normal_near(comp, P[0], P[1])
    return {"radius_mm": round(r_, 4), "centre_B_xz": r4(c_, 3), "residual_mm": round(res, 4), "concave": bool(nrm @ (c_ - P) > 0),
            "outward_normal_xz": r4(nrm, 2)}


_ns = S02["nut_sear_contact"]
P_NUT, P_SEAR = np.array(_ns["nut_point_B"]), np.array(_ns["sear_point_B"])
_sear_at = surface_at(SEAR, LT["Sear"]["faces"], P_SEAR)
# sear: the underside flat of the nose next to that radius (outward normal down)
_sf = [(plane_xz(SEAR, f), f) for f in LT["Sear"]["faces"] if f["type"] == "plane"]
_sflat = [(n_, lo_, hi_, f) for (n_, lo_, hi_), f in _sf if n_[2] < -0.99 and lo_[0] > P_SEAR[0] - 0.5 and hi_[0] < P_SEAR[0] + 1.5][0]
SEAR_FLAT_LEN = float(np.hypot(_sflat[2][0] - _sflat[1][0], _sflat[2][2] - _sflat[1][2]))
_end = np.array([_sflat[1][0], _sflat[2][2]])       # rear end of the flat (min x; the flat rises toward -x)
SEAR_PAST_FLAT = float(np.linalg.norm(P_SEAR - _end))
# nut: the lobe flat (outward normal up) and the body cylinder about the pivot
_nf = [(plane_xz(NUT, f), f) for f in LT["NutV2"]["faces"] if f["type"] == "plane"]
_nflat = [(n_, lo_, hi_, f) for (n_, lo_, hi_), f in _nf if n_[2] > 0.99 and lo_[0] - 1e-3 <= P_NUT[0] <= hi_[0] + 1e-3][0]
_piv = np.array(S02["nut_pivot"]["value_B"])
_nbody = min(cyl_y(NUT, LT["NutV2"]["faces"]), key=lambda t: abs(np.linalg.norm(P_NUT - t[1]) - t[0]))
_treated = []
for part_, comp_ in (("NutV2", NUT), ("Sear", SEAR)):
    for k_, v_ in LT[part_]["treatments"].items():
        if v_["type"] not in ("Fillet", "Chamfer", "VarFillet"):
            continue
        for f_ in v_["faces"]:
            lo_, hi_ = [np.array(b) for b in bboxB(comp_, f_["box"])]
            Pq = P_NUT if part_ == "NutV2" else P_SEAR
            dx = max(lo_[0] - Pq[0], 0, Pq[0] - hi_[0]); dz = max(lo_[2] - Pq[1], 0, Pq[1] - hi_[2])
            _treated.append((round(float(np.hypot(dx, dz)), 3), part_, k_))
NEAR_TREAT = {part_: min(t for t in _treated if t[1] == part_) for part_ in ("NutV2", "Sear")}     # box distance in the x-z plane
SEAR_CHAMFER_DIST = min(t for t in _treated if t[1] == "Sear" and t[2] == "Chamfer1")[0]
check("nut_sear_contact_surfaces", abs(P_NUT[0] - _nflat[1][0]) < 1e-3 and abs(np.linalg.norm(P_NUT - _nbody[1]) - _nbody[0]) < 1e-3 and np.abs(_nbody[1] - _piv).max() < 1e-3
      and _sear_at["residual_mm"] < 2e-3 and _sear_at["concave"] and abs(_sear_at["radius_mm"] - 1.25) < 1e-6
      and all(dim(LT["Sear"], k) == 1.25 for k in ("D2@Sketch1", "D8@Sketch1", "D14@Sketch1")) and NEAR_TREAT["NutV2"][0] > 0.5 and NEAR_TREAT["Sear"][0] > 0.5,
      f"nut point on the end of the lobe flat (x {_nflat[1][0]:.3f}..{_nflat[2][0]:.3f}) and on R {_nbody[0]:.4f} about the pivot; sear point on {_sear_at}; sear underside flat x {_sflat[1][0]:.3f}..{_sflat[2][0]:.3f}, {SEAR_FLAT_LEN:.3f} long, point {SEAR_PAST_FLAT:.3f} past its end; nearest fillet or chamfer face (box distance in x-z, must be clear of the point): {NEAR_TREAT}; sear Chamfer1 {SEAR_CHAMFER_DIST} away")
P_ST_SEAR, P_ST_TRG = np.array([-206.929, 8.161]), np.array([-206.883, 8.146])      # CAD-01 mesh vertices (first submission), saved pose
_st_sear = surface_at(SEAR, LT["Sear"]["faces"], P_ST_SEAR, tol=0.02)
_tf1 = cyl_y(TRG, LT["TriggerLeft"]["treatments"]["Fillet1"]["faces"])[0]
_trg_res = abs(np.linalg.norm(P_ST_TRG - _tf1[1]) - _tf1[0])
check("sear_trigger_contact_surfaces", _st_sear["residual_mm"] < 0.02 and _st_sear["concave"] and abs(_st_sear["radius_mm"] - 1.25) < 1e-6
      and abs(_tf1[0] - dim(LT["TriggerLeft"], "D1@Fillet1")) < 1e-9 and _tf1[0] == 0.25 and _trg_res < 0.02,
      f"sear point on {_st_sear}; trigger point {_trg_res:.4f} from the Fillet1 R {_tf1[0]} surface (axis B x, z {r4(_tf1[1], 3)})")

_gf = [f for f in LT["NutV2"]["faces"] if f["type"] == "cyl" and abs(abs(f["ax"][0]) - 1) < 1e-6 and abs(f["r"] - dim(LT["NutV2"], "D1@Sketch2")) < 1e-6][0]
GROOVE_PART_Y = _gf["o"][1] - _gf["r"]
NUT_PIVOT_Z = _piv[1]
GROOVE_Z = round(NUT_PIVOT_Z + GROOVE_PART_Y, 4)
_Rn, _Tn = RT(NUT)
NUT_ANGLE = abs(math.degrees(math.atan2((np.array([1.0, 0, 0]) @ _Rn)[2], (np.array([1.0, 0, 0]) @ _Rn)[0])))
_gl = toB(NUT, [[_gf["box"][0], GROOVE_PART_Y, 0.0], [_gf["box"][3], GROOVE_PART_Y, 0.0]])
_gx, _gz = _gl[:, 0], _gl[:, 2]
_bore = [t for t in cyl_y(NUT, LT["NutV2"]["faces"]) if abs(t[0] - 1.5) < 1e-6 and np.abs(t[1] - _piv).max() < 1e-3]
check("groove_floor_z_latched_from_raw_face", GROOVE_Z == 22.5004 and len(_bore) == 1 and np.abs(toB(NUT, [[0, 0, 0]])[0][[0, 2]] - _piv).max() < 1e-3 and abs(NUT_ANGLE - 0.749) < 1e-3,
      f"floor cylinder R {_gf['r']:.4f} at part y {_gf['o'][1]:.4f} -> lowest line part y {GROOVE_PART_Y:.4f}; pivot z_B {NUT_PIVOT_Z}; nut angle in the saved pose {NUT_ANGLE:.4f} deg")

latch = {
    "provenance": "geometry read from the CAD part files (feature faces and their neighbours), placed with the CAD-01 Load transforms (saved pose; nut, sear and triggers are rotationally free in the CAD). Plane normals are outward normals: direction from the CAD face, sign from the CAD-01 mesh of the same part. Contact locations derived from the CAD-01 meshes (vertex distance) and CAD-02 (nut-sear closest points)",
    "edge_treatments_summary": {
        "NutV2": "Fillet1 R 0.5 (D1@Fillet1): the two claw tips at the top of the head, joining the +-3.4 side faces, the sloped claw face (outward normal (-0.94, 0, 0.33)) and the R 5 top, B x -182.9..-182.2, z 28.6..28.9; and the rear edge of the head across the full width (y -3.4..3.4) at B(-189.9, z 19.6..20.1), joining the head's rear face (outward normal -x) and the sloped top of the head (outward normal (-0.42, 0, 0.91): it faces up and to the rear). Fillet4 R 0.5: torus around the groove mouth at the sloped top face, z 22.3..27.6. Fillet5 R 1.5: the groove walls' top edges at the claw, z 26.7..28.3. Cut-Extrude1: the bolt groove (R 1.5 floor, walls y +-1.5, D1@Sketch2 1.5, D2@Sketch2 4.884)",
        "Sear": "Chamfer1 0.2 x 45 deg (D1@Chamfer1 0.2): two edges across the full width (y -5.25..5.25): the lower front edge of the nose, B x -190.22..-190.02, z 16.93..17.10, between the underside flat of the nose (outward normal (-0.10, 0, -0.995): it faces down, the sear's material is above it; x -191.135..-190.222) and the nose's end face (outward normal +x, x -190.02, z 17.10..17.91); and the tail's lower front edge, B x -207.29..-207.10, z 6.31..6.40, between the tail underside (outward normal (-0.36, 0, -0.94)) and the tail's front step (outward normal +x, z 6.40..7.64). Neither chamfered edge is a contact edge in the saved pose. Fillet1 R 3.0 and Fillet2 R 3.0: the top corners of the sear body (z 17.9..21.0 and 20.1..21.0). Cut-Extrude1: dia 1.6 blind hole on the mid-plane",
        "TriggerLeft": "Fillet1 R 0.25: the edge of the front-top catch face, B x -206.94..-206.67, z 7.98..8.24, y 0..5.25, joining the catch face (outward normal -x, z 6.24..7.98) and the R 5 top. Chamfer1 0.5 (D1@Chamfer1): a short blade edge at the rear of the finger (x -232.9, z -20.5..-19.4). Chamfer3 0.5: two edges of the rear tab (x -226.9..-226.3, z 5.3..7.5). Chamfer4 0.5: the blade's outer edges at |y| 3.25..3.85 along the R 46 and R 45.5 front of the finger (z -43.4..-6.9). Fillet4 R 3.0, Fillet6 R 2.0 (D1@Fillet6): inside corners of the outline. Fillet7 R 20.0 (torus, D1@Fillet7): blends the |y| 3.75 step face into the blade, B x -231.9..-219.8, z -25.1..-6.9. VarFillet1: radius 0 to 5 to 1 (D0 1.0, D01 5.0, D02 1.0, D03 1.0, D04 0, D05 0) along the front of the blade between |y| 2.75 and 3.75, x -222.3..-210.8, z -42.9..-14.8. TriggerRight is derived from TriggerLeft (no own treatment features)",
    },
    "contacts_vs_treatments": {
        "provenance": "positions: CAD-02 closest points (nut-sear) and CAD-01 mesh vertices (sear-trigger), saved pose. Surfaces: CAD faces of the part files (radius, axis), outward side from the CAD-01 mesh. Derived, nothing measured",
        "nut_sear": {
            "nut_point_B": _ns["nut_point_B"], "sear_point_B": _ns["sear_point_B"], "gap_mm_saved_pose": _ns["min_gap_mm_in_saved_pose"],
            "nut_side": {"surface": "the corner between the nut's lobe flat (outward normal up, x %.3f..%.3f, z %.3f..%.3f) and its R %.4f body cylinder about the pivot: the point is the rear end of the flat, |point - pivot| = %.4f. A plain corner across y -3.4..3.4: no fillet or chamfer feature makes it (nearest treated face: %s, %.2f mm away)" % (
                             _nflat[1][0], _nflat[2][0], _nflat[1][2], _nflat[2][2], _nbody[0], float(np.linalg.norm(P_NUT - _piv)), NEAR_TREAT["NutV2"][2], NEAR_TREAT["NutV2"][0]),
                         "on_an_edge": True, "edge_treatment": None},
            "sear_side": {"surface": "the concave R %.2f of the nose's notch, axis at B(%.3f, %.3f) (Sketch1 arc; D2, D8 and D14@Sketch1 are all 1.25, which of them drives this arc was not read). The point is %.2f mm past the rear end of the nose's underside flat, which is %.2f mm long (x %.3f..%.3f)" % (
                              _sear_at["radius_mm"], _sear_at["centre_B_xz"][0], _sear_at["centre_B_xz"][1], SEAR_PAST_FLAT, SEAR_FLAT_LEN, _sflat[1][0], _sflat[2][0]),
                          "on_an_edge": False, "radius_mm": _sear_at["radius_mm"], "concave": _sear_at["concave"], "centre_B_xz": _sear_at["centre_B_xz"],
                          "underside_flat_length_mm": round(SEAR_FLAT_LEN, 3), "point_past_end_of_flat_mm": round(SEAR_PAST_FLAT, 3),
                          "nearest_treatment": "Chamfer1 0.2 at the nose's lower front edge, %.2f mm ahead of the point; the R 3.0 top corner (Fillet1) starts %.2f mm above it" % (SEAR_CHAMFER_DIST, NEAR_TREAT["Sear"][0])},
            "reading": "in the saved pose the nut bears with a plain corner on the sear's concave notch radius, just past the end of a %.2f mm flat; it does not bear flat on flat. Saved pose with free parts (not a solved latched pose): TRIG-13 should look at this first (North Star case law, trigger v1: nut on its corner)" % SEAR_FLAT_LEN,
            "y_overlap": "nut y -3.4..3.4 (full width at the lobe; its 3 mm groove is in the head, z 22.5 and above), sear y -5.25..5.25: overlap y -3.4..3.4 = 6.8 mm (CAD-02); section drawn in CAD-09_figures/nut_sear_section_x.png (left panel: sear above z 17.0, nut below 16.93)"},
        "sear_trigger": {
            "sear_point_B": [-206.929, 5.25, 8.161], "trigger_point_B": [-206.883, 5.25, 8.146], "vertex_gap_mm": 0.049,
            "sear_side": {"surface": "the concave R %.2f of the tail's notch, axis at B(%.3f, %.3f) (Sketch1 arc, one of D2 / D8 / D14@Sketch1 1.25); not on an edge. The tail chamfer 0.2 is 1.8 mm lower (z 6.31..6.40)" % (_st_sear["radius_mm"], _st_sear["centre_B_xz"][0], _st_sear["centre_B_xz"][1]),
                          "on_an_edge": False, "radius_mm": _st_sear["radius_mm"], "concave": _st_sear["concave"], "centre_B_xz": _st_sear["centre_B_xz"]},
            "trigger_side": {"surface": "the catch edge, which is Fillet1 R %.2f (D1@Fillet1@TriggerLeft), between the catch face (outward normal -x) and the R 5 top; TriggerRight carries the mirrored fillet" % _tf1[0],
                             "on_an_edge": True, "edge_treatment": "Fillet1 R 0.25", "radius_mm": _tf1[0]},
            "reading": "a convex R 0.25 on the trigger in a concave R 1.25 on the sear, across the full width in the saved pose (parts free)",
            "y_overlap": "sear y -5.25..5.25, each trigger half y 0..+-5.25: the contact runs across the full 10.5 mm in the saved pose"},
    },
    "sear_Sketch3": "Sketch3@Sear is the last feature of the part and no feature uses it: dimensions D1 %s, D2 %s, D3 %s (a stadium 5.0 wide with centres 1.5 apart, audit CAD-09.1 out of scope 2). It removes or adds nothing. Possibly an unfinished pocket; purpose not readable" % (
        dim(LT["Sear"], "D1@Sketch3"), dim(LT["Sear"], "D2@Sketch3"), dim(LT["Sear"], "D3@Sketch3")),
    "sear_blind_hole": {"cited_from": "CAD-02 latch_polygons.parts.Sear-1.stack.blind_hole (dia 1.6, 2.5 deep, floor centre B(-204.779, 10.746), 1.85 mm behind the floor along the axis, 1.17 least)",
                        "what_sits_in_it": "nothing: no component of A. Slider has its bounding box at the hole (CAD-01 meshes, Load). No spring or plunger is modelled"},
    "trigger_spot_face": {"cited_from": "CAD-02 (dia 4.2 x 1.0, |y| < 2.1)",
                          "what_bears_on_it": "nothing modelled. Facing it is TriggerSpringSupport-1 (A. Slider; 11.0 wide in y, -5.5..5.5; pin bore dia 2.1 at B(-213.985, 12.819) on the MidPlates' dia 1.6 hole) whose Cut-Extrude3 is a matching dia 4.2 x 1.0 seat (D1@Sketch2 4.2, D1@Cut-Extrude3 1.0) centred at B(-215.993, 0, 13.951), axis (-0.94, 0, -0.342). Seat centres 11.32 mm apart in the saved pose; the two seat axes are 23 and 38 deg off the line joining them (trigger free in the CAD). Reads as the seats of a trigger return spring that is not in the CAD (assumed)"},
    "groove_floor": {"value_z_B_latched": GROOVE_Z, "definition": "latched = NutV2 part axes parallel to B (nut angle 0, the pose of change log section 10)",
                     "source": "Cut-Extrude1 R %.1f groove floor cylinder (D1@Sketch2@NutV2), axis along part x at part y %.4f, lowest line at part y %.4f; pivot z_B %.1f (CAD-02 nut_pivot), pivot bore on the part origin" % (_gf["r"], _gf["o"][1], GROOVE_PART_Y, NUT_PIVOT_Z),
                     "saved_pose": "nut turned %.3f deg in the saved pose: floor z_B %.3f..%.3f over x %.2f..%.2f" % (NUT_ANGLE, min(_gz), max(_gz), min(_gx), max(_gx))},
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
    "string_seat_C": {"low_friction_mu_below_%.3f" % MU_LIMIT: r4(lo), "no_sliding_mu_above_%.3f" % MU_LIMIT: r4(SEAT_NOSLIDE), "handoff": list(ho),
                      "wall_axis_point_nearest_handoff_C": ss2["value_C"], "which_applies": "assumed (friction and pull direction); see string_seat.seats",
                      "source": "PlateSliderV3 Sketch1: R 1.5 arcs Arc13 / Arc14 and wall Line14 (this snapshot string_seat; arc centres in C cited from CAD-02)"},
    "carriage_plate_thickness_mm": {"value": PLATE_T, "source": "D1@Boss-Extrude1@PlateSliderV3"},
    "carriage_plate_y_band": {"value": PLATE_Y, "T_y_10.0": "outer face (sketch plane)", "mirror": PLATE_M_Y, "source": "the two large faces of PlateSliderV3 / PlateSliderV3_M, Load transforms"},
    "slider_flat_mm": {"value": _std["flat_length_mm"], "trimmed": _sld["2x1 Oblong Slider Trimmed"]["flat_length_mm"], "source": "D2@Sketch1 of 2x2 / 2x1 / 4.3x0 Oblong Slider (Trimmed: 1.8)"},
    "slider_across_flats_mm": {"value": _std["across_flats_mm"], "source": "2 x D1@Sketch1 2.05"},
    "slider_bore_mm": {"value": _std["bore_mm"], "source": "D3@Sketch1 3.0"},
    "wall_clearance_mm": {"value": sliders["wall_clearance_mm_per_side"]["straight"], "source": "derived: slot width %s (all four plates) - across flats %s, halved; curve inner %s, outer %.5f" % (
        SLOT_W, _AF, sliders["wall_clearance_mm_per_side"]["front_curve_inner"], sliders["wall_clearance_mm_per_side"]["front_curve_outer"])},
    "groove_floor_z_latched": {"value": GROOVE_Z, "source": latch["groove_floor"]["source"], "definition": latch["groove_floor"]["definition"]},
    "nock_tang_width": {"value": None, "status": "not readable", "reason": latch["nock_tang"]},
    "closer_rod": {"B_stow": r4(_cr[0]), "C_computed": r4(CLOSER_C[0]), "instances": ["3x7.5 Dowel-1", "3x7.5 Dowel-2"],
                   "suppressed": any(pins[k]["suppressed_in_Load"] for k in ("3x7.5 Dowel-1", "3x7.5 Dowel-2")), "C_cited": S02["linkage"]["closer_rod_C"]},
    "carriage_pins_diameter_mm": {"value": P33["shank_dia"], "source": "D5@Sketch1@3x33 Dowel (shank), instances A. Slider-1/3x33 Dowel-1 (front) and -2 (rear); not the crank pin 3x27 Dowel-1"},
    "rear_slot_rear_end_arc_centre_x": {"value": _P0["rear_slot"]["end_arc_centres_x"][0], "all_four_plates": len({v["rear_slot"]["end_arc_centres_x"][0] for v in slots["plates"].values()}) == 1,
                                        "source": "R 2.1 end-cap cylinder faces of the four plate parts (slots_all_plates)"},
    "pin_paths_and_travel_limit": {"cited": True, "where": "CAD-02 pin_paths.as_drawn (PinPaths-SliderBody_SlotMaster rear line x -183.5197..-19.1797, front line from -163.5197, arc R 17 to B(1.2853, -4.1127); PinPathsLocal rear line to -18.1797) and pin_paths.rear_pin_travel_limit (RearPin_TravelLimit 0..165.340, saved 164.342)"},
    "limbs_per_side": {"value": len(LIMBS) // 2, "source": "four 25mm Limb components (Limb-1..4), two per side, upper and lower"},
}

# ================================================================ LIMB TIP CLAMP (LimbClamp, named in the limb-root acceptance line)
# Read in the rework session (audit CAD-09.1 finding 6): part3_LimbClamp / ExtLimbClamp / LimbClampSpacer.json, each part
# file opened alone and read-only. Placed with the CAD-01 Load transforms.
LC = {q: raw(f"part3_{q}.json") for q in ["LimbClamp", "ExtLimbClamp", "LimbClampSpacer"]}
TIPS = {"upper_left": ("A. Riser-1/25mm Limb-1", "A. Cam-1/LimbClamp-1", "A. Cam-1/LimbClampSpacer-1", "A. Cam-1/ExtLimbClamp-1"),
        "lower_left": ("A. Riser-1/25mm Limb-2", "A. Cam-1/LimbClamp-2", "A. Cam-1/LimbClampSpacer-2", "A. Cam-1/ExtLimbClamp-2")}
TIP_LEN = dim(LIMB_PART, "D5@Sketch1")        # 50.0 straight tip of the sweep path
_lp = [f for f in LIMB_PART["faces"] if f["type"] == "plane"]
_tipflats = [f for f in _lp if abs(f["area"] - TIP_LEN * LIMB_FLAT) < 1e-3]
_tipend = [f for f in _lp if f["box"][3] < -100 and f not in _tipflats][0]
_arc_c = np.array([-LIMB_STRAIGHT, -R_PATH, 0.0])          # part frame: centre of the sweep path arc
_tens = max(_tipflats, key=lambda f: np.linalg.norm(np.array(f["p"]) - _arc_c))      # outer (convex, tension) flat
_comp = min(_tipflats, key=lambda f: np.linalg.norm(np.array(f["p"]) - _arc_c))
_mp = np.array(_tens["n"]) * np.sign((np.array(_tens["p"]) - np.array(_comp["p"])) @ np.array(_tens["n"]))     # compression -> tension
_mid = (np.array(_tens["p"]) + ((np.array(_comp["p"]) - np.array(_tens["p"])) @ _mp) * _mp / 2)
_tp = np.array(_tipend["n"]) * np.sign((np.array(_tipend["p"]) - np.array(_tens["p"])) @ np.array(_tipend["n"]))   # toward the tip end
check("limb_tip_is_straight_50_and_5_thick", len(_tipflats) == 2 and abs(abs((np.array(_comp["p"]) - np.array(_tens["p"])) @ _mp) - LIMB_T) < 1e-6 and abs(_mp @ _tp) < 1e-9,
      f"two flats {TIP_LEN} x {LIMB_FLAT}, {abs((np.array(_comp['p']) - np.array(_tens['p'])) @ _mp):.4f} apart")


def tip_amw(Ln, P):
    """B points -> (a along the tip axis, 0 at the limb's tip end, negative toward the root; m across the thickness, + = tension face; w across the width)."""
    R, T = RT(Ln)
    e = np.array(_tipend["p"]) - ((np.array(_tipend["p"]) - _mid) @ _mp) * _mp
    e[2] = 0.0
    O = e @ R + T
    d = np.asarray(P, float) - O
    return np.stack([d @ (_tp @ R), d @ (_mp @ R), d @ (np.array([0, 0, 1.0]) @ R)], axis=1)


def _corners(comp, f):
    import itertools
    return toB(comp, list(itertools.product(*[(f["box"][i], f["box"][i + 3]) for i in range(3)])))


limb_tip_clamp = {"limbs": {}}
for key, (Ln, cl, sp, ex) in TIPS.items():
    R_l, _ = RT(Ln)
    mB, tB = _mp @ R_l, _tp @ R_l
    bear, seats, ends = [], [], []
    for comp, part in ((cl, "LimbClamp"), (sp, "LimbClampSpacer")):
        Rc, Tc = RT(comp)
        for f in LC[part]["faces"]:
            q = tip_amw(Ln, _corners(comp, f))
            if f["type"] == "plane":
                n = np.array(f["n"]) @ Rc
                pm = tip_amw(Ln, [np.array(f["p"]) @ Rc + Tc])[0][1]
                if abs(abs(n @ mB) - 1) < 1e-6 and abs(abs(pm) - LIMB_T / 2) < 0.02 and part == "LimbClamp":
                    wlo, whi = max(q[:, 2].min(), -LIMB_FLAT / 2), min(q[:, 2].max(), LIMB_FLAT / 2)
                    bear.append({"part": comp.split("/")[1], "limb_face": "tension (+m, convex side)" if pm > 0 else "compression (-m)", "face_m": r4(pm),
                                 "gap_to_limb_face_mm": abs(r4(abs(pm) - LIMB_T / 2)), "a": r4([q[:, 0].min(), q[:, 0].max()]), "length_along_limb_mm": r4(q[:, 0].max() - q[:, 0].min()),
                                 "face_w": r4([q[:, 2].min(), q[:, 2].max()]), "on_limb_flat_w": r4([wlo, whi]), "area_on_limb_flat_mm2": r4((whi - wlo) * (q[:, 0].max() - q[:, 0].min()), 2)})
                if abs(abs(n @ tB) - 1) < 1e-6 and part == "LimbClamp" and q[:, 1].min() < 0 < q[:, 1].max() + LIMB_T:
                    ends.append(round(float(q[:, 0].mean()), 4))
            elif f["type"] == "cyl" and abs(abs((np.array(f["ax"]) @ Rc) @ tB) - 1) < 1e-6 and abs(f["r"] - LIMB_T / 2) < 1e-6:
                c = tip_amw(Ln, [np.array(f["o"]) @ Rc + Tc])[0]
                edge_w = math.copysign(LIMB_FLAT / 2, c[2])
                seats.append({"part": comp.split("/")[1], "radius_mm": round(f["r"], 4), "axis_m_w": r4(c[1:]), "limb_edge_radius_axis_w": edge_w,
                              "clearance_to_limb_edge_mm": r4(abs(c[2]) - abs(edge_w)) + 0.0, "clearance_sign": "+ = seat clear of the limb's edge radius, - = seat overlaps it (nominal interference)", "a": r4([q[:, 0].min(), q[:, 0].max()])})
    Rx, Tx = RT(ex)
    bore = [f for f in LC["ExtLimbClamp"]["faces"] if f["type"] == "cyl" and abs(f["r"] - dim(LC["ExtLimbClamp"], "D1@Sketch2") / 2) < 1e-6][0]
    bc = tip_amw(Ln, [np.array(bore["o"]) @ Rx + Tx])[0]
    limb_tip_clamp["limbs"][key] = {
        "components": {"limb": Ln.split("/")[1], "clamp": cl.split("/")[1], "spacer": sp.split("/")[1], "ext_clamp": ex.split("/")[1]},
        "bearing_faces_on_the_limb": sorted(bear, key=lambda b: b["face_m"]),
        "edge_seats": seats,
        "clamp_ends_a": sorted(set(ends)),
        "cam_axle_bore": {"diameter_mm": round(2 * bore["r"], 4), "axis_a_m": r4(bc[:2]), "axis_along": "w (z_B)",
                          "bore_surface_to_limb_tension_face_mm": r4(bc[1] - LIMB_T / 2 - bore["r"])},
    }
_ul = limb_tip_clamp["limbs"]["upper_left"]
_LCd = LC["LimbClamp"]
check("limb_tip_clamp_slot_equals_limb_thickness", dim(_LCd, "D2@Sketch1") == LIMB_T and dim(_LCd, "D1@Boss-Extrude1") == 20.0 and dim(_LCd, "D3@Sketch1") == 2.0
      and all(len(v["bearing_faces_on_the_limb"]) == 2 and all(abs(b["gap_to_limb_face_mm"]) < 1e-3 and abs(b["length_along_limb_mm"] - 20.0) < 1e-3 and abs(b["a"][1]) < 1e-3
                                                              for b in v["bearing_faces_on_the_limb"]) for v in limb_tip_clamp["limbs"].values()),
      json.dumps({k: [(b["limb_face"][:11], b["gap_to_limb_face_mm"], b["a"], b["on_limb_flat_w"]) for b in v["bearing_faces_on_the_limb"]] for k, v in limb_tip_clamp["limbs"].items()}))
# exit edges: is any face other than the two slot walls and the end face within 0.3 mm of the line where the limb leaves the clamp?
_near_exit = []
for key, (Ln, cl, sp, ex) in TIPS.items():
    Rc, _ = RT(cl)
    R_l, _ = RT(Ln)
    for i, f in enumerate(LC["LimbClamp"]["faces"]):
        if f["type"] == "plane":
            n = np.array(f["n"]) @ Rc
            if abs(abs(n @ (_mp @ R_l)) - 1) < 1e-6 or abs(abs(n @ (_tp @ R_l)) - 1) < 1e-6:
                continue                      # a slot wall, an outer wall or an end face
        q = tip_amw(Ln, _corners(cl, f))
        da = max(q[:, 0].min() + 20.0, 0, -20.0 - q[:, 0].max())
        dm = min(max(q[:, 1].min() - sg * LIMB_T / 2, 0, sg * LIMB_T / 2 - q[:, 1].max()) for sg in (1, -1))
        dw = max(q[:, 2].min() - 9.5, 0, -9.5 - q[:, 2].max())
        if math.sqrt(da ** 2 + dm ** 2 + dw ** 2) < 0.3:
            _near_exit.append((key, i, f["type"]))
check("tip_clamp_exit_edges_carry_no_fillet_or_chamfer", not _near_exit,
      f"faces of LimbClamp other than slot walls and end faces within 0.3 mm of the exit edges (a = -20, m = +-2.5, |w| < 9.5): {_near_exit}")
_seat_txt = {k: {s_["part"]: s_["clearance_to_limb_edge_mm"] for s_ in v["edge_seats"]} for k, v in limb_tip_clamp["limbs"].items()}
_depth = {k: round(abs(v["edge_seats"][0]["axis_m_w"][1] - v["edge_seats"][1]["axis_m_w"][1]), 4) for k, v in limb_tip_clamp["limbs"].items()}
limb_tip_clamp.update({
    "provenance": "geometry read from the CAD: LimbClamp.SLDPRT, ExtLimbClamp.SLDPRT, LimbClampSpacer.SLDPRT opened alone and read-only on 2026-12-01 (rework session), features, dimensions, sketches and faces; placed with the CAD-01 Load transforms. Distances derived. Nothing measured. The right-hand parts (MirrorLimbClamp, MirrorExtLimbClamp, MirrorLimbClampSpacer in MirrorA. Cam-3) were not read",
    "frame": "per limb tip: a along the limb's straight tip (%.1f mm, D5@Sketch1@25mm Limb), 0 at the limb's end face, negative toward the root; m across the thickness (+m = tension / convex face); w across the width" % TIP_LEN,
    "what_it_is": "LimbClamp is the tip clamp in A. Cam, not a root part: a U-shaped block whose slot takes the last 20 mm of the limb; with ExtLimbClamp screwed on its tension side it also forms the split dia %.2f bore of the cam axle. Material 6061-T6 (SS) on all three parts" % dim(_LCd, "D1@Sketch2"),
    "which_faces_bear": "both slot walls, flat on flat: one on the limb's tension face, one on its compression face, each over a = -20.0..0 (flush with the limb's end) and over the limb's 20 mm flat (%.1f mm2 per face upper left, %.1f lower left), nominal gap 0 (slot D2@Sketch1 %.1f = limb thickness %.1f: no clearance, no squeeze). Across the width the limb sits between two R 2.5 seats, the closed end of the clamp's slot and LimbClampSpacer; clearance of each seat to the limb's edge radius, per limb (+ clear, - overlap): %s. Upper left: the limb touches its spacer and is 0.1213 clear of the slot end. Lower left: the slot end of LimbClamp-2 overlaps the limb's edge radius by 0.1213 (limb edge top z_B 16.8002, seat top 16.6790) and the spacer is 0.2426 clear. Both follow from A. Cam sitting 0.1213 low in z against the limb pair (the same 0.1213 as PX2 mate Parallel2 in the CAD-02 change log, which reports the two flat faces as apart with no contact; the overlap is on the R 2.5 edge, derived here from the face axes, not from a body boolean)" % (
        _ul["bearing_faces_on_the_limb"][0]["area_on_limb_flat_mm2"], limb_tip_clamp["limbs"]["lower_left"]["bearing_faces_on_the_limb"][0]["area_on_limb_flat_mm2"],
        dim(_LCd, "D2@Sketch1"), LIMB_T, json.dumps(_seat_txt)),
    "edges_next_to_the_limb": "where the limb leaves the clamp (a = -20.0) both slot walls end on the clamp's plain end face: no fillet or chamfer face exists between a slot wall and an end face (the part's fillets are Fillet1 R %.1f along the limb axis at the axle boss and Fillet2 R %.1f at the legs' free corners beyond the limb's width; Chamfer1/2 %.1f are on the outer edges). So the limb exits over two sharp 6061 edges, one on each face" % (
        dim(_LCd, "D1@Fillet1"), dim(_LCd, "D1@Fillet2"), dim(_LCd, "D1@Chamfer1")),
    "walls": "slot walls %.1f mm thick (D3@Sketch1), 6061: at the 2.0 mm line of the audit standard's part-sanity table. Clamp screws: two dia %.1f holes through both walls and the spacer (D3@Sketch3), %.1f apart (D2@Sketch3), beyond the limb's edge (not through the limb)" % (
        dim(_LCd, "D3@Sketch1"), dim(_LCd, "D3@Sketch3"), dim(_LCd, "D2@Sketch3")),
    "dimensions": {q: {k.split("@" + q)[0]: (round(v["v"] * 1000, 4) if not k.startswith("D2@Chamfer") else round(math.degrees(v["v"]), 3)) for k, v in LC[q]["dims"].items()} for q in LC},
    "width_question_CAD-1796091403": "the slot is open on one side and closed by the spacer, so the clamp is not tied to a 25 mm limb by a closed pocket: distance between the two R 2.5 seat axes %s (the 20.0 flat of a 25 mm limb plus the clearances above). A 20 mm limb would need a spacer 5 mm deeper. Reported for BAL; not decided here" % json.dumps(_depth),
})

# ================================================================ SECTIONS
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
        "rework_1": "audit CAD-09.1 answered from the committed raw reads, plus three part files read in the rework session (LimbClamp, ExtLimbClamp, LimbClampSpacer; each opened alone with OpenDoc6 options 3 and closed, file times unchanged, mtime_before / mtime_after in part3_*.json). No assembly was opened in the rework session",
        "read": "read-only. Part files opened with OpenDoc6 options 3 (Silent|ReadOnly) and closed; A. Riser.SLDASM read-only for mates and pattern features; PX2.SLDASM read-only in Load for body booleans and the string-sketch attachment, once switched to Preload in memory for the Preload string sketches and closed unsaved, once rebuilt in memory (EditRebuild3) and closed unsaved. Nothing saved: PX2.SLDASM file time 1796018673.264 before and after; newest SolidWorks file under PX2 unchanged",
        "raw": "data/cad_exports/2026-12-01_CAD-09_raw/", "builder": "data/cad_exports/tools/build_cad09.py",
        "cites": "data/cad_snapshots/2026-12-01_asbuilt.json (CAD-02, not edited)",
        "transforms": "comps.json of this read (PX2 Load) and data/cad_exports/2026-11-30_v1/transforms.json (CAD-01 Load); equal to 1e-3 mm where both exist",
        "frame": "B = PX2 Load world; landmark residuals as CAD-02 (<= 0.0035 mm, frame.landmarks_Load), this read's transforms equal CAD-01's",
    },
    "units": "mm, deg, g",
    "limb_root": limb_root_common,
    "limb_tip_clamp": limb_tip_clamp,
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
