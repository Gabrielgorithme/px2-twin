"""CAD-14: PlateSliderV3 and PlateSliderV3_M material 6061-T6 -> 7075-T6 (request CAD-1796125316, STR-12).

Builds data/cad_snapshots/2026-12-02_CAD-14_carriage_plate_material.json from the raw SolidWorks reads in
data/cad_exports/2026-12-02_CAD-14_raw/ (made by the calls listed in sw_reads_cad14.py) and the CAD-01 pack.
Frame B, mm, g. Masses, centres of mass and inertias are `assumed` (CAD volume x SolidWorks database density).

    python data/cad_exports/tools/build_cad14.py          # writes the snapshot, prints the checks
    python data/cad_exports/tools/build_cad14.py --check  # rebuilds in memory, compares with the committed file
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data/cad_exports/2026-12-02_CAD-14_raw"
PACK = ROOT / "data/cad_exports/2026-11-30_v1"
OUT = ROOT / "data/cad_snapshots/2026-12-02_CAD-14_carriage_plate_material.json"

PARTS = {"A. Slider-1/PlateSliderV3-4": "PlateSliderV3", "A. Slider-1/PlateSliderV3_M-2": "PlateSliderV3_M"}
SPACER = "A. Slider-1/SliderSpacer-1"
LANDMARKS = {"nut pivot": "A. Slider-1/NutV2-1", "trigger pivot": "A. Slider-1/TriggerLeft-1",
             "lever pivot": "A. Arm-1/PlateArm-1"}
MAT_BEFORE, MAT_AFTER = "6061-T6 (SS)", "7075-T6, Plate (SS)"
SLDMAT = r"C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\lang\english\sldmaterials\solidworks materials.sldmat"


def load(name):
    return json.loads((RAW / name).read_text(encoding="utf-8"))


def matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def transpose(a):
    return [list(r) for r in zip(*a)]


def to_B(T12, com_m, moi9):
    """Part-frame COM (m) and inertia about the COM in part axes (kg m^2) -> frame B (mm, g mm^2).

    Load world = B (CAD-01 manifest, landmark residuals 0.0033 mm). SolidWorks row-vector convention:
    p_world = p_part . R + T, so I_world = R^T I_part R. GetMomentOfInertia(0) gives the off-diagonals as
    +integral(x y) dm (CAD-01 build_cad01.py, inertia_sign); they are flipped here to the tensor convention
    (off-diagonal = -integral(x y) dm) that the CAD-01 pack uses.
    """
    R = [T12[0:3], T12[3:6], T12[6:9]]
    t = T12[9:12]
    com = [sum(com_m[k] * R[k][j] for k in range(3)) + t[j] for j in range(3)]
    I = [[moi9[3 * i + j] * (1.0 if i == j else -1.0) for j in range(3)] for i in range(3)]
    Iw = matmul(matmul(transpose(R), I), R)
    return [round(c * 1000.0, 5) for c in com], [[float(f"{v * 1e9:.6g}") for v in row] for row in Iw]


def build():
    before, after = load("before.json"), load("after.json")
    pos_b, pos_a = load("pos_before.json"), load("pos_after.json")
    mates_b, mates_a = load("mates_before.json"), load("mates_after.json")
    pack_mass = json.loads((PACK / "mass_properties.json").read_text(encoding="utf-8"))
    pack_tr = json.loads((PACK / "transforms.json").read_text(encoding="utf-8"))
    pack_man = json.loads((PACK / "manifest.json").read_text(encoding="utf-8"))
    by_path = {Path(k).stem: v for k, v in before["parts"].items()}

    parts, checks = {}, {}
    for inst, stem in PARTS.items():
        b, a = by_path[stem], after[inst]
        pk = pack_mass["components"][inst]
        com_B, I_B = to_B(pos_a[inst], a["com_m"], a["moi_kgm2"])
        parts[inst] = {
            "file": f"Components\\{stem}.SLDPRT",
            "configuration": "Default (the only one; PX2 Load and Preload both reference it)",
            "material_before": {"name": b["materials"]["Default"][0], "database": b["materials"]["Default"][1],
                                "density_kg_m3": b["density"]},
            "material_after": {"name": a["mat"][0], "database": a["mat"][1], "density_kg_m3": round(a["dens"], 4),
                               "sldmat": SLDMAT},
            "volume_mm3_before": round(b["vol_m3"] * 1e9, 4),
            "volume_mm3_after": round(a["vol_m3"] * 1e9, 4),
            "mass_g_before": round(b["mass_kg"] * 1000.0, 6),
            "mass_g_after": round(a["mass_kg"] * 1000.0, 6),
            "mass_change_g": round((a["mass_kg"] - b["mass_kg"]) * 1000.0, 6),
            "com_B_mm_Load": com_B,
            "inertia_com_B_gmm2_Load": I_B,
            "provenance": "material: CAD assignment (SUP decision 2026-12-01 13:18, not a measured alloy); "
                          "volume: CAD; mass, COM, inertia: assumed (CAD volume x database density)",
        }
        checks[f"{stem}_material_before_is_6061"] = b["materials"]["Default"][0] == MAT_BEFORE
        checks[f"{stem}_material_after_is_7075_T6_plate"] = a["mat"][0] == MAT_AFTER
        checks[f"{stem}_single_configuration"] = b["cfgs"] == ["Default"]
        checks[f"{stem}_volume_unchanged_1e-6mm3"] = abs(a["vol_m3"] - b["vol_m3"]) * 1e9 < 1e-6
        checks[f"{stem}_volume_equals_CAD01_pack_1e-3mm3"] = abs(a["vol_m3"] * 1e9 - pk["volume_mm3"]) < 1e-3
        checks[f"{stem}_mass_before_equals_CAD01_pack_1e-5g"] = abs(b["mass_kg"] * 1000 - pk["mass_g"]) < 1e-5
        checks[f"{stem}_mass_ratio_is_density_ratio"] = abs(a["mass_kg"] / b["mass_kg"] - a["dens"] / b["density"]) < 1e-9
        checks[f"{stem}_com_B_equals_CAD01_pack_1e-4mm"] = max(abs(x - y) for x, y in zip(com_B, pk["com_B_mm"])) < 1e-4
        ratio = a["dens"] / b["density"]
        Ipk = pk["inertia_com_B_gmm2"]
        checks[f"{stem}_inertia_B_equals_CAD01_pack_x_density_ratio_1e-3"] = all(
            abs(I_B[i][j] - Ipk[i][j] * ratio) <= 1e-3 * max(1.0, abs(Ipk[i][j] * ratio)) for i in range(3) for j in range(3))
        tr = pack_tr["components"][inst]["Load"]
        checks[f"{stem}_pose_equals_CAD01_pack_1e-4mm"] = (
            max(abs(x - y) for x, y in zip(pos_a[inst][:9], tr["R_rowvec"])) < 1e-9
            and max(abs(x * 1000 - y) for x, y in zip(pos_a[inst][9:12], tr["T_mm"])) < 1e-4)

    d_parts = sum(p["mass_change_g"] for p in parts.values())
    d_asm = (after["asm_mass_kg"] - before["asm_mass_kg"]) * 1000.0
    spacer = after[SPACER]
    spk = pack_mass["components"][SPACER]

    max_dT = max(max(abs(x - y) for x, y in zip(v[:12], pos_a[k][:12])) for k, v in pos_b.items())
    lm = {}
    for name, comp in LANDMARKS.items():
        tr = pack_tr["components"][comp]["Load"]
        same = (max(abs(x - y) for x, y in zip(pos_a[comp][:9], tr["R_rowvec"])) < 1e-9
                and max(abs(x * 1000 - y) for x, y in zip(pos_a[comp][9:12], tr["T_mm"])) < 1e-4)
        rec = pack_man["frames"]["landmarks"][name]
        lm[name] = {"component": comp, "pose_equals_CAD01_pack": same, "expected_B_xz": rec["expected_B_xz"],
                    "cad_axis_B_xz_Load": rec["cad_axis_B_xz_Load"], "residual_Load_mm": rec["residual_Load_mm"]}
        checks[f"landmark_{name.replace(' ', '_')}_pose_unchanged_since_CAD01"] = same

    def errs(m):
        return sorted((t, n, c) for t, v in m.items() for (_, n, _, c) in v["err"])

    eb, ea = errs(mates_b), errs(mates_a["mates"])
    checks["mates_same_count_per_assembly"] = {k: v["n"] for k, v in mates_b.items()} == {k: v["n"] for k, v in mates_a["mates"].items()}
    checks["mate_errors_unchanged"] = eb == ea
    checks["mate_errors_only_the_6_known_MirrorA_Cam_ones"] = len(ea) == 6 and all(t == "MirrorA. Cam" and c == 48 for t, _, c in ea)
    checks["no_feature_error_in_the_plates_or_SliderSpacer"] = all(not v for v in mates_a["feature_errors"].values())
    checks["whats_wrong_only_the_known_MirrorA_Cam_3_warning"] = all(
        w["fonction"] == "MirrorA. Cam-3" and w["avertissement"] for w in after["whats_wrong"])
    checks["no_component_moved_1e-9m"] = max_dT < 1e-9 and set(pos_a) == set(pos_b)
    checks["sum_of_part_changes_equals_assembly_change_1e-6g"] = abs(d_parts - d_asm) < 1e-6
    checks["SliderSpacer_derived_part_still_6061_and_unchanged"] = (
        spacer["mat"][0] == MAT_BEFORE and abs(spacer["mass_kg"] * 1000 - spk["mass_g"]) < 1e-5)

    snap = {
        "task": "CAD-14",
        "date": "2026-12-02",
        "what": "Material of both carriage hook plates, PlateSliderV3 (A. Slider-1/PlateSliderV3-4, +y) and PlateSliderV3_M "
                "(A. Slider-1/PlateSliderV3_M-2, -y, derived mirror part with its own material), changed from 6061-T6 to 7075-T6. "
                "No geometry change.",
        "why": "Request CAD-1796125316 (STR-12): the rear-stop side load on the hook notch gives 225-450 MPa (E 35) and "
               "257-515 MPa (E 40) in a hand bracket (simulated loads, assumed plate model) against 6061-T6 yield 240 min. "
               "SUP decision 2026-12-01 13:18: 7075-T6 now; STR-16 checks it with a plate FE.",
        "frame": "B, mm, g. Load world = B (CAD-01 manifest); poses here are the saved Load pose (stowed).",
        "source": {"assembly": "OneDrive\\PX2\\Assemblies\\PX2.SLDASM, configuration Load",
                   "reads": "data/cad_exports/2026-12-02_CAD-14_raw/ (SolidWorks 2025 33.5.0 API, MSI); calls in "
                            "data/cad_exports/tools/sw_reads_cad14.py",
                   "backup_before_edit": "OneDrive\\PX2\\_backups\\PX2_backup_2026-12-02_CAD-14_SW.zip: 157 files, testzip None, "
                                         "sha256 30c76c9a297d13ef959e0d5964a0457b517e0a32c2c7e487085107a6f2e56bcc"},
        "material_card_after": {"name": MAT_AFTER, "database": "SOLIDWORKS Materials", "EX_MPa": 72000.0, "NUXY": 0.33,
                                "DENS_kg_m3": 2810.0, "SIGYLD_MPa": 505.0, "SIGXT_MPa": 570.0,
                                "provenance": "assumed: SolidWorks library card (typical values), not a measured alloy and not a "
                                              "design minimum (STR-12 uses about 455 min, ASTM B209)"},
        "material_card_before": {"name": MAT_BEFORE, "EX_MPa": 69000.0, "DENS_kg_m3": 2700.0, "SIGYLD_MPa": 275.0,
                                 "SIGXT_MPa": 310.0, "provenance": "assumed: SolidWorks library card"},
        "parts": parts,
        "assembly": {
            "mass_change_g": round(d_parts, 6),
            "physical_mass_note": "the physical (BOM) total changes by the same amount: both plates are physical, shown parts",
            "solidworks_mass_g_before": round(before["asm_mass_kg"] * 1000, 4),
            "solidworks_mass_g_after": round(after["asm_mass_kg"] * 1000, 4),
            "solidworks_mass_definition": "IMassProperty of PX2 in Load as SolidWorks returns it through the API, hidden "
                                          "components included (HandleStock etc.); not the bow's physical mass. Use the change.",
            "carriage_group_change_g": round(d_parts, 6),
        },
        "unchanged": {
            SPACER: {"material": spacer["mat"][0], "mass_g": round(spacer["mass_kg"] * 1000, 6),
                     "why": "derived from PlateSliderV3 (in-context Stock feature PlateSliderV3_M1, base body deleted); "
                            "it keeps its own 6061-T6 assignment. Not part of the request; geometry not touched."},
        },
        "positions": {"max_abs_transform_change_any_component": max_dT, "components_compared": len(pos_b),
                      "note": "pre-edit vs post-save-and-reopen, Load, all 211 components (R entries and T in m)"},
        "frame_check": {"landmarks": lm, "note": "the three landmark components have exactly the CAD-01 Load pose, so the "
                                                  "CAD-01 residuals (0.0033 mm, rounding of the landmark constants) stand"},
        "mates": {"before": {k: v["n"] for k, v in mates_b.items()}, "errors_after": ea},
        "checks": checks,
    }
    return snap


def main():
    snap = build()
    text = json.dumps(snap, indent=1, ensure_ascii=False) + "\n"
    n_ok = sum(bool(v) for v in snap["checks"].values())
    for k, v in snap["checks"].items():
        if not v:
            print("FAIL", k)
    print(f"{n_ok}/{len(snap['checks'])} checks pass")
    if "--check" in sys.argv:
        same = OUT.read_text(encoding="utf-8") == text
        print("rebuild identical to the committed snapshot:", same)
        return 0 if same and n_ok == len(snap["checks"]) else 1
    OUT.write_bytes(text.encode("utf-8"))
    print("wrote", OUT.relative_to(ROOT))
    return 0 if n_ok == len(snap["checks"]) else 1


if __name__ == "__main__":
    sys.exit(main())
