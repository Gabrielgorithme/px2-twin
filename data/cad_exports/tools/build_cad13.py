"""CAD-13 builder: limb-root M3 screw, head on metal (FrontLimbHolder outer face), thread in the TPU cushion.

Reads only committed files:
  data/cad_exports/2026-12-01_CAD-13/raw/part_*.json          part reads after the edit (sw_reads_cad13.py)
  data/cad_exports/2026-12-01_CAD-13/raw/px2_transforms_Load_after.json   PX2 Load transforms after the edit (m, SW ArrayData[:12])
  data/cad_exports/2026-12-01_CAD-13/raw/session_cad13.json    values printed by SolidWorks in the edit session
  data/cad_exports/2026-12-01_CAD-09_raw/part_*.json           the same parts before the edit (CAD-09 read)
  data/cad_snapshots/2026-12-01_asbuilt_2.json                 limb-root frames (s, n, w) per limb (CAD-09)
  data/cad_exports/2026-11-30_v1/{transforms,mass_properties}.json   CAD-01 pack (Preload poses, old masses, landmarks)
Writes:
  data/cad_snapshots/2026-12-01_CAD-13_limb_root_screw.json
  data/cad_exports/2026-12-01_CAD-13/{transforms.json, mass_properties.json, checks.json}
Run: python data/cad_exports/tools/build_cad13.py   (prints "N/N checks pass")
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
EX = ROOT / "data/cad_exports/2026-12-01_CAD-13"
RAW = EX / "raw"
OLD = ROOT / "data/cad_exports/2026-12-01_CAD-09_raw"
PACK = ROOT / "data/cad_exports/2026-11-30_v1"
SNAP_IN = ROOT / "data/cad_snapshots/2026-12-01_asbuilt_2.json"
SNAP_OUT = ROOT / "data/cad_snapshots/2026-12-01_CAD-13_limb_root_screw.json"


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


new = {n: load(RAW / f"part_{n}.json") for n in ("FrontLimbHolder", "LimbCushion", "M3x8")}
old = {n: load(OLD / f"part_{n}.json") for n in ("FrontLimbHolder", "LimbCushion", "M3x6")}
T_after = load(RAW / "px2_transforms_Load_after.json")
session = load(RAW / "session_cad13.json")
snap2 = load(SNAP_IN)
pack_T = load(PACK / "transforms.json")["components"]
pack_M = load(PACK / "mass_properties.json")["components"]

checks = []


def check(name, ok, detail):
    checks.append({"name": name, "pass": bool(ok), "detail": detail})


def pose_sw(a):
    """SolidWorks ArrayData[:12] (m) -> (R row-vector 3x3, T mm)."""
    return np.array(a[:9]).reshape(3, 3), np.array(a[9:12]) * 1000.0


def to_B(a, p_part_mm):
    R, T = pose_sw(a)
    return np.array(p_part_mm) @ R + T


def r4(x):
    return [round(float(v), 4) for v in x]


# ---------------------------------------------------------------- part dimensions (before / after)
def dim(rec, key):
    if "dims_mm" in rec:
        return rec["dims_mm"][key]
    return rec["dims"][key + "@" + Path(rec["path"]).stem + ".Part"]["v"] * 1000.0


holder_hole_before = dim(old["FrontLimbHolder"], "D2@Sketch4")
holder_hole_after = dim(new["FrontLimbHolder"], "D2@Sketch4")
cush_hole_before = dim(old["LimbCushion"], "D4@Sketch1")
cush_hole_after = dim(new["LimbCushion"], "D4@Sketch1")
cush_thk = dim(new["LimbCushion"], "D1@Boss-Extrude1")
cb_dia_before = dim(old["LimbCushion"], "D1@Sketch2")
cb_depth_before = dim(old["LimbCushion"], "D1@Cut-Extrude1")
check("holder_hole_2.5_to_3.1", abs(holder_hole_before - 2.5) < 1e-9 and abs(holder_hole_after - 3.1) < 1e-9,
      f"D2@Sketch4@FrontLimbHolder {holder_hole_before} -> {holder_hole_after}")
check("cushion_hole_3.1_to_2.5", abs(cush_hole_before - 3.1) < 1e-9 and abs(cush_hole_after - 2.5) < 1e-9,
      f"D4@Sketch1@LimbCushion {cush_hole_before} -> {cush_hole_after}")
feats_after = [f[0] for f in new["LimbCushion"]["features"]]
check("cushion_counterbore_removed", "Cut-Extrude1" not in feats_after and "Sketch2" not in feats_after
      and abs(cb_dia_before - 6.0) < 1e-9 and abs(cb_depth_before - 4.0) < 1e-9,
      f"before: Cut-Extrude1 dia {cb_dia_before} x {cb_depth_before}; after features: {feats_after[-6:]}")
check("cushion_thickness_unchanged_7.5", abs(cush_thk - 7.5) < 1e-9, f"D1@Boss-Extrude1 {cush_thk}")

# holder thickness under the cushion step (faces z 0 and z 3 of the part, the M3 holes span z 0..3)
hz = [f for f in new["FrontLimbHolder"]["faces"] if f["type"] == "cyl" and abs(f["r_mm"] - holder_hole_after / 2) < 1e-6]
holder_thk_at_hole = round(max(f["box_mm"][5] for f in hz) - min(f["box_mm"][2] for f in hz), 6)
check("holder_3.0_thick_at_the_M3_holes", len(hz) == 2 and abs(holder_thk_at_hole - 3.0) < 1e-6,
      f"{len(hz)} holes dia {holder_hole_after}, z span {holder_thk_at_hole}")

# cushion limb-side flat (z 7.5) area, before / after
def flat_area(rec, z):
    return sum(f["area_mm2"] if "area_mm2" in f else f["area"] for f in rec["faces"]
               if f["type"] == "plane" and abs(f["box_mm" if "box_mm" in f else "box"][2] - z) < 1e-6
               and abs(f["box_mm" if "box_mm" in f else "box"][5] - z) < 1e-6)


flat_before = flat_area(old["LimbCushion"], 7.5)
flat_after = flat_area(new["LimbCushion"], 7.5)
check("cushion_flat_area_grows", flat_after > flat_before, f"{flat_before:.3f} -> {flat_after:.3f} mm2")

# screw part: head top z 0, head 3.0, shank to z -(3 + L)
L_new = dim(new["M3x8"], "D2@Sketch1")
head_h = dim(new["M3x8"], "D3@Sketch1")
check("screw_is_M3x8", abs(L_new - 8.0) < 1e-9 and abs(head_h - 3.0) < 1e-9
      and abs(dim(new["M3x8"], "D1@Sketch1") - 1.5) < 1e-9, f"shank {L_new}, head {head_h}")

# ---------------------------------------------------------------- per limb, screw in the limb-root frame
limbs = snap2["limb_root"]["limbs"]
per_limb = {}
rename = {f"M3x6-{i}": f"M3x8-{i}" for i in range(1, 5)}
for key, lb in limbs.items():
    comp_old = lb["components"]["screw"]
    comp = "A. Riser-1/" + rename[comp_old]
    fr = lb["limb_frame"]
    P0 = np.array(fr["clamp_point_B"])
    ax, nB, wB = (np.array(fr[k]) for k in ("axis_B", "n_B", "w_B"))

    def snw(pB):
        d = pB - P0
        return [float(d @ ax), float(d @ nB), float(d @ wB)]

    a = T_after[comp]
    head_top = snw(to_B(a, [0, 0, 0]))
    under = snw(to_B(a, [0, 0, -head_h]))
    tip = snw(to_B(a, [0, 0, -(head_h + L_new)]))
    sc_old = lb["screw"]
    fh = lb["front_holder"]
    pocket = fh["pocket_floor_n"][0]
    outer = fh["tapped_hole"]["through_n"][1]
    seated = lb["retainer"]["crown"]["apex_n"] + 5.0  # straight 5.0 limb on the crown apex
    per_limb[key] = {
        "screw_instance": comp,
        "replaces": "A. Riser-1/" + comp_old,
        "axis_s_w": r4([tip[0], tip[2]]),
        "head_top_n": round(head_top[1], 4),
        "head_underside_n": round(under[1], 4),
        "tip_n": round(tip[1], 4),
        "holder_outer_face_n": outer,
        "holder_pocket_floor_n": pocket,
        "thread_in_TPU_n": r4([pocket, tip[1]]),
        "thread_in_TPU_mm": round(pocket - tip[1], 4),
        "tip_to_straight_limb_face_mm": round(tip[1] - 2.5, 4),
        "tip_to_straight_limb_seated_on_crown_mm": round(tip[1] - seated, 4),
        "tip_below_cushion_flat_mm": round(tip[1] - 2.0, 4),
        "before": {"head_top_n": sc_old["head_top_n"], "head_underside_n": sc_old["head_underside_n"],
                   "shank_end_n": sc_old["shank_end_n"],
                   "head_top_to_straight_limb_face_mm": sc_old["head_top_to_straight_limb_face_mm"],
                   "head_top_to_straight_limb_seated_on_apex_mm": sc_old["head_top_to_straight_limb_seated_on_apex_mm"],
                   "head_top_to_drawn_limb_mm_min": sc_old["head_top_to_drawn_limb_mm_min"]},
    }
    d_axis = math.hypot(tip[0] - sc_old["axis_s_w"][0], tip[2] - sc_old["axis_s_w"][1])
    check(f"{key}_screw_on_the_old_axis", d_axis < 1e-3, f"axis offset {d_axis:.6f} mm")
    check(f"{key}_head_underside_on_holder_outer_face", abs(under[1] - outer) < 1e-3,
          f"underside n {under[1]:.4f}, holder outer face n {outer}")
    check(f"{key}_tip_in_TPU_not_past_cushion_flat", 2.0 < tip[1] < pocket, f"tip n {tip[1]:.4f}, cushion n 2.0..{pocket}")
    check(f"{key}_tip_clear_of_limb_seated_on_crown", tip[1] - seated > 0, f"{tip[1] - seated:.4f} mm")

# drawn-limb distances measured in SolidWorks (ClosestDistance, component bodies)
dl = session["closest_distance_screw_to_limb_mm"]
check("drawn_limb_clear_Load_and_Preload", min(dl["Load"].values()) > 0 and min(dl["Preload"].values()) > 0,
      f"Load min {min(dl['Load'].values())}, Preload min {min(dl['Preload'].values())}")

# ---------------------------------------------------------------- length choice
seated_n = limbs["lower_left"]["retainer"]["crown"]["apex_n"] + 5.0
pocket_n, outer_n = 9.5, 12.5
lengths = {}
for L in (4, 6, 8, 10, 12):
    t = outer_n - L
    lengths[f"M3x{L}"] = {"tip_n": t, "thread_in_TPU_mm": round(max(0.0, pocket_n - t), 3),
                          "tip_to_straight_limb_mm": round(t - 2.5, 3), "tip_to_limb_seated_on_crown_mm": round(t - seated_n, 3),
                          "fits": bool(t - seated_n > 0 and t < pocket_n)}
check("M3x8_is_the_longest_stock_length_that_clears", lengths["M3x8"]["fits"] and not lengths["M3x10"]["fits"],
      json.dumps({k: v["tip_to_limb_seated_on_crown_mm"] for k, v in lengths.items()}))

# ---------------------------------------------------------------- poses and masses for the export
def pack_pose(name, cfg):
    p = pack_T[name][cfg]
    return np.array(p["R_rowvec"]).reshape(3, 3), np.array(p["T_mm"])


transforms = {}
for i in range(1, 5):
    comp = f"A. Riser-1/M3x8-{i}"
    R_L, T_L = pose_sw(T_after[comp])
    holder = "A. Riser-1/FrontLimbHolder-1" if i in (1, 2) else "A. Riser-1/FrontLimbHolder-2"
    Rh_L, Th_L = pack_pose(holder, "Load")
    Rh_P, Th_P = pack_pose(holder, "Preload")
    M = Rh_L.T @ Rh_P
    R_P = R_L @ M
    T_P = (T_L - Th_L) @ M + Th_P
    transforms[comp] = {"replaces": f"A. Riser-1/M3x6-{i}", "group": "body", "kind": "part", "mesh": "meshes/M3x8__Default.stl",
                        "Load": {"R_rowvec": [round(v, 12) for v in R_L.ravel()], "T_mm": [round(float(v), 6) for v in T_L],
                                 "source": "read: PX2 Load after the edit"},
                        "Preload": {"R_rowvec": [round(float(v), 12) for v in R_P.ravel()], "T_mm": [round(float(v), 6) for v in T_P],
                                    "source": "derived: Load pose carried by the holder's Load->Preload motion (CAD-01 pack)"}}
for nm in ("FrontLimbHolder-1", "FrontLimbHolder-2", "LimbCushion-1", "LimbCushion-2", "LimbCushion-3", "LimbCushion-4"):
    comp = "A. Riser-1/" + nm
    R_L, T_L = pose_sw(T_after[comp])
    Rp, Tp = pack_pose(comp, "Load")
    dT = float(np.abs(T_L - Tp).max())
    check(f"{nm}_pose_unchanged_vs_CAD01", dT < 1e-3 and float(np.abs(R_L - Rp).max()) < 1e-6, f"max dT {dT:.6f} mm")
    transforms[comp] = {"pose": "unchanged: use data/cad_exports/2026-11-30_v1/transforms.json",
                        "mesh": f"meshes/{nm.split('-')[0]}__Default.stl"}

# landmark components unchanged -> CAD-01 residuals still hold
land = {}
for nm in ("A. Slider-1/NutV2-1", "A. Slider-1/TriggerLeft-1", "A. Arm-1/PlateArm-1", "A. Slider-1/Sear-1"):
    if nm in T_after and nm in pack_T:
        R_L, T_L = pose_sw(T_after[nm]); Rp, Tp = pack_pose(nm, "Load")
        land[nm] = round(float(np.abs(T_L - Tp).max()), 6)
check("landmark_parts_unmoved_so_CAD01_residuals_hold", len(land) == 4 and max(land.values()) < 1e-3, json.dumps(land))

masses = {}
dm = 0.0
for nm, cnt, oldkey in (("FrontLimbHolder", 2, "A. Riser-1/FrontLimbHolder-1"), ("LimbCushion", 4, "A. Riser-1/LimbCushion-1"),
                        ("M3x8", 4, "A. Riser-1/M3x6-1")):
    r = new[nm]
    o = pack_M[oldkey]
    masses[nm] = {"instances": cnt, "material": r["material"], "density_g_cm3": round(r["density_g_cm3"], 6),
                  "volume_mm3": round(r["volume_mm3"], 4), "mass_g": round(r["mass_g"], 6), "com_part_mm": r4(r["com_part_mm"]),
                  "before": {"part": Path(o.get("part_path", oldkey)).stem if "part_path" in o else oldkey.split("/")[-1].rsplit("-", 1)[0],
                             "volume_mm3": o["volume_mm3"], "mass_g": o["mass_g"]},
                  "delta_mass_g_per_instance": round(r["mass_g"] - o["mass_g"], 6)}
    dm += cnt * (r["mass_g"] - o["mass_g"])
asm_before = load(PACK / "mass_properties.json")["__assembly__"]["mass_g"]
masses["__assembly_delta__"] = {"delta_mass_g": round(dm, 4), "CAD01_assembly_mass_g": asm_before,
                                "after_g": round(asm_before + dm, 4),
                                "note": "CAD-01 total (2026-11-30) + this delta; later CAD passes (CAD-03 midarm, the stray retainer of CAD-09) not included"}
check("material_unchanged", masses["FrontLimbHolder"]["material"] == "6061-T6 (SS)" and masses["LimbCushion"]["material"] == "TPU 95A"
      and masses["M3x8"]["material"] == "Alloy Steel", "")

# session reads
ss = session
check("whats_wrong_only_the_known_MirrorA_Cam_warning",
      ss["px2_whats_wrong_after"] == [["MirrorA. Cam-3", 1, True]] and ss["mirrorA_cam_broken_mates"] == 6
      and ss["px2_mate_errors_after"] == [] and ss["ariser_whats_wrong_after"] == {"Load": [], "Preload": []},
      json.dumps({k: ss[k] for k in ("px2_whats_wrong_after", "px2_mate_errors_after", "ariser_whats_wrong_after")}))
check("only_the_screws_moved", sorted(ss["moved_vs_CAD09_read"]) == sorted(
      ["A. Riser-1/M3x8-%d" % i for i in range(1, 5)] + ["A. Arm-1/PlateMidarmV2_M-1", "A. Arm-1/PlateMidarmV2-2"]),
      "the two midarm plates are CAD-03's 0.5 mm centring (A. Arm saved before this task), not this edit")
check("interference_only_thread_in_pilot", all(v == "thread in the dia 2.5 pilot (intended)" for v in ss["interference"].values()),
      json.dumps(ss["interference"]))
check("backup_zip_testzip_clean", ss["backup"]["testzip"] is None and ss["backup"]["files"] > 100, json.dumps(ss["backup"]))

npass = sum(c["pass"] for c in checks)
lower = per_limb["lower_left"]
snapshot = {
    "what": "CAD-13: limb-root M3 screw moved to seat on metal. Head on FrontLimbHolder's outer face, clearance hole in the holder, "
            "thread formed in the TPU cushion's dia 2.5 pilot, counterbore removed; M3x6 -> M3x8 (4 instances)",
    "task": "CAD-13", "date": "2026-12-01",
    "provenance": {"geometry": "CAD (nominal, read from SolidWorks after the edit)", "distances": "derived from that geometry, method given",
                   "drawn_limb_distances": "SolidWorks ClosestDistance on the component bodies", "masses": "assumed (CAD volume x material density)",
                   "mechanisms (squeeze, back-out direction)": "assumed", "measured": "nothing"},
    "frame": "limb-root frame (s, n, w) of data/cad_snapshots/2026-12-01_asbuilt_2.json limb_root.limbs.*.limb_frame; "
             "+n = tension side, toward the cushion and holder. Frame B, mm",
    "design_intent": "Gabriel 2026-12-01 (ops/requests/done/gabriel-answers-2026-12-01.md): the screw head seats on metal and squeezes the TPU in place",
    "before": {"screw": "M3x6, head in the cushion's dia 6.0 x 4.0 counterbore on the limb side, head underside on 3.5 mm of TPU (n 6.0), "
                        "thread 2.5 mm in FrontLimbHolder's dia 2.5 tap-drill hole",
               "head_top_n": lower["before"]["head_top_n"],
               "head_top_to_straight_limb_face_mm": lower["before"]["head_top_to_straight_limb_face_mm"],
               "head_top_to_straight_limb_seated_on_crown_mm": lower["before"]["head_top_to_straight_limb_seated_on_apex_mm"],
               "head_top_to_drawn_limb_mm_min": lower["before"]["head_top_to_drawn_limb_mm_min"],
               "back_out_moves": "the head toward the limb (CAD-09: 1.0 / 0.3 turn to contact)",
               "cushion_limb_flat_mm2": round(flat_before, 3)},
    "after": {"screw": "M3x8 socket head, inserted from the holder's outer face",
              "head_seat": "underside on FrontLimbHolder's outer face (6061-T6) at n %.1f, annulus dia 3.1..5.5 = %.2f mm2" % (
                  lower["holder_outer_face_n"], math.pi / 4 * (5.5 ** 2 - 3.1 ** 2)),
              "head_n": [lower["holder_outer_face_n"], lower["head_top_n"]],
              "holder_hole": f"dia {holder_hole_after} clearance (was dia {holder_hole_before} tap drill), {holder_thk_at_hole} long",
              "cushion_hole": f"dia {cush_hole_after} pilot through the {cush_thk} cushion (was dia {cush_hole_before} + dia 6.0 x 4.0 counterbore)",
              "thread_in_TPU_n": lower["thread_in_TPU_n"], "thread_in_TPU_mm": lower["thread_in_TPU_mm"],
              "tip_n": lower["tip_n"],
              "tip_to_straight_limb_face_mm": lower["tip_to_straight_limb_face_mm"],
              "tip_to_straight_limb_seated_on_crown_mm": lower["tip_to_straight_limb_seated_on_crown_mm"],
              "tip_to_drawn_limb_mm": {"Load": min(dl["Load"].values()), "Preload": min(dl["Preload"].values())},
              "tip_under_open_pilot": "the pilot is through, so the tip faces an open dia 2.5 hole 2.5 mm below the cushion flat: no TPU is squeezed between tip and limb",
              "how_it_squeezes": "the holder hole is clearance, so tightening pulls the threaded TPU toward the holder until the head is tight on the metal face; "
                                 "the TPU between the thread and the pocket floor (n 9.5) carries the clamp (assumed mechanism, torque not set by the CAD)",
              "back_out_moves": "the head away from the holder face and the tip away from the limb",
              "cushion_limb_flat_mm2": round(flat_after, 3)},
    "length_choice": {"rule": "tip clear of a straight 5.0 limb seated on the crown apex (tension face n %.2f), tip inside the TPU (n > 2.0)" % seated_n,
                      "candidates": lengths, "chosen": "M3x8", "why": "longest stock length (Fasteners/M3) that clears; most thread in the TPU (5.0 mm, 10 pitches at 0.5 assumed)"},
    "per_limb": per_limb,
    "masses": masses,
    "checks": f"{npass}/{len(checks)} pass (data/cad_exports/2026-12-01_CAD-13/checks.json)",
}
SNAP_OUT.write_text(json.dumps(snapshot, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
(EX / "transforms.json").write_text(json.dumps({"convention": "p_B = p_part @ R + T (row vectors), mm; same as the CAD-01 pack",
                                                "provenance": {"Load": "CAD", "Preload": "derived"},
                                                "components": transforms}, indent=1) + "\n", encoding="utf-8")
(EX / "mass_properties.json").write_text(json.dumps({"provenance": {"mass_com": "assumed (CAD volume x density)"},
                                                     "parts": masses}, indent=1) + "\n", encoding="utf-8")
(EX / "checks.json").write_text(json.dumps(checks, indent=1) + "\n", encoding="utf-8")
for c in checks:
    if not c["pass"]:
        print("FAIL", c["name"], c["detail"])
print(f"{npass}/{len(checks)} checks pass")
