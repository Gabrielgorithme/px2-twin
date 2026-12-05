"""CAR-W: the string tooth and the head of the new PlateSliderV3 under the seat load. TET10 FE.

    python docs/carriage/CAR-W/tooth_fe.py      # -> tooth_fe_metrics.json

Model (labelled in the JSON):
- Geometry (design, car_w_study): the head's x-z outline (the old plate above z_C 21.2, to x_C 9.45) and the tooth's
  (z_C 17.6-21.2, x_C to 1.8, minus the seat channel), extruded along y from |y| 3.90 (s = 0) to 8.10 (s = 4.2) in
  0.35 mm layers; the head is cut and clamped at x_C 5.0 (root zone only, small run). Elements are removed where the design has no material: the tooth exists only at |y| 3.90-5.90, and
  behind its R1.5 vertical round (centre x_C 0.215, |y| 4.40) inside the window height. 7075-T6, E 71.7 GPa, nu 0.33
  (assumed).
- Load: the string's resultant on the tooth, Tp (ux, -(1 - uy)) per side at the rear stop (simulated Tp, E 40 x 40/35
  and the 600 N hook overload, assumed), spread uniformly over the tooth's rear faces (wall and round) within
  +-1.0 mm of the cord centre height z_C 19.389 (the served cord's contact band, assumed).
- Supports: the head's face at |y| 8.10 (its junction with the plate lane) and its cut at x_C 5.0 held in all directions; the inward force
  goes to the SliderSpacer in reality, here into that face too (conservative for the tooth root).
- Two mesh levels; peaks are averaged nodal values in the tooth and its root (z_C <= 22.5).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from px2_twin.sims.carriage_statics import fe_tet10 as fe  # noqa: E402
from px2_twin.sims.carriage_statics.plate_notch_fe import fatigue_7075  # noqa: E402

import car_w_study as S  # noqa: E402

OUT = HERE / "tooth_fe_metrics.json"
E, NU = 71700.0, 0.33
S_TOT = S.D["lane_y"][0] - S.D["tooth_inner_y"]   # head thickness, |y| 3.90 -> 8.10


X_CLIP = 5.0   # the model stops here (head clamped on this cut): keeps the run small (< 3 GB, coordinator 12-05)


def run(Fx, Fy, h0, dz=0.35):
    import pypardiso
    import shapely
    geo = S.load_mesh()
    PC, _, _ = S.plate_now_C(geo)
    M2 = S.xz_section(geo["SliderBody_MidPlate2#1"], 9.05)
    G = S.design_geometry(PC, M2)
    outline = G["head_inner"]
    outline = outline.intersection(box(-10, 0, X_CLIP, 40))
    outline = max(getattr(outline, "geoms", [outline]), key=lambda g: g.area)

    def size(xy):
        xy = np.atleast_2d(xy)
        d = np.hypot(np.maximum(np.abs(xy[:, 0] - 0.0) - 2.5, 0), np.maximum(np.abs(xy[:, 1] - 20.0) - 2.5, 0))
        return np.minimum(h0 + 0.6 * d, 1.6)
    P2, T2 = fe.mesh2d(outline, size)
    n_layers = int(round(S_TOT / dz))
    mesh = fe.extrude(P2, T2, S_TOT, n_layers)
    cen = mesh.nodes[mesh.tets[:, :4]].mean(1)
    x, z, s = cen[:, 0], cen[:, 1], cen[:, 2]
    y = s + S.D["tooth_inner_y"]
    z1 = S.D["window_z_C"][1]
    xr = S.SEAT_NOSLIDE_C[0] + 1.5 + S.D["edge_round_R"]
    R = S.D["edge_round_R"]
    in_band = z < z1
    gone = in_band & (y > S.D["tooth_outer_y"])
    behind = in_band & (y > S.D["kink_y"]) & (x < xr - np.sqrt(np.maximum(R * R - (y - S.D["kink_y"]) ** 2, 0.0)))
    keep = ~(gone | behind)
    tets = mesh.tets[keep]
    used = np.unique(tets)
    remap = -np.ones(len(mesh.nodes), int)
    remap[used] = np.arange(len(used))
    mesh = fe.Mesh(nodes=mesh.nodes[used], tets=remap[tets], n_corner=0)
    nodes = mesh.nodes
    K = fe.assemble_K(mesh, E, NU)
    faces = fe.boundary_faces(mesh)
    X = nodes[faces[:, :3]]
    fc = X.mean(1)
    yz = fc[:, 2] + S.D["tooth_inner_y"]
    # rear-facing faces of the tooth in the contact band: outward normal with negative x component
    nrm = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
    zc = S.SEAT_NOSLIDE_C[1]
    band = (np.abs(fc[:, 1] - zc) <= 1.0) & (yz < S.D["tooth_outer_y"] + 1e-6) & (fc[:, 0] < xr + 0.05)
    # orient normals outward: compare with the element centroid of the owning tet (approx: tooth interior is +x)
    rear = band & (np.abs(nrm[:, 0]) > 0.3 * np.linalg.norm(nrm, axis=1))
    f = fe.face_load(mesh, faces[rear], lambda xg: np.ones(len(xg)), np.array([Fx, 0.0, -Fy]))
    sup = np.where((np.abs(nodes[:, 2] - S_TOT) < 1e-9) | (np.abs(nodes[:, 0] - X_CLIP) < 1e-6))[0]
    fixed = (3 * sup[:, None] + np.arange(3)[None, :]).ravel()
    ndof = K.shape[0]
    free = np.ones(ndof, bool)
    free[fixed] = False
    idx = np.where(free)[0]
    u = np.zeros(ndof)
    u[idx] = pypardiso.spsolve(K[idx][:, idx].tocsr(), f[idx])
    del K
    savg, _ = fe.nodal_stress(mesh, u, E, NU)
    vm = fe.von_mises(savg)
    p1 = fe.principal(savg)
    p1 = p1[:, -1] if p1.ndim == 2 else p1
    zone = nodes[:, 1] <= 22.5
    # exclude the load patch itself (nodal loads on a contact band are not a stress result)
    patch = (np.abs(nodes[:, 1] - zc) <= 1.05) & (nodes[:, 0] < xr + 0.1) & (nodes[:, 2] + S.D["tooth_inner_y"] <= S.D["tooth_outer_y"] + 1e-6)
    ev = zone & ~patch
    k = int(np.argmax(np.where(ev, vm, -1)))
    k2 = int(np.argmax(np.where(ev, p1, -1e9)))
    return dict(n_tets=int(len(mesh.tets)), n_rear_faces=int(rear.sum()), vm_peak_MPa=round(float(vm[k]), 1),
                vm_at=[round(float(nodes[k, 0]), 2), round(float(nodes[k, 1]), 2), round(float(nodes[k, 2] + S.D["tooth_inner_y"]), 2)],
                p1_peak_MPa=round(float(p1[k2]), 1),
                p1_at=[round(float(nodes[k2, 0]), 2), round(float(nodes[k2, 1]), 2), round(float(nodes[k2, 2] + S.D["tooth_inner_y"]), 2)],
                vm_patch_max_MPa=round(float(vm[patch].max()), 1),
                tooth_dx_um=round(1000 * float(np.abs(u[0::3][patch]).max()), 2),
                peak_rss_GB=round(_peak_gb(), 2))


def _peak_gb():
    import psutil
    mi = psutil.Process().memory_info()
    return getattr(mi, "peak_wset", mi.rss) / 1e9


def main():
    legs = json.loads(S.LEGS.read_text(encoding="utf-8"))["runs"][str(S.D["kink_equivalent_twin"])]["rows"]
    rs = [r for r in legs if r["phase"] == "overtravel"][-1]
    ux, uy = abs(rs["u"][0]), abs(rs["u"][1])
    Tp = rs["Tp_N"] * S.E_SCALE_40
    Fx, Fy = Tp * ux, Tp * (1 - uy)
    res = {"task": "CAR-W", "model": __doc__.split("\n\n")[1], "Tp_N_E40": round(Tp, 1), "Fx_N": round(Fx, 1), "Fy_N": round(Fy, 1),
           "levels": {}}
    for h0 in (0.5, 0.35):
        r = run(Fx, Fy, h0)
        res["levels"][str(h0)] = r
        print(h0, r)
    fine, coarse = res["levels"]["0.35"], res["levels"]["0.5"]
    k600 = 300.0 / Fx
    fat = fatigue_7075(fine["p1_peak_MPa"])
    res["summary"] = {"E40_rear_stop": {"vm_MPa": fine["vm_peak_MPa"], "p1_MPa": fine["p1_peak_MPa"], "at_C_y": fine["vm_at"],
                                        "SF_static_on_455": round(455.0 / fine["vm_peak_MPa"], 2),
                                        "fatigue_1e5_R0_machined_SF_SWT": fat["machined_ka"]["SF_SWT"]},
                      "600N_hooks": {"vm_MPa": round(fine["vm_peak_MPa"] * k600, 1),
                                     "SF_static_on_455": round(455.0 / (fine["vm_peak_MPa"] * k600), 2)},
                      "mesh_change_pct": round(100 * (fine["vm_peak_MPa"] / coarse["vm_peak_MPa"] - 1), 1),
                      "tooth_deflection_um": fine["tooth_dx_um"]}
    res["labels"] = {"stress": "simulated (linear-elastic TET10)", "load": "simulated Tp; E 40 scaling, 600 N, contact band assumed",
                     "material": "assumed", "geometry": "design"}
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res["summary"], indent=1))


if __name__ == "__main__":
    main()
