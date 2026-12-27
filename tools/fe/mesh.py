"""tools/fe: geometry -> gmsh -> second-order tetrahedra in CalculiX's C3D10 node order, boundary faces, selectors."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .case import FEError, py_callable

# CalculiX C3D10 faces (0-based local nodes): corners a, b, c then mid-edge ab, bc, ca
FACES = np.array([[0, 1, 2, 4, 5, 6], [0, 3, 1, 7, 8, 4], [1, 3, 2, 8, 9, 5], [2, 3, 0, 9, 7, 6]])


@dataclass
class Mesh:
    nodes: np.ndarray      # (N, 3) mm
    tets: np.ndarray       # (M, 10) 0-based, CalculiX order
    body: np.ndarray       # (M,) solid body index
    bfaces: np.ndarray     # (F, 6) boundary faces, node indices
    bf_elem: np.ndarray    # (F,) element of each boundary face
    bf_face: np.ndarray    # (F,) its CalculiX face number 1..4
    bf_normal: np.ndarray  # (F, 3) outward unit normal (flat, from the corners)
    bf_area: np.ndarray    # (F,)
    n_bodies: int

    @property
    def bf_centroid(self):
        return self.nodes[self.bfaces[:, :3]].mean(1)

    def edge_len(self, node: int) -> float:
        """Mean corner-to-corner edge length of the elements at a node."""
        el = np.nonzero((self.tets == node).any(1))[0][:40]
        c = self.nodes[self.tets[el][:, :4]]
        return float(np.mean([np.linalg.norm(c[:, i] - c[:, j], axis=1).mean() for i in range(4) for j in range(i)]))

    def local_stats(self, center, radius: float, body_idx: int | None = None) -> dict:
        """Local node/tet counts and mean edge lengths within radius (mm) of center."""
        return local_mesh_stats(self.nodes, self.tets, center, radius, body=self.body, body_idx=body_idx)


def _build_geometry(gmsh, g: dict) -> None:
    occ = gmsh.model.occ
    if "step" in g or "brep" in g:
        occ.importShapes(str(g.get("step") or g["brep"]))
    elif "box" in g:
        occ.addBox(*g["box"])
    elif "extrude" in g:
        e = g["extrude"]
        pts = [occ.addPoint(x, y, e.get("z0", 0.0)) for x, y in e["outline"]]
        loop = occ.addCurveLoop([occ.addLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))])
        face = occ.addPlaneSurface([loop])
        holes = [(2, occ.addDisk(cx, cy, e.get("z0", 0.0), r, r)) for cx, cy, r in e.get("holes", [])]
        if holes:
            occ.cut([(2, face)], holes)
        occ.synchronize()
        occ.extrude(gmsh.model.getEntities(2), 0, 0, e["t"])
    elif "py" in g:
        py_callable(g["py"])(gmsh, **g.get("args", {}))
    elif "part" in g:
        from .twin import build_part_geometry
        build_part_geometry(gmsh, g)
        return
    else:
        raise FEError(f"bad geometry: unknown kind {sorted(g)}; use step, part, box, extrude or py")
    occ.synchronize()


def build_mesh(c: dict, h: float | None, balls: list[dict]) -> tuple[Mesh, float]:
    """Mesh the case's geometry. balls: [{"at": [x,y,z], "r": mm, "h": mm}] local sizes. Returns (mesh, global h).
    gmsh's 3D step sometimes fails without an error on thin webs (no tetrahedra): one retry, single-threaded, with
    every size 3 % smaller."""
    t0 = int(c.get("mesh_threads", 4))
    tries = [(t0, 1.0), (1, 0.97), (1, 0.93)]
    for i, (threads, k) in enumerate(tries):
        try:
            return _build_mesh(c, h, balls, threads, k)
        except FEError as e:
            if i == len(tries) - 1 or not ("no tetrahedra" in str(e) or "could not mesh" in str(e)):
                raise


def _build_mesh(c: dict, h: float | None, balls: list[dict], threads: int, k: float) -> tuple[Mesh, float]:
    import ctypes
    import os

    saved_win_path = None
    if os.name == "nt":
        # On Windows, gmsh/OCCT initialization mutates the Win32 CRT PATH (dropping Git/tools); restore on exit.
        buf = ctypes.create_unicode_buffer(32768)
        n = ctypes.windll.kernel32.GetEnvironmentVariableW("PATH", buf, len(buf))
        if 0 < n < len(buf):
            saved_win_path = buf.value
    import gmsh

    balls = [dict(b, h=b["h"] * k) for b in balls]
    gmsh.initialize(interruptible=False)
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setNumber("General.NumThreads", threads)
        try:
            _build_geometry(gmsh, c["geometry"])
        except FEError:
            raise
        except Exception as e:  # noqa: BLE001
            raise FEError(f"bad geometry: {type(e).__name__}: {str(e).splitlines()[0][:160]}") from None
        vols = sorted(t for _, t in gmsh.model.getEntities(3))
        if not vols:
            raise FEError("bad geometry: it has no solid volume (a surface-only STEP, or a failed boolean)")
        bb = np.array(gmsh.model.getBoundingBox(-1, -1))
        diag = float(np.linalg.norm(bb[3:] - bb[:3]))
        if h is None:
            h = diag / 25.0
        f = gmsh.model.mesh.field
        ids = []
        for b in balls:
            x, y, z = b["at"]
            i = f.add("MathEval")
            f.setString(i, "F", f"{b['h']} + 0.3*Max(0, Sqrt((x-({x}))^2+(y-({y}))^2+(z-({z}))^2)-{b['r']})")
            ids.append(i)
        for expr in c.get("fields", []):
            i = f.add("MathEval")
            f.setString(i, "F", expr)
            ids.append(i)
        hmin_sf = None
        if c.get("size_field"):   # adaptive round (tools/fe/adapt.py): a size per node of the previous round's mesh
            from .adapt import add_size_field
            sid, hmin_sf = add_size_field(gmsh, c["size_field"], k)
            ids.append(sid)
        if ids:
            fm = f.add("Min")
            f.setNumbers(fm, "FieldsList", ids)
            f.setAsBackgroundMesh(fm)
        gmsh.option.setNumber("Mesh.MeshSizeMax", h * k)
        # curvature sizing reads every facet of a twin part as a curve (5x the nodes): off for parts
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0 if "part" in c["geometry"] else c.get("curvature", 12))
        gmsh.option.setNumber("Mesh.MeshSizeMin", min([h / 10.0] + [b["h"] * 0.7 for b in balls]
                                                      + ([0.7 * hmin_sf] if hmin_sf else [])))
        gmsh.option.setNumber("Mesh.ElementOrder", 2)
        sol = c.get("second_order_linear", 1 if "part" in c["geometry"] else 0)
        hoo = c.get("high_order_optimize", 0 if "part" in c["geometry"] else 2)
        if sol:
            # straight mid-edge nodes (avoid curved-element inversions on faceted STLs or complex STEP tangent fillets)
            gmsh.option.setNumber("Mesh.SecondOrderLinear", int(sol))
        gmsh.option.setNumber("Mesh.HighOrderOptimize", int(hoo))
        gmsh.option.setNumber("Mesh.Algorithm3D", c.get("algo3d", 1))
        stop = _memory_watchdog(h)
        try:
            gmsh.model.mesh.generate(3)
        except Exception as e:  # noqa: BLE001
            stop.set()
            raise FEError(f"bad geometry: gmsh could not mesh it at h {h:.3g} mm ({str(e).splitlines()[0][:120]})") from None
        stop.set()
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        els, body = [], []
        for bi, v in enumerate(vols):
            et, _, en = gmsh.model.mesh.getElements(3, v)
            for t, n in zip(et, en):
                if t == 11:
                    e = n.reshape(-1, 10).astype(np.int64)
                    els.append(e)
                    body.append(np.full(len(e), bi))
        if not els:
            raise FEError("bad geometry: gmsh made no tetrahedra (is the solid closed?)")
        empty = sorted(set(range(len(vols))) - {int(b[0]) for b in body})
        if empty:   # one body of several can fail silently while the others mesh (FE-CCX, two plates, 12-06)
            raise FEError(f"bad geometry: gmsh made no tetrahedra in body {empty} (thin web or too fine a local size)")
    finally:
        gmsh.finalize()
        if saved_win_path is not None:
            ctypes.windll.kernel32.SetEnvironmentVariableW("PATH", saved_win_path)
    els = np.vstack(els)
    body = np.concatenate(body)
    used = np.unique(els)
    order = np.argsort(tags)
    pos = order[np.searchsorted(tags[order], used)]
    nodes = xyz.reshape(-1, 3)[pos]
    tets = np.searchsorted(used, els)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]].astype(np.int32)  # gmsh -> C3D10
    c0, c = c, nodes[tets[:, :4]]
    vol = np.einsum("ij,ij->i", c[:, 1] - c[:, 0], np.cross(c[:, 2] - c[:, 0], c[:, 3] - c[:, 0])) / 6.0
    flat = vol <= 1e-9 * h**3
    if flat.any():   # a sliver of a faceted twin part (degenerate STL facets): ccx stops on it ("nonpositive jacobian")
        raise FEError(f"bad geometry: gmsh could not mesh it cleanly: {int(flat.sum())} flat element(s) near "
                      f"{np.round(c[flat][0].mean(0), 2).tolist()}")
    if c0.get("straighten_bad"):
        nodes = straighten_bad(nodes, tets)
    return finish(nodes, tets, body), h


EDGES = np.array([[0, 1], [1, 2], [2, 0], [0, 3], [1, 3], [2, 3]])      # corners of mid nodes 4..9


def min_jacobian(X):
    """Smallest Jacobian determinant of quadratic tets X (M, 10, 3) over the 4 integration points and the 4 corners, over 6 x the straight volume."""
    k, m = (5 + 3 * 5**0.5) / 20, (5 - 5**0.5) / 20
    out = np.full(len(X), np.inf)
    v6 = np.linalg.det(X[:, 1:4] - X[:, :1])
    for hi, lo in ((k, m), (1.0, 0.0)):
        for i in range(4):
            q = np.full(4, lo)
            q[i] = hi
            dn = np.zeros((10, 4))
            dn[range(4), range(4)] = 4 * q - 1
            for n, (a, b) in enumerate(EDGES):
                dn[4 + n, a], dn[4 + n, b] = 4 * q[b], 4 * q[a]
            out = np.minimum(out, np.linalg.det(np.einsum("eni,nj->eij", X, dn[:, 1:] - dn[:, :1])) / v6)
    return out


def straighten_bad(nodes, tets, least=0.1):
    """Case key straighten_bad: where a curved element is nearly folded (Jacobian under `least` of the straight one), its mid nodes go back to the
    middle of their edges; the other elements keep their curved edges. For solids with thin strips that gmsh's own optimiser gives up on."""
    nodes = nodes.copy()
    for _ in range(20):
        bad = min_jacobian(nodes[tets]) < least
        if not bad.any():
            return nodes
        for n, (a, b) in enumerate(EDGES):
            t = tets[bad]
            nodes[t[:, 4 + n]] = (nodes[t[:, a]] + nodes[t[:, b]]) / 2
    raise FEError(f"bad geometry: {int(bad.sum())} folded elements left after straightening")


def _memory_watchdog(h: float):
    """gmsh cannot be interrupted from Python: if this process passes PX2_FE_MEM_GB (default 2.8 GB, the PC's
    3 GB-per-script rule) while meshing, print one line and end the process."""
    import os
    import sys
    import threading

    import psutil
    cap = float(os.environ.get("PX2_FE_MEM_GB", "2.8"))
    stop = threading.Event()

    def watch():
        p = psutil.Process()
        while not stop.wait(0.25):
            if p.memory_info().rss / 2**30 > cap:
                sys.stderr.write(f"FE error: meshing passed {cap:g} GB (h {h:.3g} mm): coarsen h, the refine sizes or "
                                 "the 'fields', or raise PX2_FE_MEM_GB\n")
                sys.stderr.flush()
                os._exit(3)

    threading.Thread(target=watch, daemon=True).start()
    return stop


def finish(nodes, tets, body) -> Mesh:
    M = len(tets)
    allf = tets[:, FACES].reshape(-1, 6)
    key = np.sort(allf[:, :3], axis=1)
    _, first, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
    bi = np.sort(first[cnt == 1])
    bf = allf[bi]
    P = nodes[bf[:, :3]]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    a2 = np.linalg.norm(n, axis=1)
    n = n / a2[:, None]
    el = bi // 4
    inward = np.einsum("ij,ij->i", nodes[tets[el, :4]].mean(1) - P.mean(1), n) > 0
    n[inward] *= -1
    return Mesh(nodes, tets, body, bf, el, (bi % 4 + 1), n, 0.5 * a2, int(body.max()) + 1)


def local_mesh_stats(nodes: np.ndarray, tets: np.ndarray, center, radius: float,
                     body: np.ndarray | None = None, body_idx: int | None = None) -> dict:
    """Count local nodes/tets and measure local corner-edge length within radius (mm) of center."""
    pt = np.asarray(center, dtype=float)
    r = float(radius)
    tets_b = tets[body == int(body_idx)] if (body is not None and body_idx is not None) else tets
    if len(tets_b) == 0:
        raise FEError(f"body {body_idx} has no tetrahedra for local mesh check")
    used = np.unique(tets_b)
    dn = np.linalg.norm(nodes[used] - pt, axis=1)
    n_nodes = int((dn <= r).sum())
    nearest = int(used[int(np.argmin(dn))])
    cent = nodes[tets_b[:, :4]].mean(axis=1)
    dt = np.linalg.norm(cent - pt, axis=1)
    in_ball = dt <= r
    n_tets = int(in_ball.sum())

    def _mean_edge(sub_tets: np.ndarray) -> float:
        c = nodes[sub_tets[:, :4]]
        return float(np.mean([np.linalg.norm(c[:, i] - c[:, j], axis=1).mean() for i in range(4) for j in range(i)]))

    el_node = np.nonzero((tets_b == nearest).any(1))[0][:40]
    edge_at_node = _mean_edge(tets_b[el_node])
    el_ball = np.nonzero(in_ball)[0] if n_tets >= 1 else np.argsort(dt)[:min(12, len(tets_b))]
    edge_in_ball = _mean_edge(tets_b[el_ball])
    return dict(
        n_nodes=n_nodes,
        n_tets=n_tets,
        nearest_node=nearest,
        nearest_dist_mm=float(dn.min()),
        edge_at_peak_mm=edge_at_node,
        edge_in_ball_mm=edge_in_ball,
        radius_mm=r,
    )


def node_mask(X: np.ndarray, sel) -> np.ndarray:
    """Which points satisfy the selector's geometric keys (plane, box, cyl, ball, point)."""
    if isinstance(sel, list):
        if not sel:
            return np.zeros(len(X), bool)
        return np.any([node_mask(X, s) for s in sel], axis=0)
    if not any(k in sel for k in ("plane", "box", "cyl", "ball", "point", "body", "normal")):
        raise FEError(f"selector {sel} has no geometric key (use plane, box, cyl, ball or point)")
    tol = sel.get("tol", 1e-3)
    m = np.ones(len(X), bool)
    if "plane" in sel:
        ax, v = sel["plane"]
        m &= np.abs(X[:, "xyz".index(ax)] - v) <= tol
    if "box" in sel:
        lo, hi = np.array(sel["box"][0]), np.array(sel["box"][1])
        m &= ((X >= lo - tol) & (X <= hi + tol)).all(1)
    if "cyl" in sel:
        p, a, r = sel["cyl"]
        a = np.array(a) / np.linalg.norm(a)
        d = X - np.array(p)
        m &= np.abs(np.linalg.norm(d - np.outer(d @ a, a), axis=1) - r) <= tol
    if "ball" in sel:
        m &= np.linalg.norm(X - np.array(sel["ball"][:3]), axis=1) <= sel["ball"][3] + tol
    if "point" in sel:
        pt = np.asarray(sel["point"], float)
        d = np.linalg.norm(X - pt, axis=1)
        if "tol" in sel:
            m &= d <= float(sel["tol"])
        elif len(X):
            pm = np.zeros(len(X), bool)
            cand = np.nonzero(m)[0]
            if len(cand):
                pm[int(cand[int(np.argmin(d[cand]))])] = True
            m &= pm
    return m


def face_mask(mesh: Mesh, sel) -> np.ndarray:
    """Boundary faces whose six nodes all satisfy the selector (plus its body / normal keys)."""
    if isinstance(sel, list):
        if not sel:
            return np.zeros(len(mesh.bfaces), bool)
        return np.any([face_mask(mesh, s) for s in sel], axis=0)
    if "point" in sel:
        return np.zeros(len(mesh.bfaces), bool)
    if sel.get("centroid"):   # a face is in when its centre is (a patch smaller than the elements)
        m = node_mask(mesh.bf_centroid, sel)
    else:
        m = node_mask(mesh.nodes, sel)[mesh.bfaces].all(1)
    if "body" in sel:
        m &= mesh.body[mesh.bf_elem] == sel["body"]
    if "normal" in sel:
        d = np.array(sel["normal"], float)
        m &= mesh.bf_normal @ (d / np.linalg.norm(d)) > 0.5
    return m


def faces_or_fail(mesh: Mesh, sel, what: str) -> np.ndarray:
    if isinstance(sel, dict) and "point" in sel:
        raise FEError(f"{what}: fe.point selects a single node (for fe.fix / fe.stabilize), not surface faces")
    idx = np.nonzero(face_mask(mesh, sel))[0]
    if len(idx) == 0:
        raise FEError(f"{what}: the selector {sel} matches no face of the mesh (check coordinates, or add tol=)")
    return idx


def fix_nodes_or_fail(mesh: Mesh, sel, what: str) -> np.ndarray:
    """Return 0-based sorted unique boundary node indices for a fix selector (supports single-node fe.point as well as
    standard surface face selectors)."""
    if isinstance(sel, list):
        if not sel:
            raise FEError(f"{what}: empty selector list")
        return np.unique(np.concatenate([fix_nodes_or_fail(mesh, s, what) for s in sel])).astype(np.int64)
    if isinstance(sel, dict) and "nodes_in" in sel:
        ids = fix_nodes_or_fail(mesh, sel["nodes_in"][0], what)
        for s in sel["nodes_in"][1:]:
            ids = np.intersect1d(ids, fix_nodes_or_fail(mesh, s, what))
        for s in sel.get("nodes_out", []):
            ids = np.setdiff1d(ids, fix_nodes_or_fail(mesh, s, what))
        if len(ids) == 0:
            raise FEError(f"{what}: no node is in all of nodes_in and in none of nodes_out")
        return ids.astype(np.int64)
    if isinstance(sel, dict) and "point" in sel:
        bf_ok = np.ones(len(mesh.bfaces), bool)
        if "body" in sel:
            bf_ok &= mesh.body[mesh.bf_elem] == int(sel["body"])
        if "normal" in sel:
            d = np.asarray(sel["normal"], float)
            bf_ok &= mesh.bf_normal @ (d / np.linalg.norm(d)) > 0.5
        cand = np.unique(mesh.bfaces[bf_ok])
        if len(cand) == 0:
            raise FEError(f"{what}: point selector {sel} matched no boundary surface (check body= or normal=)")
        sub = {k: v for k, v in sel.items() if k in ("plane", "box", "cyl", "ball", "tol")}
        if any(k in sub for k in ("plane", "box", "cyl", "ball")):
            cand = cand[node_mask(mesh.nodes[cand], sub)]
            if len(cand) == 0:
                raise FEError(f"{what}: point selector {sel} matched no boundary node inside extra filter")
        pt = np.asarray(sel["point"], float)
        dist = np.linalg.norm(mesh.nodes[cand] - pt, axis=1)
        ibest = int(np.argmin(dist))
        if "tol" in sel and float(dist[ibest]) > float(sel["tol"]):
            raise FEError(f"{what}: nearest boundary node to {sel['point']} is {dist[ibest]:.3g} mm away (> tol {sel['tol']} mm)")
        return np.array([int(cand[ibest])], dtype=np.int64)
    return np.unique(mesh.bfaces[faces_or_fail(mesh, sel, what)]).astype(np.int64)


def traction_nodal(mesh: Mesh, fidx: np.ndarray, t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Nodal forces of a traction t (len(fidx), 3) constant per face: a third of t*A on each mid-edge node (the
    consistent load of a 6-node triangle). Returns (node ids, forces) summed per node."""
    f = (t * mesh.bf_area[fidx, None] / 3.0)
    ids = mesh.bfaces[fidx][:, 3:].ravel()
    val = np.repeat(f, 3, axis=0)
    u, inv = np.unique(ids, return_inverse=True)
    out = np.zeros((len(u), 3))
    np.add.at(out, inv, val)
    return u, out
