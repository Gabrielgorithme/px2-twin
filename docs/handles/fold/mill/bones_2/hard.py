"""The run's own cut checker (C:/PX2work/scratch/mill_all/sim, read only) on the halves: drawn (CAD export) and new (newshape.py) -> hard.json, pictures in scratch/"""
import json
import sys
from pathlib import Path

import manifold3d as mf
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, "C:/PX2work/scratch/mill_all/sim")
import millsim as M  # noqa: E402

FILES = {"drawn right": "scratch/cad/HandleBoneRight.STL", "drawn left": "scratch/cad/HandleBoneLeft.stl", "new right": "scratch/mill_bones_2/right.stl", "new left": "scratch/mill_bones_2/left.stl"}

if __name__ == "__main__":
    f = HERE / "hard.json"
    o = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for n in sys.argv[1:] or FILES:
        m = M.load(str(ROOT / FILES[n]))
        if n.startswith("drawn"):                                        # the CAD's export has 580 000 triangles; 0.01 mm coarser
            g = mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32))).simplify(0.01).to_mesh()
            m = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts, process=False)
        flat = trimesh.triangles.area(m.triangles) < 1e-6                # slivers have no normal, the checker stops on them
        m.update_faces(~flat)
        assert np.isfinite(m.face_normals).all() and (np.linalg.norm(m.face_normals, axis=1) > 0.9).all()
        r = M.hard_spots(m, out=str(ROOT / f"scratch/hard_{n.replace(' ', '_')}.png"), name=n)
        o[n] = json.loads(json.dumps(r, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v)))
        f.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(n, json.dumps(o[n])[:2500], flush=True)
