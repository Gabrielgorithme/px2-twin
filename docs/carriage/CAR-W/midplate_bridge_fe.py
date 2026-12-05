"""CAR-W: MidPlateV2 front bridge (top strip -> front block), as drawn and with a tuck-in groove. TET10 FE.

    python docs/carriage/CAR-W/midplate_bridge_fe.py      # -> midplate_bridge_metrics.json

Why: an inward string seat on the carriage must tuck into MidPlateV2 when the carriage stows. Its swept volume
(CAD stow kinematics, car_w_study.stow_poses) crosses the bridge of MidPlateV2 between the front cut-out and the
curved front slot: the only material tying the plate's top strip (above the front slot) to its front block (no
fastener between x_B -184 and +7). The groove is cut over part of the plate thickness only; this compares the
bridge's stress as drawn and with the groove from either face.

Model (each item labelled in the JSON):
- Geometry: CAD (mesh px2_2026-12-04, SliderBody_MidPlateV2#1 section at |y| 5.0, x_B >= -16), 4.0 thick
  (|y| 3.5-7.5), 6061-T6 E 68.9 GPa nu 0.33 (assumed; CAD-03 change log: 6061-T6). Stresses do not depend on E.
- Supports: the two front-block screw holes (M3x25 and the lower one) held in all directions (assumed clamp).
- Load: the top strip's front-support reaction, 41 N vertical (E 40), applied on the strip's cut face at
  x_B -16, the end of the straight slot, as a hinge: no moment (simulated N1 from carriage_statics, p2_pick hook points, E 35 x 40/35; all of one side's N1 on
  MidPlateV2 and the strip simply supported between x_B -186 and -5: conservative, assumed).
- Groove: the stow sweep of the seat tooth (x-z) + 0.3 mm, removed over s 0-2.8 (|y| 3.5-6.3, tooth at |y|
  3.9-5.9, option A) or s 2.4-4.0 (|y| 5.9-7.5, tooth at |y| 6.2-7.2, option C). Elements whose centroid lies in
  the groove are removed.
- Two mesh levels; the reported peak is the averaged nodal von Mises in the bridge window (x_B -14..6, z_B 6..24).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from shapely.geometry import Point, Polygon, box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from px2_twin.sims.carriage_statics import fe_tet10 as fe  # noqa: E402

import car_w_study as S  # noqa: E402

OUT = HERE / "midplate_bridge_metrics.json"
E, NU = 68900.0, 0.33
SY_6061 = {"min (ASTM B209)": 240.0, "typical": 276.0}
V_N = 41.0
X_CUT = -16.0
T = 4.0
N_LAYERS = 10
GROOVE_S = {"A (tooth |y| 3.9-5.9, cut from the inner face)": (0.0, 2.8),
            "A15 (tooth |y| 3.9-5.4, cut from the inner face)": (0.0, 2.2),
            "C (tooth |y| 6.2-7.2, cut from the outer face)": (2.4, 4.0)}
BRIDGE_WIN = box(-14.0, 6.0, 6.0, 24.0)


def tooth_xz():
    lower_c = np.asarray(S.SEAT_NOSLIDE_C)
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    stad = LineString([tuple(lower_c), tuple(S.CHANNEL_TOP_C)]).buffer(1.5, quad_segs=32)
    channel = unary_union([stad, box(-12, 16.6, float(lower_c[0]), 21.3)])
    return box(-1.6, S.D["head_bottom_z_C"], 1.8, S.D["window_z_C"][1] + 0.01).difference(channel)


def groove_xz(sec):
    from shapely.ops import unary_union
    poses = S.stow_poses(-15.192)
    sw = unary_union([S.c_to_b(tooth_xz(), *p[:3]) for p in poses]).buffer(0.3)
    return sw.intersection(sec)


def size_fn_factory(h0):
    def f(xy):
        xy = np.atleast_2d(xy)
        d = np.maximum(np.maximum(-14.0 - xy[:, 0], xy[:, 0] - 6.0), 0.0) + np.maximum(np.maximum(6.0 - xy[:, 1], xy[:, 1] - 24.0), 0.0)
        return np.minimum(h0 + 0.25 * d, 3.0)
    return f


def run_case(sec, groove, s_range, h0):
    P2, T2 = fe.mesh2d(sec, size_fn_factory(h0))
    mesh = fe.extrude(P2, T2, T, N_LAYERS)
    if groove is not None:
        cen = mesh.nodes[mesh.tets[:, :4]].mean(1)
        from shapely import vectorized  # noqa: F401
        import shapely
        inside = shapely.contains_xy(groove, cen[:, 0], cen[:, 1]) & (cen[:, 2] > s_range[0]) & (cen[:, 2] < s_range[1])
        tets = mesh.tets[~inside]
        used = np.unique(tets)
        remap = -np.ones(len(mesh.nodes), int)
        remap[used] = np.arange(len(used))
        mesh = fe.Mesh(nodes=mesh.nodes[used], tets=remap[tets], n_corner=0, info=dict(removed=int(inside.sum())))
    nodes = mesh.nodes
    K = fe.assemble_K(mesh, E, NU)
    # supports: nodes on the two front screw holes
    fixed_nodes = []
    for ring in sec.interiors:
        c = np.asarray(ring.coords)
        cen = c.mean(0)
        r = float(np.linalg.norm(c - cen, axis=1).mean())
        if cen[0] > 6.0 and r < 2.5:
            d = np.hypot(nodes[:, 0] - cen[0], nodes[:, 1] - cen[1])
            fixed_nodes.append(np.where(np.abs(d - r) < 0.05)[0])
    fixed_nodes = np.unique(np.concatenate(fixed_nodes))
    fixed = (3 * fixed_nodes[:, None] + np.arange(3)[None, :]).ravel()
    # load: on the top strip's cut face at x_B X_CUT (z 19.1-23.0)
    faces = fe.boundary_faces(mesh)
    X = nodes[faces[:, :3]]
    on_cut = (np.abs(X[:, :, 0] - X_CUT) < 1e-6).all(1) & (X[:, :, 1] > 18.5).all(1)
    f = fe.face_load(mesh, faces[on_cut], lambda xg: np.ones(len(xg)), np.array([0.0, V_N, 0.0]))
    import pypardiso
    ndof = K.shape[0]
    free = np.ones(ndof, bool)
    free[fixed] = False
    idx = np.where(free)[0]
    u = np.zeros(ndof)
    u[idx] = pypardiso.spsolve(K[idx][:, idx].tocsr(), f[idx])
    savg, _ = fe.nodal_stress(mesh, u, E, NU)
    vm = fe.von_mises(savg)
    import shapely
    inwin = shapely.contains_xy(BRIDGE_WIN, nodes[:, 0], nodes[:, 1])
    k = np.argmax(np.where(inwin, vm, -1))
    tipz = u[1::3][np.abs(nodes[:, 0] - X_CUT) < 1e-6].mean()
    return dict(n_tets=int(len(mesh.tets)), n_dof=int(ndof), vm_bridge_peak_MPa=round(float(vm[k]), 1),
                at=[round(float(v), 2) for v in nodes[k]], strip_cut_face_dz_um=round(1000 * float(tipz), 3),
                removed_tets=mesh.info.get("removed", 0))


def main():
    import trimesh  # noqa: F401
    geo = S.load_mesh()
    sec_full = S.xz_section(geo["SliderBody_MidPlateV2#1"], 5.0)
    sec = sec_full.intersection(box(X_CUT, -20, 30, 30))
    if hasattr(sec, "geoms"):
        sec = max(sec.geoms, key=lambda g: g.area)
    groove = groove_xz(sec)
    res = {"task": "CAR-W", "what": __doc__.split("\n\n")[1], "load_N": V_N, "x_cut_B": X_CUT,
           "groove_xz_mm2": round(groove.area, 2), "groove_bounds_B": [round(v, 2) for v in groove.bounds],
           "levels": {}}
    for h0 in (0.8, 0.55):
        lvl = {"as drawn": run_case(sec, None, None, h0)}
        for name, sr in GROOVE_S.items():
            lvl[name] = run_case(sec, groove, sr, h0)
        res["levels"][str(h0)] = lvl
        print(h0, json.dumps(lvl, indent=0))
    fine = res["levels"]["0.55"]
    base = fine["as drawn"]["vm_bridge_peak_MPa"]
    res["summary"] = {k: {"vm_peak_MPa": v["vm_bridge_peak_MPa"], "ratio_to_as_drawn": round(v["vm_bridge_peak_MPa"] / base, 2),
                          "SF_on_240": round(240.0 / v["vm_bridge_peak_MPa"], 1), "strip_end_dz_um": v["strip_cut_face_dz_um"]}
                      for k, v in fine.items()}
    res["labels"] = {"stress": "simulated (linear-elastic TET10)", "load": "simulated N1 with assumed split and support",
                     "material": "assumed", "geometry": "CAD (mesh) + design groove"}
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res["summary"], indent=1))


if __name__ == "__main__":
    main()
