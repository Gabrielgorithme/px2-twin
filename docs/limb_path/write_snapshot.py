"""LIMB-PATH: writes data/cad_snapshots/2026-12-17_LIMB-PATH.json, the record of this task's CAD edits.

Values are the measured CAD numbers of docs/cad/LIMB-PATH.md (sessions 2-3, SolidWorks API) and the simulated poses
of data/limb_path/str_repose_poses.json. Optional: STEP exports listed in scratch/limb_path_step.json (session 3).
"""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKUP = Path("C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-17_LIMB-PATH_run2_round3.zip")
SAVED = ["Components/25mm Limb.SLDPRT", "Components/25mm Limb Preload.SLDPRT", "Assemblies/A. Riser.SLDASM",
         "Assemblies/PX2.SLDASM", "Assemblies/MirrorA. Cam.SLDASM"] + [
    f"Components/Strings/{c}{p}_ext.SLDPRT" for c in ("Load", "Preload") for p in ("PrimaryString", "CableP", "CableM")]


def main():
    z = zipfile.ZipFile(BACKUP)
    names = set(z.namelist())
    fit = json.loads((ROOT / "data/limb_path/sketch1_fit.json").read_text(encoding="utf-8"))
    snap = {
        "task": "LIMB-PATH",
        "date": "2026-12-17",
        "label": "measured from CAD (SolidWorks API, sessions 2-3) after the edits; target shapes and poses simulated "
                 "(STR-REPOSE crown f_R300e + TPU pad, E37, data/limb_path/str_repose_poses.json)",
        "backup": {"zip": str(BACKUP).replace("\\", "/"), "entries": len(names),
                   "sha256": hashlib.sha256(BACKUP.read_bytes()).hexdigest(), "testzip": z.testzip() or "OK",
                   "holds": [n for n in SAVED if n in names], "missing": [n for n in SAVED if n not in names]},
        "frames": {"B": "x forward, y lateral, z up, mm (PX2 assembly frame)",
                   "limb part": "Sketch1 on the Right Plane (XZ of the part), Line1 (0,0)-(0,300) construction"},
        "limb_parts": {
            "25mm Limb.SLDPRT (Load)": {"path_length_mm": 287.0, "segments": "1 line + 13 tangent arcs + 1 line",
                                        "tightest_R_mm": 342.89, "max_dist_to_sim_mm": 0.015,
                                        "volume_mm3": 41446.5, "first_line_angle_deg": 1.751, "butt_offset_mm": 0.480},
            "25mm Limb Preload.SLDPRT": {"path_length_mm": 287.0, "segments": "1 line + 13 tangent arcs + 1 line",
                                         "tightest_R_mm": 1540.8, "max_dist_to_sim_mm": 0.015,
                                         "volume_mm3": 41446.7, "first_line_angle_deg": 0.682, "butt_offset_mm": 0.183},
            "fit_file": "data/limb_path/sketch1_fit.json",
            "fit_keys": sorted(fit.keys()) if isinstance(fit, dict) else None,
        },
        "cam_axles_B_mm": {
            "Load_left": {"cad": [-65.3115, 85.7683], "sim": [-65.305, 85.833], "off_mm": 0.065},
            "Preload_left": {"cad": [-71.1482, 127.9893], "sim": [-71.1475, 128.000], "off_mm": 0.011},
        },
        "cam_angle_mates_deg": {"Angle1": 42.751, "AngleRightCam": 317.249, "AnglePreloadCam": 124.7881,
                                "AnglePreloadRightCam": 235.2119, "MirrorLeftCam-1 in MirrorA. Cam": 82.709},
        "interference_mm3": {
            "Load": {"limb_vs_LimbCushion": [93.5, "s 5.2-18.1, depth 1.08 mm (sim 1.11)"],
                     "limb_vs_TopCylLimbRetainer": [0.68, "s 21.4-26.7, mean depth 0.005 mm (sim contact s 22.0)"],
                     "limb_vs_RearLimbHolder_butt_corner": [0.37, "about 0.076 mm"],
                     "limb_vs_RearLimbHolder_flat_front_edge": [0.30, "s -44.4..-40.0 (sim rocking contact s -41.6)"],
                     "limb_vs_LimbClamp": [0.85, "s 206-222 (sim grips the last 20 mm of a 30 mm clamp)"]},
            "Preload": {"limb_vs_LimbCushion": [75.8, "s 5.6-18.2, depth 0.876 mm (sim 0.874)"],
                        "limb_vs_TopCylLimbRetainer": [0.023, "s 15.2-15.6, 0.002 mm (sim contact s 15.4)"]},
        },
        "string_lengths_mm": {"Load primary half": 229.901, "Preload primary half": 230.058,
                              "Preload cable knob to fixed point": 156.997, "Load cable": 156.977},
        "rebuild": {"errors": 0, "whats_wrong": "empty (PX2 and A. Riser, both configurations)"},
        "saved_files": SAVED,
    }
    step = ROOT / "scratch/limb_path_step.json"
    if step.exists():
        snap["step_exports"] = json.loads(step.read_text(encoding="utf-8"))
    out = ROOT / "data/cad_snapshots/2026-12-17_LIMB-PATH.json"
    out.write_text(json.dumps(snap, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(out, snap["backup"]["testzip"], snap["backup"]["missing"])


if __name__ == "__main__":
    main()
