"""FE-MOVE3: unit-load stations on SliderBody_OutPlateV2 (one PARDISO factorisation, batched right-hand sides), the
outer-plate counterpart of stations_midplate.py.

Mesh and supports: the station study of move3.py (FE-COCK's rear-stop model on the STEP plate, four rear body holes and
the two front screw holes held xyz). Paths, all forces ON the plate, per 1 N of the scalar the backend scales them by:
  0 front_pin_lower_wall  front slot lower wall z 14.9, FE-MOVE's slider pressure profile (contact_patch.json), unit
                          vector [-0.5 mu, 0, -0.5] per 1 N of N1 (share 0.5 per outer plate = one side's whole normal,
                          FE-COCK's bound), p0 -17.0, step -0.95, n 161 (FE-MOVE's axis)
  1 rear_pin_lower_wall   rear slot lower wall z 2.9, [-0.5 mu, 0, -0.5] per 1 N of N2 > 0, p0 -105, step -0.95, n 65
  2 rear_pin_upper_wall   rear slot upper wall z 9.1, [-0.5 mu, 0, +0.5] per 1 N of |N2| (N2 < 0), p0 -36.8, -0.92, 161
  3 lever_pivot           the lever-pivot bore (-229.887, 6.0) r 1.5: a 1 N bearing load (tools/fe's own bearing
                          traction) pointing at angle theta in the x-z plane, theta = 0 .. 360 deg in 7.5 deg steps
                          (n 49): a bearing is not linear in its direction (the loaded arc turns with it), so the
                          direction is a path like a pin position
  4..6 trigger, sear, nut 1 N bearing on each pin bore in its latched-statics direction (TRIG-HW pin_forces), the same
                          tensors 9 times (a load that does not move, fe_moving.concat_paths)

Check: the in-house solve of the study's own reference load (FE-COCK's E40 rear-stop load) reproduces CalculiX's von
Mises on the same mesh (plate peak and p95 node difference).

    python docs/fe/fe_move/stations_outplate.py [--force]
    python docs/fe/fe_move/stations_outplate.py --respec    (the backend load specs only, tensors unchanged)
"""

from __future__ import annotations

import gc
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

import move3 as M3  # noqa: E402
import study as S  # noqa: E402
from px2_twin.sims.carriage_statics import fe_tet10 as tet10  # noqa: E402
from px2_twin.twin import fe_moving as MV  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe.case import settings  # noqa: E402
from tools.fe.ccx import _bearing_traction  # noqa: E402
from tools.fe.mesh import faces_or_fail, finish, fix_nodes_or_fail, traction_nodal  # noqa: E402
from tools.fe.twin import fe_surface  # noqa: E402

CACHE_NAME = "moving_outplate_v3"   # v3: the 12-17 STEP (LIMB-TWIN 12-18); v2: the 12-12 STEP (decision 14); v1 on the old STEP
E_OUT, NU_OUT = 68900.0, 0.33          # 6061-T6 (tools/fe material table)
PIVOT_STEP_DEG = 7.5
PIVOT_N = 49                            # 0 .. 360 deg
FIXED_COPIES = S.RATIO + 1


def load_specs() -> dict:
    """What the backend scales the non-slot paths by (px2_twin/twin/fe_fields._moving_pins_for_sample): the lever pivot
    by its per-plate force at its angle (px2_twin/twin/plate_loads derived scalars), each latched pin by the string on
    the nut through TRIG-HW's latched statics (pin_forces: linear in the string force plus the trigger's finger term),
    0.5 per outer plate (M3.SHARE), so force = scale * nut_string_N + offset_N."""
    sys.path.insert(0, str(REPO / "docs" / "trigger_hw"))
    import trig_hw
    f0, f1 = trig_hw.pin_forces(0.0), trig_hw.pin_forces(600.0)
    out = {"lever_pivot": dict(force={"scalar": "lever_pivot_per_outplate_N", "sign": "positive"},
                               position={"coord": "lever_pivot_angle_deg_B", "offset_mm": 0.0})}
    for name in ("trigger", "sear", "nut"):
        k = f"{name}_N"
        out[f"{name}_pin"] = dict(force={"scalar": "nut_string_N", "sign": "positive",
                                         "scale": round(M3.SHARE * (f1[k] - f0[k]) / 600.0, 6),
                                         "offset_N": round(M3.SHARE * f0[k], 3)},
                                  position=None)
    return out


def respec() -> dict:
    """Write load_specs() into the cached meta.json (and the summary) without touching the station tensors."""
    cdir = settings()["cache"] / CACHE_NAME
    meta = json.loads((cdir / "meta.json").read_text(encoding="utf-8"))
    specs = load_specs()
    for pm in meta["paths"]:
        pm.update(specs.get(pm["id"], {}))
    (cdir / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
    (HERE / "stations_outplate_summary.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(specs))
    return meta


def _rss_gb() -> float:
    try:
        import psutil
        return psutil.Process().memory_info().rss / 1e9
    except Exception:
        return float("nan")


def latched_pin_dirs() -> dict[str, list[float]]:
    """Directions (frame B x, z) of the forces the trigger, sear and nut pins put ON the plates in the latched state,
    from TRIG-HW's latched statics (docs/trigger_hw/trig_hw.py pin_forces, the friction sign that gives the larger
    nut and sear force, as TRIG-HW takes it). Its 2-D frame is taken as frame B (x, z): the string pulls the nut
    along +x as string_on_nut does in the twin (assumed)."""
    k = 1.0
    N_ns, N_st, mu = 1012.3 * k, 380.4 * k, 0.30
    n_ns = np.array([-0.0428, 0.9991])
    t_ns = np.array([n_ns[1], -n_ns[0]])
    n_st = np.array([0.9637, -0.2668])
    Fs = np.array([600.0, 0.0])
    best = None
    for sgn in (-1, 1):
        f_on_sear = N_ns * n_ns + sgn * mu * N_ns * t_ns
        nut = Fs - f_on_sear                     # nut on its pin = pin on the plates
        sear = f_on_sear - N_st * n_st
        if best is None or np.linalg.norm(nut) > np.linalg.norm(best[0]):
            best = (nut, sear)
    trig = N_st * n_st
    return {name: (v / np.linalg.norm(v)).tolist() for name, v in (("trigger", trig), ("sear", best[1]), ("nut", best[0]))}


def load_mesh():
    case = M3.station_case()
    slot = json.loads(M3.CKPT.read_text(encoding="utf-8"))["slots"]["station"]
    r = fe.load(slot["key"])
    assert r["name"] == case["name"] and r.get("status", "ok") == "ok"
    fd = r.fields()
    nodes = fd["nodes"].astype(np.float64)
    tets = fd["tets"].astype(np.int64)
    body = fd["body"]
    assert (body == 0).all()
    m_tools = finish(nodes, tets, body)
    tri_full, used_full = fe_surface(tets, full=True)
    tri_lite, used_lite = fe_surface(tets, full=False)
    surf_nodes = np.concatenate([used_lite, np.setdiff1d(used_full, used_lite)]).astype(np.int64)
    return case, r, fd, nodes, tets, m_tools, surf_nodes, int(len(used_lite))


def wall_faces(m_tools, wall: str) -> np.ndarray:
    c, n = m_tools.bf_centroid, m_tools.bf_normal
    yb = (c[:, 1] >= 10.4) & (c[:, 1] <= 12.6)
    if wall == "front_low":
        sel = yb & (c[:, 0] >= -176.0) & (c[:, 0] <= -13.0) & (c[:, 2] >= 14.7) & (c[:, 2] <= 15.1) & (n[:, 2] > 0.80)
    elif wall == "rear_low":
        sel = yb & (c[:, 0] >= -186.0) & (c[:, 0] <= -15.0) & (c[:, 2] >= 2.7) & (c[:, 2] <= 3.1) & (n[:, 2] > 0.90)
    elif wall == "rear_up":
        sel = yb & (c[:, 0] >= -186.0) & (c[:, 0] <= -15.0) & (c[:, 2] >= 8.9) & (c[:, 2] <= 9.3) & (n[:, 2] < -0.90)
    else:
        raise ValueError(wall)
    return m_tools.bfaces[sel]


def nodal_from_case_load(m_tools, ld: dict, ndof: int) -> np.ndarray:
    """The nodal load vector tools/fe writes for one case load (force spread evenly, or bearing traction)."""
    fidx = faces_or_fail(m_tools, ld["on"], "load")
    if "force" in ld:
        F = np.asarray(ld["force"], float)
        t = np.tile(F / float(m_tools.bf_area[fidx].sum()), (len(fidx), 1))
    else:
        t = _bearing_traction(m_tools, fidx, np.asarray(ld["bearing"], float), 0)
    ids, f = traction_nodal(m_tools, fidx, t)
    out = np.zeros(ndof)
    out.reshape(-1, 3)[ids] += f
    return out


def bearing_unit(m_tools, xz, F_xz, ndof: int) -> np.ndarray:
    return nodal_from_case_load(m_tools, fe.bearing(M3.bore_sel(xz), [F_xz[0], 0.0, F_xz[1]]), ndof)


def factorize(case, nodes, tets, m_tools):
    import pypardiso
    import scipy.sparse as sp
    t0 = time.perf_counter()
    m0 = tet10.Mesh(nodes=nodes, tets=tets, n_corner=0)
    K = tet10.assemble_K(m0, E_OUT, NU_OUT)
    DOF = {"x": 0, "y": 1, "z": 2}
    fixed = []
    for i, fx in enumerate(case["fix"]):
        nid = fix_nodes_or_fail(m_tools, fx["on"], f"fix {i}")
        for d in fx["dofs"]:
            fixed.append(3 * nid + DOF[d])
    fixed = np.unique(np.concatenate(fixed))
    free = np.ones(K.shape[0], bool)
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
    return solver, U_ff, idx_free, m0, time.perf_counter() - t0, int(len(fixed))


def _spill(P: np.ndarray, cdir: Path, i: int) -> Path:
    """Write one path's station tensor to the cache folder so the factorisation and the finished paths are never in
    memory together (session 7: 2.2 GB factorisation + 1 GB of results was 3.2 GB peak, over the 3 GB rule)."""
    f = cdir / f"_spill_path_{i}.npy"
    np.save(f, P)
    return f


def _unspill(t):
    return np.load(t) if isinstance(t, Path) else t


def path_defs(L_patch: float) -> list[dict]:
    """FE-MOVE's three slot paths (same axis, positions and forces as the mid plate) on the outer plate's walls."""
    out = []
    for pd in S._path_defs(L_patch):
        out.append(dict(pd))     # unit_vec [-0.5 mu, 0, -/+0.5] per 1 N of N: share 0.5 per plate (FE-COCK)
    return out


def run(force: bool = False) -> dict:
    L_patch, s_grid, p_norm = S._pressure_shape()
    paths = path_defs(L_patch)
    case, r, fd, nodes, tets, m_tools, surf_nodes, n_lite = load_mesh()
    fe_key = r["key"]
    ndof = 3 * len(nodes)
    print(f"{fe_key} ({case['name']}): {len(nodes)} nodes, {len(tets)} tets, surface {len(surf_nodes)} (lite {n_lite}); "
          f"rss {_rss_gb():.2f} GB", flush=True)
    faces_by_wall = {w: wall_faces(m_tools, w) for w in ("front_low", "rear_low", "rear_up")}
    for w, f in faces_by_wall.items():
        print(f"  wall {w}: {len(f)} faces, x {m_tools.nodes[f[:, :3]][:, :, 0].min():.1f} .. "
              f"{m_tools.nodes[f[:, :3]][:, :, 0].max():.1f}", flush=True)
    s_c = float((s_grid * p_norm).sum() / p_norm.sum())

    def _wfn(p):
        return lambda xg: np.interp(xg[:, 0] - p + s_c, s_grid, p_norm, left=0.0, right=0.0)

    cdir = settings()["cache"] / CACHE_NAME
    cdir.mkdir(parents=True, exist_ok=True)
    npz_path = cdir / "stations.npz"
    if npz_path.exists() and not force:
        print(f"cached: {npz_path} (use --force to re-solve)")
        return json.loads((cdir / "meta.json").read_text(encoding="utf-8"))

    solver, U_ff, idx_free, m0, t_fac, n_fixed = factorize(case, nodes, tets, m_tools)
    print(f"  K + PARDISO factorized ({len(idx_free)} free dofs, {n_fixed} fixed) in {t_fac:.1f} s; rss {_rss_gb():.2f} GB",
          flush=True)
    D_mat = tet10._iso_D(E_OUT, NU_OUT)
    gL0, _ = tet10._grad_bary(nodes[tets[:, :4]])
    cnt = np.zeros(len(nodes))
    np.add.at(cnt, tets.ravel(), 1.0)
    inv_cnt = (1.0 / np.maximum(cnt, 1.0))[surf_nodes]
    smap = np.full(len(nodes), -1, dtype=np.int64)
    smap[surf_nodes] = np.arange(len(surf_nodes))
    ctx = (tets, D_mat, gL0, inv_cnt, smap[tets])

    def batch(F_list):
        return S._solve_rhs_batch(solver, U_ff, idx_free, m0, surf_nodes, F_list, stress_ctx=ctx)

    # reference: the study's own load (FE-COCK E40 rear stop) vs CalculiX on the same mesh
    F_ref = sum(nodal_from_case_load(m_tools, ld, ndof) for ld in case["loads"])
    s_ref = batch([F_ref])[:, :, 0]
    vm_c = MV.vm6(s_ref)
    vm_x = fd["vm"][surf_nodes]
    X_surf = nodes[surf_nodes]
    far_holes = np.min([np.hypot(X_surf[:, 0] - cx, X_surf[:, 2] - cz) for (cx, cz), _, _ in M3.BODY_HOLES], axis=0) > 2.5
    pk_c, pk_x = float(vm_c[far_holes].max()), float(vm_x[far_holes].max())
    hi = far_holes & (vm_x > 0.2 * pk_x)
    rel = np.abs(vm_c[hi] - vm_x[hi]) / vm_x[hi]
    ref = dict(inhouse_peak_MPa=round(pk_c, 3), ccx_peak_MPa=round(pk_x, 3), diff_pct=round(100 * (pk_c / pk_x - 1), 4),
               inhouse_peak_at=[round(float(v), 3) for v in X_surf[far_holes][int(np.argmax(vm_c[far_holes]))]],
               ccx_peak_at=[round(float(v), 3) for v in X_surf[far_holes][int(np.argmax(vm_x[far_holes]))]],
               p95_node_rel_diff_pct=round(100 * float(np.percentile(rel, 95)), 4), n_nodes_compared=int(hi.sum()),
               window="whole plate, more than 2.5 mm from the six held holes")
    print(f"  reference vs CalculiX {fe_key}: {ref}", flush=True)
    if abs(ref["diff_pct"]) > 2.0:
        raise SystemExit(f"in-house reference for {fe_key} does not reproduce CalculiX within 2 %: stop")

    path_tensors, path_meta = [], []
    t_all = 0.0
    for pd in paths:
        wf = faces_by_wall[pd["wall"]]
        ps = [pd["p0_mm"] + j * pd["step_mm"] for j in range(pd["n"])]
        t1 = time.perf_counter()
        chunks = []
        for b0 in range(0, len(ps), 16):
            F_chunk = []
            for p in ps[b0:b0 + 16]:
                try:
                    F_chunk.append(tet10.face_load(m0, wf, _wfn(p), pd["unit_vec"]))
                except ValueError:   # patch wholly past the wall's end: no pin can sit there (zero field)
                    F_chunk.append(np.zeros(ndof))
            chunks.append(batch(F_chunk))
        P = np.concatenate(chunks, axis=2)
        del chunks
        dt = time.perf_counter() - t1
        t_all += dt
        path_tensors.append(_spill(P, cdir, len(path_tensors)))   # to disk, freed: keeps the script under 3 GB
        path_meta.append({k: v for k, v in pd.items()})
        print(f"  path {pd['id']}: n={pd['n']} in {dt:.1f} s, peak unit vm {float(MV.vm6(P.transpose(0, 2, 1)).max()):.4f} "
              f"MPa/N; rss {_rss_gb():.2f} GB", flush=True)
        del P
        gc.collect()
    # lever pivot: bearing direction as a path
    th = [j * PIVOT_STEP_DEG for j in range(PIVOT_N)]
    F_piv = [bearing_unit(m_tools, M3.PIVOT, (math.cos(math.radians(t)), math.sin(math.radians(t))), ndof) for t in th]
    P = np.concatenate([batch(F_piv[b:b + 16]) for b in range(0, len(F_piv), 16)], axis=2)
    path_tensors.append(P)
    path_meta.append(dict(id="lever_pivot", kind="bearing_direction", at_xz=list(M3.PIVOT), p0_deg=0.0,
                          step_deg=PIVOT_STEP_DEG, n=PIVOT_N,
                          note="1 N bearing ON the plate at angle theta (deg) from +x toward +z, frame B"))
    print(f"  path lever_pivot: n={PIVOT_N}, peak unit vm {float(MV.vm6(P.transpose(0, 2, 1)).max()):.4f} MPa/N", flush=True)
    dirs = latched_pin_dirs()
    for name, (x, z) in M3.PIN_HOLES.items():
        s1 = batch([bearing_unit(m_tools, (x, z), dirs[name], ndof)])
        path_tensors.append(np.repeat(s1, FIXED_COPIES, axis=2))
        path_meta.append(dict(id=f"{name}_pin", kind="fixed_bearing", at_xz=[x, z], dir_xz=dirs[name], n=FIXED_COPIES,
                              note="1 N bearing ON the plate in the latched-statics direction (TRIG-HW pin_forces)"))
        print(f"  fixed {name}: peak unit vm {float(MV.vm6(s1[:, :, 0]).max()):.4f} MPa/N", flush=True)
    solver.free_memory(everything=True)
    del solver, U_ff
    gc.collect()
    path_tensors = [_unspill(t) for t in path_tensors]
    np.savez_compressed(npz_path, surf_nodes=surf_nodes, n_lite=np.int64(n_lite), ratio=np.int64(S.RATIO),
                        s_ref=s_ref, **{f"path_{i}": P for i, P in enumerate(path_tensors)})
    _, starts = MV.concat_paths(path_tensors, S.RATIO)
    meta = dict(
        station_cache=CACHE_NAME, mesh_fe_key=fe_key, case=case["name"], n_vertices=int(len(surf_nodes)), n_lite=n_lite,
        ratio=S.RATIO, allowable_MPa=M3.ALLOWABLE, patch_length_mm=L_patch, starts=starts,
        paths=[pm | load_specs().get(pm["id"], {}) | {"start": st} for pm, st in zip(path_meta, starts)],
        supports="FE-COCK outplate model: four rear body holes and the two front screw holes held xyz",
        t_factorize_s=round(t_fac, 2), t_solve_all_s=round(t_all, 2), reference_vs_ccx=ref,
    )
    (cdir / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
    (HERE / "stations_outplate_summary.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
    for f in cdir.glob("_spill_path_*.npy"):   # single files this run wrote in its own cache folder
        f.unlink()
    print("done", json.dumps({k: meta[k] for k in ("n_vertices", "t_factorize_s", "t_solve_all_s")}), flush=True)
    return meta


if __name__ == "__main__":
    if "--respec" in sys.argv[1:]:
        respec()
    else:
        run(force="--force" in sys.argv[1:])
