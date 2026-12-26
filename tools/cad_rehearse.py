"""One CAD edit, worked out on copies in Winder's SolidWorks, then done once on Gabriel's real files on this PC.

Gabriel 12-22: "edit on copies and then just re do the same things really fast on msi once validated".

    <mcp python> tools/cad_rehearse.py check    edit.py
    <mcp python> tools/cad_rehearse.py rehearse TASK-ID edit.py
    <mcp python> tools/cad_rehearse.py replay   TASK-ID edit.py [--backup <zip in OneDrive/PX2/_backups or _archive>]

<mcp python> = the GG-SolidWorks-MCP venv's (sw2025/.venv/Scripts/python.exe): the calls need `mcp`.

The edit script holds the change and nothing else (skill `solidworks-rehearse-replay` in GG-SolidWorks-MCP):

    EDITS = ["Components/Sear.SLDPRT"]          # changed and saved, relative to the CAD folder
    NEEDS = ["Components/Slots.SLDPRT"]         # optional: loaded with them (references), never saved; globs allowed
    def edit(root):                             # the folder that holds them: the only thing that differs per PC
        d = open_doc(root + "/Components/Sear.SLDPRT")
        set_dim(d, "D1@Sketch1", value_mm=2.5)

It opens, rebuilds, saves and closes nothing itself: tools/cad_rehearse_sw.py does that around it, the same code on both
PCs. `rehearse` copies the files to C:/PX2work/sw_jobs/<TASK-ID>/r_<time>/ on Winder (winder_sw.py job-copy: SHA-256
equal to this PC's), runs there in the draft lane (WINDER_SW_DRAFT, winder_sw.py's guard) and writes
<edit>.rehearsal.json: starting hashes, features and dimensions changed, volume, mass, box, rebuild errors, mates.
`replay` refuses unless the rehearsal passed, the edit script and this tool's SolidWorks half are byte-identical to the
rehearsed ones, the real files have the rehearsed starting hashes, a dated backup zip in _backups or _archive holds exactly those
files, and none of them is open (nor any document unsaved). It runs once, saves only if the result agrees with the
rehearsal within PX2_TOL (cad_rehearse_sw.py), else closes without saving, and writes <edit>.replay.json.

While Winder is away (fe_cache/_winder_queue/winder_away.json, its "from" passed) `rehearse` works the same way on
copies in this PC's own C:/PX2work/sw_jobs/<TASK-ID>/r_<time>/, in this PC's SolidWorks: only for a task that holds the
SolidWorks lane here, so it is refused in the draft and read lanes. His own files are hashed before and after.

Exit codes: 0 done, 1 it ran and did not pass, 5 refused before running; winder_sw.py's own codes for Winder.
"""
from __future__ import annotations

import argparse
import ast
import asyncio
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "run2" / "coord")]
import winder_sw as ws  # noqa: E402
from tools.cad_sync_sw import cad_file_list  # noqa: E402

SW_HALF = Path(__file__).with_name("cad_rehearse_sw.py")
MCP_DIR = Path(os.environ.get("GG_SW_MCP", "C:/Users/gabri/Documents/GitHub/GG-SolidWorks-MCP/sw2025"))
AWAY = Path(os.environ.get("PX2_ROOT", "C:/PX2work")) / "fe_cache" / "_winder_queue" / "winder_away.json"
LOCAL_JOBS = Path(os.environ.get("PX2_ROOT", "C:/PX2work")) / "sw_jobs"
BACKUPS = ("_backups", "_archive")     # under the CAD folder: the run's own zips before a CAD task, and a task's

# An edit script that behaves the same on both PCs has no paths of its own, saves nothing, does not lean on what
# happens to be open, and keeps nothing between runs.
DENY_NAME = re.compile(r"Save(?!BMP|dSelection)\w*|save_\w+|export_step|backup_zip|copy_to_scratch|reload|exec|eval|compile|open|"
                       r"os|sys|state|globals|__\w+__|getattr|active_doc|ActiveDoc|CloseDoc|QuitDoc|CloseAllDocuments|"
                       r"SelectByRay|RunMacro\w*|RunCommand|CopyDocument|MoveDocument|px2_\w+")
DENY_TEXT = re.compile(r"^[A-Za-z]:|^[\\/]{2}|(^|[\\/])\.\.([\\/]|$)|^~|onedrive|sw_jobs", re.I)


class Refused(RuntimeError):
    """Stopped before anything ran; the message lists every reason."""


def sha(path) -> str:
    return ws._sha(str(path))


def edit_problems(src: str) -> tuple[list[str], dict]:
    """(why this edit script is refused, its EDITS / NEEDS)."""
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return [f"line {e.lineno}: {e.msg}"], {}
    bad, lists, has_edit = [], {"NEEDS": []}, False
    for n in tree.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
            name = n.targets[0].id
            try:
                value = ast.literal_eval(n.value)
            except ValueError:
                bad.append(f"line {n.lineno}: {name} must be a plain value (code runs only inside edit(root))")
                continue
            if name in ("EDITS", "NEEDS"):
                lists[name] = value
        elif isinstance(n, ast.FunctionDef):
            if n.name == "edit":
                has_edit = [a.arg for a in n.args.args] == ["root"]
        elif not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)
                  or isinstance(n, ast.Import) and all(a.name == "math" for a in n.names)):
            bad.append(f"line {n.lineno}: only a docstring, `import math`, plain values and functions at the top level")
    for n in ast.walk(tree):
        name = n.id if isinstance(n, ast.Name) else n.attr if isinstance(n, ast.Attribute) else getattr(n, "name", None)
        if isinstance(name, str) and DENY_NAME.fullmatch(name):
            bad.append(f"line {getattr(n, 'lineno', '?')}: {name} is not for an edit script")
        if isinstance(n, (ast.Import, ast.ImportFrom)) and [a.name for a in n.names] != ["math"]:
            bad.append(f"line {n.lineno}: only `import math`")
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and DENY_TEXT.search(n.value) \
                and "\n" not in n.value:      # docstrings may say anything
            bad.append(f"line {n.lineno}: a path of its own ({n.value[:40]!r}): build it from root")
    if not has_edit:
        bad.append("no function edit(root)")
    for k in ("EDITS", "NEEDS"):
        if not (isinstance(lists.get(k), list) and all(isinstance(x, str) for x in lists[k])) or (k == "EDITS" and not lists[k]):
            bad.append(f"{k} must be a list of relative paths")
        elif k == "EDITS" and not all(x.lower().endswith((".sldprt", ".sldasm")) for x in lists[k]):
            bad.append("EDITS: parts and assemblies only")
    return list(dict.fromkeys(bad)), lists


def read_edit(path) -> tuple[str, str, list[str], list[str]]:
    """(source, SHA-256, EDITS, every file it loads), checked."""
    raw = Path(path).read_bytes()
    src = raw.decode("utf-8")
    bad, lists = edit_problems(src)
    if bad:
        raise Refused("the edit script is refused:\n  " + "\n  ".join(bad))
    cad = Path(ws.LOCAL_CAD)
    edits = [ws._norm_rel(r) for r in lists["EDITS"]]
    files = list(edits)
    for r in map(ws._norm_rel, lists["NEEDS"]):
        hits = sorted(p.relative_to(cad).as_posix() for p in cad.glob(r)
                      if p.suffix.lower() in (".sldprt", ".sldasm") and not p.name.startswith("~$"))
        if not hits:
            raise Refused(f"NEEDS {r}: no such file in the CAD folder")
        files += hits
    missing = [r for r in edits if not (cad / r).is_file()]
    if missing:
        raise Refused(f"EDITS not in the CAD folder: {missing}")
    return src, hashlib.sha256(raw).hexdigest(), edits, list(dict.fromkeys(files))


def compose(src: str, spec: dict) -> str:
    """The script SolidWorks runs. The edit script comes first, so its line numbers in an error are its own."""
    return (src.rstrip() + "\n\n" + SW_HALF.read_text(encoding="utf-8")
            + f"\n\nresult = px2_run(json.loads({json.dumps(spec)!r}))\n")


def outcome(text: str) -> dict:
    """px2_run's result out of the server's JSON envelope."""
    try:
        env = json.loads(text)
        data = env.get("data")
    except (ValueError, AttributeError):
        env, data = {}, None
    if isinstance(data, dict) and data.get("truncated"):      # over the server's output cap: the whole of it is in this file
        try:
            data = json.loads(Path(data["file"]).read_text(encoding="utf-8"))
        except (OSError, ValueError, KeyError):
            pass
    if isinstance(data, dict) and "ok" in data and "why" in data:
        return data
    err = env.get("error") or {}
    return {"ok": False, "why": ["no result from SolidWorks: " + str(err.get("message") or text)[-800:]]}


def scrub(x):
    """These files go into a public repo: no user folder names from an error text."""
    if isinstance(x, dict):
        return {k: scrub(v) for k, v in x.items()}
    if isinstance(x, list):
        return [scrub(v) for v in x]
    return re.sub(r"(?i)[a-z]:[\\/]+users[\\/]+[^\\/\"']+", "~", x) if isinstance(x, str) else x


def write(path: Path, rec: dict) -> None:
    path.write_text(json.dumps(scrub(rec), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def beside(script, kind: str) -> Path:
    return Path(script).with_suffix(f".{kind}.json")


def now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


# ---------------------------------------------------------------- rehearsal
def winder_away() -> bool:
    """Gabriel has Winder for now: the FE runner's away file, read as run2.py's winder_is_away does."""
    try:
        return time.time() >= dt.datetime.fromisoformat(json.loads(AWAY.read_text(encoding="utf-8"))["from"]).timestamp()
    except (OSError, ValueError, KeyError, TypeError):
        return False


def local_copy(task: str, files: list[str], sub: str) -> dict:
    """What ws.job_copy does on Winder, on this PC: a fresh folder of copies, each with its original's SHA-256."""
    if not ws.TASK_RE.match(task):
        raise Refused(f"bad task id {task!r}")
    job, rows = LOCAL_JOBS / task / sub, []
    if job.exists():
        raise Refused(f"{job.as_posix()} exists already: try again in a second")
    for r in files:
        src, dst = Path(ws.LOCAL_CAD) / r, job / r
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        rows.append({"rel": r, "here": sha(src)})
        if sha(dst) != rows[-1]["here"]:
            raise Refused(f"{r}: the copy differs from his file (it changed meanwhile): try again")
    return {"files": rows, "job_dir": job.as_posix()}


def rehearse_here(task: str, src: str, edits: list[str], files: list[str]) -> tuple[dict, dict]:
    """(the copies, px2_run's result) in this PC's SolidWorks. px2_run saves nothing once a file from outside the
    copies is loaded (an assembly that finds his own part); his CAD folder is compared before and after as well."""
    lane = [v for v in (ws.ENV_READ_ONLY, ws.ENV_DRAFT) if os.environ.get(v, "") not in ("", "0")]
    if lane:
        raise Refused(f"Winder is away and {lane[0]} is set: this lane never uses this PC's SolidWorks. Wait for Winder")
    listing = cad_file_list(Path(ws.LOCAL_CAD))
    copied = local_copy(task, files, time.strftime("r_%Y%m%d_%H%M%S"))
    start = {r["rel"]: r["here"] for r in copied["files"]}
    spec = {"root": copied["job_dir"], "edits": edits, "files": files, "start": start, "expect": None}
    try:
        res = outcome(run_local(compose(src, spec), task))
    except Exception as e:  # noqa: BLE001 - his files are still checked below
        res = {"ok": False, "why": [f"the call to this PC's SolidWorks failed: {type(e).__name__}: {e}"]}
    after = cad_file_list(Path(ws.LOCAL_CAD))
    touched = {r for r in set(listing) | set(after) if listing.get(r) != after.get(r)}
    touched |= {r for r in files if sha(Path(ws.LOCAL_CAD) / r) != start[r]}
    if touched:
        res["ok"] = False
        res["why"].append(f"his own CAD files changed during the rehearsal, look at them first: {sorted(touched)}")
    return copied, res


def rehearse(task: str, script) -> dict:
    src, script_sha, edits, files = read_edit(script)
    if winder_away():
        copied, res = rehearse_here(task, src, edits, files)
        return record_rehearsal(task, script, script_sha, edits, copied, res, "this PC (Winder away)")
    if os.environ.setdefault(ws.ENV_DRAFT, task) != task:       # the guard's switch: always on for a rehearsal
        raise Refused(f"{ws.ENV_DRAFT} is {os.environ[ws.ENV_DRAFT]}, not {task}")
    copied = ws.job_copy(task, files, sub=time.strftime("r_%Y%m%d_%H%M%S"))
    start = {r["rel"]: r["here"] for r in copied["files"]}
    spec = {"root": copied["job_dir"], "edits": edits, "files": files, "start": start, "expect": None}
    try:
        res = outcome(ws.run_script(compose(src, spec)))
    except ws.WinderError as e:
        if e.code != 4:             # nothing ran (tunnel, bridge, refused): no result to write
            raise
        res = {"ok": False, "why": [str(e)[-800:]]}
    return record_rehearsal(task, script, script_sha, edits, copied, res, "Winder")


def record_rehearsal(task: str, script, script_sha: str, edits: list[str], copied: dict, res: dict, where: str) -> dict:
    start = {r["rel"]: r["here"] for r in copied["files"]}
    rec = {"task": task, "made": now(), "script": Path(script).name, "script_sha256": script_sha,
           "sw_half_sha256": sha(SW_HALF), "edits": edits, "start": start, "where": where, "job_dir": copied["job_dir"], **res}
    write(beside(script, "rehearsal"), rec)
    return rec


# ---------------------------------------------------------------- this PC
def find_backup(start: dict, edits: list[str], named: str = "") -> str:
    """The newest dated zip in _backups or _archive (or the one named) that holds every file to be edited in its starting state."""
    folders = [Path(ws.LOCAL_CAD) / b for b in BACKUPS]
    zips = [Path(named)] if named else sorted((z for d in folders for z in d.glob("*.zip")),
                                              key=lambda p: p.stat().st_mtime, reverse=True)
    for z in zips:
        if z.resolve().parent not in [d.resolve() for d in folders] or not re.search(r"20\d\d-\d\d-\d\d", z.name) or not z.is_file():
            continue
        try:
            with zipfile.ZipFile(z) as f:
                if all(hashlib.sha256(f.read(r)).hexdigest() == start[r] for r in edits):
                    return str(z)
        except (KeyError, zipfile.BadZipFile, OSError):
            continue
    return ""


def refusals(task: str, script, script_sha: str, edits: list[str], files: list[str], backup: str = "") -> tuple[list[str], dict, str]:
    """(every reason not to replay, the rehearsal record, the backup zip). Reads only."""
    why = [f"{v} is set: this lane never touches his CAD" for v in (ws.ENV_READ_ONLY, ws.ENV_DRAFT)
           if os.environ.get(v, "") not in ("", "0")]
    try:
        reh = json.loads(beside(script, "rehearsal").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return why + [f"no rehearsal: {beside(script, 'rehearsal').name} is missing or unreadable"], {}, ""
    if not reh.get("ok"):
        why.append("the rehearsal did not pass: " + "; ".join(reh.get("why", []))[:300])
    if reh.get("task") != task:
        why.append(f"the rehearsal is {reh.get('task')}'s, not {task}'s")
    if reh.get("script_sha256") != script_sha:
        why.append("the edit script is not the rehearsed one, byte for byte: rehearse again")
    if reh.get("sw_half_sha256") != sha(SW_HALF):
        why.append(f"{SW_HALF.name} changed since the rehearsal: rehearse again")
    start = reh.get("start") or {}
    if set(start) != set(files) or reh.get("edits") != edits:
        why.append("the list of files is not the rehearsed one: rehearse again")
    else:
        for r in files:
            if sha(Path(ws.LOCAL_CAD) / r) != start[r]:
                why.append(f"{r}: his file is not the one rehearsed on (SHA-256 differs): rehearse again")
    z = find_backup(start, edits, backup) if set(edits) <= set(start) else ""
    if not z:
        why.append(f"no zip with a date in its name in {' or '.join(BACKUPS)} holds the files to edit in their starting state")
    try:
        old = json.loads(beside(script, "replay").read_text(encoding="utf-8")).get("state")
    except (OSError, ValueError):
        old = None
    if old not in (None, "not_saved"):
        why.append(f"it already ran on his files (state {old!r} in {beside(script, 'replay').name})")
    return why, reh, z


def run_local(code: str, task: str, max_wait: float = 1800) -> str:
    """One script through a GG-SolidWorks-MCP server of our own on this PC (stdio), polled to its end."""
    async def go() -> str:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        env = dict(os.environ, SWMCP_DEFAULT_WAIT_S="290", SWMCP_SESSION_TAG=task)
        server = StdioServerParameters(command=str(MCP_DIR / ".venv/Scripts/python.exe"), args=[str(MCP_DIR / "server.py")], env=env)
        async with stdio_client(server) as (r, w), ClientSession(r, w) as s:
            await s.initialize()
            t0, res = time.monotonic(), await s.call_tool("sw_run_script", {"code": code})
            while True:
                text = "\n".join(c.text for c in res.content if hasattr(c, "text"))
                job = ws._job_of(text)
                if job is None or time.monotonic() - t0 > max_wait:
                    return text
                res = await s.call_tool("sw_job_result", {"job_id": job})
    return asyncio.run(go())


def replay(task: str, script, backup: str = "") -> dict:
    src, script_sha, edits, files = read_edit(script)
    why, reh, zip_path = refusals(task, script, script_sha, edits, files, backup)
    if why:
        raise Refused("replay refused, nothing opened:\n  " + "\n  ".join(why))
    cad = Path(ws.LOCAL_CAD)
    rec = {"task": task, "made": now(), "script": Path(script).name, "script_sha256": script_sha,
           "backup": Path(zip_path).name, "state": "started"}
    write(beside(script, "replay"), rec)          # first: a run that dies half-way is not started again by itself
    listing = cad_file_list(cad)
    spec = {"root": cad.as_posix(), "edits": edits, "files": files, "start": reh["start"],
            "expect": {r: reh["files"][r]["state"] for r in edits}}
    try:
        res = outcome(run_local(compose(src, spec), task))
    except Exception as e:  # noqa: BLE001 - the state on disk is still checked and written down
        res = {"ok": False, "why": [f"the call to this PC's SolidWorks failed: {type(e).__name__}: {e}"]}
    after = cad_file_list(cad)
    touched = sorted(r for r in set(listing) | set(after) if listing.get(r) != after.get(r))
    same = all(sha(cad / r) == reh["start"][r] for r in files)
    other = [r for r in touched if r not in edits]
    if other:
        res["why"].append(f"other CAD files changed meanwhile: {other}")
        res["ok"] = False
    finished = "saved" in res       # px2_run came back, so nothing of it is still running
    rec.update(res, state="saved" if res["ok"] else "not_saved" if same and finished else "check_by_hand")
    if rec["state"] == "check_by_hand":
        rec["why"].append(f"his files may be changed: compare with {Path(zip_path).name} before anything else")
    write(beside(script, "replay"), rec)
    return rec


def show(rec: dict) -> None:
    for r, f in rec.get("files", {}).items():
        print(f"{r}: {json.dumps({k: v for k, v in f['changes'].items() if k != 'moved'}, ensure_ascii=False)}")
        if f["changes"].get("moved"):
            print(f"  MOVED: {', '.join(f['changes']['moved'])}")
    for w in rec["why"]:
        print("  - " + w)


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="only check the edit script").add_argument("script")
    for c in ("rehearse", "replay"):
        p = sub.add_parser(c)
        p.add_argument("task")
        p.add_argument("script")
        if c == "replay":
            p.add_argument("--backup", default="", help="the zip to rely on (default: the newest that fits)")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "check":
            _, h, edits, files = read_edit(a.script)
            print(f"OK {h[:12]} edits {edits}, loads {len(files)} file(s)")
            return 0
        rec = rehearse(a.task, a.script) if a.cmd == "rehearse" else replay(a.task, a.script, a.backup)
    except Refused as e:
        print(e, file=sys.stderr)
        return 5
    except ws.WinderError as e:
        print(f"winder_sw: {e}", file=sys.stderr)
        return e.code
    show(rec)
    print(f"{a.cmd}: " + ("passed" if rec["ok"] else f"NOT passed ({rec.get('state', 'nothing to replay')})"))
    return 0 if rec["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
