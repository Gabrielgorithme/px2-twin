"""tools/fe: solve(case): mesh, refine at the peak, two-density check, cache, a ten-line summary."""

from __future__ import annotations

import gc
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from px2_twin.core.allowables import SY_7075_MPA

from . import ccx
from .case import REPO, FEError, cache_key, materials_of, normalise, settings
from .mesh import build_mesh, face_mask, fix_nodes_or_fail, local_mesh_stats, node_mask


class Result(dict):
    """The summary numbers as a dict (also attributes); the arrays through .fields()."""

    __getattr__ = dict.__getitem__

    def fields(self) -> dict:
        """nodes (N,3) mm, tets (M,10), body (M,), disp (N,3) mm, stress (N,6) MPa (xx yy zz xy yz zx), vm (N,) MPa,
        and when present cpress (N,) MPa contact pressure (NaN off the slave surface), peeq (N,)."""
        with np.load(Path(self["dir"]) / "fields.npz") as z:
            return {k: z[k] for k in z.files}

    @property
    def summary(self) -> str:
        return _summary(self)


def _ensure_audit_fields(r: dict) -> dict:
    """Populate reaction_audit and warnings list on legacy cached result dicts if absent."""
    if r.get("status") == "running":
        return r
    r.setdefault("warnings", [])
    if "reaction_audit" not in r and "applied" in r and "reactions" in r:
        audit, _ = build_reaction_audit(
            r["applied"], r["reactions"], total_reaction=r.get("reaction"),
            fix_meta=None, applied_effort=float(np.linalg.norm(r["applied"])),
        )
        r["reaction_audit"] = audit
    return _requote_7075(r)


def _requote_7075(r: dict) -> dict:
    """A cached result was judged at the 7075-T6 allowable of its day (503 or 455 MPa): quote it at today's one value
    (px2_twin/core/allowables.py). Only the allowable and u move, never a stress; nothing is written to the cache."""
    if str(r.get("peak_material", "")).startswith("7075-T6") and r.get("allowable") in (503.0, 455.0):
        r["allowable"] = SY_7075_MPA
        r["u"] = float(r["peak_vm"]) / SY_7075_MPA
        up = r.get("unmasked_peak")
        if isinstance(up, dict) and up.get("u") is not None:
            up["u"] = float(up["vm"]) / SY_7075_MPA
    return r


def build_reaction_audit(applied, reactions: dict, total_reaction=None, fix_meta: list[dict] | None = None,
                         applied_effort: float = 0.0, has_contacts: bool = False) -> tuple[dict, list[str]]:
    """Compute per-fix reaction breakdown ([Fx, Fy, Fz], magnitude, % of applied load), total equilibrium residual,
    and loud warnings if total reaction deviates from applied resultant by > 2% or any stabilizer leaks > 2%."""
    app = np.asarray(applied, dtype=float)
    app_mag = float(np.linalg.norm(app))
    tot_r = np.asarray(
        total_reaction if total_reaction is not None else np.sum(list(reactions.values()) or [[0.0, 0.0, 0.0]], axis=0),
        dtype=float,
    )
    tot_r_mag = float(np.linalg.norm(tot_r))
    resid = tot_r + app
    err_N = float(np.linalg.norm(resid))
    max_fix_mag = max((float(np.linalg.norm(v)) for v in reactions.values()), default=0.0)
    if app_mag > 1e-6 * max(float(applied_effort), tot_r_mag, max_fix_mag, 1e-9):
        ref_N = app_mag
        ref_kind = "applied_resultant"
    else:
        ref_N = max(float(applied_effort), max_fix_mag)
        ref_kind = "self_equilibrated_or_displacement"
    err_pct = float(100.0 * err_N / ref_N) if ref_N > 1e-12 else 0.0
    eq_ok = bool(err_pct <= 2.0)

    meta_by_id = {m["id"]: m for m in (fix_meta or [])}
    has_non_aux_fix = any(not m.get("is_aux_shape") for m in (fix_meta or []))
    per_fix: dict[str, dict] = {}
    leaking: list[str] = []
    warns: list[str] = []

    if not eq_ok:
        warns.append(
            f"equilibrium deviation {err_pct:.2f}% (> 2%): applied {_v(app)} N vs total reaction {_v(tot_r)} N "
            f"(residual {_v(resid)} N, {err_N:.2f} N) — check if loads overlap fixed DOFs or BCs are inconsistent"
        )

    for fid, vec in reactions.items():
        m = meta_by_id.get(fid, {})
        st_raw = m.get("stabilizer")
        if st_raw is True:
            is_stab = True
        elif st_raw is False:
            is_stab = False
        else:
            is_stab = bool(
                m.get("is_aux_shape")
                and float(m.get("value", 0.0)) == 0.0
                and (has_contacts or has_non_aux_fix)
            )
        fv = [float(x) for x in vec]
        mag = float(np.linalg.norm(fv))
        pct = float(100.0 * mag / ref_N) if ref_N > 1e-12 else 0.0
        idx = int(m["index"]) if "index" in m else (int(fid[3:]) if fid[3:].isdigit() else 0)
        per_fix[fid] = dict(
            index=idx, label=m.get("label"), dofs=m.get("dofs"), n_nodes=m.get("n_nodes"),
            stabilizer=is_stab, force_N=fv, mag_N=mag, pct_of_applied=pct,
        )
        if is_stab and pct > 2.0:
            leaking.append(fid)
            lbl = f" ({m['label']})" if m.get("label") else ""
            nn = f" ({m['n_nodes']} nodes)" if m.get("n_nodes") is not None else ""
            warns.append(
                f"stabilizer reaction leakage on {fid}{lbl}{nn}: carries {mag:.2f} N "
                f"({pct:.1f}% > 2% of {ref_N:.1f} N load, vector {_v(fv)} N) — primary load path is shorted to ground"
            )

    audit = dict(
        applied_N=[float(x) for x in app],
        applied_mag_N=app_mag,
        ref_load_N=float(ref_N),
        ref_kind=ref_kind,
        total_reaction_N=[float(x) for x in tot_r],
        total_reaction_mag_N=tot_r_mag,
        equilibrium_residual_N=[float(x) for x in resid],
        equilibrium_error_N=err_N,
        equilibrium_error_pct=err_pct,
        equilibrium_ok=eq_ok,
        per_fix=per_fix,
        leaking_stabilizers=leaking,
    )
    return audit, warns


def _summary(r: dict) -> str:
    if r.get("status") == "running":
        return f"FE {r['name']} [{r['key']}] running in the background: progress in {r['progress']}"
    _ensure_audit_fields(r)
    p = r["peak_at"]
    L = [f"FE {r['name']} [{r['key']}] solved on {r['where']}" + (f" (PC {r['pc']})" if r.get("pc") else "") + (" (cached, nothing re-run)" if r.get("cached") else ""),
         f" mesh       : {r['n_nodes']} nodes, {r['n_elements']} C3D10; h {r['h']:.3g} mm, {r['h_at_peak']:.3g} mm at the peak",
         f" peak vM    : {r['peak_vm']:.1f} MPa at ({p[0]:.2f}, {p[1]:.2f}, {p[2]:.2f}) mm, body {r['peak_body']} ({r['peak_material']})"]
    up = r.get("unmasked_peak")
    if up is not None:
        dc = f"{up['dist_to_clamp_mm']:.2f} mm" if up.get("dist_to_clamp_mm") is not None else "n/a"
        dct = f"{up['dist_to_contact_mm']:.2f} mm" if up.get("dist_to_contact_mm") is not None else "n/a"
        tag = "inside peak_in" if up.get("in_peak_in") else "OUTSIDE peak_in"
        L.append(f" unmasked   : {up['vm']:.1f} MPa at ({up['at'][0]:.2f}, {up['at'][1]:.2f}, {up['at'][2]:.2f}) mm, "
                 f"body {up['body']} ({tag}; dist clamp {dc}, contact {dct})")
    if r["u"] is not None:
        L.append(f" utilisation: u = {r['u']:.3f} of {r['allowable']:.0f} MPa (margin {1 / r['u']:.2f})" if r["u"] > 0 else " utilisation: u = 0")
    else:
        L.append(" utilisation: no allowable given (set 'allowable' or a material with Sy)")
    L.append(f" convergence: {r['convergence']}")
    ra = r.get("reaction_audit")
    if ra:
        L.append(f" max |disp| : {r['max_disp']:.4g} mm; applied {_v(r['applied'])} N (|F| {ra['applied_mag_N']:.4g} N); "
                 f"total reaction {_v(ra['total_reaction_N'])} N (eq err {ra['equilibrium_error_pct']:.2f}%)")
        parts = []
        for k, pf in list(ra["per_fix"].items())[:6]:
            st = "*" if pf.get("stabilizer") else ""
            lbl = f":{pf['label']}" if pf.get("label") else ""
            parts.append(f"{k}{st}{lbl} {_v(pf['force_N'])} ({pf['mag_N']:.4g} N, {pf['pct_of_applied']:.1f}%)")
        if len(ra["per_fix"]) > 6:
            parts.append(f"... +{len(ra['per_fix']) - 6} more")
        L.append(f" reactions  : {'; '.join(parts)}")
    else:
        rs = "; ".join(f"fix {k[3:]} {_v(v)}" for k, v in list(r["reactions"].items())[:4])
        L.append(f" max |disp| : {r['max_disp']:.4g} mm; applied {_v(r['applied'])} N; reactions per fix (N): {rs}")
    if r.get("peak_cpress") is not None:
        L.append(f" contact    : peak pressure {r['peak_cpress']:.1f} MPa, max penetration {r['max_penetration']:.2g} mm")
    L.append(" scaling    : " + ("linear: stresses scale with the load" if r["linear"] else "NOT linear (contact, plasticity or large displacement): re-run for another load"))
    ad = r.get("adapt")
    if ad:
        L.append(f" adaptive   : {len(ad['rounds'])} rounds, {ad['total_s']:.0f} s in all, max {ad['max_nodes_used']} nodes, "
                 f"max ccx memory {ad['max_mem_GB']:.2f} GB; rounds " + ", ".join(x["key"] for x in ad["rounds"]))
        for nc in ad.get("not_converged") or []:
            if str(nc.get("where", "")).startswith("adaptive"):
                if nc.get("kind") == "sliver":
                    L.append(f" artifact   : at {_v(nc['at_B'])} mm, {nc['values_MPa']} MPa on a sliver-patched small CAD "
                             f"face ({nc.get('prev_round_MPa')} MPa there the round before): not_converged, masked")
                else:
                    L.append(f" singular   : at {_v(nc['at_B'])} mm, {nc['values_MPa']} MPa as h shrinks: not_converged, masked")
    L.append(f" cost       : {r['n_solves']} solve(s), {r['solve_s']:.1f} s in CalculiX, {r['total_s']:.1f} s in all, peak memory {r['mem_GB']:.2f} GB")
    L.append(f" files      : {r['dir']} (log.txt, fields.npz, {r['name']}.inp/.frd)")
    for w in r.get("warnings") or []:
        L.append(f" WARNING    : {w}")
    return "\n".join(L)


def _v(v):
    return "(" + ", ".join(f"{x:.4g}" for x in v) + ")"


def _progress(d: Path, **kw) -> None:
    tmp = d / "progress.tmp"
    tmp.write_text(json.dumps(dict(kw, time=time.strftime("%H:%M:%S"), pid=os.getpid())), encoding="utf-8", newline="\n")
    tmp.replace(d / "progress.json")


def _pass(c, d, tag, h, balls, where, timeout_s, keep_frd):
    _progress(d, status="running", stage=f"meshing ({tag})")
    mesh, h = build_mesh(c, h, balls)
    inp = d / f"{tag}.inp"
    info = ccx.write_inp(inp, mesh, c)
    _progress(d, status="running", stage=f"solving ({tag}) on {where}", nodes=len(mesh.nodes))
    try:
        run = ccx.run_ccx(inp, where, timeout_s, hint={"n_nodes": len(mesh.nodes), "nonlinear": bool(info.get("nonlinear"))})
    finally:
        lg = d / f"{tag}.log"
        with open(d / "log.txt", "a", encoding="utf-8", newline="\n") as f:
            f.write(f"\n===== pass {tag}: {len(mesh.nodes)} nodes, {len(mesh.tets)} elements, h {h:.4g}, balls {balls}, on {where} =====\n")
            if lg.exists():
                f.write(lg.read_text(errors="replace").replace("\r\n", "\n"))
                lg.unlink()
    frd = ccx.read_frd(d / f"{tag}.frd", len(mesh.nodes))
    raw_reac = ccx.read_reactions(d / f"{tag}.dat")
    fixall_raw = raw_reac.pop("FIXALL", None)
    free_per = info.get("free_ext_per_fix") or {}
    reac = {
        k: [float(v[j] - free_per.get(k, [0.0, 0.0, 0.0])[j]) for j in range(3)]
        for k, v in raw_reac.items()
    }
    if fixall_raw is not None:
        free_all = info.get("free_ext_fixall") or [0.0, 0.0, 0.0]
        tot_reac = [float(fixall_raw[j] - free_all[j]) for j in range(3)]
    else:
        tot_reac = [float(v) for v in np.sum(list(reac.values()) or [[0.0, 0.0, 0.0]], axis=0)]
    ccx.tidy(d, tag, keep_frd)
    vm = ccx.von_mises(frd["STRESS"])
    return dict(mesh=mesh, frd=frd, vm=vm, info=info, run=run, h=h, reac=reac, tot_reac=tot_reac)


def _nc_fe_node_mask(X: np.ndarray, not_converged: list[dict] | None) -> np.ndarray:
    m = np.zeros(len(X), dtype=bool)
    for item in not_converged or []:
        if item.get("at_B") is not None and item.get("radius_mm") is not None:
            pt = np.asarray(item["at_B"], dtype=float)
            rad = float(item["radius_mm"])
            if rad <= 0.0:
                raise FEError(f"not_converged radius_mm must be > 0, got {rad!r}")
            m |= np.linalg.norm(X - pt, axis=1) <= rad
    return m


def _peak(c, P, h0):
    """Governing node: highest utilisation (or von Mises when an allowable is missing), away from clamped faces and
    any registered not_converged singular regions. Also audits unmasked body peak whenever peak_in is used."""
    from scipy.spatial import cKDTree

    mesh, vm = P["mesh"], P["vm"]
    X = mesh.nodes
    nc_mask = _nc_fe_node_mask(X, c.get("not_converged"))
    base_ok = np.isfinite(vm) & (~nc_mask)
    skip = h0 if c["clamp_skip"] is None else float(c["clamp_skip"])

    clamp_lists = [
        fix_nodes_or_fail(mesh, fx["on"], f"fix {idx}")
        for idx, fx in enumerate(c["fix"]) if len(fx["dofs"]) >= 2
    ]
    clamp_nids = np.unique(np.concatenate(clamp_lists)) if clamp_lists else np.zeros(0, dtype=np.int64)
    dist_clamp = cKDTree(X[clamp_nids]).query(X)[0] if len(clamp_nids) else None
    if skip > 0 and dist_clamp is not None:
        base_ok &= dist_clamp > skip

    in_sel = node_mask(X, c["peak_in"]) if c["peak_in"] else np.ones(len(X), dtype=bool)
    ok = base_ok & in_sel
    if not ok.any():
        raise FEError("no node left to read the peak from: 'peak_in' selects nothing, or 'clamp_skip' covers the whole part")
    nb = np.zeros(len(X), np.int16)
    nb[mesh.tets.ravel()] = np.repeat(mesh.body, 10)
    mats = materials_of(c, mesh.n_bodies)
    al = c["allowable"]
    allow = [(al[i] if isinstance(al, list) else al) if al is not None else m["Sy"] for i, m in enumerate(mats)]
    if all(a for a in allow):
        score = vm / np.array(allow, float)[nb]
    else:
        score = vm
    i = int(np.argmax(np.where(ok, score, -1.0)))
    b_pk = int(nb[i])
    a = allow[b_pk]

    unmasked_peak = None
    if c["peak_in"]:
        body_nodes = np.zeros(len(X), dtype=bool)
        body_nodes[mesh.tets[mesh.body == b_pk].ravel()] = True
        body_ok = base_ok & body_nodes
        if body_ok.any():
            i_un = int(np.argmax(np.where(body_ok, vm, -1.0)))
            outside_ok = body_ok & (~in_sel)
            outside_max = float(vm[outside_ok].max()) if outside_ok.any() else -1.0
            exceeds = bool(outside_max > float(vm[i]) * (1.0 + 1e-6))
            contact_faces = np.zeros(len(mesh.bfaces), dtype=bool)
            for ct in c["contacts"]:
                contact_faces |= face_mask(mesh, ct["slave"]) | face_mask(mesh, ct["master"])
            contact_nids = np.unique(mesh.bfaces[contact_faces]) if contact_faces.any() else np.zeros(0, dtype=np.int64)
            d_ct = float(cKDTree(X[contact_nids]).query(X[i_un])[0]) if len(contact_nids) else None
            d_cl = float(dist_clamp[i_un]) if dist_clamp is not None else None
            unmasked_peak = dict(
                node=i_un,
                at=[float(v) for v in X[i_un]],
                vm=float(vm[i_un]),
                u=float(vm[i_un] / a) if a else None,
                body=b_pk,
                in_peak_in=bool(in_sel[i_un]),
                dist_to_clamp_mm=d_cl,
                dist_to_contact_mm=d_ct,
                exceeds_peak_in=exceeds,
            )

    return dict(
        node=i, at=[float(v) for v in X[i]], vm=float(vm[i]), body=b_pk, material=mats[b_pk]["name"],
        allowable=float(a) if a else None, u=float(vm[i] / a) if a else None, skip=float(skip),
        unmasked_peak=unmasked_peak,
    )


def _verify_refinement(st_coarse: dict, st_fine: dict) -> bool:
    """True only when the fine mesh strictly added local tets & nodes and shrank local edge length by >= 10%."""
    tets_grew = st_fine["n_tets"] > st_coarse["n_tets"]
    nodes_grew = st_fine["n_nodes"] > st_coarse["n_nodes"]
    edge_shrank = (
        st_fine["edge_in_ball_mm"] < 0.90 * st_coarse["edge_in_ball_mm"]
        or st_fine["edge_at_peak_mm"] < 0.90 * st_coarse["edge_at_peak_mm"]
    )
    return bool(tets_grew and nodes_grew and edge_shrank)


def check_convergence(r_coarse: Result, r_fine: Result, *, at=None, radius_mm: float | None = None,
                      spot_radius_mm: float | None = None, tol_pct: float = 5.0, body: int | None = None) -> dict:
    """Verify two-mesh convergence across two explicit fe.solve() runs. Fails loudly with FEError if both runs share the
    same cache key or if the fine mesh did not strictly decrease local element size and increase local tet/node counts."""
    if r_coarse.get("key") and r_coarse.get("key") == r_fine.get("key"):
        raise FEError(f"fake convergence: coarse and fine results share the exact same cache key {r_fine['key']} (identical mesh/case)")
    fc = r_coarse.fields()
    ff = r_fine.fields()
    pt = np.asarray(at if at is not None else r_fine["peak_at"], dtype=float)
    b_idx = int(body if body is not None else r_fine.get("peak_body", 0))
    rad = float(
        radius_mm if radius_mm is not None else max(
            6.0 * float(r_fine.get("h_at_peak", 0.5)),
            2.0 * float(r_coarse.get("h_at_peak", 0.5)),
            1.0,
        )
    )
    st_c = local_mesh_stats(fc["nodes"], fc["tets"], pt, rad, body=fc["body"], body_idx=b_idx)
    st_f = local_mesh_stats(ff["nodes"], ff["tets"], pt, rad, body=ff["body"], body_idx=b_idx)
    if not _verify_refinement(st_c, st_f):
        raise FEError(
            f"fake convergence: fine mesh did not refine locally within {rad:.2f} mm of {pt.round(2).tolist()} "
            f"(tets {st_c['n_tets']}->{st_f['n_tets']}, nodes {st_c['n_nodes']}->{st_f['n_nodes']}, "
            f"local h {st_c['edge_in_ball_mm']:.3g}->{st_f['edge_in_ball_mm']:.3g} mm)"
        )
    if at is None and spot_radius_mm is None:
        vm_c = float(r_coarse["peak_vm"])
        vm_f = float(r_fine["peak_vm"])
    else:
        srad = float(spot_radius_mm if spot_radius_mm is not None else max(2.0 * st_f["edge_at_peak_mm"], 0.5))

        def _spot_vm(fld: dict, st: dict) -> float:
            used = np.unique(fld["tets"][fld["body"] == b_idx])
            if srad <= 0.0:
                return float(fld["vm"][st["nearest_node"]])
            d = np.linalg.norm(fld["nodes"][used] - pt, axis=1)
            sel = used[d <= srad]
            if len(sel) == 0:
                return float(fld["vm"][st["nearest_node"]])
            return float(np.nanmax(fld["vm"][sel]))

        vm_c = _spot_vm(fc, st_c)
        vm_f = _spot_vm(ff, st_f)
    change_pct = float(100.0 * (vm_f - vm_c) / vm_f) if abs(vm_f) > 1e-12 else 0.0
    conv_ok = bool(abs(change_pct) <= float(tol_pct))
    return dict(
        converged=conv_ok,
        refinement_verified=True,
        vm_coarse_MPa=vm_c,
        vm_fine_MPa=vm_f,
        change_pct=change_pct,
        tol_pct=float(tol_pct),
        at=pt.tolist(),
        body=b_idx,
        radius_mm=rad,
        coarse_local=st_c,
        fine_local=st_f,
    )


def _wrong_axes(d: Path, r: dict, c: dict | None = None) -> int:
    """Nodes a finished result held in a wrong direction because fixes in different axes met there (ccx.mixed_axes): solved before
    FE-CYL-PLANE (12-27), read back from its deck. 0 for every result written since, and for every case with no cyl= or rect= hold."""
    if "mixed_axes_nodes" in r:
        return 0
    if c is None:
        try:
            c = json.loads((d / "log.txt").read_text(encoding="utf-8", errors="replace").splitlines()[1])
        except (OSError, ValueError, IndexError):
            c = {"fix": [{"cyl": True}] * 2}
    if len(c["fix"]) < 2 or not any(fx.get("cyl") or fx.get("rect") for fx in c["fix"]):
        return 0
    inp = d / f"{r.get('name')}.inp"
    return ccx.deck_mixed_axes(inp) if inp.is_file() else 0


def result_key(c: dict, where: str = "winder") -> str:
    """The cache key a normalised case is solved or replayed under: cache_key(), unless what lies there was solved with holds in wrong
    axes. That result stays where it is as a record, and the case gets a second key of its own."""
    key = cache_key(c, where)
    d = settings()["cache"] / key
    if any(fx.get("cyl") or fx.get("rect") for fx in c["fix"]) and (d / "result.json").is_file():
        if _wrong_axes(d, json.loads((d / "result.json").read_text(encoding="utf-8")), c):
            return hashlib.sha256(f"{key}|mixed axes".encode()).hexdigest()[:16]
    return key


def load(key: str) -> Result:
    """A finished solve from the cache by its key (printed in the summary), without re-solving: for a case whose
    inputs changed only in ways that do not matter (a py geometry's module edited elsewhere)."""
    d = settings()["cache"] / key
    rj = d / "result.json"
    if not rj.exists():
        raise FEError(f"no finished result in the cache under key {key} ({d})")
    r = Result(_ensure_audit_fields(json.loads(rj.read_text(encoding="utf-8"))), cached=True, dir=str(d))
    if n := _wrong_axes(d, r):
        w = (f"{n} node(s) where fixes in different axes meet were held in a wrong direction (solved before 2026-12-27, docs/fe/CYL_PLANE.md): "
             "the supports are not the ones asked for; solve the case again")
        r["warnings"] = [*(r.get("warnings") or []), w]
        print(f"FE {r['name']} [{key}] WARNING: {w}", file=sys.stderr)
    return r


def solve(case: dict, where: str = "winder", cache: bool = True, quiet: bool = False, background: bool = False,
          timeout_s: float = 3600.0, adapt=None) -> Result:
    """One call from a case to its results. Prints about ten lines (unless quiet) and returns a Result.

    where: "winder" (default) or "local". cache: an unchanged case returns at once from the cache.
    background: start the solve in a separate process and return at once ({"status": "running", "progress": file});
    call solve(case) again later to get the result.
    adapt: None (default, off) or True / a dict of settings (tools/fe/adapt.py DEFAULT_ADAPT): refine the mesh by
    itself, round after round, until the peak in peak_in changes by tol_pct (3 %) or less; singular corners are
    reported in r["not_converged"]; each round is its own cached solve; r["adapt"] holds the rounds.
    """
    if adapt:
        if background:
            raise FEError("adapt= runs its rounds in this process: run the script itself in the background instead")
        from .adapt import solve_adaptive
        return solve_adaptive(case, adapt, where=where, cache=cache, quiet=quiet, timeout_s=timeout_s)
    t0 = time.time()
    c = normalise(case)
    key = result_key(c, where)
    d = settings()["cache"] / key
    rj = d / "result.json"
    if cache and rj.exists():
        r = Result(_ensure_audit_fields(json.loads(rj.read_text(encoding="utf-8"))), cached=True, dir=str(d))
        if not quiet:
            print(r.summary)
        return r
    d.mkdir(parents=True, exist_ok=True)
    pj = d / "progress.json"
    if pj.exists() and not os.environ.get("PX2_FE_CHILD"):
        try:
            pr = json.loads(pj.read_text(encoding="utf-8"))
            import psutil
            if pr.get("status") == "running" and pr.get("pid") != os.getpid() and psutil.pid_exists(pr.get("pid", -1)):
                r = Result(status="running", name=c["name"], key=key, progress=str(pj), stage=pr.get("stage"))
                if not quiet:
                    print(r.summary + f" ({pr.get('stage')})")
                return r
        except (ValueError, OSError):
            pass
    if background:
        (d / "case.json").write_text(json.dumps(c), encoding="utf-8", newline="\n")
        _progress(d, status="running", stage="starting")
        with open(d / "background.out", "w") as out:
            p = subprocess.Popen([sys.executable, "-m", "tools.fe", "run", str(d / "case.json"), "--where", where,
                                  "--timeout", str(timeout_s)], cwd=str(REPO), stdout=out, stderr=subprocess.STDOUT,
                                 env=dict(os.environ, PX2_FE_CHILD="1"),
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        _progress(d, status="running", stage="starting")
        pr = json.loads(pj.read_text(encoding="utf-8"))
        pj.write_text(json.dumps(dict(pr, pid=p.pid)), encoding="utf-8", newline="\n")
        r = Result(status="running", name=c["name"], key=key, progress=str(pj))
        if not quiet:
            print(r.summary)
        return r
    (d / "log.txt").write_text(f"tools/fe case {c['name']} key {key}\n{json.dumps(c)}\n", encoding="utf-8", newline="\n")
    try:
        passes = []
        A = _pass(c, d, c["name"], c["h"], list(c["refine"]), where, timeout_s, True)
        h0 = A["h"]
        pk = _peak(c, A, h0)
        passes.append((A, pk))
        conv = "not checked (converge=False): one mesh only"
        converged = None
        change = None
        refinement_verified = None
        refinement_check = None
        warnings: list[str] = []
        if c["converge"]:
            loc = A["mesh"].edge_len(pk["node"])
            hp = c["h_peak"] or loc / 4.0
            R = 6.0 * hp
            b1 = [dict(at=pk["at"], r=R, h=2 * hp)]
            B = _pass(c, d, c["name"], h0, list(c["refine"]) + b1, where, timeout_s, True)
            pkB = _peak(c, B, h0)
            b2 = [dict(at=pk["at"], r=R, h=hp)]
            if np.linalg.norm(np.array(pkB["at"]) - np.array(pk["at"])) > R / 2:
                b2.append(dict(at=pkB["at"], r=R, h=hp))
            C = _pass(c, d, c["name"], h0, list(c["refine"]) + b2, where, timeout_s, True)
            pkC = _peak(c, C, h0)
            passes += [(B, pkB), (C, pkC)]
            change = 100.0 * (pkC["vm"] - pkB["vm"]) / pkC["vm"] if abs(pkC["vm"]) > 1e-12 else 0.0
            r_chk = float(max(R, 2.0 * B["mesh"].edge_len(pkB["node"]), 0.5))
            stB = B["mesh"].local_stats(pkC["at"], r_chk, body_idx=pkC["body"])
            stC = C["mesh"].local_stats(pkC["at"], r_chk, body_idx=pkC["body"])
            refinement_verified = _verify_refinement(stB, stC)
            refinement_check = dict(verified=refinement_verified, radius_mm=r_chk, pass_B=stB, pass_C=stC)
            moved = float(np.linalg.norm(np.array(pkC["at"]) - np.array(pkB["at"])))
            if not refinement_verified:
                converged = False
                conv = (
                    f"{change:+.1f} % on UNREFINED local mesh (tets {stB['n_tets']}->{stC['n_tets']}, "
                    f"nodes {stB['n_nodes']}->{stC['n_nodes']}, local h {stB['edge_in_ball_mm']:.3g}->{stC['edge_in_ball_mm']:.3g} mm) "
                    "-> NOT converged (fake convergence guard: lower h_peak below existing refine/fields size)"
                )
                warnings.append(
                    f"fake convergence blocked: local mesh near ({pkC['at'][0]:.2f}, {pkC['at'][1]:.2f}, {pkC['at'][2]:.2f}) mm "
                    f"did not refine (tets {stB['n_tets']}->{stC['n_tets']}, nodes {stB['n_nodes']}->{stC['n_nodes']}, "
                    f"local h {stB['edge_in_ball_mm']:.3g}->{stC['edge_in_ball_mm']:.3g} mm)"
                )
            else:
                converged = abs(change) <= c["tol_pct"]
                conv = (f"{change:+.1f} % from local h {2 * hp:.3g} to {hp:.3g} mm -> "
                        + ("converged" if converged else f"NOT converged (over {c['tol_pct']:g} %): a sharp corner (singular), or set a smaller h_peak")
                        + (f"; the peak moved {moved:.2f} mm" if moved > R else ""))
        P, pk = passes[-1]
        mesh, frd = P["mesh"], P["frd"]

        up = pk.get("unmasked_peak")
        if up is not None and up.get("exceeds_peak_in"):
            dc_txt = f"{up['dist_to_clamp_mm']:.2f} mm" if up.get("dist_to_clamp_mm") is not None else "n/a"
            dct_txt = f"{up['dist_to_contact_mm']:.2f} mm" if up.get("dist_to_contact_mm") is not None else "n/a"
            warnings.append(
                f"peak_in blind spot on body {up['body']}: unmasked interior peak {up['vm']:.1f} MPa at "
                f"({up['at'][0]:.2f}, {up['at'][1]:.2f}, {up['at'][2]:.2f}) mm (dist clamp {dc_txt}, contact {dct_txt}) "
                f"EXCEEDS peak_in {pk['vm']:.1f} MPa — check peak_in selector bounds"
            )

        reac_audit, reac_warns = build_reaction_audit(
            P["info"]["applied"], P["reac"], total_reaction=P["tot_reac"],
            fix_meta=P["info"].get("fix_meta"), applied_effort=float(P["info"].get("applied_effort", 0.0)),
            has_contacts=bool(c["contacts"]),
        )
        warnings.extend(reac_warns)
        if P["info"].get("rect_loaded"):
            warnings.append(f"{len(P['info']['rect_loaded'])} node(s) of a rect= hold also carry a load, which CalculiX reads in the hold's axes: "
                            "that share pulls in a wrong direction; keep the loaded faces off the hold")

        nc_out = None
        if c.get("not_converged"):
            nc_out = []
            for item in c["not_converged"]:
                ent = dict(item)
                if ent.get("at_B") is not None and ent.get("radius_mm") is not None and "values_MPa" not in ent:
                    pt_nc = np.asarray(ent["at_B"], dtype=float)
                    r_nc = float(ent["radius_mm"])
                    vals = []
                    for p_pass, _ in passes:
                        m_nc = np.linalg.norm(p_pass["mesh"].nodes - pt_nc, axis=1) <= r_nc
                        if m_nc.any():
                            vals.append(round(float(np.nanmax(p_pass["vm"][m_nc])), 2))
                    ent["values_MPa"] = vals
                nc_out.append(ent)

        fld = dict(nodes=mesh.nodes, tets=mesh.tets, body=mesh.body.astype(np.int8), disp=frd["DISP"].astype(np.float32),
                   stress=frd["STRESS"].astype(np.float32), vm=P["vm"].astype(np.float32))
        r = dict(status="ok", name=c["name"], key=key, where=where, n_nodes=len(mesh.nodes), n_elements=len(mesh.tets),
                 h=h0, h_at_peak=mesh.edge_len(pk["node"]), peak_vm=pk["vm"], peak_at=pk["at"], peak_body=pk["body"],
                 peak_material=pk["material"], allowable=pk["allowable"], u=pk["u"], clamp_skip=pk["skip"],
                 unmasked_peak=up,
                 convergence=conv, converged=converged, change_pct=change,
                 refinement_verified=refinement_verified, refinement_check=refinement_check,
                 peaks_by_pass=[dict(vm=q["vm"], at=q["at"], nodes=len(p_["mesh"].nodes)) for p_, q in passes],
                 max_disp=float(np.linalg.norm(frd["DISP"], axis=1).max()), applied=P["info"]["applied"],
                 loads_applied=P["info"].get("loads_applied", []),
                 reaction=P["tot_reac"],
                 reactions=P["reac"], reaction_audit=reac_audit, warnings=warnings,
                 linear=not P["info"]["nonlinear"], n_solves=len(passes),
                 solve_s=sum(p_["run"]["secs"] for p_, _ in passes), mem_GB=max(p_["run"]["mem_GB"] for p_, _ in passes),
                 peak_cpress=None, max_penetration=None, mixed_axes_nodes=P["info"]["mixed_axes_nodes"])
        # the computer that solved it ("where" stays "winder" for whichever PC has that role); absent in older records
        if pcs := list(dict.fromkeys(p_["run"]["pc"] for p_, _ in passes if p_["run"].get("pc"))):
            r["pc"] = ", ".join(pcs)
        if nc_out is not None:
            r["not_converged"] = nc_out
        if "CONTACT" in frd and frd["CONTACT"].shape[1] >= 4:
            fld["cpress"] = frd["CONTACT"][:, 3].astype(np.float32)
            fld["copen"] = frd["CONTACT"][:, 0].astype(np.float32)
            if np.isfinite(fld["cpress"]).any():
                i = int(np.nanargmax(fld["cpress"]))
                r.update(peak_cpress=float(fld["cpress"][i]), peak_cpress_at=[float(v) for v in mesh.nodes[i]],
                         max_penetration=float(max(0.0, -np.nanmin(fld["copen"]))))
        pe_key = "PEEQ" if "PEEQ" in frd else ("PE" if "PE" in frd else None)  # CalculiX's frd names the block "PE"
        if pe_key:
            fld["peeq"] = frd[pe_key][:, 0].astype(np.float32)
            r["max_peeq"] = float(np.nanmax(fld["peeq"]))
        np.savez_compressed(d / "fields.npz", **fld)
        r["total_s"] = time.time() - t0
        tmp = d / "result.tmp"
        tmp.write_text(json.dumps(r, indent=1), encoding="utf-8", newline="\n")
        tmp.replace(rj)
        _progress(d, status="done", stage="done")
    except FEError as e:
        _progress(d, status="failed", stage=str(e))
        raise
    r = Result(r, cached=False, dir=str(d))
    if not quiet:
        print(r.summary)
    return r


def checkpoint_solve(checkpoint_path: str | Path, slot: str, case: dict, *, where: str = "winder",
                     post_fn=None, quiet: bool = False, timeout_s: float = 3600.0, force: bool = False) -> Result:
    """Solve one part/load-case and persist its summary + fe_key atomically to checkpoint_path so multi-part scripts
    can resume instantly after timeouts without re-meshing or holding earlier parts' arrays in memory."""
    cp = Path(checkpoint_path)
    ckpt: dict = {"format": "px2.fe_checkpoint", "version": "1.0", "slots": {}}
    if cp.is_file():
        try:
            loaded = json.loads(cp.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("slots"), dict):
                ckpt = loaded
        except (ValueError, OSError):
            pass
    key = result_key(normalise(case), where=where)
    saved = ckpt["slots"].get(slot)
    if not force and isinstance(saved, dict) and saved.get("key") == key and (settings()["cache"] / key / "result.json").is_file():
        r = load(key)
        if "post" in saved:
            r["checkpoint_post"] = saved["post"]
        elif post_fn is not None:
            r["checkpoint_post"] = post_fn(r)
        r["checkpoint_resumed"] = True
        if not quiet:
            print(f"[checkpoint] resumed '{slot}' [{key}] from cache (peak {r['peak_vm']:.1f} MPa)")
        gc.collect()
        return r

    r = solve(case, where=where, cache=not force, quiet=quiet, timeout_s=timeout_s)
    if r.get("status") == "ok":
        extra = post_fn(r) if post_fn is not None else None
        if extra is not None:
            r["checkpoint_post"] = extra
        r["checkpoint_resumed"] = False
        ra = r.get("reaction_audit") or {}
        entry = dict(
            slot=slot, key=r["key"], name=r["name"], where=r["where"],
            peak_vm=r["peak_vm"], peak_at=r["peak_at"], u=r["u"], allowable=r["allowable"],
            converged=r["converged"], change_pct=r.get("change_pct"),
            equilibrium_error_pct=ra.get("equilibrium_error_pct"),
            equilibrium_ok=ra.get("equilibrium_ok"),
            warnings=r.get("warnings") or [],
            updated_at=time.strftime("%Y-%m-%dT%H:%M:%S"),
        )
        if extra is not None:
            entry["post"] = extra
        ckpt.setdefault("slots", {})[slot] = entry
        cp.parent.mkdir(parents=True, exist_ok=True)
        tmp = cp.with_suffix(cp.suffix + ".tmp")
        tmp.write_text(json.dumps(ckpt, indent=1), encoding="utf-8", newline="\n")
        os.replace(tmp, cp)
        gc.collect()
    return r
