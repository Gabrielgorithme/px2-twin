"""BOLT-GUIDE-WALL-CAD, step 3: the wall left beside the lifted bolt, on the exported new shape.

    python docs/cad/BOLT-GUIDE-WALL-CAD/margins.py scratch/guide_old.step scratch/guide_new.step   (about 10 min, under 2 GB)

Both STEPs (part frame) are meshed, put in frame B by the old one's fit on the mesh set `guide_real` reads (same part, same
place), and read by `guide_real` itself. The old shape is the control: its margins must be results.json's.
Shots and judging are `guide_real_study`'s, unchanged. Writes margins.json, and scratch/new_mesh.npz for string_pass.py.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from px2_twin.sims.bolt import guide_real as gr  # noqa: E402
from px2_twin.sims.bolt import guide_real_study as gs  # noqa: E402


def mesh_of(step: str):
    import gmsh
    import trimesh

    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.occ.importShapes(step)
        gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 72)
        gmsh.option.setNumber("Mesh.MeshSizeMax", 3.0)
        gmsh.model.mesh.generate(2)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        idx = np.zeros(int(tags.max()) + 1, int)
        idx[tags.astype(int)] = np.arange(len(tags))
        f = np.vstack([idx[np.asarray(n, int)].reshape(-1, 3) for t, _, n in zip(*_elements(gmsh)) if t == 2])
        return trimesh.Trimesh(xyz.reshape(-1, 3), f, process=False)
    finally:
        gmsh.finalize()


def _elements(gmsh):
    return gmsh.model.mesh.getElements(2)


def as_guide(m, name: str) -> gr.RealGuide:
    """`guide_real.load` on this mesh, through a mesh set in scratch (never registered)."""
    import trimesh

    out = REPO / "scratch" / name
    out.mkdir(parents=True, exist_ok=True)
    sc = trimesh.Scene()
    sc.add_geometry(m, node_name=gr.NODE, geom_name=gr.NODE)
    sc.export(out / "px2.glb")
    return gr.load(f"../../scratch/{name}")


def main() -> None:
    today = gr.load(gr.WALL_178_SET)
    old, new = mesh_of(sys.argv[1]), mesh_of(sys.argv[2])
    a = math.atan(today.slope)  # part X runs along the trough bottom, z 0 on it
    M = np.eye(4)
    M[0, 0], M[0, 2], M[2, 0], M[2, 2] = math.cos(a), -math.sin(a), math.sin(a), math.cos(a)
    old.apply_transform(M)
    M2 = np.eye(4)
    M2[0, 3] = float(today.tri[:, :, 0].max() - old.vertices[:, 0].max())
    M2[2, 3] = today.z0 + today.slope * M2[0, 3]
    old.apply_transform(M2)
    new.apply_transform(M2 @ M)
    G = {"old": as_guide(old, "guide_old"), "new": as_guide(new, "guide_new")}
    xs = np.arange(-25.5, -13.0, 0.02)
    dev = float(np.abs(G["old"].wall(xs) - today.wall(xs)).max())
    w = {k: np.maximum(g.wall(gs.XS), 0.0) for k, g in G.items()}
    w["today"] = np.maximum(today.wall(gs.XS), 0.0)
    out = {"label": "simulated on assumed inputs (guide_real_study's shots); guide from the CAD exports",
           "old_export_against_mesh_set_mm": dev, "guides": {}, "rows": []}
    for k, v in w.items():
        full, over = gs.XS[v > v.max() - 0.01], gs.XS[v >= gr.WALL_NEED]
        out["guides"][k] = {"wall_top_mm": float(v.max()), "flat_top_x": [float(full[0]), float(full[-1])],
                            "wall_1.35_x": [float(over[0]), float(over[-1])]}
    for k, g in G.items():
        out["guides"][k] |= {"floor_z0": g.z0, "floor_slope": g.slope, "trough_R": g.R}
    guess = np.where(gs.CRADLE, gr.raised(today, 0.2, gs.XS), w["today"])
    out["new_export_against_raised_mm"] = float(np.abs(guess - w["new"])[(gs.XS > -25.5) & (gs.XS < -13)].max())
    print(json.dumps(out, indent=1), flush=True)
    top = np.arange(-26.0, -8.0, 0.01)
    np.savez(REPO / "scratch/new_mesh.npz", top=np.maximum(gr._upper(G["new"].outline, top), 20.0))
    x_held = {k: out["guides"][k]["flat_top_x"][0] for k in w}

    def run(C, tag, b, mu):
        row, gap, cov, tr = gs.poses(C, b, mu, "hold")
        r = {"case": tag, "bolt": b.id, "mu": mu, "nose_lift_mm": row["nose_lift_mm"], "exit_angle_deg": row["exit_angle_deg"]}
        for k in ("today", "old", "new"):
            q = gr.roll_out(w[k], gs.XS, gap, cov, x_held[k])
            q["side_force_ratio"] = float(gr.hold_ratio(q["wall"], q["lift"], today.R))
            q["margin_after_0.05"] = q["margin"] - gs.TOL
            r[k] = q
        out["rows"].append(r)
        print(f"{tag:22s} {b.id:10s} lift {r['nose_lift_mm']:.3f}", " | ".join(
            f"{k} x {r[k]['x']:.2f} left {r[k]['left']:.3f} after 0.05 {r[k]['margin_after_0.05']:+.3f} F/W {r[k]['side_force_ratio']:.2f}"
            for k in ("today", "old", "new")), flush=True)

    C = gs.BuildChain("p2_sized", 37.0, today)
    bolts = {b.id: b for b in gs.design_bolts(C)}
    for b in bolts.values():
        run(C, "design" if b.id != "B154" else "regression", b, 0.1)
    z0 = C.zs_cut
    C.zs_cut = np.where(C.st_tr == 0.0, 24.93, z0)
    run(C, "string 24.93 at latch", bolts["B190-short"], 0.1)
    C.zs_cut = z0
    F = gs.Chain("frozen_2026_11_29")
    run(F, "frozen 11-29 build", {b.id: b for b in F.bolts}["B154"], 0.2)
    out["least_margin_after_0.05_mm"] = {k: min(r[k]["margin_after_0.05"] for r in out["rows"]) for k in ("today", "old", "new")}
    print(out["least_margin_after_0.05_mm"])
    (HERE / "margins.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
