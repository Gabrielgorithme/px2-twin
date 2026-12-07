"""FE-MOVE study script: contact patch sizing, unit-load station solves, midpoint validation, and slow-slide checks.

Usage:
    python docs/fe/fe_move/study.py contact
    python docs/fe/fe_move/study.py stations
    python docs/fe/fe_move/study.py validate
    python docs/fe/fe_move/study.py slow_slide
    python docs/fe/fe_move/study.py all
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

from px2_twin.sims.carriage_statics import fe_tet10 as tet10  # noqa: E402
from px2_twin.twin import fe_moving as MV  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe.case import settings  # noqa: E402
from tools.fe.twin import fe_surface, interpolate, part_mesh  # noqa: E402

PART = "SliderBody_MidPlateV2#1"
ALLOWABLE_MPA = 455.0
E_PLATE = 71700.0
NU_PLATE = 0.33
IGLIDUR_W300 = {"name": "iglidur-W300", "E": 3500.0, "nu": 0.38, "Sy": 60.0}
MU_SLIDER = 0.2
REAR_HOLES = [(-229.9, 6.0), (-215.9, 6.0), (-195.4, 9.6), (-186.0, 16.0)]
REAR_HOLE_RADII = [
    1.5131662990738342,
    1.5131662990738342,
    1.5341266083737812,
    1.5131602392861283,
]
REF_FE_KEY = "a1c13faeb28921f8"
STATION_CACHE_NAME = "moving_midplate_v1"
MU_DIR = HERE
SCRATCH_STL = REPO / "scratch" / "fe_move"

# Reference MID-BR pick point (string_x_B -130.143)
REF_FRONT_X = -107.343
REF_FRONT_N1 = 150.32328416916684
REF_REAR_X = -127.343
REF_REAR_N2 = 11.730726892674477

# Three live front-pin forces from p2_pick default timeline (250 gr, EA 300):
# min: sample 30 (1.305 N), mid-draw end: sample 91 (181.385 N), max latch.close: sample 107 (356.089 N)
CONTACT_FORCES_N = [1.304890706081711, 181.3847025012664, 356.0890886674828]


def station_cache_dir() -> Path:
    return settings()["cache"] / STATION_CACHE_NAME


def _rear_fixes() -> list[dict]:
    holes = [fe.cyl([cx, 0.0, cz], [0.0, 1.0, 0.0], r, tol=0.03, body=0)
             for (cx, cz), r in zip(REAR_HOLES, REAR_HOLE_RADII)]
    return [fe.fix(holes, "xyz", label="rear_holes")]


def _make_slider_stl(name: str, xc: float, z0: float, h_across: float, flat: float,
                     bore_r: float, y0: float = 3.5, y1: float = 7.5) -> Path:
    """Create a watertight oblong slider STL in frame B (axis along y in [y0, y1])."""
    import trimesh
    from shapely.geometry import Point, box

    r_end = h_across / 2.0
    zc = z0 + r_end
    p_outer = (
        box(xc - flat / 2.0, z0, xc + flat / 2.0, z0 + h_across)
        .union(Point(xc - flat / 2.0, zc).buffer(r_end, quad_segs=24))
        .union(Point(xc + flat / 2.0, zc).buffer(r_end, quad_segs=24))
    )
    pg = p_outer.difference(Point(xc, zc).buffer(bore_r, quad_segs=24))
    pr = trimesh.creation.extrude_polygon(pg, y1 - y0)
    T = np.array([[1.0, 0.0, 0.0, 0.0],
                  [0.0, 0.0, -1.0, y1],
                  [0.0, 1.0, 0.0, 0.0],
                  [0.0, 0.0, 0.0, 1.0]], float)
    pr.apply_transform(T)
    pr.merge_vertices()
    pr.update_faces(pr.nondegenerate_faces())
    pr.fix_normals()
    if not pr.is_volume:
        raise RuntimeError(f"slider STL {name} is not a closed volume")
    SCRATCH_STL.mkdir(parents=True, exist_ok=True)
    out = SCRATCH_STL / f"{name}.stl"
    pr.export(out)
    return out


def _front_slider_case(n1_N: float, ux_slide: float = -0.02) -> dict:
    xc = REF_FRONT_X
    z_bot = 14.90
    h_across = 4.10
    flat = 3.00
    bore_r = 1.50
    zc = z_bot + h_across / 2.0
    stl = _make_slider_stl("front_slider_ref", xc, z_bot, h_across, flat, bore_r)
    stl_rel = str(stl.relative_to(REPO)).replace("\\", "/")

    bore_sel = {"cyl": [[xc, 0.0, zc], [0.0, 1.0, 0.0], bore_r], "tol": 0.03, "body": 1}
    yface_sel = {"plane": ["y", 3.5], "tol": 0.02, "body": 1}
    slave_sel = {"box": [[xc - 2.6, 3.0, z_bot - 0.05], [xc + 2.6, 8.0, z_bot + 0.25]],
                 "normal": [0.0, 0.0, -1.0], "tol": 0.05, "body": 1}
    master_sel = {"box": [[xc - 3.2, 3.0, z_bot - 0.05], [xc + 3.2, 8.0, z_bot + 0.05]],
                  "normal": [0.0, 0.0, 1.0], "tol": 0.05, "body": 0}
    fz = -0.5 * float(n1_N)
    return dict(
        name=f"femove_contact_N1_{round(n1_N, 1):.1f}".replace(".", "p"),
        geometry={"part": PART, "also": [{"stl": stl_rel}]},
        material=["7075-T6", IGLIDUR_W300],
        allowable=[ALLOWABLE_MPA, 60.0],
        h=3.0,
        first_inc=1.0,
        converge=False,
        refine=[
            dict(at=[-8.0, 5.5, 15.0], r=10.0, h=1.0),
            dict(at=[xc, 5.5, z_bot], r=2.5, h=0.60),
        ],
        fix=[
            *_rear_fixes(),
            fe.fix(yface_sel, "y", value=0.0, label="slider_y"),
            fe.fix(bore_sel, "x", value=ux_slide, label="slider_slide_x"),
        ],
        loads=[
            fe.bearing(bore_sel, [0.0, 0.0, fz]),
        ],
        contacts=[fe.contact(slave_sel, master_sel, mu=MU_SLIDER)],
        peak_in={"box": [[xc - 5.0, 3.0, z_bot - 2.0], [xc + 5.0, 8.0, z_bot + 1.0]], "body": 0},
    )


def run_contact(where: str = "local") -> dict:
    """Step 2 of FE-MOVE: real slider-on-slot contact at min, mid, max live N1 on one shared mesh."""
    from tools.fe import ccx
    from tools.fe.case import normalise
    from tools.fe.mesh import finish

    print(f"=== Step 2: contact patch sizing & linearity check (where={where}) ===", flush=True)
    results = []
    out_dir = station_cache_dir() / "contact_same_mesh"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Solve/load base mesh once from the smallest force case, then solve mid & max on the exact same mesh
    c0 = _front_slider_case(CONTACT_FORCES_N[0])
    r0 = fe.solve(c0, where=where, timeout_s=300.0, quiet=False)
    fd0 = r0.fields()
    mesh0 = finish(fd0["nodes"], fd0["tets"], fd0["body"])
    b0 = np.unique(fd0["tets"][fd0["body"] == 0])
    b1 = np.unique(fd0["tets"][fd0["body"] == 1])
    X0 = fd0["nodes"][b0]

    plate_ref_u = []
    for idx, n1 in enumerate(CONTACT_FORCES_N):
        t0 = time.perf_counter()
        if idx == 0:
            fe_key = r0["key"]
            vm = fd0["vm"]
            cp = fd0["cpress"]
            reac_fix0 = np.asarray(r0["reactions"]["FIX0"], dtype=float)
            peak_cpress = float(r0["peak_cpress"])
            max_pen = float(r0["max_penetration"])
            dt = float(r0["solve_s"])
        else:
            tag = f"same_N1_{round(n1, 1):.1f}".replace(".", "p")
            inp = out_dir / f"{tag}.inp"
            frd_p = out_dir / f"{tag}.frd"
            dat_p = out_dir / f"{tag}.dat"
            c = normalise(_front_slider_case(n1))
            ccx.write_inp(inp, mesh0, c)
            if not frd_p.exists() or not dat_p.exists():
                run = ccx.run_ccx(inp, where=where, timeout_s=300.0)
                dt = float(run["secs"])
            else:
                dt = 0.0
            frd = ccx.read_frd(frd_p, len(mesh0.nodes))
            reac = ccx.read_reactions(dat_p)
            fe_key = f"{r0['key']}:{tag}"
            vm = ccx.von_mises(frd["STRESS"])
            cp = frd["CONTACT"][:, 3]
            copen = frd["CONTACT"][:, 0]
            reac_fix0 = np.asarray(reac["FIX0"], dtype=float)
            peak_cpress = float(np.nanmax(cp))
            max_pen = float(max(0.0, -np.nanmin(copen)))
            print(f"  {tag}: solved in {dt:.1f} s, FIX0={reac_fix0.round(3).tolist()}, max_cpress={peak_cpress:.2f} MPa", flush=True)

        u0 = vm[b0] / ALLOWABLE_MPA
        plate_ref_u.append(u0.copy())

        # Slave contact pressure (cpress > 0 on slider bottom)
        cp1 = cp[b1]
        cp_ok = np.isfinite(cp1) & (cp1 > 0.01 * np.nanmax(cp1))
        X_cp = mesh0.nodes[b1[cp_ok]]
        cp_vals = cp1[cp_ok]
        x_lo, x_hi = float(X_cp[:, 0].min()), float(X_cp[:, 0].max())
        L_contact = x_hi - x_lo

        near_c = (np.abs(X0[:, 0] - REF_FRONT_X) < 5.0) & (np.abs(X0[:, 2] - 14.90) < 1.5)
        u_contact_peak = float(u0[near_c].max())

        exp_reac = np.array([0.5 * MU_SLIDER * n1, 0.0, 0.5 * n1], dtype=float)
        reac_err_pct = 100.0 * float(np.linalg.norm(reac_fix0 - exp_reac) / np.linalg.norm(exp_reac))

        s_pts = X_cp[:, 0] - REF_FRONT_X
        edges = np.linspace(-2.5, 2.5, 21)
        centers = 0.5 * (edges[:-1] + edges[1:])
        prof = []
        for a, b in zip(edges[:-1], edges[1:]):
            m = (s_pts >= a) & (s_pts < b)
            prof.append(float(cp_vals[m].mean()) if m.any() else 0.0)
        pmax = max(prof) if max(prof) > 0 else 1.0
        prof_norm = [round(v / pmax, 4) for v in prof]

        results.append(dict(
            N1_N=round(n1, 3),
            F_plate_N=[round(-0.1 * n1, 3), 0.0, round(-0.5 * n1, 3)],
            fe_key=fe_key,
            contact_x_range_mm=[round(x_lo, 3), round(x_hi, 3)],
            contact_length_mm=round(L_contact, 3),
            contact_peak_u_plate=round(u_contact_peak, 5),
            peak_cpress_MPa=round(peak_cpress, 2),
            max_penetration_mm=round(max_pen, 5),
            fix0_reaction_N=[round(float(v), 3) for v in reac_fix0],
            expected_reaction_N=[round(float(v), 3) for v in exp_reac],
            reaction_diff_pct=round(reac_err_pct, 2),
            pressure_s_mm=[round(float(v), 3) for v in centers],
            pressure_norm=prof_norm,
            solve_s=round(dt, 1),
        ))
        gc.collect()

    # Far-field linearity check: nodes farther than 1 pin/slider diameter (4.1 mm, also report 3.0 mm)
    # and outside held rear holes (> 2.5 mm from hole centers)
    d_contact = np.linalg.norm(X0 - np.array([REF_FRONT_X, 5.5, 14.90]), axis=1)
    d_holes = np.min([np.hypot(X0[:, 0] - hx, X0[:, 2] - hz) for hx, hz in REAR_HOLES], axis=0)
    far_1d = (d_contact > 4.1) & (d_holes > 2.5)
    far_3mm = (d_contact > 3.0) & (d_holes > 2.5)

    n1_max = CONTACT_FORCES_N[-1]
    u_ref_max = plate_ref_u[-1]
    peak_u_max = float(u_ref_max[far_1d].max())
    lin_diffs = {}
    worst_abs = 0.0
    worst_rel_far = 0.0
    for i, n1 in enumerate(CONTACT_FORCES_N[:-1]):
        u_scaled = plate_ref_u[i] * (n1_max / n1)
        diff_1d = np.abs(u_scaled[far_1d] - u_ref_max[far_1d])
        diff_3mm = np.abs(u_scaled[far_3mm] - u_ref_max[far_3mm])
        dmax_1d = float(diff_1d.max())
        rel_1d = dmax_1d / peak_u_max if peak_u_max > 0 else 0.0
        idx_w = int(np.nonzero(far_1d)[0][int(np.argmax(diff_1d))])
        lin_diffs[f"N1_{round(n1, 1)}"] = dict(
            max_abs_u_diff_gt_1D=round(dmax_1d, 6),
            rel_to_far_peak_gt_1D=round(rel_1d, 6),
            max_abs_u_diff_gt_3mm=round(float(diff_3mm.max()), 6),
            worst_at_B=[round(float(v), 3) for v in X0[idx_w]],
        )
        worst_abs = max(worst_abs, dmax_1d)
        worst_rel_far = max(worst_rel_far, rel_1d)

    out = dict(
        part=PART,
        ref_xF_mm=REF_FRONT_X,
        slider_model="2x1 Oblong Slider (iglidur W300, E=3500 MPa, 4.10 mm across flats, 3.00 mm flat, R2.05 ends, mu=0.2)",
        cases=results,
        linearity_far_field=lin_diffs,
        worst_abs_u_diff_gt_1D=round(worst_abs, 6),
        worst_rel_to_far_peak_gt_1D=round(worst_rel_far, 6),
        patch_length_mm=results[-1]["contact_length_mm"],
        pass_linearity=bool(worst_rel_far <= 0.03),
    )
    (MU_DIR / "contact_patch.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({
        "patch_lengths_mm": [c["contact_length_mm"] for c in results],
        "reaction_diffs_pct": [c["reaction_diff_pct"] for c in results],
        "worst_abs_u_diff_gt_1D": out["worst_abs_u_diff_gt_1D"],
        "worst_rel_to_far_peak_gt_1D": out["worst_rel_to_far_peak_gt_1D"],
        "pass_linearity": out["pass_linearity"],
    }, indent=1))
    return out


# ---------------------------------------------------------------------------------------------------- Steps 3-5
RATIO = 8
W_CHUNK = 32
MAX_LIVE_N1 = CONTACT_FORCES_N[-1]  # 356.0890886674828 N
BRIDGE_WIN = dict(x=(-26.0, 8.0), z=(6.0, 23.6))


def _load_ref_mesh():
    """Load exact C3D10 mesh from a1c13faeb28921f8 and return (fe_result, fe_fields, t10_mesh, tools_mesh, surf_nodes, n_lite)."""
    from tools.fe.mesh import finish
    r = fe.load(REF_FE_KEY)
    fd = r.fields()
    nodes, tets, body = fd["nodes"].astype(np.float64), fd["tets"].astype(np.int64), fd["body"]
    assert (body == 0).all()
    # Assert CalculiX C3D10 mid-edge ordering matches fe_tet10: (01, 12, 20, 03, 13, 23)
    for m_idx, (a, b) in enumerate(tet10._EDGES):
        mid_calc = 0.5 * (nodes[tets[:200, a]] + nodes[tets[:200, b]])
        assert np.allclose(nodes[tets[:200, 4 + m_idx]], mid_calc, atol=1e-6), f"tet10 edge {m_idx} mismatch"
    n_corner = int(tets[:, :4].max()) + 1
    m_t10 = tet10.Mesh(nodes=nodes, tets=tets, n_corner=n_corner)
    m_tools = finish(nodes, tets, body)
    tri_full, used_full = fe_surface(tets, full=True)
    tri_lite, used_lite = fe_surface(tets, full=False)
    mid_nodes = np.setdiff1d(used_full, used_lite)
    surf_nodes = np.concatenate([used_lite, mid_nodes]).astype(np.int64)
    return r, fd, m_t10, m_tools, surf_nodes, int(len(used_lite))


def _fixed_dofs(m_tools) -> np.ndarray:
    from tools.fe.mesh import fix_nodes_or_fail
    holes = [fe.cyl([cx, 0.0, cz], [0.0, 1.0, 0.0], r, tol=0.03)
             for (cx, cz), r in zip(REAR_HOLES, REAR_HOLE_RADII)]
    nid = fix_nodes_or_fail(m_tools, holes, "rear_holes")
    return np.concatenate([3 * nid, 3 * nid + 1, 3 * nid + 2])


def _wall_faces(m_tools, wall: str) -> np.ndarray:
    bf = m_tools.bfaces
    c = m_tools.bf_centroid
    n = m_tools.bf_normal
    if wall == "front_low":
        sel = ((c[:, 0] >= -176.0) & (c[:, 0] <= -13.0) & (c[:, 1] >= 3.4) & (c[:, 1] <= 7.6)
               & (c[:, 2] >= 11.5) & (c[:, 2] <= 15.15) & (n[:, 2] > 0.80))
    elif wall == "rear_low":
        sel = ((c[:, 0] >= -184.0) & (c[:, 0] <= -15.0) & (c[:, 1] >= 3.4) & (c[:, 1] <= 7.6)
               & (c[:, 2] >= 2.7) & (c[:, 2] <= 3.1) & (n[:, 2] > 0.90))
    elif wall == "rear_up":
        sel = ((c[:, 0] >= -185.5) & (c[:, 0] <= -15.0) & (c[:, 1] >= 3.4) & (c[:, 1] <= 7.6)
               & (c[:, 2] >= 8.9) & (c[:, 2] <= 9.3) & (n[:, 2] < -0.90))
    else:
        raise ValueError(wall)
    return bf[sel]


def _pressure_shape():
    cp_path = MU_DIR / "contact_patch.json"
    if not cp_path.exists():
        raise RuntimeError("Run `study.py contact` first to generate contact_patch.json")
    cp = json.loads(cp_path.read_text(encoding="utf-8"))
    last = cp["cases"][-1]
    s_grid = np.asarray(last["pressure_s_mm"], dtype=float)
    p_norm = np.asarray(last["pressure_norm"], dtype=float)
    L_patch = float(last["contact_length_mm"])
    return L_patch, s_grid, p_norm


def _path_defs(L_patch: float) -> list[dict]:
    # L_patch ~ 2.998 mm -> step <= L_patch / 3 = 0.9993 mm; n = 8*m + 1
    assert L_patch >= 2.7, f"unexpected small patch {L_patch}"
    return [
        {
            "id": "front_pin_lower_wall",
            "wall": "front_low",
            "force": {"scalar": "carriage_N1_N", "sign": "positive"},
            "position": {"coord": "rear_pin_x_B", "offset_mm": 20.0},
            "unit_vec": [-0.5 * MU_SLIDER, 0.0, -0.5],  # per 1 N of +N1 on one plate (share 1.0)
            "p0_mm": -17.0,
            "step_mm": -0.95,
            "n": 161,  # -17.0 .. -169.0 (travel -20.183 .. -160.701 + >3 mm margin both ends)
        },
        {
            "id": "rear_pin_lower_wall",
            "wall": "rear_low",
            "force": {"scalar": "carriage_N2_N", "sign": "positive"},
            "position": {"coord": "rear_pin_x_B", "offset_mm": 0.0},
            "unit_vec": [-0.5 * MU_SLIDER, 0.0, -0.5],  # per 1 N of +N2 on one plate
            "p0_mm": -105.0,
            "step_mm": -0.95,
            "n": 65,   # -105.0 .. -165.8 (positive N2 travel -111.62 .. -155.77 + >6 mm margin both ends)
        },
        {
            "id": "rear_pin_upper_wall",
            "wall": "rear_up",
            "force": {"scalar": "carriage_N2_N", "sign": "negative"},
            "position": {"coord": "rear_pin_x_B", "offset_mm": 0.0},
            "unit_vec": [-0.5 * MU_SLIDER, 0.0, 0.5],   # per 1 N of |N2| (N2 < 0) on upper wall
            "p0_mm": -36.8,
            "step_mm": -0.92,
            "n": 161,  # -36.8 .. -184.0 (negative N2 travel -40.183 .. -180.701 + >3.3 mm margin both ends)
        },
    ]


def _factorize_plate(m_t10: tet10.Mesh, m_tools):
    import pypardiso
    import scipy.sparse as sp

    t0 = time.perf_counter()
    K = tet10.assemble_K(m_t10, E_PLATE, NU_PLATE)
    fixed = _fixed_dofs(m_tools)
    free = np.ones(K.shape[0], dtype=bool)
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
    t_fac = time.perf_counter() - t0
    return solver, U_ff, idx_free, t_fac


def _solve_rhs_batch(solver, U_ff, idx_free: np.ndarray, m_t10: tet10.Mesh, surf_nodes: np.ndarray,
                     F_list: list[np.ndarray], stress_ctx: tuple | None = None) -> np.ndarray:
    """Solve a batch of nodal load vectors (ndof,) and return (n_surf, 6, len(F_list)) float32 stresses."""
    ndof = 3 * len(m_t10.nodes)
    m = len(F_list)
    rhs = np.asfortranarray(np.column_stack([F[idx_free] for F in F_list]))
    sol_ff = solver.solve(U_ff, rhs)
    if sol_ff.ndim == 1:
        sol_ff = sol_ff[:, None]
    if stress_ctx is None:
        T = m_t10.tets
        D = tet10._iso_D(E_PLATE, NU_PLATE)
        gL, _ = tet10._grad_bary(m_t10.nodes[T[:, :4]])
        cnt = np.zeros(len(m_t10.nodes), dtype=np.float64)
        np.add.at(cnt, T.ravel(), 1.0)
        inv_cnt = (1.0 / np.maximum(cnt, 1.0))[surf_nodes]
        surf_map = np.full(len(m_t10.nodes), -1, dtype=np.int64)
        surf_map[surf_nodes] = np.arange(len(surf_nodes), dtype=np.int64)
        T_surf = surf_map[T]
    else:
        T, D, gL, inv_cnt, T_surf = stress_ctx

    U_mat = np.zeros((ndof, m), dtype=np.float64)
    U_mat[idx_free, :] = sol_ff
    ue = U_mat.reshape(len(m_t10.nodes), 3, m)[T].reshape(len(T), 30, m)
    acc = np.zeros((len(surf_nodes), 6, m), dtype=np.float64)
    for n, L in enumerate(tet10._NODE_L):
        B = tet10._B_at(gL, L)
        DB = np.matmul(D, B)
        sig = np.matmul(DB, ue)
        tn = T_surf[:, n]
        keep = tn >= 0
        if keep.any():
            np.add.at(acc, tn[keep], sig[keep])
    return (acc * inv_cnt[:, None, None]).astype(np.float32)


def _ccx_unit_case(name: str, wall: str, p: float, unit_vec: list[float],
                   s_grid: np.ndarray, p_norm: np.ndarray) -> dict:
    """Plain CalculiX solve at one station using uniform patch over active contact width for cross-check."""
    holes = [fe.cyl([cx, 0.0, cz], [0.0, 1.0, 0.0], r, tol=0.03)
             for (cx, cz), r in zip(REAR_HOLES, REAR_HOLE_RADII)]
    s_nz = s_grid[p_norm > 0.05]
    x_lo, x_hi = p + float(s_nz.min()) - 0.125, p + float(s_nz.max()) + 0.125
    if wall == "front_low":
        sel = {"box": [[x_lo, 3.0, 14.0], [x_hi, 8.0, 15.2]], "normal": [0.0, 0.0, 1.0], "tol": 0.02, "centroid": True}
        ref_pt = [p, 5.5, 14.9]
    elif wall == "rear_low":
        sel = {"box": [[x_lo, 3.0, 2.2], [x_hi, 8.0, 3.6]], "normal": [0.0, 0.0, 1.0], "tol": 0.02, "centroid": True}
        ref_pt = [p, 5.5, 2.9]
    else:
        sel = {"box": [[x_lo, 3.0, 8.4], [x_hi, 8.0, 9.8]], "normal": [0.0, 0.0, -1.0], "tol": 0.02, "centroid": True}
        ref_pt = [p, 5.5, 9.1]
    (bx0, bx1), (bz0, bz1) = BRIDGE_WIN["x"], BRIDGE_WIN["z"]
    return dict(
        name=name,
        geometry={"part": PART},
        material="7075-T6",
        allowable=ALLOWABLE_MPA,
        h=2.5,
        converge=False,
        refine=[dict(at=[-8.0, 5.5, 15.0], r=14.0, h=0.6), dict(at=ref_pt, r=2.5, h=0.5)],
        fix=[fe.fix(holes)],
        loads=[fe.force(sel, unit_vec)],
        peak_in={"box": [[bx0, 3.0, bz0], [bx1, 8.0, bz1]]},
    )


def run_stations(where: str = "local", force: bool = False) -> dict:
    """Step 3 of FE-MOVE: factorize once, solve all unit-load stations, cross-check 3 stations with CalculiX."""
    from tools.fe import ccx
    from tools.fe.case import normalise

    print("=== Step 3: unit-load station solves (factorize once) & CalculiX cross-check ===", flush=True)
    L_patch, s_grid, p_norm = _pressure_shape()
    paths = _path_defs(L_patch)
    r_ref, fd_ref, m_t10, m_tools, surf_nodes, n_lite = _load_ref_mesh()
    faces_by_wall = {w: _wall_faces(m_tools, w) for w in ("front_low", "rear_low", "rear_up")}
    X_surf = m_t10.nodes[surf_nodes]
    br_mask = ((X_surf[:, 0] >= BRIDGE_WIN["x"][0]) & (X_surf[:, 0] <= BRIDGE_WIN["x"][1])
               & (X_surf[:, 2] >= BRIDGE_WIN["z"][0]) & (X_surf[:, 2] <= BRIDGE_WIN["z"][1]))
    d_holes_surf = np.min([np.hypot(X_surf[:, 0] - hx, X_surf[:, 2] - hz) for hx, hz in REAR_HOLES], axis=0)
    non_hole_mask = d_holes_surf > 2.5

    s_c = float((s_grid * p_norm).sum() / p_norm.sum())

    def _wfn(p):
        return lambda xg: np.interp(xg[:, 0] - p + s_c, s_grid, p_norm, left=0.0, right=0.0)

    cdir = station_cache_dir()
    cdir.mkdir(parents=True, exist_ok=True)
    npz_path = cdir / "stations.npz"

    t_fac = 0.0
    t_solve_all = 0.0
    ref_diff_pct = 0.0
    if npz_path.exists() and not force:
        z_old = np.load(npz_path)
        path_tensors = [z_old[f"path_{i}"] for i in range(len(paths))]
        old_meta_p = cdir / "meta.json"
        if old_meta_p.exists():
            old_m = json.loads(old_meta_p.read_text(encoding="utf-8"))
            t_fac = float(old_m.get("t_factorize_s", 0.0))
            t_solve_all = float(old_m.get("t_solve_all_s", 0.0))
            ref_diff_pct = float(old_m.get("ref_bridge_diff_pct", 0.0))
        print(f"  Loaded cached station tensors from {npz_path}", flush=True)
    else:
        solver, U_ff, idx_free, t_fac = _factorize_plate(m_t10, m_tools)
        print(f"  K assembled + PARDISO factorized ({len(idx_free)} free DOFs) in {t_fac:.2f} s", flush=True)

        # Solve reference point (-107.343 front_low, -127.343 rear_low) with uniform 3 mm flat first to verify solver == a1c13f
        F_ref_front = tet10.face_load(
            m_t10, faces_by_wall["front_low"],
            lambda xg: ((np.abs(xg[:, 0] - REF_FRONT_X) <= 1.5) & (np.abs(xg[:, 2] - 14.9) < 0.7)).astype(float),
            [-0.5 * MU_SLIDER, 0.0, -0.5],
        )
        F_ref_rear = tet10.face_load(
            m_t10, faces_by_wall["rear_low"],
            lambda xg: ((np.abs(xg[:, 0] - REF_REAR_X) <= 1.5) & (np.abs(xg[:, 2] - 2.9) < 0.7)).astype(float),
            [-0.5 * MU_SLIDER, 0.0, -0.5],
        )
        s_ref_2 = _solve_rhs_batch(solver, U_ff, idx_free, m_t10, surf_nodes, [F_ref_front, F_ref_rear])
        s_combo = REF_FRONT_N1 * s_ref_2[:, :, 0] + REF_REAR_N2 * s_ref_2[:, :, 1]
        vm_combo = MV.vm6(s_combo)
        vm_a1c = fd_ref["vm"][surf_nodes]
        pk_combo = float(vm_combo[br_mask].max())
        pk_a1c = float(vm_a1c[br_mask].max())
        ref_diff_pct = 100.0 * (pk_combo / pk_a1c - 1.0)
        print(f"  Exact-mesh ref cross-check vs a1c13f bridge peak: {pk_combo:.3f} vs {pk_a1c:.3f} MPa ({ref_diff_pct:+.4f}%)", flush=True)

        # Solve all stations per path in batches of 16 (F-order PARDISO + batched surface stress)
        T_all = m_t10.tets
        D_mat = tet10._iso_D(E_PLATE, NU_PLATE)
        gL_all, _ = tet10._grad_bary(m_t10.nodes[T_all[:, :4]])
        cnt_n = np.zeros(len(m_t10.nodes), dtype=np.float64)
        np.add.at(cnt_n, T_all.ravel(), 1.0)
        inv_cnt_s = (1.0 / np.maximum(cnt_n, 1.0))[surf_nodes]
        smap = np.full(len(m_t10.nodes), -1, dtype=np.int64)
        smap[surf_nodes] = np.arange(len(surf_nodes), dtype=np.int64)
        stress_ctx = (T_all, D_mat, gL_all, inv_cnt_s, smap[T_all])

        path_tensors = []
        for pd in paths:
            wf = faces_by_wall[pd["wall"]]
            ps = [pd["p0_mm"] + j * pd["step_mm"] for j in range(pd["n"])]
            t0 = time.perf_counter()
            chunks = []
            for b0 in range(0, len(ps), 16):
                F_chunk = [tet10.face_load(m_t10, wf, _wfn(p), pd["unit_vec"]) for p in ps[b0:b0 + 16]]
                chunks.append(_solve_rhs_batch(solver, U_ff, idx_free, m_t10, surf_nodes, F_chunk, stress_ctx=stress_ctx))
            S_path = np.concatenate(chunks, axis=2)
            dt_p = time.perf_counter() - t0
            t_solve_all += dt_p
            path_tensors.append(S_path)
            pk_p = float(MV.vm6(S_path.transpose(0, 2, 1)).max())
            print(f"  Path {pd['id']}: n={pd['n']}, p=[{ps[0]:.2f}..{ps[-1]:.2f}], solved in {dt_p:.1f} s, peak_unit_vm={pk_p:.4f} MPa/N", flush=True)

        solver.free_memory(everything=True)
        del solver, U_ff
        gc.collect()

        # Save raw station tensors immediately to FE cache (NOT in git)
        np.savez_compressed(
            npz_path,
            surf_nodes=surf_nodes,
            n_lite=np.int64(n_lite),
            ratio=np.int64(RATIO),
            **{f"path_{i}": P for i, P in enumerate(path_tensors)},
        )
        print(f"  Saved raw station tensors to {npz_path}", flush=True)

    # Cross-check 3 stations against plain CalculiX C3D10 on the EXACT same mesh, BCs, and nodal loads
    ccx_dir = cdir / "ccx_crosscheck"
    ccx_dir.mkdir(parents=True, exist_ok=True)
    holes = [fe.cyl([cx, 0.0, cz], [0.0, 1.0, 0.0], r, tol=0.03)
             for (cx, cz), r in zip(REAR_HOLES, REAR_HOLE_RADII)]
    base_case = normalise(dict(
        name="ccx_exact_base",
        geometry={"part": PART},
        material="7075-T6",
        allowable=ALLOWABLE_MPA,
        h=2.5,
        converge=False,
        fix=[fe.fix(holes)],
        loads=[],
    ))
    base_inp = ccx_dir / "_base.inp"
    ccx.write_inp(base_inp, m_tools, base_case)
    base_txt = base_inp.read_text(encoding="utf-8")

    ccx_checks = []
    ccx_specs = [
        ("ccx_exact_front_m107", 0, -107.25),   # j=95 on path 0: -17.0 - 95*0.95 = -107.25
        ("ccx_exact_rearlow_m135", 1, -135.40), # j=32 on path 1: -105.0 - 32*0.95 = -135.40
        ("ccx_exact_rearup_m174", 2, -174.80),  # j=150 on path 2: -36.8 - 150*0.92 = -174.80
    ]
    for cname, pidx, p_val in ccx_specs:
        pd = paths[pidx]
        j = round((p_val - pd["p0_mm"]) / pd["step_mm"])
        assert abs(pd["p0_mm"] + j * pd["step_mm"] - p_val) < 1e-6
        inp_p = ccx_dir / f"{cname}.inp"
        frd_p = ccx_dir / f"{cname}.frd"
        if not frd_p.exists():
            F_vec = tet10.face_load(m_t10, faces_by_wall[pd["wall"]], _wfn(p_val), pd["unit_vec"])
            F_3 = F_vec.reshape(-1, 3)
            nz_n = np.nonzero(np.any(F_3 != 0.0, axis=1))[0]
            cl_lines = [f"{n + 1},{d + 1},{F_3[n, d]:.9g}\n" for n in nz_n for d in range(3) if F_3[n, d] != 0.0]
            inp_txt = base_txt.replace("\n*NODE FILE\n", "\n*CLOAD\n" + "".join(cl_lines) + "*NODE FILE\n", 1)
            inp_p.write_text(inp_txt, encoding="utf-8", newline="\n")
            ccx.run_ccx(inp_p, where=where, timeout_s=300.0)
        frd = ccx.read_frd(frd_p, len(m_tools.nodes))
        vm_ccx = ccx.von_mises(frd["STRESS"])[surf_nodes]
        vm_st = MV.vm6(path_tensors[pidx][:, :, j])
        pk_st_all = float(vm_st[non_hole_mask].max())
        pk_ccx_all = float(vm_ccx[non_hole_mask].max())
        diff_all_pct = 100.0 * (pk_st_all / pk_ccx_all - 1.0)
        entry = dict(
            name=cname, path=pd["id"], p_mm=p_val,
            station_peak_vm_MPa_per_N=round(pk_st_all, 5),
            ccx_peak_vm_MPa_per_N=round(pk_ccx_all, 5),
            diff_pct=round(diff_all_pct, 4),
        )
        if pidx == 0:
            pk_st_br = float(vm_st[br_mask].max())
            pk_ccx_br = float(vm_ccx[br_mask].max())
            entry["station_bridge_vm_MPa_per_N"] = round(pk_st_br, 5)
            entry["ccx_bridge_vm_MPa_per_N"] = round(pk_ccx_br, 5)
            entry["bridge_diff_pct"] = round(100.0 * (pk_st_br / pk_ccx_br - 1.0), 4)
        ccx_checks.append(entry)
        print(f"  CCX exact-mesh check {cname}: station={pk_st_all:.5f} vs ccx={pk_ccx_all:.5f} MPa/N ({diff_all_pct:+.4f}%)", flush=True)

    # Test concat_paths + encode_two_level with contiguous per-path fine windows
    S_all, starts = MV.concat_paths(path_tensors, RATIO)
    path_ranges = [(st, P.shape[2]) for st, P in zip(starts, path_tensors)]
    eps = 0.005 * ALLOWABLE_MPA / (1.5 * MAX_LIVE_N1)
    inv_allow = 1.0 / ALLOWABLE_MPA
    m = None
    total_bytes = None
    max_dec_err_u = None
    enc_err_msg = None
    try:
        enc = MV.encode_two_level(S_all, RATIO, eps=eps, path_ranges=path_ranges, w_chunk=W_CHUNK, vm_check=True)
        max_dec_err_comp = 0.0
        max_dec_err_vm = 0.0
        max_dec_err_u = 0.0
        for pidx, (P, o) in enumerate(zip(path_tensors, starts)):
            for j in range(P.shape[2]):
                s_dec = MV.decode(enc, float(o + j))
                s_ref = P[:, :, j]
                max_dec_err_comp = max(max_dec_err_comp, float(np.abs(s_dec - s_ref).max()))
                vm_diff = np.abs(MV.vm6(s_dec) - MV.vm6(s_ref))
                max_dec_err_vm = max(max_dec_err_vm, float(vm_diff.max()))
                max_dec_err_u = max(max_dec_err_u, float(vm_diff.max()) * inv_allow)
        total_bytes = sum(enc[k].nbytes for k in ("coarse", "fine", "row"))
        m = enc["meta"]
        max_dec_err_u = round(max_dec_err_u, 6)
        print(
            f"  Two-level enc: nf={m['n_fine']}, nc={m['n_coarse']}, W={m['window']}, "
            f"n_rows={m['n_rows']}/{m['n_vertices']} ({100*m['n_rows']/m['n_vertices']:.1f}%), "
            f"size={total_bytes/1e6:.2f} MB, comp_err={max_dec_err_comp:.5f}, vm_err={max_dec_err_vm:.5f} "
            f"(2*eps={2*eps:.5f} MPa), max_dec_err_u={max_dec_err_u:.6f}",
            flush=True,
        )
    except ValueError as exc:
        enc_err_msg = str(exc)
        max_dec_err_comp = None
        max_dec_err_vm = None
        print(f"  Two-level enc skipped/diagnostic needed: {enc_err_msg}", flush=True)

    meta_out = dict(
        station_cache=STATION_CACHE_NAME,
        mesh_fe_key=REF_FE_KEY,
        n_vertices=int(len(surf_nodes)),
        n_lite=int(n_lite),
        ratio=RATIO,
        allowable_MPa=ALLOWABLE_MPA,
        max_live_N1=MAX_LIVE_N1,
        eps_MPa=eps,
        patch_length_mm=L_patch,
        starts=starts,
        paths=[{k: v for k, v in pd.items() if k != "wall"} | {"wall": pd["wall"], "start": st}
               for pd, st in zip(paths, starts)],
        encoder_meta=m,
        encoder_error=enc_err_msg,
        total_bytes=int(total_bytes) if total_bytes is not None else None,
        t_factorize_s=round(t_fac, 2),
        t_solve_all_s=round(t_solve_all, 2),
        ref_bridge_diff_pct=round(ref_diff_pct, 4),
        ccx_crosschecks=ccx_checks,
        max_dec_err_comp_MPa=round(max_dec_err_comp, 6) if max_dec_err_comp is not None else None,
        max_dec_err_vm_MPa=round(max_dec_err_vm, 6) if max_dec_err_vm is not None else None,
        max_dec_err_u=max_dec_err_u,
    )
    (cdir / "meta.json").write_text(json.dumps(meta_out, indent=1), encoding="utf-8", newline="\n")
    (MU_DIR / "stations_summary.json").write_text(json.dumps(meta_out, indent=1), encoding="utf-8", newline="\n")
    return meta_out


def run_validate() -> dict:
    """Step 4 of FE-MOVE: five direct solves halfway between stations compared to blended field."""
    print("=== Step 4: five midpoint validation solves ===", flush=True)
    L_patch, s_grid, p_norm = _pressure_shape()
    cdir = station_cache_dir()
    st_meta = json.loads((cdir / "meta.json").read_text(encoding="utf-8"))
    z = np.load(cdir / "stations.npz")
    r_ref, fd_ref, m_t10, m_tools, surf_nodes, n_lite = _load_ref_mesh()
    faces_by_wall = {w: _wall_faces(m_tools, w) for w in ("front_low", "rear_low", "rear_up")}
    X_surf = m_t10.nodes[surf_nodes]

    # Five midpoints (two near ends, three spread across all 3 paths)
    mid_specs = [
        (0, 3),    # front_low near front end (-17.0 - 3.5*0.95 = -20.325)
        (0, 50),   # front_low mid (-17.0 - 50.5*0.95 = -64.975)
        (1, 32),   # rear_low mid (-105.0 - 32.5*0.95 = -135.875)
        (0, 150),  # front_low near rear end (-17.0 - 150.5*0.95 = -160.025)
        (2, 153),  # rear_up near peak rear-pin (-36.8 - 153.5*0.92 = -178.02)
    ]

    solver, U_ff, idx_free, _ = _factorize_plate(m_t10, m_tools)
    F_mids = []
    patch_centers = []
    for pidx, j in mid_specs:
        pd = st_meta["paths"][pidx]
        p_mid = pd["p0_mm"] + (j + 0.5) * pd["step_mm"]
        wf = faces_by_wall[pd["wall"]]
        F_mids.append(tet10.face_load(
            m_t10, wf,
            lambda xg, p=p_mid: np.interp(xg[:, 0] - p, s_grid, p_norm, left=0.0, right=0.0),
            pd["unit_vec"],
        ))
        fc_xyz = m_t10.nodes[wf[:, :3]].mean(axis=1)
        w_fc = np.interp(fc_xyz[:, 0] - p_mid, s_grid, p_norm, left=0.0, right=0.0)
        z_wall = float((fc_xyz[:, 2] * w_fc).sum() / w_fc.sum()) if w_fc.sum() > 0 else (14.9 if pd["wall"] == "front_low" else (2.9 if pd["wall"] == "rear_low" else 9.1))
        patch_centers.append(np.array([p_mid, 5.5, z_wall]))
    S_mids = _solve_rhs_batch(solver, U_ff, idx_free, m_t10, surf_nodes, F_mids)
    solver.free_memory(everything=True)
    del solver, U_ff
    gc.collect()

    # Load all paths to normalize by family peak (each path's peak vm, and overall family peak)
    P_all = [z[f"path_{i}"] for i in range(len(st_meta["paths"]))]
    S_all, starts = MV.concat_paths(P_all, RATIO)
    path_ranges = [(st, P.shape[2]) for st, P in zip(starts, P_all)]
    try:
        enc = MV.encode_two_level(S_all, RATIO, eps=st_meta["eps_MPa"], path_ranges=path_ranges, w_chunk=W_CHUNK, vm_check=True)
    except ValueError:
        enc = None
    inv_allow = 1.0 / ALLOWABLE_MPA
    fam_peak_vm = max(float(MV.vm6(P.transpose(0, 2, 1)).max()) for P in P_all)
    path_peaks = [float(MV.vm6(P.transpose(0, 2, 1)).max()) for P in P_all]

    rows = []
    for k, (pidx, j) in enumerate(mid_specs):
        pd = st_meta["paths"][pidx]
        p_mid = pd["p0_mm"] + (j + 0.5) * pd["step_mm"]
        P = P_all[pidx]
        s_blend = 0.5 * (P[:, :, j] + P[:, :, j + 1])
        s_dir = S_mids[:, :, k]
        vm_blend = MV.vm6(s_blend)
        vm_dir = MV.vm6(s_dir)
        u_dir = vm_dir * inv_allow

        d_patch = np.linalg.norm(X_surf - patch_centers[k], axis=1)
        outside = d_patch > L_patch

        diff_abs = np.abs(vm_blend[outside] - vm_dir[outside])
        w_rel_path = float(diff_abs.max() / path_peaks[pidx])
        w_rel_fam = float(diff_abs.max() / fam_peak_vm)
        if enc is not None:
            u_enc = MV.live_u(enc, [(float(starts[pidx] + j + 0.5), 1.0)], inv_allow)
            enc_rel_fam = float(np.abs(u_enc[outside] - u_dir[outside]).max() / (fam_peak_vm * inv_allow))
        else:
            enc_rel_fam = None
        i_w = int(np.nonzero(outside)[0][int(np.argmax(diff_abs))])
        rows.append(dict(
            path=pd["id"],
            station_j=j + 0.5,
            p_mid_mm=round(p_mid, 3),
            z_wall_mm=round(float(patch_centers[k][2]), 3),
            max_vm_diff_MPa_per_N=round(float(diff_abs.max()), 5),
            err_norm_path_peak=round(w_rel_path, 5),
            err_norm_family_peak=round(w_rel_fam, 5),
            encoded_err_norm_family_peak=round(enc_rel_fam, 5) if enc_rel_fam is not None else None,
            worst_at_B=[round(float(v), 2) for v in X_surf[i_w]],
            pass_0p02=bool(w_rel_fam <= 0.02 and (enc_rel_fam is None or enc_rel_fam <= 0.02)),
        ))
        enc_s = f"{enc_rel_fam:.5f}" if enc_rel_fam is not None else "n/a"
        print(f"  Midpoint {pd['id']} @ {p_mid:.3f} mm: raw/fam_pk={w_rel_fam:.5f}, enc/fam_pk={enc_s}, raw/path_pk={w_rel_path:.5f} at {rows[-1]['worst_at_B']}", flush=True)

    enc_errs = [r["encoded_err_norm_family_peak"] for r in rows if r["encoded_err_norm_family_peak"] is not None]
    out = dict(
        patch_length_mm=L_patch,
        family_peak_vm_MPa_per_N=round(fam_peak_vm, 5),
        path_peaks_vm_MPa_per_N=[round(v, 5) for v in path_peaks],
        worst_err_path_peak=max(r["err_norm_path_peak"] for r in rows),
        worst_err_family_peak=max(r["err_norm_family_peak"] for r in rows),
        worst_encoded_err_family_peak=max(enc_errs) if enc_errs else None,
        pass_all=all(r["pass_0p02"] for r in rows),
        midpoints=rows,
    )
    (MU_DIR / "validation.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    return out


def _gmsh_slider_pair(gmsh, stl_f: str, stl_r: str) -> None:
    """Discrete gmsh geometry containing body 0 (front slider STL) and body 1 (rear slider STL)."""
    import math
    import trimesh
    from scipy.spatial import cKDTree

    stls = [Path(stl_f), Path(stl_r)]
    stl_meshes = [trimesh.load(str(p), force="mesh") for p in stls]
    boxes = [sm.bounds for sm in stl_meshes]
    for p in stls:
        gmsh.merge(str(p))
    gmsh.model.mesh.classifySurfaces(math.radians(40), True, True, math.pi)
    gmsh.model.mesh.createGeometry()
    s = [t for _, t in gmsh.model.getEntities(2)]
    trees = [cKDTree(sm.vertices) for sm in stl_meshes]
    groups = [[], []]
    for t in s:
        b = np.array(gmsh.model.getBoundingBox(2, t))
        inside = [i for i, bb in enumerate(boxes) if np.all(b[:3] >= bb[0] - 1e-3) and np.all(b[3:] <= bb[1] + 1e-3)]
        if len(inside) == 1:
            groups[inside[0]].append(t)
        else:
            cand = inside if inside else [0, 1]
            _, coords, _ = gmsh.model.mesh.getNodes(2, t, includeBoundary=True)
            pts = coords.reshape(-1, 3)
            if len(pts) > 64:
                pts = pts[::max(1, len(pts) // 64)]
            dists = [(float(trees[i].query(pts)[0].mean()), i) for i in cand]
            dists.sort()
            groups[dists[0][1]].append(t)
    for grp in groups:
        gmsh.model.geo.addVolume([gmsh.model.geo.addSurfaceLoop(grp)])
    gmsh.model.geo.synchronize()


def _mesh_slider_pair(stl_f: Path, stl_r: Path, xF: float, zf_bot: float,
                      xR: float, zr_con: float, h_con: float = 0.65):
    from tools.fe.mesh import build_mesh

    c_sl = {
        "geometry": {
            "py": "docs.fe.fe_move.study:_gmsh_slider_pair",
            "args": {"stl_f": str(stl_f), "stl_r": str(stl_r)},
        }
    }
    balls = [
        {"at": [float(xF), 5.5, float(zf_bot)], "r": 2.2, "h": float(h_con)},
        {"at": [float(xR), 5.5, float(zr_con)], "r": 2.2, "h": float(h_con)},
    ]
    mesh_sl, _ = build_mesh(c_sl, h=1.2, balls=balls)
    return mesh_sl


def _slow_slide_case(tag: str, xF: float, n1: float, xR: float, n2: float,
                     ux_slide: float = -0.05) -> tuple[dict, Path, Path, float, float]:
    # Body 1: front 2x1 slider at xF, z_bot = 14.90
    zf_bot = 14.90
    h_f, flat_f, bore_rf = 4.10, 3.00, 1.50
    zf_c = zf_bot + h_f / 2.0
    stl_f = _make_slider_stl(f"ss_{tag}_front", xF, zf_bot, h_f, flat_f, bore_rf)
    stl_f_rel = str(stl_f.relative_to(REPO)).replace("\\", "/")

    # Body 2: rear 4.3x0 slider at xR (z_bot=2.90 for N2>=0 or z_top=9.10 for N2<0)
    h_r, flat_r, bore_rr = 6.10, 3.00, 2.50
    if n2 >= 0.0:
        zr_bot = 2.90
        zr_c = zr_bot + h_r / 2.0
        rear_norm_plate = [0.0, 0.0, 1.0]
        rear_norm_slider = [0.0, 0.0, -1.0]
        zr_con = zr_bot
        slave_r = {"box": [[xR - 2.1, 3.0, zr_bot - 0.05], [xR + 2.1, 8.0, zr_bot + 0.25]],
                   "normal": rear_norm_slider, "tol": 0.05, "body": 2}
        master_r = {"box": [[xR - 4.5, 3.0, zr_bot - 0.05], [xR + 4.5, 8.0, zr_bot + 0.05]],
                    "normal": rear_norm_plate, "tol": 0.05, "body": 0}
    else:
        zr_top = 9.10
        zr_bot = zr_top - h_r
        zr_c = zr_top - h_r / 2.0
        rear_norm_plate = [0.0, 0.0, -1.0]
        rear_norm_slider = [0.0, 0.0, 1.0]
        zr_con = zr_top
        slave_r = {"box": [[xR - 2.1, 3.0, zr_top - 0.25], [xR + 2.1, 8.0, zr_top + 0.05]],
                   "normal": rear_norm_slider, "tol": 0.05, "body": 2}
        master_r = {"box": [[xR - 4.5, 3.0, zr_top - 0.05], [xR + 4.5, 8.0, zr_top + 0.05]],
                    "normal": rear_norm_plate, "tol": 0.05, "body": 0}

    stl_r = _make_slider_stl(f"ss_{tag}_rear", xR, zr_bot, h_r, flat_r, bore_rr)
    stl_r_rel = str(stl_r.relative_to(REPO)).replace("\\", "/")

    bore_f = {"cyl": [[xF, 0.0, zf_c], [0.0, 1.0, 0.0], bore_rf], "tol": 0.03, "body": 1}
    bore_r = {"cyl": [[xR, 0.0, zr_c], [0.0, 1.0, 0.0], bore_rr], "tol": 0.03, "body": 2}
    # Symmetric bore mid-band y constraint (avoid asymmetric Poisson bending from holding y=3.5 only)
    bore_f_ymid = {"cyl": [[xF, 0.0, zf_c], [0.0, 1.0, 0.0], bore_rf],
                   "box": [[xF - 5.0, 4.7, zf_c - 5.0], [xF + 5.0, 6.3, zf_c + 5.0]],
                   "tol": 0.05, "centroid": True, "body": 1}
    bore_r_ymid = {"cyl": [[xR, 0.0, zr_c], [0.0, 1.0, 0.0], bore_rr],
                   "box": [[xR - 5.0, 4.7, zr_c - 5.0], [xR + 5.0, 6.3, zr_c + 5.0]],
                   "tol": 0.05, "centroid": True, "body": 2}
    slave_f = {"box": [[xF - 2.1, 3.0, zf_bot - 0.05], [xF + 2.1, 8.0, zf_bot + 0.25]],
               "normal": [0.0, 0.0, -1.0], "tol": 0.05, "body": 1}
    master_f = {"box": [[xF - 4.5, 3.0, zf_bot - 0.05], [xF + 4.5, 8.0, zf_bot + 0.05]],
                "normal": [0.0, 0.0, 1.0], "tol": 0.05, "body": 0}
    case = dict(
        name=f"femove_ss_{tag}",
        geometry={"part": PART, "also": [{"stl": stl_f_rel}, {"stl": stl_r_rel}]},
        material=["7075-T6", IGLIDUR_W300, IGLIDUR_W300],
        allowable=[ALLOWABLE_MPA, 60.0, 60.0],
        h=2.5,
        first_inc=1.0,
        converge=False,
        fix=[
            *_rear_fixes(),
            fe.fix(bore_f_ymid, "y", value=0.0, label="front_ymid"),
            fe.fix(bore_f, "x", value=ux_slide, label="front_slide_x"),
            fe.fix(bore_r_ymid, "y", value=0.0, label="rear_ymid"),
            fe.fix(bore_r, "x", value=ux_slide, label="rear_slide_x"),
        ],
        loads=[
            fe.bearing(bore_f, [0.0, 0.0, -0.5 * n1]),
            fe.bearing(bore_r, [0.0, 0.0, -0.5 * n2]),
        ],
        contacts=[
            fe.contact(slave_f, master_f, mu=MU_SLIDER),
            fe.contact(slave_r, master_r, mu=MU_SLIDER),
        ],
        peak_in={"box": [[BRIDGE_WIN["x"][0], 3.0, BRIDGE_WIN["z"][0]], [BRIDGE_WIN["x"][1], 8.0, BRIDGE_WIN["z"][1]]], "body": 0},
    )
    return case, stl_f, stl_r, zf_bot, zr_con


def run_slow_slide(where: str = "local") -> dict:
    """Step 6 of FE-MOVE: compare live_u against three real 3-body sliding-contact frames on the exact a1c13f plate mesh."""
    from px2_twin.twin.service import TwinService
    from tools.fe import ccx
    from tools.fe.case import normalise
    from tools.fe.mesh import finish

    print("=== Step 6: three frames of real slow slide (exact a1c13f plate mesh) ===", flush=True)
    ans_dir = REPO / "scratch" / "twin_cache" / "answers"
    tl = None
    if ans_dir.exists():
        for p_ans in sorted(ans_dir.glob("p2_pick_*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
            d_ans = json.loads(p_ans.read_text(encoding="utf-8"))
            rq = d_ans.get("twin_request", {})
            if rq.get("bolt_gr") == 250 and rq.get("ea_kN") == 300 and rq.get("n") == 241 and rq.get("ringdown") and rq.get("smooth"):
                tl = d_ans
                break
    if tl is None:
        svc = TwinService()
        svc.warm("p2_pick")
        tl = json.loads(svc.timeline("p2_pick", bolt_gr=250, ea_kN=300, n=241, ringdown=True, smooth=True))
    samps = tl["samples"]

    # Choose early draw, mid draw with positive N2, and peak pin force
    active_idx = [i for i, s in enumerate(samps) if "carriage_N1_N" in s.get("scalars", {})]
    early_idx = next(i for i in active_idx if samps[i]["poses"]["carriage"]["origin_B"][0] + 20.0 <= -35.0)
    pos_idx = [i for i in active_idx if samps[i]["scalars"]["carriage_N2_N"]["value"] > 0.0]
    mid_idx = pos_idx[len(pos_idx) // 2] if pos_idx else active_idx[len(active_idx) // 2]
    peak_idx = max(active_idx, key=lambda i: abs(samps[i]["scalars"]["carriage_N1_N"]["value"]))
    pick_indices = [early_idx, mid_idx, peak_idx]

    cdir = station_cache_dir()
    st_meta = json.loads((cdir / "meta.json").read_text(encoding="utf-8"))
    z = np.load(cdir / "stations.npz")
    P_all = [z[f"path_{i}"] for i in range(len(st_meta["paths"]))]
    S_all, starts = MV.concat_paths(P_all, RATIO)
    path_ranges = [(st, P.shape[2]) for st, P in zip(starts, P_all)]
    enc = MV.encode_two_level(S_all, RATIO, eps=st_meta["eps_MPa"], path_ranges=path_ranges, w_chunk=W_CHUNK, vm_check=True)
    _, _, _, m_tools, surf_nodes, _ = _load_ref_mesh()
    X_surf = m_tools.nodes[surf_nodes]

    # Far-field filter: outside 1*D of either contact AND outside 2.5 mm of fixed rear holes (clamp_skip)
    d_holes = np.min([np.hypot(X_surf[:, 0] - hx, X_surf[:, 2] - hz) for hx, hz in REAR_HOLES], axis=0)
    br_mask = ((X_surf[:, 0] >= BRIDGE_WIN["x"][0]) & (X_surf[:, 0] <= BRIDGE_WIN["x"][1])
               & (X_surf[:, 2] >= BRIDGE_WIN["z"][0]) & (X_surf[:, 2] <= BRIDGE_WIN["z"][1]))

    ss_dir = cdir / "slow_slide_refmesh"
    ss_dir.mkdir(parents=True, exist_ok=True)

    frames = []
    for idx in pick_indices:
        s = samps[idx]
        xR = float(s["poses"]["carriage"]["origin_B"][0])
        xF = xR + 20.0
        n1 = float(s["scalars"]["carriage_N1_N"]["value"])
        n2 = float(s["scalars"]["carriage_N2_N"]["value"])
        tag = f"s{idx}_{s['phase']}"
        raw_case, stl_f, stl_r, zf_bot, zr_con = _slow_slide_case(tag, xF, n1, xR, n2)
        h_con = 0.55 if idx == mid_idx else 0.65
        m_sl = _mesh_slider_pair(stl_f, stl_r, xF, zf_bot, xR, zr_con, h_con=h_con)
        mesh_combined = finish(
            np.vstack([m_tools.nodes, m_sl.nodes]),
            np.vstack([m_tools.tets, m_sl.tets + len(m_tools.nodes)]),
            np.concatenate([m_tools.body, m_sl.body + 1]),
        )
        norm_case = normalise(raw_case)
        inp_p = ss_dir / f"{tag}.inp"
        frd_p = ss_dir / f"{tag}.frd"
        dat_p = ss_dir / f"{tag}.dat"
        ccx.write_inp(inp_p, mesh_combined, norm_case)
        if not frd_p.exists() or not dat_p.exists():
            print(f"  Solving CCX {tag} ({len(mesh_combined.nodes)} nodes)...", flush=True)
            ccx.run_ccx(inp_p, where=where, timeout_s=900.0)
        frd = ccx.read_frd(frd_p, len(mesh_combined.nodes))
        reac = ccx.read_reactions(dat_p)
        # Exact plate surface nodes (0..len(m_tools.nodes)-1): ZERO interpolation
        u_contact = np.maximum(ccx.von_mises(frd["STRESS"])[surf_nodes], 0.0) / ALLOWABLE_MPA

        # Compute live_u from encoded moving-load representation
        p0, p1, p2 = st_meta["paths"]
        q_f = p0["start"] + (xF - p0["p0_mm"]) / p0["step_mm"]
        if n2 >= 0:
            q_r = p1["start"] + (xR - p1["p0_mm"]) / p1["step_mm"]
        else:
            q_r = p2["start"] + (xR - p2["p0_mm"]) / p2["step_mm"]
        pins = [(q_f, abs(n1)), (q_r, abs(n2))]
        u_live = MV.live_u(enc, pins, 1.0 / ALLOWABLE_MPA)

        d_f = np.linalg.norm(X_surf - np.array([xF, 5.5, 14.9]), axis=1)
        d_r = np.linalg.norm(X_surf - np.array([xR, 5.5, zr_con]), axis=1)
        far = (d_f > 4.1) & (d_r > 6.1) & (d_holes > 2.5)
        far_pin1d = (d_f > 3.0) & (d_r > 5.0) & (d_holes > 2.5)
        in_con = (d_f <= 4.1) | (d_r <= 6.1)

        far_diff = np.abs(u_live[far] - u_contact[far])
        far_pin1d_diff = np.abs(u_live[far_pin1d] - u_contact[far_pin1d])
        i_far = int(np.nonzero(far)[0][int(np.argmax(far_diff))])
        con_diff = float(np.abs(u_live[in_con] - u_contact[in_con]).max()) if in_con.any() else 0.0

        pk_live_br = float(u_live[br_mask].max())
        pk_con_br = float(u_contact[br_mask].max())
        pk_diff_pct = 100.0 * (pk_live_br / pk_con_br - 1.0) if pk_con_br > 0 else 0.0

        pk_live_far = float(u_live[far].max())
        pk_con_far = float(u_contact[far].max())
        pk_far_pct = 100.0 * (pk_live_far / pk_con_far - 1.0) if pk_con_far > 0 else 0.0

        reac_fix0 = np.asarray(reac["FIX0"], dtype=float)
        exp_reac = np.array([0.5 * MU_SLIDER * (abs(n1) + abs(n2)), 0.0, 0.5 * (n1 + n2)], dtype=float)
        reac_diff_pct = 100.0 * float(np.linalg.norm(reac_fix0 - exp_reac) / np.linalg.norm(exp_reac))

        row = dict(
            sample_index=idx,
            phase=f"{s['phase']}/{s['segment']}",
            xF_mm=round(xF, 3),
            xR_mm=round(xR, 3),
            N1_N=round(n1, 3),
            N2_N=round(n2, 3),
            fe_key=f"{REF_FE_KEY}:ss_{tag}",
            reaction_diff_pct=round(reac_diff_pct, 2),
            pins=[[round(q, 3), round(f, 3)] for q, f in pins],
            far_field_max_u_diff=round(float(far_diff.max()), 5),
            far_1pinD_max_u_diff=round(float(far_pin1d_diff.max()), 5),
            far_field_worst_at_B=[round(float(v), 2) for v in X_surf[i_far]],
            bridge_peak_live_u=round(pk_live_br, 5),
            bridge_peak_contact_u=round(pk_con_br, 5),
            bridge_peak_diff_pct=round(pk_diff_pct, 2),
            far_peak_live_u=round(pk_live_far, 5),
            far_peak_contact_u=round(pk_con_far, 5),
            far_peak_diff_pct=round(pk_far_pct, 2),
            contact_zone_max_u_diff=round(con_diff, 5),
            pass_far_0p03=bool(float(far_diff.max()) <= 0.03),
            pass_peak_5pct=bool(abs(pk_far_pct) <= 5.0),
        )
        frames.append(row)
        print(
            f"  Frame {tag}: far_max_du={row['far_field_max_u_diff']:.5f}, "
            f"far_pk={pk_live_far:.4f} vs {pk_con_far:.4f} ({pk_far_pct:+.2f}%), "
            f"bridge_pk={pk_live_br:.4f} vs {pk_con_br:.4f} ({pk_diff_pct:+.2f}%), "
            f"contact_max_du={con_diff:.4f}, reac_diff={reac_diff_pct:.2f}%",
            flush=True,
        )
        del frd, mesh_combined, m_sl
        gc.collect()

    out = dict(
        frames=frames,
        pass_all=all(f["pass_far_0p03"] and f["pass_peak_5pct"] for f in frames),
    )
    (MU_DIR / "slow_slide.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "contact"
    if cmd == "contact":
        run_contact()
    elif cmd == "stations":
        run_stations(force="--force" in sys.argv[2:])
    elif cmd == "validate":
        run_validate()
    elif cmd == "slow_slide":
        run_slow_slide()
    elif cmd == "all":
        run_contact()
        run_stations()
        run_validate()
        run_slow_slide()
    else:
        raise SystemExit(f"Unknown command {cmd!r}")
