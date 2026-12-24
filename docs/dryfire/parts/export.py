"""DRYFIRE-PARTS: the picked shapes as STEP, in his parts' own frames, for DRYFIRE-PARTS-CAD and the clearance check.

    python -m docs.dryfire.parts.export      -> Tensioner_dp.step, CableKnob_dp.step, export.json"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import trimesh

from docs.dryfire.parts import geom as G
from docs.dryfire.parts.tens import CASES, D, GAP, PICK, SCREW, joint

HERE = Path(__file__).resolve().parent


def mesh_volume(gmsh):
    """Volume inside a fine surface mesh: OpenCASCADE's own volume of these trimmed faces is off by up to 30 mm3."""
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.6)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24)
    gmsh.model.mesh.generate(2)
    tag, x, _ = gmsh.model.mesh.getNodes()
    at = np.zeros((int(tag.max()) + 1, 3))
    at[tag.astype(int)] = x.reshape(-1, 3)
    tri = np.concatenate([gmsh.model.mesh.getElementsByType(2, t)[1] for _, t in gmsh.model.getBoundary(gmsh.model.getEntities(3), oriented=False)])
    m = trimesh.Trimesh(at, tri.astype(int).reshape(-1, 3), process=False)
    trimesh.repair.fix_normals(m)
    if not m.is_watertight:
        raise RuntimeError("the surface mesh is not closed")
    v = m.volume
    gmsh.model.mesh.clear()
    return abs(v)


def main():
    import gmsh
    out = {}
    kw = CASES[PICK]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    w = G.wing(gmsh, **kw["shape"])
    half = mesh_volume(gmsh)
    m = occ.copy(w)
    occ.affineTransform(m, [1, 0, 0, 0, 0, -1, 0, 2 * G.Y_SYM, 0, 0, 1, 0])
    full, _ = occ.fuse(w, m)
    occ.synchronize()
    G.tidy(gmsh, full)
    v = mesh_volume(gmsh)
    if len(full) != 1 or abs(v - 2 * half) > 5.0:
        raise RuntimeError(f"halves do not join: {full} {v} {half}")
    occ.affineTransform(full, [1, 0, 0, 247.4868, 0, 0, 1, -23.0, 0, -1, 0, -0.05])      # back to the part's frame: X, Y = z_B - 23, Z = -y_B - 0.05
    occ.synchronize()
    G.tidy(gmsh, full)
    gmsh.write(str(HERE / "Tensioner_dp.step"))
    out["Tensioner"] = dict(case=PICK, shape=kw["shape"], volume_mm3=round(v, 1), mass_g=round(v * 2.81e-3, 2), old_volume_mm3=21312.323, old_mass_g=round(21312.323 * 2.81e-3, 2))
    gmsh.clear()
    zt, rk, rb, c = kw.get("zt", 22.0), kw.get("knob_r", 7.5), kw.get("bore", 4.05), kw.get("kc", 0.0)
    k, steel = joint(gmsh, zt, G.Z_BOT - kw["shape"].get("drop", 0.0), 0.0, **{a: kw[a] for a in ("knob_r", "bore", "kc", "ls", "zg", "m8", "kr") if a in kw})
    occ.remove(steel, recursive=True)                            # the solved knob itself, put on its own axis, foot on z 0
    at = G.F + (GAP + rb - SCREW[0]) * D
    occ.translate(k, -at[0], -at[1], -18.0)
    occ.synchronize()
    v = occ.getMass(*k[0])
    G.tidy(gmsh, k)
    gmsh.write(str(HERE / "CableKnob_dp.step"))
    out["CableKnob"] = dict(volume_mm3=round(v, 1), mass_g=round(v * 2.81e-3, 2), old_volume_mm3=328.770, old_mass_g=round(0.92384, 2), diameter=2 * rk, height=zt - 18.0, bore=2 * rb, groove_height=kw.get("zg", 20.0) - 18.0, bore_edge_top_45=c, bore_round_foot=kw.get("kr", 0.0))
    gmsh.finalize()
    (HERE / "export.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
