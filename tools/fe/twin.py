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
VALID_SCALING_MODES = ("linear", "superposition", "moving", "none")


def manifest_entries(manifest_path: Path | None = None) -> list[dict]:
    """Every registered FE study: the entries of manifest.json, then those of manifest.d/*.json next to it (sorted by
    file name; each file holds {"entries": [...]} or one entry). New studies go in their own manifest.d/<TASK>.json,
    so FE tasks built in parallel never edit the same file (Run 3, coordinator 12-08). Same (part, load_case) twice
    is an error: one study, one place."""
    mp = Path(manifest_path) if manifest_path else MANIFEST
    if not mp.exists():
        raise FEError(f"FE manifest not found: {mp}")
    entries = list(json.loads(mp.read_text(encoding="utf-8")).get("entries", []))
    d = mp.parent / "manifest.d"
    for f in sorted(d.glob("*.json")) if d.is_dir() else []:
        data = json.loads(f.read_text(encoding="utf-8"))
        entries += list(data.get("entries", [data] if "part" in data else []))
    seen: dict[tuple, int] = {}
    for i, e in enumerate(entries):
        k = (e.get("part"), e.get("load_case"))
        if k in seen:
            raise FEError(f"FE manifest: {k[0]} / {k[1]} is registered twice (manifest.json and manifest.d/ together)")
        seen[k] = i
    return entries


def mesh_set_info(mesh_set: str | None = None) -> dict:
    """The twin mesh set (default: the design build p2_sized's set in meshes/index.json, LIMB-TWIN; p2_pick's before):
    id, folder, glb path and hash."""
    idx = json.loads((WEB3D / "meshes" / "index.json").read_text(encoding="utf-8"))
    ms = mesh_set or idx.get("builds", {}).get("p2_sized") or idx.get("builds", {}).get("p2_pick") or idx["default"]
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
    stl_meshes = []
    for p in parts:   # "also": more twin parts (or {"stl": path}), one body each (body 1, 2, ... in this order)
        stl = Path(p["stl"]) if "stl" in p else part_stl(p["part"], p.get("mesh_set"), p.get("minus"))
        sm = trimesh.load(str(stl), force="mesh")
        boxes.append(sm.bounds)
        stl_meshes.append(sm)
        gmsh.merge(str(stl))
    gmsh.model.mesh.classifySurfaces(math.radians(g.get("angle_deg", 40)), True, True, math.pi)
    gmsh.model.mesh.createGeometry()
    s = [t for _, t in gmsh.model.getEntities(2)]
    if len(parts) == 1:
        groups = [s]
    else:
        from scipy.spatial import cKDTree
        trees = [cKDTree(sm.vertices) for sm in stl_meshes]
        groups = [[] for _ in parts]
        for t in s:
            b = np.array(gmsh.model.getBoundingBox(2, t))
            inside = [i for i, bb in enumerate(boxes) if np.all(b[:3] >= bb[0] - 1e-3) and np.all(b[3:] <= bb[1] + 1e-3)]
            if len(inside) == 1:
                groups[inside[0]].append(t)
            elif len(inside) > 1:
                _, coords, _ = gmsh.model.mesh.getNodes(2, t, includeBoundary=True)
                pts = coords.reshape(-1, 3)
                if len(pts) > 64:
                    pts = pts[::max(1, len(pts) // 64)]
                dists = [(float(trees[i].query(pts)[0].mean()), i) for i in inside]
                dists.sort()
                if dists[0][0] < 1e-3 and (len(dists) == 1 or dists[1][0] > dists[0][0] + 1e-4):
                    groups[dists[0][1]].append(t)
                else:
                    raise FEError(f"bad geometry: surface {t} ambiguous between bodies {[p.get('part', p.get('stl')) for p in parts]}")
            else:
                raise FEError(f"bad geometry: the parts {[p.get('part', p.get('stl')) for p in parts]} do not enclose surface {t}")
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
    # A point outside every candidate tet that coincides with an FE node (within 1 um: a twin vertex a fraction of a
    # micron off the FE surface after a rigid rotate_B placement) is taken by the tet nearest in distance, not by the
    # largest min barycentric: barycentric coordinates scale with the tet's size, so a large tet 7.5 um away beat the
    # small tet whose corner node sat 0.6 um from the point (MAINRED-1219: LeftCam dry fire on px2_2026-12-17, 208.8 vs
    # node 230.8 MPa, check 2 9.49 %). A tet with that node as a corner is always within d_nn, so the pick is one of
    # them or closer. Points inside a tet, and points farther off the FE surface (a coarse twin chord), are unchanged.
    out_i = np.nonzero((best_m < 0.0) & (d_nn < 1e-3))[0]
    if len(out_i):
        def _clamped_dist(t_, Xo, L_):
            Lc = np.clip(L_, 0.0, None)
            Lc /= Lc.sum(1, keepdims=True)
            return np.linalg.norm(np.einsum("nk,nkj->nj", Lc, C[t_]) - Xo, axis=1)
        Xo = X[out_i]
        best_d = _clamped_dist(best_t[out_i], Xo, best_L[out_i])
        for j in range(cand.shape[1]):
            t = cand[out_i, j]
            L = _bary(C[t], Xo)
            dj = _clamped_dist(t, Xo, L)
            better = dj < best_d - 1e-9
            if better.any():
                ib = out_i[better]
                best_d[better], best_t[ib], best_L[ib], best_m[ib] = dj[better], t[better], L[better], L[better].min(1)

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


TENSOR_ORDER = ["xx", "yy", "zz", "xy", "yz", "zx"]   # GPU-2: order of the 6 values per vertex in every *.stress.f16
TENSOR_UNITS = "MPa"
SUPERPOSITION_SELFCHECK_TOL = 0.005


def _mirror_tensor(s: np.ndarray, mirror_y: bool, mirror_z: bool) -> np.ndarray:
    """Stress tensors (N, 6) in TENSOR_ORDER of a part mirrored across a y and/or z plane: each shear term with one
    mirrored index changes sign (y: xy, yz; z: yz, zx). Returns a new array."""
    out = np.array(s, dtype=float, copy=True)
    if mirror_y:
        out[:, [3, 4]] *= -1.0
    if mirror_z:
        out[:, [4, 5]] *= -1.0
    return out


def vm_of(s: np.ndarray) -> np.ndarray:
    """von Mises of (..., 6) stresses in TENSOR_ORDER."""
    d = s[..., :3] - np.roll(s[..., :3], -1, axis=-1)
    return np.sqrt(0.5 * (d**2).sum(-1) + 3.0 * (s[..., 3:] ** 2).sum(-1))


def superposition_selfcheck(tensor_files, ref_weights, vm_ref, tol: float = SUPERPOSITION_SELFCHECK_TOL) -> dict:
    """vM of sum_k ref_weight_k * basis_k (read back from the written .stress.f16 files) against the exported vm
    (a path to a .vm.f16 file or an array), at every vertex. The error is relative to max(vm, 1 % of the field's
    largest vm): float16 tensors carry about 5e-4 relative error per component, which a near-zero vm cannot resolve.
    Raises FEError beyond tol (a wrong component grouping, or a mirror applied to some bases only)."""
    B = [np.fromfile(Path(fp), dtype="<f2").astype(float).reshape(-1, 6) for fp in tensor_files]
    ref = np.fromfile(Path(vm_ref), dtype="<f2").astype(float) if isinstance(vm_ref, (str, Path)) else np.asarray(vm_ref, float)
    if any(len(b) != len(ref) for b in B):
        raise FEError(f"superposition self-check: tensor files hold {[len(b) for b in B]} vertices, vm holds {len(ref)}")
    comb = sum(w * b for w, b in zip(ref_weights, B))
    v = vm_of(comb)
    ok = np.isfinite(ref) & np.isfinite(v)
    den = np.maximum(ref[ok], 0.01 * float(ref[ok].max() if ok.any() else 1.0))
    err = np.abs(v[ok] - ref[ok]) / np.maximum(den, 1e-12)
    worst = float(err.max()) if err.size else 0.0
    out = {"max_rel_err": round(worst, 6), "tol": tol, "n_vertices": int(ok.sum()),
           "ref_weights": [float(w) for w in ref_weights], "pass": bool(worst <= tol)}
    if not out["pass"]:
        iv = int(np.nonzero(ok)[0][int(np.argmax(err))])
        raise FEError(f"superposition self-check failed: vM of the reference combination differs from the exported "
                      f"vm by {100 * worst:.2f} % at vertex {iv} (tolerance {100 * tol:.1f} %): wrong tensor order "
                      "or a mirror missing on some bases")
    return out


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
                       part: str = "", mirror_z: float | None = None,
                       mirror_y0: float = 0.0, missing_ok: bool = False) -> tuple[list[dict], np.ndarray]:
    """missing_ok (a field flagged allow_cad_mismatch only, LIMB-TWIN 12-18): a region with no vertex of the changed part
    is kept with "vertices": [] and "absent_on_cad": true instead of refused.
    Resolve and validate not_converged singular/sharp-corner regions on vertex array X (N, 3) in frame B.
    Supports explicit 'vertices' indices and/or ('at_B', 'radius_mm') balls (mirroring y -> -y when mirror_y=True,
    y -> 2 * mirror_y0 - y when mirror_y0 is set; and z -> 2 * mirror_z - z when mirror_z is set). Returns (resolved_entries, boolean_vertex_mask)."""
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
                2.0 * float(mirror_y0) - float(at_b[1]) if mirror_y else float(at_b[1]),
                2.0 * float(mirror_z) - float(at_b[2]) if mirror_z is not None else float(at_b[2]),
            ]
            entry["at_B"] = [round(v, 3) for v in pt]
            if rad_raw is not None:
                r = float(rad_raw)
                if r <= 0.0:
                    raise FEError(f"not_converged[{idx}] radius_mm must be > 0, got {rad_raw!r}")
                entry["radius_mm"] = r
                in_ball = np.nonzero(np.linalg.norm(pts - np.asarray(pt, dtype=float), axis=1) <= r)[0]
                if len(in_ball) == 0 and not v_set and missing_ok:
                    entry["vertices"] = []
                    entry["absent_on_cad"] = True
                    entry.pop("mirror_vertices", None)
                    out.append(entry)
                    continue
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
                           mirror_z: float | None = None, mirror_y0: float = 0.0) -> list[dict]:
    return mask_not_converged(X, not_converged, mirror_y=mirror_y, mirror_z=mirror_z, mirror_y0=mirror_y0)[0]


# ------------------------------------------------------------------------------------------------ display mesh (FE-DMESH)
# Face node order (corner, corner, corner, mid 0-1, mid 1-2, mid 2-0) for the four faces of a C3D10 tet
# (copied from docs/fe/twin_gpu/fe_backend_reference.py).
_FACE = np.array([[0, 1, 2, 4, 5, 6], [0, 3, 1, 7, 8, 4], [1, 3, 2, 8, 9, 5], [0, 2, 3, 6, 9, 7]])


def fe_surface(tets: np.ndarray, full: bool = True):
    """tets (T, 10) connectivity of ONE body (filter fields.npz 'body' first).
    Returns (tri (n, 3) node indices, used node ids). full=True: each boundary face as 4 flat triangles on its
    6 nodes (desktop). full=False: 1 triangle on the 3 corner nodes, a quarter of the triangles (phone)."""
    f = tets[:, _FACE].reshape(-1, 6)
    key = np.sort(f[:, :3], axis=1)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    b = f[cnt[inv.ravel()] == 1]                              # a face owned by a single tet is on the boundary
    a, b_, c, ab, bc, ca = b.T
    if not full:
        tri = np.stack((a, b_, c), 1)
    else:
        tri = np.concatenate([np.stack(t, 1) for t in ((a, ab, ca), (ab, b_, bc), (ca, bc, c), (ab, bc, ca))])
    return tri, np.unique(tri)


def _pt_tri_dist2(P: np.ndarray, A: np.ndarray, B: np.ndarray, C: np.ndarray) -> np.ndarray:
    """Exact squared Euclidean distance from points P (n, 3) to triangles (A, B, C) (n, 3)."""
    ab = B - A
    ac = C - A
    ap = P - A
    d1 = np.einsum("ij,ij->i", ab, ap)
    d2 = np.einsum("ij,ij->i", ac, ap)
    bp = P - B
    d3 = np.einsum("ij,ij->i", ab, bp)
    d4 = np.einsum("ij,ij->i", ac, bp)
    cp = P - C
    d5 = np.einsum("ij,ij->i", ab, cp)
    d6 = np.einsum("ij,ij->i", ac, cp)
    vc = d1 * d4 - d3 * d2
    vb = d5 * d2 - d1 * d6
    va = d3 * d6 - d5 * d4
    s = va + vb + vc
    denom = np.where(np.abs(s) > 1e-30, 1.0 / np.where(np.abs(s) > 1e-30, s, 1.0), 0.0)
    res = A + ab * (vb * denom)[:, None] + ac * (vc * denom)[:, None]
    m = (va <= 0.0) & ((d4 - d3) >= 0.0) & ((d5 - d6) >= 0.0)
    if m.any():
        den = np.maximum((d4[m] - d3[m]) + (d5[m] - d6[m]), 1e-30)
        res[m] = B[m] + (C[m] - B[m]) * ((d4[m] - d3[m]) / den)[:, None]
    m = (vb <= 0.0) & (d2 >= 0.0) & (d6 <= 0.0)
    if m.any():
        den = np.maximum(d2[m] - d6[m], 1e-30)
        res[m] = A[m] + ac[m] * (d2[m] / den)[:, None]
    m = (vc <= 0.0) & (d1 >= 0.0) & (d3 <= 0.0)
    if m.any():
        den = np.maximum(d1[m] - d3[m], 1e-30)
        res[m] = A[m] + ab[m] * (d1[m] / den)[:, None]
    m = (d1 <= 0.0) & (d2 <= 0.0)
    if m.any():
        res[m] = A[m]
    m = (d3 >= 0.0) & (d4 <= d3)
    if m.any():
        res[m] = B[m]
    m = (d6 >= 0.0) & (d5 <= d6)
    if m.any():
        res[m] = C[m]
    diff = P - res
    return np.einsum("ij,ij->i", diff, diff)


def _point_to_mesh_distance(mesh, pts: np.ndarray) -> np.ndarray:
    """Exact point-to-triangle-mesh distance (mm) via binary AABB BVH (pure numpy + scipy, no rtree needed)."""
    from scipy.spatial import cKDTree

    pts = np.asarray(pts, dtype=np.float64)
    if len(pts) == 0:
        return np.empty(0, dtype=np.float64)
    tris = np.asarray(mesh.triangles, dtype=np.float64)
    if len(tris) == 0:
        raise FEError("twin part mesh has no triangles for surface distance check")
    t_lo = tris.min(axis=1)
    t_hi = tris.max(axis=1)
    t_c = tris.mean(axis=1)
    nodes_bvh: list[tuple | None] = []

    def build(idx: np.ndarray) -> int:
        lo = t_lo[idx].min(axis=0)
        hi = t_hi[idx].max(axis=0)
        nid = len(nodes_bvh)
        if len(idx) <= 16:
            nodes_bvh.append((lo, hi, -1, -1, idx))
            return nid
        ax = int(np.argmax(hi - lo))
        med = np.median(t_c[idx, ax])
        left = idx[t_c[idx, ax] <= med]
        right = idx[t_c[idx, ax] > med]
        if len(left) == 0 or len(right) == 0:
            mid = len(idx) // 2
            left, right = idx[:mid], idx[mid:]
        nodes_bvh.append(None)
        l_id = build(left)
        r_id = build(right)
        nodes_bvh[nid] = (lo, hi, l_id, r_id, None)
        return nid

    root = build(np.arange(len(tris)))
    best2 = cKDTree(np.vstack([np.asarray(mesh.vertices, dtype=np.float64), t_c])).query(pts)[0] ** 2

    def walk(nid: int, pidx: np.ndarray) -> None:
        if len(pidx) == 0:
            return
        lo, hi, l_id, r_id, tidx = nodes_bvh[nid]
        p = pts[pidx]
        d = np.maximum(0.0, np.maximum(lo - p, p - hi))
        keep = np.einsum("ij,ij->i", d, d) < best2[pidx]
        if not keep.any():
            return
        pidx = pidx[keep]
        if tidx is not None:
            p = pts[pidx]
            for ti in tidx:
                A = np.broadcast_to(tris[ti, 0], p.shape)
                B = np.broadcast_to(tris[ti, 1], p.shape)
                C = np.broadcast_to(tris[ti, 2], p.shape)
                best2[pidx] = np.minimum(best2[pidx], _pt_tri_dist2(p, A, B, C))
        else:
            walk(l_id, pidx)
            walk(r_id, pidx)

    walk(root, np.arange(len(pts)))
    return np.sqrt(best2)


def _open_edge_count(tri: np.ndarray) -> int:
    edges = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    _, cnt = np.unique(edges, axis=0, return_counts=True)
    return int((cnt != 2).sum())


def _tri_areas_and_edges(pos: np.ndarray, tri: np.ndarray) -> tuple[float, float, float]:
    p0, p1, p2 = pos[tri[:, 0]], pos[tri[:, 1]], pos[tri[:, 2]]
    areas = 0.5 * np.linalg.norm(np.cross(p1 - p0, p2 - p0), axis=1)
    elen = np.concatenate([
        np.linalg.norm(p1 - p0, axis=1),
        np.linalg.norm(p2 - p1, axis=1),
        np.linalg.norm(p0 - p2, axis=1),
    ])
    return float(areas.sum()), float(elen.max()), float(np.median(elen))


def _in_regions(P: np.ndarray, regions: list[dict] | None) -> np.ndarray:
    """Points inside any of the boxes {"min_B": [x, y, z], "max_B": [x, y, z]} (frame B, mm)."""
    inside = np.zeros(len(P), dtype=bool)
    for r in regions or []:
        lo, hi = np.asarray(r["min_B"], float), np.asarray(r["max_B"], float)
        inside |= np.all((P >= lo) & (P <= hi), axis=1)
    return inside


def mismatch_regions_placed(regions: list[dict] | None, mirror_y: bool, mirror_z, mirror_y0: float = 0.0) -> list | None:
    """The manifest's cad_mismatch_regions (frame B of the entry's own part) for one export target: mirrored as the FE
    nodes are (mirror_y about mirror_y0, then mirror_z), so a mirror target gets the mirrored boxes."""
    if not regions:
        return None
    out = []
    for r in regions:
        a = _mirror_pt(r["min_B"], mirror_y, mirror_z, mirror_y0)
        b = _mirror_pt(r["max_B"], mirror_y, mirror_z, mirror_y0)
        out.append({**r, "min_B": [min(u, v) for u, v in zip(a, b)], "max_B": [max(u, v) for u, v in zip(a, b)]})
    return out


def build_display_surface(nodes: np.ndarray, tets_body: np.ndarray, twin_mesh_merged, part: str,
                          apply_mirror_y: bool = False, mismatch_regions: list[dict] | None = None) -> dict:
    """Build deterministic two-level FE boundary display surface + fail-loud export self-checks.

    mismatch_regions (TWIN-MESH-1220, TEMPORARY, a field flagged allow_cad_mismatch only): boxes in frame B where the
    CAD changed after the solve (a moved hole). Corner and mid-side vertices INSIDE them are measured and reported, not
    failed; every vertex outside them keeps the 0.1 mm check, and the closed-surface and area checks are unchanged."""
    if len(tets_body) == 0:
        raise FEError(f"display mesh for '{part}': target body has zero tets")
    pts = np.asarray(nodes, dtype=np.float64)
    if apply_mirror_y:
        pts = pts.copy()
        pts[:, 1] *= -1.0

    tri_full, used_full = fe_surface(tets_body, full=True)
    tri_lite, used_lite = fe_surface(tets_body, full=False)
    if len(tri_full) == 0 or len(tri_lite) == 0:
        raise FEError(f"display mesh for '{part}': FE boundary surface is empty")

    mid_nodes = np.setdiff1d(used_full, used_lite)
    surf_nodes = np.concatenate([used_lite, mid_nodes]).astype(np.int64)
    n_lite = int(len(used_lite))
    n_full = int(len(surf_nodes))

    remap = np.full(len(pts), -1, dtype=np.int64)
    remap[surf_nodes] = np.arange(n_full, dtype=np.int64)
    tri_lite_r = remap[tri_lite]
    tri_full_r = remap[tri_full]

    pos_f64 = pts[surf_nodes]
    pos_f32 = pos_f64.astype("<f4")

    # Orient outward so normals point out on both original and mirrored parts
    v0, v1, v2 = pos_f64[tri_full_r[:, 0]], pos_f64[tri_full_r[:, 1]], pos_f64[tri_full_r[:, 2]]
    signed_vol = float(np.einsum("ij,ij->i", v0, np.cross(v1, v2)).sum() / 6.0)
    if signed_vol < 0.0:
        tri_lite_r = tri_lite_r[:, [0, 2, 1]].copy()
        tri_full_r = tri_full_r[:, [0, 2, 1]].copy()
        signed_vol = -signed_vol

    # Self-check 1: closed surface (every edge used by exactly two triangles)
    open_full = _open_edge_count(tri_full_r)
    open_lite = _open_edge_count(tri_lite_r)
    if open_full != 0 or open_lite != 0:
        raise FEError(
            f"display mesh self-check failed for '{part}': surface is not closed "
            f"(open edges full={open_full}, lite={open_lite})"
        )

    # Self-check 2: surface area within 0.5 % of the twin part
    area_twin = float(twin_mesh_merged.area)
    area_full, max_edge_full, med_edge_full = _tri_areas_and_edges(pos_f64, tri_full_r)
    area_lite, max_edge_lite, med_edge_lite = _tri_areas_and_edges(pos_f64, tri_lite_r)
    area_diff_full_pct = 100.0 * (area_full / area_twin - 1.0) if area_twin > 0 else float("inf")
    area_diff_lite_pct = 100.0 * (area_lite / area_twin - 1.0) if area_twin > 0 else float("inf")
    if abs(area_diff_full_pct) > 0.5 or abs(area_diff_lite_pct) > 0.5:
        raise FEError(
            f"display mesh self-check failed for '{part}': area mismatch vs twin "
            f"(full={area_full:.2f} mm2 [{area_diff_full_pct:+.3f}%], "
            f"lite={area_lite:.2f} mm2 [{area_diff_lite_pct:+.3f}%], twin={area_twin:.2f} mm2, limit 0.5%)"
        )

    # Self-check 3: every corner vertex within 0.1 mm of twin surface; straight-C3D10 mid-side nodes verified on
    # corner-edge midpoint (or within 0.1 mm of twin surface if displaced/curved).
    d_corners = _point_to_mesh_distance(twin_mesh_merged, pos_f64[:n_lite])
    max_corner_dist = float(d_corners.max())
    in_reg = _in_regions(pos_f64, mismatch_regions)
    reg_check = None
    if mismatch_regions:
        out_c = d_corners[~in_reg[:n_lite]]
        reg_check = dict(n_corners_in_regions=int(in_reg[:n_lite].sum()),
                         max_corner_in_regions_mm=round(float(d_corners[in_reg[:n_lite]].max()) if in_reg[:n_lite].any() else 0.0, 6),
                         max_corner_outside_regions_mm=round(float(out_c.max()) if len(out_c) else 0.0, 6))
        max_corner_dist_checked = float(out_c.max()) if len(out_c) else 0.0
    else:
        max_corner_dist_checked = max_corner_dist
    if max_corner_dist_checked > 0.1:
        raise FEError(
            f"display mesh self-check failed for '{part}': corner vertex distance {max_corner_dist_checked:.4f} mm > 0.1 mm "
            f"from twin surface (wrong frame, mirror, or body)"
        )

    f_all = tets_body[:, _FACE].reshape(-1, 6)
    f_key = np.sort(f_all[:, :3], axis=1)
    _, f_inv, f_cnt = np.unique(f_key, axis=0, return_inverse=True, return_counts=True)
    bf = f_all[f_cnt[f_inv.ravel()] == 1]
    mid_ids_raw = np.concatenate([bf[:, 3], bf[:, 4], bf[:, 5]])
    mid_exp = np.vstack([
        0.5 * (pts[bf[:, 0]] + pts[bf[:, 1]]),
        0.5 * (pts[bf[:, 1]] + pts[bf[:, 2]]),
        0.5 * (pts[bf[:, 2]] + pts[bf[:, 0]]),
    ])
    mid_local = remap[mid_ids_raw] - n_lite
    edge_off = np.linalg.norm(pos_f64[n_lite + mid_local] - mid_exp, axis=1)
    per_mid_off = np.zeros(n_full - n_lite, dtype=np.float64)
    if len(mid_local):
        np.maximum.at(per_mid_off, mid_local, edge_off)
    max_mid_off = float(per_mid_off.max()) if len(per_mid_off) else 0.0
    curved_mids = np.nonzero(per_mid_off > 1e-3)[0]
    max_curved_mid_dist = 0.0
    if len(curved_mids):
        d_curved = _point_to_mesh_distance(twin_mesh_merged, pos_f64[n_lite + curved_mids])
        max_curved_mid_dist = float(d_curved.max())
        d_curved_chk = d_curved[~in_reg[n_lite + curved_mids]]
        max_curved_mid_chk = float(d_curved_chk.max()) if len(d_curved_chk) else 0.0
        if max_curved_mid_chk > 0.1:
            raise FEError(
                f"display mesh self-check failed for '{part}': mid-side vertex distance {max_curved_mid_chk:.4f} mm > 0.1 mm "
                f"from twin surface"
            )

    lite_ext = "u16" if n_lite <= 65535 else "u32"
    full_ext = "u16" if n_full <= 65535 else "u32"
    lite_dtype = "<u2" if lite_ext == "u16" else "<u4"
    full_dtype = "<u2" if full_ext == "u16" else "<u4"

    pos_bytes = pos_f32.tobytes()
    lite_tri_bytes = tri_lite_r.astype(lite_dtype).tobytes()
    full_tri_bytes = tri_full_r.astype(full_dtype).tobytes()
    key = hashlib.sha256(pos_bytes + full_tri_bytes).hexdigest()[:12]

    return dict(
        key=key,
        surf_nodes=surf_nodes,
        pos_f64=pos_f64,
        pos_bytes=pos_bytes,
        lite_tri_bytes=lite_tri_bytes,
        full_tri_bytes=full_tri_bytes,
        lite_ext=lite_ext,
        full_ext=full_ext,
        n_lite=n_lite,
        n_full=n_full,
        n_tri_lite=int(len(tri_lite_r)),
        n_tri_full=int(len(tri_full_r)),
        check=dict(
            open_edges_full=open_full,
            open_edges_lite=open_lite,
            signed_volume_mm3=round(signed_vol, 2),
            area_twin_mm2=round(area_twin, 2),
            area_full_mm2=round(area_full, 2),
            area_lite_mm2=round(area_lite, 2),
            area_diff_full_pct=round(area_diff_full_pct, 4),
            area_diff_lite_pct=round(area_diff_lite_pct, 4),
            max_corner_to_twin_mm=round(max_corner_dist, 6),
            max_midside_edge_offset_mm=round(max_mid_off, 6),
            max_curved_midside_to_twin_mm=round(max_curved_mid_dist, 6),
            max_edge_full_mm=round(max_edge_full, 3),
            median_edge_full_mm=round(med_edge_full, 3),
            max_edge_lite_mm=round(max_edge_lite, 3),
            median_edge_lite_mm=round(med_edge_lite, 3),
            **({"cad_mismatch_regions": reg_check} if reg_check else {}),
        ),
    )


_DOF_LETTER = {1: "x", 2: "y", 3: "z"}


def held_node_sets(result: dict, n_nodes: int | None = None) -> list[dict]:
    """The solve's own held node sets (GPU-3): the *NSET, NSET=FIX<i> blocks of the CalculiX deck it ran (the deck in
    the result's cache folder whose node count matches the fields), 0-based, with the dofs its *BOUNDARY lines hold
    and whether a cylindrical *TRANSFORM (a pin) applies. Labels come from the case's fix(label=) when the folder
    keeps case.json. [] when no deck is kept (the field then simply has no bc_regions)."""
    d = Path(str(result.get("dir") or ""))
    if not d.is_dir():
        return []
    decks = [d / f"{result.get('name')}.inp"] + sorted(d.glob("*.inp"))
    labels: dict[int, str] = {}
    cj = d / "case.json"
    if cj.is_file():
        try:
            for i, fx in enumerate(json.loads(cj.read_text(encoding="utf-8")).get("fix") or []):
                if isinstance(fx, dict) and fx.get("label"):
                    labels[i] = str(fx["label"])
        except (ValueError, OSError):
            pass
    seen = set()
    for inp in decks:
        if inp in seen or not inp.is_file():
            continue
        seen.add(inp)
        sets: dict[str, list[int]] = {}
        dofs: dict[str, set] = {}
        cyl: set = set()
        n_deck, cur = 0, None
        with open(inp, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if line.startswith("*"):
                    up = line.upper().replace(" ", "").strip()
                    cur = None
                    m = re.match(r"\*NSET,NSET=(FIX\d+)$", up)
                    if m:
                        cur = m.group(1)
                        sets[cur] = []
                    elif up.startswith("*BOUNDARY"):
                        cur = "*bnd"
                    elif up.startswith("*NODE,") and "NSET=NALL" in up:
                        cur = "*node"
                    else:
                        m = re.match(r"\*TRANSFORM,NSET=(FIX\d+),TYPE=C", up)
                        if m:
                            cyl.add(m.group(1))
                    continue
                if cur == "*node":
                    n_deck += 1
                elif cur == "*bnd":
                    tok = [s.strip().upper() for s in line.split(",")]
                    if len(tok) >= 3 and tok[0] in sets:
                        dofs.setdefault(tok[0], set()).update(range(int(tok[1]), int(tok[2]) + 1))
                elif cur is not None and cur in sets:
                    sets[cur].extend(int(s) - 1 for s in line.split(",") if s.strip())
        if n_nodes is not None and n_deck != n_nodes:
            continue
        out = []
        for nm, ids in sets.items():
            i = int(nm[3:])
            dl = "".join(_DOF_LETTER[k] for k in sorted(dofs.get(nm, set())) if k in _DOF_LETTER)
            out.append(dict(id=nm, index=i, label=labels.get(i), dofs=dl, cyl=nm in cyl,
                            nodes=np.unique(np.asarray(ids, dtype=np.int64))))
        return sorted(out, key=lambda s: s["index"])
    return []


def held_regions(result: dict, nodes: np.ndarray, tets_body: np.ndarray, X_q: np.ndarray, tol_mm: float,
                 surf_nodes: np.ndarray | None = None) -> tuple[list[dict], list[dict]]:
    """bc_regions (GPU-3): each held node set of the solve (held_node_sets) on the target body, resolved on the twin
    vertices X_q (frame B, as the field was mapped: mirrored nodes, sym_y-reflected queries) and, when given, on the
    display-mesh vertices (surf_nodes: FE node index of each display vertex). Held = a clamp (2 or 3 dofs, the rule
    the solve's governing peak uses for its clamp_skip) or a cylindrical pin; a one-dof plane (symmetry, slide) is not
    a held face. A twin vertex is held when it lies within tol_mm of a held boundary face of the FE mesh (exact point
    to triangle distance; a single-node hold: within tol_mm of that node). A display vertex is held when its FE node is
    in the set (exact). Returns (twin regions, display regions); regions with no vertex anywhere are left out."""
    from types import SimpleNamespace

    from scipy.spatial import cKDTree

    sets = held_node_sets(result, len(nodes))
    if not sets:
        return [], []
    used = np.unique(tets_body)
    tri_full, _ = fe_surface(tets_body, full=True)
    twin_out, dm_out = [], []
    for s in sets:
        if not (len(s["dofs"]) >= 2 or s["cyl"]):
            continue
        ids = np.intersect1d(s["nodes"], used)
        if len(ids) == 0:
            continue
        held = np.zeros(len(nodes), dtype=bool)
        held[ids] = True
        P = nodes[ids]
        tri = tri_full[held[tri_full].all(axis=1)]
        c = P.mean(axis=0)
        rad = max(float(np.linalg.norm(P - c, axis=1).max()), float(tol_mm))
        tree = cKDTree(P)
        if len(tri):
            T = nodes[tri]
            reach = float(np.linalg.norm(T - np.roll(T, 1, axis=1), axis=2).max()) + float(tol_mm)
        else:
            reach = float(tol_mm)
        cand = np.nonzero(np.isfinite(tree.query(X_q, distance_upper_bound=reach)[0]))[0]
        if len(cand) and len(tri):
            dd = _point_to_mesh_distance(SimpleNamespace(triangles=T, vertices=P), X_q[cand])
        elif len(cand):
            dd = tree.query(X_q[cand])[0]
        else:
            dd = np.zeros(0)
        tv = cand[dd <= tol_mm]
        where = s["label"] or (f"pin {s['id']}" if s["cyl"] and len(s["dofs"]) < 2 else f"held face {s['id']}")
        base = dict(kind="held", where=where, fix=s["id"], dofs=s["dofs"] + (" (cylindrical)" if s["cyl"] else ""),
                    at_B=[round(float(v), 3) for v in c], radius_mm=round(rad, 3), n_fe_nodes=int(len(ids)),
                    note="support of the FE model: the stress here is an artefact of the boundary condition (faded, not hidden)")
        dv = np.nonzero(held[surf_nodes])[0] if surf_nodes is not None else np.zeros(0, dtype=np.int64)
        if len(tv) == 0 and len(dv) == 0:
            continue
        twin_out.append(dict(base, vertices=[int(v) for v in tv]))
        if surf_nodes is not None:
            dm_out.append(dict(base, vertices=[int(v) for v in dv]))
    return twin_out, dm_out


def _dmesh_surf_nodes(tets_body: np.ndarray) -> np.ndarray:
    """FE node index of each display vertex, in build_display_surface's order (lite corners first, then mid-sides)."""
    _, used_full = fe_surface(tets_body, full=True)
    _, used_lite = fe_surface(tets_body, full=False)
    return np.concatenate([used_lite, np.setdiff1d(used_full, used_lite)]).astype(np.int64)


def _bc_tol(dist: np.ndarray) -> float:
    """Twin vertex to held face tolerance (mm): 0.1 mm, or twice the median twin-to-FE distance when the twin mesh
    sits further off the FE surface (a CAD mismatch)."""
    return max(0.1, 2.0 * float(np.median(dist))) if len(dist) else 0.1


def _nc_translated(nc, t_B, mirror_y: bool, mirror_z) -> list | None:
    """not_converged entries with at_B moved so that, once mirrored, they land translate_B further (FE-EXPORT)."""
    if nc is None or t_B is None or not np.any(t_B):
        return nc
    r = np.array([1.0, -1.0 if mirror_y else 1.0, -1.0 if mirror_z is not None else 1.0]) * np.asarray(t_B, float)
    return [dict(e, at_B=[float(e["at_B"][i]) + float(r[i]) for i in range(3)])
            if isinstance(e, dict) and e.get("at_B") is not None else e for e in nc]


def _rotation(rotate_B) -> tuple[np.ndarray, np.ndarray] | None:
    """(R, about) of a rotate_B {"R": 3x3, "about": [x, y, z]} (LIMB-TWIN 12-18: a part the CAD turned without
    changing its shape), or None. Placed point = R (p - about) + about + translate_B, after any mirror."""
    if not rotate_B:
        return None
    R = np.asarray(rotate_B["R"], dtype=float).reshape(3, 3)
    c = np.asarray(rotate_B["about"], dtype=float).reshape(3)
    if np.abs(R @ R.T - np.eye(3)).max() > 1e-5 or abs(np.linalg.det(R) - 1.0) > 1e-5:
        raise FEError(f"rotate_B R is not a proper rotation: {rotate_B['R']!r}")
    return R, c


def _place(P, rot, t_B) -> np.ndarray:
    """Rigid placement of (mirrored) FE points: rotation rot (from _rotation) then translate_B."""
    Q = np.array(P, dtype=float, copy=True)
    if rot is not None:
        R, c = rot
        Q = (Q - c) @ R.T + c
    if t_B is not None:
        Q = Q + np.asarray(t_B, dtype=float)
    return Q


def _unplace(P, rot, t_B) -> np.ndarray:
    Q = np.array(P, dtype=float, copy=True)
    if t_B is not None:
        Q = Q - np.asarray(t_B, dtype=float)
    if rot is not None:
        R, c = rot
        Q = (Q - c) @ R + c
    return Q


def _mirror_pt(p, mirror_y: bool, mirror_z, mirror_y0: float = 0.0) -> list[float]:
    return [float(p[0]), 2.0 * float(mirror_y0) - float(p[1]) if mirror_y else float(p[1]),
            2.0 * float(mirror_z) - float(p[2]) if mirror_z is not None else float(p[2])]


def _nc_placed(nc, rot, t_B, mirror_y: bool, mirror_z, mirror_y0: float = 0.0) -> list | None:
    """not_converged entries with at_B moved so that, once mirrored, they land where the rigid placement puts them."""
    if rot is None:
        return _nc_translated(nc, t_B, mirror_y, mirror_z)
    if nc is None:
        return nc
    out = []
    for e in nc:
        if isinstance(e, dict) and e.get("at_B") is not None:
            q = _place(np.asarray([_mirror_pt(e["at_B"], mirror_y, mirror_z, mirror_y0)]), rot, t_B)[0]
            e = dict(e, at_B=_mirror_pt(q, mirror_y, mirror_z, mirror_y0))
        out.append(e)
    return out


def target_rotation(entry: dict, part: str):
    """The rotate_B of one export target: the entry's own for its part (or twin_part), a mirror_parts item's for that."""
    if part in (entry.get("part"), entry.get("twin_part")):
        return entry.get("rotate_B")
    for mp in entry.get("mirror_parts", []):
        if isinstance(mp, dict) and mp.get("part") == part:
            return mp.get("rotate_B")
    return None


def _unmasked_fe_governing_peak(result: dict, f: dict, nodes: np.ndarray, tets: np.ndarray, vm: np.ndarray,
                                used: np.ndarray, nc_fe_mask: np.ndarray, mirror_y: bool,
                                mirror_z: float | None = None, mirror_y0: float = 0.0,
                                t_B: np.ndarray | None = None, rot=None) -> tuple[np.ndarray, float, float]:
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
        pts_unmirrored = _unplace(nodes[used], rot, t_B)
        if mirror_y:
            pts_unmirrored[:, 1] = 2.0 * float(mirror_y0) - pts_unmirrored[:, 1]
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


def _export_moving_field(
    norm_scaling: dict,
    *,
    dm: dict,
    dm_vm: np.ndarray,
    p_fe: np.ndarray,
    al: float,
    moving_root: Path,
    moving_cache: dict | None,
    part: str,
) -> dict:
    """Encode station tensors into shared two-level mv_<key>.* files and run both export self-checks."""
    from px2_twin.twin.fe_moving import (
        concat_paths,
        count_rows_prefix,
        decode,
        encode_two_level,
        live_u,
        moving_content_key,
        pack_content,
        fine_split_rows,
        vm6,
    )

    sc_name = norm_scaling.get("station_cache")
    if not sc_name:
        raise FEError(f"moving scaling for '{part}' requires 'station_cache'")
    ratio = int(norm_scaling.get("ratio", 8))
    w_chunk = int(norm_scaling.get("w_chunk", 32))
    max_live_force = float(norm_scaling["max_live_force_N"])
    eps = 0.005 * al / (1.5 * max_live_force)
    cache_key_mv = (str(sc_name), ratio, w_chunk, float(al), max_live_force)

    cached = moving_cache.get(cache_key_mv) if moving_cache is not None else None
    if cached is None:
        cdir = settings()["cache"] / str(sc_name)
        meta_p = cdir / "meta.json"
        npz_p = cdir / "stations.npz"
        if not meta_p.is_file() or not npz_p.is_file():
            raise FEError(f"moving station cache '{sc_name}' not found under {cdir}")
        st_meta = json.loads(meta_p.read_text(encoding="utf-8"))
        with np.load(npz_p) as z:
            surf_nodes_st = z["surf_nodes"].astype(np.int64)
            if not np.array_equal(surf_nodes_st, dm["surf_nodes"]):
                raise FEError(
                    f"moving station cache '{sc_name}' surf_nodes mismatch for '{part}' "
                    f"({len(surf_nodes_st)} vs {len(dm['surf_nodes'])})"
                )
            P_all = [z[f"path_{i}"].astype(np.float32, copy=False) for i in range(len(st_meta["paths"]))]
        S_all, starts = concat_paths(P_all, ratio)
        path_ranges = [(st, P.shape[2]) for st, P in zip(starts, P_all)]
        enc = encode_two_level(S_all, ratio, eps=eps, path_ranges=path_ranges, w_chunk=w_chunk, vm_check=True)
        del S_all

        max_comp_err = 0.0
        max_vm_err = 0.0
        for P, o in zip(P_all, starts):
            for j in range(P.shape[2]):
                s_dec = decode(enc, float(o + j))
                s_ref = P[:, :, j]
                max_comp_err = max(max_comp_err, float(np.abs(s_dec - s_ref).max()))
                max_vm_err = max(max_vm_err, float(np.abs(vm6(s_dec) - vm6(s_ref)).max()))
        if max_comp_err > 2.0 * eps or max_vm_err > 2.0 * eps:
            raise FEError(
                f"moving-load export self-check 1 failed for '{part}': decoded error "
                f"(comp {max_comp_err:.5f}, vm {max_vm_err:.5f} MPa/N) exceeds 2*eps ({2.0 * eps:.5f} MPa/N)"
            )
        del P_all

        n_rows_lite = count_rows_prefix(enc, dm["n_lite"])
        mv_key = moving_content_key(enc)
        mv_files = {
            "coarse": f"mv_{mv_key}.coarse.rgba16f",
            "fine": f"mv_{mv_key}.fine.rgba16f",
            "row": f"mv_{mv_key}.row.f32",
        }
        loads_out = [
            {
                "id": pd["id"],
                "force": dict(pd["force"]),
                "position": dict(pd["position"]) if pd.get("position") else None,
                "path": {
                    "station0": int(st),
                    "n": int(pd["n"]),
                    # FE-MOVE3: a bearing-direction path runs in degrees, a fixed load has no axis (step 0)
                    "p0_mm": float(pd.get("p0_mm", pd.get("p0_deg", 0.0))),
                    "step_mm": float(pd.get("step_mm", pd.get("step_deg", 0.0))),
                },
            }
            for pd, st in zip(st_meta["paths"], starts)
        ]
        axis_out = {
            "ratio": int(enc["meta"]["ratio"]),
            "n_fine": int(enc["meta"]["n_fine"]),
            "n_coarse": int(enc["meta"]["n_coarse"]),
            "window": int(enc["meta"]["window"]),
            "n_rows": int(enc["meta"]["n_rows"]),
            "n_rows_lite": int(n_rows_lite),
            "max_windows": int(enc["meta"].get("max_windows", 1)),
            "n_vertices": int(dm["n_full"]),
            "n_lite": int(dm["n_lite"]),
        }
        cached = dict(
            surf_nodes=surf_nodes_st,
            enc=enc,
            mv_key=mv_key,
            mv_files=mv_files,
            loads_out=loads_out,
            axis_out=axis_out,
            max_comp_err=max_comp_err,
            max_vm_err=max_vm_err,
        )
        if moving_cache is not None:
            moving_cache[cache_key_mv] = cached
    else:
        if not np.array_equal(cached["surf_nodes"], dm["surf_nodes"]):
            raise FEError(f"moving station cache '{sc_name}' surf_nodes mismatch for '{part}'")
        enc = cached["enc"]

    # Self-check 2: decoded field at the reference position and loads within 2% of existing governing peak
    by_id = {ld["id"]: ld for ld in cached["loads_out"]}
    ref_pins_q = []
    for rp in norm_scaling.get("ref_pins") or []:
        ld = by_id.get(rp["id"])
        if ld is None:
            raise FEError(f"moving-load ref_pin {rp['id']!r} not found in station paths")
        pt = ld["path"]
        q = float(pt["station0"]) + (float(rp["p_mm"]) - float(pt["p0_mm"])) / float(pt["step_mm"])
        ref_pins_q.append((q, float(rp["force_N"])))
    if not ref_pins_q:
        raise FEError(f"moving-load export self-check 2 for '{part}' requires 'ref_pins'")
    vm_ref_mv = live_u(enc, ref_pins_q, 1.0 / al) * al
    near_pk = np.linalg.norm(dm["pos_f64"] - p_fe, axis=1) < 3.0
    if not near_pk.any():
        raise FEError(f"moving-load export self-check 2 for '{part}': no surface vertex near governing peak {p_fe.tolist()}")
    pk_mv = float(vm_ref_mv[near_pk].max())
    pk_dm = float(dm_vm[near_pk].max())
    ref_diff_pct = 100.0 * (pk_mv / pk_dm - 1.0) if pk_dm > 0 else float("inf")
    if abs(ref_diff_pct) > 2.0:
        raise FEError(
            f"moving-load export self-check 2 failed for '{part}': reference governing peak "
            f"{pk_mv:.2f} MPa vs existing {pk_dm:.2f} MPa ({ref_diff_pct:+.2f}%, limit 2%)"
        )
    mv_key, mv_files = pack_content(enc, moving_root)
    if "fine2" in mv_files:
        # FE-MOVE2: the viewer reads the lite prefix from the first fine file only (HTTP Range)
        k_rows = fine_split_rows(int(enc["fine"].shape[0]), int(enc["fine"][:1].nbytes))
        if int(cached["axis_out"]["n_rows_lite"]) > k_rows:
            raise FEError(
                f"moving-load export for '{part}': lite prefix ({cached['axis_out']['n_rows_lite']} rows) "
                f"crosses the fine texture split ({k_rows} rows)"
            )
    if "coarse2" in mv_files:
        # LIMB-TWIN: the coarse texture split on a vertex boundary; the viewer's lite read is a Range of the first file
        k_v = fine_split_rows(int(enc["coarse"].shape[0]), int(enc["coarse"][:1].nbytes))
        if int(dm["n_lite"]) > k_v:
            raise FEError(
                f"moving-load export for '{part}': lite vertices ({dm['n_lite']}) cross the coarse texture split "
                f"({k_v} vertices)"
            )

    out = {
        "mode": "moving",
        "valid_u_max": float(norm_scaling.get("valid_u_max", 1.0)),
        "station_cache": str(sc_name),
        "max_live_force_N": max_live_force,
        "eps_MPa": round(eps, 8),
        "content_key": mv_key,
        "axis": cached["axis_out"],
        "files": mv_files,
        "loads": cached["loads_out"],
        "check": {
            "max_dec_err_comp_MPa_per_N": round(cached["max_comp_err"], 6),
            "max_dec_err_vm_MPa_per_N": round(cached["max_vm_err"], 6),
            "limit_2eps_MPa_per_N": round(2.0 * eps, 6),
            "ref_peak_mv_MPa": round(pk_mv, 3),
            "ref_peak_existing_MPa": round(pk_dm, 3),
            "ref_peak_diff_pct": round(ref_diff_pct, 4),
        },
    }
    if norm_scaling.get("ref_load_N") is not None:
        out["ref_load_N"] = float(norm_scaling["ref_load_N"])
    if norm_scaling.get("note"):
        out["note"] = norm_scaling["note"]
    return out


def map_to_twin(result, part: str, load_case: str, load: str, mesh_set: str | None = None, body: int = 0,
                allowable: float | None = None, source: str = "", out_dir: Path | None = None, quiet: bool = False,
                case_group: str | None = None, allowable_name: str | None = None, scaling: dict | None = None,
                not_converged: list[dict] | None = None, mirror_y: bool = False,
                mirror_z: float | None = None, sym_y: float | None = None,
                allow_cad_mismatch: bool = False, cad_mismatch_note: str | None = None,
                display_mesh: bool = True, peak_to_nearest_vertex: bool | str = False, mirror_y0: float = 0.0,
                moving_root: Path | None = None, moving_cache: dict | None = None,
                translate_B: list[float] | None = None, rotate_B: dict | None = None,
                cad_mismatch_regions: list[dict] | None = None) -> dict:
    """Map a solve's von Mises and u = vM / allowable onto the twin part's mesh vertices; write
    data/fe_fields/<part>/<load_case>.{vm,u}.f16 and .json (px2.fe_field v1.1). The FE geometry must be in frame B at
    the part's export pose (geometry {"part": ...} is). mirror_y mirrors FE coordinates across y = 0 for mirrored twin
    parts (across y = mirror_y0 when that is set: a right-side part that is the mirror of the left one about a plane
    just off y = 0); mirror_z mirrors across z = mirror_z (opposite-hand lower clamps); sym_y reflects twin query vertices with
    y < sym_y across y = sym_y when the FE solve is a symmetric half-model. translate_B [dx, dy, dz] (mm) shifts the
    (mirrored) FE nodes and peak onto this target, for a part the CAD moved without changing its shape (FE-EXPORT:
    CableKnob after CAD-A3, the cam group in px2_2026-12-07_final); not_converged at_B stay in the solve's frame and move
    with it. rotate_B {"R", "about"} turns the (mirrored) FE nodes about that point before translate_B, for a part the
    CAD turned without changing its shape (LIMB-TWIN 12-18: the cams and NutV2 in px2_2026-12-17); vM is invariant, so
    only positions move (no superposition or moving tensors with it). Returns the JSON dict plus the check."""
    if case_group is not None and case_group not in VALID_CASE_GROUPS:
        raise FEError(f"case_group must be one of {VALID_CASE_GROUPS}, got {case_group!r}")
    f = result.fields()
    nodes = np.array(f["nodes"], dtype=float, copy=True)
    t_B = np.zeros(3) if translate_B is None else np.asarray(translate_B, dtype=float).reshape(3)
    rot = _rotation(rotate_B)
    if mirror_y:
        nodes[:, 1] = 2.0 * float(mirror_y0) - nodes[:, 1]
    if mirror_z is not None:
        nodes[:, 2] = 2.0 * float(mirror_z) - nodes[:, 2]
    nodes = _place(nodes, rot, t_B)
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
    nc_input = _nc_placed(nc_input, rot, t_B, mirror_y, mirror_z, mirror_y0)
    nc_list, nc_vert_mask = mask_not_converged(X, nc_input, mirror_y=mirror_y, mirror_z=mirror_z, part=part,
                                                mirror_y0=mirror_y0, missing_ok=allow_cad_mismatch)
    valid_v = ~nc_vert_mask

    # Build matching not_converged mask on the FE body nodes so both FE peak and twin vertices exclude singular regions
    used = np.unique(tets)
    X_fe = nodes[used]
    nc_fe_mask = np.zeros(len(used), dtype=bool)
    p_fe = np.asarray(result["peak_at"], float).copy()
    if mirror_y:
        p_fe[1] = 2.0 * float(mirror_y0) - p_fe[1]
    if mirror_z is not None:
        p_fe[2] = 2.0 * float(mirror_z) - p_fe[2]
    p_fe = _place(p_fe[None, :], rot, t_B)[0]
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
            result, f, nodes, tets, vm, used, nc_fe_mask, mirror_y=mirror_y, mirror_z=mirror_z, mirror_y0=mirror_y0,
            t_B=t_B, rot=rot,
        )

    # check 1, the governing peak (outside any registered not_converged singular regions and away from held faces):
    # among the unmasked twin vertices within 3 mm of it, the highest one is the vertex nearest to the FE peak, to
    # within one element (or triangle surface point for coarse SW STL flat faces), and its value is within 5 % of the FE peak.
    # check 2: values at unmasked twin vertices coinciding with FE nodes (< 0.001 mm) equal the FE nodal values (5 %).
    dv = np.linalg.norm(X_q - p_fe, axis=1)
    dv_min = float(dv[valid_v].min())
    peak_projected = False
    lifted_from = None
    # check 2 compares the mapping itself: the interpolated values before the peak projection below (a projected vertex
    # is raised to the FE peak on purpose; in "fe_node" mode it is an FE node, so check 2 would compare the lift with
    # that node's own value; FE-MOVE2: +34.7 % at the groove edge). The lift is recorded in the check instead.
    vmv_mapped = vmv.copy()
    if peak_to_nearest_vertex:
        # opt-in (manifest "peak_to_nearest_vertex", FE-CAM): a converged R0.2 fillet peak between coarse twin vertices.
        # The nearest unmasked twin vertex is not an FE node and reads > 5 % low -> carry the FE peak onto that one vertex
        # (conservative: never lowers a value; recorded in check.peak_projected_to_vertex).
        i_near = int(np.argmin(np.where(valid_v, dv, np.inf)))
        d_fe_near = float(cKDTree(nodes[used]).query(X_q[i_near])[0])
        if dv_min <= 1.0 and d_fe_near >= 1e-3 and float(vmv[i_near]) < 0.95 * fe_peak_vm:
            vmv[i_near] = fe_peak_vm
            uv[i_near] = fe_peak_vm / al
            peak_projected = True
        elif (peak_to_nearest_vertex == "fe_node" and dv_min <= min(1.0, h_peak)
              and float(vmv[i_near]) < fe_peak_vm):
            # opt-in "fe_node" (FE-COCK): the FE peak lies inside the wall just below a face (bore wall, through-thickness
            # plateau), its nearest twin vertex is an FE node within one element and reads a little lower than a vertex
            # on the far face -> carry the FE peak onto that vertex and its seam duplicates (never lowers a value).
            dup = valid_v & (np.linalg.norm(X_q - X_q[i_near], axis=1) < 1e-6)
            lifted_from = float(vmv[i_near])
            vmv[dup] = fe_peak_vm
            uv[dup] = fe_peak_vm / al
            peak_projected = True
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
    hi = vmv_mapped > 0.2 * fe_peak_vm
    pick = near & hi & valid_v
    rel = np.abs(vmv_mapped[pick] - vm[fe_valid_nodes][i_nn[pick]]) / vm[fe_valid_nodes][i_nn[pick]] if pick.any() else np.array([np.nan])
    d = Path(out_dir) if out_dir else FIELDS / _safe(part)
    d.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"[^\w\-]+", "_", load_case).strip("_")
    (d / f"{name}.vm.f16").write_bytes(vmv.astype("<f2").tobytes())
    (d / f"{name}.u.f16").write_bytes(uv.astype("<f2").tobytes())

    # TWIN-MESH-1220 (TEMPORARY, owner CAD-RESYNC-1220 since FE-PLATES-1219, coordinator 12-20 option B; CAD-RESYNC-1220
    # removes it): a flagged field that declares where its part changed (cad_mismatch_regions, already placed for this
    # target) keeps its display mesh; the moving MidPlateV2 needs it
    want_dmesh = bool(display_mesh) and (sym_y is None) and (not allow_cad_mismatch or bool(cad_mismatch_regions))
    dm = None
    dm_json_file = None
    dm_vm_file = None
    dm_u_file = None
    surf_nodes = None
    if want_dmesh:
        m_merged = part_mesh(part, mesh_set, merged=True)
        dm = build_display_surface(nodes, tets, m_merged, part, apply_mirror_y=False,
                                   mismatch_regions=cad_mismatch_regions if allow_cad_mismatch else None)
        surf_nodes = dm["surf_nodes"]
        dm_key = dm["key"]
        dm_pos_file = f"dmesh_{dm_key}.pos.f32"
        dm_lite_file = f"dmesh_{dm_key}.lite.{dm['lite_ext']}"
        dm_full_file = f"dmesh_{dm_key}.full.{dm['full_ext']}"
        dm_json_file = f"dmesh_{dm_key}.json"
        dm_json_path = d / dm_json_file
        dm_existing_ok = False
        if dm_json_path.exists():
            try:
                dm_old = json.loads(dm_json_path.read_text(encoding="utf-8"))
                dm_existing_ok = (
                    dm_old.get("format") == "px2.fe_dmesh"
                    and dm_old.get("key") == dm_key
                    and dm_old.get("glb_sha256") == ms["glb_sha256"]
                    and (d / dm_pos_file).is_file()
                    and (d / dm_lite_file).is_file()
                    and (d / dm_full_file).is_file()
                )
            except (ValueError, OSError):
                dm_existing_ok = False
        if not dm_existing_ok:
            (d / dm_pos_file).write_bytes(dm["pos_bytes"])
            (d / dm_lite_file).write_bytes(dm["lite_tri_bytes"])
            (d / dm_full_file).write_bytes(dm["full_tri_bytes"])
            dm_meta = dict(
                format="px2.fe_dmesh",
                version="1.0",
                key=dm_key,
                part=part,
                mesh_set=ms["id"],
                glb_sha256=ms["glb_sha256"],
                mirror_y=bool(mirror_y),
                n_lite=dm["n_lite"],
                n_full=dm["n_full"],
                n_tri_lite=dm["n_tri_lite"],
                n_tri_full=dm["n_tri_full"],
                index_dtype_lite=dm["lite_ext"],
                index_dtype_full=dm["full_ext"],
                files={"pos": dm_pos_file, "lite": dm_lite_file, "full": dm_full_file},
                check=dm["check"],
            )
            dm_json_path.write_text(json.dumps(dm_meta, indent=1), encoding="utf-8", newline="\n")

        dm_vm = np.maximum(vm[surf_nodes], 0.0)
        dm_u = dm_vm / al
        dm_vm_file = f"{name}.dmesh.vm.f16"
        dm_u_file = f"{name}.dmesh.u.f16"
        (d / dm_vm_file).write_bytes(dm_vm.astype("<f2").tobytes())
        (d / dm_u_file).write_bytes(dm_u.astype("<f2").tobytes())

    norm_scaling = _normalise_scaling(result, scaling)
    if rot is not None and norm_scaling and norm_scaling.get("mode") in ("superposition", "moving"):
        raise FEError(f"rotate_B on '{part}': {norm_scaling.get('mode')} scaling carries stress tensors or station "
                      "fields that the rotation does not turn; re-solve the part in its new pose instead")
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
                    bnodes[:, 1] = 2.0 * float(mirror_y0) - bnodes[:, 1]
                if mirror_z is not None:
                    bnodes[:, 2] = 2.0 * float(mirror_z) - bnodes[:, 2]
                bnodes += t_B      # GPU-2: same shift as the main solve's nodes (translate_B)
                btets = fb["tets"][fb["body"] == int(b_copy.get("body", body))]
                bstress, _ = interpolate(bnodes, btets, fb["stress"].astype(float), X_q)
                # GPU-2: a mirror flips the shear terms with one mirrored index (TENSOR_ORDER xx yy zz xy yz zx):
                # y -> xy, yz; z -> yz, zx; a sym_y half model the same on its reflected vertices
                bstress = _mirror_tensor(bstress, mirror_y=bool(mirror_y), mirror_z=mirror_z is not None)
                if sym_y is not None:
                    bstress[ref_mask] = _mirror_tensor(bstress[ref_mask], mirror_y=True, mirror_z=False)
                tname = f"{name}_basis_{idx_b}.stress.f16"
                (d / tname).write_bytes(bstress.astype("<f2").tobytes())
                b_copy["tensor_f16"] = tname
                if want_dmesh and dm is not None and surf_nodes is not None:
                    if len(bnodes) == len(nodes) and np.allclose(bnodes[surf_nodes], dm["pos_f64"], atol=1e-4):
                        bstress_dm = fb["stress"][surf_nodes].astype(float).copy()
                    else:
                        bstress_dm, _ = interpolate(bnodes, btets, fb["stress"].astype(float), dm["pos_f64"])
                    bstress_dm = _mirror_tensor(bstress_dm, mirror_y=bool(mirror_y), mirror_z=mirror_z is not None)
                    dm_tname = f"{name}_basis_{idx_b}.dmesh.stress.f16"
                    (d / dm_tname).write_bytes(bstress_dm.astype("<f2").tobytes())
                    b_copy["dmesh_tensor_f16"] = dm_tname
            basis_out.append(b_copy)
        norm_scaling["basis"] = basis_out
        # GPU-2 export self-check: vM of the reference combination of the written tensors equals the written vm
        if all(b.get("tensor_f16") for b in basis_out):
            ref_w = [float(b.get("ref_weight", 1.0)) for b in basis_out]
            if want_dmesh and dm is not None and all(b.get("dmesh_tensor_f16") for b in basis_out):
                sup_check = superposition_selfcheck([d / b["dmesh_tensor_f16"] for b in basis_out], ref_w, d / dm_vm_file)
            else:
                # twin vertices: .vm is the nodal vm interpolated, the tensors are interpolated then combined, so the
                # like-for-like reference is vM of the main solve's tensors interpolated the same way
                main_s, _ = interpolate(nodes, tets, f["stress"].astype(float), X_q)
                main_s = _mirror_tensor(main_s, mirror_y=bool(mirror_y), mirror_z=mirror_z is not None)
                sup_check = superposition_selfcheck([d / b["tensor_f16"] for b in basis_out], ref_w, vm_of(main_s))
            norm_scaling["selfcheck"] = sup_check
    if norm_scaling and norm_scaling.get("mode") == "moving":
        if dm is None:
            raise FEError(f"moving scaling for '{part}' needs the display mesh (display_mesh true, no sym_y)")
        m_root = Path(moving_root) if moving_root is not None else (FIELDS if out_dir is None else d)
        norm_scaling = _export_moving_field(
            norm_scaling,
            dm=dm,
            dm_vm=dm_vm,
            p_fe=p_fe,
            al=float(al),
            moving_root=m_root,
            moving_cache=moving_cache,
            part=part,
        )
    # MAINRED-1219: "fe_node" fields with a display mesh. The viewer colours the display mesh (FE surface nodes; the
    # full level by default, fe_stress.js detailLevel), not the GLB vertices. When the FE peak node lies between GLB
    # vertices farther than the lift's distance rule allows (12-17 MidPlateV2: nearest GLB vertex 0.131 mm, element
    # 0.077 mm, so no lift and a 25 % low peak) but a display-mesh vertex sits within that same rule, check 1 is run
    # unchanged on the display-mesh vertices the twin shows: the highest unmasked one within 3 mm is the nearest one to
    # within one element, its value within 5 % of the FE peak. Only taken when the GLB check fails, so every passing
    # field is unchanged; the GLB numbers stay in the check (glb_*), and the lite level's local peak is reported.
    glb_check = None
    if (peak_to_nearest_vertex == "fe_node" and dm is not None and peak_sampling == "vertex"
            and not (peak_gap <= h_peak and abs(peak_rel) <= 0.05)):
        P_dm = np.asarray(dm["pos_f64"], float)
        dm_valid = np.ones(len(P_dm), bool)
        nc_at_b_dm = [{k: v for k, v in item.items() if k not in ("vertices", "mirror_vertices")}
                      for item in (nc_input or [])
                      if isinstance(item, dict) and item.get("at_B") is not None and item.get("radius_mm") is not None]
        if nc_at_b_dm:
            dm_valid = ~mask_not_converged(P_dm, nc_at_b_dm, mirror_y=mirror_y, mirror_z=mirror_z,
                                           mirror_y0=mirror_y0, missing_ok=True)[1]
        if dm_valid.any():
            dvd = np.linalg.norm(P_dm - p_fe, axis=1)
            dvd_min = float(dvd[dm_valid].min())
            local_dm = (dvd < 3.0) & dm_valid
            if dvd_min <= min(1.0, h_peak) and local_dm.any():
                jpk = int(np.argmax(np.where(local_dm, dm_vm, -1.0)))
                lite_loc = local_dm & (np.arange(len(P_dm)) < int(dm["n_lite"]))
                glb_check = dict(glb_nearest_vertex_to_fe_peak_mm=round(float(dv_min), 3),
                                 glb_peak_gap_mm=round(peak_gap, 3), glb_twin_vm_MPa=round(twin_vm, 2),
                                 glb_peak_value_diff_pct=round(100 * peak_rel, 2),
                                 glb_twin_at_B=[round(float(v), 3) for v in twin_at])
                if lite_loc.any():
                    jl = int(np.argmax(np.where(lite_loc, dm_vm, -1.0)))
                    glb_check["display_mesh_lite_peak_vm_MPa"] = round(float(dm_vm[jl]), 2)
                    glb_check["display_mesh_lite_peak_dist_mm"] = round(float(dvd[jl]), 3)
                dv_min = dvd_min
                twin_vm = float(dm_vm[jpk])
                twin_u = twin_vm / float(al)
                twin_at = P_dm[jpk]
                peak_gap = float(dvd[jpk] - dvd_min)
                peak_rel = float(twin_vm / fe_peak_vm - 1.0) if fe_peak_vm > 0.0 else 0.0
                peak_sampling = "display_mesh_vertex"
    check_dict = dict(
        nearest_vertex_to_fe_peak_mm=round(float(dv_min), 3), peak_gap_mm=round(peak_gap, 3),
        peak_surface_dist_mm=round(float(surf_dist), 4),
        element_size_at_peak_mm=round(h_peak, 3), peak_within_one_element=bool(peak_gap <= h_peak),
        peak_value_diff_pct=round(100 * peak_rel, 2), peak_value_within_5pct=bool(abs(peak_rel) <= 0.05), peak_projected_to_vertex=peak_projected,
        n_matching_points=int(pick.sum()), n_surface_points=int((dist < 0.05).sum()),
        max_rel_diff_pct=round(float(np.nanmax(rel) * 100), 2) if pick.any() else None,
        p95_rel_diff_pct=round(float(np.nanpercentile(rel, 95) * 100), 2) if pick.any() else None,
        median_vertex_to_fe_mm=round(float(np.median(dist)), 4), max_vertex_to_fe_mm=round(float(dist.max()), 3),
    )
    if peak_to_nearest_vertex == "fe_node":
        check_dict["peak_projection_mode"] = "fe_node"
        if glb_check is not None:
            check_dict["peak_check_mesh"] = "display_mesh"
            check_dict.update(glb_check)
        if lifted_from is not None:
            check_dict["peak_vertex_lifted_from_MPa"] = round(lifted_from, 2)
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

    dmesh_nc_list = []
    if want_dmesh and dm is not None:
        nc_at_b_input = [
            {k: v for k, v in item.items() if k not in ("vertices", "mirror_vertices")}
            for item in (nc_input or [])
            if isinstance(item, dict) and item.get("at_B") is not None and item.get("radius_mm") is not None
        ]
        dmesh_nc_list = _resolve_not_converged(dm["pos_f64"], nc_at_b_input, mirror_y=mirror_y, mirror_z=mirror_z, mirror_y0=mirror_y0) if nc_at_b_input else []

    files_dict = {"vm": f"{name}.vm.f16", "u": f"{name}.u.f16"}
    if want_dmesh and dm_vm_file and dm_u_file:
        files_dict["dmesh_vm"] = dm_vm_file
        files_dict["dmesh_u"] = dm_u_file

    meta = dict(
        format="px2.fe_field", version="1.1", part=part, mesh_set=ms["id"], glb_sha256=ms["glb_sha256"],
        n_vertices=int(len(X)), vertex_order="GLB primitive order (trimesh process=False), frame B",
        vertices_sha256=hashlib.sha256(np.round(X, 3).astype("<f4").tobytes()).hexdigest(),
        load_case=load_case, case_group=case_group, load_applied=load, allowable_MPa=float(al),
        allowable_name=allowable_name, units={"vm": "MPa", "u": "vm / allowable"},
        files=files_dict,
        dtype="float16 little-endian, one per vertex",
        scales_linearly=scales_lin,
        scaling_note=(norm_scaling.get("note") if norm_scaling and norm_scaling.get("note") else
                      ("linear elastic, no contact: every value scales with the load" if scales_lin else
                       "NOT linear (contact, plasticity or large displacement): valid at this load only")),
        scaling=norm_scaling,
        not_converged=nc_list,
        tensor_order=TENSOR_ORDER,
        tensor_units=TENSOR_UNITS,
        governing_peak=gov_peak,
        part_max=dict(vm_MPa=round(float(vmv[ig]), 2), at_B=[round(float(v), 3) for v in X[ig]],
                      note="highest vertex anywhere: may sit at a held hole or a load patch (model artefact)"),
        source_study=source, fe_case=result["name"], fe_key=result["key"],
        solver="CalculiX C3D10 via tools/fe", label="simulated",
        check=check_dict,
    )
    if mirror_y and float(mirror_y0) != 0.0:
        meta["mirror_y0"] = float(mirror_y0)   # FE mirrored across y = mirror_y0 (not y = 0)
    if translate_B is not None:
        meta["translate_B"] = [float(v) for v in t_B]   # FE nodes shifted by this vector (part moved, shape unchanged)
    if rot is not None:
        meta["rotate_B"] = dict(rotate_B)   # FE nodes turned about this point before translate_B (part turned, shape unchanged)
    if want_dmesh and dm_json_file:
        meta["display_mesh"] = dm_json_file
        meta["dmesh_not_converged"] = dmesh_nc_list
    # GPU-3: the solve's held faces on the twin (and display) vertices; additive, absent when the cache keeps no deck
    bc_twin, bc_dm = held_regions(result, nodes, tets, X_q, _bc_tol(dist),
                                  surf_nodes=surf_nodes if (want_dmesh and dm_json_file) else None)
    if bc_twin or bc_dm:
        meta["bc_regions"] = bc_twin
        if want_dmesh and dm_json_file:
            meta["dmesh_bc_regions"] = bc_dm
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
                mirror_z: float | None = None, mirror_y0: float = 0.0, translate_B=None, rotate_B=None) -> bool:
    t = [0.0, 0.0, 0.0] if translate_B is None else [float(v) for v in translate_B]
    rot = _rotation(rotate_B)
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
                round(float(eb[0]) + t[0], 3),
                round((2.0 * float(mirror_y0) - float(eb[1]) if mirror_y else float(eb[1])) + t[1], 3),
                round((2.0 * float(mirror_z) - float(eb[2]) if mirror_z is not None else float(eb[2])) + t[2], 3),
            ]
            if rot is not None:
                exp_at = [round(float(v), 3) for v in
                          _place(np.asarray([_mirror_pt(eb, mirror_y, mirror_z, mirror_y0)]), rot, t)[0]]
            if m_nc.get("at_B") != exp_at:
                return False
        if not mirrored and e_nc.get("vertices") is not None and e_nc.get("at_B") is None:
            if m_nc.get("vertices") != sorted({int(v) for v in e_nc["vertices"]}):
                return False
        if mirrored and e_nc.get("mirror_vertices") is not None:
            if m_nc.get("vertices") != sorted({int(v) for v in e_nc["mirror_vertices"]}):
                return False
    return True


def _moving_scaling_up_to_date(out_dir: Path, sc: dict | None, expected: dict, dm_meta: dict) -> bool:
    if not isinstance(sc, dict) or sc.get("mode") != "moving":
        return False
    if sc.get("station_cache") != expected.get("station_cache"):
        return False
    if float(sc.get("valid_u_max", 1.0)) != float(expected.get("valid_u_max", 1.0)):
        return False
    if sc.get("ref_load_N") != expected.get("ref_load_N"):
        return False
    if sc.get("max_live_force_N") != expected.get("max_live_force_N"):
        return False
    axis = sc.get("axis") or {}
    if (axis.get("n_vertices") != dm_meta.get("n_full")
            or axis.get("n_lite") != dm_meta.get("n_lite")
            or axis.get("ratio") != int(expected.get("ratio", 8))):
        return False
    files = sc.get("files") or {}
    n_v = int(axis.get("n_vertices") or 0)
    n_c = int(axis.get("n_coarse") or 0)
    n_r = int(axis.get("n_rows") or 0)
    win = int(axis.get("window") or 0)
    want_sizes = {
        "coarse": n_v * 2 * n_c * 8,
        "fine": n_r * 2 * win * 8,
        "row": n_v * 4,
    }
    def _size(fk: str) -> int | None:
        fn = files.get(fk)
        if not fn:
            return None
        p = out_dir / fn if (out_dir / fn).is_file() else (out_dir.parent / fn)
        return p.stat().st_size if p.is_file() else None

    for fk, exp_sz in want_sizes.items():
        sz = _size(fk)
        if sz is None:
            return False
        if fk == "fine" and "fine2" in files:
            # FE-MOVE2: a fine texture split in two (fe_moving.pack_content); the parts add up to the whole
            sz2 = _size("fine2")
            if sz2 is None or sz + sz2 != exp_sz:
                return False
            from px2_twin.twin.fe_moving import fine_split_rows
            if win and sz != fine_split_rows(n_r, 2 * win * 8) * 2 * win * 8:
                return False
        elif fk == "coarse" and "coarse2" in files:
            # LIMB-TWIN: the coarse texture split in two on a vertex boundary, like fine/fine2
            sz2 = _size("coarse2")
            if sz2 is None or sz + sz2 != exp_sz:
                return False
            from px2_twin.twin.fe_moving import fine_split_rows
            if n_c and sz != fine_split_rows(n_v, 2 * n_c * 8) * 2 * n_c * 8:
                return False
        elif sz != exp_sz:
            return False
    return True


def _is_up_to_date(out_dir: Path, name: str, part: str, ms: dict, entry: dict, expected_scaling: dict | None,
                   mirror_y: bool = False, mirror_z: float | None = None, mirror_y0: float = 0.0,
                   translate_B=None, rotate_B="entry") -> bool:
    if isinstance(rotate_B, str) and rotate_B == "entry":   # default: the target's own rotate_B in the manifest entry
        rotate_B = target_rotation(entry, part)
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
    if isinstance(expected_scaling, dict) and expected_scaling.get("mode") == "superposition":
        # TWIN-FE-TIME: the export adds the basis tensor files and the self-check to the scaling block; up to date when
        # the rest matches the manifest, every tensor file is there and the self-check passed
        got = meta.get("scaling") if isinstance(meta.get("scaling"), dict) else {}
        added = ("tensor_f16", "dmesh_tensor_f16")
        basis = got.get("basis") or []
        stripped = {**{k: v for k, v in got.items() if k != "selfcheck"},
                    "basis": [{k: v for k, v in b.items() if k not in added} for b in basis]}
        if stripped != expected_scaling or not (got.get("selfcheck") or {}).get("pass"):
            return False
        if not all(b.get("tensor_f16") and (out_dir / b["tensor_f16"]).is_file() for b in basis):
            return False
    elif expected_scaling is not None and not (isinstance(expected_scaling, dict) and expected_scaling.get("mode") == "moving"):
        if meta.get("scaling") != expected_scaling:
            return False
    if entry.get("peak_to_nearest_vertex") == "fe_node" and (meta.get("check") or {}).get("peak_projection_mode") != "fe_node":
        return False
    if not _nc_matches(meta.get("not_converged") or [], entry.get("not_converged") or [], mirror_y, mirror_z=mirror_z,
                       mirror_y0=mirror_y0, translate_B=translate_B, rotate_B=rotate_B):
        return False
    if (meta.get("rotate_B") or None) != (dict(rotate_B) if rotate_B else None):
        return False
    if mirror_y and float(meta.get("mirror_y0", 0.0)) != float(mirror_y0):
        return False
    if meta.get("translate_B") != ([float(v) for v in translate_B] if translate_B is not None else None):
        return False
    want_dmesh = (
        bool(entry.get("display_mesh", True))
        and (entry.get("sym_y") is None)
        and (not bool(entry.get("allow_cad_mismatch", False)) or bool(entry.get("cad_mismatch_regions")))
    )
    if not want_dmesh:
        if meta.get("display_mesh"):
            return False
        return True
    dm_rel = meta.get("display_mesh")
    files = meta.get("files") or {}
    if not dm_rel or not files.get("dmesh_vm") or not files.get("dmesh_u"):
        return False
    dm_path = out_dir / dm_rel
    if not (dm_path.is_file() and (out_dir / files["dmesh_vm"]).is_file() and (out_dir / files["dmesh_u"]).is_file()):
        return False
    try:
        dm_meta = json.loads(dm_path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return False
    dm_files = dm_meta.get("files") or {}
    if (dm_meta.get("format") != "px2.fe_dmesh"
            or dm_meta.get("glb_sha256") != ms["glb_sha256"]
            or not dm_files.get("pos") or not dm_files.get("lite") or not dm_files.get("full")):
        return False
    if not ((out_dir / dm_files["pos"]).is_file()
            and (out_dir / dm_files["lite"]).is_file()
            and (out_dir / dm_files["full"]).is_file()):
        return False
    nc_at_b_entry = [
        item for item in (entry.get("not_converged") or [])
        if isinstance(item, dict) and item.get("at_B") is not None and item.get("radius_mm") is not None
    ]
    if not _nc_matches(meta.get("dmesh_not_converged") or [], nc_at_b_entry, mirror_y, mirror_z=mirror_z,
                       mirror_y0=mirror_y0, translate_B=translate_B, rotate_B=rotate_B):
        return False
    if isinstance(expected_scaling, dict) and expected_scaling.get("mode") == "moving":
        if not _moving_scaling_up_to_date(out_dir, meta.get("scaling"), expected_scaling, dm_meta):
            return False
    return True


def export_all(manifest_path: Path | None = None, mesh_set: str | None = None, out_root: Path | None = None,
               force: bool = False, quiet: bool = False) -> dict:
    """Map every registered study in data/fe_fields/manifest.json from the FE cache onto the active twin mesh set.
    Incremental and idempotent: skips fields whose glb_sha256, FE cache key and v1.1 metadata already match."""
    from . import api
    entries = manifest_entries(manifest_path)
    ms = mesh_set_info(mesh_set)
    root = Path(out_root) if out_root else FIELDS
    loaded: dict[str, dict] = {}
    moving_cache: dict = {}
    exported, skipped = [], []
    for entry in entries:
        # "twin_part" (TWIN-MESH, 12-14): the twin node the field goes on when the CAD renumbered the occurrence after
        # the solve (a suppressed instance shifts the #n of the ones after it). "part" stays the solve's name, and so
        # does the output folder (the registry's identity); the field's meta "part" is the twin node.
        targets = [(entry.get("twin_part", entry["part"]), bool(entry.get("mirror_y", False)), entry.get("mirror_z"),
                    float(entry.get("mirror_y0", 0.0)), entry.get("translate_B"))]
        for mp_item in entry.get("mirror_parts", []):
            if isinstance(mp_item, str):
                targets.append((mp_item, True, None, 0.0, None))
            else:
                targets.append((mp_item["part"], bool(mp_item.get("mirror_y", False)), mp_item.get("mirror_z"),
                                float(mp_item.get("mirror_y0", 0.0)), mp_item.get("translate_B")))
        name = re.sub(r"[^\w\-]+", "_", entry["load_case"]).strip("_")
        for k_t, (part, mirror_y, mirror_z, mirror_y0, t_target) in enumerate(targets):
            out_dir = root / _safe(entry["part"] if k_t == 0 else part)
            # TEMPORARY (TWIN-MESH-1220, coordinator 12-20 06:55 option (b); owner FE-SEAR-1219 removes it with the
            # manifest key): "hold_mesh_set" keeps a field's existing export on the set it names, stale on the active
            # set, so the viewer shows the part uncoloured and listed stale instead of an old solve on a reshaped part.
            hold = entry.get("hold_mesh_set")
            if hold and not force and hold != ms["id"] and (out_dir / f"{name}.json").is_file():
                held = json.loads((out_dir / f"{name}.json").read_text(encoding="utf-8"))
                if held.get("mesh_set") == hold and held.get("fe_key") == entry.get("fe_key"):
                    skipped.append(f"{_safe(part)}/{name}")
                    if not quiet:
                        print(f"skip (held on {hold}): {_safe(part)}/{name} [{ms['id']}]")
                    continue
            # Only check expected_scaling directly when not nonlinear-overridden; if result cached in memory check with it
            if not force and _is_up_to_date(out_dir, name, part, ms, entry, entry.get("scaling"), mirror_y=mirror_y, mirror_z=mirror_z,
                                           mirror_y0=mirror_y0, translate_B=t_target):
                skipped.append(f"{_safe(part)}/{name}")
                if not quiet:
                    print(f"skip (up to date): {_safe(part)}/{name} [{ms['id']}]")
                continue
            if entry.get("beam_field"):  # FE-LIMB: a beam field from a committed result, no FE cache (tools/fe/beam.py)
                from .beam import map_beam_to_twin
                map_beam_to_twin(entry, part, ms, out_dir, name, mirror_y=mirror_y, mirror_z=mirror_z, quiet=quiet)
                exported.append(f"{_safe(part)}/{name}")
                continue
            key = entry["fe_key"]
            if key not in loaded:
                loaded[key] = api.load(key)
            r = loaded[key]
            norm_scaling = _normalise_scaling(r, entry.get("scaling"))
            if not force and _is_up_to_date(out_dir, name, part, ms, entry, norm_scaling, mirror_y=mirror_y, mirror_z=mirror_z,
                                           mirror_y0=mirror_y0, translate_B=t_target):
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
                mirror_y=mirror_y, mirror_z=mirror_z, sym_y=entry.get("sym_y"), mirror_y0=mirror_y0,
                allow_cad_mismatch=bool(entry.get("allow_cad_mismatch", False)),
                cad_mismatch_note=entry.get("cad_mismatch_note"),
                display_mesh=bool(entry.get("display_mesh", True)),
                peak_to_nearest_vertex=("fe_node" if entry.get("peak_to_nearest_vertex") == "fe_node"
                                        else bool(entry.get("peak_to_nearest_vertex", False))),
                moving_root=root, moving_cache=moving_cache, translate_B=t_target,
                rotate_B=target_rotation(entry, part),
                cad_mismatch_regions=mismatch_regions_placed(entry.get("cad_mismatch_regions"), mirror_y, mirror_z,
                                                             mirror_y0),
            )
            exported.append(f"{_safe(part)}/{name}")
    return {"mesh_set": ms["id"], "glb_sha256": ms["glb_sha256"], "exported": exported, "skipped": skipped,
            "total": len(exported) + len(skipped)}


def export_bc(manifest_path: Path | None = None, out_root: Path | None = None, quiet: bool = False) -> dict:
    """GPU-3: add bc_regions (and dmesh_bc_regions) to the field JSONs already exported, from each study's cached solve,
    without re-mapping anything: the .f16 files, the display mesh and every other key stay as they are. A field
    whose vertex count or display mesh no longer matches is left alone (listed in 'refused')."""
    from scipy.spatial import cKDTree

    from . import api
    root = Path(out_root) if out_root else FIELDS
    done, unchanged, refused = [], [], []
    loaded: dict[str, object] = {}
    for entry in manifest_entries(manifest_path):
        if entry.get("beam_field") or not entry.get("fe_key"):
            continue
        targets = [(entry["part"], bool(entry.get("mirror_y", False)), entry.get("mirror_z"), float(entry.get("mirror_y0", 0.0)),
                    entry.get("translate_B"))]
        for mp_item in entry.get("mirror_parts", []):
            if isinstance(mp_item, str):
                targets.append((mp_item, True, None, 0.0, None))
            else:
                targets.append((mp_item["part"], bool(mp_item.get("mirror_y", False)), mp_item.get("mirror_z"),
                                float(mp_item.get("mirror_y0", 0.0)), mp_item.get("translate_B")))
        name = re.sub(r"[^\w\-]+", "_", entry["load_case"]).strip("_")
        for part, mirror_y, mirror_z, mirror_y0, t_target in targets:
            jp = root / _safe(part) / f"{name}.json"
            tag = f"{_safe(part)}/{name}"
            if not jp.is_file():
                continue
            meta = json.loads(jp.read_text(encoding="utf-8"))
            key = entry["fe_key"]
            try:
                if key not in loaded:
                    loaded[key] = api.load(key)
            except FEError as e:
                refused.append(f"{tag}: {e}")
                continue
            r = loaded[key]
            f = r.fields()
            nodes = np.array(f["nodes"], dtype=float, copy=True)
            if mirror_y:
                nodes[:, 1] = 2.0 * float(mirror_y0) - nodes[:, 1]
            if mirror_z is not None:
                nodes[:, 2] = 2.0 * float(mirror_z) - nodes[:, 2]
            nodes = _place(nodes, _rotation(target_rotation(entry, part)), t_target)
            tets = f["tets"][f["body"] == int(entry.get("body", 0))]
            X = np.asarray(part_mesh(part, meta.get("mesh_set"), merged=False).vertices, float)
            if len(X) != int(meta.get("n_vertices") or -1):
                refused.append(f"{tag}: twin vertex count {len(X)} != field {meta.get('n_vertices')}")
                continue
            X_q = X.copy()
            if entry.get("sym_y") is not None:
                sy = float(entry["sym_y"])
                rm = X_q[:, 1] < sy
                X_q[rm, 1] = 2.0 * sy - X_q[rm, 1]
            surf = None
            if meta.get("display_mesh"):
                surf = _dmesh_surf_nodes(tets)
                dmj = jp.parent / meta["display_mesh"]
                n_full = json.loads(dmj.read_text(encoding="utf-8")).get("n_full") if dmj.is_file() else None
                if n_full != len(surf):
                    refused.append(f"{tag}: display mesh {n_full} vertices != FE surface {len(surf)}")
                    continue
            dist = cKDTree(nodes[np.unique(tets)]).query(X_q)[0]
            bc_twin, bc_dm = held_regions(r, nodes, tets, X_q, _bc_tol(dist), surf_nodes=surf)
            new = dict(meta)
            new.pop("bc_regions", None)
            new.pop("dmesh_bc_regions", None)
            if bc_twin or bc_dm:
                new["bc_regions"] = bc_twin
                if surf is not None:
                    new["dmesh_bc_regions"] = bc_dm
            if new == meta:
                unchanged.append(tag)
                continue
            jp.write_text(json.dumps(new, indent=1), encoding="utf-8", newline="\n")
            done.append(tag)
            if not quiet:
                print(f"bc_regions {tag}: " + "; ".join(f"{b['where']} {len(b['vertices'])} twin verts" for b in bc_twin)
                      + (f" | display {sum(len(b['vertices']) for b in bc_dm)} verts" if surf is not None else ""))
    return {"written": done, "unchanged": unchanged, "refused": refused}
