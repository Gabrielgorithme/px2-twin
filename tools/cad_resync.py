"""CAD-RESYNC-AUTO: after a task that saved Gabriel's CAD merges, queue one CAD-RESYNC task from a fixed template.

Fix (c) of the stale-geometry incident (docs/incident_stale_geom/REPORT.md, section 4): four CAD tasks in a row left
the ``cad_sync`` accept and the refresh of derived files to "the next task", and nobody ran them. run2 calls
:func:`queue_after_merge` for every merged ``needs_sw`` task (the hook is a few lines in ``run2/run2.py``, see
``docs/handoffs/CAD-RESYNC-AUTO.md``); this module decides, builds the task and writes it to ``QUEUE.json``, which the
live run adopts at its next hot reload.

**Did the task write the CAD?** run2 zips the CAD folder before every ``needs_sw`` builder session
(``backup_cad``: ``PX2_backup_<date>_<ID>_run2[_roundN].zip``). Each such session's writes are the SolidWorks part and
assembly files whose CRC-32 differs between its backup and the next backup run2 took (any task's: SolidWorks is held
by one ``needs_sw`` session at a time), or the CAD folder now when there is none. The zips' central directories carry
size and CRC-32 per file, so zip against zip reads no file data; the folder now is hashed in full (about 1 s).
A task with a backup and no changed file only read the CAD: no resync, even if it committed a ``cad_sync`` refusal
(that refusal lists parts some earlier task saved, whose own merge queued their resync). A task with no backup at all
(a hand-built task, no CAD folder on this machine) falls back on the spec's other signal: an open refusal its merge
committed under ``data/cad_sync/pending/`` naming it.

**Never two for one merge**: the task id is ``CAD-RESYNC-<ID>``; if that id is already in the queue nothing is added.
A resync task (id starting ``CAD-RESYNC-``) never queues another (it reads the CAD only).

**Validated like a hot reload**: the candidate queue (the file as read plus the new task) goes through the run's own
``validate_queue`` (passed in as ``validate``) before it is written; a refused candidate leaves the file untouched.
The task is inserted as text before the closing ``]`` of ``tasks`` so the coordinator's formatting stays as it is;
the result is parsed back and compared with the intended data before the file is replaced (atomic ``os.replace``).

Only the standard library: run2 loads this file by path.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import subprocess
import zipfile
import zlib
from pathlib import Path
from typing import Callable, Iterable

RESYNC_PREFIX = "CAD-RESYNC-"
# The template the resync task's builder follows. The coordinator may move it to run2/specs/ (run2/ is read-only for
# builders); the first one that exists is named in the task.
TEMPLATE_PATHS = ("run2/specs/CAD-RESYNC.md", "docs/cad/CAD-RESYNC.md")
CAD_EXT = (".sldprt", ".sldasm")        # geometry; drawings (.slddrw) and materials do not stale a derived file
BACKUP_RE = re.compile(r"^PX2_backup_\d{4}-\d{2}-\d{2}_(?P<tid>.+?)_run2(?:_round\d+)?\.zip$", re.IGNORECASE)
PENDING_DIR = "data/cad_sync/pending"
RESYNC_TESTS = "tests/test_line_endings.py tests/test_cad_stale.py tests/test_cad_sync.py tests/test_cad_resync.py"


# ------------------------------------------------------------------------------------------ what the task wrote
def _is_cad(rel: str) -> bool:
    name = rel.replace("\\", "/").rsplit("/", 1)[-1]
    return rel.lower().endswith(CAD_EXT) and not name.startswith("~$") and "/_archive" not in "/" + rel.lower()


def zip_index(zpath: str | Path) -> dict[str, tuple[str, int, int, tuple]]:
    """{lower-case path: (path, size, crc32, date_time)} of the CAD files in a backup zip (central directory only)."""
    out = {}
    with zipfile.ZipFile(zpath) as zf:
        for zi in zf.infolist():
            rel = zi.filename.replace("\\", "/")
            if not zi.is_dir() and _is_cad(rel):
                out[rel.lower()] = (rel, zi.file_size, zi.CRC, zi.date_time)
    return out


def _crc32(path: Path) -> int:
    c = 0
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            c = zlib.crc32(chunk, c)
    return c & 0xFFFFFFFF


def zip_changes(a: dict, b: dict) -> list[str]:
    """CAD files added, removed or changed (size or CRC-32) between two zip indexes."""
    keys = set(a) | set(b)
    return sorted((b.get(k) or a.get(k))[0] for k in keys
                  if k not in a or k not in b or a[k][1:3] != b[k][1:3])


def folder_index(cad_dir: str | Path, scope: dict) -> dict[str, tuple[str, int, int, tuple]]:
    """The CAD folder's CAD files in the backup's scope (its top-level folders and top-level files), indexed like
    :func:`zip_index`. Every file is hashed (CRC-32): a size-and-time shortcut would miss a same-size save within the
    zip's 2 s time resolution, and the whole folder reads in about a second."""
    root = Path(cad_dir)
    tops = {v[0].split("/", 1)[0] for v in scope.values() if "/" in v[0]}
    rels: list[str] = [p.name for p in root.iterdir() if p.is_file() and _is_cad(p.name)]
    for top in sorted(tops):
        base = root / top
        for dirpath, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if not d.lower().startswith(("_archive", "_backups"))]
            for fn in files:
                rel = os.path.relpath(os.path.join(dirpath, fn), root).replace("\\", "/")
                if _is_cad(rel):
                    rels.append(rel)
    out = {}
    for rel in rels:
        p = root / rel
        try:
            stt = p.stat()
        except OSError:
            continue
        try:
            crc = _crc32(p)
        except OSError:             # locked by SolidWorks this instant: count it as changed (conservative)
            crc = -1
        out[rel.lower()] = (rel, stt.st_size, crc, ())
    return out


def run2_backups(backup_dir: str | Path) -> list[tuple[float, str, Path]]:
    """(mtime, task id, path) of every run2 pre-session backup in the folder, oldest first."""
    d = Path(backup_dir) if backup_dir else None
    if not d or not d.is_dir():
        return []
    out = []
    for p in d.iterdir():
        m = BACKUP_RE.match(p.name)
        if m and p.is_file():
            out.append((p.stat().st_mtime, m.group("tid"), p))
    return sorted(out)


def cad_written(tid: str, backup_dir: str | Path, cad_dir: str | Path) -> dict | None:
    """The CAD files the task's builder sessions saved, or None when run2 holds no backup of it (cannot tell).

    {"files": [...], "segments": [{"backup", "against", "changed"}]}: one segment per builder session (one backup
    each), from its backup to the next run2 backup (any task's) or to the CAD folder now."""
    backups = run2_backups(backup_dir)
    cache: dict[Path, dict] = {}

    def index(p: Path) -> dict:
        """A zip's CAD index; {} for an empty or unreadable zip (run2 writes a 22-byte empty zip when the CAD folder
        list is empty, e.g. PX2_backup_<date>_SW_run2.zip): such a zip is no backup and no boundary."""
        if p not in cache:
            try:
                cache[p] = zip_index(p)
            except (OSError, zipfile.BadZipFile):
                cache[p] = {}
        return cache[p]

    mine = [b for b in backups if b[1] == tid and index(b[2])]
    if not mine:
        return None
    files: set[str] = set()
    segs = []
    for mt, _, path in mine:
        nxt = next((b for b in backups if b[0] > mt and index(b[2])), None)
        a = index(path)
        if nxt is not None:
            changed, against = zip_changes(a, index(nxt[2])), nxt[2].name
        elif cad_dir and Path(cad_dir).is_dir():
            changed, against = zip_changes(a, folder_index(cad_dir, a)), "the CAD folder at merge"
        else:
            return None         # the last session cannot be checked here: the caller falls back on the pending list
        files.update(changed)
        segs.append({"backup": path.name, "against": against, "changed": changed})
    return {"files": sorted(files), "segments": segs}


def merge_changes(repo: str | Path, sha: str, tid: str = "") -> list[tuple[str, str]]:
    """(status, path) of what the task's merge brought to main: its merge commit ``run2(<ID>): ...`` at or under
    ``sha`` (run2 hands the train car's tip, which has the audit and facts commits on top), first parent against it."""
    if not sha:
        return []
    try:
        if tid:
            q = subprocess.run(["git", "rev-list", "--merges", "-n", "1", "--fixed-strings",
                                f"--grep=run2({tid}): ", sha], cwd=str(repo), capture_output=True, text=True,
                               timeout=60)
            sha = q.stdout.strip() or sha
        p = subprocess.run(["git", "diff", "--name-status", "--no-renames", f"{sha}^1", sha], cwd=str(repo),
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return []
    rows = []
    for line in p.stdout.splitlines() if p.returncode == 0 else []:
        bits = line.split("\t")
        if len(bits) >= 2:
            rows.append((bits[0], bits[-1]))
    return rows


def pending_of(repo: str | Path, tid: str, changed: Iterable[tuple[str, str]]) -> list[dict]:
    """The open cad_sync refusals (data/cad_sync/pending/*.pending.json) this merge added or changed and that name
    the task: {"file", "refused"}."""
    out = []
    for status, rel in changed:
        if status.startswith("D") or not (rel.startswith(PENDING_DIR + "/") and rel.endswith(".pending.json")):
            continue
        try:
            d = json.loads((Path(repo) / rel).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if d.get("status", "open") == "open" and d.get("task") == tid:
            out.append({"file": rel, "refused": list(d.get("refused") or [])})
    return out


def _part(rel: str) -> str:
    return rel.rsplit("/", 1)[-1].rsplit(".", 1)[0]


# ------------------------------------------------------------------------------------------ the task from the template
def template_path(repo: str | Path) -> str:
    for rel in TEMPLATE_PATHS:
        if (Path(repo) / rel).is_file():
            return rel
    return TEMPLATE_PATHS[-1]


def _short(names: list[str], n: int = 8) -> str:
    return ", ".join(names[:n]) + (f" and {len(names) - n} more" if len(names) > n else "")


def resync_task(tid: str, parts: list[str], files: list[str], pending: list[dict], how: str, merged_sha: str,
                template: str, now: str) -> dict:
    """The CAD-RESYNC task for one merged task: the same template every time, only the scope changes."""
    rid = RESYNC_PREFIX + tid
    plist = " ".join(f'"{p}"' if " " in p else p for p in parts)
    pend = "; ".join(p["file"] for p in pending) or "none committed by the task"
    return {
        "id": rid,
        "tier": 2,
        "mode": "auto",
        "needs_sw": True,
        "deps": [tid],
        "tests": RESYNC_TESTS,
        "title": f"CAD resync after {tid} (queued by run2 at merge): cad_sync export, accept commands for the "
                 f"coordinator, derived files re-extracted and recipes re-run for {_short(parts)}",
        "spec": f"{template}; docs/handoffs/{tid}.md; docs/cad/CAD_SYNC.md; data/cad_sync/derived.json; "
                f"data/cad_sim_deps.json",
        "acceptance": [
            f"Scope, from run2 at the merge of {tid} ({how}): parts {', '.join(parts)}; CAD files "
            f"{', '.join(files) or '(none: from the pending list)'}; open refusals {pend}. Gabriel's CAD is only read "
            f"(read-only open, nothing saved): the inventory of his part, assembly and drawing files is identical "
            f"before and after (the cad_sync STEP export is the only file added).",
            f"The cad_sync read of the current CAD is run with --task {rid} (`python -m tools.cad_sync cosmetic`, or "
            f"`sim` for parts the registry flags); a refusal is committed under data/cad_sync/pending/, never in "
            f"audit_out/; the exact accept and pending --close commands for the coordinator are in the handoff, not "
            f"run: data/cad_sync/reference.json stays a reviewer's file.",
            f"Every live derived file that `python -m px2_twin.cad_stale --parts {plist}` lists as behind is "
            f"re-extracted from the current CAD, its row in data/cad_sync/derived.json updated with the new SHA-256 "
            f"(or superseded by the new file), and the registry recipes and re-validations named for those parts "
            f"(the refusal's findings, data/cad_sim_deps.json) are re-run, each with a before/after number.",
            f"Ends with `python -m px2_twin.cad_stale --parts {plist} --json` showing an empty stale list for those "
            f"parts (\"stale\": []) and any open refusal on them carrying its accept commands for the coordinator, or "
            f"with needs_human naming what is left and why; docs/handoffs/{rid}.md with that list and ## Decisions.",
        ],
        "resync": {"of": tid, "merge": merged_sha, "queued": now, "how": how, "parts": parts, "cad_files": files,
                   "pending": [p["file"] for p in pending]},
    }


def plan(task: dict, *, repo: str | Path, queue_ids: Iterable[str], backup_dir: str | Path, cad_dir: str | Path,
         merged_sha: str = "", changed: list[tuple[str, str]] | None = None,
         now: str | None = None) -> tuple[dict | None, str]:
    """(the resync task or None, one line saying why)."""
    tid = task.get("id", "")
    rid = RESYNC_PREFIX + tid
    if not task.get("needs_sw"):
        return None, ""
    if tid.startswith(RESYNC_PREFIX):
        return None, f"{tid} merged: a resync task reads the CAD only, no resync queued for it"
    if rid in set(queue_ids):
        return None, f"{tid} merged: {rid} is already in QUEUE.json, not queued twice"
    changed = merge_changes(repo, merged_sha, tid) if changed is None else changed
    pending = pending_of(repo, tid, changed)
    wrote = cad_written(tid, backup_dir, cad_dir)
    if wrote is not None:
        if not wrote["files"]:
            return None, (f"{tid} merged: no CAD file changed between its pre-session backup(s) and "
                          f"{wrote['segments'][-1]['against']}, so it only read the CAD; no resync queued")
        files = wrote["files"]
        how = (f"{len(files)} CAD file(s) changed between the pre-session backup(s) "
               f"{', '.join(s['backup'] for s in wrote['segments'])} and the next backup or the CAD folder")
    elif pending:
        files = []
        how = "no run2 backup of the task to compare, so the open cad_sync refusal(s) its merge committed"
    else:
        return None, (f"{tid} merged: no run2 backup to compare and no open cad_sync refusal committed by it; "
                      f"no resync queued")
    parts = sorted({_part(f) for f in files} | {p for d in pending for p in d["refused"]}, key=str.lower)
    now = now or _dt.datetime.now().isoformat(timespec="seconds")
    t = resync_task(tid, parts, files, pending, how, merged_sha, template_path(repo), now)
    return t, f"{rid} queued after {tid} merged ({len(parts)} part(s): {_short(parts)}; {how})"


# ------------------------------------------------------------------------------------------ writing QUEUE.json
def insert_task_text(text: str, task: dict) -> str:
    """The queue file's text with one task appended to "tasks", keeping the rest of the text byte for byte."""
    m = re.search(r"\}\s*\]\s*\}\s*$", text)
    if not m:
        raise ValueError("QUEUE.json does not end with the tasks list")
    body = json.dumps(task, indent=1, ensure_ascii=False)
    block = "\n".join("  " + ln for ln in body.splitlines())
    return text[:m.start() + 1] + ",\n" + block + text[m.start() + 1:]


def add_to_queue(queue_path: str | Path, task: dict, validate: Callable[[object], list[str]]) -> tuple[bool, str]:
    """Append the task to QUEUE.json after the same validation as a hot reload. (written, message)."""
    qp = Path(queue_path)
    before = qp.stat().st_mtime_ns
    text = qp.read_text(encoding="utf-8")
    data = json.loads(text)
    if any(t.get("id") == task["id"] for t in data.get("tasks", []) if isinstance(t, dict)):
        return False, f"{task['id']} is already in QUEUE.json, not queued twice"
    want = dict(data, tasks=[*data["tasks"], task])
    errs = list(validate(want) or [])
    if errs:
        return False, f"{task['id']} not queued: the queue with it does not validate: " + "; ".join(errs[:5])
    try:
        new_text = insert_task_text(text, task)
        if json.loads(new_text) != want:
            raise ValueError("text insertion changed other data")
    except ValueError:
        new_text = json.dumps(want, indent=1, ensure_ascii=False) + "\n"
    tmp = qp.with_name(qp.name + ".resync.tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(new_text)
    if qp.stat().st_mtime_ns != before:         # the coordinator saved it meanwhile: start again from the new file
        os.remove(tmp)
        return add_to_queue(queue_path, task, validate)
    os.replace(tmp, qp)
    return True, ""


def queue_after_merge(task: dict, *, repo: str | Path, queue_path: str | Path, validate: Callable[[object], list[str]],
                      cad_dir: str | Path, backup_dir: str | Path, merged_sha: str = "",
                      changed: list[tuple[str, str]] | None = None) -> str:
    """run2's hook after a task merged: queue its CAD-RESYNC task when it saved the CAD. Returns one line for the log
    ('' for a task that is not needs_sw). Never raises: a failure is a line, the merge is already done."""
    try:
        ids = [t.get("id") for t in json.loads(Path(queue_path).read_text(encoding="utf-8")).get("tasks", [])
               if isinstance(t, dict)]
        t, why = plan(task, repo=repo, queue_ids=ids, backup_dir=backup_dir, cad_dir=cad_dir, merged_sha=merged_sha,
                      changed=changed)
        if t is None:
            return why
        ok, msg = add_to_queue(queue_path, t, validate)
        return why if ok else f"{task.get('id')} merged: {msg}"
    except Exception as exc:        # noqa: BLE001 - the merge is done; report, never stop the run
        return f"{task.get('id')} merged: CAD resync check failed ({exc!r}); nothing queued"
