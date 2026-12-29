"""Call Winder's SolidWorks 2025 MCP (GG-SolidWorks-MCP behind mcp-proxy) from this PC, through the SSH tunnel.

Route: this PC 127.0.0.1:8793 -> SSH tunnel -> Winder 127.0.0.1:8792/mcp (streamable HTTP). The Host header must be
127.0.0.1 or localhost (Winder answers 421 to any other name). Tools: sw_ping, sw_run_script, sw_job_result, sw_tree,
sw_screenshot, sw_api_lookup, same semantics as the local SolidWorks MCP. sw_run_script runs Python inside the MCP
server ON WINDER: every file operation in a script happens on Winder's disk.

Needs mcp v2. Run it with the GG-SolidWorks-MCP venv python:
    C:/Users/gabri/Documents/GitHub/GG-SolidWorks-MCP/sw2025/.venv/Scripts/python.exe C:/PX2work/main/run2/coord/winder_sw.py ...

Commands
    winder_sw.py sw_ping
    winder_sw.py sw_run_script --script job.py [--slow] [--max-wait 3600]
    winder_sw.py sw_run_script --args-file args.json          (any tool: JSON object of its arguments)
    winder_sw.py sw_api_lookup --args '{"interface": "IModelDocExtension", "contains": "Save"}'
    winder_sw.py sw_screenshot --out shot.png
    winder_sw.py sw_run_script --script check.py --read-only  (refuses any save or edit call; see READ-ONLY below)
    winder_sw.py mcp-config --out winder_mcp.json             (native HTTP MCP entry for a session; see NATIVE below)
    winder_sw.py check  Components/LeftCam.SLDPRT ...         (SHA-256 here vs Winder's OneDrive\\PX2, no copy)
    winder_sw.py job-copy CAM-FLOOR Components/LeftCam.SLDPRT ...
    winder_sw.py fetch CAM-FLOOR out/result.json  C:/PX2work/wt2/wN/docs/cam_floor/  [-r]

Rules (Gabriel 12-20, run2/coord/README.md "SolidWorks on Winder"):
  - Work only on copies in C:/PX2work/sw_jobs/<TASK-ID>/ on Winder, made by `job-copy`. It checks first that every
    source file on Winder's OneDrive\\PX2 has the same SHA-256 as this PC's C:/Users/gabri/OneDrive/PX2; any difference
    (OneDrive lag) stops it with nothing copied.
  - Never open or save a file inside Winder's OneDrive\\PX2. A script that names OneDrive is refused here.
  - Results come back with `fetch` (scp with run2_state/winder/ssh_config) into the task worktree.
  - No deletes on Winder except files the task created inside its own sw_jobs/<TASK-ID>/ folder.

READ-ONLY (Gabriel 12-21, answer 4: Winder's SolidWorks for read-only CAD checks, measure and read back, never save;
edits and saves on this PC only). `--read-only`, or WINDER_SW_READ_ONLY=1 in the environment (the orchestrator sets it
for a read-lane task, so the worker cannot drop it), refuses before sending any script that contains a save call
(Save*, SaveAs*, save_verified, backup_zip), an edit call (dimension, feature, sketch, mate, component, material,
rename, suppress, delete, rebuild, pose: see READ_ONLY_DENY) or exec/eval. It is a guard against mistakes, not
against a determined script; job-copy / check (this tool's own copy code) still work.

DRAFT (Gabriel 12-22: Winder's SolidWorks may edit COPIES of his parts; the final change and save in his CAD stay on
this PC). WINDER_SW_DRAFT=<TASK-ID> in the environment (set by the orchestrator for a needs_sw "draft" task): a script
that edits or saves runs only when every absolute path it names is in that task's sw_jobs folder and it uses no exec /
eval / home-folder lookup. Every script, edits or not, is refused while a document from Winder's OneDrive is open there,
and fails if it made SolidWorks load one (a reference of the copy). The CAD files of Winder's OneDrive\\PX2 are
compared (size, time) before and after: any change fails the script. A server with sw_guard also refuses the save itself
(SWMCP_DENY_PATHS while the script runs). job-copy and fetch work as before.

Failures: a script that raised comes back as text ("--- ERREUR ---" + traceback, or "ERREUR :" from the tool) without
the MCP isError flag (8 of 39 failed CAM-FLOOR scripts exited 0 on 12-20). `script_error(text)` finds it and the
call raises WinderError(code 4): exit 4 with the traceback on stderr. A structured result (GG-SolidWorks-MCP envelope,
{"ok": false, ...}) is read the same way, and its state/job_id drive the polling.

NATIVE: `mcp-config` writes the session MCP entry {"type": "http", "url": "http://127.0.0.1:<local tunnel port>/mcp"}
named solidworks_winder, for `claude --mcp-config`: one persistent session instead of a new process and MCP session
per call (6.5 s per ping through this script against 0.6 s locally). Only the loopback end of the tunnel goes in it;
the tunnel itself comes from run2_state/winder/ssh_config. A native entry bypasses this script's OneDrive refusal
and READ-ONLY guard: give it to a task only once Winder's MCP enforces them itself (GG-SolidWorks-MCP deny-paths /
read-only settings); until then read-lane tasks use this script.

Exit codes: 0 ok, 2 tunnel down, 3 Winder MCP not answering, 4 tool or script error, 5 hash mismatch / refused,
6 scp failed.
Importable: call(tool, args), run_script(code), check(rels), job_copy(task, rels), fetch(task, rel, dest),
read_only_violations(code), script_error(text), mcp_config().
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import time

HOST, PORT = "127.0.0.1", int(os.environ.get("WINDER_SW_PORT", "8793"))     # loopback end of the SSH tunnel
URL = f"http://{HOST}:{PORT}/mcp"
SSH_CONFIG = "C:/PX2work/run2_state/winder/ssh_config"
TUNNEL_CMD = (f"ssh -F {SSH_CONFIG} -o BatchMode=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -N "
              f"-L 127.0.0.1:{PORT}:127.0.0.1:8792 winder")
LOCAL_CAD = "C:/Users/gabri/OneDrive/PX2"
WINDER_JOBS = "C:/PX2work/sw_jobs"
POLL_S = 50                      # per call; the server's own default (its bridge cuts near 80-140 s)
JOB_RE = re.compile(r"^\[t\S*che (\d+)\]")          # "[tâche N] ... sw_job_result(N) pour la suite."
TASK_RE = re.compile(r"^[A-Z0-9][A-Z0-9_.-]{0,63}$")

TOOLS = ("sw_ping", "sw_run_script", "sw_job_result", "sw_tree", "sw_screenshot", "sw_api_lookup")
ENV_READ_ONLY = "WINDER_SW_READ_ONLY"
ENV_DRAFT = "WINDER_SW_DRAFT"

# Calls a read-only check never makes. Matched as `name(` (methods and toolbox functions) or as a quoted name
# (getattr), case-sensitive like the COM API. SaveBMP (a picture) and GetSaveFlag (a read) are allowed, and so are
# sweep() (restores and verifies, no rebuild) and reload(), as in GG-SolidWorks-MCP's own read-only mode
# (SWMCP_READONLY=1), which Winder's server should also run with.
READ_ONLY_CALLS = (
    r"Save(?!BMP)\w*", r"SaveAs\w*", "save_verified", "save_watched", "watch_places", "backup_zip", r"SaveToFile\w*",
    r"ForceRebuild\d*", r"EditRebuild\d*", r"Rebuild\w*",
    r"SetSystemValue\d*", r"SetValue\d*", "set_dim", r"SetMaterialPropertyName\d*", r"SetUserPreference\w*",
    r"Feature(?:Extrusion|Cut|Fillet|Chamfer|Revolve|Sweep|Loft|Shell)\w*", r"Insert\w+", r"Create\w*Feature\w*",
    r"EditSketch\w*", r"EditFeature\w*", r"ModifyDefinition\w*", r"EditSuppress\w*", r"EditUnsuppress\w*",
    r"EditDelete\w*", r"DeleteSelection\w*", r"Delete\w*Feature\w*", r"AddMate\w*", r"AddComponent\w*",
    r"ReplaceComponents\w*", r"ReplaceReferencedDocument\w*", r"BreakAllExternalFileReferences\w*",
    r"SketchManager", r"FeatureManager", r"Add(?:Dimension|Relation)\w*", r"Create(?:Line|Arc|Circle|Spline)\w*",
    "sketch_define", "fillet_reapply", "fillet", "cut_extrude", "boss_extrude", "rename", "save_dirty", "export_step",
    r"SetSuppression\w*", r"Rename\w*", r"Move\w*Component\w*", r"exec", r"eval", r"__import__",
)
READ_ONLY_ASSIGN = ("SystemValue", "Transform2", "Name", "Name2", "MaterialPropertyName", "Suppressed")
READ_ONLY_QUOTED = (r"Save(?!BMP)\w*", r"SetSystemValue\d*", r"EditRebuild\d*", r"ForceRebuild\d*")
READ_ONLY_DENY = re.compile(
    r"(?<!\w)(?:" + "|".join(READ_ONLY_CALLS) + r")\s*\(|"                   # foo(  or  doc.Foo(
    r"[\"'](?:" + "|".join(READ_ONLY_QUOTED) + r")[\"']|"                    # getattr(doc, "Save3")
    r"\.(?:" + "|".join(READ_ONLY_ASSIGN) + r")\s*=(?!=)")                  # x.SystemValue = ...
ERR_MARKERS = ("--- ERREUR ---",)          # the server's marker for an uncaught exception in a script


class WinderError(RuntimeError):
    def __init__(self, msg: str, code: int):
        super().__init__(msg)
        self.code = code


def read_only_violations(code: str) -> list[str]:
    """Save or edit calls in a script (empty list: allowed in the read-only lane). Comments are ignored."""
    hits = []
    for n, line in enumerate(code.splitlines(), 1):
        bare = line.split("#", 1)[0]
        for m in READ_ONLY_DENY.finditer(bare):
            hits.append(f"line {n}: {m.group(0).strip()}")
    return hits


ABS_PATH = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/][^\"'\n]*|(?<=[\"'])(?:\\\\|//)[^\"'\n]+")
DRAFT_DENY = re.compile(r"(?<!\w)(?:exec|eval|__import__|expanduser|expandvars|chdir)\s*\(|USERPROFILE|HOMEPATH|(?<!\w)~[\\/]")


def draft_violations(code: str, task: str) -> list[str]:
    """Why an editing script may not run in the draft lane (empty: allowed). A script that only reads is not limited."""
    if not read_only_violations(code):
        return []
    job, hits = f"{WINDER_JOBS}/{task}/".lower(), []
    for n, line in enumerate(code.splitlines(), 1):
        hits += [f"line {n}: {m.group(0).strip()}" for m in DRAFT_DENY.finditer(line)]
        for m in ABS_PATH.finditer(line):
            path = re.sub(r"[\\/]+", "/", m.group(0)).lower()
            if ".." in path.split("/") or not (path.rstrip("/") + "/").startswith(job):
                hits.append(f"line {n}: path outside {WINDER_JOBS}/{task}/")
    return hits


_DRAFT_WRAP = r'''
import os as _os
_cloud = _os.path.join(_os.path.expanduser("~"), "One" + "Drive")
def _paths():
    out = []
    for _d in (swApp.GetDocuments() or ()):
        _p = getattr(_d, "GetPathName", "")
        out.append(str(_p() if callable(_p) else _p))
    return out
def _cad():
    r = {}
    for _b, _dirs, _fs in _os.walk(_os.path.join(_cloud, "PX2")):
        for _f in _fs:
            if _f.lower().endswith((".sldprt", ".sldasm", ".slddrw")) and not _f.startswith("~"):
                _s = _os.stat(_os.path.join(_b, _f))
                r[_os.path.join(_b, _f)] = (_s.st_size, _s.st_mtime_ns)
    return r
if any(("one" + "drive") in _p.lower() for _p in _paths()):
    raise RuntimeError("draft refused: a document from Winder's cloud folder is open in SolidWorks there (Gabriel may be using it)")
_before = _cad()
_old = _os.environ.get("SWMCP_DENY_PATHS")
_os.environ["SWMCP_DENY_PATHS"] = _cloud + (_os.pathsep + _old if _old else "")     # servers that have sw_guard
try:
    exec(compile(%(code)r, "<draft script>", "exec"), globals())
finally:
    if _old is None:
        _os.environ.pop("SWMCP_DENY_PATHS", None)
    else:
        _os.environ["SWMCP_DENY_PATHS"] = _old
    _now = _cad()
    _diff = sorted(_os.path.basename(k) for k in set(_before) | set(_now) if _before.get(k) != _now.get(k))
    _loaded = [_os.path.basename(_p) for _p in _paths() if ("one" + "drive") in _p.lower()]
    if _loaded and not _diff:
        raise RuntimeError("draft: SolidWorks loaded " + ", ".join(_loaded[:8]) + " from Gabriel's folder on Winder (a "
                           "reference of the copy). Nothing was changed there; close it and job-copy that file too")
    if _diff:
        raise RuntimeError("DRAFT CHANGED GABRIEL'S CAD FOLDER ON WINDER (or it synced meanwhile), stop and park: " + ", ".join(_diff[:8]))
'''


def script_error(text: str) -> str:
    """The error in a tool result that came back without isError, or "": a traceback, the tool's "ERREUR :" text,
    or a structured envelope with ok false."""
    t = (text or "").strip()
    if t.startswith("{"):
        try:
            env = json.loads(t)
            if isinstance(env, dict) and env.get("ok") is False:
                err = env.get("error") or {}
                return f"{err.get('kind', 'error')}: {err.get('message', '')} {err.get('hint', '')}".strip()
        except ValueError:
            pass
    if t.startswith("ERREUR :"):
        return t.splitlines()[-1] if t.splitlines() else t
    for mk in ERR_MARKERS:
        if mk in t:
            tail = [x for x in t[t.index(mk):].splitlines() if x.strip()]
            return tail[-1] if tail else mk
    return ""


def _job_of(text: str) -> int | None:
    """Job id when the result says the script went to the background (French text today, or the envelope)."""
    t = (text or "").strip()
    if t.startswith("{"):
        try:
            env = json.loads(t)
            if isinstance(env, dict) and env.get("state") in ("running", "queued") and env.get("job_id"):
                return int(env["job_id"])
        except ValueError:
            pass
    m = JOB_RE.match(t)
    return int(m.group(1)) if m and "sw_job_result" in t else None


def mcp_config(name: str = "solidworks_winder") -> dict:
    """The native HTTP MCP entry for a session's --mcp-config (see NATIVE in the module docstring)."""
    return {"mcpServers": {name: {"type": "http", "url": URL}}}


def tunnel_up() -> bool:
    try:
        with socket.create_connection((HOST, PORT), timeout=3):
            return True
    except OSError:
        return False


def _down_msg() -> str:
    return (f"Winder tunnel is down (nothing listens on {HOST}:{PORT}). The coordinator keeps it open; to reopen it:\n"
            f"  {TUNNEL_CMD}\n(run it in the background; a worker that cannot reopen it parks needs_human)")


def _flatten(tree: BaseException) -> list[BaseException]:
    subs = getattr(tree, "exceptions", None)
    if not subs:
        return [tree]
    out: list[BaseException] = []
    for e in subs:
        out += _flatten(e)
    return out


async def _acall(tool: str, args: dict, max_wait: float, out_png: str = "") -> tuple[str, bool]:
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    texts: list[str] = []
    is_err = False
    async with streamable_http_client(URL) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            t0 = time.monotonic()
            res = await s.call_tool(tool, args)
            while True:
                chunk = []
                for c in res.content:
                    if getattr(c, "type", "") == "image":
                        import base64
                        path = out_png or f"winder_{tool}_{time.strftime('%Y%m%d_%H%M%S')}.png"
                        with open(path, "wb") as f:
                            f.write(base64.b64decode(c.data))
                        chunk.append(f"[image saved: {os.path.abspath(path)}]")
                    elif hasattr(c, "text"):
                        chunk.append(c.text)
                is_err = is_err or bool(getattr(res, "isError", False))
                text = "\n".join(chunk)
                jid = _job_of(text) if tool != "sw_job_result" or args.get("job_id") else None
                if jid is None:
                    texts.append(text)
                    break
                if time.monotonic() - t0 > max_wait:
                    texts.append(text + f"\n[winder_sw: still running after {max_wait:.0f} s; follow it with "
                                        f"`winder_sw.py sw_job_result --args '{{\"job_id\": {jid}}}'`]")
                    break
                print(f"[winder_sw: job {jid} running, {time.monotonic() - t0:.0f} s]", file=sys.stderr, flush=True)
                res = await s.call_tool("sw_job_result", {"job_id": jid, "wait_s": POLL_S})
    return "\n".join(texts), is_err


def read_only_forced() -> bool:
    return os.environ.get(ENV_READ_ONLY, "") not in ("", "0")


def call(tool: str, args: dict | None = None, max_wait: float = 3600, out_png: str = "",
         read_only: bool = False) -> str:
    """Call one tool on Winder; polls sw_job_result until a long job ends (or max_wait). Raises WinderError: code 4
    when the tool or the script failed (traceback or error text in the result, or isError), 5 when refused here."""
    if tool not in TOOLS:
        raise WinderError(f"unknown tool {tool!r}; tools: {', '.join(TOOLS)}", 5)
    args = dict(args or {})
    if tool == "sw_run_script":
        code = args.get("code", "")
        internal = bool(args.get("_internal", False))
        if "onedrive" in code.lower() and not internal:
            raise WinderError("refused: the script names OneDrive. Never open or save inside Winder's OneDrive\\PX2; "
                              "copy with `winder_sw.py job-copy` and work in C:/PX2work/sw_jobs/<TASK-ID>/.", 5)
        if (read_only or read_only_forced()) and not internal:
            bad = read_only_violations(code)
            if bad:
                raise WinderError("refused (read-only lane: checks on Winder never save or edit; edits and saves are "
                                  "done on this PC's SolidWorks): " + "; ".join(bad[:10]), 5)
        task = os.environ.get(ENV_DRAFT, "")
        if task and not internal:       # every script: a copy, a delete or a joined path has no telltale call (12-22)
            bad = draft_violations(code, task) if TASK_RE.match(task) else [f"bad task id {task!r}"]
            if bad:
                raise WinderError(f"refused (draft lane: edits only on copies in {WINDER_JOBS}/{task}/): "
                                  + "; ".join(bad[:10]), 5)
            args["code"] = _DRAFT_WRAP % {"code": code}
        args.setdefault("wait_s", POLL_S)
    args.pop("_internal", None)
    if tool in ("sw_job_result", "sw_tree"):
        args.setdefault("wait_s", POLL_S)
    if not tunnel_up():
        raise WinderError(_down_msg(), 2)
    try:
        text, is_err = asyncio.run(_acall(tool, args, max_wait, out_png))
    except Exception as e:                       # noqa: BLE001 - connection errors arrive as exception groups
        leaves = "; ".join(f"{type(x).__name__}: {x}" for x in _flatten(e))[:600]
        if not tunnel_up():
            raise WinderError(_down_msg(), 2) from e
        raise WinderError("the tunnel is up but Winder's MCP did not answer (" + leaves + ").\nOn Winder the console "
                          "window 'SolidWorks MCP bridge 127.0.0.1:8792 - leave open' must be running, with SolidWorks "
                          "open in Gabriel's session. Park needs_human; never fall back to the local SolidWorks.", 3) from e
    if is_err:
        raise WinderError(text, 4)
    if tool in ("sw_run_script", "sw_job_result", "sw_tree"):
        err = script_error(text)
        if err:
            raise WinderError(f"the script failed on Winder: {err}\n{text[-3000:]}", 4)
    return text


def run_script(code: str, fast: bool = True, max_wait: float = 3600, read_only: bool = False) -> str:
    return call("sw_run_script", {"code": code, "fast": fast}, max_wait=max_wait, read_only=read_only)


# ---------------------------------------------------------------- job folders
def _norm_rel(rel: str) -> str:
    r = rel.replace("\\", "/").strip("/")
    if not r or re.match(r"^[A-Za-z]:", r) or any(p in ("..", "") for p in r.split("/")):
        raise WinderError(f"refused path {rel!r}: give a relative path (no drive, no '..')", 5)
    return r


def _sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


_REMOTE = r'''
import os, hashlib, json, shutil
SPEC = json.loads(%(spec)r)
root = os.path.expanduser("~/" + "One" + "Drive/PX2")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
rows, bad = [], 0
for rel, want in SPEC["files"]:
    p = os.path.join(root, *rel.split("/"))
    got = sha(p) if os.path.isfile(p) else None
    ok = got == want
    bad += not ok
    rows.append({"rel": rel, "winder": got, "here": want, "same": ok})
res = {"files": rows, "copied": [], "skipped": []}
if SPEC["task"] and not bad:
    job = SPEC["jobs"] + "/" + SPEC["task"]
    for rel, want in SPEC["files"]:
        dst = job + "/" + rel
        if os.path.isfile(dst):
            if sha(dst) == want:
                res["skipped"].append(rel)
                continue
            res["refused"] = rel + ": a different file is already in the job folder (the task's edited copy?); not overwritten"
            break
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(root, *rel.split("/")), dst)
        if sha(dst) != want:
            res["refused"] = rel + ": copy hash differs from source"
            break
        res["copied"].append(dst)
    res["job_dir"] = job
print("WINDER_JSON " + json.dumps(res))
'''


def script_stdout(text: str) -> str:
    """What the script printed: the text itself (older server) or the "stdout" of the JSON answer (since 12-22)."""
    try:
        d = json.loads(text)
    except ValueError:
        return text
    return str(d.get("stdout") or "") if isinstance(d, dict) and "stdout" in d else text


def _remote(task: str, rels: list[str]) -> dict:
    files = []
    for rel in rels:
        r = _norm_rel(rel)
        lp = os.path.join(LOCAL_CAD, *r.split("/"))
        if not os.path.isfile(lp):
            raise WinderError(f"{r}: not a file in this PC's {LOCAL_CAD}", 5)
        files.append([r, _sha(lp)])
    code = _REMOTE % {"spec": json.dumps({"task": task, "jobs": WINDER_JOBS, "files": files})}
    out = script_stdout(call("sw_run_script", {"code": code, "fast": True, "_internal": True}, max_wait=1800))
    m = re.search(r"WINDER_JSON (\{.*\})", out)
    if not m:
        raise WinderError("no result from the Winder script:\n" + out, 4)
    return json.loads(m.group(1))


def check(rels: list[str]) -> dict:
    """SHA-256 of each file here vs on Winder's OneDrive\\PX2 (read-only)."""
    return _remote("", rels)


def job_copy(task: str, rels: list[str], sub: str = "") -> dict:
    """Hash-check, then copy into C:/PX2work/sw_jobs/<task>/[<sub>/]<rel> on Winder (`sub`: a fresh folder per attempt,
    tools/cad_rehearse.py). Raises WinderError(5) on any mismatch."""
    if not TASK_RE.match(task):
        raise WinderError(f"bad task id {task!r}", 5)
    res = _remote(f"{task}/{_norm_rel(sub)}" if sub else task, rels)
    diff = [r["rel"] for r in res["files"] if not r["same"]]
    if diff:
        raise WinderError("hash mismatch, nothing copied (OneDrive lag on Winder, or the file changed here): "
                          + ", ".join(diff) + "\n" + json.dumps(res["files"], indent=1), 5)
    if res.get("refused"):
        raise WinderError("refused: " + res["refused"] + "\n" + json.dumps(res, indent=1), 5)
    return res


def fetch(task: str, rel: str, dest: str, recursive: bool = False) -> str:
    """scp C:/PX2work/sw_jobs/<task>/<rel> from Winder to dest on this PC."""
    if not TASK_RE.match(task):
        raise WinderError(f"bad task id {task!r}", 5)
    r = _norm_rel(rel)
    src = f"winder:{WINDER_JOBS}/{task}/{r}"
    cmd = ["scp", "-F", SSH_CONFIG, "-o", "BatchMode=yes"] + (["-r"] if recursive else []) + [src, dest]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if p.returncode:
        raise WinderError(f"scp failed (rc {p.returncode}): {p.stderr.strip()[-800:]}", 6)
    return f"fetched {WINDER_JOBS}/{task}/{r} -> {os.path.abspath(dest)}"


# ---------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:                            # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", help=f"a tool ({', '.join(TOOLS)}) or check / job-copy / fetch / mcp-config")
    ap.add_argument("rest", nargs="*", help="check: files; job-copy: TASK files; fetch: TASK remote_rel dest")
    ap.add_argument("--args", default="", help="tool arguments as a JSON object")
    ap.add_argument("--args-file", default="", help="tool arguments from a JSON file")
    ap.add_argument("--script", default="", help="sw_run_script: Python file to run on Winder")
    ap.add_argument("--slow", action="store_true", help="sw_run_script with fast=False (screen updates)")
    ap.add_argument("--max-wait", type=float, default=3600, help="seconds to keep polling a long job")
    ap.add_argument("--out", default="", help="sw_screenshot: PNG path")
    ap.add_argument("-r", action="store_true", help="fetch: a folder")
    ap.add_argument("--read-only", action="store_true", help="sw_run_script: refuse save and edit calls (also "
                                                              f"forced by {ENV_READ_ONLY}=1)")
    a = ap.parse_args(argv)
    try:
        if a.command == "check":
            res = check(a.rest)
            print(json.dumps(res["files"], indent=1))
            return 0 if all(r["same"] for r in res["files"]) else 5
        if a.command == "job-copy":
            if len(a.rest) < 2:
                ap.error("job-copy TASK-ID file [file ...]")
            print(json.dumps(job_copy(a.rest[0], a.rest[1:]), indent=1))
            return 0
        if a.command == "mcp-config":
            text = json.dumps(mcp_config(), indent=1)
            if a.out:
                with open(a.out, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text + "\n")
            print(text)
            return 0
        if a.command == "fetch":
            if len(a.rest) != 3:
                ap.error("fetch TASK-ID remote_rel dest")
            print(fetch(*a.rest, recursive=a.r))
            return 0
        args: dict = {}
        if a.args_file:
            with open(a.args_file, encoding="utf-8") as f:
                args.update(json.load(f))
        if a.args:
            args.update(json.loads(a.args))
        if a.script:
            with open(a.script, encoding="utf-8") as f:
                args["code"] = f.read()
        if a.slow:
            args["fast"] = False
        print(call(a.command, args, max_wait=a.max_wait, out_png=a.out, read_only=a.read_only))
        return 0
    except WinderError as e:
        print(f"winder_sw: {e}", file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main())
