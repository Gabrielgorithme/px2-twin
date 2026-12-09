"""FE-HANDLE step 1: per-part STEP -> frame-B STEP aligned on the twin GLB node, and the list of its through holes.

    python -m docs.fe.handle.prep_geom SliderBody_MidPlate2 "SliderBody_MidPlate2#1"

Tries the 24 proper axis rotations, centres the boxes, keeps the best (median and p95 surface distance printed),
writes docs/fe/inputs/<name>_frameB.step and docs/fe/handle/geom_<name>.json (volume STEP vs twin, holes in B).
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import gmsh
import numpy as np
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools.fe import twin  # noqa: E402

INP = REPO / "docs" / "fe" / "inputs"
OUT = REPO / "docs" / "fe" / "handle"


def _rotations():
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            R = np.zeros((3, 3))
            for i, (p, s) in enumerate(zip(perm, signs)):
                R[i, p] = s
            if round(np.linalg.det(R)) == 1:
                yield R


def _surface_points(step: Path, size: float = 1.2) -> np.ndarray:
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(step))
        gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", size)
        gmsh.model.mesh.generate(2)
        _, xyz, _ = gmsh.model.mesh.getNodes()
        return xyz.reshape(-1, 3)
    finally:
        gmsh.finalize()


def align(name: str, node: str) -> dict:
    src = INP / f"{name}.step"
    dst = INP / f"{name}_frameB.step"
    m = twin.part_mesh(node)
    v = np.asarray(m.vertices)
    lo_g, hi_g = m.bounds
    pts = _surface_points(src)
    best = None
    tree_g = cKDTree(v)
    for R in _rotations():
        p = pts @ R.T
        shift = 0.5 * ((lo_g - p.min(0)) + (hi_g - p.max(0)))
        pb = p + shift
        d1 = tree_g.query(pb)[0]
        d2 = cKDTree(pb).query(v)[0]
        med = float(np.median(d2))      # twin vertices -> dense STEP surface points (GLB flats have few vertices)
        p95 = float(np.percentile(d2, 95))
        if best is None or med < best[0]:
            best = (med, p95, R, shift)
    med, p95, R, shift = best
    mat = np.eye(4)
    mat[:3, :3] = R
    mat[:3, 3] = shift
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        ents = gmsh.model.occ.importShapes(str(src))
        gmsh.model.occ.synchronize()
        holes = []
        for dim, tag in gmsh.model.getEntities(2):
            if gmsh.model.getType(dim, tag) != "Cylinder":
                continue
            b = gmsh.model.getBoundingBox(dim, tag)
            ext = np.array(b[3:]) - np.array(b[:3])
            ax = int(np.argmin(np.abs(ext - ext.min())))
            others = [i for i in range(3) if i != ax]
            r = 0.5 * float(np.mean(ext[others]))
            c = R @ np.array([0.5 * (b[i] + b[i + 3]) for i in range(3)]) + shift
            ax_b = int(np.argmax(np.abs(R[:, ax])))
            area = gmsh.model.occ.getMass(dim, tag)
            holes.append(dict(tag=tag, axis="xyz"[ax_b], center=[round(float(x), 3) for x in c], r_box=round(r, 3),
                              length=round(float(ext[ax]), 3), area=round(area, 3),
                              full=bool(abs(ext[others[0]] - ext[others[1]]) < 0.02)))
        gmsh.model.occ.affineTransform(ents, mat[:3, :].ravel().tolist())
        gmsh.model.occ.synchronize()
        vol = sum(gmsh.model.occ.getMass(3, t) for _, t in gmsh.model.getEntities(3))
        gmsh.write(str(dst))
    finally:
        gmsh.finalize()
    out = dict(name=name, node=node, src=str(src.relative_to(REPO)), dst=str(dst.relative_to(REPO)),
               rotation=R.tolist(), shift=shift.round(4).tolist(), median_mm=round(med, 4), p95_mm=round(p95, 4),
               volume_step=round(vol, 1), volume_twin=round(float(abs(m.volume)), 1),
               volume_diff_pct=round(100 * (vol - abs(m.volume)) / abs(m.volume), 3),
               box_twin=[lo_g.round(3).tolist(), hi_g.round(3).tolist()], holes=holes)
    (OUT / f"geom_{name}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    o = align(sys.argv[1], sys.argv[2])
    print(f"{o['name']}: median {o['median_mm']} p95 {o['p95_mm']} mm, vol STEP {o['volume_step']} twin "
          f"{o['volume_twin']} ({o['volume_diff_pct']} %)")
    for h in o["holes"]:
        print(" ", h)
