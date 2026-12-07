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

from .case import FEError, materials_of, settings
from .mesh import Mesh, faces_or_fail, traction_nodal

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


# ------------------------------------------------------------------------------------------------ input file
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
    node_cyl: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    for i, fx in enumerate(c["fix"]):
        nid = np.unique(mesh.bfaces[faces_or_fail(mesh, fx["on"], f"fix {i}")]) + 1
        b.write(f"*NSET, NSET=FIX{i}\n" + "\n".join(",".join(map(str, nid[j:j + 12])) for j in range(0, len(nid), 12)) + "\n")
        fix_sets.append(f"FIX{i}")
        if fx.get("cyl"):
            a = np.asarray(fx["cyl"][0], float)
            u_ax = np.asarray(fx["cyl"][1], float)
            u_ax = u_ax / np.linalg.norm(u_ax)
            bpt = a + u_ax
            b.write(f"*TRANSFORM, NSET=FIX{i}, TYPE=C\n" + ",".join(f"{v:.9g}" for v in (*a, *bpt)) + "\n")
            for n0 in nid - 1:
                node_cyl[int(n0)] = (a, u_ax)
        for d in fx["dofs"]:
            if fx.get("value", 0.0) == 0.0:
                b.write(f"*BOUNDARY\nFIX{i},{DOF[d]},{DOF[d]}\n")
            else:
                moving.append(f"FIX{i},{DOF[d]},{DOF[d]},{fx['value']:.9g}\n")

    for i, t in enumerate(c.get("ties", [])):
        na = np.unique(mesh.bfaces[faces_or_fail(mesh, t["a"], f"tie {i} a")]) + 1
        nb = np.unique(mesh.bfaces[faces_or_fail(mesh, t["b"], f"tie {i} b")]) + 1
        if np.intersect1d(na, nb).size:
            raise FEError(f"tie {i}: the two face sets share nodes; select faces on different bodies (body=0, body=1)")
        for d in t["dofs"]:
            terms = [(n, 1.0 / len(na)) for n in na] + [(n, -1.0 / len(nb)) for n in nb]
            b.write(f"*EQUATION\n{len(terms)}\n")
            for j in range(0, len(terms), 4):   # four terms (node, dof, coefficient) per line
                b.write(",".join(f"{n},{DOF[d]},{w:.12g}" for n, w in terms[j:j + 4]) + "\n")

    b.write("*STEP, INC=1000" + (", NLGEOM" if c["nlgeom"] else "") + "\n*STATIC, SOLVER=PARDISO\n")
    if nonlinear:
        b.write(f"{c['first_inc']:.6g},1.0\n")
    if moving:
        b.write("*BOUNDARY\n" + "".join(moving))
    applied = np.zeros(3)
    cload_global = np.zeros((len(mesh.nodes), 3), dtype=float)
    dl = []
    for i, ld in enumerate(c["loads"]):
        if "rot_inertia" in ld:
            ids, f = _rot_inertia_nodal(mesh, ld["rot_inertia"])
            applied += f.sum(0)
            cload_global[ids] += f
            continue
        fidx = faces_or_fail(mesh, ld["on"], f"load {i}")
        if "pressure" in ld:
            dl += [f"{e + 1},P{f},{ld['pressure']:.9g}\n" for e, f in zip(mesh.bf_elem[fidx], mesh.bf_face[fidx])]
            applied += -ld["pressure"] * (mesh.bf_normal[fidx] * mesh.bf_area[fidx, None]).sum(0)
            continue
        if "force" in ld:
            F = np.array(ld["force"], float)
            t = np.tile(F / mesh.bf_area[fidx].sum(), (len(fidx), 1))
        elif "bearing" in ld:
            F = np.array(ld["bearing"], float)
            fh = F / np.linalg.norm(F)
            n = mesh.bf_normal[fidx]
            p = np.clip(-(n @ fh), 0.0, None)
            t = -n * p[:, None]
            tot = (t * mesh.bf_area[fidx, None]).sum(0) @ fh
            if tot <= 0:
                raise FEError(f"load {i}: no face of the selection faces the bearing force {ld['bearing']}")
            t = t * (np.linalg.norm(F) / tot)
        else:
            raise FEError(f"load {i}: give 'force', 'pressure' or 'bearing'")
        ids, f = traction_nodal(mesh, fidx, t)
        applied += f.sum(0)
        cload_global[ids] += f
    cl = []
    for n_idx in np.nonzero(np.any(np.abs(cload_global) > 1e-12, axis=1))[0]:
        f_g = cload_global[n_idx]
        if int(n_idx) in node_cyl:
            a_orig, u_z = node_cyl[int(n_idx)]
            d_pt = mesh.nodes[n_idx] - a_orig
            r_vec = d_pt - (d_pt @ u_z) * u_z
            rn = float(np.linalg.norm(r_vec))
            if rn > 1e-12:
                e_r = r_vec / rn
                e_t = np.cross(u_z, e_r)
                f_out = np.array([f_g @ e_r, f_g @ e_t, f_g @ u_z], dtype=float)
            else:
                f_out = f_g
        else:
            f_out = f_g
        for d, v in enumerate(f_out):
            if abs(v) > 1e-12:
                cl.append(f"{n_idx + 1},{d + 1},{v:.9g}\n")
    if cl:
        b.write("*CLOAD\n" + "".join(cl))
    if dl:
        b.write("*DLOAD\n" + "".join(dl))
    b.write("*NODE FILE\nU\n*EL FILE\nS" + (",PEEQ" if any(m["plastic"] for m in mats) else "") + "\n")
    if c["contacts"]:
        b.write("*CONTACT FILE\nCDIS,CSTR\n")
    for s in fix_sets:
        b.write(f"*NODE PRINT, NSET={s}, TOTALS=ONLY\nRF\n")
    b.write("*END STEP\n")
    path.write_text(b.getvalue(), encoding="ascii", newline="\n")
    return dict(nonlinear=nonlinear, fix_sets=fix_sets, applied=[float(v) for v in applied])


# ------------------------------------------------------------------------------------------------ running ccx
_PS = r"""
$ErrorActionPreference='Stop'
$env:OMP_NUM_THREADS='{threads}'
$d='{dir}'
$sw=[Diagnostics.Stopwatch]::StartNew()
$p=Start-Process -FilePath '{ccx}' -ArgumentList '{job}' -WorkingDirectory $d -NoNewWindow -PassThru -RedirectStandardOutput "$d\{job}.log" -RedirectStandardError "$d\{job}.err"
$null=$p.Handle
$pk=0
while(-not $p.HasExited){{ try{{ $p.Refresh(); if($p.PeakWorkingSet64 -gt $pk){{$pk=$p.PeakWorkingSet64}} }}catch{{}}
  if($sw.Elapsed.TotalSeconds -gt {timeout}){{ $p.Kill(); Write-Output 'CCX_TIMEOUT'; exit 3 }}
  Start-Sleep -Milliseconds 150 }}
$p.WaitForExit()
Write-Output ("CCX_DONE {{0}} {{1}} {{2}}" -f $p.ExitCode,$pk,[int]($sw.Elapsed.TotalMilliseconds))
"""


def _run_local(exe: str, d: Path, job: str, threads: int, timeout_s: float) -> str:
    """Run ccx here; returns the same CCX_DONE / CCX_TIMEOUT line as the Winder script (exit, peak bytes, ms)."""
    import os

    import psutil
    t0 = time.time()
    with open(d / f"{job}.log", "w") as lo, open(d / f"{job}.err", "w") as le:
        p = subprocess.Popen([exe, job], cwd=str(d), stdout=lo, stderr=le, env=dict(os.environ, OMP_NUM_THREADS=str(threads)),
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        pk = 0
        try:
            ps = psutil.Process(p.pid)
            while p.poll() is None:
                try:
                    pk = max(pk, ps.memory_info().peak_wset if hasattr(ps.memory_info(), "peak_wset") else ps.memory_info().rss)
                except psutil.Error:
                    pass
                if time.time() - t0 > timeout_s:
                    p.kill()
                    return "CCX_TIMEOUT"
                time.sleep(0.1)
        except psutil.Error:
            p.wait()
    return f"CCX_DONE {p.returncode} {pk} {int((time.time() - t0) * 1000)}"


def _ps(script: str) -> list[str]:
    return ["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand",
            base64.b64encode(script.encode("utf-16-le")).decode()]


def _ssh(args: list[str], timeout: float) -> subprocess.CompletedProcess:
    s = settings()
    cmd = ["ssh", "-F", s["ssh_config"], "-o", "BatchMode=yes", "-o", "ConnectTimeout=12", s["ssh_host"], *args]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise FEError("Winder did not answer in time (ssh timed out): check it is on, or pass where='local'") from None
    if r.returncode == 255:
        raise FEError("Winder unreachable (ssh failed): check it is switched on and on the network, or pass where='local'")
    return r


def _scp(src: str, dst: str, timeout: float, cwd: Path) -> None:
    """Copy with scp. The local side is a bare file name in cwd: a drive letter ("C:") would read as a host name."""
    s = settings()
    try:
        r = subprocess.run(["scp", "-q", "-F", s["ssh_config"], "-o", "BatchMode=yes", "-o", "ConnectTimeout=12", src, dst],
                           capture_output=True, text=True, timeout=timeout, cwd=str(cwd))
    except subprocess.TimeoutExpired:
        raise FEError("Winder: the file copy timed out (check the network, or pass where='local')") from None
    if r.returncode != 0:
        why = next((ln for ln in r.stderr.splitlines() if ln.strip() and "key" not in ln.lower()), "no message")[:120]
        raise FEError(f"Winder: file copy failed ({why}); check Winder is on, or pass where='local'")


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
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        if time.time() - float(d.get("t", 0.0)) <= max_age_s:
            return d
    except (ValueError, OSError):
        return None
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
        if _runner_alive(45.0) is None:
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


def _run_winder_direct(inp: Path, timeout_s: float) -> tuple[str, subprocess.CompletedProcess | None]:
    """Run ccx directly on Winder via SSH/SCP (used outside sandbox or by winder_runner)."""
    s = settings()
    job, d = inp.stem, inp.parent
    rd = s["winder_jobs"] + "\\" + f"{job}_{int(time.time() * 1000) % 10**9}"
    if not rd.lower().startswith("c:\\px2work\\"):
        raise FEError("refusing to work outside C:\\PX2work on Winder")
    _check_job_dir(rd)
    r = _ssh([f'cmd /c mkdir "{rd}"'], 40)
    if r.returncode != 0:
        raise FEError(f"Winder: could not create the job folder ({r.stderr.strip()[:100]})")
    try:
        host = s["ssh_host"]
        _scp(inp.name, f"{host}:{rd.replace(chr(92), '/')}/", 600, d)
        r = _ssh(_ps(_PS.format(threads=s["threads_winder"], dir=rd, ccx=s["ccx_winder"], job=job,
                                timeout=int(timeout_s))), timeout_s + 60)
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


def run_ccx(inp: Path, where: str = "winder", timeout_s: float = 3600.0) -> dict:
    """Run ccx on <inp> (results next to it). where: "winder" (copy in, run, copy back, clean up) or "local".
    Returns {"secs", "mem_GB", "where"}; raises FEError with one line if the solve failed."""
    s = settings()
    job, d = inp.stem, inp.parent
    if where == "local":
        if not Path(s["ccx_local"]).exists():
            raise FEError(f"CalculiX not found at {s['ccx_local']} (set PX2_CCX, or pass where='winder')")
        out, r = _run_local(s["ccx_local"], d, job, s["threads_local"], timeout_s), None
    elif where == "winder":
        if _runner_alive() is not None:
            resp = _via_runner("solve", timeout_s + 120.0, inp_path=str(inp.resolve()), timeout_s=float(timeout_s))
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
    return dict(secs=int(m.group(3)) / 1000.0, mem_GB=int(m.group(2)) / 2**30, where=where)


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
