"""FE-EXPORT: FE-MOVE's unit-load stations re-solved on the post-stow-groove MidPlateV2 mesh d1c49d1a973acd20.

d1c49d1a973acd20 is MID-BR's pick case as drawn (docs/fe/crosscheck/mid_br.py pick_case(front_y_held=True,
drawn=True)): MidPlateV2 (7075-T6) minus the drawn stow groove, tied to OutPlateV2 (6061-T6) at the two front screws
by mean ring displacement in x and z, both rings held in y, rear holes of both plates held. The moving-load export
(tools/fe/twin.py _export_moving_field) needs station tensors on exactly the display-mesh nodes of the field's fe_key,
so FE-MOVE's cache moving_midplate_v1 (ungrooved a1c13faeb28921f8, MidPlate alone) cannot serve d1c49. This script
factorizes d1c49's own mesh and BCs once (ties as a stiff penalty on the mean-displacement constraint) and solves the
same three paths as FE-MOVE (study.py _path_defs, same contact patch shape) into cache moving_midplate_v2.

Check: the in-house solve of the reference pick load reproduces CalculiX's d1c49 von Mises in the bridge window.

    python docs/fe/fe_move/stations_d1c49.py [--force]
"""

from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "docs" / "fe" / "crosscheck"))

import study as S  # noqa: E402  (FE-MOVE study: paths, patch, batched solve)
from px2_twin.sims.carriage_statics import fe_tet10 as tet10  # noqa: E402
from px2_twin.twin import fe_moving as MV  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe.case import settings  # noqa: E402
from tools.fe.mesh import faces_or_fail, finish, fix_nodes_or_fail  # noqa: E402
from tools.fe.twin import fe_surface  # noqa: E402

FE_KEY = "d1c49d1a973acd20"
CACHE_NAME = "moving_midplate_v2"
E_OUT, NU_OUT = 68900.0, 0.33          # 6061-T6 (tools/fe material table)
PENALTY = float(__import__("os").environ.get("D1C49_PENALTY", "1e3"))   # tie penalty relative to the largest stiffness diagonal


def _rss_gb() -> float:
    try:
        import psutil
        return psutil.Process().memory_info().rss / 1e9
    except Exception:
        return float("nan")


def load_mesh():
    import mid_br as MB
    case = MB.pick_case(front_y_held=True, drawn=True)
    r = fe.load(FE_KEY)
    fd = r.fields()
    nodes = fd["nodes"].astype(np.float64)
    tets = fd["tets"].astype(np.int64)
    body = fd["body"]
    m_tools = finish(nodes, tets, body)
    t0, t1 = tets[body == 0], tets[body == 1]
    tri_full, used_full = fe_surface(t0, full=True)
    tri_lite, used_lite = fe_surface(t0, full=False)
    surf_nodes = np.concatenate([used_lite, np.setdiff1d(used_full, used_lite)]).astype(np.int64)
    return case, r, fd, nodes, t0, t1, m_tools, surf_nodes, int(len(used_lite))


def factorize(case, nodes, t0, t1, m_tools):
    import pypardiso
    import scipy.sparse as sp
    t_start = time.perf_counter()
    m0 = tet10.Mesh(nodes=nodes, tets=t0, n_corner=0)
    m1 = tet10.Mesh(nodes=nodes, tets=t1, n_corner=0)
    K = tet10.assemble_K(m0, S.E_PLATE, S.NU_PLATE) + tet10.assemble_K(m1, E_OUT, NU_OUT)
    ndof = K.shape[0]
    # fixes exactly as the case: every fe.fix entry (rear holes xyz on both plates, front rings y)
    fixed = []
    DOF = {"x": 0, "y": 1, "z": 2}
    for i, fx in enumerate(case["fix"]):
        nid = fix_nodes_or_fail(m_tools, fx["on"], f"fix {i}")
        for d in fx["dofs"]:
            fixed.append(3 * nid + DOF[d])
    fixed = np.unique(np.concatenate(fixed))
    # unattached nodes (none expected) would make K singular
    used = np.zeros(len(nodes), bool)
    used[np.unique(np.concatenate([t0.ravel(), t1.ravel()]))] = True
    assert used.all(), "nodes outside both bodies"
    # ties: mean u over ring a = mean u over ring b per dof, as a penalty alpha * c c^T
    dmax = float(K.diagonal().max())
    rows, cols, vals = [], [], []
    n_ties = 0
    for i, t in enumerate(case.get("ties", [])):
        na = np.unique(m_tools.bfaces[faces_or_fail(m_tools, t["a"], f"tie {i} a")])
        nb = np.unique(m_tools.bfaces[faces_or_fail(m_tools, t["b"], f"tie {i} b")])
        assert not np.intersect1d(na, nb).size
        for d in t["dofs"]:
            idx = np.concatenate([3 * na + DOF[d], 3 * nb + DOF[d]])
            w = np.concatenate([np.full(len(na), 1.0 / len(na)), np.full(len(nb), -1.0 / len(nb))])
            alpha = PENALTY * dmax / float((w * w).sum())
            rows.append(np.repeat(idx, len(idx)))
            cols.append(np.tile(idx, len(idx)))
            vals.append(alpha * np.outer(w, w).ravel())
            n_ties += 1
    K = K + sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                          shape=(ndof, ndof)).tocsr()
    free = np.ones(ndof, bool)
    free[fixed] = False
    idx_free = np.flatnonzero(free)
    K_ff = K[idx_free][:, idx_free].tocsr()
    del K
    U_ff = sp.triu(K_ff, format="csr")
    U_ff.sort_indices()
    del K_ff
    gc.collect()
    solver = pypardiso.PyPardisoSolver(mtype=2)
    solver.factorize(U_ff)
    return solver, U_ff, idx_free, m0, time.perf_counter() - t_start, int(len(fixed)), n_ties


def run(force: bool = False) -> dict:
    L_patch, s_grid, p_norm = S._pressure_shape()
    paths = S._path_defs(L_patch)
    case, r, fd, nodes, t0, t1, m_tools, surf_nodes, n_lite = load_mesh()
    print(f"d1c49: {len(nodes)} nodes, body0 {len(t0)} tets, body1 {len(t1)} tets, surface {len(surf_nodes)} "
          f"(lite {n_lite}); rss {_rss_gb():.2f} GB", flush=True)
    # wall faces on the mid plate (body 0) only
    faces_by_wall = {}
    for w in ("front_low", "rear_low", "rear_up"):
        f_all = S._wall_faces(m_tools, w)
        on0 = np.isin(f_all[:, 0], t0[:, :4].ravel())
        faces_by_wall[w] = f_all[on0]
        print(f"  wall {w}: {len(faces_by_wall[w])} faces (of {len(f_all)})", flush=True)
    X_surf = nodes[surf_nodes]
    br_mask = ((X_surf[:, 0] >= S.BRIDGE_WIN["x"][0]) & (X_surf[:, 0] <= S.BRIDGE_WIN["x"][1])
               & (X_surf[:, 2] >= S.BRIDGE_WIN["z"][0]) & (X_surf[:, 2] <= S.BRIDGE_WIN["z"][1]))
    s_c = float((s_grid * p_norm).sum() / p_norm.sum())

    def _wfn(p):
        return lambda xg: np.interp(xg[:, 0] - p + s_c, s_grid, p_norm, left=0.0, right=0.0)

    cdir = settings()["cache"] / CACHE_NAME
    cdir.mkdir(parents=True, exist_ok=True)
    npz_path = cdir / "stations.npz"
    if npz_path.exists() and not force:
        print(f"cached: {npz_path} (use --force to re-solve)")
        return json.loads((cdir / "meta.json").read_text(encoding="utf-8"))

    solver, U_ff, idx_free, m0, t_fac, n_fixed, n_ties = factorize(case, nodes, t0, t1, m_tools)
    print(f"  K + PARDISO factorized ({len(idx_free)} free dofs, {n_fixed} fixed, {n_ties} tie rows) in {t_fac:.1f} s;"
          f" rss {_rss_gb():.2f} GB", flush=True)

    # reference: the pick load of d1c49 itself (uniform 3 mm flats), compared with CalculiX's solution
    F_ref_front = tet10.face_load(
        m0, faces_by_wall["front_low"],
        lambda xg: ((np.abs(xg[:, 0] - S.REF_FRONT_X) <= 1.5) & (np.abs(xg[:, 2] - 14.9) < 0.7)).astype(float),
        [-0.5 * S.MU_SLIDER, 0.0, -0.5])
    F_ref_rear = tet10.face_load(
        m0, faces_by_wall["rear_low"],
        lambda xg: ((np.abs(xg[:, 0] - S.REF_REAR_X) <= 1.5) & (np.abs(xg[:, 2] - 2.9) < 0.7)).astype(float),
        [-0.5 * S.MU_SLIDER, 0.0, -0.5])
    T0 = t0
    D_mat = tet10._iso_D(S.E_PLATE, S.NU_PLATE)
    gL0, _ = tet10._grad_bary(nodes[T0[:, :4]])
    cnt = np.zeros(len(nodes))
    np.add.at(cnt, T0.ravel(), 1.0)
    inv_cnt = (1.0 / np.maximum(cnt, 1.0))[surf_nodes]
    smap = np.full(len(nodes), -1, dtype=np.int64)
    smap[surf_nodes] = np.arange(len(surf_nodes))
    ctx = (T0, D_mat, gL0, inv_cnt, smap[T0])
    s2 = S._solve_rhs_batch(solver, U_ff, idx_free, m0, surf_nodes, [F_ref_front, F_ref_rear], stress_ctx=ctx)
    b = F_ref_front[idx_free]
    x = solver.solve(U_ff, b)
    Kx = U_ff @ x + U_ff.T @ x - U_ff.diagonal() * x
    print(f"  relative residual |Kx-F|/|F| = {np.linalg.norm(Kx - b) / np.linalg.norm(b):.3e}; max |u| {np.abs(x).max():.4e} mm/N",
          flush=True)
    combo = S.REF_FRONT_N1 * s2[:, :, 0] + S.REF_REAR_N2 * s2[:, :, 1]
    vm_c = MV.vm6(combo)
    vm_ccx = fd["vm"][surf_nodes]
    pk_c, pk_x = float(vm_c[br_mask].max()), float(vm_ccx[br_mask].max())
    hi = br_mask & (vm_ccx > 0.2 * pk_x)
    rel = np.abs(vm_c[hi] - vm_ccx[hi]) / vm_ccx[hi]
    ref = dict(inhouse_bridge_peak_MPa=round(pk_c, 3), ccx_bridge_peak_MPa=round(pk_x, 3),
               diff_pct=round(100 * (pk_c / pk_x - 1), 4), p95_node_rel_diff_pct=round(100 * float(np.percentile(rel, 95)), 4),
               max_node_rel_diff_pct=round(100 * float(rel.max()), 4), n_nodes_compared=int(hi.sum()))
    print(f"  reference vs CalculiX d1c49 (bridge window): {ref}", flush=True)
    if abs(ref["diff_pct"]) > 0.5:
        raise SystemExit("in-house d1c49 reference does not reproduce CalculiX within 0.5 %: stop")

    path_tensors = []
    t_all = 0.0
    for pd in paths:
        wf = faces_by_wall[pd["wall"]]
        ps = [pd["p0_mm"] + j * pd["step_mm"] for j in range(pd["n"])]
        t1s = time.perf_counter()
        chunks = []
        for b0 in range(0, len(ps), 16):
            F_chunk = [tet10.face_load(m0, wf, _wfn(p), pd["unit_vec"]) for p in ps[b0:b0 + 16]]
            chunks.append(S._solve_rhs_batch(solver, U_ff, idx_free, m0, surf_nodes, F_chunk, stress_ctx=ctx))
            print(f"    {pd['id']} {min(b0 + 16, len(ps))}/{len(ps)} rss {_rss_gb():.2f} GB", flush=True)
        P = np.concatenate(chunks, axis=2)
        dt = time.perf_counter() - t1s
        t_all += dt
        path_tensors.append(P)
        print(f"  path {pd['id']}: n={pd['n']} in {dt:.1f} s, peak unit vm {float(MV.vm6(P.transpose(0, 2, 1)).max()):.4f} MPa/N",
              flush=True)
    solver.free_memory(everything=True)
    del solver, U_ff
    gc.collect()
    np.savez_compressed(npz_path, surf_nodes=surf_nodes, n_lite=np.int64(n_lite), ratio=np.int64(S.RATIO),
                        **{f"path_{i}": P for i, P in enumerate(path_tensors)})
    S_all, starts = MV.concat_paths(path_tensors, S.RATIO)
    meta = dict(
        station_cache=CACHE_NAME, mesh_fe_key=FE_KEY, n_vertices=int(len(surf_nodes)), n_lite=n_lite, ratio=S.RATIO,
        allowable_MPa=S.ALLOWABLE_MPA, max_live_N1=S.MAX_LIVE_N1, patch_length_mm=L_patch, starts=starts,
        paths=[{k: v for k, v in pd.items() if k != "wall"} | {"wall": pd["wall"], "start": st}
               for pd, st in zip(paths, starts)],
        supports=f"d1c49 (MID-BR pick as drawn): rear holes of both plates held, front screw rings held in y and "
                 f"tied to OutPlateV2 (6061-T6) by mean displacement in x, z (penalty {PENALTY:g} x max diag)",
        t_factorize_s=round(t_fac, 2), t_solve_all_s=round(t_all, 2), reference_vs_ccx=ref,
    )
    (cdir / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
    (HERE / "stations_d1c49_summary.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
    print("done", json.dumps({k: meta[k] for k in ("n_vertices", "t_factorize_s", "t_solve_all_s")}), flush=True)
    return meta


if __name__ == "__main__":
    run(force="--force" in sys.argv[1:])
