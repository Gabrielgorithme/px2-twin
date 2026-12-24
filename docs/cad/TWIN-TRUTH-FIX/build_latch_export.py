"""TWIN-TRUTH-FIX: the latch-only CAD export latch_contact reads, data/latch_export/<id>/ (frame B, Load, as px2.glb).

Parts saved since the 12-22 mesh set (Sear, TriggerLeft, TriggerRight, StopBlock98A) are tessellated from a STEP exported
read-only from today's file, and put where PX2.SLDASM stores them today (placements.json, Load as opened, no rebuild).
Every other part the latch reads is copied from data/meshes/px2_2026-12-22, and only if its CAD file still has the hash
that set was read from and its placement today equals the one of that read. Anything else stops the script.

    python docs/cad/TWIN-TRUTH-FIX/build_latch_export.py     (needs the CAD folder; SolidWorks only for the two inputs)
"""
import hashlib
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin import cad_stale as CS  # noqa: E402
from px2_twin.sims.latch_contact import cad_contact as CC  # noqa: E402

HERE = Path(__file__).resolve().parent
ID, BASE = "latch_2026-12-24", "px2_2026-12-22"
OUT = REPO / "data" / "latch_export" / ID
FRESH = ("Sear", "TriggerLeft", "TriggerRight", "StopBlock98A")
ASM = ("Assemblies/PX2.SLDASM", "Assemblies/A. Slider.SLDASM", "Assemblies/A. Arm.SLDASM")
TOL = (0.05, 0.5)       # tools/mesh_pipeline.py's


def step_mesh(p: Path) -> trimesh.Trimesh:
    import cascadio

    with tempfile.TemporaryDirectory() as td:
        g = Path(td) / "a.glb"
        assert cascadio.step_to_glb(str(p), str(g), tol_linear=TOL[0], tol_angular=TOL[1], merge_primitives=True) == 0
        m = trimesh.load(str(g), force="scene", process=False).to_geometry()
    m.apply_scale(1000.0)
    return m


def place(m: trimesh.Trimesh, T: list[float]) -> trimesh.Trimesh:
    m = m.copy()
    m.vertices = np.asarray(m.vertices) @ np.array(T[:9]).reshape(3, 3) + np.array(T[9:12])   # row vectors, mm
    return m


def main() -> None:
    cad = CS.cad_dir()
    der = json.loads(CS.MANIFEST.read_text(encoding="utf-8"))
    base = next(r for r in der["rows"] if r["derived"] == f"data/meshes/{BASE}")
    at_read = {s["cad"]: s["sha256"] for s in base["sources"]}
    now = json.loads((HERE / "placements.json").read_text(encoding="utf-8"))
    then = {i["name"]: i["transform"] for p in json.loads(
        (REPO / "data/cad_sync/pending/2026-12-22_resyncnext.json").read_text(encoding="utf-8"))["parts"].values() for i in p["instances"]}
    for a in ASM:
        assert CS.sha256(cad / a) == now["asm_sha"][a.split("/")[1]] == at_read[a], a
    sc = CC._scene(BASE)
    out, rows, src, moved = trimesh.Scene(), [], {}, {}
    out.graph.update(frame_to="PX2", frame_from=out.graph.base_frame)
    for node in CC.LATCH_NODES:
        part = node.split("#")[0]
        inst = {k: v for k, v in now["placements"].items() if k.startswith(("A. Slider-1/", "A. Arm-1/")) and k.split("/")[-1].rsplit("-", 1)[0] == part}
        rel = Path(next(iter(inst.values()))["path"]).relative_to(cad).as_posix()
        h = CS.sha256(cad / rel)
        for k, v in inst.items():
            d = max(np.abs(np.array(v["T"][9:]) - np.array(then[k][9:])).max(), 100 * np.abs(np.array(v["T"][:9]) - np.array(then[k][:9])).max())
            moved[k] = round(float(d), 5)
            assert d < 2e-3, (k, d)
        if part in FRESH:
            assert len(inst) == 1
            step = OUT / f"{part}.step"
            m = place(step_mesh(step), next(iter(inst.values()))["T"])
            how = f"STEP of today's file, sha256 {CS.sha256(step)}"
        else:
            assert h == at_read[rel], f"{rel} changed since {BASE}: export it"
            m, how = CC._mesh(sc, node), f"copied from data/meshes/{BASE}: same CAD file hash and placement"
        m.visual = trimesh.visual.ColorVisuals(m)
        out.add_geometry(m, node_name=node, geom_name=node, parent_node_name="PX2")
        src[rel] = h
        rows.append({"node": node, "cad": rel, "sha256": h, "how": how, "volume_mm3": round(float(m.volume), 3),
                     "bbox_B": np.round(m.bounds, 3).tolist()})
    glb = OUT / "px2.glb"
    glb.write_bytes(out.export(file_type="glb", include_normals=True))
    src.update({a: at_read[a] for a in ASM})
    (OUT / "parts.json").write_text(json.dumps({
        "id": ID, "frame": "B", "units": "mm", "pose": "Load, as PX2.SLDASM stores it", "base_set": BASE,
        "glb_sha256": hashlib.sha256(glb.read_bytes()).hexdigest(), "tessellation": {"tol_linear_mm": TOL[0], "tol_angular_rad": TOL[1]},
        "placement_change_since_base_mm": moved, "parts": rows, "sources": src}, indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in rows:
        print(r["node"], r["volume_mm3"], r["how"][:40])


if __name__ == "__main__":
    main()
