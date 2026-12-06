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
    tries = [(4, 1.0), (1, 0.97), (1, 0.93)]
    for i, (threads, k) in enumerate(tries):
        try:
            return _build_mesh(c, h, balls, threads, k)
        except FEError as e:
            if i == len(tries) - 1 or not ("no tetrahedra" in str(e) or "could not mesh" in str(e)):
                raise


def _build_mesh(c: dict, h: float | None, balls: list[dict], threads: int, k: float) -> tuple[Mesh, float]:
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
        if ids:
            fm = f.add("Min")
            f.setNumbers(fm, "FieldsList", ids)
            f.setAsBackgroundMesh(fm)
        gmsh.option.setNumber("Mesh.MeshSizeMax", h * k)
        # curvature sizing reads every facet of a twin part as a curve (5x the nodes): off for parts
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0 if "part" in c["geometry"] else c.get("curvature", 12))
        gmsh.option.setNumber("Mesh.MeshSizeMin", min([h / 10.0] + [b["h"] * 0.7 for b in balls]))
        gmsh.option.setNumber("Mesh.ElementOrder", 2)
        if "part" in c["geometry"]:
            # a twin part is a faceted STL: straight mid-edge nodes (no curvature to follow), and gmsh's high-order
            # optimiser aborts the process ("Failed to reach critical value ... ScaledJac") on reparametrised facets
            gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
            gmsh.option.setNumber("Mesh.HighOrderOptimize", 0)
        else:
            gmsh.option.setNumber("Mesh.HighOrderOptimize", 2)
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
    els = np.vstack(els)
    body = np.concatenate(body)
    used = np.unique(els)
    order = np.argsort(tags)
    pos = order[np.searchsorted(tags[order], used)]
    nodes = xyz.reshape(-1, 3)[pos]
    tets = np.searchsorted(used, els)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]].astype(np.int32)  # gmsh -> C3D10
    c = nodes[tets[:, :4]]
    vol = np.einsum("ij,ij->i", c[:, 1] - c[:, 0], np.cross(c[:, 2] - c[:, 0], c[:, 3] - c[:, 0])) / 6.0
    flat = vol <= 1e-9 * h**3
    if flat.any():   # a sliver of a faceted twin part (degenerate STL facets): ccx stops on it ("nonpositive jacobian")
        raise FEError(f"bad geometry: gmsh could not mesh it cleanly: {int(flat.sum())} flat element(s) near "
                      f"{np.round(c[flat][0].mean(0), 2).tolist()}")
    return finish(nodes, tets, body), h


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


def node_mask(X: np.ndarray, sel) -> np.ndarray:
    """Which points satisfy the selector's geometric keys (plane, box, cyl, ball)."""
    if isinstance(sel, list):
        return np.any([node_mask(X, s) for s in sel], axis=0)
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
    return m


def face_mask(mesh: Mesh, sel) -> np.ndarray:
    """Boundary faces whose six nodes all satisfy the selector (plus its body / normal keys)."""
    if isinstance(sel, list):
        return np.any([face_mask(mesh, s) for s in sel], axis=0)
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
    idx = np.nonzero(face_mask(mesh, sel))[0]
    if len(idx) == 0:
        raise FEError(f"{what}: the selector {sel} matches no face of the mesh (check coordinates, or add tol=)")
    return idx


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
