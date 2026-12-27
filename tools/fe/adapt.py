"""tools/fe adaptive refinement (FE-AUTOREF): fe.solve(case, adapt=True) refines the mesh by itself.

Loop: solve -> error estimate per element -> a gmsh background size field (a size at each corner node of the last
round's mesh, read by gmsh's PostView field) -> re-solve, until the peak inside `peak_in` changes by `tol_pct` (3 %)
or less between the last two rounds at the same place, with the mesh there verifiably finer. Every round is an
ordinary fe.solve() of the case plus a `size_field` key (the sha of the size file), so each round has its own
input-hash cache entry; the size file itself lives in <cache>/_sizefields/<sha>.npz. Off by default: without
adapt= nothing here runs and no case key changes.

Error estimate (per element e, from the round's nodal von Mises): g_e = max - min of vm over its 10 nodes (the stress
change across one element, a gradient x h measure) and s_e = max vm on its nodes. Elements that can hold the peak
(any node inside peak_in, away from clamped faces and from registered not_converged spots, s_e >= frac x peak) get
h_new = h_e x sqrt(tau x peak / g_e), clipped to [h_e / 4, h_e]; the elements around the current peak are always
halved (so two rounds are a real two-density check); nothing goes below h_min; every other element asks for the
global h (gmsh then meshes it as in round 0). The node sizes are then graded so
the size grows by at most `grade` mm per mm away from a fine spot.

A peak that keeps rising at the same place while h shrinks (three rounds, the rise not shrinking: a sharp corner,
stress ~ r^(lambda - 1)) is not chased: it is recorded as not_converged (at_B, radius_mm, values_MPa), masked, the
round's peak is read again without it, and the loop goes on with that peak. A peak on a sliver-patched spot is masked as
a mesh artifact only when it sits on a flat element (quality < _Q_FLAT among its own elements or within 2 local h);
a well-shaped peak there is an ordinary peak.

Focus: when the next round would need more than max_nodes, it refines instead only elements at >= focus_frac (0.75)
x peak, by at most focus_cut (a half), which is all the two-density check needs (no same-place condition: on a fillet
root the peak walks along the root as h shrinks, 1.5 mm on FE-CAM between rounds 1 and 2). FE-CAM 12-13: the 4x cut
over every element above 0.6 x peak asked for ~263 000 nodes in round 3. Below max_nodes the loop is unchanged.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path

import numpy as np

from .case import FEError, cache_key, normalise, settings

ADAPT_VERSION = "2.2"  # part of the loop record's key (_adapt/<key>/adapt.json): bump when the loop logic changes
DEFAULT_ADAPT = dict(tol_pct=3.0, max_rounds=7, h_min=None, frac=0.6, tau=0.03, grade=0.8, max_nodes=700_000,
                     min_cut=0.25, peak_halo=3.0, singular_ratio=0.6, focus_frac=0.75, focus_cut=0.5)
_EDGES = [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)]
_SLIVER_FACTORS = (0.8, 1.6, 0.6, 1.25, 0.5)   # size scale at a sliver, per re-mesh attempt
_SLIVER_REACH_MM = 1.0   # a peak this close to a patched sliver may be its artifact: the flat elements' centre sits
                         # on the small CAD face; the peak must also sit on a flat element (_Q_FLAT) to be masked
_Q_FLAT = 0.1            # tet quality (6 sqrt(2) V / l_rms^3) below which an element is flat (a sliver): gmsh's
                         # usual "bad element" level; FE-1212 round 3: 2231 such elements, the worst 0.009


def _sf_dir() -> Path:
    return settings()["cache"] / "_sizefields"


def add_size_field(gmsh, sha: str, k: float = 1.0) -> tuple[int, float]:
    """Add the size field <cache>/_sizefields/<sha>.npz as a gmsh PostView field. Returns (field id, smallest size)."""
    p = _sf_dir() / f"{sha}.npz"
    if not p.is_file():
        raise FEError(f"adaptive size field {sha} not found in {p.parent} (its round must be re-run from round 0)")
    with np.load(p) as z:
        xyz = z["xyz"].astype(np.float64)        # (M, 4, 3) corner coordinates
        hh = z["h"].astype(np.float64) * k       # (M, 4) size at each corner
    v = gmsh.view.add("px2_adapt_size")
    data = np.concatenate([xyz[:, :, 0], xyz[:, :, 1], xyz[:, :, 2], hh], axis=1).ravel()
    gmsh.view.addListData(v, "SS", len(hh), data.tolist())
    f = gmsh.model.mesh.field
    i = f.add("PostView")
    f.setNumber(i, "ViewTag", v)
    return i, float(hh.min())


def _save_size_field(xyz: np.ndarray, hh: np.ndarray) -> str:
    xyz = np.ascontiguousarray(xyz, np.float32)
    hh = np.ascontiguousarray(hh, np.float32)
    sha = hashlib.sha256(xyz.tobytes() + hh.tobytes()).hexdigest()[:16]
    d = _sf_dir()
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{sha}.npz"
    if not p.is_file():
        tmp = d / f"{sha}.tmp.npz"
        np.savez_compressed(tmp, xyz=xyz, h=hh)
        tmp.replace(p)
    return sha


def _patch_size_field(sha: str, at, n_h: float = 3.0, factor: float = 0.5) -> tuple[str, float]:
    """Scale the sizes of size field `sha` within n_h local sizes of `at` (a sliver there); returns (new sha, the
    patch radius in mm)."""
    with np.load(_sf_dir() / f"{sha}.npz") as z:
        xyz, hh = z["xyz"].astype(np.float64), z["h"].astype(np.float64)
    d = np.linalg.norm(xyz - np.asarray(at, float), axis=2)
    h_loc = float(hh.ravel()[int(np.argmin(d))])
    near = d <= max(n_h * h_loc, 1e-6)
    hh[near] *= factor
    return _save_size_field(xyz, hh), float(max(n_h * h_loc, 1e-6))


def _tet_quality(nodes: np.ndarray, tets: np.ndarray) -> np.ndarray:
    """Shape quality of each tet, 6 sqrt(2) V / l_rms^3: 1 for a regular tet, 0 for a flat one."""
    c = nodes[tets[:, :4]]
    v = np.abs(np.einsum("ij,ij->i", np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), c[:, 3] - c[:, 0])) / 6.0
    l2 = np.mean([np.sum((c[:, i] - c[:, j]) ** 2, axis=1) for i, j in _EDGES], axis=0)
    return 6.0 * np.sqrt(2.0) * v / np.maximum(l2, 1e-300) ** 1.5


def _flat_at_peak(r_cur, at, h_at: float) -> float:
    """Worst tet quality among the peak node's own elements and those within 2 local h of it (centroid)."""
    f = r_cur.fields()
    nodes, tets = f["nodes"].astype(np.float64), f["tets"].astype(np.int64)
    p = np.asarray(at, float)
    i = int(np.argmin(np.linalg.norm(nodes - p, axis=1)))
    sel = (tets[:, :4] == i).any(1) | (np.linalg.norm(nodes[tets[:, :4]].mean(1) - p, axis=1) <= 2.0 * h_at)
    q = float(_tet_quality(nodes, tets[sel]).min()) if sel.any() else 1.0
    del f
    return q


def _sliver_artifact(row: dict, slivers: list[dict], r_cur, r_prev, tol_pct: float):
    """The sliver patch this round's peak is an artifact of: the peak is within reach of a patch, it is new there (the
    last round's mesh had less than (1 - tol) x this peak within the reach) AND the peak sits on a flat element (one of
    its own elements, or one within 2 local h, has quality < _Q_FLAT). None otherwise: a well-shaped peak near a patch
    is an ordinary peak (it converges or rises as a singular spot), never masked as an artifact (FE-AUTOREF audit
    12-13: FE-1212 round 3's 443.9 MPa sat on well-shaped elements (worst q 0.29) at a sharp 270 deg CAD edge; the flat
    elements were 0.64 mm away)."""
    pk = np.asarray(row["peak_at"], float)
    for s_ in slivers:
        rad = max(float(s_["radius_mm"]), _SLIVER_REACH_MM, 2.0 * float(row["h_at_peak"]))
        if np.linalg.norm(pk - np.asarray(s_["at"], float)) > rad:
            continue
        q = _flat_at_peak(r_cur, pk, float(row["h_at_peak"]))
        if q >= _Q_FLAT:
            continue
        v_prev = None
        if r_prev is not None:
            f = r_prev.fields()
            near = np.linalg.norm(f["nodes"].astype(np.float64) - pk, axis=1) <= rad
            v_prev = float(np.nanmax(f["vm"][near])) if near.any() else 0.0
            del f
        if v_prev is None or v_prev < (1.0 - tol_pct / 100.0) * float(row["peak_vm"]):
            return dict(s_, radius_mm=rad, prev_round_MPa=v_prev, q_min=q)
    return None


def _reread_peak(c: dict, r) -> tuple[float, list, float]:
    """Peak von Mises in the zone of case c (its not_converged masks included) read again from result r's fields:
    (value, at, local h). By von Mises, which is the governing score for a single-material part."""
    from .mesh import finish

    f = r.fields()
    nodes, tets, vm = f["nodes"].astype(np.float64), f["tets"].astype(np.int64), f["vm"].astype(np.float64)
    mesh = finish(nodes, tets, f["body"])
    ok = _peak_zone_mask(c, mesh, float(r["clamp_skip"])) & np.isfinite(vm)
    if not ok.any():
        raise FEError("adaptive: no node left to read the peak from after masking a sliver artifact")
    i = int(np.argmax(np.where(ok, vm, -1.0)))
    out = float(vm[i]), [float(v) for v in nodes[i]], float(mesh.edge_len(i))
    del f, mesh
    return out


_UNRESOLVED_R_MAX_MM = 2.0   # largest mask grown around a spot unresolved at h_min


def _mask_unresolved(ck: dict, nc: list, r, streak: list, h_min: float):
    """Register the streak's spot (unresolved at h_min) in nc and read r's peak again without it. The mask starts at
    the streak's spread + 3 h and doubles (up to _UNRESOLVED_R_MAX_MM) while the re-read peak sits on its rim (within
    rim + 2 local h): that peak is the same spot's tail, e.g. the next node along a sharp edge. Returns (entry,
    (peak, at, h)) or (None, None) when nothing is left to read or the mask would exceed the cap."""
    q_ = streak[-1]
    at = np.asarray(q_["peak_at"], float)
    spread = max(float(np.linalg.norm(np.subtract(s["peak_at"], at))) for s in streak)
    rad = spread + 3.0 * max(float(q_["h_at_peak"]), h_min)
    while rad <= _UNRESOLVED_R_MAX_MM:
        ent = dict(where="adaptive: peak still moving with the mesh at h_min (sharp edge or unresolved feature)",
                   kind="unresolved_at_h_min", at_B=[float(v) for v in at], radius_mm=float(rad),
                   values_MPa=[round(float(s["peak_vm"]), 2) for s in streak],
                   h_mm=[round(float(s["h_at_peak"]), 4) for s in streak],
                   note="not chased: registered and masked by tools/fe adapt")
        try:
            pv = _reread_peak(normalise(dict(ck, not_converged=nc + [ent])), r)
        except FEError:
            return None, None
        if float(np.linalg.norm(np.subtract(pv[1], at))) > rad + 2.0 * pv[2]:
            nc.append(ent)
            return ent, pv
        rad *= 2.0
    return None, None


def _elem_h(nodes: np.ndarray, tets: np.ndarray) -> np.ndarray:
    c = nodes[tets[:, :4]]
    return np.mean([np.linalg.norm(c[:, i] - c[:, j], axis=1) for i, j in _EDGES], axis=0)


def _peak_zone_mask(c: dict, mesh, skip: float) -> np.ndarray:
    """Nodes where the peak may be read: the same rule as api._peak (peak_in, clamp skip, not_converged)."""
    from scipy.spatial import cKDTree

    from .api import _nc_fe_node_mask
    from .mesh import fix_nodes_or_fail, node_mask

    X = mesh.nodes
    ok = ~_nc_fe_node_mask(X, c.get("not_converged"))
    if c["peak_in"]:
        ok &= node_mask(X, c["peak_in"])
    lists = [fix_nodes_or_fail(mesh, fx["on"], f"fix {i}") for i, fx in enumerate(c["fix"]) if len(fx["dofs"]) >= 2]
    if lists:
        ids = np.unique(np.concatenate(lists))
        if skip > 0:
            ok &= cKDTree(X[ids]).query(X)[0] > skip
    return ok


def size_field_from(c: dict, r, a: dict, h_min: float, halo_on: bool = True, focus: bool = False) -> tuple[str, dict]:
    """The next round's size field from round result r. Returns (sha, stats). focus (the peak sat at the same place
    in the last two rounds): only elements >= focus_frac x peak are refined and by at most focus_cut per round."""
    from .mesh import finish

    f = r.fields()
    nodes, tets, vm = f["nodes"].astype(np.float64), f["tets"].astype(np.int64), f["vm"].astype(np.float64)
    mesh = finish(nodes, tets, f["body"])
    he = _elem_h(nodes, tets)
    peak = float(r["peak_vm"])
    zone = _peak_zone_mask(c, mesh, float(r["clamp_skip"]))
    vt = vm[tets]
    s_e = np.nanmax(vt, axis=1)
    g_e = np.nanmax(vt, axis=1) - np.nanmin(vt, axis=1)
    frac = max(a["frac"], a["focus_frac"]) if focus else a["frac"]
    min_cut = max(a["min_cut"], a["focus_cut"]) if focus else a["min_cut"]
    cand = zone[tets].any(1) & (s_e >= frac * peak)
    fac = np.ones(len(tets))
    with np.errstate(divide="ignore", invalid="ignore"):
        want = np.sqrt(a["tau"] * peak / np.maximum(g_e, 1e-12))
    fac[cand] = np.clip(want[cand], min_cut, 1.0)
    # always halve around the current peak: two rounds are then a real two-density check
    pk = np.asarray(r["peak_at"], float)
    halo = max(a["peak_halo"] * float(r["h_at_peak"]), 1e-9)
    near = (np.linalg.norm(nodes[tets[:, :4]].mean(1) - pk, axis=1) <= halo) & halo_on
    fac[near] = np.minimum(fac[near], 0.5)
    ht = np.maximum(he * fac, h_min)
    # outside the zone that can hold the peak the field asks for nothing (the global h): there gmsh meshes as in
    # round 0 (copying the last round's element sizes everywhere made sliver tets at small CAD faces, FE-CAM 12-13)
    ht[~(cand | near)] = float(r["h"])
    # node sizes: smallest wanted size of the elements around each corner node, then graded
    corner = tets[:, :4]
    hn = np.full(len(nodes), np.inf)
    np.minimum.at(hn, corner.ravel(), np.repeat(ht, 4))
    e = np.unique(np.sort(np.concatenate([corner[:, [i, j]] for i, j in _EDGES]), axis=1), axis=0)
    L = np.linalg.norm(nodes[e[:, 0]] - nodes[e[:, 1]], axis=1)
    for _ in range(200):
        old = hn.copy()
        np.minimum.at(hn, e[:, 0], hn[e[:, 1]] + a["grade"] * L)
        np.minimum.at(hn, e[:, 1], hn[e[:, 0]] + a["grade"] * L)
        if np.array_equal(old, hn):
            break
    hn = np.minimum(hn, float(r["h"]))
    # node-count estimate: each old element splits into (h_e / h_new)^3 elements; C3D10 ~ 1.6 nodes per element
    h_new_e = hn[corner].mean(1)
    est_elems = float(np.sum(np.clip(he / h_new_e, 1.0, None) ** 3))
    sha = _save_size_field(nodes[corner], hn[corner])
    st = dict(focus=bool(focus), n_candidates=int(cand.sum()), h_min_field=float(hn.min()),
              est_nodes=int(1.6 * est_elems), h_peak_next=float(hn[corner[near]].min()) if near.any() else None)
    del f, mesh, vt
    return sha, st


def _same_place(a: dict, b: dict, r_prev=None, tol_pct: float = 3.0) -> bool:
    """Same hot spot: within 3 h of the last peak, or on the same ridge (the last round's mesh already had at least
    (1 - tol) x its peak within its own h of the new peak: a fillet-root peak walks along the root as h shrinks)."""
    d = float(np.linalg.norm(np.asarray(a["peak_at"]) - np.asarray(b["peak_at"])))
    if d <= max(3.0 * float(a["h_at_peak"]), 2.0 * float(b["h_at_peak"]), 1e-6):
        return True
    if r_prev is None:
        return False
    f = r_prev.fields()
    near = np.linalg.norm(f["nodes"].astype(np.float64) - np.asarray(b["peak_at"], float), axis=1) <= float(a["h_at_peak"])
    v = float(np.nanmax(f["vm"][near])) if near.any() else 0.0
    del f
    return v >= (1.0 - tol_pct / 100.0) * float(a["peak_vm"])


def solve_adaptive(case: dict, adapt, where: str = "winder", cache: bool = True, quiet: bool = False,
                   timeout_s: float = 3600.0):
    """The adaptive loop (see the module doc). Returns the last round's Result with r["adapt"] (the rounds, the
    verdict, the not_converged spots) and r["converged"], r["convergence"], r["change_pct"] set from the loop."""
    from .api import Result, _summary, _wrong_axes, load, solve

    t0 = time.time()
    a = dict(DEFAULT_ADAPT, **(adapt if isinstance(adapt, dict) else {}))
    unknown = set(a) - set(DEFAULT_ADAPT)
    if unknown:
        raise FEError(f"unknown adapt key(s) {sorted(unknown)}; allowed: {', '.join(sorted(DEFAULT_ADAPT))}")
    base = dict(case, converge=False)
    base.pop("h_peak", None)
    c0 = normalise(base)
    if c0.get("size_field"):
        raise FEError("adapt= builds its own size_field: do not pass one in the case")
    # the whole loop's record, keyed by the base case + adapt settings: a rerun replays it from the round caches
    akey = hashlib.sha256(json.dumps([ADAPT_VERSION, cache_key(c0, where), a], sort_keys=True).encode()).hexdigest()[:16]
    adir = settings()["cache"] / "_adapt" / akey
    aj = adir / "adapt.json"
    if cache and aj.is_file():
        rec = json.loads(aj.read_text(encoding="utf-8"))
        fr = settings()["cache"] / rec["final_key"] / "result.json"
        if fr.is_file() and not _wrong_axes(fr.parent, json.loads(fr.read_text(encoding="utf-8"))):
            r = load(rec["final_key"])
            _apply(r, rec)
            if not quiet:
                print(_summary(r) + "\n (adaptive record replayed from cache)")
            return r

    rounds: list[dict] = []
    nc: list[dict] = list(c0.get("not_converged") or [])
    streak: list[dict] = []            # rounds whose peak sits at the same place as the last one
    status, reason = "not_converged", "max_rounds reached"
    h_min = a["h_min"]
    sha = None
    r = None
    h_start_note: list[str] = []
    mesh_notes: list[str] = []
    slivers: list[dict] = []           # sliver patches made so far: a peak that appears on one is a mesh artifact
    for k in range(int(a["max_rounds"])):
        just_masked = False
        r_prev = r
        ck = dict(base)
        if sha:
            ck["size_field"] = sha
            if c0["h"] is None:
                ck["h"] = h_glob
        if nc:
            ck["not_converged"] = nc
        halved = False
        sha0 = sha
        for attempt in range(6):
            try:
                r = solve(ck, where=where, cache=cache, quiet=True, timeout_s=timeout_s)
                break
            except FEError as e:
                msg = str(e)
                m_flat = re.search(r"flat element\(s\) near \[([-0-9.eE]+), ([-0-9.eE]+), ([-0-9.eE]+)\]", msg)
                if sha0 and m_flat and attempt < 5:
                    # a sliver tet of the new size field: halve the sizes around it and mesh again (what CALCULIX.md
                    # tells a person to do with a refine ball)
                    at = [float(m_flat.group(i)) for i in (1, 2, 3)]
                    # a slight change of the sizes there, each from the round's own field (CALCULIX.md: "change h
                    # slightly"); halving again and again made it worse on FE-1212 (38 -> 2392 flat elements)
                    fct = _SLIVER_FACTORS[attempt]
                    sha, rad = _patch_size_field(sha0, at, factor=fct)
                    slivers.append(dict(at=at, radius_mm=rad, round=k, factor=fct))
                    ck["size_field"] = sha
                    mesh_notes.append(f"round {k}: sliver near {at}: sizes x{fct:g} within 3 local h, re-meshed")
                    if not quiet:
                        print(f"[adapt] {mesh_notes[-1]}", flush=True)
                    continue
                # round 0 too coarse for a small load or support patch (no face centroid inside it): halve the
                # global size once and start again; a global size is not a hand-placed tube
                if k > 0 or halved or not ("matches no face" in msg or "matched no boundary" in msg):
                    raise
                if ck.get("h") is None:
                    raise FEError(f"adaptive round 0: {e}; give the case an explicit 'h' so it can be halved") from None
                ck["h"] = base["h"] = float(ck["h"]) / 2.0
                halved = True
                h_start_note.append(f"round 0 at h {2 * ck['h']:.3g} mm missed a selector: h {ck['h']:.3g} mm")
                if not quiet:
                    print(f"[adapt] {h_start_note[-1]}", flush=True)
        if r.get("status") != "ok":
            raise FEError(f"adaptive round {k} did not finish: {r.get('status')}")
        if k == 0:
            h_glob = float(r["h"])
            if h_min is None:
                h_min = max(h_glob / 100.0, 0.005)
        row = dict(round=k, key=r["key"], n_nodes=r["n_nodes"], n_elements=r["n_elements"], peak_vm=r["peak_vm"],
                   peak_at=r["peak_at"], h_at_peak=r["h_at_peak"], solve_s=r["solve_s"], total_s=r["total_s"],
                   mem_GB=r["mem_GB"], cached=bool(r.get("cached")), change_pct=None, same_place=None)
        art = _sliver_artifact(row, slivers, r, r_prev, a["tol_pct"]) if slivers else None
        if art is not None:
            # the peak sits on a small CAD face whose sizes the sliver patch set, and it was not there the round
            # before: register it (values kept), mask it and read the peak again from the same round's fields
            ent = dict(where="adaptive: peak at a sliver-patched spot (mesh artifact at a small CAD face)",
                       kind="sliver", at_B=[float(v) for v in row["peak_at"]], radius_mm=float(art["radius_mm"]),
                       values_MPa=[round(float(row["peak_vm"]), 2)], prev_round_MPa=(
                           round(art["prev_round_MPa"], 2) if art["prev_round_MPa"] is not None else None),
                       sliver_at=art["at"], q_min=round(float(art["q_min"]), 4), round=k, note="not chased: registered and masked by tools/fe adapt")
            nc.append(ent)
            row["sliver_masked"] = dict(peak_vm=row["peak_vm"], peak_at=row["peak_at"], h_at_peak=row["h_at_peak"])
            pv, pa, ph = _reread_peak(normalise(dict(ck, not_converged=nc)), r)
            row["peak_vm"], row["peak_at"], row["h_at_peak"] = pv, pa, ph
            if r.get("u") and r.get("allowable"):
                r["u"] = pv / float(r["allowable"])
            r["peak_vm"], r["peak_at"], r["h_at_peak"] = pv, pa, ph
            if not quiet:
                print(f"[adapt] round {k}: peak {ent['values_MPa'][0]:.1f} MPa at {[round(v, 2) for v in ent['at_B']]} "
                      f"sits on a sliver patch (last round {ent['prev_round_MPa']} MPa there) -> not_converged, "
                      f"masked; peak read again: {pv:.1f} MPa at {[round(v, 2) for v in pa]}", flush=True)
        if rounds:
            prev = rounds[-1]
            row["change_pct"] = 100.0 * (row["peak_vm"] - prev["peak_vm"]) / row["peak_vm"]
            row["same_place"] = _same_place(prev, row, r_prev, a["tol_pct"])
            streak = (streak + [row]) if row["same_place"] else [row]
        else:
            streak = [row]
        rounds.append(row)
        if not quiet:
            ch = f"{row['change_pct']:+.2f} %" if row["change_pct"] is not None else "-"
            print(f"[adapt] round {k} [{row['key']}] {row['n_nodes']} nodes, peak {row['peak_vm']:.1f} MPa at "
                  f"({', '.join(f'{v:.2f}' for v in row['peak_at'])}), h {row['h_at_peak']:.3g} mm, change {ch}, "
                  f"{row['total_s']:.0f} s, {row['mem_GB']:.2f} GB" + (" (cached)" if row["cached"] else ""), flush=True)
        if len(streak) >= 2:
            p_, q_ = streak[-2], streak[-1]
            finer = q_["h_at_peak"] < 0.9 * p_["h_at_peak"]
            if finer and abs(q_["change_pct"]) <= a["tol_pct"]:
                status, reason = "converged", (f"{q_['change_pct']:+.2f} % from h {p_['h_at_peak']:.3g} to "
                                               f"{q_['h_at_peak']:.3g} mm at the peak (tol {a['tol_pct']:g} %)")
                break
            if len(streak) >= 3:
                c1, c2 = streak[-2]["change_pct"], streak[-1]["change_pct"]
                if c1 > a["tol_pct"] and c2 > a["tol_pct"] and c2 >= a["singular_ratio"] * c1:
                    ent = dict(where="adaptive: peak keeps rising as h shrinks (sharp corner, singular)",
                               at_B=[float(v) for v in q_["peak_at"]],
                               radius_mm=float(max(2.0 * streak[-2]["h_at_peak"], 3.0 * q_["h_at_peak"])),
                               values_MPa=[round(float(s["peak_vm"]), 2) for s in streak],
                               h_mm=[round(float(s["h_at_peak"]), 4) for s in streak],
                               note="not chased: registered and masked by tools/fe adapt")
                    nc.append(ent)
                    if not quiet:
                        print(f"[adapt] singular spot at {ent['at_B']}: {ent['values_MPa']} MPa -> not_converged, masked")
                    try:
                        # read this round's peak again without the spot: the next round refines around that one
                        pv, pa, ph = _reread_peak(normalise(dict(ck, not_converged=nc)), r)
                    except FEError:
                        pv = None
                    if pv is None:
                        streak = []
                        just_masked = True
                    else:
                        q_["singular_masked"] = dict(peak_vm=q_["peak_vm"], peak_at=q_["peak_at"],
                                                     h_at_peak=q_["h_at_peak"])
                        q_["peak_vm"], q_["peak_at"], q_["h_at_peak"] = pv, pa, ph
                        if r.get("u") and r.get("allowable"):
                            r["u"] = pv / float(r["allowable"])
                        r["peak_vm"], r["peak_at"], r["h_at_peak"] = pv, pa, ph
                        streak = [q_]
                        if not quiet:
                            print(f"[adapt] round {k}: peak read again without it: {pv:.1f} MPa at "
                                  f"{[round(v, 2) for v in pa]}", flush=True)
            if streak and q_["h_at_peak"] <= 1.2 * h_min and len(streak) >= 2:
                ent = None
                if abs(q_["change_pct"]) > a["tol_pct"] and k < int(a["max_rounds"]) - 2:
                    # still moving by more than tol with the mesh at h_min there: a sharp edge whose nodal value jumps
                    # with node placement (FE-1212 edge 211: 443.9 -> 371.6 -> 351.3 MPa at h 0.032-0.029 mm) or a
                    # feature below what h_min resolves. Not a finite peak either way: register it, mask it (grown
                    # while the re-read peak sits on its rim, i.e. is the same spot's tail) and go on with the rest
                    ent, pv = _mask_unresolved(ck, nc, r, streak, h_min)
                if ent is None:
                    status, reason = "not_converged", f"h_min {h_min:.3g} mm reached at the peak without converging"
                    break
                if not quiet:
                    print(f"[adapt] round {k}: peak {ent['values_MPa'][-1]:.1f} MPa at "
                          f"{[round(v, 2) for v in ent['at_B']]} unresolved at h_min ({ent['values_MPa']} MPa) -> "
                          f"not_converged, masked r {ent['radius_mm']:.2f} mm; peak read again: {pv[0]:.1f} MPa at "
                          f"{[round(v, 2) for v in pv[1]]}", flush=True)
                q_["unresolved_masked"] = dict(peak_vm=q_["peak_vm"], peak_at=q_["peak_at"], h_at_peak=q_["h_at_peak"])
                q_["peak_vm"], q_["peak_at"], q_["h_at_peak"] = pv
                if r.get("u") and r.get("allowable"):
                    r["u"] = pv[0] / float(r["allowable"])
                r["peak_vm"], r["peak_at"], r["h_at_peak"] = pv
                streak = [q_]
        if k == int(a["max_rounds"]) - 1:
            break
        c_r = normalise(dict(ck, not_converged=nc) if nc else ck)
        ratio = 1.0
        if len(rounds) >= 2 and rounds[-2].get("next"):   # the estimate, corrected by how the last one did
            ratio = min(1.0, rounds[-1]["n_nodes"] / max(rounds[-2]["next"].get("est_raw", rounds[-2]["next"]["est_nodes"]), 1))
        sha, st = size_field_from(c_r, r, a, h_min, halo_on=not just_masked)
        if st["est_nodes"] * ratio > a["max_nodes"]:
            # too heavy: refine only the elements near the peak value, a halving per round (Focus, module doc)
            full = int(st["est_nodes"] * ratio)
            sha, st = size_field_from(c_r, r, a, h_min, halo_on=True, focus=True)
            st["est_unfocused"] = full
            if not quiet:
                print(f"[adapt] round {k + 1} would need ~{full} nodes: focus on the peak (frac {a['focus_frac']:g},"
                      f" cut {a['focus_cut']:g})", flush=True)
        st["est_raw"], st["est_ratio"] = st["est_nodes"], ratio
        st["est_nodes"] = int(st["est_nodes"] * ratio)
        rounds[-1]["next"] = st
        if st["est_nodes"] > a["max_nodes"]:
            status, reason = "not_converged", (f"next round would need ~{st['est_nodes']} nodes (max_nodes "
                                               f"{a['max_nodes']}): stopped")
            break
    for ent in nc:   # a peak read just outside a masked singular spot is the tail of that singularity, say so
        if str(ent.get("where", "")).startswith("adaptive") and ent.get("kind") != "sliver" and np.linalg.norm(
                np.subtract(r["peak_at"], ent["at_B"])) <= 1.5 * float(ent["radius_mm"]):
            reason += (f"; the peak sits {np.linalg.norm(np.subtract(r['peak_at'], ent['at_B'])):.2f} mm from the "
                       f"singular spot at {[round(v, 2) for v in ent['at_B']]} (its tail, not a fillet value)")
    rec = dict(format="px2.fe_adapt", version="1.0", adapt=a, h_min=h_min, status=status, reason=reason, h_start=h_start_note, mesh_notes=mesh_notes,
               converged=status == "converged", rounds=rounds, not_converged=nc, final_key=r["key"],
               total_s=time.time() - t0 if not all(x["cached"] for x in rounds) else sum(x["total_s"] for x in rounds),
               max_mem_GB=max(x["mem_GB"] for x in rounds), max_nodes_used=max(x["n_nodes"] for x in rounds))
    adir.mkdir(parents=True, exist_ok=True)
    tmp = adir / "adapt.tmp"
    tmp.write_text(json.dumps(rec, indent=1), encoding="utf-8", newline="\n")
    tmp.replace(aj)
    _apply(r, rec)
    if not quiet:
        print(_summary(r))
    return r


def _apply(r, rec: dict) -> None:
    rd = rec["rounds"]
    if (rd[-1].get("sliver_masked") or rd[-1].get("singular_masked")) and r["peak_vm"] != rd[-1]["peak_vm"]:   # replay: the peak read again after the mask
        if r.get("u") and r.get("allowable"):
            r["u"] = rd[-1]["peak_vm"] / float(r["allowable"])
        r["peak_vm"], r["peak_at"], r["h_at_peak"] = rd[-1]["peak_vm"], rd[-1]["peak_at"], rd[-1]["h_at_peak"]
    r["adapt"] = rec
    r["converged"] = rec["converged"]
    r["change_pct"] = rd[-1]["change_pct"]
    r["n_solves"] = len(rd)
    r["convergence"] = ("adaptive: " + ("converged, " if rec["converged"] else "NOT converged, ") + rec["reason"]
                        + f"; {len(rd)} rounds, peaks " + " -> ".join(f"{x['peak_vm']:.1f}" for x in rd) + " MPa")
    if rec["not_converged"]:
        r["not_converged"] = rec["not_converged"]
