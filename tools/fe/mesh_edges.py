"""VIEW-MESH: each FE part's own solved mesh as outer element edges, for the twin's "FE mesh" overlay.

For every registered study target (data/fe_fields/manifest.json + manifest.d, the same targets as twin.export_all),
the solve's C3D10 body is read from the FE cache, its boundary faces found (a face owned by one tet), and the three
CORNER edges of each boundary face kept (mid-side nodes are not drawn as separate edges, as Ansys "Show Mesh").
The nodes get the transform the field mapping uses (twin.map_to_twin: mirror_y about mirror_y0, mirror_z, then
translate_B), so the edges sit in frame B at the part's export pose, the frame of the viewer's part geometry. A
symmetric half model (sym_y) is drawn whole: the half plus its reflection, without the faces on the symmetry plane.

Output (top level of data/fe_fields, so /api/fe_fields discovery and the default page load are unchanged):
  fe_mesh.json                     index: part -> load_case -> mesh id, per-mesh files and counts, per-part checks
  fmesh_<id>.pos.f32               used corner nodes, x y z float32 little-endian, frame B mm
  fmesh_<id>.edge.u16|u32          edge endpoint indices into pos, 2 per edge
A mesh shared by several cases (same solve, or identical node/edge arrays) is written once.

Checks (numbers, thresholds fixed before the first export; docs/handoffs/VIEW-MESH.md):
  position: distance from every exported edge midpoint to the twin part's GLB surface, p95 <= 0.25 mm and
            max <= 1.0 mm (FE-EXPORT accepted twin-vertex-to-FE distances up to 0.855 mm). Parts whose FE body is
            documented as differing from the twin part (FE-EXPORT coverage table) are reported, not hidden.
  count:    exported edges == (3 F + B) / 2 for the F drawn boundary faces and B border edges (B = 0 for a closed
            surface: each edge shared by exactly two faces), and == the unique edge count read back from the files.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np

from .twin import (FIELDS, _FACE, _place, _point_to_mesh_distance, _rotation, _safe, manifest_entries, mesh_set_info,
                   part_mesh, target_rotation)

INDEX = "fe_mesh.json"
P95_LIMIT_MM = 0.25
MAX_LIMIT_MM = 1.0
SYM_TOL_MM = 1e-4
CLIP_MM = 0.5
_FUSED_CLAMP = "FE body is LimbClamp fused with LimbClampSpacer (FE-BOW; FE-EXPORT coverage table): the spacer's faces are dropped"
_FUSED_RISER = ("FE body is the riser fused with its two retainers and two limb holders (FE-RISER assembly model): only the "
                "faces on the twin riser are kept (the retainers and holders draw their own solved meshes)")
# Parts whose solved body is a fused assembly larger than the twin part: only the boundary faces with all three
# corners within CLIP_MM of the twin part's surface are drawn ("where it applies"). Every other part is drawn whole,
# so the position check still sees any pose or transform error on it.
# LIMB-TWIN 12-18: the trigger's solved body is FE-TRIG's trigger before TRIG-STOCK cut the channel and keyhole
# (-2.2 % volume; its field stays that solve, re-placed by rotate_B, LIMB-TWIN decision 20): the uncut solid is larger
# than the 12-17 twin trigger, so only its faces on the twin trigger are drawn, as for the fused bodies.
_PRECUT_TRIGGER = ("FE body is FE-TRIG's trigger before TRIG-STOCK cut the channel and keyhole (LIMB-TWIN decision 20): "
                   "the faces off the 12-17 trigger are dropped")
CLIP_TO_TWIN = {
    "RiserLeft#1": _FUSED_RISER, "RiserRight#1": _FUSED_RISER,
    "LimbClamp#1": _FUSED_CLAMP, "MirrorLimbClamp#1": _FUSED_CLAMP,
    "LimbClamp_Lower#1": _FUSED_CLAMP, "MirrorLimbClamp1_Lower#1": _FUSED_CLAMP,
    "TriggerLeft#1": _PRECUT_TRIGGER, "TriggerRight#1": _PRECUT_TRIGGER,
}


def boundary_corner_faces(tets: np.ndarray) -> np.ndarray:
    """(F, 3) corner-node triangles of the boundary faces of one C3D10 body (a face owned by a single tet)."""
    f = tets[:, _FACE].reshape(-1, 6)[:, :3]
    key = np.sort(f, axis=1)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    return f[cnt[inv.ravel()] == 1]


def unique_edges(tri: np.ndarray) -> np.ndarray:
    e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    return np.unique(e, axis=0)


def border_edge_count(tri: np.ndarray) -> int:
    """Edges used by exactly one face (0 for a closed surface)."""
    e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    key = e[:, 0].astype(np.int64) * (int(e.max()) + 1) + e[:, 1]
    _, cnt = np.unique(key, return_counts=True)
    return int((cnt == 1).sum())


def nonmanifold_excess(tri: np.ndarray) -> int:
    """Sum of (k - 2) over the edges used by k > 2 faces. A half model mirrored about its symmetry plane is non-manifold
    where the solid touches the plane along a line only (LIMB-TWIN 12-18: one such edge on the 12-17 Tensioner's
    dry-fire mesh, used by 4 faces): each face-edge use beyond two is not a new edge, so the closed-surface count
    (3F + B)/2 is lowered by half this excess."""
    e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    key = e[:, 0].astype(np.int64) * (int(e.max()) + 1) + e[:, 1]
    _, cnt = np.unique(key, return_counts=True)
    return int(np.clip(cnt - 2, 0, None).sum())


def clip_to_twin(s: dict, twin_mesh) -> dict:
    """Keep the faces whose three corners lie within CLIP_MM of the twin part's surface; re-index."""
    d = _point_to_mesh_distance(twin_mesh, s["pos"].astype(float))
    keep = np.all(d[s["tri"]] <= CLIP_MM, axis=1)
    tri = s["tri"][keep]
    used, inv = np.unique(tri, return_inverse=True)
    tri_c = inv.reshape(tri.shape)
    return dict(pos=s["pos"][used], edges=unique_edges(tri_c), tri=tri_c, n_faces=len(tri_c),
                n_sym_faces=s["n_sym_faces"], n_faces_solved=int(len(s["tri"])))


def target_list(entry: dict) -> list[tuple]:
    """(part, mirror_y, mirror_z, mirror_y0, translate_B), exactly as twin.export_all builds them."""
    # "twin_part" (TWIN-MESH): the twin node a renumbered occurrence's field goes on, as in twin.export_all.
    out = [(entry.get("twin_part", entry["part"]), bool(entry.get("mirror_y", False)), entry.get("mirror_z"),
            float(entry.get("mirror_y0", 0.0)), entry.get("translate_B"))]
    for mp in entry.get("mirror_parts", []):
        if isinstance(mp, str):
            out.append((mp, True, None, 0.0, None))
        else:
            out.append((mp["part"], bool(mp.get("mirror_y", False)), mp.get("mirror_z"),
                        float(mp.get("mirror_y0", 0.0)), mp.get("translate_B")))
    return out


def surface_edges(nodes: np.ndarray, tets: np.ndarray, body_sel: np.ndarray, mirror_y: bool, mirror_z, mirror_y0: float,
                  translate_B, sym_y, rotate_B=None) -> dict:
    """The drawn surface of one target: positions (frame B), edges, face count."""
    nodes = np.array(nodes, dtype=float, copy=True)
    if mirror_y:
        nodes[:, 1] = 2.0 * float(mirror_y0) - nodes[:, 1]
    if mirror_z is not None:
        nodes[:, 2] = 2.0 * float(mirror_z) - nodes[:, 2]
    nodes = _place(nodes, _rotation(rotate_B), translate_B)   # rotate_B (LIMB-TWIN 12-18) then translate_B, as twin
    tri = boundary_corner_faces(tets[body_sel])
    n_sym_faces = 0
    if sym_y is not None:
        sy = float(sym_y)
        on_plane = np.all(np.abs(nodes[tri][:, :, 1] - sy) < SYM_TOL_MM, axis=1)
        n_sym_faces = int(on_plane.sum())
        tri = tri[~on_plane]
        n0 = len(nodes)
        refl = nodes.copy()
        refl[:, 1] = 2.0 * sy - refl[:, 1]
        # nodes on the plane are shared by both halves (one index), the others get a reflected copy
        on_n = np.abs(nodes[:, 1] - sy) < SYM_TOL_MM
        remap = np.where(on_n, np.arange(n0), n0 + np.arange(n0))
        nodes = np.vstack([nodes, refl])
        tri = np.vstack([tri, remap[tri][:, ::-1]])
    used, inv = np.unique(tri, return_inverse=True)
    tri_c = inv.reshape(tri.shape)
    pos = nodes[used].astype(np.float32)
    edges = unique_edges(tri_c)
    return dict(pos=pos, edges=edges, tri=tri_c, n_faces=len(tri_c), n_sym_faces=n_sym_faces)


def _write_mesh(root: Path, s: dict) -> dict:
    pos = np.ascontiguousarray(s["pos"], dtype="<f4")
    dt = "<u2" if len(pos) < 65536 else "<u4"
    ext = "u16" if dt == "<u2" else "u32"
    edg = np.ascontiguousarray(s["edges"], dtype=dt)
    mid = hashlib.sha256(pos.tobytes() + edg.tobytes()).hexdigest()[:12]
    pf, ef = f"fmesh_{mid}.pos.f32", f"fmesh_{mid}.edge.{ext}"
    for name, arr in ((pf, pos), (ef, edg)):
        p = root / name
        b = arr.tobytes()
        if not p.exists() or p.read_bytes() != b:
            p.write_bytes(b)
    return dict(id=mid, pos=pf, edge=ef, edge_dtype=ext, n_nodes=int(len(pos)), n_edges=int(len(edg)),
                n_faces=int(s["n_faces"]), bytes=int(pos.nbytes + edg.nbytes))


def read_back_edges(root: Path, m: dict) -> tuple[np.ndarray, np.ndarray]:
    pos = np.fromfile(root / m["pos"], dtype="<f4").reshape(-1, 3)
    edg = np.fromfile(root / m["edge"], dtype="<u2" if m["edge_dtype"] == "u16" else "<u4").reshape(-1, 2)
    return pos, edg


def export_mesh_edges(manifest_path: Path | None = None, mesh_set: str | None = None, out_root: Path | None = None,
                      check: bool = True, quiet: bool = False) -> dict:
    """Write every target's surface-edge mesh and the index; returns the index dict."""
    from . import api
    root = Path(out_root) if out_root else FIELDS
    ms = mesh_set_info(mesh_set)
    entries = manifest_entries(manifest_path)
    meshes: dict[str, dict] = {}
    parts: dict[str, dict] = {}
    skipped: dict[str, str] = {}
    per_target: dict[tuple, str] = {}
    loaded: dict[str, dict] = {}
    for entry in entries:
        name = re.sub(r"[^\w\-]+", "_", entry["load_case"]).strip("_")
        for part, my, mz, my0, tB in target_list(entry):
            if entry.get("beam_field"):
                skipped[part] = "beam field (FE-LIMB): no solved 3D mesh exists"
                continue
            key = entry["fe_key"]
            body = int(entry.get("body", 0))
            rB = target_rotation(entry, part)
            tk = (key, body, my, mz, my0, None if tB is None else tuple(tB), entry.get("sym_y"),
                  part if part in CLIP_TO_TWIN else None, None if not rB else json.dumps(rB, sort_keys=True))
            if tk not in per_target:
                if key not in loaded:
                    loaded.clear()  # one solve's arrays in memory at a time
                    f = api.load(key).fields()
                    loaded[key] = dict(nodes=f["nodes"], tets=f["tets"], body=f["body"])
                L = loaded[key]
                s = surface_edges(L["nodes"], L["tets"], L["body"] == body, my, mz, my0, tB, entry.get("sym_y"), rB)
                if part in CLIP_TO_TWIN:
                    s = clip_to_twin(s, part_mesh(part, ms["id"], merged=False))
                m = _write_mesh(root, s)
                nb = border_edge_count(s["tri"])
                m["n_border_edges"] = nb
                nx = nonmanifold_excess(s["tri"])
                m["n_nonmanifold_excess"] = nx
                m["edges_expected"] = (3 * s["n_faces"] + nb - nx) // 2
                if part in CLIP_TO_TWIN:
                    m["clipped_to_twin"] = dict(within_mm=CLIP_MM, faces_kept=int(s["n_faces"]),
                                                faces_solved=s["n_faces_solved"], why=CLIP_TO_TWIN[part])
                if m["id"] not in meshes:
                    m.update(fe_key=key, body=body, mirror_y=my, mirror_y0=my0, mirror_z=mz, translate_B=tB,
                             **({"rotate_B": rB} if rB else {}),
                             sym_y=entry.get("sym_y"), n_sym_plane_faces_dropped=s["n_sym_faces"],
                             source=entry.get("source", ""))
                    meshes[m["id"]] = m
                per_target[tk] = m["id"]
                if not quiet:
                    print(f"{part:34s} {name:40s} mesh {m['id']} nodes {m['n_nodes']:7d} edges {m['n_edges']:7d}")
            parts.setdefault(part, {})[entry["load_case"]] = per_target[tk]
            parts[part].setdefault("_dir", _safe(part))
    loaded.clear()
    checks = {}
    if check:
        for part, cases in parts.items():
            ids = sorted({v for k, v in cases.items() if not k.startswith("_")})
            tw = part_mesh(part, ms["id"], merged=False)
            res = []
            for mid in ids:
                m = meshes[mid]
                pos, edg = read_back_edges(root, m)
                mids = 0.5 * (pos[edg[:, 0]].astype(float) + pos[edg[:, 1]].astype(float))
                d = _point_to_mesh_distance(tw, mids)
                n_read = int(len(np.unique(np.sort(edg, axis=1), axis=0)))
                res.append(dict(mesh=mid, n_edges=m["n_edges"], n_edges_read_back_unique=n_read,
                                edges_expected=m["edges_expected"], n_border_edges=m["n_border_edges"],
                                clipped=bool(m.get("clipped_to_twin")),
                                count_ok=bool(n_read == m["n_edges"] == m["edges_expected"]),
                                mid_dist_p50_mm=round(float(np.percentile(d, 50)), 4),
                                mid_dist_p95_mm=round(float(np.percentile(d, 95)), 4),
                                mid_dist_max_mm=round(float(d.max()), 4),
                                position_ok=bool(np.percentile(d, 95) <= P95_LIMIT_MM and d.max() <= MAX_LIMIT_MM)))
                if not quiet:
                    r = res[-1]
                    print(f"check {part:34s} {mid} p95 {r['mid_dist_p95_mm']:.4f} max {r['mid_dist_max_mm']:.4f} mm "
                          f"edges {r['n_edges']} (expected {r['edges_expected']}, border {r['n_border_edges']}) "
                          f"{'PASS' if r['position_ok'] and r['count_ok'] else 'FAIL'}")
            checks[part] = res
    total = sum(m["bytes"] for m in meshes.values())
    idx = {
        "format": "px2.fe_mesh_edges",
        "version": "1.0",
        "mesh_set": ms["id"],
        "glb_sha256": ms["glb_sha256"],
        "frame": "B, mm, the part's export pose (same as the part geometry and the FE fields)",
        "edges": "outer C3D10 boundary faces, corner edges only, each edge once",
        "label": "simulated (the solved CalculiX meshes, fe_cache); distances measured",
        "limits": {"mid_dist_p95_mm": P95_LIMIT_MM, "mid_dist_max_mm": MAX_LIMIT_MM},
        "total_bytes": int(total),
        "meshes": {k: meshes[k] for k in sorted(meshes)},
        "parts": {p: {k: v for k, v in sorted(c.items()) if not k.startswith("_")} for p, c in sorted(parts.items())},
        "no_mesh": dict(sorted(skipped.items())),
        "checks": {p: checks[p] for p in sorted(checks)},
    }
    (root / INDEX).write_text(json.dumps(idx, indent=1) + "\n", encoding="utf-8", newline="\n")
    # files of an earlier export that no mesh references any more: single top-level files this tool writes, by exact
    # name pattern; never a folder, never anything else
    keep = {m[k] for m in meshes.values() for k in ("pos", "edge")}
    for p in sorted(root.glob("fmesh_*")):
        if p.is_file() and p.parent == root and p.name not in keep and \
                re.fullmatch(r"fmesh_[0-9a-f]{12}\.(pos\.f32|edge\.u16|edge\.u32)", p.name):
            p.unlink()
    return idx


if __name__ == "__main__":
    import sys
    r = export_mesh_edges(quiet="-q" in sys.argv)
    print(f"{len(r['meshes'])} meshes, {len(r['parts'])} parts, {r['total_bytes'] / 1e6:.2f} MB")
