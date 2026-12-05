"""CAR-W: the plate lane (|y| 8.10-10.00) of the new PlateSliderV3 under the seat load. TET10 FE.

    python docs/carriage/CAR-W/lane_fe.py      # -> lane_fe_metrics.json

The string now bears on the tooth (|y| 3.9-5.9), which hangs from the head (|y| 3.9-8.1). The head is joined to the
plate lane above the string window (z_C >= 21.2, x_C -4.2..9.45). The lane carries the seat's forward force round the
window to the lower plate through a short chord (x_C 9.45-12.5) and the front post (x_C >= 12.5): the chord-post
corner is the critical spot. The inward force goes to the SliderSpacer (compression) and the in-plan couple to the
clamped head-spacer-head joint (car_w_study S5), so the lane gets the in-plane load only.

Model (labelled in the JSON):
- Geometry: design (car_w_study.design_geometry: the CAD plate section with the window, front extension and rear
  relief), 1.9 thick, 7075-T6 E 71.7 GPa, nu 0.33 (assumed). Window front corners R1.1.
- Load (simulated Tp, E 40 x 40/35 and the 600 N hook overload, assumed): the forward force Fx per side, line of
  action at the cord centre z_C 19.389, put on the head-lane junction (inner face, x_C -4.2..9.45, z_C >= 21.2) as two
  uniform x tractions on its upper and lower halves whose sum is Fx and whose moment puts the resultant at z_C 19.389.
  Statics fixes the chord's force and moment whatever the head's stiffness.
- Supports (as STR-16): the rear pin bore held in x, z and thickness; the front pin bore held in z.
- Two mesh levels; peaks are averaged nodal values near the window's front corners.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from px2_twin.sims.carriage_statics import fe_tet10 as fe  # noqa: E402

import car_w_study as S  # noqa: E402

OUT = HERE / "lane_fe_metrics.json"
E, NU, T = 71700.0, 0.33, 1.9
Z_LOAD = S.SEAT_NOSLIDE_C[1]


def size_fn_factory(h0):
    corners = np.array([[S.D["post_x_C"] - 1.1, S.D["window_z_C"][0] + 1.1], [S.D["post_x_C"] - 1.1, S.D["window_z_C"][1] - 1.1]])

    def f(xy):
        xy = np.atleast_2d(xy)
        d = np.min(np.linalg.norm(xy[:, None, :] - corners[None, :, :], axis=2), axis=1)
        return np.minimum(h0 + 0.3 * np.maximum(d - 2.0, 0.0), 2.0)
    return f


def solve(lane, Fx, h0):
    import pypardiso
    import shapely
    P2, T2 = fe.mesh2d(lane, size_fn_factory(h0))
    mesh = fe.extrude(P2, T2, T, 4)
    nodes = mesh.nodes
    K = fe.assemble_K(mesh, E, NU)
    faces = fe.boundary_faces(mesh)
    X = nodes[faces[:, :3]]
    on_inner = (np.abs(X[:, :, 2]) < 1e-9).all(1)
    cen = X.mean(1)
    z1 = S.D["window_z_C"][1]
    jn = on_inner & (cen[:, 0] > -4.3) & (cen[:, 0] < S.D["head_front_x_C"]) & (cen[:, 1] > z1)
    zs = cen[jn, 1]
    zmid = float(np.median(zs))
    up, lo = jn & (cen[:, 1] >= zmid), jn & (cen[:, 1] < zmid)
    z_up, z_lo = float(cen[up, 1].mean()), float(cen[lo, 1].mean())
    F_lo = Fx * (z_up - Z_LOAD) / (z_up - z_lo)
    F_up = Fx - F_lo
    f = fe.face_load(mesh, faces[up], lambda xg: np.ones(len(xg)), np.array([F_up, 0.0, 0.0])) \
        + fe.face_load(mesh, faces[lo], lambda xg: np.ones(len(xg)), np.array([F_lo, 0.0, 0.0]))
    fixed = []
    for (cx, cz), dofs in (((0.0, 0.0), (0, 1, 2)), ((20.0, 11.0), (1,))):
        d = np.hypot(nodes[:, 0] - cx, nodes[:, 1] - cz)
        r = np.min(d[d > 0.5]) if (d > 0.5).any() else 1.5
        ring = np.where(np.abs(d - r) < 0.05)[0]
        fixed += [3 * ring + k for k in dofs]
    # one thickness constraint at the front pin (rigid body about x)
    d = np.hypot(nodes[:, 0] - 20.0, nodes[:, 1] - 11.0)
    fixed.append(3 * np.where(np.abs(d - np.min(d[d > 0.5])) < 0.05)[0] + 2)
    fixed = np.unique(np.concatenate(fixed))
    ndof = K.shape[0]
    free = np.ones(ndof, bool)
    free[fixed] = False
    idx = np.where(free)[0]
    u = np.zeros(ndof)
    u[idx] = pypardiso.spsolve(K[idx][:, idx].tocsr(), f[idx])
    savg, _ = fe.nodal_stress(mesh, u, E, NU)
    vm = fe.von_mises(savg)
    p1 = fe.principal(savg)[:, -1] if fe.principal(savg).ndim == 2 else fe.principal(savg)
    win = shapely.contains_xy(box(S.D["post_x_C"] - 3.5, S.D["window_z_C"][0] - 1.5, S.D["post_x_C"] + 3.0,
                                  S.D["window_z_C"][1] + 3.5), nodes[:, 0], nodes[:, 1])
    rest = ~win & ~shapely.contains_xy(Point(0, 0).buffer(4.0).union(Point(20, 11).buffer(3.5)), nodes[:, 0], nodes[:, 1])
    k = int(np.argmax(np.where(win, vm, -1)))
    k2 = int(np.argmax(np.where(win, p1, -1e9)))
    k3 = int(np.argmax(np.where(rest, vm, -1)))
    seat_dx = float(u[0::3][shapely.contains_xy(box(-4.3, z1, 0, 24), nodes[:, 0], nodes[:, 1])].mean())
    return dict(n_tets=int(len(mesh.tets)), vm_corner_peak_MPa=round(float(vm[k]), 1), at=[round(float(v), 2) for v in nodes[k]],
                p1_corner_peak_MPa=round(float(p1[k2]), 1), vm_elsewhere_peak_MPa=round(float(vm[k3]), 1),
                elsewhere_at=[round(float(v), 2) for v in nodes[k3]], head_junction_dx_um=round(1000 * seat_dx, 2),
                load_split_N={"upper": round(F_up, 1), "lower": round(F_lo, 1), "z_up": round(z_up, 2), "z_lo": round(z_lo, 2)})


def main():
    geo = S.load_mesh()
    PC, _, _ = S.plate_now_C(geo)
    M2 = S.xz_section(geo["SliderBody_MidPlate2#1"], 9.05)
    lane = S.design_geometry(PC, M2)["lane"]
    legs = json.loads(S.LEGS.read_text(encoding="utf-8"))["runs"][str(S.D["kink_equivalent_twin"])]["rows"]
    rs = [r for r in legs if r["phase"] == "overtravel"][-1]
    ux = abs(rs["u"][0])
    cases = {"E40 rear stop": rs["Tp_N"] * S.E_SCALE_40 * ux, "600 N on the hooks": 600.0 / 2.0}
    res = {"task": "CAR-W", "model": __doc__.split("\n\n")[2], "cases_Fx_N": {k: round(v, 1) for k, v in cases.items()}, "levels": {}}
    for h0 in (0.4, 0.25):
        r = solve(lane, cases["E40 rear stop"], h0)
        res["levels"][str(h0)] = r
        print(h0, r)
    fine = res["levels"]["0.25"]
    coarse = res["levels"]["0.4"]
    k600 = cases["600 N on the hooks"] / cases["E40 rear stop"]
    # fatigue (STR-16's constants): 1e5 cycles, R = 0, machined, SWT/Goodman
    from px2_twin.sims.carriage_statics.plate_notch_fe import fatigue_7075
    fat = fatigue_7075(fine["p1_corner_peak_MPa"])
    res["summary"] = {
        "E40_rear_stop": {"vm_corner_MPa": fine["vm_corner_peak_MPa"], "p1_corner_MPa": fine["p1_corner_peak_MPa"],
                          "SF_static_on_455": round(455.0 / fine["vm_corner_peak_MPa"], 2),
                          "fatigue_1e5_R0_machined_SF_SWT": fat["machined_ka"]["SF_SWT"],
                          "fatigue_1e5_R0_machined_SF_Goodman": fat["machined_ka"]["SF_Goodman"],
                          "vm_elsewhere_MPa": fine["vm_elsewhere_peak_MPa"], "elsewhere_at_C": fine["elsewhere_at"]},
        "600N_hooks": {"vm_corner_MPa": round(fine["vm_corner_peak_MPa"] * k600, 1),
                       "SF_static_on_455": round(455.0 / (fine["vm_corner_peak_MPa"] * k600), 2)},
        "mesh_change_pct": round(100 * (fine["vm_corner_peak_MPa"] / coarse["vm_corner_peak_MPa"] - 1), 1),
        "corner_at_C": fine["at"],
    }
    res["fatigue_detail"] = fat
    res["labels"] = {"stress": "simulated (linear-elastic TET10)", "load": "simulated Tp; E 40 scaling and 600 N assumed",
                     "material": "assumed", "geometry": "design"}
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res["summary"], indent=1))


if __name__ == "__main__":
    main()
