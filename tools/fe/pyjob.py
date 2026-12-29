"""tools/fe/pyjob.py: run one of the repo's Python FE scripts (the in-house PARDISO solves) on Winder, or here.

Why (audit 12-21, a09 F4): in-house solves such as docs/fe/resync1220/stations_midplate1221.py peak at about
4 GB and waited hours here for a memory window; Winder sits idle 85 % of the time.

    from tools.fe.pyjob import run_pyjob
    r = run_pyjob("docs/fe/resync1220/stations_midplate1221.py", ["--force"], peak_gb=3.93,
                  inputs=[cache / key / "result.json", cache / key / "fields.npz"],
                  outputs=[cache / "moving_midplate_v7", "docs/fe/fe_move/stations_midplateV2_station_summary.json"],
                  code_paths=["tools", "px2_twin", "docs/fe"])
    python -m tools.fe.pyjob docs/fe/x.py --force --peak-gb 3.93 --in <file> --out <path> --code docs/fe

What happens on Winder (through run2/coord/winder_runner.py, op "pyjob"):
  * the code is the worktree's committed HEAD (`git archive` of `code_paths` plus the script): uncommitted changes
    in those paths make the job run here instead, with one line saying so;
  * `inputs` (files under the FE cache or the worktree) go along with their SHA-256; Winder checks them before the
    script starts;
  * the script runs in the runner's own Python on Winder (numpy, scipy, pypardiso: run2/coord/winder_pyenv_setup.ps1)
    with the job folder's repo/ as working directory and `PX2_FE_CACHE` pointing at the job's fe_cache/: scripts
    must find the cache through `settings()["cache"]`, never a hard-coded path;
  * `outputs` (files or folders, again under the FE cache or the worktree) come back with their SHA-256, are checked,
    and land at the same paths a local run writes, so the result is the same files in the same format.
Here (`where="local"`, or Winder away, or the runner down): the script runs in this Python after the memory gate
(tools/fe/memgate.py) lets a job of `peak_gb` start.

peak_gb may be omitted once the script has run: its last measured peak (fe_cache/_pyjob_history.json) is used.
Returns {"where", "pc" (computer name), "secs", "mem_GB", "exit": 0, "log"}; raises FEError with one line if the job failed.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import uuid
from pathlib import Path

from .case import FEError, settings, this_pc

PX = Path("C:/PX2work")
SEG = r"[A-Za-z0-9_.\-]+"
REL_RE = re.compile(rf"^(repo|fe_cache)(/{SEG})+$")          # where a file lives in a job: repo/... or fe_cache/...
CODE_RE = re.compile(rf"^{SEG}(/{SEG})*$")
SCRIPT_RE = re.compile(rf"^(docs|tools|px2_twin)(/{SEG})*/{SEG}\.py$")
ARG_RE = re.compile(r"^[A-Za-z0-9_.=,:+\-/]{0,200}$")         # no space or quote: args pass through PowerShell
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
REQ_ID_RE = re.compile(r"^[A-Za-z0-9_\-]{1,64}$")
SHARED_CODE = "px2_twin/core/allowables.py"               # tools/fe/case.py reads the 7075-T6 yield there
LOG_NAMES = ("out_manifest.json", "pyjob.log", "pyjob.err")


# ------------------------------------------------------------------------------------------------ shared helpers
def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe_rel(rel: str, pattern: re.Pattern = REL_RE) -> str:
    rel = str(rel).replace("\\", "/")
    if not pattern.fullmatch(rel) or any(s in (".", "..") for s in rel.split("/")):
        raise FEError(f"pyjob: refused path {rel!r}")
    return rel


def map_local(path: str | Path, worktree: Path, cache_root: Path) -> str:
    """A local path (absolute, or relative to the worktree) -> its job path repo/... or fe_cache/..."""
    p = Path(path)
    p = (p if p.is_absolute() else worktree / p).resolve()
    for root, tag in ((cache_root.resolve(), "fe_cache"), (worktree.resolve(), "repo")):
        if p.is_relative_to(root) and p != root:
            return _safe_rel(f"{tag}/{p.relative_to(root).as_posix()}")
    raise FEError(f"pyjob: {p} is neither in the FE cache ({cache_root}) nor in the worktree ({worktree})")


def unmap(rel: str, worktree: Path, cache_root: Path) -> Path:
    """repo/... or fe_cache/... -> the local path a local run would write."""
    rel = _safe_rel(rel)
    tag, rest = rel.split("/", 1)
    root = (worktree if tag == "repo" else cache_root).resolve()
    out = (root / rest).resolve()
    if not out.is_relative_to(root):
        raise FEError(f"pyjob: refused path {rel!r}")
    return out


def _history_path(cache_root: Path) -> Path:
    return cache_root / "_pyjob_history.json"


def _history_key(script: str, args: list[str]) -> str:
    return " ".join([script, *args])


def read_history(cache_root: Path) -> dict:
    try:
        return json.loads(_history_path(cache_root).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def record_history(cache_root: Path, script: str, args: list[str], secs: float, mem_gb: float, where: str) -> None:
    h = read_history(cache_root)
    h[_history_key(script, args)] = {"secs": round(secs, 1), "peak_gb": round(mem_gb, 3), "where": where,
                                     "t": time.strftime("%Y-%m-%dT%H:%M:%S")}
    tmp = _history_path(cache_root).with_suffix(f".{os.getpid()}.tmp")
    try:
        tmp.write_text(json.dumps(h, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
        os.replace(tmp, _history_path(cache_root))
    except OSError:
        pass


def parse_done(out: str) -> tuple[int, float, float]:
    """'PYJOB_DONE <exit> <peak bytes> <ms>' -> (exit, mem_GB, secs). Raises FEError on any other line."""
    if "PYJOB_TIMEOUT" in out:
        raise FEError("pyjob: the script ran past its timeout and was stopped")
    m = re.search(r"PYJOB_BADINPUT (.*)", out)
    if m:
        raise FEError(f"pyjob: an input arrived damaged or missing on Winder ({m.group(1).strip()[:120]})")
    m = re.search(r"PYJOB_DONE (-?\d+) (\d+) (\d+)", out)
    if not m:
        raise FEError(f"pyjob: the script did not start ({(out or 'no output').strip().splitlines()[-1][:140]})")
    return int(m.group(1)), int(m.group(2)) / 2**30, int(m.group(3)) / 1000.0


# ------------------------------------------------------------------------------------------------ client
def _git(wt: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(wt), *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise FEError(f"pyjob: git {' '.join(args[:2])} failed ({r.stderr.strip()[:120]})")
    return r.stdout.strip()


def build_request(script: str, args: list[str], inputs, outputs, code_paths, worktree: Path, cache_root: Path,
                  peak_gb: float, expect_s: float | None, timeout_s: float) -> dict:
    """The runner request (op "pyjob"); raises FEError when a path or argument is refused."""
    script = _safe_rel(script, SCRIPT_RE)
    args = [str(a) for a in args]
    for a in args:
        if not ARG_RE.fullmatch(a):
            raise FEError(f"pyjob: argument {a!r} refused (letters, digits and _ . = , : + - / only)")
    code = sorted({_safe_rel(c, CODE_RE) for c in code_paths} | {script.rsplit("/", 1)[0], SHARED_CODE})
    ins = {}
    for p in inputs:
        lp = Path(p) if Path(p).is_absolute() else worktree / p
        if not lp.is_file():
            raise FEError(f"pyjob: input {lp} is not a file")
        ins[map_local(lp, worktree, cache_root)] = {"src": str(lp.resolve()), "sha256": sha256_file(lp)}
    outs = [map_local(p, worktree, cache_root) for p in outputs]
    if not outs:
        raise FEError("pyjob: name at least one output (file or folder) to bring back")
    return {"script": script, "args": args, "code_paths": code, "inputs": ins, "outputs": outs,
            "worktree": str(worktree.resolve()), "commit": _git(worktree, "rev-parse", "HEAD"),
            "peak_gb": float(peak_gb), "expect_s": float(expect_s) if expect_s else None,
            "timeout_s": float(timeout_s)}


def _winder_usable(req: dict, worktree: Path) -> str:
    """'' when the job can go to Winder, else the reason it runs here."""
    from . import ccx
    hb = ccx._runner_alive()
    if hb is None:
        return "the Winder runner is not running"
    if hb.get("winder_away") or not hb.get("winder_ok", True):
        return "Winder is away or not answering"
    dirty = _git(worktree, "status", "--porcelain", "--", *req["code_paths"])
    if dirty:
        return f"uncommitted changes in {', '.join(req['code_paths'])} (Winder runs the committed code)"
    return ""


def _run_here(script: str, args: list[str], worktree: Path, peak_gb: float, timeout_s: float, log: Path) -> dict:
    from .memgate import wait_for_memory
    import psutil
    print(f"pyjob: {script} here, {wait_for_memory(peak_gb)}", flush=True)
    log.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    pk = 0
    with open(log, "w", encoding="utf-8", newline="\n") as lf:
        p = subprocess.Popen([sys.executable, "-u", script, *args], cwd=str(worktree), stdout=lf, stderr=subprocess.STDOUT,
                             env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        try:
            ps = psutil.Process(p.pid)
            while p.poll() is None:
                # a venv's python.exe on Windows is a launcher: the interpreter is its child
                for q in [ps, *ps.children(recursive=True)]:
                    try:
                        mi = q.memory_info()
                        pk = max(pk, getattr(mi, "peak_wset", mi.rss))
                    except psutil.Error:
                        pass
                if time.time() - t0 > timeout_s:
                    for q in ps.children(recursive=True):
                        q.kill()
                    p.kill()
                    raise FEError(f"pyjob: {script} ran past {timeout_s:.0f} s here and was stopped; log: {log}")
                time.sleep(0.5)
        except psutil.Error:
            p.wait()
    return {"where": "local", "secs": time.time() - t0, "mem_GB": pk / 2**30, "exit": p.returncode, "log": str(log),
            "pc": this_pc()}


def run_pyjob(script: str, args=(), *, inputs=(), outputs=(), code_paths=("tools",), peak_gb: float | None = None,
              expect_s: float | None = None, timeout_s: float = 7200.0, where: str = "auto",
              worktree: str | Path | None = None) -> dict:
    """See the module docstring. where: "auto" (Winder when it can, else here), "winder" (no fallback) or "local"."""
    from . import ccx
    wt = Path(worktree) if worktree else Path(_git(Path.cwd(), "rev-parse", "--show-toplevel"))
    cache_root = Path(settings()["cache"])
    args = [str(a) for a in args]
    script = str(script).replace("\\", "/")
    hist = read_history(cache_root).get(_history_key(script, args), {})
    if peak_gb is None:
        if "peak_gb" not in hist:
            raise FEError("pyjob: declare peak_gb (the job's peak memory in GB) for its first run")
        peak_gb = float(hist["peak_gb"])
    expect_s = expect_s or hist.get("secs")
    req = build_request(script, args, inputs, outputs, code_paths, wt, cache_root, peak_gb, expect_s, timeout_s)
    log = cache_root / "_pyjobs" / f"{time.strftime('%Y%m%d_%H%M%S')}_{Path(script).stem}_{uuid.uuid4().hex[:6]}.log"
    why_here = "asked for" if where == "local" else _winder_usable(req, wt)
    if where == "winder" and why_here:
        raise FEError(f"pyjob: cannot run on Winder: {why_here}")
    res = None
    if not why_here:
        resp = ccx._via_runner("pyjob", timeout_s + 3720.0, **req)
        if resp.get("fallback_local"):
            why_here = resp.get("error") or "Winder away"
        elif not resp.get("ok"):
            raise FEError(resp.get("error") or "pyjob: Winder runner failed")
        else:
            code, mem, secs = parse_done(resp["out"])
            log.parent.mkdir(parents=True, exist_ok=True)
            log.write_text(resp.get("log_tail", ""), encoding="utf-8", newline="\n")
            res = {"where": "winder", "secs": secs, "mem_GB": mem, "exit": code, "log": str(log)}
            if pc := ccx.solved_by(resp["out"]):
                res["pc"] = pc
            missing = [o for o in req["outputs"] if o not in (resp.get("outputs_found") or [])]
            if code == 0 and missing:
                raise FEError(f"pyjob: {script} finished on Winder but produced no {', '.join(missing)}; log: {log}")
    if res is None:
        if where != "local":
            print(f"pyjob: running here: {why_here}", flush=True)
        res = _run_here(req["script"], args, wt, peak_gb, timeout_s, log)
    if res["exit"] != 0:
        raise FEError(f"pyjob: {script} failed on {res['where']} (exit {res['exit']}); log: {res['log']}")
    record_history(cache_root, script, args, res["secs"], res["mem_GB"], res["where"])
    return res


# ------------------------------------------------------------------------------------------------ Winder side
_PYJOB_PS = r"""
$ErrorActionPreference='Stop'
$d='{dir}'
Set-Location -LiteralPath $d
tar -xf job.tar
if($LASTEXITCODE -ne 0){{ Write-Output 'PYJOB_BADINPUT untar failed'; exit 4 }}
$m=Get-Content -Raw manifest.json | ConvertFrom-Json
foreach($q in $m.inputs.PSObject.Properties){{
  $f=Join-Path $d ($q.Name -replace '/','\')
  if(-not (Test-Path -LiteralPath $f -PathType Leaf)){{ Write-Output "PYJOB_BADINPUT missing $($q.Name)"; exit 4 }}
  if((Get-FileHash -Algorithm SHA256 -LiteralPath $f).Hash.ToLower() -ne $q.Value){{ Write-Output "PYJOB_BADINPUT hash $($q.Name)"; exit 4 }}
}}
New-Item -ItemType Directory -Force -Path "$d\fe_cache" | Out-Null
$env:OMP_NUM_THREADS='{threads}'; $env:MKL_NUM_THREADS='{threads}'; $env:PX2_FE_CACHE="$d\fe_cache"
$env:PYTHONPATH="$d\repo"; $env:PYTHONIOENCODING='utf-8'; $env:PX2_PYJOB='1'
$sw=[Diagnostics.Stopwatch]::StartNew()
$p=Start-Process -FilePath '{py}' -ArgumentList {argv} -WorkingDirectory "$d\repo" -NoNewWindow -PassThru -RedirectStandardOutput "$d\pyjob.log" -RedirectStandardError "$d\pyjob.err"
$null=$p.Handle
Set-Content -LiteralPath "$d\pid.txt" -Value $p.Id
# a venv's python.exe is a launcher that starts the real interpreter as its child: the peak is the larger of the two
$pk=0; $to=$false; $kid=$null; $n=0
while(-not $p.HasExited){{
  if(($kid -eq $null) -and ($n -lt 40)){{ $n++; $c=Get-CimInstance Win32_Process -Filter "ParentProcessId=$($p.Id)" | Select-Object -First 1
    if($c){{ try{{ $kid=Get-Process -Id $c.ProcessId }}catch{{}} }} }}
  foreach($q in @($p,$kid)){{ if($q){{ try{{ $q.Refresh(); if($q.PeakWorkingSet64 -gt $pk){{$pk=$q.PeakWorkingSet64}} }}catch{{}} }} }}
  if($sw.Elapsed.TotalSeconds -gt {timeout}){{ taskkill /PID $p.Id /T /F | Out-Null; $to=$true; break }}
  Start-Sleep -Milliseconds 500 }}
$p.WaitForExit()
$files=@{{}}
foreach($o in $m.outputs){{
  $f=Join-Path $d ($o -replace '/','\')
  if(Test-Path -LiteralPath $f -PathType Leaf){{ $items=@(Get-Item -LiteralPath $f) }}
  elseif(Test-Path -LiteralPath $f){{ $items=@(Get-ChildItem -LiteralPath $f -Recurse -File) }} else {{ $items=@() }}
  foreach($i in $items){{ $files[$i.FullName.Substring($d.Length+1).Replace('\','/')]=(Get-FileHash -Algorithm SHA256 -LiteralPath $i.FullName).Hash.ToLower() }}
}}
(@{{files=$files}} | ConvertTo-Json -Depth 4) | Out-File -Encoding ascii -LiteralPath "$d\out_manifest.json"
$pack=@('out_manifest.json','pyjob.log','pyjob.err') + @($files.Keys)
tar -czf "$d\out.tgz" -C $d @pack
if($to){{ Write-Output 'PYJOB_TIMEOUT'; exit 3 }}
Write-Output ("PYJOB_DONE {{0}} {{1}} {{2}} pc={{3}}" -f $p.ExitCode,$pk,[int]($sw.Elapsed.TotalMilliseconds),$env:COMPUTERNAME)
"""


def validate_request(req: dict, cache_root: Path) -> dict:
    """Check every field of a pyjob request before anything is copied or run (the runner calls this)."""
    wt = Path(str(req.get("worktree") or "")).resolve()
    if not (wt.is_relative_to(PX.resolve()) and (wt / ".git").exists()):
        raise FEError(f"pyjob: refused worktree {wt} (a git worktree under C:/PX2work only)")
    if not COMMIT_RE.fullmatch(str(req.get("commit") or "")):
        raise FEError("pyjob: refused commit (40 hex digits)")
    script = _safe_rel(req.get("script", ""), SCRIPT_RE)
    args = [str(a) for a in req.get("args") or []]
    if not all(ARG_RE.fullmatch(a) for a in args):
        raise FEError("pyjob: refused argument")
    code = [_safe_rel(c, CODE_RE) for c in req.get("code_paths") or []]
    ins = {}
    for rel, v in (req.get("inputs") or {}).items():
        src = Path(str(v["src"])).resolve()
        if unmap(rel, wt, cache_root) != src:
            raise FEError(f"pyjob: input {rel} does not match its source {src}")
        if not re.fullmatch(r"[0-9a-f]{64}", str(v.get("sha256", ""))):
            raise FEError(f"pyjob: input {rel} has no sha256")
        ins[_safe_rel(rel)] = {"src": src, "sha256": v["sha256"]}
    outs = [_safe_rel(o) for o in req.get("outputs") or []]
    if not outs:
        raise FEError("pyjob: no outputs named")
    t = max(10.0, min(7200.0, float(req.get("timeout_s", 7200.0))))
    return {"worktree": wt, "commit": req["commit"], "script": script, "args": args, "code_paths": code,
            "inputs": ins, "outputs": outs, "timeout_s": t}


def build_job_tar(job: dict, stage: Path) -> Path:
    """stage/job.tar = repo/<code at the commit> + the inputs + manifest.json (input hashes, outputs)."""
    tar_path = stage / "job.tar"
    r = subprocess.run(["git", "-C", str(job["worktree"]), "archive", "--format=tar", "--prefix=repo/", "-o",
                        str(tar_path), job["commit"], "--", *job["code_paths"]], capture_output=True, text=True)
    if r.returncode != 0:
        raise FEError(f"pyjob: git archive failed ({r.stderr.strip()[:120]})")
    with tarfile.open(tar_path, "r") as t:
        if f"repo/{job['script']}" not in t.getnames():
            raise FEError(f"pyjob: {job['script']} is not in commit {job['commit'][:10]}")
    for rel, v in job["inputs"].items():
        if sha256_file(v["src"]) != v["sha256"]:
            raise FEError(f"pyjob: input {rel} changed since the request was made")
    man = {"inputs": {rel: v["sha256"] for rel, v in job["inputs"].items()}, "outputs": job["outputs"]}
    (stage / "manifest.json").write_text(json.dumps(man), encoding="utf-8", newline="\n")
    with tarfile.open(tar_path, "a") as t:
        for rel, v in job["inputs"].items():
            t.add(str(v["src"]), arcname=rel, recursive=False)
        t.add(str(stage / "manifest.json"), arcname="manifest.json")
    return tar_path


def unpack_results(tgz: Path, stage: Path) -> dict:
    """Extract out.tgz into stage/out (regular files with safe names only) and check every file against
    out_manifest.json. Returns {rel: path in stage}; raises FEError on a missing or damaged file."""
    out = stage / "out"
    out.mkdir(exist_ok=True)
    with tarfile.open(tgz) as t:
        for m in t.getmembers():
            nm = m.name[2:] if m.name.startswith("./") else m.name
            if not m.isfile() or not (nm in LOG_NAMES or REL_RE.fullmatch(nm)) or ".." in nm.split("/"):
                continue
            dst = out / nm
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(t.extractfile(m).read())
    try:
        files = json.loads((out / "out_manifest.json").read_text(encoding="utf-8-sig")).get("files") or {}
    except (OSError, ValueError) as exc:
        raise FEError(f"pyjob: no readable output manifest from Winder ({exc})") from None
    got = {}
    for rel, sha in files.items():
        p = out / _safe_rel(rel)
        if not p.is_file() or sha256_file(p) != sha:
            raise FEError(f"pyjob: output {rel} arrived damaged or missing (checksum)")
        got[rel] = p
    return got


def place_results(got: dict, job: dict, cache_root: Path) -> list[str]:
    """Move checked outputs to the paths a local run writes; returns the local paths."""
    placed = []
    for rel, p in sorted(got.items()):
        dst = unmap(rel, job["worktree"], cache_root)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(p), str(dst))
        placed.append(str(dst))
    return placed


def outputs_found(got: dict, outputs: list[str]) -> list[str]:
    """Which requested outputs (file or folder) came back with at least one file."""
    return [o for o in outputs if any(r == o or r.startswith(o + "/") for r in got)]


def _remove_stage(stage: Path, cache_root: Path) -> None:
    """Remove one staging folder this module made: <cache>/_pyjobs/<req id>, checked before the delete."""
    base = (cache_root / "_pyjobs").resolve()
    st = stage.resolve()
    if st.parent == base and REQ_ID_RE.fullmatch(st.name):
        shutil.rmtree(st, ignore_errors=True)


def kill_on_winder(rd: str) -> str:
    """Stop the job's own Python on Winder by the pid it wrote (nothing else is stopped, nothing deleted)."""
    from . import ccx
    rd = ccx._check_job_dir(rd)
    try:
        r = ccx._ssh(ccx._ps(f"taskkill /PID ([int](Get-Content -LiteralPath '{rd}\\pid.txt')) /T /F"), 40)
        return (r.stdout or r.stderr or "stopped").strip()[:160]
    except FEError as exc:
        return f"kill failed: {exc}"


def run_on_winder(req_id: str, req: dict, threads: int, on_started=None) -> dict:
    """The runner's pyjob op: validate, pack, copy, run, copy back, check, place. Returns the response dict."""
    from . import ccx
    s = settings()
    cache_root = Path(s["cache"])
    job = validate_request(req, cache_root)
    if not REQ_ID_RE.fullmatch(req_id):
        raise FEError("pyjob: bad request id")
    stage = cache_root / "_pyjobs" / req_id
    stage.mkdir(parents=True, exist_ok=True)
    rd = ccx._check_job_dir(s["winder_jobs"] + "\\" + f"pyjob_{req_id[-24:]}")
    host = s["ssh_host"]
    try:
        build_job_tar(job, stage)
        r = ccx._ssh([f'cmd /c mkdir "{rd}"'], 40)
        if r.returncode != 0:
            raise FEError(f"Winder: could not create the job folder ({r.stderr.strip()[:100]})")
        try:
            ccx._scp("job.tar", f"{host}:{rd.replace(chr(92), '/')}/", 900, stage)
            if on_started:
                on_started(rd)
            argv = "@(" + ",".join(f"'{a}'" for a in ["-u", job["script"], *job["args"]]) + ")"
            r = ccx._ssh(ccx._ps(_PYJOB_PS.format(dir=rd, py=s["py_winder"], argv=argv, threads=int(threads),
                                                  timeout=int(job["timeout_s"]))), job["timeout_s"] + 300)
            out = (r.stdout or "").strip()
            if "PYJOB_BADINPUT" in out or not re.search(r"PYJOB_(DONE|TIMEOUT)", out):
                return {"ok": True, "out": out or (r.stderr or "").strip()[-300:]}
            ccx._scp(f"{host}:{rd.replace(chr(92), '/')}/out.tgz", "out.tgz", 1800, stage)
        finally:
            try:
                ccx.remote_rmdir(rd)
            except FEError:
                pass
        got = unpack_results(stage / "out.tgz", stage)
        log = stage / "out" / "pyjob.log"
        err = stage / "out" / "pyjob.err"
        tail = "\n".join((log.read_text(encoding="utf-8", errors="replace") if log.exists() else "").splitlines()[-60:])
        etail = "\n".join((err.read_text(encoding="utf-8", errors="replace") if err.exists() else "").splitlines()[-30:])
        found = outputs_found(got, job["outputs"])
        placed = place_results(got, job, cache_root) if "PYJOB_DONE 0 " in out else []
        return {"ok": True, "out": out, "outputs_found": found, "placed": placed,
                "log_tail": tail + ("\n--- stderr ---\n" + etail if etail.strip() else "")}
    finally:
        _remove_stage(stage, cache_root)


# ------------------------------------------------------------------------------------------------ command line
def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="python -m tools.fe.pyjob", description=__doc__.split("\n")[0])
    ap.add_argument("script")
    ap.add_argument("--peak-gb", type=float, default=None)
    ap.add_argument("--expect-s", type=float, default=None)
    ap.add_argument("--in", dest="inputs", action="append", default=[])
    ap.add_argument("--out", dest="outputs", action="append", default=[])
    ap.add_argument("--code", dest="code", action="append", default=["tools"])
    ap.add_argument("--where", choices=("auto", "winder", "local"), default="auto")
    ap.add_argument("--timeout", type=float, default=7200.0)
    a, rest = ap.parse_known_args(argv)
    try:
        r = run_pyjob(a.script, rest, inputs=a.inputs, outputs=a.outputs, code_paths=a.code, peak_gb=a.peak_gb,
                      expect_s=a.expect_s, timeout_s=a.timeout, where=a.where)
    except FEError as exc:
        print(exc)
        return 1
    print(json.dumps(r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
