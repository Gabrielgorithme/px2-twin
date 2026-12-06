"""tools/fe: solve(case): mesh, refine at the peak, two-density check, cache, a ten-line summary."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from . import ccx
from .case import REPO, FEError, cache_key, materials_of, normalise, settings
from .mesh import build_mesh, face_mask, node_mask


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


def _summary(r: dict) -> str:
    if r.get("status") == "running":
        return f"FE {r['name']} [{r['key']}] running in the background: progress in {r['progress']}"
    p = r["peak_at"]
    L = [f"FE {r['name']} [{r['key']}] solved on {r['where']}" + (" (cached, nothing re-run)" if r.get("cached") else ""),
         f" mesh       : {r['n_nodes']} nodes, {r['n_elements']} C3D10; h {r['h']:.3g} mm, {r['h_at_peak']:.3g} mm at the peak",
         f" peak vM    : {r['peak_vm']:.1f} MPa at ({p[0]:.2f}, {p[1]:.2f}, {p[2]:.2f}) mm, body {r['peak_body']} ({r['peak_material']})"]
    if r["u"] is not None:
        L.append(f" utilisation: u = {r['u']:.3f} of {r['allowable']:.0f} MPa (margin {1 / r['u']:.2f})" if r["u"] > 0 else " utilisation: u = 0")
    else:
        L.append(" utilisation: no allowable given (set 'allowable' or a material with Sy)")
    L.append(f" convergence: {r['convergence']}")
    rs = "; ".join(f"fix {k[3:]} {_v(v)}" for k, v in list(r["reactions"].items())[:4])
    L.append(f" max |disp| : {r['max_disp']:.4g} mm; applied {_v(r['applied'])} N; reactions per fix (N): {rs}")
    if r.get("peak_cpress") is not None:
        L.append(f" contact    : peak pressure {r['peak_cpress']:.1f} MPa, max penetration {r['max_penetration']:.2g} mm")
    L.append(" scaling    : " + ("linear: stresses scale with the load" if r["linear"] else "NOT linear (contact, plasticity or large displacement): re-run for another load"))
    L.append(f" cost       : {r['n_solves']} solve(s), {r['solve_s']:.1f} s in CalculiX, {r['total_s']:.1f} s in all, peak memory {r['mem_GB']:.2f} GB")
    L.append(f" files      : {r['dir']} (log.txt, fields.npz, {r['name']}.inp/.frd)")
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
        run = ccx.run_ccx(inp, where, timeout_s)
    finally:
        lg = d / f"{tag}.log"
        with open(d / "log.txt", "a", encoding="utf-8", newline="\n") as f:
            f.write(f"\n===== pass {tag}: {len(mesh.nodes)} nodes, {len(mesh.tets)} elements, h {h:.4g}, balls {balls}, on {where} =====\n")
            if lg.exists():
                f.write(lg.read_text(errors="replace").replace("\r\n", "\n"))
                lg.unlink()
    frd = ccx.read_frd(d / f"{tag}.frd", len(mesh.nodes))
    reac = ccx.read_reactions(d / f"{tag}.dat")
    ccx.tidy(d, tag, keep_frd)
    vm = ccx.von_mises(frd["STRESS"])
    return dict(mesh=mesh, frd=frd, vm=vm, info=info, run=run, h=h, reac=reac)


def _peak(c, P, h0):
    """Governing node: highest utilisation (or von Mises when an allowable is missing), away from clamped faces."""
    mesh, vm = P["mesh"], P["vm"]
    X = mesh.nodes
    ok = np.isfinite(vm)
    if c["peak_in"]:
        ok &= node_mask(X, c["peak_in"])
    skip = h0 if c["clamp_skip"] is None else c["clamp_skip"]
    clamp = np.zeros(len(mesh.bfaces), bool)
    for fx in c["fix"]:
        if len(fx["dofs"]) >= 2:
            clamp |= face_mask(mesh, fx["on"])
    if skip > 0 and clamp.any():
        from scipy.spatial import cKDTree
        ok &= cKDTree(X[np.unique(mesh.bfaces[clamp])]).query(X)[0] > skip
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
    a = allow[nb[i]]
    return dict(node=i, at=[float(v) for v in X[i]], vm=float(vm[i]), body=int(nb[i]), material=mats[nb[i]]["name"],
                allowable=float(a) if a else None, u=float(vm[i] / a) if a else None, skip=float(skip))


def load(key: str) -> Result:
    """A finished solve from the cache by its key (printed in the summary), without re-solving: for a case whose
    inputs changed only in ways that do not matter (a py geometry's module edited elsewhere)."""
    d = settings()["cache"] / key
    rj = d / "result.json"
    if not rj.exists():
        raise FEError(f"no finished result in the cache under key {key} ({d})")
    return Result(json.loads(rj.read_text(encoding="utf-8")), cached=True, dir=str(d))


def solve(case: dict, where: str = "winder", cache: bool = True, quiet: bool = False, background: bool = False,
          timeout_s: float = 3600.0) -> Result:
    """One call from a case to its results. Prints about ten lines (unless quiet) and returns a Result.

    where: "winder" (default) or "local". cache: an unchanged case returns at once from the cache.
    background: start the solve in a separate process and return at once ({"status": "running", "progress": file});
    call solve(case) again later to get the result.
    """
    t0 = time.time()
    c = normalise(case)
    key = cache_key(c, where)
    d = settings()["cache"] / key
    rj = d / "result.json"
    if cache and rj.exists():
        r = Result(json.loads(rj.read_text(encoding="utf-8")), cached=True, dir=str(d))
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
            change = 100.0 * (pkC["vm"] - pkB["vm"]) / pkC["vm"]
            converged = abs(change) <= c["tol_pct"]
            moved = float(np.linalg.norm(np.array(pkC["at"]) - np.array(pkB["at"])))
            conv = (f"{change:+.1f} % from local h {2 * hp:.3g} to {hp:.3g} mm -> "
                    + ("converged" if converged else f"NOT converged (over {c['tol_pct']:g} %): a sharp corner (singular), or set a smaller h_peak")
                    + (f"; the peak moved {moved:.2f} mm" if moved > R else ""))
        P, pk = passes[-1]
        mesh, frd = P["mesh"], P["frd"]
        fld = dict(nodes=mesh.nodes, tets=mesh.tets, body=mesh.body.astype(np.int8), disp=frd["DISP"].astype(np.float32),
                   stress=frd["STRESS"].astype(np.float32), vm=P["vm"].astype(np.float32))
        r = dict(status="ok", name=c["name"], key=key, where=where, n_nodes=len(mesh.nodes), n_elements=len(mesh.tets),
                 h=h0, h_at_peak=mesh.edge_len(pk["node"]), peak_vm=pk["vm"], peak_at=pk["at"], peak_body=pk["body"],
                 peak_material=pk["material"], allowable=pk["allowable"], u=pk["u"], clamp_skip=pk["skip"],
                 convergence=conv, converged=converged, change_pct=change,
                 peaks_by_pass=[dict(vm=q["vm"], at=q["at"], nodes=len(p_["mesh"].nodes)) for p_, q in passes],
                 max_disp=float(np.linalg.norm(frd["DISP"], axis=1).max()), applied=P["info"]["applied"],
                 reaction=[float(v) for v in np.sum(list(P["reac"].values()) or [[0, 0, 0]], axis=0)],
                 reactions=P["reac"], linear=not P["info"]["nonlinear"], n_solves=len(passes),
                 solve_s=sum(p_["run"]["secs"] for p_, _ in passes), mem_GB=max(p_["run"]["mem_GB"] for p_, _ in passes),
                 peak_cpress=None, max_penetration=None)
        if "CONTACT" in frd and frd["CONTACT"].shape[1] >= 4:
            fld["cpress"] = frd["CONTACT"][:, 3].astype(np.float32)
            fld["copen"] = frd["CONTACT"][:, 0].astype(np.float32)
            if np.isfinite(fld["cpress"]).any():
                i = int(np.nanargmax(fld["cpress"]))
                r.update(peak_cpress=float(fld["cpress"][i]), peak_cpress_at=[float(v) for v in mesh.nodes[i]],
                         max_penetration=float(max(0.0, -np.nanmin(fld["copen"]))))
        if "PEEQ" in frd:
            fld["peeq"] = frd["PEEQ"][:, 0].astype(np.float32)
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
