"""tools/fe: write the CalculiX input, run ccx here or on Winder, read the .frd and .dat back into numpy."""

from __future__ import annotations

import base64
import io
import json
import os
import re
import shutil
import subprocess
import tarfile
import time
import uuid
from pathlib import Path

import numpy as np

from . import memgate
from .case import FEError, materials_of, settings, solve_pc_label, this_pc
from .mesh import Mesh, faces_or_fail, fix_nodes_or_fail, traction_nodal

DOF = {"x": 1, "y": 2, "z": 3}


def _rot_inertia_nodal(mesh: Mesh, spec: dict) -> tuple[np.ndarray, np.ndarray]:
    """Consistent C3D10 nodal forces for D'Alembert rotational acceleration about COM yielding exact torque_Nmm."""
    el_mask = (mesh.body == int(spec["body"])) if spec.get("body") is not None else np.ones(len(mesh.tets), dtype=bool)
    tets = mesh.tets[el_mask]
    v = mesh.nodes[tets[:, :4]]  # (M, 4, 3)
    vol = np.abs(np.einsum("ij,ij->i", v[:, 1] - v[:, 0], np.cross(v[:, 2] - v[:, 0], v[:, 3] - v[:, 0]))) / 6.0
    v_tot = float(vol.sum())
    if v_tot <= 0.0:
        raise FEError("rot_inertia: selected body has zero volume")
    x_com = (vol[:, None] * v.mean(1)).sum(0) / v_tot
    ax = np.asarray(spec["axis"], float)
    ax = ax / np.linalg.norm(ax)

    # 5-point degree-3 quadrature on barycentric coordinates (exact for C3D10 linear-position x quadratic-shape integrand)
    qp = [
        (np.array([0.25, 0.25, 0.25, 0.25]), -0.8),
        (np.array([0.5, 1.0 / 6.0, 1.0 / 6.0, 1.0 / 6.0]), 0.45),
        (np.array([1.0 / 6.0, 0.5, 1.0 / 6.0, 1.0 / 6.0]), 0.45),
        (np.array([1.0 / 6.0, 1.0 / 6.0, 0.5, 1.0 / 6.0]), 0.45),
        (np.array([1.0 / 6.0, 1.0 / 6.0, 1.0 / 6.0, 0.5]), 0.45),
    ]
    I_vol = 0.0
    fe_nodal = np.zeros((len(tets), 10, 3), dtype=float)
    edge_pairs = ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))
    for L, w in qp:
        xq = np.einsum("k,mkj->mj", L, v)  # (M, 3)
        rq = xq - x_com
        r_perp = rq - np.outer(rq @ ax, ax)
        I_vol += float((vol * w * np.sum(r_perp**2, axis=1)).sum())
        N = np.empty(10, dtype=float)
        N[:4] = L * (2.0 * L - 1.0)
        for k, (a_i, b_i) in enumerate(edge_pairs, start=4):
            N[k] = 4.0 * L[a_i] * L[b_i]
        a_cross_r = np.cross(ax, rq)  # (M, 3)
        fe_nodal += (vol * w)[:, None, None] * N[None, :, None] * a_cross_r[:, None, :]

    scale = float(spec["torque_Nmm"]) / I_vol
    fe_nodal *= scale
    out = np.zeros((len(mesh.nodes), 3), dtype=float)
    np.add.at(out, tets.ravel(), fe_nodal.reshape(-1, 3))
    nz = np.any(np.abs(out) > 1e-12, axis=1)
    ids = np.nonzero(nz)[0]
    return ids, out[ids]


def _is_aux_selector(sel) -> bool:
    if isinstance(sel, list):
        return bool(sel) and all(_is_aux_selector(s) for s in sel)
    return isinstance(sel, dict) and ("point" in sel or "ball" in sel)


def _fix_frame(fx: dict, pt_xyz: np.ndarray) -> dict[str, np.ndarray]:
    """The unit vectors that "x", "y", "z" of a fix mean at a point (cyl: radial, tangential, axial)."""
    if fx.get("cyl"):
        c0 = np.asarray(fx["cyl"][0], float)
        ax = np.asarray(fx["cyl"][1], float)
        e3 = ax / np.linalg.norm(ax)
        d = pt_xyz - c0
        rad = d - float(np.dot(d, e3)) * e3
        rn = float(np.linalg.norm(rad))
        if rn > 1e-12:
            e1 = rad / rn
        else:
            perp = np.array([1.0, 0.0, 0.0]) if abs(e3[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
            e1 = np.cross(e3, perp)
            e1 /= np.linalg.norm(e1)
        e2 = np.cross(e3, e1)
        frame = {"x": e1, "y": e2, "z": e3}
    elif fx.get("rect"):
        a = np.asarray(fx["rect"][0], float)
        e1 = a / np.linalg.norm(a)
        b = np.asarray(fx["rect"][1], float)
        bp = b - float(np.dot(b, e1)) * e1
        e2 = bp / np.linalg.norm(bp)
        e3 = np.cross(e1, e2)
        frame = {"x": e1, "y": e2, "z": e3}
    else:
        frame = {"x": np.array([1.0, 0.0, 0.0]), "y": np.array([0.0, 1.0, 0.0]), "z": np.array([0.0, 0.0, 1.0])}
    return frame


def _constraint_dirs_for_fix(fx: dict, pt_xyz: np.ndarray) -> list[np.ndarray]:
    frame = _fix_frame(fx, pt_xyz)
    return [frame[d] for d in fx["dofs"]]


AXES_TOL = 1e-3   # directions closer than this (rad) are one direction


def mixed_axes(nodes: np.ndarray, fixes: list[dict], fix_nodes: list[np.ndarray]) -> dict[int, list[int]]:
    """{node: [fix indices]} for the nodes that CalculiX would hold in a wrong direction. It keeps one *TRANSFORM per node, the last
    one read, and reads the dofs of EVERY fix there in it: a mirror plane's "y" on the edge of a bore held with cyl= about y becomes the
    bore's tangent and clamps the turn (HANDLE-GRIP 12-27). A shared node whose directions come out the same either way is not listed."""
    if len(fixes) < 2 or not any(fx.get("cyl") or fx.get("rect") for fx in fixes):
        return {}
    at: dict[int, list[int]] = {}
    ids, n_in = np.unique(np.concatenate(fix_nodes), return_counts=True)
    shared = ids[n_in > 1]
    for i, nid in enumerate(fix_nodes):
        for n in np.intersect1d(nid, shared):
            at.setdefault(int(n), []).append(i)
    out = {}
    for n, who in at.items():
        last = [i for i in who if fixes[i].get("cyl") or fixes[i].get("rect")]
        if not last:
            continue
        read_in = _fix_frame(fixes[last[-1]], nodes[n])
        want = np.array([v for i in who for v in _constraint_dirs_for_fix(fixes[i], nodes[n])])
        got = np.array([read_in[d] for i in who for d in fixes[i]["dofs"]])
        if any(fixes[i].get("value") or fixes[i].get("field_key") for i in who):      # a moved support: each letter must be the same vector
            off = np.abs(want - got).max()
        else:                                                                         # held at zero: the same line, plane or space is enough
            off = np.abs(_span(want) - _span(got)).max()
        if off > AXES_TOL:
            out[n] = who
    return out


def _span(D: np.ndarray) -> np.ndarray:
    """Projector on the directions in the rows of D."""
    _, sv, vt = np.linalg.svd(D, full_matrices=False)
    q = vt[sv > AXES_TOL]
    return q.T @ q


def _joint_hold(n: int, dirs: list[np.ndarray], vals: list[float]) -> tuple[np.ndarray, list[float]]:
    """Every hold on one node as (3x3 orthonormal axes, value along each of the first r): the first r axes span the held directions."""
    D, v = np.vstack(dirs), np.asarray(vals, float)
    _, sv, vt = np.linalg.svd(D, full_matrices=True)
    r = int((sv > AXES_TOL).sum())
    if np.linalg.det(vt) < 0:
        vt[2 if r < 3 else 0] *= -1.0
    u = np.linalg.lstsq(D, v, rcond=AXES_TOL)[0]
    if np.abs(D @ u - v).max() > 1e-6 + 2 * AXES_TOL * np.abs(v).max():
        raise FEError(f"node {n + 1}: the fixes that share it move it to different places ({np.round(v, 6).tolist()} mm along {np.round(D, 3).tolist()})")
    return vt, [float(q) for q in vt[:r] @ u]


def deck_mixed_axes(inp: Path) -> int:
    """How many nodes a deck written before FE-CYL-PLANE (12-27) holds in wrong directions (mixed_axes, read back from the .inp)."""
    X, sets, tr, dofs, mode, cur = [], {}, {}, {}, None, None
    with open(inp, encoding="ascii", errors="replace") as fh:
        for ln in fh:
            if ln.startswith("*"):
                u = ln.upper().replace(" ", "").strip()
                m = re.match(r"\*(NSET,NSET|TRANSFORM,NSET)=(FIX\d+)(?:,TYPE=([CR]))?$", u)
                mode, cur = (m[1][0], (m[2], m[3])) if m else ("X" if u.startswith("*NODE,NSET") else "B" if u == "*BOUNDARY" else None, None)
                if mode == "N":
                    sets[cur[0]] = []
            elif mode == "X":
                X.append([float(q) for q in ln.split(",")[1:4]])
            elif mode == "N":
                sets[cur[0]] += [int(q) - 1 for q in ln.split(",") if q.strip()]
            elif mode == "T":
                q = np.array([float(w) for w in ln.split(",")])
                tr[cur[0]] = {"cyl": [q[:3], q[3:] - q[:3]]} if cur[1] == "C" else {"rect": [q[:3], q[3:]]}
            elif mode == "B":
                q = ln.split(",")
                if q[0] in sets:
                    k = dofs.setdefault(q[0], {})
                    k["xyz"[int(q[1]) - 1]] = float(q[3]) if len(q) > 3 else 0.0
    names = [s for s in sets if s in dofs]          # a fix_field writes node by node: it has no line of its own here
    fixes = [{"dofs": "".join(dofs[s]), "value": max(map(abs, dofs[s].values())), **tr.get(s, {})} for s in names]
    return len(mixed_axes(np.array(X), fixes, [np.unique(sets[s]) for s in names]))


def _free_load_sum(nodes_xyz: np.ndarray, nids: np.ndarray, dirs_by_node: dict[int, list[np.ndarray]],
                   nodal_ext: np.ndarray) -> list[float]:
    """Sum external nodal forces acting on UNCONSTRAINED DOFs of nids (removes CalculiX's free-DOF RF echo on shared
    symmetry edges while keeping any load shorted directly onto constrained DOFs visible as an equilibrium error)."""
    if len(nids) == 0:
        return [0.0, 0.0, 0.0]
    sub = nodal_ext[nids]
    nz = np.nonzero(np.any(sub != 0.0, axis=1))[0]
    if len(nz) == 0:
        return [0.0, 0.0, 0.0]
    tot = np.zeros(3, dtype=float)
    for k in nz:
        n = int(nids[k])
        dirs = dirs_by_node.get(n) or []
        fn = nodal_ext[n]
        if not dirs:
            tot += fn
            continue
        _, sv, vt = np.linalg.svd(np.vstack(dirs), full_matrices=False)
        basis = vt[sv > 1e-8]
        tot += fn - basis.T @ (basis @ fn)
    return [float(v) for v in tot]


def _bearing_traction(mesh: Mesh, fidx: np.ndarray, F: np.ndarray, load_idx: int) -> np.ndarray:
    """Compressive normal bearing traction t = -p * n (p >= 0) whose surface integral matches F even on asymmetric or
    partial cylindrical arcs (Winkler rigid-pin equilibrium). Fast-paths standard symmetric cosine bearing."""
    F = np.asarray(F, dtype=float)
    F_mag = float(np.linalg.norm(F))
    if F_mag == 0.0:
        return np.zeros((len(fidx), 3), dtype=float)
    fh = F / F_mag
    n = mesh.bf_normal[fidx]
    A = mesh.bf_area[fidx]
    if float(A.sum()) <= 0.0:
        raise FEError(f"load {load_idx}: selected bearing faces have zero area")
    p0 = np.clip(-(n @ fh), 0.0, None)
    tot0 = float(((-n * p0[:, None]) * A[:, None]).sum(0) @ fh)
    if tot0 <= 0.0:
        raise FEError(f"load {load_idx}: no face of the selection faces the bearing force {F.tolist()}")
    a = fh * (F_mag / tot0)
    p = np.clip(-(n @ a), 0.0, None)
    t = -n * p[:, None]
    R = (t * A[:, None]).sum(0)
    if float(np.linalg.norm(R - F)) <= 1e-8 * F_mag:
        return t

    # Asymmetric partial arc: solve min_u 0.5 * sum_k A_k max(-n_k . (Vr^T u), 0)^2 - (Vr F) . u
    nw_all = n * np.sqrt(A)[:, None]
    _, svals, vt = np.linalg.svd(nw_all, full_matrices=False)
    Vr = vt[svals > 1e-8 * svals[0]]
    F_r = Vr @ F
    u = Vr @ a

    def _eval(u_vec: np.ndarray):
        a_vec = Vr.T @ u_vec
        pk = np.clip(-(n @ a_vec), 0.0, None)
        phi = 0.5 * float((A * (pk ** 2)).sum()) - float(F_r @ u_vec)
        R_vec = -(n * (A * pk)[:, None]).sum(0)
        grad = (Vr @ R_vec) - F_r
        return phi, pk, R_vec, grad

    phi, pk, R_vec, grad = _eval(u)
    for _ in range(80):
        if float(np.linalg.norm(grad)) <= 1e-10 * F_mag:
            break
        act = pk > 0.0
        if not act.any():
            break
        nr = (n[act] * np.sqrt(A[act])[:, None]) @ Vr.T
        H = nr.T @ nr
        tr = float(np.trace(H)) / max(len(u), 1)
        base_reg = max(1e-12 * max(tr, 1.0), 1e-12)
        d = None
        for mult in (1.0, 1e3, 1e6, 1e9):
            try:
                cand = -np.linalg.solve(H + (base_reg * mult) * np.eye(len(u)), grad)
                if float(grad @ cand) < 0.0:
                    d = cand
                    break
            except np.linalg.LinAlgError:
                continue
        if d is None:
            d = -grad
        slope = float(grad @ d)
        step = 1.0
        improved = False
        for _ls in range(35):
            phi_n, pk_n, R_n, grad_n = _eval(u + step * d)
            if phi_n <= phi + 1e-4 * step * slope:
                u = u + step * d
                phi, pk, R_vec, grad = phi_n, pk_n, R_n, grad_n
                improved = True
                break
            step *= 0.5
        if not improved:
            break

    r2 = float(R_vec @ R_vec)
    if r2 > 0.0 and float(R_vec @ F) > 0.0:
        pk = pk * (float(R_vec @ F) / r2)
    return -n * pk[:, None]


def _verify_load_resultant(load_idx: int, kind: str, F_req: np.ndarray, F_actual: np.ndarray,
                           max_mag_err: float = 0.01, max_ang_deg: float = 1.0) -> dict:
    """Verify integrated nodal resultant matches requested F within 1% magnitude and 1 degree direction."""
    req = np.asarray(F_req, dtype=float)
    act = np.asarray(F_actual, dtype=float)
    req_mag = float(np.linalg.norm(req))
    act_mag = float(np.linalg.norm(act))
    if req_mag <= 1e-12:
        if act_mag > 1e-9:
            raise FEError(f"load {load_idx} ({kind}): requested zero force but nodal resultant is {act_mag:.4g} N")
        return dict(index=load_idx, kind=kind, requested_N=req.tolist(), actual_N=act.tolist(),
                    mag_err_pct=0.0, angle_err_deg=0.0)
    if act_mag <= 1e-12:
        raise FEError(f"load {load_idx} ({kind}): integrated nodal resultant is zero for requested {req.round(3).tolist()} N")
    mag_err = abs(act_mag - req_mag) / req_mag
    cos_a = float(np.clip(np.dot(req, act) / (req_mag * act_mag), -1.0, 1.0))
    ang_deg = float(np.degrees(np.arccos(cos_a)))
    if mag_err > max_mag_err or ang_deg > max_ang_deg:
        raise FEError(
            f"load {load_idx} ({kind}): nodal resultant [{act[0]:.2f}, {act[1]:.2f}, {act[2]:.2f}] N deviates from "
            f"requested [{req[0]:.2f}, {req[1]:.2f}, {req[2]:.2f}] N by {100.0 * mag_err:.2f}% / {ang_deg:.2f} deg "
            "(limit 1% / 1 deg; force lies outside compressive normal cone of selected faces — widen arc or use fe.force)"
        )
    return dict(index=load_idx, kind=kind, requested_N=req.tolist(), actual_N=act.tolist(),
                mag_err_pct=float(100.0 * mag_err), angle_err_deg=ang_deg)


# ------------------------------------------------------------------------------------------------ input file
def submodel_displacements(X: np.ndarray, global_key: str, k_near: int = 24, body: int | None = None) -> np.ndarray:
    """Displacement of a finished global solve (cache key) at the points X, from the C3D10 shape functions of the global
    tet that holds each point (largest smallest barycentric coordinate among the k nearest tets; a point just outside
    the global surface takes its nearest tet's value, barycentrics clipped). Raises if a point is > 0.5 mm outside."""
    from scipy.spatial import cKDTree
    from .case import settings
    f = np.load(Path(settings()["cache"]) / global_key / "fields.npz")
    G, T, U = f["nodes"], f["tets"], f["disp"].astype(float)
    if body is not None:
        T = T[f["body"] == body]
    lo, hi = X.min(0) - 5.0, X.max(0) + 5.0
    cen = G[T[:, :4]].mean(1)
    keep = np.nonzero(np.all((cen > lo) & (cen < hi), axis=1))[0]
    T = T[keep]
    P = G[T[:, :4]]                                    # (m, 4, 3)
    A = np.linalg.inv(np.transpose(P[:, 1:] - P[:, :1], (0, 2, 1)))   # x - p0 = M l, l = (L1, L2, L3)
    _, cand = cKDTree(P.mean(1)).query(X, k=min(k_near, len(T)))
    cand = np.asarray(cand).reshape(len(X), -1)
    l123 = np.einsum("qkij,qkj->qki", A[cand], X[:, None, :] - P[cand, 0])
    L = np.concatenate([1.0 - l123.sum(-1, keepdims=True), l123], axis=-1)   # (q, k, 4)
    best = np.argmax(L.min(-1), axis=1)
    q = np.arange(len(X))
    Lb, tb = L[q, best], cand[q, best]
    worst = float(-(Lb.min(-1) * np.cbrt(np.abs(np.linalg.det(P[tb, 1:] - P[tb, :1])))).min())
    if worst > 0.5:
        raise FEError(f"fix_field: a submodel node lies {worst:.2f} mm outside the global mesh {global_key}")
    Lb = np.clip(Lb, 0.0, None)
    Lb /= Lb.sum(1, keepdims=True)
    l0, l1, l2, l3 = Lb.T
    # ccx C3D10 order: corners 1-4, then edges 1-2, 2-3, 3-1, 1-4, 2-4, 3-4
    Nsh = np.stack([l0 * (2 * l0 - 1), l1 * (2 * l1 - 1), l2 * (2 * l2 - 1), l3 * (2 * l3 - 1),
                    4 * l0 * l1, 4 * l1 * l2, 4 * l2 * l0, 4 * l0 * l3, 4 * l1 * l3, 4 * l2 * l3], axis=1)
    return np.einsum("qa,qak->qk", Nsh, U[T[tb]])


def area_mean(mesh, faces) -> list[tuple[int, float]]:
    """(node number, weight) of the mean over the faces' area, largest weight first: a straight 6-node face holds a third of its area on each mid node,
    nothing on its corners. A node mean pulls harder where the mesh is finer."""
    w = np.zeros(len(mesh.nodes))
    np.add.at(w, mesh.bfaces[faces][:, 3:].ravel(), np.repeat(mesh.bf_area[faces] / 3.0, 3))
    n = np.nonzero(w)[0]
    n = n[np.argsort(-w[n], kind="stable")]
    return [(int(i) + 1, float(w[i] / w.sum())) for i in n]


def _turned(nodes, fixes, fix_nodes, node_axes, ids, dofs) -> list[int]:
    """Those of the nodes `ids` whose axes are not the global ones in the directions `dofs`: an *EQUATION there would pull another way."""
    out, ids = [], np.unique(ids)
    last: dict[int, dict] = {}
    for fx, nid0 in zip(fixes, fix_nodes):
        if fx.get("cyl") or fx.get("rect"):
            last.update((int(n), fx) for n in np.intersect1d(nid0, ids))
    for n in ids:
        n = int(n)
        if n not in last and n not in node_axes:
            continue
        f = _fix_frame(last[n], nodes[n]) if n not in node_axes else dict(zip("xyz", node_axes[n]))
        if any(np.linalg.norm(f[d] - np.eye(3)["xyz".index(d)]) > AXES_TOL for d in dofs):
            out.append(n)
    return out


def write_inp(path: Path, mesh: Mesh, c: dict) -> dict:
    """Write the .inp. Returns {"nonlinear": bool, "fix_sets": [...], "applied": [Fx, Fy, Fz] of the CLOADs}."""
    mats = materials_of(c, mesh.n_bodies)
    nonlinear = bool(c["contacts"]) or c["nlgeom"] or any(m["plastic"] for m in mats)
    b = io.StringIO()
    b.write("*HEADING\ntools/fe " + c["name"] + "\n*NODE, NSET=NALL\n")
    N = len(mesh.nodes)
    np.savetxt(b, np.c_[np.arange(1, N + 1), mesh.nodes], fmt="%d,%.9g,%.9g,%.9g")
    for bi in range(mesh.n_bodies):
        el = np.nonzero(mesh.body == bi)[0]
        b.write(f"*ELEMENT, TYPE=C3D10, ELSET=B{bi}\n")
        np.savetxt(b, np.c_[el + 1, mesh.tets[el] + 1], fmt="%d", delimiter=",")
    for bi, m in enumerate(mats):
        b.write(f"*MATERIAL, NAME=M{bi}\n*ELASTIC\n{m['E']:.9g},{m['nu']:.9g}\n")
        if m["plastic"]:
            b.write("*PLASTIC\n" + "".join(f"{s:.9g},{e:.9g}\n" for s, e in m["plastic"]))
        b.write(f"*SOLID SECTION, ELSET=B{bi}, MATERIAL=M{bi}\n")

    def surface(name, fidx):
        b.write(f"*SURFACE, NAME={name}, TYPE=ELEMENT\n")
        b.write("".join(f"{e + 1},S{f}\n" for e, f in zip(mesh.bf_elem[fidx], mesh.bf_face[fidx])))

    for i, ct in enumerate(c["contacts"]):
        s = faces_or_fail(mesh, ct["slave"], f"contact {i} slave")
        m = faces_or_fail(mesh, ct["master"], f"contact {i} master")
        surface(f"CS{i}", s)
        surface(f"CM{i}", m)
        k = ct.get("k") or 20.0 * min(x["E"] for x in mats)
        b.write(f"*SURFACE INTERACTION, NAME=SI{i}\n*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR\n{k:.9g}\n")
        if ct["mu"] > 0:
            b.write(f"*FRICTION\n{ct['mu']:.9g},{k / 10.0:.9g}\n")
        b.write(f"*CONTACT PAIR, INTERACTION=SI{i}, TYPE=SURFACE TO SURFACE\nCS{i},CM{i}\n")

    fix_sets, moving = [], []
    fix_node_ids: list[np.ndarray] = []
    fix_meta: list[dict] = []
    fix_nids = [fix_nodes_or_fail(mesh, fx["on"], f"fix {i}") for i, fx in enumerate(c["fix"])]
    mixed = mixed_axes(mesh.nodes, c["fix"], fix_nids)      # these get axes and holds of their own, below
    mixed_ids = np.array(sorted(mixed), dtype=np.int64)
    mixed_dirs: dict[int, tuple[list, list]] = {n: ([], []) for n in mixed}
    for i, fx in enumerate(c["fix"]):
        nid0 = fix_nids[i]
        nid = nid0 + 1
        b.write(f"*NSET, NSET=FIX{i}\n" + "\n".join(",".join(map(str, nid[j:j + 12])) for j in range(0, len(nid), 12)) + "\n")
        fix_sets.append(f"FIX{i}")
        fix_node_ids.append(nid0)
        fix_meta.append(dict(
            id=f"FIX{i}", index=i, dofs=fx["dofs"], n_nodes=int(len(nid0)),
            stabilizer=fx.get("stabilizer"), label=fx.get("label"),
            value=float(fx.get("value", 0.0)), is_aux_shape=_is_aux_selector(fx["on"]),
        ))
        if fx.get("cyl"):
            a = np.asarray(fx["cyl"][0], float)
            bpt = a + np.asarray(fx["cyl"][1], float) / np.linalg.norm(fx["cyl"][1])
            b.write(f"*TRANSFORM, NSET=FIX{i}, TYPE=C\n" + ",".join(f"{v:.9g}" for v in (*a, *bpt)) + "\n")
        elif fx.get("rect"):
            e1 = np.asarray(fx["rect"][0], float)
            e2 = np.asarray(fx["rect"][1], float)
            b.write(f"*TRANSFORM, NSET=FIX{i}, TYPE=R\n" + ",".join(f"{v:.9g}" for v in (*e1, *e2)) + "\n")
        if fx.get("field_key"):   # submodel cut faces: per-node displacement from the global solve (fe.fix_field)
            u_n = submodel_displacements(mesh.nodes[nid0], fx["field_key"], body=fx.get("field_body"))
            fix_meta[-1]["field_key"] = fx["field_key"]
            moving.extend(f"{n},{k + 1},{k + 1},{u_n[j, k]:.9g}\n" for j, n in enumerate(nid) if n - 1 not in mixed for k in range(3))
            for j, n0 in enumerate(nid0):
                if int(n0) in mixed:
                    mixed_dirs[int(n0)][0].extend(np.eye(3))
                    mixed_dirs[int(n0)][1].extend(u_n[j])
            continue
        held = f"FIX{i}"
        own = np.intersect1d(nid0, mixed_ids)
        if len(own):
            for n0 in own:
                mixed_dirs[int(n0)][0].extend(_constraint_dirs_for_fix(fx, mesh.nodes[n0]))
                mixed_dirs[int(n0)][1].extend([float(fx.get("value", 0.0))] * len(fx["dofs"]))
            rest = np.setdiff1d(nid0, own) + 1
            if len(rest) == 0:
                continue
            held = f"HELD{i}"
            b.write(f"*NSET, NSET={held}\n" + "\n".join(",".join(map(str, rest[j:j + 12])) for j in range(0, len(rest), 12)) + "\n")
        for d in fx["dofs"]:
            if fx.get("value", 0.0) == 0.0:
                b.write(f"*BOUNDARY\n{held},{DOF[d]},{DOF[d]}\n")
            else:
                moving.append(f"{held},{DOF[d]},{DOF[d]},{fx['value']:.9g}\n")

    # A node has one set of axes. Where fixes in different axes meet, it gets its own, along the directions really held (the last *TRANSFORM wins)
    node_axes: dict[int, np.ndarray] = {}
    for n0, (dirs, vals) in mixed_dirs.items():
        ax, u = _joint_hold(n0, dirs, vals)
        node_axes[n0] = ax
        b.write(f"*NSET, NSET=AXES{n0 + 1}\n{n0 + 1}\n*TRANSFORM, NSET=AXES{n0 + 1}, TYPE=R\n" + ",".join(f"{v:.12g}" for v in (*ax[0], *ax[1])) + "\n")
        for k, v in enumerate(u):
            if any(vals):
                moving.append(f"{n0 + 1},{k + 1},{k + 1},{v:.9g}\n")
            else:
                b.write(f"*BOUNDARY\n{n0 + 1},{k + 1},{k + 1}\n")

    all_fix_nid0 = np.unique(np.concatenate(fix_node_ids)) if fix_node_ids else np.zeros(0, dtype=np.int64)
    if len(all_fix_nid0):
        all_nid = all_fix_nid0 + 1
        b.write("*NSET, NSET=FIXALL\n" + "\n".join(",".join(map(str, all_nid[j:j + 12])) for j in range(0, len(all_nid), 12)) + "\n")

    for i, t in enumerate(c.get("ties", [])):
        fa, fb = faces_or_fail(mesh, t["a"], f"tie {i} a"), faces_or_fail(mesh, t["b"], f"tie {i} b")
        na, nb = np.unique(mesh.bfaces[fa]) + 1, np.unique(mesh.bfaces[fb]) + 1
        if np.intersect1d(na, nb).size:
            raise FEError(f"tie {i}: the two face sets share nodes; select faces on different bodies (body=0, body=1)")
        if len(turned := _turned(mesh.nodes, c["fix"], fix_node_ids, node_axes, np.concatenate([na, nb]) - 1, t["dofs"])):
            raise FEError(f"tie {i}: {len(turned)} of its nodes are held in other axes (cyl= or rect=), where the tie's {t['dofs']!r} would mean another "
                          "direction: keep the tie's faces off that fix")
        for d in t["dofs"]:
            terms = [(n, 1.0 / len(na)) for n in na] + [(n, -1.0 / len(nb)) for n in nb]
            if t.get("by_area"):
                terms = area_mean(mesh, fa) + [(n, -w) for n, w in area_mean(mesh, fb)]
            b.write(f"*EQUATION\n{len(terms)}\n")
            for j in range(0, len(terms), 4):   # four terms (node, dof, coefficient) per line
                b.write(",".join(f"{n},{DOF[d]},{w:.12g}" for n, w in terms[j:j + 4]) + "\n")

    b.write("*STEP, INC=1000" + (", NLGEOM" if c["nlgeom"] else "") + "\n*STATIC, SOLVER=" + c.get("solver", "PARDISO") + "\n")
    if nonlinear:
        b.write(f"{c['first_inc']:.6g},1.0\n")
    if moving:
        b.write("*BOUNDARY\n" + "".join(moving))
    applied = np.zeros(3)
    applied_effort = 0.0
    nodal_ext = np.zeros((N, 3), dtype=float)
    loads_applied: list[dict] = []
    cl, dl = [], []
    cload_g = np.zeros((N, 3), dtype=float)   # concentrated loads in the global frame (rotated on *TRANSFORM nodes)
    for i, ld in enumerate(c["loads"]):
        if "rot_inertia" in ld:
            # D'Alembert angular-acceleration body force (net force 0, exact torque about the axis): FE-CAM dynamic cases
            r_ids, r_f = _rot_inertia_nodal(mesh, ld["rot_inertia"])
            nodal_ext[r_ids] += r_f
            applied += r_f.sum(0)
            loads_applied.append(dict(index=i, kind="rot_inertia", torque_Nmm=float(ld["rot_inertia"]["torque_Nmm"]),
                                      actual_N=[float(v) for v in r_f.sum(0)]))
            cload_g[r_ids] += r_f
            continue
        fidx = faces_or_fail(mesh, ld["on"], f"load {i}")
        if "pressure" in ld:
            pval = float(ld["pressure"])
            dl += [f"{e + 1},P{f},{pval:.9g}\n" for e, f in zip(mesh.bf_elem[fidx], mesh.bf_face[fidx])]
            f_vec = -pval * (mesh.bf_normal[fidx] * mesh.bf_area[fidx, None]).sum(0)
            applied += f_vec
            applied_effort += float(abs(pval) * mesh.bf_area[fidx].sum())
            p_ids, p_f = traction_nodal(mesh, fidx, -pval * mesh.bf_normal[fidx])
            nodal_ext[p_ids] += p_f
            loads_applied.append(dict(index=i, kind="pressure", pressure_MPa=pval, actual_N=[float(v) for v in f_vec]))
            continue
        if "force" in ld:
            kind = "force"
            F = np.array(ld["force"], float)
            area_sum = float(mesh.bf_area[fidx].sum())
            if area_sum <= 0.0:
                raise FEError(f"load {i} (force): selected faces have zero area")
            t = np.tile(F / area_sum, (len(fidx), 1))
        elif "bearing" in ld:
            kind = "bearing"
            F = np.array(ld["bearing"], float)
            t = _bearing_traction(mesh, fidx, F, i)
            if np.any(np.einsum("ij,ij->i", t, mesh.bf_normal[fidx]) > 1e-12):
                raise FEError(f"load {i} (bearing): internal non-compressive bearing traction detected")
        else:
            raise FEError(f"load {i}: give 'force', 'pressure' or 'bearing'")
        ids, f = traction_nodal(mesh, fidx, t)
        f_sum = f.sum(0)
        loads_applied.append(_verify_load_resultant(i, kind, F, f_sum))
        nodal_ext[ids] += f
        applied += f_sum
        applied_effort += float(np.linalg.norm(f_sum))
        cload_g[ids] += f
    # CalculiX reads a CLOAD on a node of a *TRANSFORM set in that set's local frame: rotate those to (r, theta, z)
    node_cyl: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    for fx, nid0 in zip(c["fix"], fix_node_ids):
        if fx.get("cyl"):
            a0 = np.asarray(fx["cyl"][0], float)
            ez = np.asarray(fx["cyl"][1], float)
            ez = ez / np.linalg.norm(ez)
            for n0 in nid0:
                node_cyl[int(n0)] = (a0, ez)
    for n0 in np.nonzero(np.any(cload_g != 0.0, axis=1))[0]:
        fg = cload_g[n0]
        if int(n0) in node_axes:
            fg = node_axes[int(n0)] @ fg
        elif int(n0) in node_cyl:
            a0, ez = node_cyl[int(n0)]
            dpt = mesh.nodes[n0] - a0
            rv = dpt - (dpt @ ez) * ez
            rn = float(np.linalg.norm(rv))
            if rn > 1e-12:
                er = rv / rn
                fg = np.array([fg @ er, fg @ np.cross(ez, er), fg @ ez])
        cl += [f"{n0 + 1},{d + 1},{v:.9g}\n" for d, v in enumerate(fg) if v != 0.0]
    if cl:
        b.write("*CLOAD\n" + "".join(cl))
    if dl:
        b.write("*DLOAD\n" + "".join(dl))
    b.write("*NODE FILE\nU\n*EL FILE\nS" + (",PEEQ" if any(m["plastic"] for m in mats) else "") + "\n")
    if c["contacts"]:
        b.write("*CONTACT FILE\nCDIS,CSTR\n")
    for s in [*fix_sets, *(["FIXALL"] if len(all_fix_nid0) else [])]:
        b.write(f"*NODE PRINT, NSET={s}, TOTALS=ONLY\nRF\n")
    b.write("*END STEP\n")
    path.write_text(b.getvalue(), encoding="ascii", newline="\n")

    # Compute external nodal force acting on unconstrained DOFs of each fix / FIXALL (zero whenever loads don't touch fix nodes)
    free_ext_per_fix: dict[str, list[float]] = {}
    all_dirs_by_node: dict[int, list[np.ndarray]] = {}
    has_loaded_fix_nodes = len(all_fix_nid0) > 0 and bool(np.any(nodal_ext[all_fix_nid0] != 0.0))
    if has_loaded_fix_nodes:
        for i, (fx, nid0) in enumerate(zip(c["fix"], fix_node_ids)):
            nz_i = nid0[np.any(nodal_ext[nid0] != 0.0, axis=1)]
            dirs_i: dict[int, list[np.ndarray]] = {}
            for n in nz_i:
                ni = int(n)
                ds = _constraint_dirs_for_fix(fx, mesh.nodes[ni])
                dirs_i[ni] = ds
                all_dirs_by_node.setdefault(ni, []).extend(ds)
            free_ext_per_fix[f"FIX{i}"] = _free_load_sum(mesh.nodes, nid0, dirs_i, nodal_ext)
        free_ext_fixall = _free_load_sum(mesh.nodes, all_fix_nid0, all_dirs_by_node, nodal_ext)
    else:
        for i in range(len(c["fix"])):
            free_ext_per_fix[f"FIX{i}"] = [0.0, 0.0, 0.0]
        free_ext_fixall = [0.0, 0.0, 0.0]

    return dict(
        nonlinear=nonlinear, fix_sets=fix_sets, applied=[float(v) for v in applied],
        applied_effort=float(applied_effort), fix_meta=fix_meta, loads_applied=loads_applied,
        free_ext_per_fix=free_ext_per_fix, free_ext_fixall=free_ext_fixall, mixed_axes_nodes=len(mixed),
        rect_loaded=[int(n) + 1 for fx, nid0 in zip(c["fix"], fix_node_ids) if fx.get("rect") for n in nid0
                     if int(n) not in node_axes and np.any(cload_g[n] != 0.0)],
    )


# ------------------------------------------------------------------------------------------------ running ccx
_PS = r"""
$ErrorActionPreference='Stop'
$env:OMP_NUM_THREADS='{threads}'
$d='{dir}'
$sw=[Diagnostics.Stopwatch]::StartNew()
$p=Start-Process -FilePath '{ccx}' -ArgumentList '{job}' -WorkingDirectory $d -NoNewWindow -PassThru -RedirectStandardOutput "$d\{job}.log" -RedirectStandardError "$d\{job}.err"
$null=$p.Handle
$pk=0
while(-not $p.HasExited){{ try{{ $p.Refresh(); if($p.PeakPagedMemorySize64 -gt $pk){{$pk=$p.PeakPagedMemorySize64}} }}catch{{}}
  if($pk -gt {mem_cap}){{ $p.Kill(); Write-Output ("CCX_MEMORY {{0}} pc={{1}}" -f $pk,$env:COMPUTERNAME); exit 4 }}
  if($sw.Elapsed.TotalSeconds -gt {timeout}){{ $p.Kill(); Write-Output "CCX_TIMEOUT pc=$env:COMPUTERNAME"; exit 3 }}
  Start-Sleep -Milliseconds 150 }}
$p.WaitForExit()
Write-Output ("CCX_DONE {{0}} {{1}} {{2}} pc={{3}}" -f $p.ExitCode,$pk,[int]($sw.Elapsed.TotalMilliseconds),$env:COMPUTERNAME)
"""


def _run_local(exe: str, d: Path, job: str, threads: int, timeout_s: float, careful_gb: float | None = None,
               started=None) -> str:
    """Run ccx here; returns the same CCX_DONE / CCX_TIMEOUT / CCX_MEMORY line as the Winder script (exit, peak bytes
    of committed memory, ms, and the name of the PC that ran it). Stopped past WINDER_MAX_GB, as there (12-31: the
    run moved to a PC that solves for itself, and only the Winder script had the stop).
    careful_gb: told to other solves through the process's environment (memgate.solves_here); started: called once it runs."""
    import os

    import psutil
    pc = this_pc()
    cap = WINDER_MAX_GB * 2**30
    env = dict(os.environ, OMP_NUM_THREADS=str(threads))
    if careful_gb is not None:
        env[memgate.CAREFUL_ENV] = f"{careful_gb:.3f}"
    t0 = time.time()
    with open(d / f"{job}.log", "w") as lo, open(d / f"{job}.err", "w") as le:
        p = subprocess.Popen([exe, job], cwd=str(d), stdout=lo, stderr=le, env=env,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if started:
            started()
        pk = 0
        try:
            ps = psutil.Process(p.pid)
            while p.poll() is None:
                try:
                    mi = ps.memory_info()
                    pk = max(pk, getattr(mi, "peak_pagefile", mi.rss))
                except psutil.Error:
                    pass
                if pk > cap:
                    p.kill()
                    p.wait()
                    return f"CCX_MEMORY {pk} pc={pc}"
                if time.time() - t0 > timeout_s:
                    p.kill()
                    p.wait()
                    return f"CCX_TIMEOUT pc={pc}"
                time.sleep(0.1)
        except psutil.Error:
            p.wait()
    return f"CCX_DONE {p.returncode} {pk} {int((time.time() - t0) * 1000)} pc={pc}"


def _ps(script: str) -> list[str]:
    return ["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand",
            base64.b64encode(script.encode("utf-16-le")).decode()]


def _ssh(args: list[str], timeout: float) -> subprocess.CompletedProcess:
    s = settings()
    cmd = ["ssh", "-F", s["ssh_config"], "-o", "BatchMode=yes", "-o", "ConnectTimeout=12", s["ssh_host"], *args]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise FEError(f"{solve_pc_label(s['ssh_host'])} did not answer in time (ssh timed out): check it is on, or pass where='local'") from None
    if r.returncode == 255:
        raise FEError(f"{solve_pc_label(s['ssh_host'])} unreachable (ssh failed): check it is switched on and on the network, or pass where='local'")
    return r


def _scp(src: str, dst: str, timeout: float, cwd: Path) -> None:
    """Copy with scp. The local side is a bare file name in cwd: a drive letter ("C:") would read as a host name."""
    s = settings()
    try:
        r = subprocess.run(["scp", "-q", "-F", s["ssh_config"], "-o", "BatchMode=yes", "-o", "ConnectTimeout=12", src, dst],
                           capture_output=True, text=True, timeout=timeout, cwd=str(cwd))
    except subprocess.TimeoutExpired:
        raise FEError(f"{solve_pc_label(s['ssh_host'])}: the file copy timed out (check the network, or pass where='local')") from None
    if r.returncode != 0:
        why = next((ln for ln in r.stderr.splitlines() if ln.strip() and "key" not in ln.lower()), "no message")[:120]
        raise FEError(f"{solve_pc_label(s['ssh_host'])}: file copy failed ({why}); check it is on, or pass where='local'")


_JOB_DIR = re.compile(r"C:\\PX2work\\fe_jobs\\[A-Za-z0-9_\-]+")


def _check_job_dir(rd: str) -> str:
    r"""The only folder tools/fe ever creates or removes on Winder: one job folder C:\PX2work\fe_jobs\<name> (letters,
    digits, _ and - only): no space, dot or control character that cmd could split into a second path (a form feed
    from an unescaped "\f" once turned "rmdir /s /q C:\PX2work\fe_jobs\x" into "rmdir /s /q C:\PX2work")."""
    if not _JOB_DIR.fullmatch(rd):
        raise FEError(f"refusing to touch {rd!r} on Winder: only C:/PX2work/fe_jobs/<job> folders")
    return rd


def remote_rmdir(rd: str) -> None:
    """The one remote delete in tools/fe: removes a job folder C:\\PX2work\\fe_jobs\\<job> on Winder, nothing else
    (the path is checked by _check_job_dir before any command is built, and passed quoted)."""
    _ssh([f'cmd /c rmdir /s /q "{_check_job_dir(rd)}"'], 60)


def _runner_dir() -> Path:
    return Path(settings()["cache"]) / "_winder_queue"


def _runner_alive(max_age_s: float = 25.0) -> dict | None:
    """Return fresh heartbeat dict from desktop winder_runner, or None when inactive / bypassed."""
    if os.environ.get("PX2_WINDER_DIRECT") == "1":
        return None
    p = _runner_dir() / "runner_alive.json"
    if not p.exists():
        return None
    # The runner rewrites the file every 4 s with os.replace; on Windows a read can collide with it (PermissionError)
    # several times in a row. Retry for about 5 s before calling the runner gone: one missed read used to abort a
    # 30-min solve whose request the runner had already taken (FE-RISER2, 12-10 00:52).
    for _ in range(25):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            if time.time() - float(d.get("t", 0.0)) <= max_age_s:
                return d
            return None
        except (ValueError, OSError):
            time.sleep(0.2)
    return None


def _via_runner(op: str, wait_s: float, **payload) -> dict:
    """Submit a ping/solve request to desktop winder_runner via _winder_queue and wait for its response."""
    qdir = _runner_dir()
    qdir.mkdir(parents=True, exist_ok=True)
    req_id = f"{int(time.time() * 1000)}_{os.getpid()}_{uuid.uuid4().hex[:8]}"
    req_path = qdir / f"req_{req_id}.json"
    resp_path = qdir / f"resp_{req_id}.json"
    tmp_path = qdir / f"req_{req_id}.json.tmp"
    body = {"id": req_id, "op": op, **payload}
    tmp_path.write_text(json.dumps(body), encoding="utf-8", newline="\n")
    os.replace(tmp_path, req_path)
    deadline = time.time() + wait_s
    while time.time() < deadline:
        if resp_path.exists():
            try:
                resp = json.loads(resp_path.read_text(encoding="utf-8"))
                resp_path.unlink(missing_ok=True)
                return resp
            except (ValueError, OSError):
                time.sleep(0.1)
                continue
        if _runner_alive(180.0) is None:
            req_path.unlink(missing_ok=True)
            raise FEError("Winder runner stopped responding (no heartbeat in _winder_queue)")
        time.sleep(0.3)
    req_path.unlink(missing_ok=True)
    raise FEError(f"Winder runner timed out waiting for {op} ({wait_s:.0f} s)")


def winder_ok() -> bool:
    if _runner_alive() is not None:
        try:
            return bool(_via_runner("ping", 30.0).get("winder_ok"))
        except (FEError, OSError):
            return False
    try:
        return "ok" in _ssh(["cmd", "/c", "echo ok"], 25).stdout
    except (FEError, OSError):
        return False


def _run_winder_direct(inp: Path, timeout_s: float, threads: int | None = None) -> tuple[str, subprocess.CompletedProcess | None]:
    """Run ccx directly on Winder via SSH/SCP (used outside sandbox or by winder_runner). threads: OMP threads
    (default settings()["threads_winder"]; the runner passes fewer when its two lanes share Winder)."""
    s = settings()
    job, d = inp.stem, inp.parent
    # a random tail: the runner's two lanes can start jobs of the same name in the same millisecond
    rd = s["winder_jobs"] + "\\" + f"{job}_{int(time.time() * 1000) % 10**9}_{uuid.uuid4().hex[:4]}"
    if not rd.lower().startswith("c:\\px2work\\"):
        raise FEError("refusing to work outside C:\\PX2work on Winder")
    _check_job_dir(rd)
    r = _ssh([f'cmd /c mkdir "{rd}"'], 40)
    if r.returncode != 0:
        raise FEError(f"Winder: could not create the job folder ({r.stderr.strip()[:100]})")
    try:
        host = s["ssh_host"]
        _scp(inp.name, f"{host}:{rd.replace(chr(92), '/')}/", 600, d)
        r = _ssh(_ps(_PS.format(threads=int(threads or s["threads_winder"]), dir=rd, ccx=s["ccx_winder"], job=job,
                                timeout=int(timeout_s), mem_cap=int(WINDER_MAX_GB * 2**30))), timeout_s + 60)
        out = r.stdout
        # one quoted command: "cmd /c cd X && tar" would run tar in the outer shell (the home folder)
        r2 = _ssh([f'tar -czf "{rd}\\out.tgz" -C "{rd}" --exclude=*.inp --exclude=out.tgz .'], 600)
        if r2.returncode != 0:
            raise FEError(f"Winder: could not pack the results ({r2.stderr.strip()[:100]})")
        tgz = d / f"{job}_out.tgz"
        _scp(f"{host}:{rd.replace(chr(92), '/')}/out.tgz", tgz.name, 1800, d)
        with tarfile.open(tgz) as t:
            for m in t.getmembers():
                nm = m.name[2:] if m.name.startswith("./") else m.name
                if m.isfile() and re.fullmatch(r"[\w.\-]+", nm):
                    (d / nm).write_bytes(t.extractfile(m).read())
        tgz.unlink()
    finally:
        try:
            remote_rmdir(rd)
        except FEError:
            pass
    return out, r


# A running solve is stopped when the memory it asked for passes this (12-24: a 125 000-node contact solve grew to 16.6 GB
# on Winder's 16; at the crash of 12-23 06:48 Windows had 53 GB promised). Counted as committed memory: the working set
# never shows more than the RAM there is. The same limit holds for a solve on this PC (_run_local).
WINDER_MAX_GB = 12.0
WINDER_MAX_NODES = 250_000     # about 10 GB committed (447 000 nodes held 19.3 GB on 12-23)


def _winder_size_check(n_nodes: int | None) -> None:
    """Refuse a solve that would fill Winder's memory: on 12-23 one took 19.3 GB and Gabriel's screen there went black;
    one as big ran at that morning's blue screen. PX2_FE_MAX_NODES raises the cap when Winder is known to be free."""
    cap = int(os.environ.get("PX2_FE_MAX_NODES") or WINDER_MAX_NODES)
    if n_nodes and n_nodes > cap:
        raise FEError(f"{n_nodes} nodes is over the cap of {cap} for Winder (about {n_nodes * 4.3e-5:.0f} GB): "
                      "coarsen away from the judged spots, or ask the coordinator")


# ---- what a solve will take (the runner's estimate, 12-21 and SOLVE-ROOM; here since SOLVE-GUARD: one for both ways) ------
SHORT_S = 300.0
OVERRUN_S = 2 * SHORT_S                      # a "short" job that took longer than this was clearly wrongly estimated
CAREFUL = {"inp size, linear": 1.8, "inp size, nonlinear": 2.7, "last run": 1.7, "declared": 1.6}   # careful_peak
CAREFUL_MIN_GB = 1.5                         # CalculiX takes 1.16 to 1.25 GB here for the smallest solves (8 threads, 12-31)
DONE_RE = re.compile(r"solve done  \S+: ([A-Za-z0-9_\-]+)\.inp in [\d.]+s -> CCX_DONE 0 (\d+) (\d+)")


def runner_log() -> Path:
    """The runner's log. PX2_WINDER_RUNNER_LOG: a test runner (its own PX2_FE_CACHE queue) keeps its lines out of the run's."""
    return Path(os.environ.get("PX2_WINDER_RUNNER_LOG", r"C:\PX2work\run2_state\winder_runner.log"))


def load_history(log_path: Path) -> dict:
    """{job name: {"secs", "peak_gb"}} from the last successful Winder solve of each name in the runner log."""
    hist: dict = {}
    try:
        with open(log_path, encoding="utf-8", errors="replace") as f:
            for ln in f:
                if "on msi" in ln:
                    continue
                m = DONE_RE.search(ln)
                if m:
                    hist[m.group(1)] = {"secs": int(m.group(3)) / 1000.0, "peak_gb": int(m.group(2)) / 2**30}
    except OSError:
        pass
    return hist


def predict(req: dict, name: str, size_bytes: int, history: dict) -> tuple[float, float, str]:
    """(expected seconds, expected peak GB, how it was guessed) for a solve or pyjob request."""
    h = history.get(name)
    if req.get("expect_s") and req.get("peak_gb"):
        exp_s, pk = float(req["expect_s"]), float(req["peak_gb"])
        if h and exp_s <= SHORT_S and h["secs"] > OVERRUN_S:
            return float(h["secs"]), max(pk, float(h["peak_gb"])), f"last run, declared {exp_s:.0f} s"
        return exp_s, pk, "declared"
    if h:
        return float(h["secs"]), float(h["peak_gb"]), "last run"
    if req.get("op") == "pyjob":
        return float(req.get("expect_s") or 3600.0), float(req.get("peak_gb") or 8.0), "declared peak, time unknown"
    # medians of 802 Winder solves (12-06..12-21): linear 2.25 GB and nonlinear 3.0 GB of peak per 100 k nodes
    mb = size_bytes / 1e6
    nn = req.get("n_nodes")
    if req.get("nonlinear", True):
        pk = 3.1 * nn / 1e5 if nn else 0.5 + 0.5 * mb
        return 120.0 + 100.0 * mb, pk, "inp size, nonlinear"
    pk = 2.3 * nn / 1e5 if nn else 0.3 + 0.3 * mb
    return 10.0 + 8.0 * mb, pk, "inp size, linear"


def careful_peak(peak_gb: float, how: str) -> float:
    """The peak a solve counts with on this PC: about the 95th percentile of real / expected peak, never
    above the stop of one solve nor under what the smallest one takes. how: predict()'s."""
    f = next((v for k, v in CAREFUL.items() if k in how), max(CAREFUL.values()))
    return min(WINDER_MAX_GB, max(CAREFUL_MIN_GB, f * peak_gb))


def run_here(inp: Path, timeout_s: float, careful_gb: float, expected_gb: float, say=memgate._say) -> str:
    """Run ccx on this PC once its careful peak fits the free memory (memgate.wait_for_room); _run_local's line."""
    s = settings()
    lock = memgate.wait_for_room(careful_gb, expected_gb, f"solve {inp.stem}", say=say)
    try:
        return _run_local(s["ccx_local"], inp.parent, inp.stem, s["threads_local"], timeout_s, careful_gb, lock.release)
    finally:
        lock.close()


def run_ccx(inp: Path, where: str = "winder", timeout_s: float = 3600.0, hint: dict | None = None) -> dict:
    """Run ccx on <inp> (results next to it). where: "winder" (copy in, run, copy back, clean up) or "local" (waits
    until it fits this PC's free memory).
    hint: optional {"n_nodes": int, "nonlinear": bool} for the estimate of time and peak; the runner also uses it to put
    short solves in its short-job lane. Returns {"secs", "mem_GB", "where", "pc"} (pc: the computer name the solving PC gave; no "pc" from
    a runner started before 12-28); raises FEError with one line if the solve failed."""
    s = settings()
    job, d = inp.stem, inp.parent
    if where == "local":
        if not Path(s["ccx_local"]).exists():
            raise FEError(f"CalculiX not found at {s['ccx_local']} (set PX2_CCX, or pass where='winder')")
        size = inp.stat().st_size if inp.exists() else 0
        _, peak, how = predict(hint or {}, job, size, load_history(runner_log()))
        out, r = run_here(inp, timeout_s, careful_peak(peak, how), peak), None
    elif where == "winder":
        _winder_size_check((hint or {}).get("n_nodes"))
        if _runner_alive() is not None:
            extra = {k: v for k, v in (hint or {}).items() if k in ("n_nodes", "nonlinear", "expect_s", "peak_gb")}
            # the wait covers the queue as well as the solve (one long solve ahead of a long one is still possible);
            # a dead runner is caught sooner by its heartbeat
            resp = _via_runner("solve", timeout_s + 3720.0, inp_path=str(inp.resolve()), timeout_s=float(timeout_s), **extra)
            if not resp.get("ok"):
                raise FEError(resp.get("error") or "Winder runner failed")
            out, r = resp["out"], None
        else:
            out, r = _run_winder_direct(inp, timeout_s)
    else:
        raise FEError(f"where must be 'winder' or 'local', not '{where}'")
    log = d / f"{job}.log"
    text = log.read_text(errors="replace") if log.exists() else ""
    if "CCX_TIMEOUT" in out:
        raise FEError(f"the solve ran past {timeout_s:.0f} s and was stopped (coarsen the mesh or raise timeout_s); log: {log}")
    if "CCX_MEMORY" in out:
        raise FEError(f"the solve grew past {WINDER_MAX_GB:.0f} GB on {solved_by(out) or solve_pc_label(s['ssh_host'])} and was stopped so Windows does not run out: "
                      f"fewer nodes, less contact, or a smaller cut-out; log: {log}")
    m = re.search(r"CCX_DONE (-?\d+) (\d+) (\d+)", out)
    if not m:
        msg = ((r.stderr if r is not None else "") or out or "").strip()
        raise FEError(f"CalculiX did not start on {where} ({msg.splitlines()[-1][:140] if msg else 'no output'})")
    err = next((ln.strip() for ln in text.splitlines() if "*ERROR" in ln), None)
    if "nonpositive jacobian" in text:
        raise FEError(f"bad mesh: an element is inside-out (nonpositive jacobian); change h slightly; log: {log}")
    if "too many cutbacks" in text or "increment size smaller than minimum" in text or "best solution and residuals" in text:
        raise FEError(f"no convergence: the nonlinear solve diverged (check supports hold every body, lower contact k or first_inc); log: {log}")
    if err or int(m.group(1)) != 0 or not (d / f"{job}.frd").exists():
        raise FEError(f"CalculiX failed: {err or 'exit code ' + m.group(1)}; log: {log}")
    run = dict(secs=int(m.group(3)) / 1000.0, mem_GB=int(m.group(2)) / 2**30, where=where)
    if pc := solved_by(out):
        run["pc"] = pc
    return run


def solved_by(out: str) -> str | None:
    """The computer name in a CCX_... or PYJOB_... line ("... pc=NAME"), or None in a line from before 12-28."""
    m = re.search(r"\b(?:CCX|PYJOB)_[A-Z]+\b[^\r\n]*? pc=([\w\-.]+)", out or "")
    return m.group(1) if m else None


# ------------------------------------------------------------------------------------------------ results
def read_frd(path: Path, n_nodes: int) -> dict:
    """Last increment of each nodal result block: {"DISP": (N,3), "STRESS": (N,6: xx yy zz xy yz zx),
    "CONTACT": (N,6: COPEN CSLIP1 CSLIP2 CPRESS CSHEAR1 CSHEAR2, NaN off the slave surface), "PEEQ": (N,1)}."""
    lines = path.read_bytes().split(b"\n")
    out = {}
    i, n = 0, len(lines)
    while i < n:
        ln = lines[i]
        if ln.startswith(b" -4"):
            name = ln[3:].split()[0].decode()
            ncomp = int(ln[3:].split()[1])
            i += 1
            while lines[i].startswith(b" -5"):
                i += 1
            j = i
            while not lines[j].startswith(b" -3"):
                j += 1
            blk = [x.rstrip(b"\r") for x in lines[i:j] if x.startswith(b" -1")]
            nc = min(ncomp, (len(blk[0]) - 13) // 12) if blk else 0
            a = np.full((n_nodes, nc), np.nan)
            if blk:
                w = 13 + 12 * nc
                raw = np.array(blk, dtype=f"S{w}").view("S1").reshape(len(blk), w)
                ids = raw[:, 3:13].copy().view("S10").astype(np.int64).ravel() - 1
                a[ids] = raw[:, 13:].copy().view("S12").astype(float).reshape(len(blk), nc)
            out[name] = a
            i = j
        i += 1
    if "DISP" not in out or "STRESS" not in out:
        raise FEError(f"the result file {path} has no displacement / stress block (the solve stopped early)")
    return out


def von_mises(S: np.ndarray) -> np.ndarray:
    xx, yy, zz, xy, yz, zx = S.T
    return np.sqrt(0.5 * ((xx - yy) ** 2 + (yy - zz) ** 2 + (zz - xx) ** 2) + 3.0 * (xy**2 + yz**2 + zx**2))


def read_reactions(dat: Path) -> dict:
    """{set name: [Fx, Fy, Fz]} of the last increment, from *NODE PRINT ... TOTALS=ONLY."""
    out = {}
    if not dat.exists():
        return out
    L = dat.read_text(errors="replace").splitlines()
    for i, ln in enumerate(L):
        m = re.search(r"total force .* for set (\S+)", ln)
        if m:
            vals = next((x.split() for x in L[i + 1:i + 4] if x.strip()), None)
            if vals:
                out[m.group(1)] = [float(v) for v in vals[:3]]
    return out


def tidy(d: Path, job: str, keep_frd: bool) -> None:
    for ext in (".12d", ".cvg", ".err") + (() if keep_frd else (".frd",)):
        p = d / f"{job}{ext}"
        if p.exists():
            p.unlink()
    for p in d.glob("spooles.out"):
        p.unlink()


__all__ = ["write_inp", "run_ccx", "read_frd", "read_reactions", "von_mises", "winder_ok", "tidy", "shutil"]
