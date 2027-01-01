"""CAD-RESYNC-REAR: mesh set px2_2027-01-01_rear. Every part whose shape or place changed on 1 January (compare.json) comes from this task's assembly STEP; every other part keeps its triangles of
px2_2027-01-01_trim, paired by product and place (0.02 mm): the front screw and nut left, so some screws' numbers shift. Recipe: docs/cad/CAD-RESYNC-TRIM/mesh_set.py, facets as docs/cad/CAD-RESYNC-KNOB/mesh_set.py.
The strip (HandleSeal) is drawn as it sits in the bow, a part of the folding grip.

    python docs/cad/CAD-RESYNC-REAR/mesh_set.py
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

DAY, NEW = "2027-01-01_REAR", "px2_2027-01-01_rear"
REC = next(p for p in (cs.RECORDS / "2027-01-01_wholebow_rear.json", REPO / "data/cad_sync/pending/2027-01-01_resyncrear.json") if p.exists())
OLD = "px2_2027-01-01_trim"
CMP = json.loads((REPO / "docs/cad/CAD-RESYNC-REAR/compare.json").read_text(encoding="utf-8"))
CHANGED = (set(CMP["shape_changes"]) | {k.split("@")[0] for k in CMP["only_new"]}) - {"HandleStock"}      # the master is not drawn
FINER = {"RearLimbHolder": 0.15}                                       # rad between facets, as before; 0.5 elsewhere
FOLDING = json.loads((REPO / "data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json").read_text(encoding="utf-8"))["load_B"]["places"]
RENAME = {"HandleLinkLong_Left": "HandleLinkLong", "HandleLinkLong_Right": "HandleLinkLong", "HandleSpring_Front": "HandleSpring", "HandleSpring_Rear": "HandleSpring", "HandleSeal_InBow": "HandleSeal", "LimbCushion_Fitted": "LimbCushion"}   # the STEP adds the configuration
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
        if comp.split("/", 1)[1] in FOLDING or p["product"] in ("M6x18", "HandleSeal"):      # the folding handle's own parts: the mount and the bolt hold stay obstacles in its clearance check
            p["cad_component"] = comp.split("/", 1)[1]
        if q["material"]:
            p.update(sldmat_material=q["material"], material_provenance="measured" if p["product"].startswith("Handle") else "assumed")
    print("parts named after their CAD component, farthest centre", round(worst, 3), "mm")


def convert(step, mesh_id, out_root, *a, **k):
    import cascadio
    out = convert0(step, mesh_id, out_root, *a, **k)
    src = {}
    with tempfile.TemporaryDirectory() as td:
        for ang in sorted(set(FINER.values())):
            raw = Path(td) / f"{ang}.glb"
            assert cascadio.step_to_glb(str(step), str(raw), tol_linear=0.05, tol_angular=ang, merge_primitives=True) == 0
            src[ang] = trimesh.load(str(raw), force="scene", process=False)
    man = json.loads((out / "parts.json").read_text(encoding="utf-8"))
    base, scene = trimesh.load(out / "px2.glb", force="scene", process=False), trimesh.Scene()
    scene.graph.update(frame_to="PX2", frame_from=scene.graph.base_frame)
    groups, count = set(), {}
    old = trimesh.load(REPO / f"data/meshes/{OLD}/px2.glb", force="scene", process=False)
    left = {}
    for n in old.graph.nodes_geometry:
        left.setdefault(n.split("#")[0], []).append(n)
    renumbered = {}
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
            p["faces"] = int(len(m.faces))
        if prod not in CHANGED:
            box = m.bounds
            d, was = min((float(np.abs(old.geometry[old.graph[q][1]].bounds - box).max()), q) for q in left[prod])
            left[prod].remove(was)
            T, g = old.graph[was]
            m = old.geometry[g].copy(include_cache=True)
            assert np.array_equal(T, np.eye(4)) and d < 0.02, (n, was, d)
            if was != n:
                renumbered[n] = was
            p["faces"] = int(len(m.faces))
        m.visual = trimesh.visual.ColorVisuals(m)
        par = "PX2" if p["assembly"] == "PX2" else f"asm:{p['assembly']}"
        if par != "PX2" and par not in groups:
            scene.graph.update(frame_to=par, frame_from="PX2")
            groups.add(par)
        scene.add_geometry(m, node_name=n, geom_name=n, parent_node_name=par)
    print("renumbered (new: old)", renumbered)
    print("old parts not in this set", {k: v for k, v in left.items() if v and k not in CHANGED})
    name_parts(man, scene)
    (out / "px2.glb").write_bytes(scene.export(file_type="glb", include_normals=True))
    man["n_faces"] = sum(p["faces"] for p in man["parts"])
    man["tessellation"]["kept_from"] = {"mesh_set": OLD, "all_but": sorted(CHANGED)}
    man["tessellation"]["finer"] = json.loads((REPO / f"data/meshes/{OLD}/parts.json").read_text(encoding="utf-8"))["tessellation"]["finer"]
    (out / "parts.json").write_text(json.dumps(man, indent=1), encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    mp.convert = convert
    mm = cs.mesh_and_map(cs.read_json(REC), DAY, NEW, str(cs.EXPORTS_DIR / "2026-12-04_TWIN-13_raw" / "twin13_cams_allfaces.json"))
    print(json.dumps(mm, indent=1))
