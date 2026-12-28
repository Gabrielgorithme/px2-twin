"""CAD-RESYNC-MOUNT: mesh set px2_2026-12-27 from this task's read: every part from the new STEP except the handle, whose
nodes are carried over byte for byte from px2_2026-12-25 (its final parts are CAD-RESYNC-HANDLE's to read in; spec, "One
read-in for everything"). Nothing of the handle as first drawn enters the twin.

First the guard: with the coordinator's accept list (ACCEPT, the same names as in the handoff) applied to a scratch copy
of the reference, only handle parts may still refuse. The committed reference is not touched.

    python docs/cad/CAD-RESYNC-MOUNT/mesh_set.py            the whole set
    python docs/cad/CAD-RESYNC-MOUNT/mesh_set.py finer      the two inner plates of the finished set, drawn finer (FINER)
"""
import json
import shutil
import sys
from pathlib import Path

import trimesh

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402
from tools import mesh_pipeline as mp  # noqa: E402

DAY, OLD, NEW = "2026-12-27", "px2_2026-12-25", "px2_2026-12-27"
REC = REPO / f"data/cad_sync/pending/{DAY}_resyncmount.json"
ACCEPT = ["Tensioner", "CableKnob", "M8x12 Shoulder", "M8 Nut", "M8 Washer", "M6x20 Countersunk", "M6 Nut", "M6 Washer", "RearLimbHolder",
          "10x12 Dowel", "RiserLeft", "RiserRight", "SliderBody_MidPlateV2", "MirrorSliderBody_MidPlateV2", "IgliCoating", "BoltGuide",
          "2x1 Oblong Slider", "3x10 Dowel", "M4x14", "MirrorLimbClamp1", "SearNeedle", "PlateSliderV3", "PlateSliderV3_M"]
HANDLE = ("HandleLeft", "HandleRight", "HandleStock", "HandleMiddle", "HandleSwivel", "TopHandle", "M6x16", "M4x30")  # the old handle, kept
HANDLE_NEW = ("Handle", "4x16 Dowel", "6x20 Dowel M4 Tapped", "M3x3 SetScrew", "M3x5 SetScrew", "M4x6 FlangeButton", "M5x20 LowHead", "M6x16", "M4x30")


def is_new_handle(p):
    return p["assembly"].startswith("A. Handles") and p["product"].startswith(HANDLE_NEW)


def guard_left():
    ref, reg, rec = json.loads(cs.REFERENCE.read_text(encoding="utf-8")), cs.load_registry(), cs.read_json(REC)
    print("scratch accept:", cs.accept_parts(ref, rec, ACCEPT, "CAD-RESYNC-MOUNT (scratch dry run)", reg))
    left = sorted({f["part"] for f in cs.guard(rec["parts"], ref, reg)["findings"] if f["refuse"]})
    print("still refused:", left)
    return left


convert0 = mp.convert


def convert(step, mesh_id, out_root, *a, **k):
    out = convert0(step, mesh_id, out_root, *a, **k)
    man = json.loads((out / "parts.json").read_text(encoding="utf-8"))
    oldd = REPO / "data/meshes" / OLD
    oman = json.loads((oldd / "parts.json").read_text(encoding="utf-8"))
    sc = {n: trimesh.load(d / "px2.glb", force="scene", process=False) for n, d in (("new", out), ("old", oldd))}
    keep = [("new", p) for p in man["parts"] if not is_new_handle(p)]
    keep += [("old", p) for p in oman["parts"] if p["product"] in HANDLE]
    assert len({p["node"] for _, p in keep}) == len(keep), "node names clash"
    scene, groups = trimesh.Scene(), set()
    scene.graph.update(frame_to="PX2", frame_from=scene.graph.base_frame)
    for which, p in keep:
        T, g = sc[which].graph[p["node"]]
        m = sc[which].geometry[g].copy()
        m.apply_transform(T)
        m.visual = trimesh.visual.ColorVisuals(m)
        par = "PX2" if p["assembly"] == "PX2" else f"asm:{p['assembly']}"
        if par != "PX2" and par not in groups:
            scene.graph.update(frame_to=par, frame_from="PX2")
            groups.add(par)
        scene.add_geometry(m, node_name=p["node"], geom_name=p["node"], parent_node_name=par)
    (out / "px2.glb").write_bytes(scene.export(file_type="glb", include_normals=True))
    parts = [p for _, p in keep]
    carried = sorted(p["node"] for w, p in keep if w == "old")
    man.update(parts=parts, n_parts=len(parts), n_faces=sum(p["faces"] for p in parts), assemblies=sorted({p["assembly"] for p in parts}),
               carried_over={"from": OLD, "nodes": carried, "why": "the old handle: his CAD has the folding handle, which CAD-RESYNC-HANDLE reads in once its final parts are drawn"})
    (out / "parts.json").write_text(json.dumps(man, indent=1), encoding="utf-8", newline="\n")
    print("carried over from", OLD, carried)
    print("left out:", sorted(p["node"] for p in json.loads((out / "parts.json").read_text(encoding="utf-8"))["parts"] if is_new_handle(p) and p["node"] not in carried))
    return out


# The inner plates: the set's 0.5 rad between facets left a rounded strip at (-15.0, 6.04, 21.25) 0.11 mm off his CAD. 0.2 rad: 0.04 mm.
FINER = {"nodes": ["SliderBody_MidPlateV2#1", "MirrorSliderBody_MidPlateV2#1"], "tol_linear_mm": 0.05, "tol_angular_rad": 0.2}


def finer():
    """The FINER nodes tessellated again from the set's own assembly STEP; every other node keeps its vertices and triangles."""
    import tempfile

    import cascadio
    import numpy as np
    d = REPO / "data/meshes" / NEW
    man = json.loads((d / "parts.json").read_text(encoding="utf-8"))
    step = REPO / f"data/cad_exports/{DAY}_CAD-RESYNC-MOUNT_raw/PX2_{DAY}.STEP"
    assert mp.sha256(step) == man["source"]["sha256"]
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "raw.glb"
        assert cascadio.step_to_glb(str(step), str(raw), tol_linear=FINER["tol_linear_mm"], tol_angular=FINER["tol_angular_rad"], merge_primitives=True) == 0
        src = trimesh.load(str(raw), force="scene", process=False)
    old, out = trimesh.load(d / "px2.glb", force="scene", process=False), trimesh.Scene()
    out.graph.update(frame_to="PX2", frame_from=out.graph.base_frame)
    groups = set()
    for p in man["parts"]:
        n = p["node"]
        T, g = old.graph[n]
        m = old.geometry[g].copy()
        m.apply_transform(T)
        if n in FINER["nodes"]:
            was, (T, g) = m, src.graph[p["step_nauo"]]
            m = src.geometry[g].copy()
            m.apply_transform(T)
            m.apply_scale(1000.0)
            assert np.abs(m.bounds - was.bounds).max() < 0.01, n
            print(n, "faces", len(was.faces), "->", len(m.faces))
            p["faces"] = int(len(m.faces))
        m.visual = trimesh.visual.ColorVisuals(m)
        par = "PX2" if p["assembly"] == "PX2" else f"asm:{p['assembly']}"
        if par != "PX2" and par not in groups:
            out.graph.update(frame_to=par, frame_from="PX2")
            groups.add(par)
        out.add_geometry(m, node_name=n, geom_name=n, parent_node_name=par)
    data = out.export(file_type="glb", include_normals=True)
    new = trimesh.load(trimesh.util.wrap_as_stream(data), file_type="glb", force="scene", process=False)
    for p in man["parts"]:
        if p["node"] not in FINER["nodes"]:
            a, b = (s.geometry[s.graph[p["node"]][1]] for s in (old, new))
            assert np.array_equal(a.vertices, b.vertices) and np.array_equal(a.faces, b.faces) and np.array_equal(old.graph[p["node"]][0], new.graph[p["node"]][0]), p["node"]
    (d / "px2.glb").write_bytes(data)
    man["n_faces"] = sum(p["faces"] for p in man["parts"])
    man["tessellation"]["finer"] = FINER
    (d / "parts.json").write_text(json.dumps(man, indent=1), encoding="utf-8", newline="\n")
    mp.mirror(NEW, cs.TWIN_BUILD)
    assert not mp.mirror_differences()
    print("the other", len(man["parts"]) - len(FINER["nodes"]), "nodes unchanged; px2.glb", mp.sha256(d / "px2.glb"))


if __name__ == "__main__":
    if "finer" in sys.argv:
        finer()
        raise SystemExit(0)
    left = guard_left()
    assert all(x.split("@")[0].startswith(("Handle", *HANDLE_NEW)) for x in left), left
    if "--guard" in sys.argv:
        raise SystemExit(0)
    assert not (REPO / "data/meshes" / NEW).exists()
    mp.convert = convert
    rec = cs.read_json(REC)
    mm = cs.mesh_and_map(rec, DAY, NEW, str(cs.EXPORTS_DIR / "2026-12-04_TWIN-13_raw" / "twin13_cams_allfaces.json"))
    print(json.dumps(mm, indent=1))
