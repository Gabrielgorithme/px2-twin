"""CAD-RESYNC-KNOB: mesh set px2_2027-01-01. What KNOB-B-CAD saved (Tensioner, CableKnob, its M6x10 screw, the two drawn Load cables) comes from this task's assembly STEP; every other part keeps its triangles of
px2_2026-12-30, after a check that no other CAD file changed (against the read of 31 December, whose files CAD-HASH-2027 showed to be the shapes of 30 December) and that each one's box is where the new STEP has it (0.02 mm): the mesher does not repeat itself, and new triangles would only move the stress pictures' points.
Facets as in docs/cad/CAD-RESYNC-BOW/mesh_set.py, whose recipe this is.

    python docs/cad/CAD-RESYNC-KNOB/mesh_set.py
"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402
from tools import mesh_pipeline as mp  # noqa: E402

DAY, NEW = "2027-01-01", "px2_2027-01-01"
REC = cs.RECORDS / f"{DAY}_resyncknob.json"
FINER = {"SliderBody_MidPlateV2": 0.2, "MirrorSliderBody_MidPlateV2": 0.2, "CableKnob": 0.15, "M6x10 Countersunk": 0.15, "RearLimbHolder": 0.15}      # rad between facets; 0.5 elsewhere
OLD, CHANGED = "px2_2026-12-30", {"Tensioner", "CableKnob", "M6x10 Countersunk", "LoadCableP_ext", "LoadCableM_ext"}
OTHER = {"A. Handles", "PreloadCableP_ext", "PreloadCableM_ext", "M8 Nut", "M8 Washer", "M8x12 Shoulder"}        # the assembly, the other configuration's cables, and what left the bow
FOLDING = json.loads((REPO / "data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json").read_text(encoding="utf-8"))["load_B"]["places"]
RENAME = {"HandleLinkLong_Left": "HandleLinkLong", "HandleLinkLong_Right": "HandleLinkLong", "HandleSpring_Front": "HandleSpring", "HandleSpring_Rear": "HandleSpring"}   # the STEP adds the configuration
convert0 = mp.convert


def name_parts(man, scene):
    """Each part's CAD component of the handle (the fold rule goes by it) and the CAD's own material for the handle and the tape: found by the nearest centre of mass in the record."""
    P, left = cs.read_json(REC)["parts"], {}
    for k, q in P.items():
        for i in q["instances"]:
            t = np.array(i["transform"])
            left.setdefault(k.split("@")[0], []).append((np.array(q["com_mm"]) @ t[:9].reshape(3, 3) + t[9:12], i["name"], q))
    worst = 0.0
    for p in man["parts"]:
        if not p["assembly"].startswith("A. Handles") and p["product"] != "IgliCoating":
            continue
        m = scene.geometry[scene.graph[p["node"]][1]]
        m = trimesh.Trimesh(m.vertices, m.faces, process=True)
        c = m.center_mass if m.is_watertight else m.bounds.mean(0)
        have = left[p["product"]]
        d, k = min((float(np.linalg.norm(q[0] - c)), k) for k, q in enumerate(have))
        _, comp, q = have.pop(k)
        worst = max(worst, d)
        if d > 0.3:
            print("  centre", round(d, 2), "mm from the CAD's:", p["node"], comp, "closed mesh" if m.is_watertight else "open mesh, box centre used")
        if comp.split("/", 1)[1] in FOLDING or p["product"] == "M6x18":      # the folding handle's own parts: the mount and the bolt hold stay obstacles in its clearance check
            p["cad_component"] = comp.split("/", 1)[1]
        if q["material"]:
            p.update(sldmat_material=q["material"], material_provenance="measured" if p["product"].startswith("Handle") else "assumed")
    print("parts named after their CAD component, farthest centre", round(worst, 3), "mm")


def convert(step, mesh_id, out_root, *a, **k):
    import cascadio
    out = convert0(step, mesh_id, out_root, *a, **k)
    man = json.loads((out / "parts.json").read_text(encoding="utf-8"))
    base, scene, src = trimesh.load(out / "px2.glb", force="scene", process=False), trimesh.Scene(), {}
    with tempfile.TemporaryDirectory() as td:
        for ang in sorted(set(FINER.values())):
            raw = Path(td) / f"{ang}.glb"
            assert cascadio.step_to_glb(str(step), str(raw), tol_linear=0.05, tol_angular=ang, merge_primitives=True) == 0
            src[ang] = trimesh.load(str(raw), force="scene", process=False)
    scene.graph.update(frame_to="PX2", frame_from=scene.graph.base_frame)
    groups, count = set(), {}
    was, now = (cs.read_json(cs.RECORDS / f)["cad_files"]["files"] for f in ("2026-12-31_sw2027.json", REC.name))
    assert {Path(k).stem for k in was.keys() | now.keys() if was.get(k, {}).get("sha256") != now.get(k, {}).get("sha256")} == CHANGED | OTHER
    old = trimesh.load(REPO / f"data/meshes/{OLD}/px2.glb", force="scene", process=False)
    for p in man["parts"]:
        T, g = base.graph[p["node"]]
        if p["product"] in RENAME:
            q = p["product"] = RENAME[p["product"]]
            count[q] = count.get(q, 0) + 1
            p.update(node=f"{q}#{count[q]}", occurrence=count[q], material_class=mp.material_for(q)[0])
        n, prod = p["node"], p["product"]
        m = base.geometry[g].copy(include_cache=True)
        assert np.array_equal(T, np.eye(4)), n
        if prod in FINER:
            box, (T, g) = m.bounds, src[FINER[prod]].graph[p["step_nauo"]]
            m = src[FINER[prod]].geometry[g].copy()
            m.apply_transform(T)
            m.apply_scale(1000.0)
            assert np.abs(m.bounds - box).max() < 0.02, n
            print(n, "faces", p["faces"], "->", len(m.faces))
            p["faces"] = int(len(m.faces))
        if prod not in CHANGED:
            (T, g), box = old.graph[n], m.bounds
            m = old.geometry[g].copy(include_cache=True)
            assert np.array_equal(T, np.eye(4)) and np.abs(m.bounds - box).max() < 0.02, (n, np.abs(m.bounds - box).max())
            p["faces"] = int(len(m.faces))
        m.visual = trimesh.visual.ColorVisuals(m)
        par = "PX2" if p["assembly"] == "PX2" else f"asm:{p['assembly']}"
        if par != "PX2" and par not in groups:
            scene.graph.update(frame_to=par, frame_from="PX2")
            groups.add(par)
        scene.add_geometry(m, node_name=n, geom_name=n, parent_node_name=par)
    name_parts(man, scene)
    (out / "px2.glb").write_bytes(scene.export(file_type="glb", include_normals=True))
    man["n_faces"] = sum(p["faces"] for p in man["parts"])
    man["tessellation"]["kept_from"] = {"mesh_set": OLD, "all_but": sorted(CHANGED)}
    man["tessellation"]["finer"] = {"tol_linear_mm": 0.05, "tol_angular_rad": FINER}
    (out / "parts.json").write_text(json.dumps(man, indent=1), encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    mp.convert = convert
    mm = cs.mesh_and_map(cs.read_json(REC), DAY, NEW, str(cs.EXPORTS_DIR / "2026-12-04_TWIN-13_raw" / "twin13_cams_allfaces.json"))
    print(json.dumps(mm, indent=1))
