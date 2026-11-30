"""Build the CAD-01 export pack from the raw SolidWorks reads.

    python -m data.cad_exports.tools.build_cad01            (from the repo root; any python with numpy)
or  python data/cad_exports/tools/build_cad01.py

Inputs : data/cad_exports/2026-11-30_v1/raw/*.json and meshes/*.stl (written by sw_extract_cad01.py)
Outputs: data/cad_exports/2026-11-30_v1/{mass_properties.json, mass_properties_preload.json,
         transforms.json, groups.json, manifest.json, checks.json}

Conventions (frame B: mm, g; PX2 Load world = B, verified by landmarks below):
  * SolidWorks transform, row vector: p_B = p_part @ R + T   (R = R_rowvec reshaped 3x3, T in mm)
  * Preload: the assembly floats; Preload world -> B is the transform that puts the body
    (A. Slider-1/SliderBody_MidPlateV2-1) back on its Load pose. Preload transforms are given in B.
  * inertia_com_B_gmm2 is the inertia TENSOR about the CoM, B axes, g*mm^2:
    diagonal = integral (y^2+z^2) dm ..., off-diagonal = - integral (x*y) dm.
"""
from __future__ import annotations

import json
import math
import re
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "2026-11-30_v1"
RAW = ROOT / "raw"
MESH = ROOT / "meshes"

LANDMARKS_B = {  # assumed reference constants: HANDOFF section 2 and the CAD lane brief
    "nut pivot": (-185.99, 16.0),
    "trigger pivot": (-215.89, 6.0),
    "lever pivot": (-229.89, 6.0),
    "sear pivot": (-195.09, 14.31),
}
BODY_REF = "A. Slider-1/SliderBody_MidPlateV2-1"
AXISYM = re.compile(r"(^|/)(Mirror)?(M\d+x[\d.]+.*|M\d+ (Nut|Washer)|\d+(\.\d+)?x[\d.]+ Dowel|6X25|M3 4mm Thick Spacer)-\d+$")


def M4(T):
    A = np.eye(4)
    A[:3, :3] = np.array(T[:9]).reshape(3, 3)
    A[3, :3] = np.array(T[9:12]) * 1000.0
    return A


def rt(A):
    return {"R_rowvec": [round(float(v), 12) for v in A[:3, :3].ravel()],
            "T_mm": [round(float(v), 6) for v in A[3, :3]]}


def read_stl(p: Path):
    b = p.read_bytes()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].astype(np.float64).reshape(n, 3, 3)


def mesh_props(tri):
    """Volume, centroid and second-moment matrix of a closed triangle mesh (part frame, mm)."""
    o = tri.reshape(-1, 3).mean(axis=0)
    a, b, c = tri[:, 0] - o, tri[:, 1] - o, tri[:, 2] - o
    det = np.einsum("ij,ij->i", a, np.cross(b, c))
    V = det.sum() / 6.0
    s = a + b + c
    cen = (det[:, None] * s).sum(axis=0) / 24.0 / V
    C = (np.einsum("i,ij,ik->jk", det, a, a) + np.einsum("i,ij,ik->jk", det, b, b)
         + np.einsum("i,ij,ik->jk", det, c, c) + np.einsum("i,ij,ik->jk", det, s, s)) / 120.0
    d = cen
    Cc = C - V * np.outer(d, d)
    return V, cen + o, Cc  # Cc = integral of (p-cen)(p-cen)^T dV


def tensor_from_cov(Cc):
    return np.trace(Cc) * np.eye(3) - Cc


def main():
    L = json.loads((RAW / "cad01_load_raw.json").read_text())
    P = json.loads((RAW / "cad01_preload_raw.json").read_text())
    MG = json.loads((RAW / "cad01_mategraph.json").read_text())
    MI = json.loads((RAW / "mesh_index_raw.json").read_text())
    LC = json.loads((RAW / "landmark_cylinders_Load.json").read_text())
    Lc = {c["name"]: c for c in L["components"]}
    Pc = {c["name"]: c for c in P["components"]}
    names = [c["name"] for c in L["components"]]
    checks = {}

    # Kind, file and mesh key must not depend on the component being resolved in Load: a component
    # suppressed in Load has no document there (doc_type null). The file path is known in every state.
    def kind_of(n):
        dt = Lc[n].get("doc_type")
        if dt in (1, 2):
            return "part" if dt == 1 else "assembly"
        ext = Path(Lc[n]["path"] or "").suffix.upper()
        return {".SLDPRT": "part", ".SLDASM": "assembly"}.get(ext)

    def mesh_key(n):
        return Path(Lc[n]["path"]).stem + "__" + Lc[n]["ref_config"] if kind_of(n) == "part" else None

    def file_of(n):
        c = Lc[n]
        if not c["path"]:
            return None
        if c["virtual"]:  # stored inside PX2.SLDASM; SolidWorks reports a per-session temp path
            return "virtual part inside Assemblies\\PX2.SLDASM: " + Path(c["path"]).name
        return c["path"].split("OneDrive\\PX2\\")[-1]

    def resolved(n, cfg):
        return (Lc if cfg == "Load" else Pc)[n]["suppression"] != 0

    def hidden(n, cfg):
        return bool((Lc if cfg == "Load" else Pc)[n]["hidden"])

    # ---------------- frames ----------------
    lm = {}
    for k, (xe, ze) in LANDMARKS_B.items():
        best = None
        for cy in LC["cylinders"][k]:
            o = np.array(cy["origin_m"]) * 1000
            if abs(abs(cy["axis"][1]) - 1) > 1e-6 or abs(2 * cy["radius_m"] * 1000 - 3.0) > 0.06:
                continue
            r = math.hypot(o[0] - xe, o[2] - ze)
            if best is None or r < best[0]:
                best = (r, o, 2 * cy["radius_m"] * 1000)
        lm[k] = {"component": LC["components"][k], "expected_B_xz": [xe, ze],
                 "cad_axis_B_xz_Load": [round(best[1][0], 4), round(best[1][2], 4)],
                 "hole_dia_mm": round(best[2], 3), "residual_Load_mm": round(best[0], 4),
                 "_p_world": best[1]}
    A_ref_L, A_ref_P = M4(Lc[BODY_REF]["T"]), M4(Pc[BODY_REF]["T"])
    C_P = np.linalg.inv(A_ref_P) @ A_ref_L  # Preload world (row vec, homogeneous) -> B
    for k, v in lm.items():
        cn = v["component"]
        p_part = np.append(v.pop("_p_world"), 1.0) @ np.linalg.inv(M4(Lc[cn]["T"]))
        pB = p_part @ M4(Pc[cn]["T"]) @ C_P
        v["cad_axis_B_xz_Preload"] = [round(pB[0], 4), round(pB[2], 4)]
        v["residual_Preload_mm"] = round(math.hypot(pB[0] - v["expected_B_xz"][0], pB[2] - v["expected_B_xz"][1]), 4)
    frames = {
        "Load": {"world_to_B": "identity", "matrix_rowvec_homogeneous": np.eye(4).tolist(),
                 "basis": "PX2 world in the saved Load configuration"},
        "Preload": {"world_to_B": "p_B = p_world_Preload @ C (row vector, homogeneous)",
                    "matrix_rowvec_homogeneous": [[round(float(x), 9) for x in r] for r in C_P],
                    "translation_mm": [round(float(x), 5) for x in C_P[3, :3]],
                    "basis": f"body reference {BODY_REF} put back on its Load pose; the Preload solve floats "
                             "(no structural part is fixed), so this offset is a property of this solve, not a frame P"},
        "landmarks": lm,
        "max_residual_mm": max(max(v["residual_Load_mm"], v["residual_Preload_mm"]) for v in lm.values()),
    }
    # how rigid is the body between the two configurations: every A. Slider body plate under C_P
    body_dev = 0.0
    for n in names:
        if re.search(r"A\. Slider-1/(Mirror)?SliderBody_", n):
            D = M4(Pc[n]["T"]) @ C_P - M4(Lc[n]["T"])
            body_dev = max(body_dev, float(np.abs(D).max()))
    frames["body_plates_max_abs_dT_after_C"] = body_dev

    # ---------------- groups (rule table, then checked against mates and motion) ----------------
    def group_of(n):
        if re.match(r"^Load(Primary|Secondary)String", n): return "strings_Load"
        if re.match(r"^Preload(Primary|Secondary)String", n): return "strings_Preload"
        if "/" not in n: return None  # subassembly container
        if n.startswith("A. Riser-1/25mm Limb Preload-"): return "limbs_Preload"
        if n.startswith("A. Riser-1/25mm Limb-"): return "limbs_Load"
        if n == "A. Handles-1/HandleSwivel-1": return "handle_swivel"
        if n.startswith(("A. Riser-1/", "A. Handles-1/")): return "body"
        if n == "A. Cam-1/LeftCam-1": return "cam_left"
        if n.startswith("A. Cam-1/"): return "limb_tip_left"
        if n == "MirrorA. Cam-3/MirrorLeftCam-1": return "cam_right"
        if n.startswith("MirrorA. Cam-3/"): return "limb_tip_right"
        if re.match(r"A\. Arm-1/(PlateMidarmV2|M3x8-)", n): return "midarm"
        if n.startswith("A. Arm-1/"): return "lever"
        s = n.split("/", 1)[1]
        if s.startswith("NutV2"): return "nut"
        if s.startswith("Sear"): return "sear"
        if s.startswith(("TriggerLeft", "TriggerRight", "M3x6-1", "M3x4-1")): return "trigger"
        if re.match(r"(PlateSliderV3|SliderSpacer|M3x20 Countersunk-1|3x7\.5 Dowel|3x33 Dowel|M3 4mm Thick Spacer)", s):
            return "carriage"
        if re.match(r"(2x2 Oblong Slider-[13]|2x1 Oblong Slider-[45])$", s): return "front_pin_sliders"
        if re.match(r"(2x2 Oblong Slider-[24]|4\.3x0 Oblong Slider-[23])$", s): return "rear_pin_sliders"
        if "Oblong Slider Trimmed" in s: return "closer_bushings"
        return "body"

    GROUP_INFO = {
        "body": "ground. A. Slider body plates and fittings, A. Handles (rigid subassembly) and A. Riser (rigid subassembly) without the limbs",
        "handle_swivel": "HandleSwivel, turns on M4x30-6 (Concentric29 + Coincident159). Inside the rigid subassembly A. Handles, yet it moved 0.85 mm between the Load and Preload solves",
        "carriage": "PlateSliderV3 pair, spacer, rear pin (3x33 Dowel-2), front pin (3x33 Dowel-1), closer-rod stubs (3x7.5), clip spacers",
        "front_pin_sliders": "stadium sliders on the front pin; turn about it to follow the front slot",
        "rear_pin_sliders": "stadium sliders on the rear pin; follow the straight rear slot",
        "closer_bushings": "trimmed sliders on the closer-rod stubs (Parallel14 keeps them square to A. Slider)",
        "nut": "NutV2, revolute about the Ø3 pivot at B(-185.99, 16.0); free in the CAD (no driving mate)",
        "sear": "Sear, revolute at B(-195.09, 14.31); free in the CAD",
        "trigger": "TriggerLeft + TriggerRight + their screws, revolute at B(-215.89, 6.0); free in the CAD",
        "lever": "A. Arm PlateArm pair + ArmSpacer + pins, revolute at B(-229.89, 6.0)",
        "midarm": "PlateMidarmV2 pair, links the lever crank pin to the rear pin",
        "cam_left": "LeftCam (+Y side), turns on the 6X25 axle relative to its limb tip",
        "limb_tip_left": "A. Cam-1 axle, limb clamps and hardware; moves with the limb tip",
        "cam_right": "MirrorLeftCam (-Y side)",
        "limb_tip_right": "MirrorA. Cam-3 axle, clamps and hardware",
        "limbs_Load": "four 25mm Limb parts, shape of the Load configuration (deformable: one part per configuration)",
        "limbs_Preload": "four 25mm Limb Preload parts, shape of the Preload configuration",
        "strings_Load": "virtual in-context string parts of the Load configuration (in-place mated)",
        "strings_Preload": "virtual in-context string parts of the Preload configuration (fixed)",
    }
    groups = {}
    for n in names:
        g = group_of(n)
        if g:
            groups.setdefault(g, []).append(n)

    # mates crossing groups = the joints
    inst = {}
    for c in L["components"]:
        if c["doc_type"] == 2:
            inst.setdefault(Path(c["path"]).stem, []).append(c["name"])
    frame_group = {"A. Slider-1": "body", "A. Handles-1": "body", "A. Riser-1": "body", "PX2": "body",
                   "A. Cam-1": "limb_tip_left", "MirrorA. Cam-3": "limb_tip_right", "A. Arm-1": "A. Arm frame (plane only)"}
    joints, intra, supp_mates = [], [], []
    for doc, mates in MG.items():
        prefixes = [""] if doc == "PX2" else [i + "/" for i in inst.get(doc, [])]
        for pre in prefixes:
            for m in mates:
                gs = []
                for cn in m["comps"]:
                    if cn is None:
                        continue
                    full = pre + cn
                    if full.rstrip("/") + "" in frame_group and full not in Lc:
                        gs.append(frame_group[full])
                    elif cn == doc or (pre and cn == pre[:-1].rsplit("-", 1)[0]):
                        gs.append(frame_group.get(pre[:-1], pre[:-1]))
                    else:
                        gs.append(group_of(full) or frame_group.get(full, full))
                rec = {"assembly": doc, "instance": pre[:-1] or "PX2", "mate": m["mate"], "type": m["type"],
                       "components": m["comps"], "groups": gs}
                if m["suppressed"]:
                    rec["suppressed_in_Load"] = True
                    rec["state_in_Preload"] = "not read (the mate graph was read with Load active)"
                    absent = [pre + cn for cn in m["comps"] if cn and pre + cn not in Lc and cn not in (doc, "PX2")
                              and pre + cn not in frame_group]
                    if absent:
                        rec["components_not_in_PX2"] = absent
                    supp_mates.append(rec)
                elif m["type"] == "MateInPlace":
                    rec["note"] = "InPlace mate: entities not readable through IMate2"
                    joints.append(rec)
                elif len(set(gs)) > 1:
                    joints.append(rec)
                else:
                    intra.append(rec)

    # motion check: within a group the relative pose must be the same in Load and Preload (both in B)
    motion = {}
    for g, mem in groups.items():
        live = [n for n in mem if Lc[n]["T"] and Pc[n]["T"] and Lc[n]["suppression"] != 0 and Pc[n]["suppression"] != 0]
        if len(live) < 1:
            motion[g] = {"note": "not resolved in both configurations"}
            continue
        cand = [n for n in live if not AXISYM.search(n) and not Lc[n]["hidden"]] or live
        ref = max(cand, key=lambda n: Lc[n].get("mass_kg", 0))
        X = np.linalg.inv(M4(Lc[ref]["T"])) @ M4(Pc[ref]["T"]) @ C_P  # Load->Preload motion of the group reference
        worst = (0.0, None)
        for n in live:
            pred = M4(Lc[n]["T"]) @ X
            act = M4(Pc[n]["T"]) @ C_P
            if AXISYM.search(n):  # spin about the own axis is free: compare origin and axis direction only
                dev = float(np.linalg.norm(pred[3, :3] - act[3, :3]))
            else:
                # max displacement of the part's mesh bounding box corners
                tri = read_stl(MESH / MI[mesh_key(n)]["file"]).reshape(-1, 3)
                lo, hi = tri.min(0), tri.max(0)
                corners = np.array([[x, y, z, 1] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
                dev = float(np.abs(corners @ pred - corners @ act).max())
            if dev > worst[0]:
                worst = (dev, n)
        Xd = X[3, :3]
        ang = math.degrees(math.acos(max(-1, min(1, (np.trace(X[:3, :3]) - 1) / 2))))
        motion[g] = {"reference": ref, "Load_to_Preload_translation_of_ref_origin_mm": round(float(np.linalg.norm(Xd)), 3),
                     "Load_to_Preload_rotation_deg": round(ang, 3), "max_member_deviation_mm": round(worst[0], 4),
                     "worst_member": worst[1]}
    checks["group_motion_consistency"] = motion

    # ---------------- mass properties + mesh cross-check ----------------
    sign_votes = {"tensor(-Ixy)": 0, "plus(+Ixy)": 0}
    rows, preload_rows, mesh_chk = {}, {}, []

    def entry(c, A_B, cfg):
        I = np.array(c["I_com"]).reshape(3, 3) * 1e9
        com = (np.append(np.array(c["com_m"]) * 1000, 1) @ (C_P if cfg == "Preload" else np.eye(4)))[:3]
        if cfg == "Preload":
            Rc = C_P[:3, :3]
            I = Rc.T @ I @ Rc
        mat = c.get("material")
        return {"mass_g": round(c["mass_kg"] * 1000, 6), "com_B_mm": [round(float(v), 5) for v in com],
                "inertia_com_B_gmm2": None if I is None else I.tolist(),
                "material": mat[0] if isinstance(mat, list) and mat and mat[0] else None,
                "material_db": mat[1] if isinstance(mat, list) and len(mat) > 1 else None,
                "density_g_cm3": round(c["density"] / 1000, 6), "volume_mm3": round(c["volume_m3"] * 1e9, 4)}

    raw_sign = None
    for cfg, comps in (("Load", L["components"]), ("Preload", P["components"])):
        for c in comps:
            n = c["name"]
            if kind_of(n) != "part" or c["suppression"] == 0 or "mass_kg" not in c:
                continue
            tri = read_stl(MESH / MI[mesh_key(n)]["file"])
            V, cen, Cc = mesh_props(tri)
            A = M4(c["T"])  # the configuration's own world; the SolidWorks values below are in the same world
            R = A[:3, :3]
            cenB = cen @ R + A[3, :3]
            rho = c["density"] * 1e-6  # g/mm^3
            It = R.T @ tensor_from_cov(Cc) @ R * rho  # tensor convention, g mm^2
            Isw = np.array(c["I_com"]).reshape(3, 3) * 1e9
            off = ~np.eye(3, dtype=bool)
            if np.abs(It[off]).max() > 1e-3 * np.abs(np.diag(It)).max():
                e_t = np.abs(Isw[off] - It[off]).max()
                e_p = np.abs(Isw[off] + It[off]).max()
                sign_votes["tensor(-Ixy)" if e_t < e_p else "plus(+Ixy)"] += 1
            mesh_chk.append({"component": n, "configuration": cfg, "mesh": MI[mesh_key(n)]["file"],
                             "sw_volume_mm3": c["volume_m3"] * 1e9, "mesh_volume_mm3": V,
                             "dV_pct": (V / (c["volume_m3"] * 1e9) - 1) * 100,
                             "dCoM_mm": float(np.linalg.norm(cenB - np.array(c["com_m"]) * 1000)),
                             "_It": It, "_Isw": Isw})
    raw_sign = "plus(+Ixy)" if sign_votes["plus(+Ixy)"] > sign_votes["tensor(-Ixy)"] else "tensor(-Ixy)"
    flip = np.where(np.eye(3, dtype=bool), 1.0, -1.0) if raw_sign == "plus(+Ixy)" else np.ones((3, 3))
    for m in mesh_chk:
        Isw = m.pop("_Isw") * flip
        It = m.pop("_It")
        m["dI_rel_pct"] = float(np.abs(Isw - It).max() / np.abs(np.diag(Isw)).max() * 100)

    def props(c, cfg):
        """Unrounded (mass g, CoM in B mm, inertia tensor about the CoM on B axes g mm^2) of a raw SolidWorks row."""
        I = np.array(c["I_com"]).reshape(3, 3) * 1e9 * flip
        com = (np.append(np.array(c["com_m"]) * 1000, 1) @ (C_P if cfg == "Preload" else np.eye(4)))[:3]
        if cfg == "Preload":
            Rc = C_P[:3, :3]
            I = Rc.T @ I @ Rc
        return c["mass_kg"] * 1000, com, I

    def compose(items):
        """Rigid sum of (mass, CoM, inertia about own CoM): parallel-axis theorem."""
        m = sum(i[0] for i in items)
        com = sum(i[0] * i[1] for i in items) / m
        I = np.zeros((3, 3))
        for mi, ci, Ii in items:
            d = ci - com
            I += Ii + mi * (d @ d * np.eye(3) - np.outer(d, d))
        return m, com, I

    def agg_fields(m, com, I):
        return {"mass_g": round(float(m), 6), "com_B_mm": [round(float(v), 5) for v in com],
                "inertia_com_B_gmm2": [[float(f"{v:.6g}") for v in r] for r in np.asarray(I)]}

    def aggregate(prefix, cfg, with_hidden):
        """Compose the resolved child parts of a subassembly ('' = the whole of PX2) in one configuration."""
        src = Lc if cfg == "Load" else Pc
        mem = [n for n in names if n.startswith(prefix) and kind_of(n) == "part" and resolved(n, cfg)
               and "mass_kg" in src[n] and (with_hidden or not hidden(n, cfg))]
        m, com, I = compose([props(src[n], cfg) for n in mem])
        return m, com, I, sum(src[n]["volume_m3"] for n in mem) * 1e9, mem

    def finish(c, cfg):
        e = entry(c, None, cfg)
        I = props(c, cfg)[2]
        e["inertia_com_B_gmm2"] = [[float(f"{v:.6g}") for v in r] for r in I]
        return e

    hidden_reason = {
        "A. Handles-1/HandleStock-1": "master-model stock body for the handle parts (derived parts are separate components): not a physical part, counting it double-counts the handles",
        "A. Handles-1/BoltSpring-1": "hidden in the CAD; material 6061-T6 assigned to a part named BoltSpring",
        "A. Slider-1/IgliCoating-5": "hidden in the CAD; mated to SliderBody_MidPlateV2-1 like the visible IgliCoating-1/-7 on the other plates",
        "A. Slider-1/IgliCoating-6": "hidden in the CAD; mated to MirrorSliderBody_OutPlateV2-2",
    }
    AGG_NOTE = ("composed here from the child parts that count as physical (in_physical_total), parallel-axis theorem; "
                "hidden children are excluded, so the top-level rows sum to __assembly__.mass_g")
    comp_chk = []

    def assembly_row(n, cfg):
        """mass_g / com / inertia = physical (visible) content. The SolidWorks row, which counts hidden children, goes under including_hidden."""
        m, com, I, vol, mem = aggregate(n + "/", cfg, False)
        mh, comh, Ih, volh, memh = aggregate(n + "/", cfg, True)
        r = agg_fields(m, com, I)
        r.update({"material": None, "material_db": None, "density_g_cm3": round(m / vol * 1000, 6), "volume_mm3": round(vol, 4),
                  "aggregate": AGG_NOTE, "physical_child_parts": len(mem)})
        hid = sorted(set(memh) - set(mem))
        ih = agg_fields(mh, comh, Ih)
        ih.update({"volume_mm3": round(volh, 4), "hidden_children": hid, "source": "composed from all resolved child parts"})
        c = (Lc if cfg == "Load" else Pc)[n]
        if "mass_kg" in c:  # SolidWorks gave an aggregate row for this subassembly (it always counts hidden children)
            ms, coms, Is = props(c, cfg)
            comp_chk.append({"subassembly": n, "configuration": cfg,
                             "d_mass_g": float(abs(mh - ms)), "d_com_mm": float(np.linalg.norm(comh - coms)),
                             "d_inertia_rel_pct": float(np.abs(Ih - Is).max() / np.abs(np.diag(Is)).max() * 100)})
            ih = agg_fields(ms, coms, Is)
            ih.update({"volume_mm3": round(c["volume_m3"] * 1e9, 4), "hidden_children": hid,
                       "source": "SolidWorks subassembly mass properties (hidden children counted)"})
        r["including_hidden"] = ih if hid else "no hidden child: same as the values above"
        return r

    for c in L["components"]:
        n = c["name"]
        k = kind_of(n)
        base = {"file": file_of(n), "ref_config": c["ref_config"], "kind": k,
                "virtual": c["virtual"], "hidden_Load": c["hidden"], "suppressed_Load": c["suppression"] == 0,
                "group": group_of(n)}
        if k == "assembly" and c["suppression"] != 0:
            base.update(assembly_row(n, "Load"))
        elif c["suppression"] != 0 and "mass_kg" in c:
            base.update(finish(c, "Load"))
        else:
            base.update({"mass_g": None, "note": ("suppressed in Load; see mass_properties_preload.json" if resolved(n, "Preload")
                                                  else "suppressed in Load and in Preload: no mass properties") if c["suppression"] == 0 else None})
        base["in_physical_total"] = bool(k == "part" and c["suppression"] != 0 and not c["hidden"])
        if n in hidden_reason:
            base["hidden_reason"] = hidden_reason[n]
        rows[n] = base
    for c in P["components"]:
        n = c["name"]
        k = kind_of(n)
        r = {"file": file_of(n), "ref_config": c["ref_config"], "kind": k, "virtual": Lc[n]["virtual"],
             "suppressed_Preload": c["suppression"] == 0, "hidden_Preload": c["hidden"], "group": group_of(n)}
        if k == "assembly" and c["suppression"] != 0:
            r.update(assembly_row(n, "Preload"))
        elif c["suppression"] != 0 and "mass_kg" in c:
            r.update(finish(c, "Preload"))
        else:
            r["mass_g"] = None
        r["in_physical_total"] = bool(k == "part" and c["suppression"] != 0 and not c["hidden"])
        if n in hidden_reason:
            r["hidden_reason"] = hidden_reason[n]
        preload_rows[n] = r

    # whole-assembly aggregates, visible-only and with hidden, both configurations
    asm = {}
    for cfg in ("Load", "Preload"):
        m, com, I, vol, mem = aggregate("", cfg, False)
        mh, comh, Ih, volh, memh = aggregate("", cfg, True)
        asm[cfg] = {"vis": (m, com, I), "all": (mh, comh, Ih), "n_vis": len(mem), "n_all": len(memh)}
    sw_com_all_L = np.array(L["assembly"]["com_m"]) * 1000
    sw_I_all_L = np.array(L["assembly"]["I_com"]).reshape(3, 3) * 1e9 * flip
    sw_com_vis_P = (np.append(np.array(P["assembly"]["com_m"]) * 1000, 1) @ C_P)[:3]
    AUD_COM_VIS_L = np.array([-229.2497, 0.4083, 1.1286])  # SolidWorks read by the auditor, ops/audits/CAD-01.1.md finding 2
    top = [n for n in names if "/" not in n]
    sub = {"rows_compared": len(comp_chk), "max_d_mass_g": max(x["d_mass_g"] for x in comp_chk),
           "max_d_com_mm": max(x["d_com_mm"] for x in comp_chk),
           "max_d_inertia_rel_pct": max(x["d_inertia_rel_pct"] for x in comp_chk), "rows": comp_chk}
    a = {
        "method": "subassembly and assembly aggregates are composed from the child parts (parallel-axis theorem), then compared with every SolidWorks aggregate available",
        "subassembly_including_hidden_vs_SolidWorks_row": sub,
        "assembly_Load_including_hidden_vs_SolidWorks": {
            "d_mass_g": float(abs(asm["Load"]["all"][0] - L["assembly"]["mass_kg"] * 1000)),
            "d_com_mm": float(np.linalg.norm(asm["Load"]["all"][1] - sw_com_all_L)),
            "d_inertia_rel_pct": float(np.abs(asm["Load"]["all"][2] - sw_I_all_L).max() / np.abs(np.diag(sw_I_all_L)).max() * 100)},
        "assembly_Load_visible_vs_SolidWorks": {
            "d_mass_g": float(abs(asm["Load"]["vis"][0] - L["assembly"]["mass_kg_visible_only"] * 1000)),
            "com_composed_B_mm": [round(float(v), 4) for v in asm["Load"]["vis"][1]],
            "com_SolidWorks_read_by_auditor_B_mm": AUD_COM_VIS_L.tolist(),
            "d_com_mm": float(np.linalg.norm(asm["Load"]["vis"][1] - AUD_COM_VIS_L)),
            "note": "the builder's Load read holds the visible-only mass but not the visible-only CoM; the CoM reference is the auditor's own SolidWorks read (4 decimals), ops/audits/CAD-01.1.md"},
        "assembly_Preload_visible_vs_SolidWorks": {
            "d_mass_g": float(abs(asm["Preload"]["vis"][0] - P["assembly"]["mass_kg_visible_only"] * 1000)),
            "com_composed_B_mm": [round(float(v), 4) for v in asm["Preload"]["vis"][1]],
            "com_SolidWorks_B_mm": [round(float(v), 4) for v in sw_com_vis_P],
            "d_com_mm": float(np.linalg.norm(asm["Preload"]["vis"][1] - sw_com_vis_P))},
        "top_level_rows_sum_g": {"Load": round(sum(rows[n]["mass_g"] or 0 for n in top), 4),
                                 "Preload": round(sum(preload_rows[n]["mass_g"] or 0 for n in top), 4)},
    }
    a["pass"] = bool(sub["max_d_mass_g"] < 1e-3 and sub["max_d_com_mm"] < 1e-3 and sub["max_d_inertia_rel_pct"] < 0.01
                     and a["assembly_Load_including_hidden_vs_SolidWorks"]["d_mass_g"] < 1e-3
                     and a["assembly_Load_including_hidden_vs_SolidWorks"]["d_com_mm"] < 1e-3
                     and a["assembly_Load_including_hidden_vs_SolidWorks"]["d_inertia_rel_pct"] < 0.01
                     and a["assembly_Load_visible_vs_SolidWorks"]["d_mass_g"] < 1e-3
                     and a["assembly_Load_visible_vs_SolidWorks"]["d_com_mm"] < 1e-3
                     and a["assembly_Preload_visible_vs_SolidWorks"]["d_mass_g"] < 1e-3
                     and a["assembly_Preload_visible_vs_SolidWorks"]["d_com_mm"] < 1e-3
                     and abs(a["top_level_rows_sum_g"]["Load"] - L["assembly"]["mass_kg_visible_only"] * 1000) < 1e-3
                     and abs(a["top_level_rows_sum_g"]["Preload"] - P["assembly"]["mass_kg_visible_only"] * 1000) < 1e-3)
    checks["aggregates"] = a

    parts_vis = [r for r in rows.values() if r["in_physical_total"]]
    parts_all = [r for r in rows.values() if r["kind"] == "part" and not r["suppressed_Load"]]
    asm_vis = L["assembly"]["mass_kg_visible_only"] * 1000
    asm_all = L["assembly"]["mass_kg"] * 1000
    s_vis = sum(r["mass_g"] for r in parts_vis)
    s_all = sum(r["mass_g"] for r in parts_all)
    # independent: density x volume per part, and density x mesh volume
    dv = [abs(r["density_g_cm3"] * r["volume_mm3"] / 1000 - r["mass_g"]) / r["mass_g"] for r in parts_all]
    mv = {m["component"]: m for m in mesh_chk}
    s_mesh = sum(rows[k]["density_g_cm3"] / 1000 * mv[k]["mesh_volume_mm3"] for k in rows if rows[k]["in_physical_total"])
    checks["mass_sum"] = {
        "assembly_mass_g_SolidWorks_default (hidden components excluded)": round(asm_vis, 4),
        "sum_of_visible_parts_g": round(s_vis, 4), "diff_pct": round((s_vis / asm_vis - 1) * 100, 6),
        "assembly_mass_g_including_hidden": round(asm_all, 4), "sum_of_all_resolved_parts_g": round(s_all, 4),
        "diff_including_hidden_pct": round((s_all / asm_all - 1) * 100, 6),
        "independent_sum_density_x_mesh_volume_g": round(s_mesh, 4),
        "independent_diff_pct": round((s_mesh / asm_vis - 1) * 100, 4),
        "max_rel_err_mass_vs_density_x_volume": max(dv),
        "pass_1pct": abs(s_vis / asm_vis - 1) < 0.01 and abs(s_mesh / asm_vis - 1) < 0.01,
    }
    def mesh_summary(ms):
        return {"parts_checked": len(ms), "max_abs_dV_pct": max(abs(m["dV_pct"]) for m in ms),
                "max_dCoM_mm": max(m["dCoM_mm"] for m in ms), "max_dI_rel_pct": max(m["dI_rel_pct"] for m in ms)}
    by_file = {}
    for m in mesh_chk:
        w = by_file.setdefault(m["mesh"], {"mesh": m["mesh"], "instances": 0, "max_abs_dV_pct": 0.0, "max_dCoM_mm": 0.0, "max_dI_rel_pct": 0.0})
        w["instances"] += 1
        w["max_abs_dV_pct"] = max(w["max_abs_dV_pct"], abs(m["dV_pct"]))
        w["max_dCoM_mm"] = max(w["max_dCoM_mm"], m["dCoM_mm"])
        w["max_dI_rel_pct"] = max(w["max_dI_rel_pct"], m["dI_rel_pct"])
    checks["mesh_vs_solidworks"] = {
        "scope": "every part instance resolved in Load, and every part instance resolved in Preload, each against the SolidWorks mass properties read in that configuration",
        **mesh_summary(mesh_chk),
        "Load": mesh_summary([m for m in mesh_chk if m["configuration"] == "Load"]),
        "Preload": mesh_summary([m for m in mesh_chk if m["configuration"] == "Preload"]),
        "Preload_only_parts": [m for m in mesh_chk if m["configuration"] == "Preload" and not resolved(m["component"], "Load")],
        "mesh_files_checked": len(by_file),
        "mesh_files_over_1pct_volume": sorted((w for w in by_file.values() if w["max_abs_dV_pct"] > 1.0), key=lambda w: -w["max_abs_dV_pct"]),
        "worst_dV": sorted(mesh_chk, key=lambda m: -abs(m["dV_pct"]))[:8],
        "inertia_sign": f"SolidWorks GetMomentOfInertia(0) off-diagonals are {raw_sign}; votes {sign_votes} (Load and Preload instances). "
                        "Exported values are converted to the tensor convention (off-diagonal = -integral xy dm).",
    }
    # Preload string position vs cams (B)
    def bbox_B(n, cfg):
        c = (Lc if cfg == "Load" else Pc)[n]
        v = read_stl(MESH / MI[mesh_key(n)]["file"]).reshape(-1, 3)
        v = np.c_[v, np.ones(len(v))] @ M4(c["T"]) @ (C_P if cfg == "Preload" else np.eye(4))
        return v[:, :3]
    sv = {}
    for cfg, sname in (("Load", "LoadPrimaryString^PX2-1"), ("Preload", "PreloadPrimaryString^PX2-1")):
        s = bbox_B(sname, cfg)
        cam = bbox_B("A. Cam-1/LeftCam-1", cfg)
        d = np.min([np.min(np.linalg.norm(cam[::7] - p, axis=1)) for p in s[::5]])
        sv[cfg] = {"string": sname, "string_bbox_B_min": s.min(0).round(2).tolist(), "string_bbox_B_max": s.max(0).round(2).tolist(),
                   "LeftCam_bbox_B_min": cam.min(0).round(2).tolist(), "LeftCam_bbox_B_max": cam.max(0).round(2).tolist(),
                   "min_vertex_distance_string_to_LeftCam_mm": round(float(d), 2)}
    checks["strings_vs_cams"] = sv

    # ---------------- write ----------------
    # Provenance (audit CAD-01.2 finding 1). The twin's labels are assumed / simulated / measured, and `measured` is
    # reserved for physical measurements. Nothing in this pack is one.
    PROV = {"geometry": "CAD",
            "mass_com_inertia": "assumed",
            "density": "assumed",
            "material_assignment": "CAD, not confirmed",
            "measured_values_in_pack": 0,
            "text": "Geometry (poses, volumes, meshes, landmark positions, mates) is read from the SolidWorks model: the CadSnapshot layer, "
                    "nominal design geometry, not an as-built part. Masses, centres of mass and inertias are `assumed`: CAD volume x a "
                    "material-database density, with the material the CAD happens to assign, which nobody has confirmed "
                    "(the latch parts carry 6061-T6 in the CAD while the twin uses 7075 / steel). Nothing in this pack is a physical "
                    "measurement and no value from it may be carried as `measured`."}
    src = {"assembly": "OneDrive\\PX2\\Assemblies\\PX2.SLDASM", "assembly_file_mtime": "2026-11-30T07:04:33 (unchanged by this read)",
           "read": "2026-11-30, CAD lane, task CAD-01, SolidWorks 2025 (33.5.0) API, read-only (no save; Preload switch discarded by close-without-save, Load pose re-verified identical: max |dT| 0)",
           "provenance": PROV}
    mp = {"format": "CAD-1796069835 (BAL) layout; values in Load configuration, frame B", "units": {"mass": "g", "length": "mm", "inertia": "g*mm^2", "density": "g/cm^3"},
          "source": src, "inertia_convention": "tensor about the CoM, B axes; off-diagonal = -integral(x*y) dm",
          "__assembly__": {"mass_g": round(asm_vis, 4), "definition": "SolidWorks assembly mass with hidden components excluded (SolidWorks default); = sum of components with in_physical_total",
                           **{k: v for k, v in agg_fields(*asm["Load"]["vis"]).items() if k != "mass_g"},
                           "com_and_inertia": "composed from the " + str(asm["Load"]["n_vis"]) + " parts with in_physical_total (parallel-axis theorem); see checks.json aggregates",
                           "including_hidden": {**agg_fields(asm_all, sw_com_all_L, sw_I_all_L),
                                                "source": "SolidWorks assembly mass properties with hidden components counted: includes HandleStock (171.3 g master-model body), BoltSpring, IgliCoating-5/-6. Not the bow."}},
          "subassembly_rows": "kind 'assembly': mass_g, com_B_mm and inertia_com_B_gmm2 are the physical content (hidden children excluded). The SolidWorks row with hidden children is under including_hidden.",
          "components": rows}
    (ROOT / "mass_properties.json").write_text(json.dumps(mp, indent=1), encoding="utf-8")
    mpp = {"format": "same fields as mass_properties.json, Preload configuration as solved on open, expressed in B (see manifest frames.Preload)",
           "source": src, "units": {"mass": "g", "length": "mm", "inertia": "g*mm^2", "density": "g/cm^3"},
           "inertia_convention": "tensor about the CoM, B axes; off-diagonal = -integral(x*y) dm",
           "__assembly__": {"mass_g": round(P["assembly"]["mass_kg_visible_only"] * 1000, 4),
                            "definition": "SolidWorks assembly mass in Preload with hidden components excluded; = sum of components with in_physical_total",
                            **{k: v for k, v in agg_fields(*asm["Preload"]["vis"]).items() if k != "mass_g"},
                            "com_and_inertia": "composed from the " + str(asm["Preload"]["n_vis"]) + " parts with in_physical_total; the CoM matches the SolidWorks Preload read (checks.json aggregates)",
                            "including_hidden": {**agg_fields(*asm["Preload"]["all"]), "source": "composed from all resolved parts (no SolidWorks read with hidden counted exists for Preload)"}},
           "subassembly_rows": "as in mass_properties.json; every subassembly aggregate in this file is composed from the child parts (SolidWorks subassembly rows were not read in Preload)",
           "components": preload_rows}
    (ROOT / "mass_properties_preload.json").write_text(json.dumps(mpp, indent=1), encoding="utf-8")

    tr = {}
    for n in names:
        key = mesh_key(n)
        t = {"group": group_of(n), "kind": kind_of(n), "mesh": f"meshes/{MI[key]['file']}" if key in MI else None,
             "Load": None if not Lc[n]["T"] else {**rt(M4(Lc[n]["T"])), "suppressed": Lc[n]["suppression"] == 0, "hidden": Lc[n]["hidden"]},
             "Preload": None if not Pc[n]["T"] else {**rt(M4(Pc[n]["T"]) @ C_P), "suppressed": Pc[n]["suppression"] == 0, "hidden": Pc[n]["hidden"],
                                                    "solved_not_saved": True}}
        tr[n] = t
    (ROOT / "transforms.json").write_text(json.dumps({
        "convention": "p_B = p_part @ R + T (row vector; R = R_rowvec reshaped 3x3 row-major; T in mm). Mesh vertices are in the part frame, mm.",
        "provenance": {"geometry": PROV["geometry"], "measured_values_in_pack": 0, "text": "Poses and meshes are read from the SolidWorks model (CadSnapshot layer, nominal design geometry). Not a physical measurement."},
        "Load": "saved pose of the Load configuration (mechanism stowed, Load string and limb parts)",
        "Preload": "pose solved by SolidWorks on activating Preload (not a saved pose; free mechanisms may drift), mapped to B with manifest frames.Preload",
        "components": tr}, indent=1), encoding="utf-8")
    (ROOT / "groups.json").write_text(json.dumps({
        "method": "rule table by component name (build_cad01.group_of), then checked: (1) every resolved part is in exactly one group; "
                  "(2) every mate active in Load is intra-group or listed as a joint between groups (mates suppressed in Load are listed apart); (3) Load->Preload motion is rigid within each group "
                  "(checks.json group_motion_consistency). The groups are the rigid links of the CAD mechanism, not a solver output.",
        "provenance": {"geometry": PROV["geometry"], "group_membership": "assumed", "measured_values_in_pack": 0,
                       "text": "Mates are read from the SolidWorks model. Group membership is a declared rule table (assumed), checked against the mates and the two poses."},
        "groups": {g: {"description": GROUP_INFO.get(g, ""), "members": sorted(m)} for g, m in sorted(groups.items())},
        "joints_configuration": "Load suppression state. The mate graph was read with the Load configuration active: joints_between_groups "
                                "and intra_group_mate_count hold the mates that are active in Load. Mates suppressed in Load are in "
                                "mates_suppressed_in_Load; their state in Preload was not read. Those that reference a part resolved only in "
                                "Preload (Concentric10, Coincident18: Limb Preload to LimbClamp) can only be active in Preload.",
        "joints_between_groups": joints, "intra_group_mate_count": len(intra),
        "mates_suppressed_in_Load": supp_mates,
        "mirrored_side": "MirrorA. Cam-3 (right, -Y) is placed by a mirror-components feature of PX2, not by mates: no PX2-level mate "
                         "references it, so limb_tip_right and cam_right have no joint to the limbs or the body in this file. Their joints are the "
                         "mirror images (plane y = 0) of the left-hand ones: limb_tip_left to limbs, cam_left to limb_tip_left. "
                         "The mates listed under instance MirrorA. Cam-3 are internal to that subassembly.",
        }, indent=1), encoding="utf-8")
    part_names = [n for n in names if kind_of(n) == "part"]
    used = {t["mesh"].split("/", 1)[1] for t in tr.values() if t["mesh"]}
    on_disk = sorted(p.name for p in MESH.glob("*.stl"))
    e = {"components_in_PX2": len(names), "mass_properties_entries": len(rows), "mass_properties_preload_entries": len(preload_rows),
         "transforms_entries": len(tr),
         "components_without_kind": [n for n in names if kind_of(n) is None],
         "scope_of_mesh_and_group_checks": "every part component, whatever its suppression state in Load or Preload",
         "part_components": len(part_names),
         "parts_resolved_in_Load": sum(resolved(n, "Load") for n in part_names),
         "parts_resolved_in_Preload": sum(resolved(n, "Preload") for n in part_names),
         "parts_resolved_in_neither": [n for n in part_names if not resolved(n, "Load") and not resolved(n, "Preload")],
         "parts_without_mesh": [n for n in part_names if not tr[n]["mesh"] or not (ROOT / tr[n]["mesh"]).is_file()],
         "parts_without_group": [n for n in part_names if not group_of(n)],
         "resolved_parts_without_mass": [f"{cfg}:{n}" for cfg, rr in (("Load", rows), ("Preload", preload_rows)) for n in part_names
                                         if resolved(n, cfg) and rr[n].get("mass_g") is None],
         "resolved_parts_without_mesh_check": sorted({f"{cfg}:{n}" for cfg in ("Load", "Preload") for n in part_names if resolved(n, cfg)}
                                                     - {f"{m['configuration']}:{m['component']}" for m in mesh_chk}),
         "mesh_files_on_disk": len(on_disk), "mesh_files_referenced": len(used),
         "mesh_files_unreferenced": [f for f in on_disk if f not in used],
         "temp_paths_in_file_field": [n for n in names if "AppData" in (rows[n]["file"] or "")]}
    e["pass"] = bool(not any(e[k] for k in ("components_without_kind", "parts_without_mesh", "parts_without_group", "resolved_parts_without_mass",
                                            "resolved_parts_without_mesh_check", "mesh_files_unreferenced", "temp_paths_in_file_field"))
                     and len(names) == len(rows) == len(preload_rows) == len(tr))
    checks["every_component_has_entry"] = e
    (ROOT / "checks.json").write_text(json.dumps(checks, indent=1, default=float), encoding="utf-8")
    man = {"id": "2026-11-30_v1", "task": "CAD-01", "source": src, "frames": frames,
           "files": {"mass_properties.json": "Load, BAL layout; subassembly rows and __assembly__ are the physical content, SolidWorks values with hidden parts under including_hidden", "mass_properties_preload.json": "Preload, same layout",
                     "transforms.json": "per component: Load and Preload pose in B, mesh file, group",
                     "groups.json": "moving-part groups, the joints between them in the Load suppression state, and the mates suppressed in Load", "checks.json": "self-checks",
                     "meshes/": "binary STL per (part file, configuration), part frame, mm, SolidWorks display tessellation",
                     "raw/": "SolidWorks reads this pack is built from"},
           "rebuild": "python data/cad_exports/tools/build_cad01.py"}
    (ROOT / "manifest.json").write_text(json.dumps(man, indent=1, default=float), encoding="utf-8")
    print(json.dumps({"frames_max_residual": frames["max_residual_mm"], "body_dev": body_dev, "mass": checks["mass_sum"],
                      "mesh": {k: v for k, v in checks["mesh_vs_solidworks"].items() if k != "worst_dV"},
                      "entries": checks["every_component_has_entry"], "strings": sv}, indent=1, default=float))
    for g, m in motion.items():
        print(g, m)
    print(json.dumps({"aggregates": {k: v for k, v in checks["aggregates"].items() if k != "subassembly_including_hidden_vs_SolidWorks_row"},
                      "sub_rows": {k: v for k, v in checks["aggregates"]["subassembly_including_hidden_vs_SolidWorks_row"].items() if k != "rows"},
                      "mesh_Preload_only": checks["mesh_vs_solidworks"]["Preload_only_parts"],
                      "mesh_over_1pct": checks["mesh_vs_solidworks"]["mesh_files_over_1pct_volume"],
                      "suppressed_mates": len(supp_mates)}, indent=1, default=float))
    failed = [k for k in ("every_component_has_entry", "aggregates") if not checks[k]["pass"]] + ([] if checks["mass_sum"]["pass_1pct"] else ["mass_sum"])
    if failed:
        raise SystemExit(f"CAD-01 pack self-check FAILED: {failed}")


if __name__ == "__main__":
    main()
