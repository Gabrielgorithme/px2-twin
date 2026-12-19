"""FE-EXPORT: FE-MOVE's unit-load stations re-solved on a MidPlateV2 mesh other than FE-MOVE's a1c13faeb28921f8.

The moving-load export (tools/fe/twin.py _export_moving_field) needs station tensors on exactly the display-mesh nodes of
the field's fe_key, so FE-MOVE's cache moving_midplate_v1 (ungrooved MidPlate alone, a1c13) cannot serve another study.
Two studies, both MID-BR's pick case with the front screw rings held in y (docs/fe/crosscheck/mid_br.py pick_case):
  default  d1c49d1a973acd20: 12-04 MidPlateV2 minus MID-BR's drawn groove prism -> cache moving_midplate_v2
  --final  the same case on the px2_2026-12-07_final plates (the CAD's own groove) -> cache moving_midplate_v3
  --move2  FE-MOVE2: --final plus h 0.5 balls at the front slot's rear end and the rear hole and h 0.25 balls at the
           two front screw holes (move2.station_case, checkpoint slot stations_fh) -> cache moving_midplate_v5
           (v4: the first FE-MOVE2 study 051d2348, without the front-hole balls)
MidPlateV2 (7075-T6) is tied to OutPlateV2 (6061-T6) at the two front screws by mean ring displacement in x and z (a
penalty on the mean-displacement constraint, 1e3 x the largest stiffness diagonal: 1e6 ill-conditioned the factor),
both rings held in y, rear holes of both plates held. One PARDISO factorization; the three paths of FE-MOVE
(study.py _path_defs, same contact patch shape).

Check: the in-house solve of the reference pick load reproduces CalculiX's von Mises of the study in the bridge window.

    python docs/fe/fe_move/stations_midplate.py [--final] [--force]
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

FE_KEY = "d1c49d1a973acd20"            # default; --final uses MID-BR's pick case on the final CAD plates
CACHE_NAME = "moving_midplate_v2"
E_OUT, NU_OUT = 68900.0, 0.33          # 6061-T6 (tools/fe material table)
PENALTY = float(__import__("os").environ.get("D1C49_PENALTY", "1e3"))   # tie penalty relative to the largest stiffness diagonal


def _rss_gb() -> float:
    try:
        import psutil
        return psutil.Process().memory_info().rss / 1e9
    except Exception:
        return float("nan")


def load_mesh(final_cad: bool = False, move2: bool = False):
    import mid_br as MB
    if move2:
        import move2 as M2
        case = M2.station_case()
        r = fe.load(json.loads(M2.CKPT.read_text(encoding="utf-8"))["slots"]["stations_fh"]["key"])   # solved by move2.py
        assert r["name"] == case["name"]
    else:
        case = MB.pick_case(front_y_held=True, final_cad=True) if final_cad else MB.pick_case(front_y_held=True, drawn=True)
        r = fe.solve(case, where="winder", quiet=True) if final_cad else fe.load(FE_KEY)   # cached: no new solve
    assert r.get("status", "ok") == "ok"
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


class LowRankTieSolver:
    """(K + C diag(alpha) C^T)^-1 from K's PARDISO factor by the Woodbury identity:
    x = y - Z (diag(1/alpha) + C^T Z)^-1 C^T y, with y = K^-1 b and Z = K^-1 C (C: one column per tied dof)."""

    def __init__(self, base, U, C: np.ndarray, alpha: np.ndarray):
        self.base, self.C, self.alpha = base, C, alpha
        self.Z = np.asarray(base.solve(U, C)).reshape(C.shape)
        self.M = np.diag(1.0 / alpha) + C.T @ self.Z

    def solve(self, U, b):
        y = np.asarray(self.base.solve(U, b))
        y2 = y.reshape(len(y), -1)
        return (y2 - self.Z @ np.linalg.solve(self.M, self.C.T @ y2)).reshape(y.shape)

    def apply_ties(self, x):
        """C diag(alpha) C^T x: the tie part of K x (for the residual check)."""
        x2 = x.reshape(len(x), -1)
        return (self.C @ (self.alpha[:, None] * (self.C.T @ x2))).reshape(x.shape)

    def free_memory(self, everything: bool = False):
        self.base.free_memory(everything=everything)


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
    # ties: mean u over ring a = mean u over ring b per dof, as a penalty alpha * c c^T. Each term is rank one, so it is
    # applied exactly by the Woodbury identity (LowRankTieSolver) instead of being added to K: as a dense block over
    # both rings it filled the factor (FE-MOVE2: the h 0.25 front-hole balls made the rings ~2.6x denser and the
    # factorisation ran this PC out of commit). Same penalty, same alpha, same solution.
    dmax = float(K.diagonal().max())
    cols_c, alphas = [], []
    n_ties = 0
    for i, t in enumerate(case.get("ties", [])):
        na = np.unique(m_tools.bfaces[faces_or_fail(m_tools, t["a"], f"tie {i} a")])
        nb = np.unique(m_tools.bfaces[faces_or_fail(m_tools, t["b"], f"tie {i} b")])
        assert not np.intersect1d(na, nb).size
        for d in t["dofs"]:
            idx = np.concatenate([3 * na + DOF[d], 3 * nb + DOF[d]])
            w = np.concatenate([np.full(len(na), 1.0 / len(na)), np.full(len(nb), -1.0 / len(nb))])
            alphas.append(PENALTY * dmax / float((w * w).sum()))
            c = np.zeros(ndof)
            c[idx] = w
            cols_c.append(c)
            n_ties += 1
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
    if cols_c:
        C = np.stack([c[idx_free] for c in cols_c], axis=1)
        solver = LowRankTieSolver(solver, U_ff, C, np.asarray(alphas))
    return solver, U_ff, idx_free, m0, time.perf_counter() - t_start, int(len(fixed)), n_ties


def run(force: bool = False, final_cad: bool = False, move2: bool = False) -> dict:
    L_patch, s_grid, p_norm = S._pressure_shape()
    paths = S._path_defs(L_patch)
    case, r, fd, nodes, t0, t1, m_tools, surf_nodes, n_lite = load_mesh(final_cad, move2)
    fe_key = r["key"]
    cache_name = "moving_midplate_v6" if move2 else "moving_midplate_v3" if final_cad else CACHE_NAME   # v6: move2 on px2_2026-12-17 (LIMB-TWIN 12-18); v5 on 12-07_final
    print(f"{fe_key} ({case['name']}): {len(nodes)} nodes, body0 {len(t0)} tets, body1 {len(t1)} tets, surface {len(surf_nodes)} "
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

    cdir = settings()["cache"] / cache_name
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
    if hasattr(solver, "apply_ties"):
        Kx = Kx + solver.apply_ties(x)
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
    print(f"  reference vs CalculiX {fe_key} (bridge window): {ref}", flush=True)
    # 2 % = the moving-field export's own self-check 2 limit (tools/fe/twin.py); d1c49 -0.08 %, final-CAD plate -1.34 %
    # (displacements equal CalculiX's to 0.03 %; a stiffer tie, 1e4, gave -1.72 % with an 18x larger residual)
    if abs(ref["diff_pct"]) > 2.0:
        raise SystemExit(f"in-house reference for {fe_key} does not reproduce CalculiX within 2 %: stop")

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
        station_cache=cache_name, mesh_fe_key=fe_key, case=case["name"], n_vertices=int(len(surf_nodes)), n_lite=n_lite, ratio=S.RATIO,
        allowable_MPa=S.ALLOWABLE_MPA, max_live_N1=S.MAX_LIVE_N1, patch_length_mm=L_patch, starts=starts,
        paths=[{k: v for k, v in pd.items() if k != "wall"} | {"wall": pd["wall"], "start": st}
               for pd, st in zip(paths, starts)],
        supports=f"{case['name']} (MID-BR pick): rear holes of both plates held, front screw rings held in y and "
                 f"tied to OutPlateV2 (6061-T6) by mean displacement in x, z (penalty {PENALTY:g} x max diag)",
        t_factorize_s=round(t_fac, 2), t_solve_all_s=round(t_all, 2), reference_vs_ccx=ref,
    )
    (cdir / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
    (HERE / f"stations_{case['name']}_summary.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
    print("done", json.dumps({k: meta[k] for k in ("n_vertices", "t_factorize_s", "t_solve_all_s")}), flush=True)
    return meta


if __name__ == "__main__":
    run(force="--force" in sys.argv[1:], final_cad="--final" in sys.argv[1:], move2="--move2" in sys.argv[1:])
