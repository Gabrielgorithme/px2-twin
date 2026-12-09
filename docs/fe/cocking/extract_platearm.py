"""Extract PlateArm and PlateArm_M from PX2_2026-12-05_b.STEP and align to 12-04 GLB pose if needed."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import gmsh
import numpy as np
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools.fe import twin  # noqa: E402
from tools.fe.case import normalise  # noqa: E402
from tools.fe.mesh import build_mesh  # noqa: E402

INP_DIR = REPO / "docs" / "fe" / "inputs"
STEP_1205 = Path(r"C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-05_b.STEP")


def main():
    scratch_arm = REPO / "scratch" / "fe_cock_platearms.step"
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        gmsh.model.occ.importShapes(str(STEP_1205))
        gmsh.model.occ.synchronize()
        keep = set()
        for d, t in gmsh.model.getEntities(3):
            vol = gmsh.model.occ.getMass(d, t)
            bb = gmsh.model.getBoundingBox(d, t)
            if 15000 < vol < 16000 and bb[0] < -230 and bb[3] > -5.0 and bb[1] > 3.5 and bb[4] > 16.0:
                keep.add(t)
                print("Found PlateArm L:", t, vol, [round(x, 3) for x in bb], flush=True)
            elif 14800 < vol < 15800 and bb[0] < -230 and bb[3] > -5.0 and bb[4] < -3.5 and bb[1] < -16.0:
                keep.add(t)
                print("Found PlateArm R:", t, vol, [round(x, 3) for x in bb], flush=True)
        assert len(keep) == 2, f"Expected 2 PlateArm solids, got {keep}"
        drop = [(d, t) for d, t in gmsh.model.getEntities(3) if t not in keep]
        gmsh.model.occ.remove(drop, recursive=True)
        gmsh.model.occ.synchronize()
        gmsh.write(str(scratch_arm))
    finally:
        gmsh.finalize()

    # Re-read scratch_arm to find tags
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    tags = {}
    try:
        gmsh.model.occ.importShapes(str(scratch_arm))
        gmsh.model.occ.synchronize()
        for d, t in gmsh.model.getEntities(3):
            bb = gmsh.model.getBoundingBox(d, t)
            if bb[4] > 0:
                tags["L"] = t
            else:
                tags["R"] = t
    finally:
        gmsh.finalize()

    for side, node, out_name in [("L", "PlateArm#1", "PlateArm.step"), ("R", "PlateArm_ M#1", "PlateArm_M.step")]:
        # Export raw 12-05 STEP first, inspect rotation vs GLB around pivot P=(-229.8867, 6.0)
        gmsh.initialize(interruptible=False)
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            gmsh.model.occ.importShapes(str(scratch_arm))
            gmsh.model.occ.synchronize()
            drop = [(d, t) for d, t in gmsh.model.getEntities(3) if t != tags[side]]
            gmsh.model.occ.remove(drop, recursive=True)
            gmsh.model.occ.synchronize()
            gmsh.option.setNumber("Mesh.MeshSizeMax", 2.0)
            gmsh.model.mesh.generate(2)
            _, xyz, _ = gmsh.model.mesh.getNodes()
            pts = xyz.reshape(-1, 3)
        finally:
            gmsh.finalize()

        v_glb = np.asarray(twin.part_mesh(node).vertices, float)
        P = np.array([-229.8867, 6.0])
        best = None
        for deg in np.linspace(-6.0, 6.0, 241):
            th = math.radians(deg)
            c, s = math.cos(th), math.sin(th)
            px = pts[:, 0] - P[0]
            pz = pts[:, 2] - P[1]
            rx = c * px - s * pz + P[0]
            rz = s * px + c * pz + P[1]
            p_rot = np.c_[rx, pts[:, 1], rz]
            d = cKDTree(p_rot).query(v_glb)[0]
            med = float(np.median(d))
            if best is None or med < best[0]:
                best = (med, float(np.percentile(d, 95)), float(d.max()), float(deg))
        print(f"{node} best rotation about P(-229.887, 6.0): deg={best[3]:.3f}, med={best[0]:.4f}, p95={best[1]:.4f}, max={best[2]:.4f}", flush=True)

        # Write rotated STEP to docs/fe/inputs/<out_name>
        th = math.radians(best[3])
        c, s = math.cos(th), math.sin(th)
        # 2D rotation about (P[0], P[1]) in XZ plane:
        # x' = c*x - s*z + P0*(1-c) + P1*s
        # z' = s*x + c*z - P0*s + P1*(1-c)
        mat = [
            c, 0.0, -s, P[0] * (1.0 - c) + P[1] * s,
            0.0, 1.0, 0.0, 0.0,
            s, 0.0, c, -P[0] * s + P[1] * (1.0 - c),
        ]
        out_step = INP_DIR / out_name
        gmsh.initialize(interruptible=False)
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            gmsh.model.occ.importShapes(str(scratch_arm))
            gmsh.model.occ.synchronize()
            drop = [(d, t) for d, t in gmsh.model.getEntities(3) if t != tags[side]]
            gmsh.model.occ.remove(drop, recursive=True)
            gmsh.model.occ.synchronize()
            if abs(best[3]) > 1e-4:
                gmsh.model.occ.affineTransform([(3, tags[side])], mat)
                gmsh.model.occ.synchronize()
            gmsh.write(str(out_step))
        finally:
            gmsh.finalize()

        # Verify build_mesh + GLB->tet dist
        case = normalise(dict(name="t_arm_step", geometry={"step": str(out_step.relative_to(REPO)).replace("\\", "/")},
                              material="6061-T6", h=2.5,
                              fix=[twin.fe.fix(twin.fe.cyl([-229.887, 0, 5.973], [0, 1, 0], 1.52, tol=0.1)) if hasattr(twin, "fe") else {"on": {"cyl": [[-229.887, 0, 5.973], [0, 1, 0], 1.52], "tol": 0.1}, "dofs": "xyz", "value": 0.0}]))
        mesh, _ = build_mesh(case, case["h"], [])
        _, dist = twin.interpolate(mesh.nodes, mesh.tets, np.zeros(len(mesh.nodes)), np.asarray(twin.part_mesh(node, merged=False).vertices, float))
        print(f"  {out_name} meshed: {len(mesh.nodes)} nodes, {len(mesh.tets)} tets; GLB->tet dist med={np.median(dist):.4f}, p95={np.percentile(dist,95):.4f}, max={dist.max():.4f}", flush=True)


if __name__ == "__main__":
    main()
