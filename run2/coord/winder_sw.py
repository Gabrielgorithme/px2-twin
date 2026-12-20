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

Exit codes: 0 ok, 2 tunnel down, 3 Winder MCP not answering, 4 tool error, 5 hash mismatch / refused, 6 scp failed.
Importable: call(tool, args), run_script(code), check(rels), job_copy(task, rels), fetch(task, rel, dest).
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

HOST, PORT = "127.0.0.1", 8793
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


class WinderError(RuntimeError):
    def __init__(self, msg: str, code: int):
        super().__init__(msg)
        self.code = code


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
                m = JOB_RE.match(text) if tool != "sw_job_result" or args.get("job_id") else None
                if not m or "sw_job_result" not in text:
                    texts.append(text)
                    break
                if time.monotonic() - t0 > max_wait:
                    texts.append(text + f"\n[winder_sw: still running after {max_wait:.0f} s; follow it with "
                                        f"`winder_sw.py sw_job_result --args '{{\"job_id\": {m.group(1)}}}'`]")
                    break
                print(f"[winder_sw: job {m.group(1)} running, {time.monotonic() - t0:.0f} s]", file=sys.stderr, flush=True)
                res = await s.call_tool("sw_job_result", {"job_id": int(m.group(1)), "wait_s": POLL_S})
    return "\n".join(texts), is_err


def call(tool: str, args: dict | None = None, max_wait: float = 3600, out_png: str = "") -> str:
    """Call one tool on Winder; polls sw_job_result until a long job ends (or max_wait). Raises WinderError."""
    if tool not in TOOLS:
        raise WinderError(f"unknown tool {tool!r}; tools: {', '.join(TOOLS)}", 5)
    args = dict(args or {})
    if tool == "sw_run_script":
        code = args.get("code", "")
        if "onedrive" in code.lower() and not args.pop("_internal", False):
            raise WinderError("refused: the script names OneDrive. Never open or save inside Winder's OneDrive\\PX2; "
                              "copy with `winder_sw.py job-copy` and work in C:/PX2work/sw_jobs/<TASK-ID>/.", 5)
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
    return text


def run_script(code: str, fast: bool = True, max_wait: float = 3600) -> str:
    return call("sw_run_script", {"code": code, "fast": fast}, max_wait=max_wait)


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


def _remote(task: str, rels: list[str]) -> dict:
    files = []
    for rel in rels:
        r = _norm_rel(rel)
        lp = os.path.join(LOCAL_CAD, *r.split("/"))
        if not os.path.isfile(lp):
            raise WinderError(f"{r}: not a file in this PC's {LOCAL_CAD}", 5)
        files.append([r, _sha(lp)])
    code = _REMOTE % {"spec": json.dumps({"task": task, "jobs": WINDER_JOBS, "files": files})}
    out = call("sw_run_script", {"code": code, "fast": True, "_internal": True}, max_wait=1800)
    m = re.search(r"WINDER_JSON (\{.*\})", out)
    if not m:
        raise WinderError("no result from the Winder script:\n" + out, 4)
    return json.loads(m.group(1))


def check(rels: list[str]) -> dict:
    """SHA-256 of each file here vs on Winder's OneDrive\\PX2 (read-only)."""
    return _remote("", rels)


def job_copy(task: str, rels: list[str]) -> dict:
    """Hash-check, then copy into C:/PX2work/sw_jobs/<task>/<rel> on Winder. Raises WinderError(5) on any mismatch."""
    if not TASK_RE.match(task):
        raise WinderError(f"bad task id {task!r}", 5)
    res = _remote(task, rels)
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
    ap.add_argument("command", help=f"a tool ({', '.join(TOOLS)}) or check / job-copy / fetch")
    ap.add_argument("rest", nargs="*", help="check: files; job-copy: TASK files; fetch: TASK remote_rel dest")
    ap.add_argument("--args", default="", help="tool arguments as a JSON object")
    ap.add_argument("--args-file", default="", help="tool arguments from a JSON file")
    ap.add_argument("--script", default="", help="sw_run_script: Python file to run on Winder")
    ap.add_argument("--slow", action="store_true", help="sw_run_script with fast=False (screen updates)")
    ap.add_argument("--max-wait", type=float, default=3600, help="seconds to keep polling a long job")
    ap.add_argument("--out", default="", help="sw_screenshot: PNG path")
    ap.add_argument("-r", action="store_true", help="fetch: a folder")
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
        print(call(a.command, args, max_wait=a.max_wait, out_png=a.out))
        return 0
    except WinderError as e:
        print(f"winder_sw: {e}", file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main())
