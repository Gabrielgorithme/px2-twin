"""Run watch for the coordinator (written in Run 3, 12-08). Prints one line per event and keeps running.

The coordinator runs it through watch_once.sh (a background job that exits on the first actionable line). Alone:
    python -I C:/PX2work/main/run2/coord/run_watch.py [--milestone ID,ID,...]
It polls every 30 s. At start it prints one STATE line, then only changes:
  NEEDS_HUMAN <id>       a task newly parked with a question (decide it or ask Gabriel); "CRITICAL n waiting" when
                         open tasks depend on it: answer those first (audit 12-21: parks on the chain cost ~15 h)
  REWORK <id>            a task sent back by its audit or merge
  MERGE_RETRY <id>       a merge failed and will be retried
  DONE <id>              a task merged
  MAIN_RED               run2_state/MAIN_RED.md appeared or changed
  RUN_DOWN / RUN_UP      run2.py process gone, or live.json not updated for 5 min
  WINDER_RUNNER_STALE    the FE runner heartbeat is older than 2 min (solves fall back to direct SSH)
  WINDER_AWAY on|off     the runner switched to or from serving every solve on this PC
  WINDER_KILLED          winder_runner.log says it killed a Winder solve
  EXPLORER_RESTARTED     free commit under 8 GB and Windows Explorer held 6 GB or more of graphics memory (mem_guard.py)
  MEMORY_LOW             free RAM or free commit below 0.5 GB, two readings in a row
  DASHBOARD_DOWN / _UP   http://127.0.0.1:8765 did not answer twice in a row
  SW_CRASH / SW_OK       SolidWorks' crash window (SLDEXITAPP) is up, or SLDWORKS has not responded for two readings;
                         the run cannot recover from that by itself (12-11): kill both, start one SLDWORKS, tell the CAD worker
  IDLE_WORKER            fewer tasks running than workers and nothing ready, two readings in a row
  HELD_IDLE <ids>        a worker is free while held tasks are ready: release them (order is set with "priority",
                         holds are for real conflicts only), two readings in a row
  HELD_SUBMITTED <id>    a submitted task (needs_audit, merge_queue) is still held: release it. Two readings in a row,
                         once per task and hold; not for the short holds of land.py --drain
  SIGN_IN <words>        Claude's sign-in ends within 7 days (once a day) or is gone (at once); read every 30 min.
                         "sign-in end unknown" wakes nobody: coord.py up shows it
  ANSWER <id>            Gabriel answered a question in run2_state/questions and it needs you: he chose an option
                         that is not the recommended one, typed text, or run2 has not applied it after 2 min
  FOLLOW_UP <n> new      audit notes marked follow-up were added to run2_state/FOLLOW_UPS.md (queue or close them)
  QUEUE_AUDIT_DUE        25 merges since the last queue-level audit (coord.py queue-audit-done records one)
  FULL_BG <text>         the background full suite on main: a green cycle, red files, load-sensitive files, a problem
  MILESTONE              every task named in --milestone is done (Run 3: the part FE tasks; push to Gabriel)
Read-only, but for coord_watch/run_watch_said.json: what was said, since the watch restarts at every wake.
"""
import json, os, subprocess, sys, time, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coord import sign_in       # noqa: E402


_NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _run(*a, **k):
    """subprocess.run with no console window: a detached tool has no console, so each child (PowerShell,
    taskkill) would otherwise flash one on Gabriel's screen (12-21)."""
    k.setdefault("creationflags", _NOWIN)
    return subprocess.run(*a, **k)

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
STATE = os.environ.get("PX2_STATE", "C:/PX2work/run2_state")
QUEUE = "C:/PX2work/main/run2/QUEUE.json"
QDIR = "C:/PX2work/fe_cache/_winder_queue"
MILESTONE = next((a.split("=", 1)[1] if "=" in a else sys.argv[i + 1] for i, a in enumerate(sys.argv)
                  if a.startswith("--milestone")), "")
MILESTONE = [x for x in MILESTONE.split(",") if x]
READY = ("todo", "rework", "needs_audit", "merge_queue", "merge_retry")
QUESTIONS = f"{STATE}/questions"
QUEUE_AUDIT_EVERY = 25
SUBMITTED = ("needs_audit", "merge_queue")
SIGN_IN_EVERY_S = 1800
SAID = f"{STATE}/coord_watch/run_watch_said.json"
MEM_PS = ("$o=Get-CimInstance Win32_OperatingSystem;'{0} {1}' -f $o.FreePhysicalMemory,$o.FreeVirtualMemory")


def say(msg: str) -> None:
    print(f"{time.strftime('%H:%M')} {msg}", flush=True)


def load(path: str):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def is_up(alive: bool, live_age_s: float, stop_asked: bool) -> bool:
    """A soft stop ends the main loop (live.json is no longer written) while the last sessions finish: not down."""
    return alive and (live_age_s < 300 or stop_asked)


def run_alive() -> bool:
    out = _run(["powershell", "-NoProfile", "-Command",
                          "[bool](Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'run2\\.py.* run ' })"],
                         capture_output=True, text=True).stdout.strip()
    return out != "False"


def free_explorer():
    """mem_guard.py --explorer: its line when it restarted Explorer, else ""."""
    try:
        out = _run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "mem_guard.py"), "--explorer"],
                   capture_output=True, text=True).stdout.strip()
        return out if out.startswith("EXPLORER_RESTARTED") else ""
    except Exception:
        return ""


def memory():
    try:
        out = _run(["powershell", "-NoProfile", "-Command", MEM_PS], capture_output=True, text=True).stdout.split()
        return float(out[0]) / 1048576, float(out[1]) / 1048576
    except Exception:
        return None


SW_PS = ("$x=@(Get-Process SLDEXITAPP -ErrorAction SilentlyContinue).Count;"
         "$h=@(Get-Process SLDWORKS -ErrorAction SilentlyContinue | Where-Object { -not $_.Responding }).Count;'{0} {1}' -f $x,$h")


def sw_state():
    try:
        out = _run(["powershell", "-NoProfile", "-Command", SW_PS], capture_output=True, text=True).stdout.split()
        return int(out[0]), int(out[1])
    except Exception:
        return None


def dashboard_ok() -> bool:
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=10) as r:
            return r.status == 200
    except Exception:
        return False


def waiting_on(tid: str, q: dict | None, st: dict) -> int:
    """Open tasks that depend on tid, directly or down the chain."""
    deps_of: dict = {}
    for t in (q or {}).get("tasks", []):
        for d in t.get("deps", []) or []:
            deps_of.setdefault(d, []).append(t["id"])
    seen, todo = set(), list(deps_of.get(tid, []))
    while todo:
        x = todo.pop()
        if x not in seen:
            seen.add(x)
            todo.extend(deps_of.get(x, []))
    return sum(1 for x in seen if st.get(x, {}).get("status") != "done")


def answers_needing_coordinator(st: dict, said: set) -> list:
    """Answers the coordinator must act on (see ANSWER above): run2 marked the question needs_coordinator (not the
    recommended option, or free text), or an answer file has waited 2 min with the question still open. Each once."""
    out = []
    try:
        names = os.listdir(QUESTIONS)
    except OSError:
        return out
    for n in names:
        if not n.endswith(".json") or n.endswith(".answer.json"):
            continue
        q = load(f"{QUESTIONS}/{n}") or {}
        qid = str(q.get("id") or n[:-5])
        ap = f"{QUESTIONS}/{qid}.answer.json"
        a = q.get("answer") or load(ap) or {}
        key = f"{qid}@{a.get('answered_at', '')}"
        if not a or key in said:
            continue
        opts = list(q.get("options") or [])
        opt = a.get("option")
        label = opts[opt] if isinstance(opt, int) and 0 <= opt < len(opts) else ""
        text = " ".join(str(a.get("text") or "").split())
        what = (label or "own words")[:80] + (f" | text: {text[:120]}" if text and text != label else "")
        if q.get("status") == "needs_coordinator":
            said.add(key)
            out.append(f"ANSWER {qid}: {what} (not the recommended option: you apply it)")
        elif q.get("status", "open") == "open" and os.path.exists(ap) and time.time() - mtime(ap) > 120:
            said.add(key)
            out.append(f"ANSWER {qid}: {what} (answer file not applied after 2 min: run2.py answer {qid})")
    return out


def held_submitted(st: dict, seen: dict, said: dict) -> list:
    """HELD_SUBMITTED lines (see above). seen: the last reading; said: task -> the held_at already reported. The hold
    note is left out: a word in it could match watch_once.sh's drop list."""
    now = {k: str(v.get("held_at")) for k, v in st.items() if v.get("held") and v.get("status") in SUBMITTED
           and not str(v.get("hold_note") or "").startswith("land.py --drain")}
    new = [k for k, h in sorted(now.items()) if seen.get(k) == h and said.get(k) != h]
    seen.clear()
    seen.update(now)
    said.update({k: now[k] for k in new})
    return [f"HELD_SUBMITTED {k} ({st[k]['status']}) is submitted but still held: run2.py release {k}" for k in new]


def sign_in_line(said: dict) -> str:
    """The SIGN_IN line, or "" (see above). said: "t" the last reading, "soon" / "out" the day each was last said."""
    if 0 <= time.time() - float(said.get("t") or 0) < SIGN_IN_EVERY_S:
        return ""
    said["t"] = time.time()
    kind, words = sign_in()
    day = time.strftime("%Y-%m-%d")
    if kind in ("ok", "soon"):
        said.pop("out", None)       # signed in again: the next time it is gone is said at once
    if kind not in ("out", "soon") or said.get(kind) == day:
        return ""
    said[kind] = day
    return f"SIGN_IN {words}"


def save_said(said: dict) -> None:
    try:
        os.makedirs(os.path.dirname(SAID), exist_ok=True)
        with open(SAID + ".tmp", "w", encoding="utf-8", newline="\n") as f:
            json.dump(said, f)
        os.replace(SAID + ".tmp", SAID)
    except OSError:
        pass        # this watch still knows it; only the next one may say it again


def followup_lines() -> list:
    try:
        with open(f"{STATE}/FOLLOW_UPS.md", encoding="utf-8") as f:
            return [x.strip() for x in f if x.lstrip().startswith("- [ ]")]
    except OSError:
        return []


def mtime(path: str) -> float:
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


def main() -> None:
    st0 = (load(f"{STATE}/state.json") or {}).get("tasks", {})
    prev = {k: v.get("status") for k, v in st0.items()}
    say("STATE " + " ".join(f"{k}:{s}" for k, s in sorted(prev.items()) if s not in ("done", "todo")))
    red_m = mtime(f"{STATE}/MAIN_RED.md")
    run_up, runner_ok, dash_ok, away = True, True, True, None
    explorer_t = 0.0
    mem_bad = dash_bad = idle_n = sw_bad = 0
    sw_ok = True
    lp0 = f"{STATE}/winder_runner.log"
    log_size = os.path.getsize(lp0) if os.path.exists(lp0) else 0
    fe_announced = not MILESTONE or all(prev.get(t) == "done" for t in MILESTONE)
    runlog = f"{STATE}/{(load(f'{STATE}/live.json') or {}).get('log') or 'run3.log'}"
    ans_said: set = set()
    answers_needing_coordinator({}, ans_said)       # answers already there at start were seen by an earlier watch
    held_n = 0
    said = load(SAID) or {}
    said_held, said_sign, held_seen = said.setdefault("held", {}), said.setdefault("sign_in", {}), {}
    fu_seen = set(followup_lines())
    qa = load(f"{STATE}/queue_audit.json") or {}
    qa_said = qa.get("done_at_audit")
    runlog_pos = os.path.getsize(runlog) if os.path.exists(runlog) else 0
    while True:
        try:
            # FULL_BG: the background full suite's outcomes (run2.py, 12-09). run3.log mixes UTF-16 (the run's own
            # redirect) and UTF-8 (start_run.ps1), so NUL bytes are dropped and the rest read as UTF-8.
            if os.path.exists(runlog):
                size = os.path.getsize(runlog)
                if size < runlog_pos:
                    runlog_pos = 0
                if size > runlog_pos:
                    with open(runlog, "rb") as f:
                        f.seek(runlog_pos)
                        chunk = f.read(size - runlog_pos)
                    runlog_pos = size
                    for line in chunk.replace(b"\x00", b"").decode("utf-8", "ignore").splitlines():
                        if "background full suite:" in line and any(w in line for w in (
                                "green", "red:", "left out", "cannot make", "do not collect", "load-sensitive")):
                            say("FULL_BG " + line.split("background full suite:", 1)[1].strip()[:220])
            st = (load(f"{STATE}/state.json") or {}).get("tasks")
            if st:
                for k, v in st.items():
                    s, p = v.get("status"), prev.get(k)
                    if s != p:
                        if s == "needs_human":
                            n_wait = waiting_on(k, load(QUEUE), st)
                            crit = f" CRITICAL {n_wait} waiting" if n_wait else ""
                            say(f"NEEDS_HUMAN {k}{crit}: {(v.get('summary') or '')[:200]}")
                        elif (s == "rework" and p in ("doing", "testing", "auditing", "merge_queue", "needs_audit")) or \
                                (s == "doing" and p in ("auditing", "merge_queue", "merge_retry", "needs_audit")):
                            say(f"REWORK {k}")      # the second form: sent back and re-dispatched within one poll
                        elif s == "merge_retry":
                            say(f"MERGE_RETRY {k}")
                        elif s == "done":
                            say(f"DONE {k}")
                prev = {k: v.get("status") for k, v in st.items()}
                fu_new = [x for x in followup_lines() if x not in fu_seen]
                if fu_new:
                    fu_seen.update(fu_new)
                    say(f"FOLLOW_UP {len(fu_new)} new: " + " | ".join(x[6:120] for x in fu_new[:3]))
                for line in answers_needing_coordinator(st, ans_said):
                    say(line)
                for line in held_submitted(st, held_seen, said_held):
                    say(line)
                    save_said(said)
                qa = load(f"{STATE}/queue_audit.json") or {}
                base = qa.get("done_at_audit")
                ndone = sum(1 for s_ in prev.values() if s_ == "done")
                if isinstance(base, int) and ndone - base >= QUEUE_AUDIT_EVERY and qa_said != ("due", base):
                    say(f"QUEUE_AUDIT_DUE {ndone - base} merges since the last queue-level audit")
                    qa_said = ("due", base)
                if not fe_announced and all(prev.get(t) == "done" for t in MILESTONE):
                    say("MILESTONE done: " + " ".join(MILESTONE))
                    fe_announced = True

            t_sign = said_sign.get("t")
            line = sign_in_line(said_sign)
            if line:
                say(line)
            if said_sign.get("t") != t_sign:
                save_said(said)

            m = mtime(f"{STATE}/MAIN_RED.md")
            if m and m != red_m:
                say("MAIN_RED run2_state/MAIN_RED.md written: main is red")
            red_m = m

            live = load(f"{STATE}/live.json") or {}
            up = is_up(run_alive(), time.time() - mtime(f"{STATE}/live.json"), os.path.exists(f"{STATE}/STOP"))
            if up != run_up:
                say("RUN_UP" if up else "RUN_DOWN run2.py gone or live.json stale for 5 min")
            run_up = up

            hb = load(f"{QDIR}/runner_alive.json") or {}
            ok = time.time() - float(hb.get("t") or 0) < 120
            if ok != runner_ok:
                say("WINDER_RUNNER_OK" if ok else "WINDER_RUNNER_STALE heartbeat older than 2 min")
            runner_ok = ok
            a = hb.get("winder_away")
            if away is not None and a is not None and a != away:
                say(f"WINDER_AWAY {'on' if a else 'off'}")
            if a is not None:
                away = a

            lp = f"{STATE}/winder_runner.log"
            if os.path.exists(lp):
                size = os.path.getsize(lp)
                if size > log_size:
                    with open(lp, encoding="utf-8", errors="replace") as f:
                        f.seek(log_size)
                        for line in f.read().splitlines():
                            if "kill" in line.lower() or "re-running it on " in line:
                                say(f"WINDER_KILLED {line.strip()[:200]}")
                log_size = size

            mem = memory()
            if mem:
                ram, commit = mem
                if commit < 8 and time.time() - explorer_t > 1800:       # at most every 30 min
                    explorer_t = time.time()
                    done = free_explorer()
                    if done:
                        say(done)
                mem_bad = mem_bad + 1 if (ram < 0.5 or commit < 0.5) else 0
                if mem_bad == 2:
                    say(f"MEMORY_LOW free RAM {ram:.1f} GB, free commit {commit:.1f} GB")

            sw = sw_state()
            if sw:
                crash_win, hung = sw
                sw_bad = sw_bad + 1 if (crash_win or hung) else 0
                if sw_ok and sw_bad == 2:
                    say(f"SW_CRASH SolidWorks crash window {crash_win}, not responding {hung}: kill SLDWORKS and SLDEXITAPP, "
                        "start one SLDWORKS, message the CAD worker")
                    sw_ok = False
                elif sw_bad == 0 and not sw_ok:
                    say("SW_OK")
                    sw_ok = True

            d = dashboard_ok()
            dash_bad = 0 if d else dash_bad + 1
            if dash_ok and dash_bad == 2:
                say("DASHBOARD_DOWN 8765 not answering")
                dash_ok = False
            elif d and not dash_ok:
                say("DASHBOARD_UP")
                dash_ok = True

            q = load(QUEUE)
            if q and st and up:
                act = live.get("active") or {}
                workers = int(live.get("workers") or 3)
                ready = [t["id"] for t in q["tasks"] if t.get("mode") == "auto" and t["id"] not in act
                         and st.get(t["id"], {}).get("status") in READY and not st[t["id"]].get("held")
                         and all(st.get(dd, {}).get("status") == "done" for dd in t.get("deps", []))]
                idle_n = idle_n + 1 if (len(act) < workers and not ready) else 0
                held_ready = [t["id"] for t in q["tasks"] if t.get("mode") == "auto" and t["id"] not in act
                              and st.get(t["id"], {}).get("status") in READY and st[t["id"]].get("held")
                              and all(st.get(dd, {}).get("status") == "done" for dd in t.get("deps", []))]
                held_n = held_n + 1 if (len(act) < workers and not ready and held_ready) else 0
                if held_n == 2:
                    say(f"HELD_IDLE {len(act)}/{workers} running; held and ready: {' '.join(sorted(held_ready))}")
                if idle_n == 2:
                    held = [k for k, v in st.items() if v.get("held") and v.get("status") != "done"]
                    say(f"IDLE_WORKER {len(act)}/{workers} running, nothing ready; held: {' '.join(sorted(held))}")
        except Exception as e:  # one bad read never stops the watch
            say(f"WATCH_ERROR {type(e).__name__}: {e}")
        time.sleep(30)


if __name__ == "__main__":
    main()
