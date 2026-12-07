"""tools/fe: the twin's parts as FE geometry, and FE results mapped back onto the twin's part meshes.

Geometry: {"part": "SliderBody_MidPlateV2#1"} meshes that part as exported in the twin's mesh set (frame B, the
CAD pose of the export, px2_twin/web/3d/meshes/<set>/px2.glb; parts.json names every node). Optional
"minus": [STL paths in frame B] removes solids from it first (a groove, a pocket not in the CAD yet).

Fields: map_to_twin(result, part) writes data/fe_fields/<part>/<case>.vm.f16 / .u.f16 / .json: one float16 per
vertex of the part's GLB geometry, in the GLB's own vertex order (as trimesh loads it with process=False; the JSON
carries the vertex count and a hash of the positions so a viewer can check it has the same order).
"""

from __future__ import annotations

import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

from .case import REPO, FEError, settings

WEB3D = REPO / "px2_twin" / "web" / "3d"
FIELDS = REPO / "data" / "fe_fields"
MANIFEST = FIELDS / "manifest.json"
VALID_CASE_GROUPS = ("latched", "shot_peak", "dry_fire")
VALID_SCALING_MODES = ("linear", "superposition", "none")


def mesh_set_info(mesh_set: str | None = None) -> dict:
    """The twin mesh set (default: the build p2_pick's set in meshes/index.json): id, folder, glb path and hash."""
    idx = json.loads((WEB3D / "meshes" / "index.json").read_text(encoding="utf-8"))
    ms = mesh_set or idx.get("builds", {}).get("p2_pick") or idx["default"]
    d = WEB3D / "meshes" / ms
    if not (d / "px2.glb").exists():
        raise FEError(f"twin mesh set '{ms}' not found under {WEB3D / 'meshes'} (known: {', '.join(idx['ids'])})")
    return dict(id=ms, dir=str(d), glb=str(d / "px2.glb"), glb_sha256=_sha(d / "px2.glb"))


@lru_cache(maxsize=8)
def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


@lru_cache(maxsize=2)
def _scene(glb: str):
    import trimesh
    return trimesh.load(glb, force="scene", process=False)


def _parts(ms: dict) -> dict:
    pj = json.loads((Path(ms["dir"]) / "parts.json").read_text(encoding="utf-8"))
    return {p["node"]: p for p in pj["parts"]}


def part_mesh(part: str, mesh_set: str | None = None, merged: bool = True):
    """The part's surface mesh in frame B (trimesh). merged=False keeps the GLB's vertex order (the viewer's)."""
    ms = mesh_set_info(mesh_set)
    sc = _scene(ms["glb"])
    if part not in sc.graph.nodes_geometry:
        near = [n for n in _parts(ms) if part.split("#")[0].lower() in n.lower()][:6]
        raise FEError(f"no part '{part}' in twin mesh set {ms['id']}" + (f"; did you mean {', '.join(near)}?" if near else
                                                                         " (fe.describe() lists them)"))
    tf, g = sc.graph[part]
    m = sc.geometry[g].copy()
    m.apply_transform(tf)
    if merged:
        m.merge_vertices()
    return m


def part_stl(part: str, mesh_set: str | None = None, minus: list | None = None) -> Path:
    """Watertight STL of the part (frame B), minus the given solids, written once to the cache."""
    ms = mesh_set_info(mesh_set)
    minus = [str(p) for p in (minus or [])]
    tag = hashlib.sha256(json.dumps([ms["glb_sha256"], part, [_sha(Path(p)) for p in minus]]).encode()).hexdigest()[:12]
    out = settings()["cache"] / "geometry" / f"{_safe(part)}_{tag}.stl"
    if out.exists():
        return out
    m = part_mesh(part, mesh_set)
    if not m.is_volume:
        raise FEError(f"bad geometry: the twin mesh of '{part}' is not a closed solid (not watertight); give a STEP instead")
    if minus:
        import trimesh
        for p in minus:
            cut = trimesh.load(p, force="mesh")
            m = m.difference(cut, engine="manifold")
        if not m.is_volume or m.volume <= 0:
            raise FEError(f"bad geometry: '{part}' minus {minus} is empty or not a closed solid")
    out.parent.mkdir(parents=True, exist_ok=True)
    m.export(out)
    return out


def build_part_geometry(gmsh, g: dict) -> None:
    """gmsh volume from the part's STL (classify, reparametrise, one volume). Discrete geometry: no booleans."""
    import math

    import trimesh
    parts = [g] + [dict(a, mesh_set=a.get("mesh_set", g.get("mesh_set"))) for a in g.get("also", [])]
    boxes = []
    for p in parts:   # "also": more twin parts, one body each (body 1, 2, ... in this order); they must not overlap
        stl = part_stl(p["part"], p.get("mesh_set"), p.get("minus"))
        boxes.append(trimesh.load(str(stl), force="mesh").bounds)
        gmsh.merge(str(stl))
    gmsh.model.mesh.classifySurfaces(math.radians(g.get("angle_deg", 40)), True, True, math.pi)
    gmsh.model.mesh.createGeometry()
    s = [t for _, t in gmsh.model.getEntities(2)]
    if len(parts) == 1:
        groups = [s]
    else:
        groups = [[] for _ in parts]
        for t in s:
            b = np.array(gmsh.model.getBoundingBox(2, t))
            inside = [i for i, bb in enumerate(boxes) if np.all(b[:3] >= bb[0] - 1e-3) and np.all(b[3:] <= bb[1] + 1e-3)]
            if len(inside) != 1:
                raise FEError(f"bad geometry: the parts {[p['part'] for p in parts]} overlap in their boxes; "
                              "give them as one STEP instead")
            groups[inside[0]].append(t)
    for grp in groups:
        gmsh.model.geo.addVolume([gmsh.model.geo.addSurfaceLoop(grp)])
    gmsh.model.geo.synchronize()


def describe(part: str | None = None, mesh_set: str | None = None) -> str:
    """One part: its frame-B box, size, material class, closed or not. No part: the list of node names."""
    ms = mesh_set_info(mesh_set)
    P = _parts(ms)
    if part is None:
        return f"twin mesh set {ms['id']}: {len(P)} parts\n" + ", ".join(sorted(P))
    m = part_mesh(part, mesh_set)
    p = P[part]
    lo, hi = m.bounds
    return (f"{part} ({ms['id']}): box B ({lo[0]:.2f}, {lo[1]:.2f}, {lo[2]:.2f}) .. ({hi[0]:.2f}, {hi[1]:.2f}, {hi[2]:.2f}) mm, "
            f"volume {m.volume:.0f} mm3, {'closed solid' if m.is_volume else 'NOT closed (cannot be meshed from the twin)'}, "
            f"material class {p.get('material_class')} ({p.get('material_provenance')})")


def _safe(part: str) -> str:
    return re.sub(r"[^\w\-]+", "_", part.split("#")[0] if part.endswith("#1") else part).strip("_")


# ------------------------------------------------------------------------------------------------ mapping
def _bary(P, X):
    """Barycentric coordinates of points X (n,3) in tets with corners P (n,4,3)."""
    T = np.stack([P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]], axis=2)
    lam = np.linalg.solve(T, (X - P[:, 0])[..., None])[..., 0]
    return np.c_[1.0 - lam.sum(1), lam]


def _shape10(L):
    """C3D10 shape functions at barycentric L (n,4) (CalculiX order: corners 1-4, mids 12 23 31 14 24 34)."""
    a, b, c, d = L.T
    return np.c_[a * (2 * a - 1), b * (2 * b - 1), c * (2 * c - 1), d * (2 * d - 1),
                 4 * a * b, 4 * b * c, 4 * c * a, 4 * a * d, 4 * b * d, 4 * c * d]


_REF_L10 = np.array([
    [1.0, 0.0, 0.0, 0.0],
    [0.0, 1.0, 0.0, 0.0],
    [0.0, 0.0, 1.0, 0.0],
    [0.0, 0.0, 0.0, 1.0],
    [0.5, 0.5, 0.0, 0.0],
    [0.0, 0.5, 0.5, 0.0],
    [0.5, 0.0, 0.5, 0.0],
    [0.5, 0.0, 0.0, 0.5],
    [0.0, 0.5, 0.0, 0.5],
    [0.0, 0.0, 0.5, 0.5],
], float)


def _dshape10(L):
    """Derivatives of C3D10 shape functions wrt (b, c, d), shape (n, 10, 3), where a = 1 - b - c - d."""
    a, b, c, d = L.T
    z = np.zeros_like(a)
    da = 1.0 - 4.0 * a
    return np.stack([
        np.c_[da, da, da],
        np.c_[4.0 * b - 1.0, z, z],
        np.c_[z, 4.0 * c - 1.0, z],
        np.c_[z, z, 4.0 * d - 1.0],
        np.c_[4.0 * (a - b), -4.0 * b, -4.0 * b],
        np.c_[4.0 * c, 4.0 * b, z],
        np.c_[-4.0 * c, 4.0 * (a - c), -4.0 * c],
        np.c_[-4.0 * d, -4.0 * d, 4.0 * (a - d)],
        np.c_[4.0 * d, z, 4.0 * b],
        np.c_[z, 4.0 * d, 4.0 * c],
    ], axis=1)


def _closest_point_on_triangles(tris: np.ndarray, pt: np.ndarray) -> tuple[np.ndarray, float]:
    """Exact closest point on a triangle soup (M, 3, 3) to point pt (3,) (Ericson, Real-Time Collision Detection)."""
    a = tris[:, 0]
    b = tris[:, 1]
    c = tris[:, 2]
    ab = b - a
    ac = c - a
    ap = pt[None, :] - a
    d1 = np.einsum("ij,ij->i", ab, ap)
    d2 = np.einsum("ij,ij->i", ac, ap)
    bp = pt[None, :] - b
    d3 = np.einsum("ij,ij->i", ab, bp)
    d4 = np.einsum("ij,ij->i", ac, bp)
    cp = pt[None, :] - c
    d5 = np.einsum("ij,ij->i", ab, cp)
    d6 = np.einsum("ij,ij->i", ac, cp)

    vc = d1 * d4 - d3 * d2
    vb = d5 * d2 - d1 * d6
    va = d3 * d6 - d5 * d4

    denom = va + vb + vc
    # Start with barycentric interior projection, then overwrite Voronoi vertex/edge regions
    inv = np.where(np.abs(denom) > 1e-18, 1.0 / np.where(np.abs(denom) > 1e-18, denom, 1.0), 0.0)
    v_int = vb * inv
    w_int = vc * inv
    closest = a + ab * v_int[:, None] + ac * w_int[:, None]

    # Vertex A
    m_a = (d1 <= 0.0) & (d2 <= 0.0)
    closest[m_a] = a[m_a]
    # Vertex B
    m_b = (d3 >= 0.0) & (d4 <= d3)
    closest[m_b] = b[m_b]
    # Edge AB
    m_ab = (vc <= 0.0) & (d1 >= 0.0) & (d3 <= 0.0) & ~m_a & ~m_b
    dab = d1 - d3
    v_ab = np.where(np.abs(dab) > 1e-18, d1 / np.where(np.abs(dab) > 1e-18, dab, 1.0), 0.0)
    closest[m_ab] = a[m_ab] + ab[m_ab] * v_ab[m_ab, None]
    # Vertex C
    m_c = (d6 >= 0.0) & (d5 <= d6)
    closest[m_c] = c[m_c]
    # Edge AC
    m_ac = (vb <= 0.0) & (d2 >= 0.0) & (d6 <= 0.0) & ~m_a & ~m_c
    dac = d2 - d6
    w_ac = np.where(np.abs(dac) > 1e-18, d2 / np.where(np.abs(dac) > 1e-18, dac, 1.0), 0.0)
    closest[m_ac] = a[m_ac] + ac[m_ac] * w_ac[m_ac, None]
    # Edge BC
    m_bc = (va <= 0.0) & ((d4 - d3) >= 0.0) & ((d5 - d6) >= 0.0) & ~m_b & ~m_c
    dbc = (d4 - d3) + (d5 - d6)
    w_bc = np.where(np.abs(dbc) > 1e-18, (d4 - d3) / np.where(np.abs(dbc) > 1e-18, dbc, 1.0), 0.0)
    closest[m_bc] = b[m_bc] + (c[m_bc] - b[m_bc]) * w_bc[m_bc, None]

    dists = np.linalg.norm(closest - pt[None, :], axis=1)
    i = int(np.argmin(dists))
    return closest[i], float(dists[i])


def interpolate(nodes, tets, values, X, k: int = 24):
    """Values (N,...) at nodes interpolated at points X with the C3D10 shape functions of the tet that contains each
    point (or, for points just outside the FE mesh, of the nearest tet with the coordinates clamped onto it).
    Handles both straight-edged and curved second-order C3D10 elements.
    Returns (values at X, distance from X to the tet used, mm)."""
    from scipy.spatial import cKDTree
    C = nodes[tets[:, :4]]
    tree = cKDTree(C.mean(1))
    _, cand = tree.query(X, k=min(k, len(tets)))
    cand = np.asarray(cand).reshape(len(X), -1)
    # Include every tet incident to the nearest node (corner or mid-edge) so curved boundary patches never miss
    used = np.unique(tets)
    d_nn, inn = cKDTree(nodes[used]).query(X)
    nn = used[inn]
    import scipy.sparse as sp
    A = sp.csr_matrix((np.ones(tets.size), (tets.ravel(), np.repeat(np.arange(len(tets)), 10))),
                      shape=(len(nodes), len(tets)))
    rows = [A.indices[A.indptr[n]:A.indptr[n + 1]] for n in nn]
    w = max(len(r) for r in rows)
    extra = np.array([np.pad(r, (0, w - len(r)), mode="edge") for r in rows])
    cand = np.hstack([cand, extra])
    best_t = np.zeros(len(X), int)
    best_L = np.zeros((len(X), 4))
    best_m = np.full(len(X), -np.inf)
    for j in range(cand.shape[1]):
        t = cand[:, j]
        L = _bary(C[t], X)
        m = L.min(1)
        better = m > best_m
        best_m[better], best_t[better], best_L[better] = m[better], t[better], L[better]

    mids_lin = 0.5 * (C[:, [0, 1, 2, 0, 1, 2]] + C[:, [1, 2, 0, 3, 3, 3]])
    tet_curved = np.abs(nodes[tets[:, 4:]] - mids_lin).max(axis=(1, 2)) > 1e-6
    if tet_curved.any():
        need = np.nonzero(tet_curved[cand].any(axis=1))[0]
        if len(need):
            exact = need[d_nn[need] < 1e-6]
            for i in exact:
                t0 = int(rows[i][0])
                slot = int(np.nonzero(tets[t0] == nn[i])[0][0])
                best_t[i] = t0
                best_L[i] = _REF_L10[slot]
            rem = need[d_nn[need] >= 1e-6]
            if len(rem):
                L0 = np.clip(best_L[rem], 0.0, None)
                L0 /= L0.sum(1, keepdims=True)
                proj0 = np.einsum("nk,nkj->nj", _shape10(L0), nodes[tets[best_t[rem]]])
                best_dc = np.linalg.norm(proj0 - X[rem], axis=1)
                best_in = best_m[rem] >= -1e-5
                for j in range(cand.shape[1]):
                    tc = cand[rem, j]
                    sub = np.nonzero(tet_curved[tc])[0]
                    if not len(sub):
                        continue
                    t_sub = tc[sub]
                    P_sub = nodes[tets[t_sub]]
                    X_sub = X[rem[sub]]
                    L = np.clip(_bary(C[t_sub], X_sub), -0.25, 1.25)
                    L[:, 0] = 1.0 - L[:, 1:].sum(1)
                    for _ in range(6):
                        res = np.einsum("nk,nkj->nj", _shape10(L), P_sub) - X_sub
                        J = np.einsum("nmk,nmj->njk", _dshape10(L), P_sub)
                        ok = np.abs(np.linalg.det(J)) > 1e-18
                        if not ok.any():
                            break
                        delta = np.zeros_like(res)
                        delta[ok] = np.linalg.solve(J[ok], res[ok][..., None])[..., 0]
                        L[:, 1:] = np.clip(L[:, 1:] - delta, -0.5, 1.5)
                        L[:, 0] = 1.0 - L[:, 1:].sum(1)
                    Lc = np.clip(L, 0.0, None)
                    sL = Lc.sum(1, keepdims=True)
                    Lc = np.where(sL > 0.0, Lc / np.where(sL > 0.0, sL, 1.0), 0.25)
                    proj_c = np.einsum("nk,nkj->nj", _shape10(Lc), P_sub)
                    dc = np.linalg.norm(proj_c - X_sub, axis=1)
                    inside = L.min(1) >= -1e-5
                    better = (inside & ~best_in[sub]) | ((inside == best_in[sub]) & (dc < best_dc[sub]))
                    if better.any():
                        idx_b = rem[sub[better]]
                        best_t[idx_b] = t_sub[better]
                        best_L[idx_b] = L[better]
                        best_dc[sub[better]] = dc[better]
                        best_in[sub[better]] = inside[better]

    L = np.clip(best_L, 0.0, None)
    L /= L.sum(1, keepdims=True)
    N = _shape10(L)
    proj = np.einsum("nk,nkj->nj", N, nodes[tets[best_t]])
    dist = np.linalg.norm(proj - X, axis=1)
    V = values[tets[best_t]]
    out = np.einsum("nk,nk...->n...", N, V)
    return out, dist


def _normalise_scaling(result: dict, scaling: dict | None) -> dict | None:
    if not result["linear"]:
        note = (scaling or {}).get("note") or "nonlinear contact/plastic — baked at ref load"
        out = {"mode": "none", "note": note}
        if scaling and scaling.get("ref_load_N") is not None:
            out["ref_load_N"] = float(scaling["ref_load_N"])
        if scaling and scaling.get("channel") is not None:
            out["channel"] = scaling["channel"]
        return out
    if scaling is None:
        return None
    mode = scaling.get("mode")
    if mode not in VALID_SCALING_MODES:
        raise FEError(f"scaling.mode must be one of {VALID_SCALING_MODES}, got {mode!r}")
    return dict(scaling)


def mask_not_converged(X: np.ndarray, not_converged: list[dict] | None, mirror_y: bool = False,
                       part: str = "", mirror_z: float | None = None) -> tuple[list[dict], np.ndarray]:
    """Resolve and validate not_converged singular/sharp-corner regions on vertex array X (N, 3) in frame B.
    Supports explicit 'vertices' indices and/or ('at_B', 'radius_mm') balls (mirroring y -> -y when mirror_y=True,
    and z -> 2 * mirror_z - z when mirror_z is set). Returns (resolved_entries, boolean_vertex_mask)."""
    pts = np.asarray(X, dtype=float)
    n_v = len(pts)
    mask = np.zeros(n_v, dtype=bool)
    out: list[dict] = []
    label_part = part or "mesh"
    mirrored = bool(mirror_y or mirror_z is not None)
    for idx, item in enumerate(not_converged or []):
        if not isinstance(item, dict):
            raise FEError(f"not_converged[{idx}] must be a dict, got {type(item).__name__}")
        entry = dict(item)
        at_b = entry.get("at_B")
        rad_raw = entry.get("radius_mm")
        if mirrored:
            if entry.get("mirror_vertices") is not None:
                explicit_v = entry.get("mirror_vertices")
            elif at_b is not None and rad_raw is not None:
                explicit_v = None
            elif entry.get("vertices") is not None:
                raise FEError(
                    f"not_converged[{idx}] on mirrored part '{label_part}' requires ('at_B' and 'radius_mm') "
                    "or 'mirror_vertices', not unmirrored vertex indices"
                )
            else:
                explicit_v = None
        else:
            explicit_v = entry.get("vertices")

        v_set: set[int] = set()
        if explicit_v is not None:
            for vi in explicit_v:
                iv = int(vi)
                if iv < 0 or iv >= n_v:
                    raise FEError(f"not_converged[{idx}] vertex index {iv} out of range 0..{n_v - 1} for '{label_part}'")
                v_set.add(iv)

        if at_b is not None:
            if len(at_b) != 3:
                raise FEError(f"not_converged[{idx}] at_B must have 3 coordinates [x, y, z], got {at_b!r}")
            pt = [
                float(at_b[0]),
                -float(at_b[1]) if mirror_y else float(at_b[1]),
                2.0 * float(mirror_z) - float(at_b[2]) if mirror_z is not None else float(at_b[2]),
            ]
            entry["at_B"] = [round(v, 3) for v in pt]
            if rad_raw is not None:
                r = float(rad_raw)
                if r <= 0.0:
                    raise FEError(f"not_converged[{idx}] radius_mm must be > 0, got {rad_raw!r}")
                entry["radius_mm"] = r
                in_ball = np.nonzero(np.linalg.norm(pts - np.asarray(pt, dtype=float), axis=1) <= r)[0]
                if len(in_ball) == 0 and not v_set:
                    w_lbl = entry.get("where") or entry["at_B"]
                    raise FEError(
                        f"not_converged region '{w_lbl}': no vertex of '{label_part}' within {r:g} mm of {entry['at_B']} "
                        "(check frame-B coordinates or raise radius_mm)"
                    )
                v_set.update(int(i) for i in in_ball)
        elif explicit_v is None:
            raise FEError(f"not_converged[{idx}] must specify ('at_B' and 'radius_mm') or 'vertices'")

        if not v_set:
            raise FEError(f"not_converged[{idx}] matched zero vertices on '{label_part}'")
        verts_sorted = sorted(v_set)
        entry["vertices"] = verts_sorted
        entry.pop("mirror_vertices", None)
        mask[verts_sorted] = True
        out.append(entry)

    if n_v > 0 and mask.all():
        raise FEError(f"not_converged masks all {n_v} vertices of '{label_part}': no unmasked vertices remain")
    return out, mask


def _resolve_not_converged(X: np.ndarray, not_converged: list[dict] | None, mirror_y: bool,
                           mirror_z: float | None = None) -> list[dict]:
    return mask_not_converged(X, not_converged, mirror_y=mirror_y, mirror_z=mirror_z)[0]


def _unmasked_fe_governing_peak(result: dict, f: dict, nodes: np.ndarray, tets: np.ndarray, vm: np.ndarray,
                                used: np.ndarray, nc_fe_mask: np.ndarray, mirror_y: bool,
                                mirror_z: float | None = None) -> tuple[np.ndarray, float, float]:
    """Recompute the FE governing peak (p_fe, fe_peak_vm, h_at_peak) on body outside nc_fe_mask when result['peak_at']
    itself falls inside a registered not_converged singular region."""
    from scipy.spatial import cKDTree

    from .mesh import FACES, node_mask

    fe_ok = np.isfinite(vm[used]) & (~nc_fe_mask)
    skip = float(result.get("clamp_skip") or 0.0)

    # Recover case peak_in (if any) from log.txt line 2 when present
    saved_case = None
    if result.get("dir"):
        lg = Path(result["dir"]) / "log.txt"
        if lg.is_file():
            try:
                lines = lg.read_text(encoding="utf-8", errors="replace").splitlines()
                if len(lines) >= 2 and lines[1].startswith("{"):
                    saved_case = json.loads(lines[1])
            except (ValueError, OSError):
                saved_case = None

    if saved_case and saved_case.get("peak_in"):
        pts_unmirrored = nodes[used].copy()
        if mirror_y:
            pts_unmirrored[:, 1] *= -1.0
        if mirror_z is not None:
            pts_unmirrored[:, 2] = 2.0 * float(mirror_z) - pts_unmirrored[:, 2]
        fe_ok &= node_mask(pts_unmirrored, saved_case["peak_in"])

    if skip > 0.0 and "disp" in f:
        allf = tets[:, FACES].reshape(-1, 6)
        key = np.sort(allf[:, :3], axis=1)
        _, first, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
        bf = allf[np.sort(first[cnt == 1])]
        if len(bf):
            zero_dofs = (np.abs(f["disp"][bf]) <= 1e-11).all(axis=1).sum(axis=1)
            clamped_bf = bf[zero_dofs >= 2]
            if len(clamped_bf):
                clamp_pts = nodes[np.unique(clamped_bf)]
                fe_ok &= cKDTree(clamp_pts).query(nodes[used])[0] > skip

    if not fe_ok.any():
        raise FEError("not_converged and clamp_skip leave no unmasked FE nodes on the target body to read a governing peak")

    k_gov = int(np.argmax(np.where(fe_ok, vm[used], -1.0)))
    i_gov = int(used[k_gov])
    el = np.nonzero((tets == i_gov).any(1))[0][:40]
    c = nodes[tets[el][:, :4]]
    h_loc = float(np.mean([np.linalg.norm(c[:, i] - c[:, j], axis=1).mean() for i in range(4) for j in range(i)]))
    return nodes[i_gov].copy(), float(vm[i_gov]), h_loc


def map_to_twin(result, part: str, load_case: str, load: str, mesh_set: str | None = None, body: int = 0,
                allowable: float | None = None, source: str = "", out_dir: Path | None = None, quiet: bool = False,
                case_group: str | None = None, allowable_name: str | None = None, scaling: dict | None = None,
                not_converged: list[dict] | None = None, mirror_y: bool = False,
                mirror_z: float | None = None, sym_y: float | None = None,
                allow_cad_mismatch: bool = False, cad_mismatch_note: str | None = None) -> dict:
    """Map a solve's von Mises and u = vM / allowable onto the twin part's mesh vertices; write
    data/fe_fields/<part>/<load_case>.{vm,u}.f16 and .json (px2.fe_field v1.1). The FE geometry must be in frame B at
    the part's export pose (geometry {"part": ...} is). mirror_y mirrors FE coordinates across y = 0 for mirrored twin
    parts; mirror_z mirrors across z = mirror_z (opposite-hand lower clamps); sym_y reflects twin query vertices with
    y < sym_y across y = sym_y when the FE solve is a symmetric half-model. Returns the JSON dict plus the check."""
    if case_group is not None and case_group not in VALID_CASE_GROUPS:
        raise FEError(f"case_group must be one of {VALID_CASE_GROUPS}, got {case_group!r}")
    f = result.fields()
    nodes = np.array(f["nodes"], dtype=float, copy=True)
    if mirror_y:
        nodes[:, 1] *= -1.0
    if mirror_z is not None:
        nodes[:, 2] = 2.0 * float(mirror_z) - nodes[:, 2]
    tets, vm = f["tets"], f["vm"].astype(float)
    sel = f["body"] == body
    tets = tets[sel]
    ms = mesh_set_info(mesh_set)
    m = part_mesh(part, mesh_set, merged=False)
    X = np.asarray(m.vertices, float)
    X_q = X.copy()
    if sym_y is not None:
        sy = float(sym_y)
        ref_mask = X_q[:, 1] < sy
        X_q[ref_mask, 1] = 2.0 * sy - X_q[ref_mask, 1]
    vmv, dist = interpolate(nodes, tets, vm, X_q)
    vmv = np.maximum(vmv, 0.0)
    al = allowable or result.get("allowable")
    if not al:
        raise FEError("map_to_twin needs an allowable (MPa): pass allowable= or solve with a material that has Sy")
    uv = vmv / al
    h_peak0 = float(result["h_at_peak"])
    if np.median(dist) > h_peak0 and np.median(dist) > 0.2 and not (allow_cad_mismatch and np.median(dist) < 2.0):
        raise FEError(f"the FE mesh does not sit on '{part}' (median vertex distance {np.median(dist):.2f} mm): "
                      "solve with geometry {'part': ...} or in frame B at the export pose")

    from scipy.spatial import cKDTree

    nc_input = not_converged if not_converged is not None else result.get("not_converged")
    nc_list, nc_vert_mask = mask_not_converged(X, nc_input, mirror_y=mirror_y, mirror_z=mirror_z, part=part)
    valid_v = ~nc_vert_mask

    # Build matching not_converged mask on the FE body nodes so both FE peak and twin vertices exclude singular regions
    used = np.unique(tets)
    X_fe = nodes[used]
    nc_fe_mask = np.zeros(len(used), dtype=bool)
    p_fe = np.asarray(result["peak_at"], float).copy()
    if mirror_y:
        p_fe[1] *= -1.0
    if mirror_z is not None:
        p_fe[2] = 2.0 * float(mirror_z) - p_fe[2]
    fe_peak_vm = float(result["peak_vm"])
    h_peak = h_peak0
    fe_peak_masked = False
    for ent in nc_list:
        if ent.get("at_B") is not None and ent.get("radius_mm") is not None:
            pt_nc = np.asarray(ent["at_B"], dtype=float)
            r_nc = float(ent["radius_mm"])
            nc_fe_mask |= np.linalg.norm(X_fe - pt_nc, axis=1) <= r_nc
            if float(np.linalg.norm(p_fe - pt_nc)) <= r_nc:
                fe_peak_masked = True
        elif ent.get("vertices"):
            xv = X_q[ent["vertices"]]
            tol_v = max(0.5 * h_peak0, 1e-2)
            nc_fe_mask |= cKDTree(xv).query(X_fe)[0] <= tol_v
            if float(cKDTree(xv).query(p_fe)[0]) <= tol_v:
                fe_peak_masked = True
    if not fe_peak_masked and nc_vert_mask.any():
        nearest_twin = int(np.argmin(np.linalg.norm(X_q - p_fe, axis=1)))
        if nc_vert_mask[nearest_twin] and float(np.linalg.norm(X_q[nearest_twin] - p_fe)) <= h_peak0:
            fe_peak_masked = True

    if fe_peak_masked:
        p_fe, fe_peak_vm, h_peak = _unmasked_fe_governing_peak(
            result, f, nodes, tets, vm, used, nc_fe_mask, mirror_y=mirror_y, mirror_z=mirror_z,
        )

    # check 1, the governing peak (outside any registered not_converged singular regions and away from held faces):
    # among the unmasked twin vertices within 3 mm of it, the highest one is the vertex nearest to the FE peak, to
    # within one element (or triangle surface point for coarse SW STL flat faces), and its value is within 5 % of the FE peak.
    # check 2: values at unmasked twin vertices coinciding with FE nodes (< 0.001 mm) equal the FE nodal values (5 %).
    dv = np.linalg.norm(X_q - p_fe, axis=1)
    dv_min = float(dv[valid_v].min())
    surf_pt, surf_dist = _closest_point_on_triangles(np.asarray(m.triangles, float), p_fe)
    local = (dv < 3.0) & valid_v
    cad_mismatch = bool(allow_cad_mismatch and (np.median(dist) > 0.2 or dist.max() > 1.0 or surf_dist > 1.0))
    if dv_min <= max(1.0, 2.0 * h_peak) or cad_mismatch:
        if not local.any() and not cad_mismatch:
            raise FEError(f"no unmasked vertex of '{part}' within 3 mm of the FE peak {p_fe.round(2).tolist()}: the solve is not on this part")
        ipk = int(np.argmax(np.where(local, vmv, -1.0))) if local.any() else int(np.argmin(np.where(valid_v, dv, np.inf)))
        twin_vm = float(vmv[ipk])
        twin_u = float(uv[ipk])
        twin_at = X[ipk]
        peak_gap = float(dv[ipk] - dv_min)      # 0 when the highest local unmasked vertex is the nearest one
        peak_sampling = "vertex"
    elif surf_dist <= max(h_peak, 0.25):
        # Coarse SolidWorks STL: triangle surface matches the FE solid even where flat faces lack interior vertices
        surf_q = surf_pt.copy()
        if sym_y is not None and surf_q[1] < float(sym_y):
            surf_q[1] = 2.0 * float(sym_y) - surf_q[1]
        vm_s, _ = interpolate(nodes, tets, vm, surf_q[None, :])
        twin_vm = float(max(vm_s[0], 0.0))
        twin_u = twin_vm / al
        twin_at = surf_pt
        peak_gap = float(surf_dist)
        peak_sampling = "surface_point"
    elif local.any():
        ipk = int(np.argmax(np.where(local, vmv, -1.0)))
        twin_vm = float(vmv[ipk])
        twin_u = float(uv[ipk])
        twin_at = X[ipk]
        peak_gap = float(dv[ipk] - dv_min)
        peak_sampling = "vertex"
    elif not allow_cad_mismatch:
        raise FEError(f"no unmasked vertex or surface of '{part}' within {max(h_peak, 0.25):.2f} mm of the FE peak {p_fe.round(2).tolist()}: the solve is not on this part")
    else:
        cad_mismatch = True
        ipk = int(np.argmin(np.where(valid_v, dv, np.inf)))
        twin_vm = float(vmv[ipk])
        twin_u = float(uv[ipk])
        twin_at = X[ipk]
        peak_gap = float(dv[ipk] - dv_min)
        peak_sampling = "vertex"
    peak_rel = float(twin_vm / fe_peak_vm - 1.0) if fe_peak_vm > 0.0 else 0.0
    ig = int(np.argmax(vmv))
    fe_valid_nodes = used[~nc_fe_mask] if (~nc_fe_mask).any() else used
    d_nn, i_nn = cKDTree(nodes[fe_valid_nodes]).query(X_q)
    near = d_nn < 1e-3        # coinciding: twin vertex and FE node within 1 micron
    hi = vmv > 0.2 * fe_peak_vm
    pick = near & hi & valid_v
    rel = np.abs(vmv[pick] - vm[fe_valid_nodes][i_nn[pick]]) / vm[fe_valid_nodes][i_nn[pick]] if pick.any() else np.array([np.nan])
    d = Path(out_dir) if out_dir else FIELDS / _safe(part)
    d.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"[^\w\-]+", "_", load_case).strip("_")
    (d / f"{name}.vm.f16").write_bytes(vmv.astype("<f2").tobytes())
    (d / f"{name}.u.f16").write_bytes(uv.astype("<f2").tobytes())
    norm_scaling = _normalise_scaling(result, scaling)
    scales_lin = bool(result["linear"]) and (norm_scaling is None or norm_scaling.get("mode") != "none")
    # Optional superposition basis stress tensors (N, 6) in MPa, exported alongside .vm/.u when basis entries give fe_key
    if norm_scaling and norm_scaling.get("mode") == "superposition":
        from . import api
        basis_out = []
        for idx_b, b_ent in enumerate(norm_scaling.get("basis", [])):
            b_copy = dict(b_ent)
            if b_copy.get("fe_key") and not b_copy.get("tensor_f16"):
                rb = api.load(b_copy["fe_key"])
                fb = rb.fields()
                bnodes = np.array(fb["nodes"], dtype=float, copy=True)
                if mirror_y:
                    bnodes[:, 1] *= -1.0
                if mirror_z is not None:
                    bnodes[:, 2] = 2.0 * float(mirror_z) - bnodes[:, 2]
                btets = fb["tets"][fb["body"] == int(b_copy.get("body", body))]
                bstress, _ = interpolate(bnodes, btets, fb["stress"].astype(float), X_q)
                tname = f"{name}_basis_{idx_b}.stress.f16"
                (d / tname).write_bytes(bstress.astype("<f2").tobytes())
                b_copy["tensor_f16"] = tname
            basis_out.append(b_copy)
        norm_scaling["basis"] = basis_out
    check_dict = dict(
        nearest_vertex_to_fe_peak_mm=round(float(dv_min), 3), peak_gap_mm=round(peak_gap, 3),
        peak_surface_dist_mm=round(float(surf_dist), 4),
        element_size_at_peak_mm=round(h_peak, 3), peak_within_one_element=bool(peak_gap <= h_peak),
        peak_value_diff_pct=round(100 * peak_rel, 2), peak_value_within_5pct=bool(abs(peak_rel) <= 0.05),
        n_matching_points=int(pick.sum()), n_surface_points=int((dist < 0.05).sum()),
        max_rel_diff_pct=round(float(np.nanmax(rel) * 100), 2) if pick.any() else None,
        p95_rel_diff_pct=round(float(np.nanpercentile(rel, 95) * 100), 2) if pick.any() else None,
        median_vertex_to_fe_mm=round(float(np.median(dist)), 4), max_vertex_to_fe_mm=round(float(dist.max()), 3),
    )
    if cad_mismatch:
        check_dict["cad_glb_mismatch"] = True
        check_dict["cad_glb_mismatch_note"] = cad_mismatch_note or "GLB mesh predates STEP CAD revision"
    gov_peak = dict(
        fe_vm_MPa=round(float(fe_peak_vm), 2), fe_at_B=[round(float(v), 3) for v in p_fe],
        twin_vm_MPa=round(twin_vm, 2), twin_u=round(twin_u, 4),
        twin_at_B=[round(float(v), 3) for v in twin_at],
        sampling=peak_sampling,
        note="the peak the solve reports (inside its peak_in window, away from held faces and not_converged singularities); colour scales should use it",
    )
    if peak_sampling == "surface_point":
        i_near = int(np.argmin(np.where(valid_v, dv, np.inf)))
        gov_peak["nearest_vertex_vm_MPa"] = round(float(vmv[i_near]), 2)
        gov_peak["nearest_vertex_dist_mm"] = round(float(dv[i_near]), 3)
    meta = dict(
        format="px2.fe_field", version="1.1", part=part, mesh_set=ms["id"], glb_sha256=ms["glb_sha256"],
        n_vertices=int(len(X)), vertex_order="GLB primitive order (trimesh process=False), frame B",
        vertices_sha256=hashlib.sha256(np.round(X, 3).astype("<f4").tobytes()).hexdigest(),
        load_case=load_case, case_group=case_group, load_applied=load, allowable_MPa=float(al),
        allowable_name=allowable_name, units={"vm": "MPa", "u": "vm / allowable"},
        files={"vm": f"{name}.vm.f16", "u": f"{name}.u.f16"}, dtype="float16 little-endian, one per vertex",
        scales_linearly=scales_lin,
        scaling_note=(norm_scaling.get("note") if norm_scaling and norm_scaling.get("note") else
                      ("linear elastic, no contact: every value scales with the load" if scales_lin else
                       "NOT linear (contact, plasticity or large displacement): valid at this load only")),
        scaling=norm_scaling,
        not_converged=nc_list,
        governing_peak=gov_peak,
        part_max=dict(vm_MPa=round(float(vmv[ig]), 2), at_B=[round(float(v), 3) for v in X[ig]],
                      note="highest vertex anywhere: may sit at a held hole or a load patch (model artefact)"),
        source_study=source, fe_case=result["name"], fe_key=result["key"],
        solver="CalculiX C3D10 via tools/fe", label="simulated",
        check=check_dict,
    )
    if nc_list:
        ig_unmasked = int(np.argmax(np.where(valid_v, vmv, -1.0)))
        meta["unmasked_part_max"] = dict(
            vm_MPa=round(float(vmv[ig_unmasked]), 2),
            at_B=[round(float(v), 3) for v in X[ig_unmasked]],
            n_masked_vertices=int(nc_vert_mask.sum()),
        )
    (d / f"{name}.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
    if not quiet:
        c = meta["check"]
        g = meta["governing_peak"]
        mr = f"{c['max_rel_diff_pct']:.2f} %" if c["max_rel_diff_pct"] is not None else f"{c['n_surface_points']} surface verts (median {c['median_vertex_to_fe_mm']:.3f} mm)"
        print(f"fields of {part} -> {d}: {len(X)} vertices; governing peak {g['twin_vm_MPa']:.1f} MPa on the twin vs "
              f"{g['fe_vm_MPa']:.1f} FE ({c['peak_value_diff_pct']:+.1f} %), u {g['twin_u']:.3f}; twin peak = nearest vertex "
              f"to within {c['peak_gap_mm']:.2f} mm (element {h_peak:.2f} mm); "
              f"{c['n_matching_points']} matching points ({mr}); "
              + ("scales linearly" if meta["scales_linearly"] else "NOT linear"))
    return meta


def _nc_matches(meta_nc: list[dict], entry_nc: list[dict], mirror_y: bool,
                mirror_z: float | None = None) -> bool:
    if len(meta_nc) != len(entry_nc):
        return False
    mirrored = bool(mirror_y or mirror_z is not None)
    for m_nc, e_nc in zip(meta_nc, entry_nc):
        if not isinstance(m_nc, dict) or not isinstance(e_nc, dict):
            return False
        for k in ("where", "note", "values_MPa"):
            if k in e_nc and m_nc.get(k) != e_nc.get(k):
                return False
        if e_nc.get("radius_mm") is not None:
            if m_nc.get("radius_mm") is None or abs(float(m_nc["radius_mm"]) - float(e_nc["radius_mm"])) > 1e-6:
                return False
        if e_nc.get("at_B") is not None:
            eb = e_nc["at_B"]
            exp_at = [
                round(float(eb[0]), 3),
                round(-float(eb[1]) if mirror_y else float(eb[1]), 3),
                round(2.0 * float(mirror_z) - float(eb[2]) if mirror_z is not None else float(eb[2]), 3),
            ]
            if m_nc.get("at_B") != exp_at:
                return False
        if not mirrored and e_nc.get("vertices") is not None and e_nc.get("at_B") is None:
            if m_nc.get("vertices") != sorted({int(v) for v in e_nc["vertices"]}):
                return False
        if mirrored and e_nc.get("mirror_vertices") is not None:
            if m_nc.get("vertices") != sorted({int(v) for v in e_nc["mirror_vertices"]}):
                return False
    return True


def _is_up_to_date(out_dir: Path, name: str, part: str, ms: dict, entry: dict, expected_scaling: dict | None,
                   mirror_y: bool = False, mirror_z: float | None = None) -> bool:
    jp = out_dir / f"{name}.json"
    if not (jp.exists() and (out_dir / f"{name}.vm.f16").exists() and (out_dir / f"{name}.u.f16").exists()):
        return False
    try:
        meta = json.loads(jp.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return False
    if (meta.get("version") != "1.1" or meta.get("glb_sha256") != ms["glb_sha256"]
            or meta.get("mesh_set") != ms["id"] or meta.get("part") != part
            or meta.get("fe_key") != entry["fe_key"]
            or meta.get("load_case") != entry["load_case"]
            or meta.get("load_applied") != entry["load"]
            or meta.get("case_group") != entry.get("case_group")
            or meta.get("allowable_name") != entry.get("allowable_name")):
        return False
    if entry.get("allowable_MPa") is not None and float(meta.get("allowable_MPa", 0)) != float(entry["allowable_MPa"]):
        return False
    if expected_scaling is not None and meta.get("scaling") != expected_scaling:
        return False
    if not _nc_matches(meta.get("not_converged") or [], entry.get("not_converged") or [], mirror_y, mirror_z=mirror_z):
        return False
    return True


def export_all(manifest_path: Path | None = None, mesh_set: str | None = None, out_root: Path | None = None,
               force: bool = False, quiet: bool = False) -> dict:
    """Map every registered study in data/fe_fields/manifest.json from the FE cache onto the active twin mesh set.
    Incremental and idempotent: skips fields whose glb_sha256, FE cache key and v1.1 metadata already match."""
    from . import api
    mp = Path(manifest_path) if manifest_path else MANIFEST
    if not mp.exists():
        raise FEError(f"FE manifest not found: {mp}")
    man = json.loads(mp.read_text(encoding="utf-8"))
    ms = mesh_set_info(mesh_set)
    root = Path(out_root) if out_root else FIELDS
    loaded: dict[str, dict] = {}
    exported, skipped = [], []
    for entry in man.get("entries", []):
        targets = [(entry["part"], bool(entry.get("mirror_y", False)), entry.get("mirror_z"))]
        for mp_item in entry.get("mirror_parts", []):
            if isinstance(mp_item, str):
                targets.append((mp_item, True, None))
            else:
                targets.append((mp_item["part"], bool(mp_item.get("mirror_y", False)), mp_item.get("mirror_z")))
        name = re.sub(r"[^\w\-]+", "_", entry["load_case"]).strip("_")
        for part, mirror_y, mirror_z in targets:
            out_dir = root / _safe(part)
            # Only check expected_scaling directly when not nonlinear-overridden; if result cached in memory check with it
            if not force and _is_up_to_date(out_dir, name, part, ms, entry, entry.get("scaling"), mirror_y=mirror_y, mirror_z=mirror_z):
                skipped.append(f"{_safe(part)}/{name}")
                if not quiet:
                    print(f"skip (up to date): {_safe(part)}/{name} [{ms['id']}]")
                continue
            key = entry["fe_key"]
            if key not in loaded:
                loaded[key] = api.load(key)
            r = loaded[key]
            norm_scaling = _normalise_scaling(r, entry.get("scaling"))
            if not force and _is_up_to_date(out_dir, name, part, ms, entry, norm_scaling, mirror_y=mirror_y, mirror_z=mirror_z):
                skipped.append(f"{_safe(part)}/{name}")
                if not quiet:
                    print(f"skip (up to date): {_safe(part)}/{name} [{ms['id']}]")
                continue
            map_to_twin(
                r, part, load_case=entry["load_case"], load=entry["load"], mesh_set=ms["id"],
                body=int(entry.get("body", 0)), allowable=entry.get("allowable_MPa"),
                source=entry.get("source", ""), out_dir=out_dir, quiet=quiet,
                case_group=entry.get("case_group"), allowable_name=entry.get("allowable_name"),
                scaling=entry.get("scaling"), not_converged=entry.get("not_converged"),
                mirror_y=mirror_y, mirror_z=mirror_z, sym_y=entry.get("sym_y"),
                allow_cad_mismatch=bool(entry.get("allow_cad_mismatch", False)),
                cad_mismatch_note=entry.get("cad_mismatch_note"),
            )
            exported.append(f"{_safe(part)}/{name}")
    return {"mesh_set": ms["id"], "glb_sha256": ms["glb_sha256"], "exported": exported, "skipped": skipped,
            "total": len(exported) + len(skipped)}
