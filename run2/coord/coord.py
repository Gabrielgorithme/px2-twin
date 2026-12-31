"""Coordinator's read-only views of the run, in place of hand-typed one-liners (audit 12-21: about 430 ad-hoc state
queries and 290 reads of background-job output files in Run 3). Every view prints a few capped lines.

    python -I C:/PX2work/main/run2/coord/coord.py up              start-of-session checks + the watch command to start
    python -I C:/PX2work/main/run2/coord/coord.py state           the run on one screen (critical parks first)
    python -I C:/PX2work/main/run2/coord/coord.py task <ID>       one task: queue entry, state, card, deps, log lines
    python -I C:/PX2work/main/run2/coord/coord.py out <job> [-n 40] [-g REGEX]   tail of a background job's output
    python -I C:/PX2work/main/run2/coord/coord.py msg <ID>        how to reach the worker running <ID> (ListAgents name)
    python -I C:/PX2work/main/run2/coord/coord.py queue-audit-done   record that a queue-level audit was run now

Read-only, except `queue-audit-done`, which writes run2_state/queue_audit.json. Paths can be moved with the
environment variables PX2_STATE, PX2_MAIN and PX2_CLAUDE_TEMP (the tests do).
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))      # run2/, for machine.py
import machine  # noqa: E402

STATE = os.environ.get("PX2_STATE", "C:/PX2work/run2_state")
MAIN = os.environ.get("PX2_MAIN", "C:/PX2work/main")
CLAUDE_TEMP = os.environ.get("PX2_CLAUDE_TEMP", os.path.join(os.environ.get("TEMP", "C:/Temp"), "claude"))
PROJECTS = os.path.join(os.path.expanduser("~"), ".claude", "projects")
QDIR = "C:/PX2work/fe_cache/_winder_queue"
WATCH = os.path.join(STATE, "coord_watch")      # watch markers (watch_once.sh) read by stop_check.sh
RUNNER_BEAT_S = 4.0                             # winder_runner.py heartbeat_loop writes runner_alive.json every 4 s
RUNNER_STALE_S = 60.0                           # keep_runner.ps1 restarts a dead runner within 30 s: past this, nobody did
QUEUE_AUDIT_EVERY = 25                          # merges between queue-level audits (audit 12-21, a04 F5)
W = 160                                         # line cap
CLAUDE = ["claude"]                             # the tests put a stand-in here
SIGN_IN_DAYS = 7                                # warn when the sign-in ends within this many days

OPEN = ("todo", "doing", "testing", "rework", "needs_audit", "auditing", "merge_queue", "merge_retry", "needs_human",
        "hand")


def cap(s: object, n: int = W) -> str:
    s = " ".join(str(s or "").split())
    return s if len(s) <= n else s[: n - 1] + "~"


def load(path: str, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def age_min(iso_or_mtime) -> float | None:
    try:
        if isinstance(iso_or_mtime, (int, float)):
            t = float(iso_or_mtime)
        else:
            t = dt.datetime.fromisoformat(str(iso_or_mtime)).timestamp()
        return (time.time() - t) / 60
    except Exception:
        return None


def hm(minutes: float | None) -> str:
    if minutes is None:
        return "?"
    m = int(minutes)
    return f"{m // 60}h{m % 60:02d}" if m >= 60 else f"{m}m"


def tasks_state() -> dict:
    return (load(os.path.join(STATE, "state.json"), {}) or {}).get("tasks", {}) or {}


def main_words(red: bool, live: dict) -> str:
    """main's test state: red, green, or green on the quick tests with the slow tests still to run (pilot 12-21:
    "main green" hid a failing slow test for three hours). From state.json (post_merge, full_bg) as run2.py's
    slow_pending, and live.json's paused_by when the run is live."""
    if red:
        return "RED (yours, not his)"
    full = load(os.path.join(STATE, "state.json"), {}) or {}
    cyc = full.get("full_bg") or {}
    files: set = set()
    olds = []
    for j in full.get("post_merge") or []:
        files |= set(j.get("files") or [])
        olds.append((str(j.get("t") or ""), str(j.get("sha") or "")))
    if cyc.get("todo") or cyc.get("night_todo"):
        files |= set(cyc.get("todo") or [])
        olds.append((str(cyc.get("started") or ""), str(cyc.get("sha0") or "")))
    olds = [o for o in olds if o[1]]
    if not files and not cyc.get("night_todo"):
        return "green"
    what = (f"{len(files)} files" if files else "") + (" + nightly" if cyc.get("night_todo") else "")
    by = (live.get("full_bg") or {}).get("paused_by") or []
    return (f"green on quick tests; slow pending since {min(olds)[1][:10] if olds else '?'} ({what.strip(' +')})"
            + (f", paused by {','.join(by)} (heavy)" if by else ""))


def queue_tasks() -> list:
    return (load(os.path.join(MAIN, "run2", "QUEUE.json"), {}) or {}).get("tasks", []) or []


def dependents(queue: list) -> dict:
    out: dict = {}
    for t in queue:
        for d in t.get("deps", []) or []:
            out.setdefault(d, []).append(t["id"])
    return out


def waiting_dependents(tid: str, deps_of: dict, st: dict) -> list:
    """Open tasks that wait on tid, directly or further down the chain."""
    seen, todo = [], list(deps_of.get(tid, []))
    while todo:
        x = todo.pop()
        if x in seen:
            continue
        if st.get(x, {}).get("status", "todo") != "done":
            seen.append(x)
        todo.extend(deps_of.get(x, []))
    return seen


def log_lines(pattern: str, n: int) -> list:
    """Last n lines of the run log matching pattern. The log mixes UTF-16 and UTF-8: NULs are dropped."""
    live = load(os.path.join(STATE, "live.json"), {}) or {}
    names = [live.get("log")] if live.get("log") else []
    names += sorted(glob.glob(os.path.join(STATE, "run*.log")), key=os.path.getmtime, reverse=True)
    for name in names:
        path = name if os.path.isabs(str(name)) else os.path.join(STATE, str(name))
        if not os.path.exists(path):
            continue
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            f.seek(max(0, size - 4_000_000))
            text = f.read().replace(b"\x00", b"").decode("utf-8", "replace")
        rx = re.compile(pattern)
        return [cap(x) for x in text.splitlines() if rx.search(x)][-n:]
    return []


def questions() -> tuple[list, list]:
    """(open questions, answered ones that still need you) in run2_state/questions (shape: run2/README.md)."""
    qd = os.path.join(STATE, "questions")
    open_q, answered = [], []
    for p in sorted(glob.glob(os.path.join(qd, "*.json"))):
        if p.endswith(".answer.json"):
            continue
        q = load(p, {}) or {}
        qid = str(q.get("id") or os.path.basename(p)[:-5])
        a = q.get("answer") or load(os.path.join(qd, f"{qid}.answer.json"), {}) or {}
        status = q.get("status", "open")
        if status == "needs_coordinator" or (status == "open" and a):
            opts, opt = list(q.get("options") or []), a.get("option")
            label = opts[opt] if isinstance(opt, int) and 0 <= opt < len(opts) else (a.get("text") or "own words")
            answered.append((qid, label))
        elif status == "open":
            open_q.append(qid)
    return open_q, answered


def followups_open() -> int:
    """Open follow-up stubs in run2_state/FOLLOW_UPS.md (written by the audit step): lines starting '- [ ]'."""
    try:
        with open(os.path.join(STATE, "FOLLOW_UPS.md"), encoding="utf-8") as f:
            return sum(1 for x in f if x.lstrip().startswith("- [ ]"))
    except OSError:
        return 0


def merges_since_queue_audit(st: dict) -> int:
    done = sum(1 for v in st.values() if v.get("status") == "done")
    base = (load(os.path.join(STATE, "queue_audit.json"), {}) or {}).get("done_at_audit")
    return done - int(base) if isinstance(base, int) else -1


def sign_in() -> tuple[str, str]:
    """(kind, words) for Claude's sign-in: kind "out", "soon", "ok" or "unknown" (12-30: it ran out at 01:26 and the
    workers were down until 08:12). Reads two fields of `claude auth status`; the rest of that output is account
    details, never to be printed, logged or stored."""
    try:
        p = subprocess.run([machine.find_claude(CLAUDE[0]), *CLAUDE[1:], "auth", "status"], stdin=subprocess.DEVNULL,
                           capture_output=True, timeout=20, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        d = json.loads(p.stdout)
        if d["loggedIn"] is False:
            return "out", "sign-in: LOGGED OUT, no worker can run; sign in again: claude auth login"
        end = dt.datetime.fromisoformat(d["loginExpiresAt"].replace("Z", "+00:00"))
        days = (end.timestamp() - time.time()) / 86400
        if d["loggedIn"] is not True:
            raise ValueError("loggedIn changed shape")
    except Exception:       # no command, too slow, a missing or changed field; its text is not shown: it may quote the output
        return "unknown", "sign-in end unknown"
    when = end.astimezone().strftime("%m-%d %H:%M")
    if days <= 0:
        return "out", f"sign-in ENDED {when}, no worker can run; sign in again: claude auth login"
    if days < SIGN_IN_DAYS:
        return "soon", f"sign-in ends {when}, in {days:.1f} days; sign in again before: claude auth login"
    return "ok", f"sign-in ends {when}, in {days:.0f} days"


def sign_in_lines(always: bool) -> list:
    kind, words = sign_in()
    if kind in ("out", "soon"):
        return ["WARNING " + words]
    return [words] if always else []


# ---------------------------------------------------------------- views
def view_state() -> list:
    out = []
    live = load(os.path.join(STATE, "live.json"), {}) or {}
    st = tasks_state()
    q = queue_tasks()
    deps_of = dependents(q)
    by_id = {t["id"]: t for t in q}
    upd = age_min(live.get("updated"))
    alive = bool(live.get("live")) and upd is not None and upd < 5
    act = live.get("active") or {}
    out.append(f"run {'LIVE' if alive else 'DOWN'} (live.json {hm(upd)} old) | workers {len(act)}/{live.get('workers', '?')}"
               f" | SW lane: {','.join((live.get('sw') or {}).get('busy_by') or []) or 'free'}")
    for tid, a in sorted(act.items()):
        out.append(cap(f"  {tid:<16} {a.get('status', '?'):<12} {a.get('wt', '?'):<4} {hm(age_min(a.get('since')))}"
                       f"{'  SW' if a.get('needs_sw') else ''}  {by_id.get(tid, {}).get('title', '')}"))
    merge = live.get("merge") or {}
    if merge:
        out.append(cap("merge: " + json.dumps(merge, ensure_ascii=False)))
    counts: dict = {}
    for v in st.values():
        counts[v.get("status", "?")] = counts.get(v.get("status", "?"), 0) + 1
    out.append("tasks: " + " ".join(f"{k} {n}" for k, n in sorted(counts.items(), key=lambda x: -x[1])))
    # parked tasks, the ones with dependents first (critical park: answer these first, a01 F2)
    parked = []
    for tid, v in st.items():
        if v.get("status") == "needs_human":
            card = v.get("decision_card") or {}
            wd = waiting_dependents(tid, deps_of, st)
            parked.append((-len(wd), tid, card, wd, v))
    for negn, tid, card, wd, v in sorted(parked):
        tag = f"CRITICAL, {len(wd)} waiting" if wd else "no dependents"
        who = "with Gabriel" if card.get("for") == "gabriel" else "with you"
        qtext = card.get("gabriel_question") or card.get("question") or v.get("summary") or ""
        out.append(cap(f"PARKED {tid} ({tag}, {who}): {qtext}"))
    # ready but held while a worker is free: holds are for conflicts, use priority for order (a01 F3)
    ready_held = [t["id"] for t in q if st.get(t["id"], {}).get("held") and st.get(t["id"], {}).get("status") in
                  ("todo", "rework") and all(st.get(d, {}).get("status") == "done" for d in t.get("deps", []) or [])]
    if ready_held:
        free = len(act) < int(live.get("workers") or 0)
        out.append(cap(f"held and ready{' (a worker is free)' if free else ''}: " + " ".join(ready_held)))
    red = os.path.exists(os.path.join(STATE, "MAIN_RED.md"))
    hb = load(os.path.join(QDIR, "runner_alive.json"), {}) or {}
    hb_age = age_min(float(hb.get("t") or 0)) if hb else None
    away = os.path.exists(os.path.join(QDIR, "winder_away.json"))
    out.append(cap(f"main {main_words(red, live if alive else {})} | Winder runner {hm(hb_age)} old"
                   f"{' | Winder AWAY' if away else ''}"))
    if hb_age is None or hb_age * 60 > RUNNER_STALE_S:       # pilot 12-21: "3m old" and no warning, the runner was dead
        out.append(cap(f"WARNING Winder runner DOWN: heartbeat {'missing' if hb_age is None else hm(hb_age) + ' old'} "
                       f"(beats every {RUNNER_BEAT_S:g} s), keeper dead too; FE jobs wait"))
        out.append(cap("  start the keeper as start_run.ps1 does: run2/coord/keep_runner.ps1 in a hidden powershell"
                       " (Start-Process); log run2_state/winder_runner.log"))
    oq, ans = questions()
    if oq or ans:
        out.append(f"questions to Gabriel: {len(oq)} open ({' '.join(oq[:4])}), {len(ans)} answered and need you"
                   + "".join(f" | {qid}: {cap(label, 40)}" for qid, label in ans[:3]))
    fu = followups_open()
    if fu:
        out.append(f"follow-ups open: {fu} (run2_state/FOLLOW_UPS.md; read daily, queue or close)")
    m = merges_since_queue_audit(st)
    if m >= QUEUE_AUDIT_EVERY:
        out.append(f"queue-level audit due: {m} merges since the last one (then: coord.py queue-audit-done)")
    return out


def view_task(tid: str) -> list:
    st = tasks_state()
    q = queue_tasks()
    by_id = {t["id"]: t for t in q}
    if tid not in by_id and tid not in st:
        near = [x for x in by_id if tid.lower() in x.lower()][:8]
        return [f"no task {tid}" + (f"; did you mean: {' '.join(near)}" if near else "")]
    t, v = by_id.get(tid, {}), st.get(tid, {})
    act = ((load(os.path.join(STATE, "live.json"), {}) or {}).get("active") or {}).get(tid)
    deps_of = dependents(q)
    out = [cap(f"{tid}: {t.get('title', '')}", 400)]
    out.append(f"status {v.get('status', '?')} | tier {t.get('tier', '?')} | mode {t.get('mode', '?')}"
               f" | needs_sw {t.get('needs_sw', False)} | priority {t.get('priority', '-')}"
               f" | attempts {v.get('attempts', 0)} audits {v.get('audits', 0)} | updated {hm(age_min(v.get('updated')))} ago")
    if act:
        out.append(f"running on {act.get('wt')} as {act.get('status')} for {hm(age_min(act.get('since')))}")
    if t.get("deps"):
        out.append("deps: " + " ".join(f"{d}({st.get(d, {}).get('status', '?')})" for d in t["deps"]))
    wd = waiting_dependents(tid, deps_of, st)
    if wd:
        out.append(cap(f"waiting on it: {len(wd)}: " + " ".join(wd)))
    if v.get("held"):
        out.append(cap(f"HELD: {v.get('hold_note')}"))
    for key in ("spec", "tests"):
        if t.get(key):
            out.append(cap(f"{key}: {t[key]}", 300))
    card = v.get("decision_card") or {}
    if card:
        out.append(cap(f"card ({'with Gabriel' if card.get('for') == 'gabriel' else 'with you'}): "
                       f"{card.get('gabriel_question') or card.get('question') or ''}", 400))
        if card.get("picture") or card.get("picture_missing"):
            out.append(cap(f"picture: {card.get('picture') or card.get('picture_missing')}"))
    for key, n in (("summary", 300), ("rework_notes", 400), ("audit_verdict", 60)):
        if v.get(key):
            txt = str(v[key])
            out.append(cap(f"{key}: {txt[-n:] if key == 'rework_notes' else txt}", n + 20))
    hand = os.path.join(MAIN, "docs", "handoffs", f"{tid}.md")
    if os.path.exists(hand):
        out.append(f"handoff on main: {hand} ({os.path.getsize(hand) // 1024} kB; read its result block and ## Decisions)")
    lines = log_lines(re.escape(tid), 6)
    if lines:
        out.append("log:")
        out += ["  " + x for x in lines]
    return out


def find_output(job: str) -> str | None:
    if os.path.exists(job):
        return job
    # Claude Code keeps them at <temp>/claude/<project hash>/<session id>/tasks/<job>.output
    hits = glob.glob(os.path.join(CLAUDE_TEMP, "*", "*", "tasks", f"{job}*.output")) or \
        glob.glob(os.path.join(CLAUDE_TEMP, "**", "tasks", f"{job}*.output"), recursive=True)
    return max(hits, key=os.path.getmtime) if hits else None


def view_out(job: str, n: int = 40, grep: str = "") -> list:
    path = find_output(job)
    if not path:
        return [f"no output file for {job} under {CLAUDE_TEMP} (give the full path instead)"]
    with open(path, "rb") as f:
        size = os.path.getsize(path)
        f.seek(max(0, size - 2_000_000))
        text = f.read().replace(b"\x00", b"").decode("utf-8", "replace")
    lines = [x for x in text.splitlines() if x.strip()]
    total = len(lines)
    if grep:
        rx = re.compile(grep)
        lines = [x for x in lines if rx.search(x)]
    shown = lines[-n:]
    head = f"{path} | {size // 1024} kB, {total} lines, modified {hm(age_min(os.path.getmtime(path)))} ago"
    head += f" | {len(lines)} match {grep!r}" if grep else ""
    return [head] + [cap(x, 300) for x in shown]


def view_msg(tid: str) -> list:
    live = load(os.path.join(STATE, "live.json"), {}) or {}
    act = (live.get("active") or {}).get(tid)
    if not act:
        return [f"{tid} is not running now: put the change in its spec, or `run2.py hold/unblock {tid} --note ...`"]
    wt = act.get("wt", "?")
    out = [f"{tid} runs on {wt} ({act.get('status')}, {hm(age_min(act.get('since')))})."]
    out.append(f"Reach it: ListAgents, then SendMessage to the session whose name starts with '{wt}-'.")
    proj = os.path.join(PROJECTS, f"C--PX2work-wt2-{wt}")
    tr = sorted(glob.glob(os.path.join(proj, "*.jsonl")), key=os.path.getmtime)
    if tr:
        out.append(f"its transcript: {tr[-1]} (last write {hm(age_min(os.path.getmtime(tr[-1])))} ago)")
    out.append("Also put the change in its spec (commit at a merge gap), so a rework or the audit sees it. "
               "To pause it, tell it to sleep inside a tool call, never to end its turn.")
    return out


def view_up() -> list:
    out = ["== coord up: " + dt.datetime.now().strftime("%Y-%m-%d %H:%M")]
    out += view_state()
    if out[1].startswith("run DOWN"):
        out.append("The run is not live. To start one: start_run.ps1 (run2/coord/README.md, The tools), after the questions"
                   " in COORDINATOR.md section 2.")
    if merges_since_queue_audit(tasks_state()) < 0:
        out.append("No queue-level audit recorded yet: `coord.py queue-audit-done` sets the count from today.")
    markers = glob.glob(os.path.join(WATCH, "watch.*.pid"))
    out.append(f"watch markers: {len(markers)} (a marker can be stale: the Stop hook checks the process)")
    out.append("NEXT: start the watch as a background Bash job (run_in_background), and again after every wake:")
    out.append("  sh C:/PX2work/main/run2/coord/watch_once.sh")
    out.append("Then answer the PARKED lines above, critical first: decide, or ask Gabriel with run2.py escalate.")
    return out


def queue_audit_done() -> list:
    st = tasks_state()
    done = sum(1 for v in st.values() if v.get("status") == "done")
    os.makedirs(STATE, exist_ok=True)
    tmp = os.path.join(STATE, "queue_audit.json.tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"done_at_audit": done, "at": dt.datetime.now().isoformat(timespec="seconds")}, f)
    os.replace(tmp, os.path.join(STATE, "queue_audit.json"))
    return [f"queue-level audit recorded at {done} merged tasks; next one due after {QUEUE_AUDIT_EVERY} more merges"]


def main(argv: list) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    n, grep, pos = 40, "", []
    i = 0
    while i < len(rest):
        if rest[i] in ("-n", "--lines") and i + 1 < len(rest):
            n, i = int(rest[i + 1]), i + 2
        elif rest[i] in ("-g", "--grep") and i + 1 < len(rest):
            grep, i = rest[i + 1], i + 2
        else:
            pos.append(rest[i])
            i += 1
    if cmd == "state":
        lines = view_state() + sign_in_lines(always=False)
    elif cmd == "up":
        lines = view_up()
        lines[1:1] = sign_in_lines(always=True)
    elif cmd == "queue-audit-done":
        lines = queue_audit_done()
    elif cmd in ("task", "out", "msg") and pos:
        lines = {"task": view_task, "msg": view_msg}[cmd](pos[0]) if cmd != "out" else view_out(pos[0], n, grep)
    else:
        print(__doc__)
        return 2
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
