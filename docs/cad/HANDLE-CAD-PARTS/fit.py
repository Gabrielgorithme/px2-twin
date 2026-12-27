"""The CAD parts put together, handle down, key home and pulled: overlap and smallest gap of each bone with its neighbours (from the parts' fine STL). Runs outside SolidWorks."""
import json
import manifold3d as mf
import numpy as np
import trimesh
from compare import CAD, HERE, KEY, PARTS


def solid(n, move=(0, 0, 0)):
    c, _, T = PARTS[n]
    m = trimesh.load(CAD / f"{c}.stl")
    m.merge_vertices(), m.apply_transform(T), m.apply_translation(move)
    k = mf.Manifold(mf.Mesh64(np.asarray(m.vertices, float), np.asarray(m.faces, np.uint64)))
    assert k.status() == mf.Error.NoError and k.volume() > 0, (n, k.status())
    return k


out = {}
for side, link in (("Right", "right"), ("Left", "left")):
    bone = solid(f"HandleBone{side}")
    for n, mv in (("HandleKey", 0), ("HandleKey", 2.7), ("HandleKey", 5.4), ("HandleWoodMiddle", 0), ("HandleLinkShort", 0), (f"HandleLinkLong {link}", 0), ("HandleBowPiece", 0)) + ((("HandleLever", 0),) if side == "Left" else ()):
        k = solid(n, KEY * mv)
        out[f"{side.lower()} bone, {n}{' pulled %.1f' % mv if mv else ''}"] = {"overlap_mm3": round((bone ^ k).volume(), 2), "gap_mm": round(bone.min_gap(k, 3.0), 3)}
for a, b in out.items():
    print(a, b)
(HERE / "fit.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
