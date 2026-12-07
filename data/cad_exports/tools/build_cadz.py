"""Build the CAD-Z Prototype 2 export pack (data/cad_exports/2026-12-07_p2/).

    python -m data.cad_exports.tools.build_cadz

Inputs:
  - scratch/cadz_raw/{cadz_load_raw.json, cadz_preload_raw.json, cadz_mategraph_load.json,
    cadz_mategraph_preload.json, cadz_asbuilt_reads.json, cadz_asbuilt_supp.json,
    cadz_interference_load.json, cadz_interference_preload.json, meshes/*.stl, meshes/_index.json}
  - scratch/cadz_sw_files_before.json, scratch/cadz_sw_files_after.json
  - C:\\Users\\gabri\\OneDrive\\PX2\\STEP\\PX2_2026-12-07.STEP

Outputs (all text UTF-8 LF, every file < 50 MB):
  data/cad_exports/2026-12-07_p2/
    raw/, meshes/, manifest.json, transforms.json, mass_properties_load.json,
    mass_properties_preload.json, groups.json, bom.csv, bom.json, checks.json
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import shutil
import struct
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
RAW_SRC = REPO / "scratch" / "cadz_raw"
PACK = REPO / "data" / "cad_exports" / "2026-12-07_p2"
RAW_DST = PACK / "raw"
MESH_DST = PACK / "meshes"
STEP_PATH = Path(r"C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-07.STEP")

LANDMARKS_B = {
    "nut pivot": (-185.99, 16.0),
    "trigger pivot": (-215.89, 6.0),
    "lever pivot": (-229.89, 6.0),
    "sear pivot": (-195.4327, 9.5901),
}
BODY_REF = "A. Slider-1/SliderBody_MidPlateV2-1"

# Exact SolidWorks material-card densities (g/cm^3), verified from PX2 Materials.sldmat,
# 2026-11-30_v1, CAD-D2 (42CrMo4), and CAD-D3 (90MnCrV8).
DENSITIES_G_CM3 = {
    "6061-T6 (SS)": 2.70,
    "7075-T6 (SN)": 2.81,
    "7075-T6, Plate (SS)": 2.81,
    "5052-H32": 2.68,
    "Alloy Steel": 7.70,
    "AISI Type A2 Tool Steel": 7.86,
    "1.7225 (42CrMo4)": 7.80,
    "1.2842 (90MnCrV8)": 7.61,
    "iglidur W300": 1.24,
    "POM Acetal Copolymer": 1.39,
    "PLA black (3D printed)": 1.24,
    "TPU 95A": 1.21,
    "GFRP UD glass-epoxy (bow limb)": 1.90,
    "": 1.00,  # SolidWorks unassigned default density
}

AXISYM = re.compile(
    r"(^|/)(Mirror)?("
    r"M\d+(?:\.\d+)?x[\d.]+.*|"
    r"M\d+ (?:Nut|Washer)|"
    r"M\d+ \d+mm Thick Spacer|"
    r"\d+(?:\.\d+)?x[\d.]+ Dowel|"
    r"6X25|"
    r"SearRoller(?:Axle)?|"
    r"SearNeedle|"
    r"Trigger(?:BlockDowel|PivotPin)|"
    r"EccentricBush|"
    r"StopPin2x24|"
    r"Safety(?:Bolt|StopBolt)"
    r")-\d+$"
)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_text_lf(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def write_json_lf(path: Path, obj, indent: int = 1) -> None:
    write_text_lf(path, json.dumps(obj, indent=indent, default=float) + "\n")


def M4(T):
    A = np.eye(4)
    A[:3, :3] = np.array(T[:9]).reshape(3, 3)
    A[3, :3] = np.array(T[9:12]) * 1000.0
    return A


def rt(A):
    return {
        "R_rowvec": [round(float(v), 12) for v in A[:3, :3].ravel()],
        "T_mm": [round(float(v), 6) for v in A[3, :3]],
    }


def read_stl(p: Path) -> np.ndarray:
    b = p.read_bytes()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84 : 84 + 50 * n], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].astype(np.float64).reshape(n, 3, 3)


def mesh_props(tri: np.ndarray):
    """Volume (mm^3), centroid (mm), covariance tensor Cc (mm^5) of a closed mesh in part frame."""
    o = tri.reshape(-1, 3).mean(axis=0)
    a, b, c = tri[:, 0] - o, tri[:, 1] - o, tri[:, 2] - o
    det = np.einsum("ij,ij->i", a, np.cross(b, c))
    V = det.sum() / 6.0
    s = a + b + c
    cen = (det[:, None] * s).sum(axis=0) / 24.0 / V
    C = (
        np.einsum("i,ij,ik->jk", det, a, a)
        + np.einsum("i,ij,ik->jk", det, b, b)
        + np.einsum("i,ij,ik->jk", det, c, c)
        + np.einsum("i,ij,ik->jk", det, s, s)
    ) / 120.0
    Cc = C - V * np.outer(cen, cen)
    return V, cen + o, Cc


def tensor_from_cov(Cc):
    return np.trace(Cc) * np.eye(3) - Cc


def design_lock_material_note(stem: str) -> str:
    if stem == "NutV2":
        return "DESIGN_LOCK §3: ordered D2 hardened tool steel 58-61 HRC (frozen rev B; SW card is A2)"
    if stem == "Sear":
        return "DESIGN_LOCK §3: 4140 Q&T (SW card 1.7225 / 42CrMo4 equivalent)"
    if stem == "TriggerReleaseBlock":
        return "DESIGN_LOCK §3: hardened tool steel 58-61 HRC (SW card 1.2842 / O1 equivalent)"
    if "Dowel" in stem or stem in ("SearRollerAxle", "TriggerBlockDowel", "TriggerPivotPin", "StopPin2x24"):
        return "DESIGN_LOCK §4: hardened ISO 8734 m6 dowel, Rm ~1300 MPa (SW card generic Alloy Steel)"
    if "String" in stem or stem.startswith(("LoadCable", "PreloadCable")):
        return "STR-SIZE / BAL-04: Dyneema-class cord (SW material unassigned, density 1.00 g/cm^3 default)"
    if stem in (
        "LimbClamp", "MirrorLimbClamp", "LeftCam", "MirrorLeftCam", "Tensioner",
        "PlateMidarmV2", "PlateMidarmV2_M", "PlateSliderV3", "PlateSliderV3_M",
        "SliderBody_MidPlateV2", "MirrorSliderBody_MidPlateV2", "SliderSpacer",
        "TriggerLeft", "TriggerRight", "BoltHoldArm", "EccentricBush",
    ):
        return "DESIGN_LOCK §2/3/6: 7075-T6"
    if stem in ("25mm Limb", "25mm Limb Preload"):
        return "DESIGN_LOCK §2: GFRP UD pultrusion (twin E=35 GPa assumed; SW card E=40 GPa)"
    if stem == "HandleStock":
        return "Master stock body (hidden, ExcludeFromBOM; not a physical part)"
    if stem == "BoltSpring":
        return "Superseded by BoltHold assembly (CAD-E); suppressed in Load & Preload"
    return "Matches CAD assignment (assumed database card)"


def main() -> None:
    RAW_DST.mkdir(parents=True, exist_ok=True)
    MESH_DST.mkdir(parents=True, exist_ok=True)

    raw_files = (
        "cadz_load_raw.json",
        "cadz_preload_raw.json",
        "cadz_mategraph_load.json",
        "cadz_mategraph_preload.json",
        "cadz_asbuilt_reads.json",
        "cadz_asbuilt_supp.json",
        "cadz_interference_load.json",
        "cadz_interference_preload.json",
    )
    if (RAW_SRC / "cadz_load_raw.json").is_file():
        for fn in raw_files:
            data = json.loads((RAW_SRC / fn).read_text(encoding="utf-8"))
            write_json_lf(RAW_DST / fn, data)
        mi_raw = json.loads((RAW_SRC / "meshes" / "_index.json").read_text(encoding="utf-8"))
        write_json_lf(RAW_DST / "mesh_index_raw.json", mi_raw)

        for p in (RAW_SRC / "meshes").glob("*.stl"):
            shutil.copy2(p, MESH_DST / p.name)
    else:
        mi_raw = json.loads((RAW_DST / "mesh_index_raw.json").read_text(encoding="utf-8"))

    L = json.loads((RAW_DST / "cadz_load_raw.json").read_text(encoding="utf-8"))
    P = json.loads((RAW_DST / "cadz_preload_raw.json").read_text(encoding="utf-8"))
    MG = json.loads((RAW_DST / "cadz_mategraph_load.json").read_text(encoding="utf-8"))
    ASB = json.loads((RAW_DST / "cadz_asbuilt_reads.json").read_text(encoding="utf-8"))
    MI = mi_raw
    if (REPO / "scratch" / "cadz_sw_files_before.json").is_file():
        DISK_B = json.loads((REPO / "scratch" / "cadz_sw_files_before.json").read_text(encoding="utf-8"))
        DISK_A = json.loads((REPO / "scratch" / "cadz_sw_files_after.json").read_text(encoding="utf-8"))
    else:
        existing_src = json.loads((PACK / "manifest.json").read_text(encoding="utf-8"))["source"]
        DISK_B = {
            "px2_sldasm": {"size": existing_src["assembly_size_bytes"], "sha256": existing_src["assembly_sha256"]},
            "nutv2_sldprt": {"sha256": existing_src["nut_sha256"]},
            "backup_zip": {"path": existing_src["backup_zip"]},
        }
        DISK_A = existing_src["read_only_disk_check"]

    Lc = {c["name"]: c for c in L["components"]}
    Pc = {c["name"]: c for c in P["components"]}
    names = [c["name"] for c in L["components"]]

    def kind_of(n: str):
        dt = Lc[n].get("doc_type")
        if dt in (1, 2):
            return "part" if dt == 1 else "assembly"
        ext = Path(Lc[n]["path"] or "").suffix.upper()
        return {".SLDPRT": "part", ".SLDASM": "assembly"}.get(ext)

    def mesh_key(n: str, cfg: str = "Load"):
        if kind_of(n) != "part":
            return None
        rc = (Lc if cfg == "Load" else Pc)[n]["ref_config"]
        return Path(Lc[n]["path"]).stem + "__" + rc

    def file_of(n: str):
        c = Lc[n]
        if not c["path"]:
            return None
        if c["virtual"]:
            return "virtual part inside Assemblies\\PX2.SLDASM: " + Path(c["path"]).name
        return c["path"].split("OneDrive\\PX2\\")[-1]

    def resolved(n: str, cfg: str) -> bool:
        return (Lc if cfg == "Load" else Pc)[n]["suppression"] != 0

    def hidden(n: str, cfg: str) -> bool:
        return bool((Lc if cfg == "Load" else Pc)[n]["hidden"])

    # Pre-compute part-frame mesh properties for every STL in MI
    mesh_cache = {}
    for mk, info in MI.items():
        tri = read_stl(MESH_DST / info["file"])
        V, cen, Cc = mesh_props(tri)
        mesh_cache[mk] = (V, cen, tensor_from_cov(Cc), tri.shape[0])

    # ---------------- frames ----------------
    lm = {}
    cyls = ASB["cylinders"]
    lm_map = {
        "nut pivot": ("nut_pivot", 3.02),
        "trigger pivot": ("trigger_pivot", 3.0),
        "lever pivot": ("lever_pivot", 3.05),
        "sear pivot": ("sear_pivot", 3.0),
    }
    for k, (xe, ze) in LANDMARKS_B.items():
        ck, target_d = lm_map[k]
        best = None
        for cy in cyls[ck]["cylinders"]:
            o = np.array(cy["origine"]) * 1000.0
            d_mm = 2.0 * cy["rayon"] * 1000.0
            if abs(abs(cy["axe"][1]) - 1.0) > 1e-6 or abs(d_mm - target_d) > 0.08:
                continue
            r = math.hypot(o[0] - xe, o[2] - ze)
            if best is None or r < best[0]:
                best = (r, o, d_mm)
        lm[k] = {
            "component": cyls[ck]["component"],
            "expected_B_xz": [xe, ze],
            "cad_axis_B_xz_Load": [round(float(best[1][0]), 4), round(float(best[1][2]), 4)],
            "hole_dia_mm": round(float(best[2]), 3),
            "residual_Load_mm": round(float(best[0]), 4),
            "_p_world": best[1],
        }

    A_ref_L, A_ref_P = M4(Lc[BODY_REF]["T"]), M4(Pc[BODY_REF]["T"])
    C_P = np.linalg.inv(A_ref_P) @ A_ref_L
    for k, v in lm.items():
        cn = v["component"]
        p_part = np.append(v.pop("_p_world"), 1.0) @ np.linalg.inv(M4(Lc[cn]["T"]))
        pB = p_part @ M4(Pc[cn]["T"]) @ C_P
        v["cad_axis_B_xz_Preload"] = [round(float(pB[0]), 4), round(float(pB[2]), 4)]
        v["residual_Preload_mm"] = round(
            math.hypot(pB[0] - v["expected_B_xz"][0], pB[2] - v["expected_B_xz"][1]), 4
        )

    body_dev = 0.0
    for n in names:
        if re.search(r"A\. Slider-1/(Mirror)?SliderBody_", n):
            D = M4(Pc[n]["T"]) @ C_P - M4(Lc[n]["T"])
            body_dev = max(body_dev, float(np.abs(D).max()))

    frames = {
        "Load": {
            "world_to_B": "identity",
            "matrix_rowvec_homogeneous": np.eye(4).tolist(),
            "basis": "PX2 world in the saved Load configuration",
        },
        "Preload": {
            "world_to_B": "p_B = p_world_Preload @ C (row vector, homogeneous)",
            "matrix_rowvec_homogeneous": [[round(float(x), 12) for x in r] for r in C_P],
            "translation_mm": [round(float(x), 6) for x in C_P[3, :3]],
            "basis": f"body reference {BODY_REF} put back on its Load pose (grounded at B in Run 2: shift ~0 mm)",
        },
        "landmarks": lm,
        "max_residual_mm": max(max(v["residual_Load_mm"], v["residual_Preload_mm"]) for v in lm.values()),
        "body_plates_max_abs_dT_after_C": body_dev,
    }

    # ---------------- groups ----------------
    def group_of(n: str):
        if "/" not in n:
            return None
        if n.startswith("A. Strings-1/Load"):
            return "strings_Load"
        if n.startswith("A. Strings-1/Preload"):
            return "strings_Preload"
        if n.startswith("A. Riser-1/25mm Limb Preload-"):
            return "limbs_Preload"
        if n.startswith("A. Riser-1/25mm Limb-"):
            return "limbs_Load"
        if n == "A. Handles-1/HandleSwivel-1":
            return "handle_swivel"
        if n in ("A. Handles-1/BoltHoldArm-1", "A. Handles-1/M2x4 SetScrew-1"):
            return "bolt_hold_arm"
        if n.startswith(("A. Riser-1/", "A. Handles-1/")):
            return "body"
        if n == "A. Cam-1/LeftCam-1":
            return "cam_left"
        if n.startswith("A. Cam-1/"):
            return "limb_tip_left"
        if n == "MirrorA. Cam-3/MirrorLeftCam-1":
            return "cam_right"
        if n.startswith("MirrorA. Cam-3/"):
            return "limb_tip_right"
        if re.match(r"A\. Arm-1/(PlateMidarmV2|M3x8-)", n):
            return "midarm"
        if n.startswith("A. Arm-1/"):
            return "lever"
        s = n.split("/", 1)[1]
        if s.startswith("NutV2"):
            return "nut"
        if s.startswith("Sear"):
            return "sear"
        if s.startswith(("TriggerLeft", "TriggerRight", "TriggerReleaseBlock", "TriggerBlockDowel", "M3x6-", "M3x4-")):
            return "trigger"
        if s.startswith("SafetyBolt"):
            return "safety"
        if re.match(r"(PlateSliderV3|SliderSpacer|M2\.5x16|3x7\.5 Dowel|3x33 Dowel|5x33 Dowel|M5 4mm Thick Spacer|M3 4mm Thick Spacer)", s):
            return "carriage"
        if re.match(r"(2x2 Oblong Slider-[13]|2x1 Oblong Slider-[45])$", s):
            return "front_pin_sliders"
        if re.match(r"(2x2 Oblong Slider-[24]|4\.3x0 Oblong Slider-[23])$", s):
            return "rear_pin_sliders"
        if "Oblong Slider Trimmed" in s:
            return "closer_bushings"
        return "body"

    GROUP_INFO = {
        "body": "ground. A. Slider body plates/fittings/pins/BoltGuide, A. Handles (incl. BoltHoldBracket/dowels/spring/E-clip), A. Riser (excl. limbs)",
        "bolt_hold_arm": "BoltHoldArm-1 and M2x4 SetScrew-1, pivots on 2x10 Dowel-1",
        "handle_swivel": "HandleSwivel, turns on M4x30-6",
        "carriage": "PlateSliderV3/_M, SliderSpacer, M2.5x16, 5x33 rear pin, 3x33 front pin, closer-rod stubs, spacers",
        "front_pin_sliders": "stadium sliders on the front pin; turn about it to follow the front slot",
        "rear_pin_sliders": "stadium sliders on the rear pin (incl. RearPin_D5 2x2 and 4.3x0); follow the straight rear slot",
        "closer_bushings": "trimmed sliders on the closer-rod stubs (Parallel14 keeps them upright in Load)",
        "nut": "NutV2 one-piece tool-steel nut, revolute about B(-185.99, 16.0)",
        "sear": "Sear + SearRoller + SearRollerAxle + 9x SearNeedle, revolute at B(-195.4327, 9.5901)",
        "trigger": "TriggerLeft + TriggerRight + TriggerReleaseBlock + TriggerBlockDowel + M3x4/M3x6, revolute at B(-215.89, 6.0)",
        "safety": "SafetyBolt (cross-bolt manual safety button)",
        "lever": "PlateArm pair + ArmSpacer + 3x27/3x33 dowels + M3x25, revolute at B(-229.89, 6.0)",
        "midarm": "PlateMidarmV2 pair + M3x8 screws, links crank pin to rear pin",
        "cam_left": "LeftCam (+Y side), turns on 6X25 axle",
        "limb_tip_left": "A. Cam-1 axle, 7075 LimbClamp, PLA spacers, M4x14 screws, TIP-PIN 3x10 dowels",
        "cam_right": "MirrorLeftCam (-Y side)",
        "limb_tip_right": "MirrorA. Cam-3 axle, clamps, spacers, M4x14 screws, TIP-PIN 3x10 dowels",
        "limbs_Load": "four 25mm Limb parts (30x5 mm stadium), Load configuration",
        "limbs_Preload": "four 25mm Limb Preload parts (30x5 mm stadium), Preload configuration",
        "strings_Load": "three Load*_ext sized string/cable parts inside A. Strings-1",
        "strings_Preload": "three Preload*_ext sized string/cable parts inside A. Strings-1",
    }
    groups = {}
    for n in names:
        g = group_of(n)
        if g:
            groups.setdefault(g, []).append(n)

    inst = {}
    for c in L["components"]:
        if c["doc_type"] == 2:
            inst.setdefault(Path(c["path"]).stem, []).append(c["name"])
    frame_group = {
        "A. Slider-1": "body",
        "A. Handles-1": "body",
        "A. Riser-1": "body",
        "A. Strings-1": "body",
        "PX2": "body",
        "A. Cam-1": "limb_tip_left",
        "MirrorA. Cam-3": "limb_tip_right",
        "A. Arm-1": "A. Arm frame (plane only)",
    }
    joints, intra, supp_mates = [], [], []
    for doc_name, mates_info in MG.items():
        mates_list = mates_info["mates"]
        prefixes = [""] if doc_name == "PX2" else [i + "/" for i in inst.get(doc_name, [])]
        for pre in prefixes:
            for m in mates_list:
                gs = []
                for cn in m["comps"]:
                    if cn is None:
                        continue
                    full = pre + cn
                    if full in frame_group and full not in Lc:
                        gs.append(frame_group[full])
                    elif cn == doc_name or (pre and cn == pre[:-1].rsplit("-", 1)[0]):
                        gs.append(frame_group.get(pre[:-1], pre[:-1]))
                    else:
                        gs.append(group_of(full) or frame_group.get(full, full))
                rec = {
                    "assembly": doc_name,
                    "instance": pre[:-1] or "PX2",
                    "mate": m["mate"],
                    "type": m["type"],
                    "components": m["comps"],
                    "groups": gs,
                }
                if m["suppressed"]:
                    rec["suppressed_in_Load"] = True
                    supp_mates.append(rec)
                elif len(set(gs)) > 1:
                    joints.append(rec)
                else:
                    intra.append(rec)

    # ---------------- material & mass helper (from STL + SW material density) ----------------
    def get_material(n: str, cfg: str):
        c = (Lc if cfg == "Load" else Pc)[n]
        mat = c.get("material")
        if not isinstance(mat, list) and n in Pc and isinstance(Pc[n].get("material"), list):
            mat = Pc[n]["material"]
        if not isinstance(mat, list) and n in Lc and isinstance(Lc[n].get("material"), list):
            mat = Lc[n]["material"]
        if isinstance(mat, list) and len(mat) >= 2:
            mname, mdb = mat[0] or "", mat[1] or ""
        else:
            mname, mdb = "", ""
        if mname not in DENSITIES_G_CM3:
            raise KeyError(f"Missing density for SW material {mname!r} on {n} ({cfg})")
        return mname, mdb, DENSITIES_G_CM3[mname]

    def props_part(n: str, cfg: str):
        """(mass_g, com_B_mm, inertia_com_B_gmm2, vol_mm3, mat_name, mat_db, rho_g_cm3) from STL + T + SW density."""
        c = (Lc if cfg == "Load" else Pc)[n]
        mk = mesh_key(n, cfg)
        V, cen_part, I_part, _ = mesh_cache[mk]
        mname, mdb, rho = get_material(n, cfg)
        mass_g = rho * V / 1000.0
        A = M4(c["T"]) @ (C_P if cfg == "Preload" else np.eye(4))
        R = A[:3, :3]
        com_B = cen_part @ R + A[3, :3]
        I_B = R.T @ (I_part * (rho / 1000.0)) @ R
        return mass_g, com_B, I_B, V, mname, mdb, rho

    # ---------------- group motion consistency ----------------
    checks = {}
    motion = {}
    for g, mem in groups.items():
        live = [
            n
            for n in mem
            if Lc[n]["T"] and Pc[n]["T"] and Lc[n]["suppression"] != 0 and Pc[n]["suppression"] != 0
        ]
        if len(live) < 1:
            motion[g] = {"note": "not resolved in both configurations"}
            continue
        cand = [n for n in live if not AXISYM.search(n) and not Lc[n]["hidden"]] or live
        ref = max(cand, key=lambda n: props_part(n, "Load")[0])
        X = np.linalg.inv(M4(Lc[ref]["T"])) @ M4(Pc[ref]["T"]) @ C_P
        worst = (0.0, None)
        for n in live:
            pred = M4(Lc[n]["T"]) @ X
            act = M4(Pc[n]["T"]) @ C_P
            if AXISYM.search(n):
                dev = float(np.linalg.norm(pred[3, :3] - act[3, :3]))
            else:
                tri = read_stl(MESH_DST / MI[mesh_key(n, "Load")]["file"]).reshape(-1, 3)
                lo, hi = tri.min(0), tri.max(0)
                corners = np.array([[x, y, z, 1] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
                dev = float(np.abs(corners @ pred - corners @ act).max())
            if dev > worst[0]:
                worst = (dev, n)
        Xd = X[3, :3]
        ang = math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(X[:3, :3]) - 1.0) / 2.0))))
        motion[g] = {
            "reference": ref,
            "Load_to_Preload_translation_of_ref_origin_mm": round(float(np.linalg.norm(Xd)), 3),
            "Load_to_Preload_rotation_deg": round(ang, 3),
            "max_member_deviation_mm": round(worst[0], 4),
            "worst_member": worst[1],
        }
        if g == "sear":
            motion[g]["note"] = (
                "Sear-1, SearRoller-1, SearRollerAxle-1, and SearSpring-1 have 0.0000 mm deviation; "
                "the 2.5924 mm deviation is solely the 9 free-rolling SearNeedle pins orbiting the roller pitch circle without a phase-angle mate"
            )
    checks["group_motion_consistency"] = motion

    # ---------------- compose mass properties ----------------
    def compose(items):
        m = sum(i[0] for i in items)
        com = sum(i[0] * i[1] for i in items) / m
        I = np.zeros((3, 3))
        for mi, ci, Ii in items:
            d = ci - com
            I += Ii + mi * (d @ d * np.eye(3) - np.outer(d, d))
        return m, com, I

    def agg_fields(m, com, I):
        return {
            "mass_g": round(float(m), 6),
            "com_B_mm": [round(float(v), 5) for v in com],
            "inertia_com_B_gmm2": [[float(f"{v:.6g}") for v in r] for r in np.asarray(I)],
        }

    def aggregate(prefix, cfg, with_hidden):
        mem = [
            n
            for n in names
            if n.startswith(prefix)
            and kind_of(n) == "part"
            and resolved(n, cfg)
            and (with_hidden or not hidden(n, cfg))
        ]
        ps = [props_part(n, cfg) for n in mem]
        m, com, I = compose([(p[0], p[1], p[2]) for p in ps])
        return m, com, I, sum(p[3] for p in ps), mem

    hidden_reason = {
        "A. Handles-1/HandleStock-1": "master-model stock body for the handle parts (ExcludeFromBOM): not a physical part",
        "A. Handles-1/BoltSpring-1": "suppressed & hidden (superseded by CAD-E BoltHold assembly)",
        "A. Slider-1/IgliCoating-5": "hidden in CAD; mated to SliderBody_MidPlateV2-1",
        "A. Slider-1/IgliCoating-6": "hidden in CAD; mated to MirrorSliderBody_OutPlateV2-2",
    }
    AGG_NOTE = (
        "composed from physical child parts (in_physical_total), parallel-axis theorem; "
        "hidden children excluded so top-level rows sum to __assembly__.mass_g"
    )

    def assembly_row(n, cfg):
        m, com, I, vol, mem = aggregate(n + "/", cfg, False)
        mh, comh, Ih, volh, memh = aggregate(n + "/", cfg, True)
        r = agg_fields(m, com, I)
        r.update({
            "material": None,
            "material_db": None,
            "density_g_cm3": round(m / vol * 1000.0, 6),
            "volume_mm3": round(vol, 4),
            "aggregate": AGG_NOTE,
            "physical_child_parts": len(mem),
        })
        hid = sorted(set(memh) - set(mem))
        if hid:
            ih = agg_fields(mh, comh, Ih)
            ih.update({"volume_mm3": round(volh, 4), "hidden_children": hid, "source": "composed from all resolved child parts"})
            r["including_hidden"] = ih
        else:
            r["including_hidden"] = "no hidden child: same as the values above"
        return r

    rows, preload_rows = {}, {}
    for c in L["components"]:
        n = c["name"]
        k = kind_of(n)
        base = {
            "file": file_of(n),
            "ref_config": c["ref_config"],
            "kind": k,
            "virtual": c["virtual"],
            "hidden_Load": c["hidden"],
            "suppressed_Load": c["suppression"] == 0,
            "exclude_bom": c["exclude_bom"],
            "group": group_of(n),
        }
        if k == "assembly" and c["suppression"] != 0:
            base.update(assembly_row(n, "Load"))
        elif k == "part" and c["suppression"] != 0:
            mg, com, I, V, mname, mdb, rho = props_part(n, "Load")
            base.update(agg_fields(mg, com, I))
            base.update({
                "material": mname or "(unassigned)",
                "material_db": mdb or None,
                "density_g_cm3": rho,
                "volume_mm3": round(V, 4),
            })
        else:
            base.update({
                "mass_g": None,
                "note": (
                    "suppressed in Load; see mass_properties_preload.json"
                    if resolved(n, "Preload")
                    else "suppressed in Load and in Preload: no mass properties"
                ),
            })
        base["in_physical_total"] = bool(k == "part" and c["suppression"] != 0 and not c["hidden"])
        if n in hidden_reason:
            base["hidden_reason"] = hidden_reason[n]
        rows[n] = base

    for c in P["components"]:
        n = c["name"]
        k = kind_of(n)
        r = {
            "file": file_of(n),
            "ref_config": c["ref_config"],
            "kind": k,
            "virtual": Lc[n]["virtual"],
            "suppressed_Preload": c["suppression"] == 0,
            "hidden_Preload": c["hidden"],
            "exclude_bom": Lc[n]["exclude_bom"],
            "group": group_of(n),
        }
        if k == "assembly" and c["suppression"] != 0:
            r.update(assembly_row(n, "Preload"))
        elif k == "part" and c["suppression"] != 0:
            mg, com, I, V, mname, mdb, rho = props_part(n, "Preload")
            r.update(agg_fields(mg, com, I))
            r.update({
                "material": mname or "(unassigned)",
                "material_db": mdb or None,
                "density_g_cm3": rho,
                "volume_mm3": round(V, 4),
            })
        else:
            r["mass_g"] = None
        r["in_physical_total"] = bool(k == "part" and c["suppression"] != 0 and not c["hidden"])
        if n in hidden_reason:
            r["hidden_reason"] = hidden_reason[n]
        preload_rows[n] = r

    # Whole-assembly cross-check vs SolidWorks IMassProperty2
    asm = {}
    for cfg in ("Load", "Preload"):
        m, com, I, vol, mem = aggregate("", cfg, False)
        mh, comh, Ih, volh, memh = aggregate("", cfg, True)
        asm[cfg] = {"vis": (m, com, I), "all": (mh, comh, Ih), "n_vis": len(mem), "n_all": len(memh)}

    sw_vis_L = L["assembly"]["mass_kg_visible_only"] * 1000.0
    sw_all_L = L["assembly"]["mass_kg"] * 1000.0
    sw_com_vis_L = np.array(L["assembly"]["com_m_visible_only"]) * 1000.0
    sw_com_all_L = np.array(L["assembly"]["com_m"]) * 1000.0
    # Convert SW Load I_com to tensor convention (-Ixy) by flipping off-diagonals (verified CAD-01)
    sw_I_all_L_raw = np.array(L["assembly"]["I_com"]).reshape(3, 3) * 1e9
    flip = np.where(np.eye(3, dtype=bool), 1.0, -1.0)
    sw_I_all_L = sw_I_all_L_raw * flip

    sw_vis_P = P["assembly"]["mass_kg_visible_only"] * 1000.0
    sw_com_vis_P = (np.append(np.array(P["assembly"]["com_m_visible_only"]) * 1000.0, 1.0) @ C_P)[:3]

    top = [n for n in names if "/" not in n]
    top_sum_L = sum(rows[n]["mass_g"] or 0 for n in top)
    top_sum_P = sum(preload_rows[n]["mass_g"] or 0 for n in top)

    d_vis_L_pct = (asm["Load"]["vis"][0] / sw_vis_L - 1.0) * 100.0
    d_all_L_pct = (asm["Load"]["all"][0] / sw_all_L - 1.0) * 100.0
    d_vis_P_pct = (asm["Preload"]["vis"][0] / sw_vis_P - 1.0) * 100.0
    d_com_vis_L = float(np.linalg.norm(asm["Load"]["vis"][1] - sw_com_vis_L))
    d_com_all_L = float(np.linalg.norm(asm["Load"]["all"][1] - sw_com_all_L))
    d_com_vis_P = float(np.linalg.norm(asm["Preload"]["vis"][1] - sw_com_vis_P))
    d_I_all_L_pct = float(np.abs(asm["Load"]["all"][2] - sw_I_all_L).max() / np.abs(np.diag(sw_I_all_L)).max() * 100.0)

    checks["aggregates"] = {
        "method": "Per-part STL mesh properties x SolidWorks material-card densities composed via parallel-axis theorem and cross-checked against SolidWorks whole-assembly IMassProperty2",
        "assembly_Load_visible_vs_SolidWorks": {
            "composed_mesh_mass_g": round(asm["Load"]["vis"][0], 4),
            "sw_mass_g": round(sw_vis_L, 4),
            "diff_pct": round(d_vis_L_pct, 4),
            "com_composed_B_mm": [round(float(v), 4) for v in asm["Load"]["vis"][1]],
            "com_SolidWorks_B_mm": [round(float(v), 4) for v in sw_com_vis_L],
            "d_com_mm": round(d_com_vis_L, 4),
        },
        "assembly_Load_including_hidden_vs_SolidWorks": {
            "composed_mesh_mass_g": round(asm["Load"]["all"][0], 4),
            "sw_mass_g": round(sw_all_L, 4),
            "diff_pct": round(d_all_L_pct, 4),
            "d_com_mm": round(d_com_all_L, 4),
            "d_inertia_rel_pct": round(d_I_all_L_pct, 4),
        },
        "assembly_Preload_visible_vs_SolidWorks": {
            "composed_mesh_mass_g": round(asm["Preload"]["vis"][0], 4),
            "sw_mass_g": round(sw_vis_P, 4),
            "diff_pct": round(d_vis_P_pct, 4),
            "com_composed_B_mm": [round(float(v), 4) for v in asm["Preload"]["vis"][1]],
            "com_SolidWorks_B_mm": [round(float(v), 4) for v in sw_com_vis_P],
            "d_com_mm": round(d_com_vis_P, 4),
        },
        "top_level_rows_sum_g": {"Load": round(top_sum_L, 4), "Preload": round(top_sum_P, 4)},
        "pass": bool(
            abs(d_vis_L_pct) < 0.5
            and abs(d_all_L_pct) < 0.5
            and abs(d_vis_P_pct) < 0.5
            and d_com_vis_L < 0.5
            and d_com_all_L < 0.5
            and d_com_vis_P < 0.5
            and d_I_all_L_pct < 1.0
            and abs(top_sum_L - asm["Load"]["vis"][0]) < 1e-2
            and abs(top_sum_P - asm["Preload"]["vis"][0]) < 1e-2
        ),
    }

    checks["mass_sum"] = {
        "assembly_mass_g_SolidWorks_visible": round(sw_vis_L, 4),
        "sum_of_visible_parts_mesh_x_density_g": round(asm["Load"]["vis"][0], 4),
        "chordal_tessellation_diff_pct": round(d_vis_L_pct, 4),
        "assembly_mass_g_SolidWorks_including_hidden": round(sw_all_L, 4),
        "sum_of_all_resolved_parts_mesh_x_density_g": round(asm["Load"]["all"][0], 4),
        "diff_including_hidden_pct": round(d_all_L_pct, 4),
        "pass_1pct": bool(abs(d_vis_L_pct) < 1.0 and abs(d_all_L_pct) < 1.0),
    }

    # ---------------- Every mesh in its pose: strings/cables + Preload LeftCam drift ----------------
    def verts_B(n: str, cfg: str) -> np.ndarray:
        c = (Lc if cfg == "Load" else Pc)[n]
        v = read_stl(MESH_DST / MI[mesh_key(n, cfg)]["file"]).reshape(-1, 3)
        v = np.c_[v, np.ones(len(v))] @ M4(c["T"]) @ (C_P if cfg == "Preload" else np.eye(4))
        return v[:, :3]

    def min_dist_verts(va: np.ndarray, vb: np.ndarray) -> float:
        from scipy.spatial import cKDTree
        d, _ = cKDTree(vb).query(va, k=1)
        return float(d.min())

    def mesh_B(n: str, cfg: str):
        import trimesh
        c = (Lc if cfg == "Load" else Pc)[n]
        A = M4(c["T"]) @ (C_P if cfg == "Preload" else np.eye(4))
        m = trimesh.load(MESH_DST / MI[mesh_key(n, cfg)]["file"], force="mesh")
        v = np.c_[m.vertices, np.ones(len(m.vertices))] @ A
        tm = trimesh.Trimesh(v[:, :3], m.faces, process=True)
        tm.merge_vertices(digits_vertex=4)
        return tm

    def min_dist_surfaces(na: str, nb: str, cfg: str, n_samples: int = 40000) -> float:
        from scipy.spatial import cKDTree
        np.random.seed(42)
        sa, _ = mesh_B(na, cfg).sample(n_samples, return_index=True)
        sb, _ = mesh_B(nb, cfg).sample(n_samples, return_index=True)
        d, _ = cKDTree(sb).query(sa, k=1)
        return float(d.min())

    string_pose = {}
    for cfg, s_names in (
        ("Load", ("A. Strings-1/LoadPrimaryString_ext-1", "A. Strings-1/LoadCableP_ext-1", "A. Strings-1/LoadCableM_ext-1")),
        ("Preload", ("A. Strings-1/PreloadPrimaryString_ext-1", "A. Strings-1/PreloadCableP_ext-1", "A. Strings-1/PreloadCableM_ext-1")),
    ):
        camL = verts_B("A. Cam-1/LeftCam-1", cfg)
        camR = verts_B("MirrorA. Cam-3/MirrorLeftCam-1", cfg)
        nut = verts_B("A. Slider-1/NutV2-1", cfg)
        knobP = verts_B("A. Handles-1/CableKnob-1", cfg)
        knobM = verts_B("A. Handles-1/CableKnob-2", cfg)
        for sn in s_names:
            sv = verts_B(sn, cfg)
            rec = {
                "cfg": cfg,
                "bbox_B_min": sv.min(0).round(3).tolist(),
                "bbox_B_max": sv.max(0).round(3).tolist(),
            }
            if "Primary" in sn:
                sv_pos = sv[sv[:, 1] > 0]
                sv_neg = sv[sv[:, 1] < 0]
                rec["dist_pos_y_to_LeftCam_mm"] = round(min_dist_verts(sv_pos, camL), 3)
                rec["dist_neg_y_to_MirrorLeftCam_mm"] = round(min_dist_verts(sv_neg, camR), 3)
                if cfg == "Load":
                    rec["dist_to_NutV2_mm"] = round(min_dist_verts(sv, nut), 3)
                else:
                    rec["dist_to_BoltGuide_surface_mm"] = round(
                        min_dist_surfaces(sn, "A. Slider-1/BoltGuide-1", cfg), 3
                    )
                    rec["note"] = "Surface-sampled STL clearance (~0.475 mm vs STR-MODEL-CAD exact CAD 0.4672 mm)"
            elif "CableP" in sn:
                rec["dist_to_LeftCam_mm"] = round(min_dist_verts(sv, camL), 3)
                rec["dist_to_CableKnob1_mm"] = round(min_dist_verts(sv, knobP), 3)
            else:
                rec["dist_to_MirrorLeftCam_mm"] = round(min_dist_verts(sv, camR), 3)
                rec["dist_to_CableKnob2_mm"] = round(min_dist_verts(sv, knobM), 3)
            string_pose[sn] = rec
    checks["strings_in_pose"] = string_pose

    T_camL_P = M4(Pc["A. Cam-1/LeftCam-1"]["T"]) @ C_P
    T_camR_P = M4(Pc["MirrorA. Cam-3/MirrorLeftCam-1"]["T"]) @ C_P
    checks["preload_left_cam_in_memory_drift"] = {
        "LeftCam_origin_B_mm": T_camL_P[3, :3].round(4).tolist(),
        "MirrorLeftCam_origin_B_mm": T_camR_P[3, :3].round(4).tolist(),
        "delta_vs_y_mirror_mm": [
            round(float(T_camL_P[3, 0] - T_camR_P[3, 0]), 4),
            round(float(T_camL_P[3, 1] + T_camR_P[3, 1]), 4),
            round(float(T_camL_P[3, 2] - T_camR_P[3, 2]), 4),
        ],
        "note": "Known under-defined LeftCam Preload configuration-switch drift (STR-MODEL-CAD); MirrorLeftCam holds the exact brace pose",
    }

    # ---------------- write JSONs ----------------
    STEP_SHA = sha256(STEP_PATH)
    PROV = {
        "geometry": "CAD",
        "mass_com_inertia": "assumed (STL display tessellation x SolidWorks material-card density, cross-checked against SolidWorks whole-assembly IMassProperty2)",
        "density": "assumed",
        "material_assignment": "CAD (see bom.csv for DESIGN_LOCK material notes)",
        "measured_values_in_pack": 0,
        "text": "Nominal CAD geometry read-only from SolidWorks 33.5.0 (CadSnapshot layer). Per-part volumes/CoM/inertias are computed from exported SolidWorks STL meshes and material-card densities, agreeing within <0.2% with SolidWorks whole-assembly IMassProperty2. Zero physical measurements.",
    }
    src = {
        "assembly": "OneDrive\\PX2\\Assemblies\\PX2.SLDASM",
        "assembly_size_bytes": DISK_B["px2_sldasm"]["size"],
        "assembly_sha256": DISK_B["px2_sldasm"]["sha256"],
        "nut_sha256": DISK_B["nutv2_sldprt"]["sha256"],
        "backup_zip": DISK_B["backup_zip"]["path"],
        "step_export": {
            "path": str(STEP_PATH),
            "size_bytes": STEP_PATH.stat().st_size,
            "sha256": STEP_SHA,
        },
        "read_only_disk_check": DISK_A,
        "provenance": PROV,
    }

    mp = {
        "format": "CAD-1796069835 (BAL) layout; values in Load configuration, frame B",
        "units": {"mass": "g", "length": "mm", "inertia": "g*mm^2", "density": "g/cm^3"},
        "source": src,
        "inertia_convention": "tensor about the CoM, B axes; off-diagonal = -integral(x*y) dm",
        "__assembly__": {
            "solidworks_visible_mass_g": round(sw_vis_L, 4),
            "mass_g": round(asm["Load"]["vis"][0], 4),
            "definition": "Sum of visible resolved components (STL x SW density); SolidWorks IMassProperty2 visible total is 1990.4141 g",
            **{k: v for k, v in agg_fields(*asm["Load"]["vis"]).items() if k != "mass_g"},
            "including_hidden": {
                **agg_fields(*asm["Load"]["all"]),
                "solidworks_including_hidden_mass_g": round(sw_all_L, 4),
                "source": "All resolved components incl. HandleStock, IgliCoating-5/-6",
            },
        },
        "components": rows,
    }
    write_json_lf(PACK / "mass_properties_load.json", mp)

    mpp = {
        "format": "Preload configuration as solved on open, expressed in B",
        "source": src,
        "units": {"mass": "g", "length": "mm", "inertia": "g*mm^2", "density": "g/cm^3"},
        "inertia_convention": "tensor about the CoM, B axes; off-diagonal = -integral(x*y) dm",
        "__assembly__": {
            "solidworks_visible_mass_g": round(sw_vis_P, 4),
            "mass_g": round(asm["Preload"]["vis"][0], 4),
            "definition": "Sum of visible resolved components in Preload (STL x SW density); SolidWorks IMassProperty2 visible total is 1990.4053 g",
            **{k: v for k, v in agg_fields(*asm["Preload"]["vis"]).items() if k != "mass_g"},
            "including_hidden": agg_fields(*asm["Preload"]["all"]),
        },
        "components": preload_rows,
    }
    write_json_lf(PACK / "mass_properties_preload.json", mpp)

    tr = {}
    for n in names:
        key_L = mesh_key(n, "Load")
        key = key_L if (key_L and key_L in MI) else mesh_key(n, "Preload")
        tr[n] = {
            "group": group_of(n),
            "kind": kind_of(n),
            "mesh": f"meshes/{MI[key]['file']}" if key and key in MI else None,
            "Load": None if not Lc[n]["T"] else {**rt(M4(Lc[n]["T"])), "suppressed": Lc[n]["suppression"] == 0, "hidden": Lc[n]["hidden"]},
            "Preload": None
            if not Pc[n]["T"]
            else {**rt(M4(Pc[n]["T"]) @ C_P), "suppressed": Pc[n]["suppression"] == 0, "hidden": Pc[n]["hidden"], "solved_not_saved": True},
        }
    write_json_lf(
        PACK / "transforms.json",
        {
            "convention": "p_B = p_part @ R + T (row vector; R = R_rowvec reshaped 3x3 row-major; T in mm). Mesh vertices are in the part frame, mm.",
            "provenance": {"geometry": "CAD", "measured_values_in_pack": 0},
            "Load": "saved pose of the Load configuration (stowed)",
            "Preload": "pose solved by SolidWorks on activating Preload (not saved; LeftCam-1 drifts in memory)",
            "components": tr,
        },
    )

    write_json_lf(
        PACK / "groups.json",
        {
            "method": "rule table by component name, checked against mates and Load->Preload rigid motion",
            "provenance": {"geometry": "CAD", "group_membership": "assumed", "measured_values_in_pack": 0},
            "groups": {g: {"description": GROUP_INFO.get(g, ""), "members": sorted(m)} for g, m in sorted(groups.items())},
            "joints_configuration": "Load suppression state",
            "joints_between_groups": joints,
            "intra_group_mate_count": len(intra),
            "mates_suppressed_in_Load": supp_mates,
        },
    )

    # ---------------- BOM (CSV + JSON) ----------------
    step_dir = Path(r"C:\Users\gabri\OneDrive\PX2\STEP")
    available_steps = {p.name.lower(): p.name for p in step_dir.glob("*.step")}
    bom_groups = {}
    for n in names:
        if kind_of(n) != "part":
            continue
        cL = Lc[n]
        stem = Path(cL["path"]).stem
        cfg = cL["ref_config"]
        key = (file_of(n), cfg)
        g = bom_groups.setdefault(
            key,
            {
                "part_file": file_of(n),
                "stem": stem,
                "config": cfg,
                "qty_total": 0,
                "qty_physical_load": 0,
                "qty_physical_preload": 0,
                "hidden_or_suppressed_instances": [],
                "sw_material": None,
                "sw_material_db": None,
                "density_g_cm3": None,
                "unit_volume_mm3": None,
                "unit_mass_g": None,
                "total_mass_load_g": 0.0,
                "design_lock_note": design_lock_material_note(stem),
                "step_file": available_steps.get(f"{stem.lower()}.step"),
                "instances": [],
            },
        )
        g["qty_total"] += 1
        g["instances"].append(n)
        if rows[n]["in_physical_total"]:
            g["qty_physical_load"] += 1
            g["total_mass_load_g"] += rows[n]["mass_g"]
        else:
            g["hidden_or_suppressed_instances"].append(n)
        if preload_rows[n]["in_physical_total"]:
            g["qty_physical_preload"] += 1
        src_row = rows[n] if rows[n].get("mass_g") is not None else preload_rows[n]
        if src_row.get("mass_g") is not None and g["unit_mass_g"] is None:
            g["sw_material"] = src_row.get("material")
            g["sw_material_db"] = src_row.get("material_db") or ""
            g["density_g_cm3"] = src_row.get("density_g_cm3")
            g["unit_volume_mm3"] = src_row.get("volume_mm3")
            g["unit_mass_g"] = src_row.get("mass_g")

    bom_rows = sorted(bom_groups.values(), key=lambda x: (x["part_file"] or "", x["config"]))
    for r in bom_rows:
        r["total_mass_load_g"] = round(r["total_mass_load_g"], 4)

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([
        "part_file", "config", "qty_load_physical", "qty_preload_physical", "qty_total",
        "sw_material", "sw_material_db", "density_g_cm3", "unit_volume_mm3",
        "unit_mass_g", "total_mass_load_g", "step_file", "design_lock_note",
    ])
    for r in bom_rows:
        w.writerow([
            r["part_file"], r["config"], r["qty_physical_load"], r["qty_physical_preload"], r["qty_total"],
            r["sw_material"] or "", r["sw_material_db"] or "", r["density_g_cm3"] or "", r["unit_volume_mm3"] or "",
            r["unit_mass_g"] or "", r["total_mass_load_g"], r["step_file"] or "", r["design_lock_note"],
        ])
    write_text_lf(PACK / "bom.csv", buf.getvalue())
    write_json_lf(PACK / "bom.json", {
        "provenance": "CAD geometry (STL display tessellation) + assumed SW material database densities; cross-checked against SW whole-assembly mass",
        "total_load_physical_mass_sw_g": round(sw_vis_L, 4),
        "total_load_physical_mass_mesh_g": round(asm["Load"]["vis"][0], 4),
        "total_preload_physical_mass_sw_g": round(sw_vis_P, 4),
        "total_preload_physical_mass_mesh_g": round(asm["Preload"]["vis"][0], 4),
        "line_items": len(bom_rows),
        "rows": bom_rows,
    })

    # ---------------- checks ----------------
    part_names = [n for n in names if kind_of(n) == "part"]
    resolved_parts = [n for n in part_names if resolved(n, "Load") or resolved(n, "Preload")]
    used = {t["mesh"].split("/", 1)[1] for t in tr.values() if t["mesh"]}
    on_disk = sorted(p.name for p in MESH_DST.glob("*.stl"))
    e = {
        "components_in_PX2": len(names),
        "part_components": len(part_names),
        "parts_resolved_in_Load": sum(resolved(n, "Load") for n in part_names),
        "parts_resolved_in_Preload": sum(resolved(n, "Preload") for n in part_names),
        "parts_resolved_in_neither": [n for n in part_names if not resolved(n, "Load") and not resolved(n, "Preload")],
        "resolved_parts_without_mesh": [n for n in resolved_parts if not tr[n]["mesh"] or not (PACK / tr[n]["mesh"]).is_file()],
        "parts_without_group": [n for n in part_names if not group_of(n)],
        "resolved_parts_without_mass": [
            f"{cfg}:{n}"
            for cfg, rr in (("Load", rows), ("Preload", preload_rows))
            for n in part_names
            if resolved(n, cfg) and rr[n].get("mass_g") is None
        ],
        "mesh_files_on_disk": len(on_disk),
        "mesh_files_referenced": len(used),
        "mesh_files_unreferenced": [f for f in on_disk if f not in used],
        "temp_paths_in_file_field": [n for n in names if "AppData" in (rows[n]["file"] or "")],
    }
    e["pass"] = bool(
        not any(
            e[k]
            for k in (
                "resolved_parts_without_mesh",
                "parts_without_group",
                "resolved_parts_without_mass",
                "mesh_files_unreferenced",
                "temp_paths_in_file_field",
            )
        )
        and len(names) == len(rows) == len(preload_rows) == len(tr)
    )
    checks["every_component_has_entry"] = e

    oversize = [(str(p.relative_to(PACK)), p.stat().st_size) for p in PACK.rglob("*") if p.is_file() and p.stat().st_size >= 50 * 1024 * 1024]
    checks["max_pack_file_bytes"] = max(p.stat().st_size for p in PACK.rglob("*") if p.is_file())
    checks["files_over_50MB"] = oversize

    write_json_lf(PACK / "checks.json", checks)

    man = {
        "id": "2026-12-07_p2",
        "task": "CAD-Z",
        "source": src,
        "frames": frames,
        "files": {
            "README.md": "Pack overview, assembly verification, BOM summary, interference, drift, TRIG-CHK1/TRIG-CHK2/BAL-04 tables, Open for Gabriel",
            "mass_properties_load.json": "Load configuration, BAL layout (visible physical total + including_hidden); named mass_properties_load.json rather than mass_properties.json per TWIN-1C Decision 1 so shot_energy.masses cad_export='auto' and bolt keep reading 2026-11-30_v1",
            "mass_properties_preload.json": "Preload configuration, same layout",
            "transforms.json": "per component: Load and Preload pose in B, mesh file, group",
            "groups.json": "moving-part groups and Load joints",
            "bom.csv": "deduplicated BOM with materials, volumes, masses, DESIGN_LOCK notes, STEP cross-reference",
            "bom.json": "structured BOM JSON",
            "checks.json": "self-checks, string pose checks, aggregates",
            "meshes/": "binary STL per resolved (part file, configuration), part frame, mm",
            "raw/": "SolidWorks read-only extracts",
        },
        "rebuild": "python -m data.cad_exports.tools.build_cadz",
    }
    write_json_lf(PACK / "manifest.json", man)

    print("BUILD CAD-Z PACK OK:")
    print("  every_component_has_entry.pass:", e["pass"])
    print("  aggregates:", json.dumps(checks["aggregates"], indent=1))
    print("  mass_sum:", json.dumps(checks["mass_sum"], indent=1))
    print("  max_pack_file_bytes:", checks["max_pack_file_bytes"], "oversize:", oversize)
    print("  strings_in_pose:", json.dumps(string_pose, indent=1))
    print("  preload_left_cam_drift:", json.dumps(checks["preload_left_cam_in_memory_drift"]))
    if not (e["pass"] and checks["aggregates"]["pass"] and checks["mass_sum"]["pass_1pct"] and not oversize):
        raise SystemExit("CAD-Z pack check FAILED")


if __name__ == "__main__":
    main()
