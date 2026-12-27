"""The CAD parts put together, handle down, key home and pulled: overlap and smallest gap of each bone with its neighbours (from the parts' fine STL). Runs outside SolidWorks."""
import json
import manifold3d as mf
import numpy as np
import trimesh
from compare import CAD, HERE, KEY, PARTS, PV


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
    for n, mv in (("HandleKey", 0), ("HandleKey", 2.7), ("HandleKey", 5.4), ("HandleWoodMiddle", 0), ("HandleLinkShort", 0), (f"HandleLinkLong {link}", 0), ("HandleBowPiece", 0)) + ((("HandleLever", 0),) if side == "Left" else ()) + ((f"HandleWood{side}", 0), (f"HandleCheek{side}", 0)):
        k = solid(n, KEY * mv)
        out[f"{side.lower()} bone, {n}{' pulled %.1f' % mv if mv else ''}"] = {"overlap_mm3": round((bone ^ k).volume(), 2), "gap_mm": round(bone.min_gap(k, 3.0), 3)}
lever = solid("HandleLever")
for a in range(0, 40, 4):                                          # the lever's whole swing in its room
    k = lever.transform(trimesh.transformations.rotation_matrix(np.radians(-a), [0, 1, 0], PV)[:3])
    for n in ("HandleBoneLeft", "HandleWoodLeft"):
        b = out.setdefault(f"{n}, HandleLever turned 0 to 36 degrees", {"overlap_mm3": 0.0, "gap_mm": 9.0})
        m = solid(n)
        b["overlap_mm3"], b["gap_mm"] = max(b["overlap_mm3"], round((m ^ k).volume(), 2)), min(b["gap_mm"], round(m.min_gap(k, 3.0), 3))
for a, b in out.items():
    print(a, b)
(HERE / "fit.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
