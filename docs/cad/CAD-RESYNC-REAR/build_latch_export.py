"""CAD-RESYNC-REAR (copy of CAD-RESYNC-LAST's): the latch-only CAD export latch_contact reads, data/latch_export/latch_2027-01-01_rear/, cut from today's whole
mesh set (px2_2027-01-01_rear): the nodes of cad_contact.LATCH_NODES, both closer bushings among them, in frame B, Load.
The hash of every part and of the three assemblies that place them is the one of the CAD read; the live file must still
have it.

    python docs/cad/CAD-RESYNC-REAR/build_latch_export.py     (needs the CAD folder, no SolidWorks)
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from px2_twin import cad_stale as CS  # noqa: E402
from px2_twin.sims.latch_contact import cad_contact as CC  # noqa: E402

ID, BASE, REC = "latch_2027-01-01_rear", "px2_2027-01-01_rear", "2027-01-01_wholebow_rear"
OUT = REPO / "data" / "latch_export" / ID
ASM = ("Assemblies/PX2.SLDASM", "Assemblies/A. Slider.SLDASM", "Assemblies/A. Arm.SLDASM")


def main() -> None:
    cad = CS.cad_dir()
    rec = json.loads((REPO / f"data/cad_sync/records/{REC}.json").read_text(encoding="utf-8"))
    F = {k: v["sha256"] for k, v in rec["cad_files"]["files"].items()}
    file_of = {k.split("@")[0]: v["file"] for k, v in rec["parts"].items()}
    sc = CC._scene(BASE)
    out, rows, src = trimesh.Scene(), [], {}
    out.graph.update(frame_to="PX2", frame_from=out.graph.base_frame)
    for node in CC.LATCH_NODES:
        rel = file_of[node.split("#")[0]]
        assert CS.sha256(cad / rel) == F[rel], f"{rel} changed since the read"
        m = CC._mesh(sc, node)
        m.visual = trimesh.visual.ColorVisuals(m)
        out.add_geometry(m, node_name=node, geom_name=node, parent_node_name="PX2")
        src[rel] = F[rel]
        rows.append({"node": node, "cad": rel, "sha256": F[rel], "how": f"cut from data/meshes/{BASE}", "volume_mm3": round(float(m.volume), 3),
                     "bbox_B": np.round(m.bounds, 3).tolist()})
    for a in ASM:
        assert CS.sha256(cad / a) == F[a], f"{a} changed since the read"
        src[a] = F[a]
    OUT.mkdir(parents=True, exist_ok=True)
    glb = OUT / "px2.glb"
    glb.write_bytes(out.export(file_type="glb", include_normals=True))
    base = json.loads((REPO / "data/meshes" / BASE / "parts.json").read_text(encoding="utf-8"))
    (OUT / "parts.json").write_text(json.dumps({
        "id": ID, "frame": "B", "units": "mm", "pose": "Load, as PX2.SLDASM stores it", "base_set": BASE,
        "glb_sha256": hashlib.sha256(glb.read_bytes()).hexdigest(), "tessellation": base["tessellation"],
        "parts": rows, "sources": src}, indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in rows:
        print(r["node"], r["volume_mm3"])


if __name__ == "__main__":
    main()
