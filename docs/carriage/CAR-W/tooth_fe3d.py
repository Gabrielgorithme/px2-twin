"""CAR-W: the string tooth of the new PlateSliderV3 under the seat load, with its root fillets. gmsh 3D, TET10 FE.

    python docs/carriage/CAR-W/tooth_fe3d.py      # -> tooth_fe3d_metrics.json

Replaces tooth_fe.py (archived): that model extruded the x-z outline in layers and cut the tooth out by element
removal, so the tooth root was a sharp, stair-stepped corner; its peak moved 41 % between two meshes (singular).
Here the tooth root carries the fillets the design calls for (docs/cad/CAR-W_design.md), so the peak converges.

Model (each item labelled in the JSON):
- Geometry (design, simplified around the root; frame C, y = |y_B|):
  head: box x_C -3.0..6.5, |y| 3.90..8.10, z_C 21.2..24.5 (the real head is taller and longer: conservative);
  tooth: |y| 3.90..5.90, z_C 17.6..21.2, rear face x_C -1.285 (the seat wall at cord height), vertical round R1.5 on
  its outer-rear edge (centre x_C 0.215, |y| 4.40), front face x_C = x_front (case);
  fillets: R_side (tooth outer face, round and rear face -> head underside; at the rear face it stands for the
  channel's upper R1.5 arc) and R_front (tooth front face ->
  head underside, a profile corner).
- Load: the string's resultant on the tooth per side, (Fx, -Fy) with Fx = Tp ux, Fy = Tp (1 - uy) at the rear stop
  (simulated Tp and leg direction, draw_legs_kink.json, scaled E 35 -> E 40), uniform over the tooth's rear face and
  round within +-1.0 mm of the cord centre z_C 19.389 (contact band, assumed). 600 N on the hooks: x 300 / Fx (linear).
- Supports: head face |y| 8.10 (junction with the plate lane) and head cut x_C 6.5 held in all directions. In the
  part the inward force also goes to the SliderSpacer through the head's inner face: ignored (conservative for the
  root).
- 7075-T6, E 71.7 GPa, nu 0.33, Sy 455 min (assumed, CAD-14). Peak: averaged nodal von Mises / max principal in the
  tooth and root (z_C <= 22.5) outside the load band. Two mesh levels (local size 0.28 and 0.20 mm,
  peak memory under 3 GB).
"""

from __future__ import annotations

import gc
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs" / "as_size"))

from px2_twin.sims.carriage_statics import fe_tet10 as fe  # noqa: E402
from px2_twin.sims.carriage_statics.plate_notch_fe import fatigue_7075  # noqa: E402

import car_w_study as S  # noqa: E402
import fe3d  # noqa: E402

OUT = HERE / "tooth_fe3d_metrics.json"
E, NU, SY = 71700.0, 0.33, 455.0
X_REAR, X_CUT, Z_TOP = -1.285, 6.5, 24.5
X_HEAD_REAR = -3.0   # the head continues behind the tooth over the channel top
Y_IN, Y_OUT, Y_LANE = S.D["tooth_inner_y"], S.D["tooth_outer_y"], S.D["lane_y"][0]
Z_BOT, Z_ROOT = S.D["head_bottom_z_C"], S.D["window_z_C"][1]
XR, YR, RR = 0.215, S.D["kink_y"], S.D["edge_round_R"]
ZC = S.SEAT_NOSLIDE_C[1]
CASES = {"tooth to x 1.8, R1.0 / R1.1": dict(x_front=1.8, r_side=1.0, r_front=1.1),
         "tooth to x 4.0, R1.0 / R1.1": dict(x_front=4.0, r_side=1.0, r_front=1.1)}


def build(gmsh, x_front, r_side, r_front, h_fine):
    occ = gmsh.model.occ
    head = occ.addBox(X_HEAD_REAR, Y_IN, Z_ROOT, X_CUT - X_HEAD_REAR, Y_LANE - Y_IN, Z_TOP - Z_ROOT)
    # tooth footprint in x-y: rear face at X_REAR from Y_IN to YR, R1.5 round to (XR, Y_OUT), flat to x_front
    p = [occ.addPoint(X_REAR, Y_IN, Z_BOT), occ.addPoint(X_REAR, YR, Z_BOT), occ.addPoint(XR, Y_OUT, Z_BOT),
         occ.addPoint(x_front, Y_OUT, Z_BOT), occ.addPoint(x_front, Y_IN, Z_BOT)]
    c = occ.addPoint(XR, YR, Z_BOT)
    # the round: centre (XR, YR); from (XR - RR, YR) = (-1.285, 4.4) to (XR, YR + RR)
    assert abs((XR - RR) - X_REAR) < 1e-9
    lines = [occ.addLine(p[0], p[1]), occ.addCircleArc(p[1], c, p[2]), occ.addLine(p[2], p[3]),
             occ.addLine(p[3], p[4]), occ.addLine(p[4], p[0])]
    loop = occ.addCurveLoop(lines)
    surf = occ.addPlaneSurface([loop])
    tooth = occ.extrude([(2, surf)], 0, 0, Z_ROOT - Z_BOT)
    tvol = [t for t in tooth if t[0] == 3][0]
    fused, _ = occ.fuse([(3, head)], [tvol])
    occ.synchronize()
    vol = fused[0][1]
    # root edges at z = Z_ROOT on the tooth's outer side (round + flat) and front
    side, front = [], []
    for dim, tag in gmsh.model.getEntities(1):
        if dim != 1:
            continue
        b = gmsh.model.getBoundingBox(1, tag)
        if abs(b[2] - Z_ROOT) > 2e-3 or abs(b[5] - Z_ROOT) > 2e-3:
            continue
        if b[0] >= X_REAR - 2e-3 and b[3] <= x_front + 2e-3 and b[1] >= YR - 2e-3 and abs(b[4] - Y_OUT) < 2e-3:
            side.append(tag)                       # round arc and flat outer edge
        elif abs(b[0] - X_REAR) < 2e-3 and abs(b[3] - X_REAR) < 2e-3 and b[4] <= YR + 2e-3:
            side.append(tag)                       # rear face root (stands for the channel's upper arc, R1.5 in the part)
        elif abs(b[0] - x_front) < 2e-3 and abs(b[3] - x_front) < 2e-3 and b[4] <= Y_OUT + 2e-3:
            front.append(tag)
    side, front = sorted(set(side)), sorted(set(front))
    assert side and front, (side, front)
    out = occ.fillet([vol], side + front, [r_side] * len(side) + [r_front] * len(front))
    vol = out[0][1]
    occ.removeAllDuplicates()
    occ.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1
    # size field: fine near the root (z 20..22.5, x <= x_front + 1.5), coarse elsewhere
    f = gmsh.model.mesh.field
    bx = f.add("Box")
    f.setNumber(bx, "VIn", h_fine)
    f.setNumber(bx, "VOut", 0.8)
    for k, v in (("XMin", X_REAR - 0.1), ("XMax", x_front + r_front + 0.6), ("YMin", Y_IN - 0.1), ("YMax", Y_OUT + r_side + 0.6),
                 ("ZMin", 19.6), ("ZMax", Z_ROOT + max(r_side, r_front) + 0.6), ("Thickness", 1.5)):
        f.setNumber(bx, k, v)
    f.setAsBackgroundMesh(bx)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.model.mesh.generate(3)
    return fe3d.tet10_from_gmsh(gmsh)


def run(case, Fx, Fy, h_fine):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        mesh = build(gmsh, case["x_front"], case["r_side"], case["r_front"], h_fine)
    finally:
        gmsh.finalize()
    nodes = mesh.nodes
    faces = fe.boundary_faces(mesh)
    fc = fe3d.face_centroids(mesh, faces)
    X = nodes[faces[:, :3]]
    nrm = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    # rear contact: the flat rear face (x = X_REAR, y <= YR) and the round (distance RR from its axis), in the band
    on_rear = (np.abs(fc[:, 0] - X_REAR) < 1e-3) & (fc[:, 1] <= YR + 1e-3)
    on_round = (np.abs(np.hypot(fc[:, 0] - XR, fc[:, 1] - YR) - RR) < 0.03) & (fc[:, 0] <= XR + 1e-3) & (fc[:, 1] >= YR - 1e-3)
    band = np.abs(fc[:, 2] - ZC) <= 1.0
    sel = (on_rear | on_round) & band
    area = 0.5 * np.linalg.norm(np.cross(X[sel, 1] - X[sel, 0], X[sel, 2] - X[sel, 0]), axis=1).sum()
    t = np.array([Fx, -Fy, 0.0]) / area
    f = fe3d.traction_load(mesh, faces[sel], lambda xg: np.tile(t, (len(xg), 1)))
    fixed = np.where((np.abs(nodes[:, 1] - Y_LANE) < 1e-6) | (np.abs(nodes[:, 0] - X_CUT) < 1e-6))[0]
    u, avg, _, info = fe3d.solve(mesh, E, NU, f, fixed)
    vm = fe.von_mises(avg)
    p1 = fe.principal(avg)
    p1 = p1[:, -1] if p1.ndim == 2 else p1
    near_band = (np.abs(nodes[:, 2] - ZC) <= 1.1) & ((np.abs(nodes[:, 0] - X_REAR) < 0.05) | (
        np.abs(np.hypot(nodes[:, 0] - XR, nodes[:, 1] - YR) - RR) < 0.05))
    ev = (nodes[:, 2] <= 22.5) & ~near_band
    k = int(np.argmax(np.where(ev, vm, -1)))
    k2 = int(np.argmax(np.where(ev, p1, -1e9)))
    # nominal root stress for reference: section at z just under the fillets (beam values)
    res = dict(n_tets=int(len(mesh.tets)), n_dof=int(3 * len(nodes)), load_area_mm2=round(float(area), 2),
               f_sum_N=[round(float(f[0::3].sum()), 1), round(float(f[1::3].sum()), 1), round(float(f[2::3].sum()), 1)],
               vm_peak_MPa=round(float(vm[k]), 1), vm_at_C_y=[round(float(v), 2) for v in nodes[k]],
               p1_peak_MPa=round(float(p1[k2]), 1), p1_at_C_y=[round(float(v), 2) for v in nodes[k2]],
               vm_band_max_MPa=round(float(vm[near_band].max()), 1),
               tooth_dx_um=round(1000 * float(np.abs(u[0::3][near_band]).max()), 2),
               tooth_dy_um=round(1000 * float(np.abs(u[1::3][near_band]).max()), 2),
               peak_rss_GB=round(_peak_gb(), 2))
    del mesh, u, avg, f
    gc.collect()
    return res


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
    k600 = 300.0 / Fx
    res = {"task": "CAR-W", "model": __doc__.split("\n\n")[2], "Tp_N_E40": round(Tp, 1), "Fx_N": round(Fx, 1),
           "Fy_N": round(Fy, 1), "overload_factor_600N_hooks": round(k600, 3), "cases": {}, "summary": {}}
    for name, case in CASES.items():
        lv = {}
        for h in (0.28, 0.2):
            lv[str(h)] = run(case, Fx, Fy, h)
            print(name, h, lv[str(h)], flush=True)
        fine, coarse = lv["0.2"], lv["0.28"]
        fat = fatigue_7075(fine["p1_peak_MPa"])
        res["cases"][name] = {"case": case, "levels": lv}
        res["summary"][name] = {
            "E40_rear_stop": {"vm_MPa": fine["vm_peak_MPa"], "p1_MPa": fine["p1_peak_MPa"], "at_C_y": fine["vm_at_C_y"],
                              "SF_static_on_455": round(SY / fine["vm_peak_MPa"], 2),
                              "fatigue_1e5_R0_machined_SF_SWT": fat["machined_ka"]["SF_SWT"]},
            "600N_hooks": {"vm_MPa": round(fine["vm_peak_MPa"] * k600, 1),
                           "SF_static_on_455": round(SY / (fine["vm_peak_MPa"] * k600), 2)},
            "mesh_change_pct": round(100 * (fine["vm_peak_MPa"] / coarse["vm_peak_MPa"] - 1), 1),
            "tooth_deflection_um": [fine["tooth_dx_um"], fine["tooth_dy_um"]]}
    res["labels"] = {"stress": "simulated (linear-elastic TET10)", "load": "simulated Tp and leg direction; E 40 scaling, "
                     "600 N case and contact band assumed", "material": "assumed", "geometry": "design (simplified head)"}
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res["summary"], indent=1))


if __name__ == "__main__":
    main()
