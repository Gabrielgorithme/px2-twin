"""CAD-SYNC2 phase 2: the new mesh set px2_2026-12-12 checked by numbers against the CAD read and the old set.

    python docs/cad/CAD-SYNC2/phase2_mesh_checks.py

Per node of the GLB (frame B, mm): closed-mesh volume vs the CAD volume of the sync2 record, and vs the same node in
px2_2026-12-07_final; the left / right cam plane tilt (normal of the cam's largest flat faces vs +Z); the CableKnob
centres vs CAD-STR's Path_EyeKnob centres (TWIN-FIX4 draws the knob eye from those). Read-only. Prints JSON.
"""
import json
from pathlib import Path

import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[3]
NEW, OLD = "px2_2026-12-12", "px2_2026-12-07_final"


def nodes(mesh_id):
    sc = trimesh.load(REPO / "data" / "meshes" / mesh_id / "px2.glb", force="scene", process=False)
    out = {}
    for name in sc.graph.nodes_geometry:
        T, g = sc.graph[name]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        out[name] = m
    return out


def vol(m):
    return float(abs(m.volume))


def tilt_deg(m):
    """Angle between +Z and the area-weighted normal of the faces whose normal is within 20 deg of +-Z."""
    n, a = m.face_normals, m.area_faces
    sel = np.abs(n[:, 2]) > np.cos(np.radians(20))
    v = (n[sel] * np.sign(n[sel][:, 2:3]) * a[sel, None]).sum(0)
    v /= np.linalg.norm(v)
    return float(np.degrees(np.arccos(min(1.0, v[2]))))


def main():
    rec = json.loads((REPO / "data/cad_sync/records/2026-12-12_sync2.json").read_text(encoding="utf-8"))["parts"]
    A, B = nodes(OLD), nodes(NEW)
    out = {"volumes_mm3": {}}
    for node in ["PlateMidarmV2#1", "PlateMidarmV2_M#1", "HandleLeft#1", "HandleRight#1", "Tensioner#1",
                 "TriggerReleaseBlock#1", "TopCylLimbRetainer#1", "BottomCylLimbRetainer#1", "BoltGuide#1",
                 "3x27 Dowel#1", "Bolt_B250_B250#1", "BoltFletch#1", "LeftCam#1", "MirrorLeftCam#1"]:
        prod = node.split("#")[0]
        cad = next((v for k, v in rec.items() if k.replace("@", "_") == prod), None)
        row = {"mesh_new": round(vol(B[node]), 2) if node in B else None,
               "mesh_old": round(vol(A[node]), 2) if node in A else None,
               "cad_new": cad["volume_mm3"] if cad else None, "watertight_new": bool(B[node].is_watertight) if node in B else None}
        if row["mesh_new"] and row["cad_new"]:
            row["mesh_vs_cad_pct"] = round(100 * (row["mesh_new"] / row["cad_new"] - 1), 3)
        if row["mesh_new"] and row["mesh_old"]:
            row["new_minus_old"] = round(row["mesh_new"] - row["mesh_old"], 2)
        out["volumes_mm3"][node] = row
    out["cam_tilt_deg"] = {k: round(tilt_deg(B[k]), 4) for k in ("LeftCam#1", "MirrorLeftCam#1")}
    out["cam_tilt_deg_old"] = {k: round(tilt_deg(A[k]), 4) for k in ("LeftCam#1", "MirrorLeftCam#1")}
    sg = json.loads((REPO / "docs/cad/CAD-STR/string_geometry.json").read_text(encoding="utf-8"))
    knobs = {}
    for k in ("CableKnob#1", "CableKnob#2"):
        lo, hi = B[k].bounds
        knobs[k] = {"bbox_centre_B": [round(float(x), 4) for x in (lo + hi) / 2], "z": [round(float(lo[2]), 3), round(float(hi[2]), 3)],
                    "moved_vs_old_mm": round(float(np.abs(B[k].bounds - A[k].bounds).max()), 4)}
    for k, cab in (("CableKnob#1", "LoadCableP_ext#1"), ("CableKnob#2", "LoadCableM_ext#1")):
        lo, hi = B[k].bounds
        c = (lo + hi) / 2
        v = B[cab].vertices
        r = np.hypot(v[:, 0] - c[0], v[:, 1] - c[1])
        near = (r < 10.0) & (np.abs(v[:, 2] - c[2]) < 3.0)
        rn = r[near]
        # cord centre radius: midway between the inner and outer wall of the loop round the knob
        knobs[k]["cable"] = cab
        knobs[k]["cable_vertices_near_knob"] = int(near.sum())
        knobs[k]["cable_r_min_max_mm"] = [round(float(rn.min()), 3), round(float(rn.max()), 3)] if near.any() else None
        knobs[k]["cable_z_min_max_mm"] = [round(float(v[near, 2].min()), 3), round(float(v[near, 2].max()), 3)] if near.any() else None
    out["knobs"] = knobs
    out["cad_str_knobs"] = sg["knobs"]
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
