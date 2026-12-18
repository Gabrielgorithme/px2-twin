"""Beam strain fields onto twin parts (FE-LIMB): `px2.fe_field` v1.1 from a committed beam result, no solve.

A manifest entry with a `beam_field` key is exported by `export_all` through `map_beam_to_twin` instead of the FE
cache: {"beam_field": {"results": "<repo path to a json>", "state": "<key under 'states'>"}, "fe_key": <content
hash of that state, `beam_key`>, ...the usual entry keys}. The json holds, per state, `field` = {s, kappa_per_mm,
eps_m_pct, E_MPa, c_mm} along the beam (s from the root clamp, curvature and membrane strain per limb) and, at the
top level, `twin_pose_centreline.xy`: the beam centreline in the twin's export pose (frame B, plan view x, y).

Each twin vertex is placed on the beam by its arc length s along that centreline and its signed offset eta along
the left normal; its fibre strain is eps = -kappa(s) eta + eps_m(s) (%), and the field value is the fibre stress
|eps| E / 100 (MPa, `vm` slot: uniaxial fibre stress, the beam's only stress). Vertices outside the beam's free
length (s < s[0]: root clamp, s[0] = 0 for a rigid clamp; s > L: tip grip) are listed in `not_converged` and masked.
A field may start before s 0 (LIMB-TWIN: the crown + TPU root modelled from the butt); s stays measured from the
first `twin_pose_centreline.xy` point (the clamp station), the root part of the limb lying on its straight extension. mirror_y parts are placed with
y -> -y; the field does not depend on z (mirror_z is recorded, not needed).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from .case import FEError

REPO = Path(__file__).resolve().parents[2]
# TWIN-FE-TIME: rings within this of s 0 or s L are in the free span (pose noise 0.03 mm; twin ring spacing 7-38 mm)
BOUNDARY_TOL_MM = 0.5


def beam_key(state: dict, centreline: list) -> str:
    """16-hex content hash of a beam state's field and the pose centreline (the `fe_key` of a beam entry)."""
    blob = json.dumps([state["field"], centreline], sort_keys=True).encode()
    return hashlib.sha256(blob).hexdigest()[:16]


def place_on_centreline(xy: np.ndarray, centreline: np.ndarray, ext_mm: float = 150.0) -> tuple[np.ndarray, np.ndarray]:
    """Arc length s (from the first centreline point; < 0 before it, > length after it on straight extensions)
    and signed offset eta along the left normal of every point (N, 2)."""
    c = np.asarray(centreline, float)
    t0 = (c[1] - c[0]) / np.linalg.norm(c[1] - c[0])
    t1 = (c[-1] - c[-2]) / np.linalg.norm(c[-1] - c[-2])
    pts = np.vstack([c[0] - ext_mm * t0, c, c[-1] + ext_mm * t1])
    seg = np.diff(pts, axis=0)
    seg_len = np.linalg.norm(seg, axis=1)
    s_start = np.concatenate([[0.0], np.cumsum(seg_len)[:-1]]) - ext_mm
    best = np.full(len(xy), np.inf)
    s_out = np.zeros(len(xy))
    eta_out = np.zeros(len(xy))
    for a, d, L, s0 in zip(pts[:-1], seg, seg_len, s_start):
        u = d / L
        w = xy - a
        tt = np.clip(w @ u, 0.0, L)
        q = a + tt[:, None] * u
        dist = np.linalg.norm(xy - q, axis=1)
        better = dist < best - 1e-12
        best[better] = dist[better]
        s_out[better] = s0 + tt[better]
        eta_out[better] = (w[better] @ np.array([-u[1], u[0]]))
    return s_out, eta_out


def recentre_on_part(xy: np.ndarray, cl, c_sec: float, s_v: np.ndarray | None = None,
                     eta_v: np.ndarray | None = None, s0: float = 0.0) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The beam centreline shifted along its normal onto the twin part's own mid-surface (see map_beam_to_twin).

    s0: arc length of the centreline's first point (s_v given and returned in that frame, s from the clamp point).
    Returns (shifted centreline, s, eta of every point on it, total shift per centreline point in mm). Used by
    map_beam_to_twin (the export pose is close to, not exactly, the beam's shape)."""
    cl_a = np.asarray(cl, float)
    if s_v is None or eta_v is None:
        s_v, eta_v = place_on_centreline(xy, cl_a)
        s_v = s_v + s0
    total = np.zeros(len(cl_a))
    for _it in range(6):
        s_cl, _ = place_on_centreline(cl_a, cl_a)
        s_cl = s_cl + s0
        stations = np.unique(np.round(s_v[(s_v > -60) & (s_v < 240)], 0))
        ds, dd = [], []
        for s_st in stations:
            m = np.abs(s_v - s_st) < 1.0
            if m.sum() >= 4 and abs((eta_v[m].max() - eta_v[m].min()) - 2.0 * c_sec) <= 0.5:
                ds.append(s_st)
                dd.append(0.5 * (eta_v[m].max() + eta_v[m].min()))
        if len(ds) < 3:
            break
        tang = np.gradient(cl_a, axis=0)
        tang /= np.linalg.norm(tang, axis=1)[:, None]
        nrm = np.column_stack([-tang[:, 1], tang[:, 0]])
        shift = np.interp(s_cl, ds, dd)
        total += shift
        cl_a = cl_a + shift[:, None] * nrm
        s_v, eta_v = place_on_centreline(xy, cl_a)
        s_v = s_v + s0
        if np.abs(shift).max() < 0.005:
            break
    return cl_a, s_v, eta_v, total


def map_beam_to_twin(entry: dict, part: str, ms: dict, out_dir: Path, name: str, mirror_y: bool = False,
                     mirror_z: float | None = None, quiet: bool = False) -> dict:
    from .twin import part_mesh

    bf = entry["beam_field"]
    res = json.loads((REPO / bf["results"]).read_text(encoding="utf-8"))
    st = res["states"][bf["state"]]
    cl = res["twin_pose_centreline"]["xy"]
    key = beam_key(st, cl)
    if key != entry["fe_key"]:
        raise FEError(f"beam field {bf['results']}:{bf['state']} has key {key}, the manifest says {entry['fe_key']}: "
                      "re-register the study (the committed beam result changed)")
    fld = st["field"]
    s_b = np.asarray(fld["s"], float)
    kap = np.asarray(fld["kappa_per_mm"], float)
    epm = np.asarray(fld["eps_m_pct"], float)
    e_mpa, c_mm = float(fld["E_MPa"]), float(fld["c_mm"])
    L = float(s_b[-1])
    s0 = float(s_b[0])  # 0 for a rigid-clamp field; LIMB-TWIN's crown + TPU field starts at the butt (s -58)
    X = np.asarray(part_mesh(part, ms["id"], merged=False).vertices, float)
    xy = X[:, :2].copy()
    if mirror_y:
        xy[:, 1] *= -1.0
    s0_cl = float(res["twin_pose_centreline"].get("s0_mm", 0.0))  # LIMB-TWIN: the line starts at the butt
    s_v, eta_v = place_on_centreline(xy, np.asarray(cl, float))
    s_v = s_v + s0_cl
    # re-centre on the twin part's own mid-surface: the export pose is close to, not exactly, the beam's shape
    # (0.1-0.2 mm); per station the mid-point of the outermost vertices on either face shifts the centreline along n
    # TWIN-MESH (12-14 CAD): a station counts when both faces are there (span within 0.5 mm of the section 2c), whatever
    # side of the beam line it sits on: CAD-TOUCH moved the drawn limb up to 3.39 mm off the beam line (more than c), so
    # the old test (vertices on both sides of the line) dropped those stations. Iterated until the shift settles.
    c_sec = float(st["field"]["c_mm"])
    _cl_a, s_v, eta_v, total = recentre_on_part(xy, cl, c_sec, s_v, eta_v, s0=s0_cl)
    pose_offset_max = float(np.abs(total).max())
    s_c = np.clip(s_v, s0, L)
    eps = -np.interp(s_c, s_b, kap) * eta_v * 100.0 + np.interp(s_c, s_b, epm)  # %
    vm = np.abs(eps) / 100.0 * e_mpa
    al = float(entry["allowable_MPa"])
    u = vm / al
    # TWIN-MESH merge: main's BOUNDARY_TOL_MM (0.5 mm, TWIN-FE-TIME) is kept; it covers TWIN-MESH's own rule (the mesh
    # set's tol_linear_mm, 0.05 mm: CAD-TOUCH's 12-14 clamp-edge row sits at s -0.004..-0.039 mm, inside both).
    # TWIN-FE-TIME: a vertex ring standing on an end of the free length (s 0 or L within BOUNDARY_TOL_MM) is in the free
    # span: its value is the beam's own end value (s clipped to [0, L]), valid. Without the tolerance the ring at
    # s = L +/- 0.03 mm fell on either side by pose noise (left limbs unmasked, mirrored right limbs masked), and the
    # 38 mm triangle span to the next ring drew grey on the right limbs only (Gabriel 12-13: "a grey zone").
    root = s_v < s0 - BOUNDARY_TOL_MM
    tip = s_v > L + BOUNDARY_TOL_MM
    masked = root | tip
    valid = ~masked
    # beam peak (exact, from the beam's own stations: top and bottom fibres)
    top = (-kap * c_mm * 100.0 + epm)
    bot = (kap * c_mm * 100.0 + epm)
    mag = np.maximum(np.abs(top), np.abs(bot))
    k = int(np.argmax(mag))
    peak_eps = float(mag[k])
    iv = int(np.argmax(np.where(valid, vm, -1.0)))
    ig = int(np.argmax(vm))
    nc = []
    regions = {"root": root, "tip": tip}
    for item in entry.get("not_converged") or []:  # each names its beam_region: root (s < 0) or tip (s > L)
        m = regions.get(item.get("beam_region"))
        if m is None:
            raise FEError(f"beam field not_converged item needs beam_region 'root' or 'tip': {item.get('where')}")
        nc.append(dict(where=item["where"], beam_region=item["beam_region"],
                       vertices=sorted(int(i) for i in np.nonzero(m)[0]),
                       values_MPa=[round(float(vm[m].min()), 2), round(float(vm[m].max()), 2)] if m.any() else [],
                       note=item.get("note", "")))
    if masked.any() and len(nc) < sum(1 for m in regions.values() if m.any()):
        raise FEError("beam field: vertices outside the free length must be listed (root and tip not_converged items)")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{name}.vm.f16").write_bytes(vm.astype("<f2").tobytes())
    (out_dir / f"{name}.u.f16").write_bytes(u.astype("<f2").tobytes())
    # twin peak vs the beam's: gap along the limb against the twin's station spacing there (the faceted mesh)
    st_s = np.unique(np.round(s_v[valid], 1))
    near = st_s[np.argsort(np.abs(st_s - s_b[k]))[:3]]
    h_tw = float(np.max(np.abs(np.diff(np.sort(near))))) if len(near) > 1 else L
    peak_gap = float(abs(s_v[iv] - s_b[k]))
    peak_rel = float(vm[iv] / (peak_eps / 100.0 * e_mpa) - 1.0)
    in_band = valid & (np.abs(eta_v) <= c_mm + 0.5)
    # matching points: unmasked vertices on the top / bottom faces; their value against the beam's own outer fibre
    # at the same s (what is left of the pose mismatch after re-centring)
    face = valid & (np.abs(np.abs(eta_v) - c_mm) < 0.05)
    s_f = np.clip(s_v[face], s0, L)
    sig_f = np.where(eta_v[face] > 0, np.interp(s_f, s_b, top), np.interp(s_f, s_b, bot))
    ref = np.abs(sig_f)
    okr = ref > 0.05 * peak_eps
    rel = np.abs(np.abs(eps[face]) - ref)[okr] / ref[okr]
    meta = dict(
        format="px2.fe_field", version="1.1", part=part, mesh_set=ms["id"], glb_sha256=ms["glb_sha256"],
        n_vertices=int(len(X)), vertex_order="GLB primitive order (trimesh process=False), frame B",
        vertices_sha256=hashlib.sha256(np.round(X, 3).astype("<f4").tobytes()).hexdigest(),
        load_case=entry["load_case"], case_group=entry.get("case_group"), load_applied=entry["load"],
        allowable_MPa=al, allowable_name=entry.get("allowable_name"),
        units={"vm": "MPa (fibre stress |eps| E, the beam's uniaxial stress)", "u": "vm / allowable = strain / life strain"},
        strain_pct_per_MPa=100.0 / e_mpa,
        field_kind="beam",
        files={"vm": f"{name}.vm.f16", "u": f"{name}.u.f16"},
        dtype="float16 little-endian, one per vertex",
        scales_linearly=False,
        scaling_note=(entry.get("scaling") or {}).get("note", "large-deflection elastica: valid at this state only"),
        scaling=entry.get("scaling"),
        not_converged=nc,
        governing_peak=dict(
            fe_vm_MPa=round(peak_eps / 100.0 * e_mpa, 2), strain_pct=round(peak_eps, 4),
            fe_at_s_mm=round(float(s_b[k]), 2), twin_vm_MPa=round(float(vm[iv]), 2), twin_u=round(float(u[iv]), 4),
            twin_at_B=[round(float(v), 3) for v in X[iv]], twin_at_s_mm=round(float(s_v[iv]), 2),
            sampling="beam station (exact); twin = highest unmasked vertex (twin mesh is faceted every ~12 mm)",
            note="the beam's peak surface strain x E; colour scales should use it"),
        part_max=dict(vm_MPa=round(float(vm[ig]), 2), at_B=[round(float(v), 3) for v in X[ig]],
                      note="highest vertex anywhere, masked root/tip vertices included"),
        source_study=entry.get("source", ""), fe_case=f"beam:{bf['results']}:{bf['state']}", fe_key=key,
        solver="draw_force elastica (beam), checked against CalculiX NLGEOM (docs/handoffs/FE-LIMB.md)",
        label="simulated",
        check=dict(
            n_masked_vertices=int(masked.sum()),
            eta_abs_max_unmasked_mm=round(float(np.abs(eta_v[valid]).max()), 3) if valid.any() else None,
            n_unmasked_outside_section=int((valid & ~in_band).sum()),
            s_range_mm=[round(float(s_v.min()), 2), round(float(s_v.max()), 2)],
            free_length_mm=round(L, 3), mirror_y=bool(mirror_y),
            mirror_z=mirror_z,
            peak_gap_mm=round(peak_gap, 3), element_size_at_peak_mm=round(h_tw, 3),
            peak_within_one_element=bool(peak_gap <= h_tw),
            peak_value_diff_pct=round(100.0 * peak_rel, 2), peak_value_within_5pct=bool(abs(peak_rel) <= 0.05),
            n_matching_points=int(okr.sum()), max_rel_diff_pct=round(float(rel.max() * 100.0), 2) if okr.any() else None,
            p95_rel_diff_pct=round(float(np.percentile(rel, 95) * 100.0), 2) if okr.any() else None,
            matching_note="unmasked top/bottom-face vertices: vertex fibre strain vs the beam's outer fibre at the same s",
            pose_offset_max_mm=round(pose_offset_max, 3),
        ),
    )
    if entry.get("display_mesh", False):
        raise FEError("beam fields have no FE display mesh: set display_mesh false")
    (out_dir / f"{name}.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
    if not quiet:
        print(f"beam field {part} -> {out_dir / name}: {len(X)} vertices, peak {peak_eps:.4f} % "
              f"({meta['governing_peak']['fe_vm_MPa']:.1f} MPa, u {peak_eps / (al / e_mpa * 100.0):.3f}), "
              f"twin vertex max {vm[iv]:.1f} MPa at s {s_v[iv]:.1f}; {int(masked.sum())} masked")
    return meta
