#!/usr/bin/env python3
"""selftest.py: end-to-end checks of run2.py on a throwaway repository, with a stand-in for `claude`.

    python selftest.py            # all tests
    python selftest.py T03 T09    # some tests

Not under a shell `timeout`: when it runs out, Git Bash kills the run2.py under test and the test fails for that.

Needs git and pytest for the Python that runs it. Touches nothing outside a new folder under the temp directory
(printed at the end, left in place). No network, no real `claude`, no SolidWorks.
Each test is one defect found by the audit of the first kit (RUN2_KIT_AUDIT.md). All must pass before a real run.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

KIT = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
BASE = tempfile.mkdtemp(prefix="run2_selftest_")

FAKE = r'''
import json, os, re, subprocess, sys, time
a = sys.argv[1:]
prompt = a[a.index("-p") + 1]
first = prompt.splitlines()[0]
role = "auditor" if "Auditor" in first else "builder"
tid = re.search(r"— (\S+) \(Tier", first).group(1)
plan = json.load(open(os.environ["FAKE_PLAN"]))
log = os.environ["FAKE_LOG"]
def g(*x):
    return subprocess.run(["git", "-c", "user.name=fake", "-c", "user.email=fake@example.invalid", *x],
                          capture_output=True, text=True).stdout.strip()
lockf = open(log + ".lock", "a+")
if os.name == "nt":
    import msvcrt
    while True:
        try:
            lockf.seek(0)
            msvcrt.locking(lockf.fileno(), msvcrt.LK_NBLCK, 1)
            break
        except OSError:
            time.sleep(0.02)
else:
    import fcntl
    fcntl.flock(lockf.fileno(), fcntl.LOCK_EX)
try:
    calls = [json.loads(l) for l in open(log) if l.strip()] if os.path.exists(log) else []
    n = sum(1 for c in calls if c["task"] == tid and c["role"] == role)
    steps = plan.get(tid + "." + role, [{}])
    step = steps[min(n, len(steps) - 1)]
    rec = {"task": tid, "role": role, "n": n, "branch": g("rev-parse", "--abbrev-ref", "HEAD"), "model": a[a.index("--model") + 1],
           "facts_shown": "- established: " in prompt, "main_diff_prompt": "git diff main...HEAD" in prompt,
           "sees": sorted(f for f in os.listdir(".") if f.endswith(".txt")), "multiline": prompt.count("\n") > 5,
           "resume": "--resume" in a, "sid": a[a.index("--resume") + 1] if "--resume" in a else (a[a.index("--session-id") + 1] if "--session-id" in a else ""),
           "wrapup": "Wrap-up" in first, "own_note": "Its own note:" in prompt, "rework_resume": first.startswith("Rework"), "passed_note": "Already passed on this commit" in prompt,
           "settings": "--settings" in a, "cache_ttl": os.environ.get("CLAUDE_CODE_PROMPT_CACHE_TTL", ""),
           "hook_role": os.environ.get("PX2_HOOK_ROLE", ""),
           "winder_lane": "Winder's, read-only" in prompt, "stop_line": "Stop line: u" in prompt, "read_only": "for reading only" in prompt,
           "effort": a[len(a) - a[::-1].index("--effort")] if "--effort" in a else ""}
    with open(log, "a") as lf:
        lf.write(json.dumps(rec) + "\n")
finally:
    if os.name == "nt":
        lockf.seek(0)
        msvcrt.locking(lockf.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        fcntl.flock(lockf.fileno(), fcntl.LOCK_UN)
    lockf.close()
if os.environ.get("FAKE_TRANSCRIPT") and rec["sid"]:     # a transcript where run2 looks for one (~/.claude/projects)
    tdir = os.path.join(os.path.expanduser("~"), ".claude", "projects", "fake")
    os.makedirs(tdir, exist_ok=True)
    with open(os.path.join(tdir, rec["sid"] + ".jsonl"), "a") as tf:
        tf.write(json.dumps({"type": "assistant", "message": {"id": "m%d" % n, "content": [{"type": "tool_use", "id": "t%d" % n}],
                                                              "usage": {"input_tokens": 1, "cache_read_input_tokens": step.get("ctx", 1000),
                                                                        "output_tokens": 10}}}) + "\n")
if step.get("merge_main"):
    g("merge", "-X", "ours", "-m", "merge main", "main")
for name in step.get("write", []):
    os.makedirs(os.path.dirname(name) or ".", exist_ok=True)
    open(name, "w", newline="\n").write(f"def test_{tid.lower()}():\n    pass\n" if os.path.basename(name).startswith("test_") and name.endswith(".py") else tid + " work\n")
for name in step.get("append", []):         # an edit of a file that exists (the auditor's minor fix)
    open(name, "a", newline="\n").write("fix\n")
if (step.get("write") or step.get("append")) and (role == "builder" or step.get("commit")) and not step.get("nocommit"):
    g("add", "-A"); g("commit", "-qm", tid + " work")
if step.get("spawn_child"):
    c = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(%d)" % step["spawn_child"]])
    open(os.environ["FAKE_PIDS"], "a").write(str(c.pid) + "\n")
time.sleep(step.get("sleep", 0))
while step.get("until") and not os.path.exists(step["until"]):     # a session that ends when the test says so
    time.sleep(0.2)
if step.get("rc"):
    print(step.get("stderr", "usage limit reached"), file=sys.stderr); sys.exit(step["rc"])
if role == "builder":
    if step.get("noblock"):
        text = "working without closing block"
    else:
        blk = {"status": step.get("status", "ready"), "summary": "x", "reason": step.get("reason"), "decision_card": step.get("card"), "ideas": [],
               "established": step.get("established", []), "superseded": step.get("superseded", []), "next": step.get("next"),
               "picture": step.get("picture"), "worst_u": step.get("worst_u")}
        text = "done\n```run2_result\n" + json.dumps(blk) + "\n```"
else:
    v = step.get("verdict", "PASS")
    blk = {"verdict": v, "c1_blockers": ["planted C1"] if v == "REWORK" else [], "notes": [], "summary": "x"}
    text = "audit\n```run2_audit\n" + json.dumps(blk) + "\n```"
print(json.dumps({"type": "result", "is_error": False, "result": text, "total_cost_usd": 2.0, "num_turns": 5, "usage": {}}))
'''


def sh(cmd: list[str], cwd: str, **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def git(cwd: str, *a: str) -> str:
    return sh(["git", *a], cwd).stdout.strip()


def task(tid: str, tier: int = 2, mode: str = "auto", deps: tuple = (), tests: str = "tests/test_ok.py", **extra) -> dict:
    return dict({"id": tid, "tier": tier, "mode": mode, "needs_sw": False, "deps": list(deps), "tests": tests,
                 "title": f"task {tid}", "acceptance": ["line one", "line two"]}, **extra)


# exit codes of a program stopped from outside: 128 + signal (Git Bash's kill and `timeout`), and Ctrl+C on Windows
KILLED_RC = (130, 137, 143, 0xC000013A)


class Ctx:
    def __init__(self, name: str, tasks: list[dict], plan: dict, **settings):
        self.root = os.path.join(BASE, name)
        self.main = os.path.join(self.root, "main")
        os.makedirs(os.path.join(self.main, "tests"))
        os.makedirs(os.path.join(self.main, "run2", "prompts"))
        fake = os.path.join(self.root, "fake_claude.py")
        open(fake, "w", encoding="utf-8").write(FAKE)
        self.plan = os.path.join(self.root, "plan.json")
        json.dump(plan, open(self.plan, "w"))
        self.log = os.path.join(self.root, "calls.jsonl")
        self.pids = os.path.join(self.root, "pids.txt")
        w = lambda rel, text: open(os.path.join(self.main, *rel.split("/")), "w", newline="\n").write(text)
        w("tests/test_ok.py", "def test_ok():\n    assert True\n")
        w("tests/test_full_only.py", "import os\ndef test_no_bad():\n    assert not os.path.exists('bad.txt')\n")
        w("never_passes.py", "def test_never():\n    assert False\n")
        w("notes.txt", "scratch\n")
        w(".gitignore", "__pycache__/\n.pytest_cache/\n")
        for f in ("run2.py", "mergegate.py", "machine.py", "frozen_cad.json"):
            shutil.copy(os.path.join(KIT, f), os.path.join(self.main, "run2", f))
        for p in ("builder.md", "auditor.md", "wrapup.md"):
            shutil.copy(os.path.join(KIT, "prompts", p), os.path.join(self.main, "run2", "prompts", p))
        s = dict({"claude_exe": [PY, fake], "model": "m", "claude_args": ["--output-format", "json"], "python": PY,
                  "max_workers": 2, "omp_threads": 1, "task_timeout_s": 60, "audit_timeout_s": 60,
                  "infra_retry_wait_s": 1, "rate_limit_max_wait_s": 30, "merge_retry_wait_s": 1,
                  "full_suite_every": 1, "max_cost_usd": 0.0, "cad_dir": "", "push": False,
                  # never the default, Gabriel's own folder: T62 left empty 22-byte zips there (12-23)
                  "cad_backup_dir": os.path.join(self.root, "cad_backups"),
                  "merge_gather_s": 0,      # off here: the tests below count trains and suite runs; T122 turns it on
                  # off here: the tests below count and judge targeted runs at merge; T97/T98 turn it on
                  "merge_skip_same_base_targeted": False}, **settings)
        self.settings = s
        json.dump({"settings": s, "tasks": tasks}, open(os.path.join(self.main, "run2", "QUEUE.json"), "w"))
        git(self.main, "init", "-q", "-b", "main", ".")
        git(self.main, "config", "user.name", "selftest")
        git(self.main, "config", "user.email", "selftest@example.invalid")
        git(self.main, "add", "-A")
        git(self.main, "commit", "-qm", "init")

    def env(self) -> dict:
        return dict(os.environ, PX2_ROOT=self.root, FAKE_PLAN=self.plan, FAKE_LOG=self.log, FAKE_PIDS=self.pids,
                    PYTHONDONTWRITEBYTECODE="1", PX2_NO_NOTIFY="1")

    def run(self, *args: str, timeout: int = 180) -> tuple[int, str]:
        try:
            p = sh([PY, "-B", os.path.join(self.main, "run2", "run2.py"), *args], self.main, env=self.env(), timeout=timeout)
            if p.returncode in KILLED_RC:
                # said by name, not left to the asserts: on 12-24 a shell's `timeout 590` around the selftest ended
                # during T02, which then failed as if the run had given up ("A rework, B todo")
                raise RuntimeError(f"run2.py {args[0] if args else ''} was killed from outside (exit code {p.returncode}: a kill, a "
                                   "`timeout` around the selftest, Ctrl+C): this says nothing about the test")
            return p.returncode, p.stdout + p.stderr
        except subprocess.TimeoutExpired:
            return 999, "selftest: run2.py did not return in %d s" % timeout

    def bg(self, *args: str) -> subprocess.Popen:
        return subprocess.Popen([PY, "-B", os.path.join(self.main, "run2", "run2.py"), *args], cwd=self.main, env=self.env(),
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def st(self) -> dict:
        return {k: v["status"] for k, v in self.state().items()}

    def calls(self, tid: str = "", role: str = "") -> list[dict]:
        rows = []
        for line in (open(self.log) if os.path.exists(self.log) else []):
            try:
                rows.append(json.loads(line))
            except ValueError:      # a line the stand-in is writing right now
                pass
        return [r for r in rows if (not tid or r["task"] == tid) and (not role or r["role"] == role)]

    def on_main(self) -> set[str]:
        return set(git(self.main, "ls-files").splitlines())

    def state(self) -> dict:
        p = os.path.join(self.root, "run2_state", "state.json")
        for _ in range(20):
            try:
                return json.load(open(p))["tasks"] if os.path.exists(p) else {}
            except (OSError, ValueError):       # the run is replacing the file this instant
                time.sleep(0.1)
        return {}

    def text(self, name: str) -> str:
        p = os.path.join(self.root, "run2_state", name)
        return open(p, encoding="utf-8").read() if os.path.exists(p) else ""

    def live(self) -> dict:
        try:
            return json.loads(self.text("live.json") or "{}")
        except (OSError, ValueError):
            return {}

    def set_queue(self, tasks: list[dict]) -> None:
        p = os.path.join(self.main, "run2", "QUEUE.json")
        json.dump({"settings": self.settings, "tasks": tasks}, open(p + ".tmp", "w"))
        os.replace(p + ".tmp", p)

    def inbox(self, cmd: str, tid: str, note: str = "") -> None:
        """An order as `run2.py <cmd>` writes it (the CLI checks the ID against the file on disk, not the live run)."""
        d = os.path.join(self.root, "run2_state", "inbox")
        os.makedirs(d, exist_ok=True)
        json.dump({"cmd": cmd, "task": tid, "note": note, "t": ""}, open(os.path.join(d, f"20990101_000000_000000_{cmd}_{tid}.json"), "w"))


def wait_for(cond, timeout: float) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.5)
    return bool(cond())


def alive(pid: int) -> bool:
    if os.name == "nt":
        return str(pid) in sh(["tasklist", "/FI", f"PID eq {pid}", "/NH"], BASE).stdout
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def contain() -> object:
    """Windows: put this process in a job that ends with it, so nothing a test started (a run, its sessions, their
    children) outlives the selftest, also when it is killed (12-23: a T40 child would have blocked start_run). Returns
    the handle, which must stay open; None elsewhere or when Windows refuses."""
    if os.name != "nt":
        return None
    import ctypes
    from ctypes import wintypes as wt

    class Basic(ctypes.Structure):
        _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("LimitFlags", wt.DWORD), ("c", ctypes.c_size_t),
                    ("d", ctypes.c_size_t), ("e", wt.DWORD), ("f", ctypes.c_size_t), ("g", wt.DWORD), ("h", wt.DWORD)]

    class Extended(ctypes.Structure):
        _fields_ = [("Basic", Basic), ("io", ctypes.c_uint64 * 6), ("m", ctypes.c_size_t * 4)]
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = k.GetCurrentProcess.restype = wt.HANDLE
    k.SetInformationJobObject.argtypes = [wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.DWORD]
    k.AssignProcessToJobObject.argtypes = [wt.HANDLE, wt.HANDLE]
    job, info = k.CreateJobObjectW(None, None), Extended()
    info.Basic.LimitFlags = 0x2000          # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    ok = (job and k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))
          and k.AssignProcessToJobObject(job, k.GetCurrentProcess()))
    if not ok:
        print(f"selftest: not contained (Windows error {ctypes.get_last_error()}); look for leftovers", flush=True)
    return job if ok else None


W = lambda *names: {"write": list(names)}
TESTS = []


def test(fn):
    TESTS.append(fn)
    return fn


@test
def T01_a_task_merges():
    c = Ctx("t01", [task("A")], {"A.builder": [W("a.txt")]})
    rc, out = c.run("run", "--workers", "1")
    assert c.st() == {"A": "done"}, (c.st(), out[-600:])
    assert "a.txt" in c.on_main()
    assert c.calls("A", "builder")[0]["multiline"], "the builder did not receive the whole prompt"


@test
def T02_rejected_work_never_reaches_main():
    c = Ctx("t02", [task("A", 3), task("B")], {"A.builder": [W("a_rejected.txt")], "A.auditor": [{"verdict": "REWORK"}],
                                               "B.builder": [W("b.txt")]})
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "needs_human", "B": "done"}, c.st()
    assert "b.txt" in c.on_main() and "a_rejected.txt" not in c.on_main(), c.on_main()
    assert "a_rejected.txt" not in c.calls("B", "builder")[0]["sees"], "B was built on top of A's rejected branch"
    assert len(c.calls("A", "auditor")) == 2, "audit rounds are not capped at 2"


@test
def T03_a_task_starts_from_its_merged_deps():
    c = Ctx("t03", [task("A"), task("B"), task("C", deps=("A", "B"))],
            {"A.builder": [W("a.txt")], "B.builder": [dict(W("b.txt"), sleep=3)], "C.builder": [W("c.txt")]})
    c.run("run", "--workers", "2")
    assert set(c.st().values()) == {"done"}, c.st()
    assert {"a.txt", "b.txt"} <= set(c.calls("C", "builder")[0]["sees"]), c.calls("C", "builder")[0]


@test
def T04_uncommitted_work_is_not_lost():
    c = Ctx("t04", [task("A", 3)], {"A.builder": [dict(W("a.txt"), nocommit=True)]})
    c.run("run", "--workers", "1")
    assert c.st()["A"] != "done" or "a.txt" in c.on_main(), "A is done but its file is not on main"


@test
def T05_no_work_is_not_done_and_attempts_are_capped():
    c = Ctx("t05", [task("A")], {"A.builder": [{}]})
    rc, out = c.run("run", "--workers", "1")
    assert rc != 999, out
    assert c.st() == {"A": "needs_human"}, c.st()
    assert len(c.calls("A", "builder")) <= 3, len(c.calls("A", "builder"))


@test
def T06_failing_targeted_tests_are_capped():
    c = Ctx("t06", [task("A", tests="never_passes.py")], {"A.builder": [W("a.txt")]})
    rc, out = c.run("run", "--workers", "1")
    assert rc != 999, out
    assert c.st() == {"A": "needs_human"} and len(c.calls("A", "builder")) <= 3, (c.st(), len(c.calls()))


@test
def T07_parked_then_unblocked_task_runs_again():
    c = Ctx("t07", [task("A"), task("B")], {"A.builder": [W("a.txt")], "B.builder": [
        {"status": "needs_human", "card": {"question": "pick", "options": ["a", "b"]}}, W("b.txt")]})
    c.run("run", "--workers", "2")
    assert c.st() == {"A": "done", "B": "needs_human"}, c.st()
    c.run("unblock", "B", "--note", "option a")
    c.run("run", "--workers", "2")
    assert c.st()["B"] == "done" and "b.txt" in c.on_main(), c.st()


@test
def T08_restart_after_a_kill_audits_the_right_branch():
    c = Ctx("t08", [task("A", 3), task("B", 3)], {"A.builder": [W("a.txt")], "A.auditor": [{"verdict": "REWORK"}],
                                                  "B.builder": [dict(W("b.txt"), sleep=2)], "B.auditor": [{"sleep": 40}, {}]})
    p = c.bg("run", "--workers", "2")
    for _ in range(60):
        time.sleep(1)
        if c.calls("B", "auditor"):
            break
    c.run("stop", "--now")
    p.wait(timeout=60)
    assert c.st().get("B") == "needs_audit", c.st()
    c.run("run", "--workers", "2")
    last = c.calls("B", "auditor")[-1]
    assert "b.txt" in last["sees"] and "a.txt" not in last["sees"], last
    assert c.st()["B"] == "done", c.st()


@test
def T09_commands_typed_while_the_run_is_alive():
    c = Ctx("t09", [task("A"), task("T", 3, "interactive"), task("U"), task("C", deps=("T",))],
            {"A.builder": [dict(W("a.txt"), sleep=10)], "C.builder": [W("c.txt")],
             "U.builder": [{"status": "needs_human", "card": {"question": "q", "options": ["a", "b"]}}, W("u.txt")]})
    p = c.bg("run", "--workers", "2")
    time.sleep(5)
    rc2, out2 = c.run("run", "--workers", "2")
    c.run("status")
    c.run("done", "T")
    c.run("unblock", "U", "--note", "go with a")
    p.wait(timeout=120)
    assert rc2 not in (0, 999), "a second `run` was allowed to start"
    assert c.st() == {"A": "done", "T": "done", "U": "done", "C": "done"}, c.st()
    assert len(c.calls("A", "builder")) == 1, "A was built twice"


@test
def T10_main_is_never_reset_and_gabriels_edits_survive():
    c = Ctx("t10", [task("A", 3)], {"A.builder": [W("bad.txt")]})
    open(os.path.join(c.main, "notes.txt"), "a").write("Gabriel's uncommitted edit\n")
    open(os.path.join(c.main, "draft.txt"), "w").write("untracked draft\n")
    head = git(c.main, "rev-parse", "HEAD")
    rc, out = c.run("run", "--workers", "1")
    assert rc != 999, out
    assert "Gabriel's uncommitted edit" in open(os.path.join(c.main, "notes.txt")).read(), "the edit in main was wiped"
    assert os.path.exists(os.path.join(c.main, "draft.txt"))
    assert git(c.main, "rev-parse", "HEAD") == head and c.st() == {"A": "needs_human"}, c.st()
    assert len(c.calls("A", "builder")) <= 3


@test
def T11_a_timeout_kills_the_whole_process_tree():
    c = Ctx("t11", [task("A")], {"A.builder": [dict(W("wip.txt"), nocommit=True, spawn_child=600, sleep=120), W("a.txt")]},
            task_timeout_s=5)
    t0 = time.time()
    rc, out = c.run("run", "--workers", "1")
    assert rc != 999 and time.time() - t0 < 90, "the timeout did not end the session"
    time.sleep(1)
    pids = [int(x) for x in open(c.pids).read().split()]
    assert pids and not any(alive(p) for p in pids), "a child of the timed-out session is still running"
    assert c.st() == {"A": "done"} and {"wip.txt", "a.txt"} <= c.on_main(), (c.st(), c.on_main())


@test
def T12_an_auditor_outage_is_not_a_failed_audit():
    c = Ctx("t12", [task("A", 3)], {"A.builder": [W("a.txt")], "A.auditor": [{"rc": 1}, {"rc": 1}, {}]})
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "done"}, c.st()
    assert len(c.calls("A", "builder")) == 1, "the builder was sent back because the auditor crashed"


@test
def T13_a_usage_limit_does_not_park_the_queue():
    c = Ctx("t13", [task("A"), task("B")], {"A.builder": [{"rc": 1}, W("a.txt")], "B.builder": [{"rc": 1}, {"rc": 1}, W("b.txt")]})
    c.run("run", "--workers", "2")
    assert c.st() == {"A": "done", "B": "done"}, c.st()


@test
def T14_a_seeded_task_continues_run_1_work():
    c = Ctx("t14", [task("A", 3, seed="task/A")], {"A.builder": [dict(W("a.txt"), merge_main=True)]})
    git(c.main, "checkout", "-q", "-b", "task/A")
    open(os.path.join(c.main, "seed.txt"), "w").write("run 1 work\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "run 1 work")
    git(c.main, "checkout", "-q", "main")
    open(os.path.join(c.main, "m.txt"), "w").write("main moved on\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "main moved on")
    c.run("run", "--workers", "1")
    assert "seed.txt" in c.calls("A", "builder")[0]["sees"], "the builder did not start from the seed"
    assert c.st() == {"A": "done"} and {"seed.txt", "a.txt", "m.txt"} <= c.on_main(), (c.st(), c.on_main())


@test
def T15_protected_files_cannot_be_changed_by_a_task():
    c = Ctx("t15", [task("A", 3)], {"A.builder": [W("a.txt", "run2/hack.txt")]})
    rc, out = c.run("run", "--workers", "1")
    assert rc != 999, out
    assert c.st() == {"A": "needs_human"} and "run2/hack.txt" not in c.on_main(), (c.st(), c.on_main())


@test
def T16_a_red_main_stops_the_run_before_it_starts():
    c = Ctx("t16", [task("A")], {"A.builder": [W("a.txt")]})
    open(os.path.join(c.main, "bad.txt"), "w").write("x\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "main is red")
    rc, out = c.run("run", "--workers", "1")
    assert rc not in (0, 999) and not c.calls(), (rc, out[-300:])


@test
def T17_a_broken_queue_is_refused_with_a_message():
    c = Ctx("t17", [task("A", deps=("TYPO",))], {})
    rc, out = c.run("run", "--dry-run")
    assert rc != 0 and "Traceback" not in out and "TYPO" in out, out[-400:]


@test
def T18_a_merge_conflict_goes_back_to_the_builder():
    c = Ctx("t18", [task("A"), task("B")], {"A.builder": [W("shared.txt")],
                                           "B.builder": [dict(W("shared.txt"), sleep=4), {"merge_main": True}]})
    c.run("run", "--workers", "2")
    assert c.st() == {"A": "done", "B": "done"}, c.st()
    assert len(c.calls("B", "builder")) == 2


@test
def T19_sw_tasks_wait_for_the_cad_flag_and_run_one_at_a_time():
    c = Ctx("t19", [task("A", needs_sw=True), task("B", needs_sw=True)],
            {"A.builder": [dict(W("a.txt"), sleep=3)], "B.builder": [dict(W("b.txt"), sleep=3)]})
    c.run("run", "--workers", "2")
    assert c.st() == {"A": "todo", "B": "todo"} and not c.calls(), c.st()
    t0 = time.time()
    c.run("run", "--workers", "2", "--cad")
    assert c.st() == {"A": "done", "B": "done"}, c.st()
    assert time.time() - t0 >= 6, "two SolidWorks tasks ran at the same time"


@test
def T20_gabriels_own_task_is_audited_and_merged_like_the_others():
    c = Ctx("t20", [task("T", 3, "interactive"), task("C", deps=("T",))], {"C.builder": [W("c.txt")]})
    rc, out = c.run("hand", "T")
    wt = os.path.join(c.root, "wt2", "hand_T")
    assert rc == 0 and os.path.isdir(wt), out
    open(os.path.join(wt, "t.txt"), "w").write("by hand\n")
    rc, out = c.run("submit", "T")
    assert rc != 0, "submit accepted uncommitted work"
    git(wt, "add", "-A"); git(wt, "-c", "user.name=g", "-c", "user.email=g@example.invalid", "commit", "-qm", "by hand")
    rc, out = c.run("submit", "T")
    assert rc == 0, out
    c.run("run", "--workers", "2")
    assert c.st() == {"T": "done", "C": "done"} and "t.txt" in c.on_main(), (c.st(), c.on_main())
    assert not c.calls("T", "builder") and len(c.calls("T", "auditor")) == 1, c.calls("T")
    assert "t.txt" in c.calls("C", "builder")[0]["sees"]


@test
def T21_a_builder_can_say_a_task_is_not_needed_but_only_gabriel_drops_it():
    c = Ctx("t21", [task("A", 3), task("B", 3), task("C", deps=("A", "B"))],
            {"A.builder": [{"status": "not_needed", "reason": "STR-03 kept the limb root as it is"}],
             "B.builder": [{"status": "not_needed", "reason": "already on main"}, W("b.txt")], "C.builder": [W("c.txt")]})
    c.run("run", "--workers", "2")
    assert c.st() == {"A": "needs_human", "B": "needs_human", "C": "todo"}, c.st()
    needs = open(os.path.join(c.root, "run2_state", "NEEDS_GABRIEL.md"), encoding="utf-8").read()
    assert "no longer needed" in needs and "kept the limb root" in needs and "run2.py done A" in needs, needs[:400]
    assert not c.calls("A", "auditor"), "a task reported as not needed went to audit"
    c.run("done", "A")
    c.run("unblock", "B", "--note", "still needed: do it")
    c.run("run", "--workers", "2")
    assert c.st() == {"A": "done", "B": "done", "C": "done"}, c.st()
    assert len(c.calls("A", "builder")) == 1 and "b.txt" in c.on_main()


@test
def T22_a_cheaper_model_is_used_once_then_the_default_takes_over():
    c = Ctx("t22", [task("A", 3, model="cheap", audit_model="cheap"), task("B", 3)],
            {"A.builder": [W("a.txt"), W("a2.txt")], "A.auditor": [{"verdict": "REWORK"}, {}], "B.builder": [W("b.txt")]})
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "done", "B": "done"}, c.st()
    assert [r["model"] for r in c.calls("A", "builder")] == ["cheap", "m"], c.calls("A", "builder")
    assert [r["model"] for r in c.calls("A", "auditor")] == ["cheap", "m"], c.calls("A", "auditor")
    assert {r["model"] for r in c.calls("B")} == {"m"}


@test
def T23_established_facts_are_shown_to_the_auditor_and_filed_after_a_pass():
    c = Ctx("t23", [task("A", 3), task("B", 3)], {
        "A.builder": [dict(W("a.txt"), established=["peak force at the nut 587 N at E 40 (simulated), docs/x.md"], superseded=["591 N of STR-01"])],
        "B.builder": [dict(W("b.txt"), established=["a claim the auditor rejects"])], "B.auditor": [{"verdict": "REWORK"}]},
        facts_dir="docs/established")
    c.run("run", "--workers", "2")
    assert c.st() == {"A": "done", "B": "needs_human"}, c.st()
    assert c.calls("A", "auditor")[0]["facts_shown"], "the auditor did not see the facts"
    assert "docs/established/A.md" in c.on_main() and "docs/established/B.md" not in c.on_main(), c.on_main()
    text = git(c.main, "show", "main:docs/established/A.md")
    assert "587 N" in text and "Superseded" in text and "591 N" in text, text


@test
def T24_what_is_merged_is_exactly_what_was_audited():
    # 12-21 (Gabriel): an auditor commit that is not a minor text fix is set aside and the task goes back to rework
    c = Ctx("t24", [task("A", 3)], {"A.builder": [W("a.txt")], "A.auditor": [dict(W("sneaked_in.txt"), commit=True), {}]})
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "done"} and "a.txt" in c.on_main(), c.st()
    assert "sneaked_in.txt" not in c.on_main(), "a commit made by the auditor was merged"
    assert git(c.main, "for-each-ref", "refs/run2-kept"), "the auditor's commit was dropped instead of kept aside"
    assert len(c.calls("A", "auditor")) == 2 and len(c.calls("A", "builder")) == 2, "the auditor's commit did not send it back"


@test
def T25_unblock_after_audit_infra_retries_audit_not_builder():
    c = Ctx("t25", [task("A", 3)], {"A.builder": [W("a.txt")],
                                    "A.auditor": [{"rc": 1, "stderr": "internal crash"},
                                                  {"rc": 1, "stderr": "internal crash"}, {}]},
            infra_retries=1)
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "needs_human"}, c.st()
    assert len(c.calls("A", "builder")) == 1
    c.run("unblock", "A", "--note", "retry audit")
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "done"} and "a.txt" in c.on_main(), c.st()
    assert len(c.calls("A", "builder")) == 1, "builder was re-run after an audit outage"


@test
def T26_seeded_branch_diffs_against_main_and_catches_noop():
    c = Ctx("t26", [task("A", 3, seed="task/A")], {"A.builder": [{}, dict(W("a.txt"), merge_main=True)]})
    git(c.main, "checkout", "-q", "-b", "task/A")
    open(os.path.join(c.main, "seed.txt"), "w").write("run 1 work\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "run 1 work")
    git(c.main, "checkout", "-q", "main")
    open(os.path.join(c.main, "m.txt"), "w").write("main moved on\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "main moved on")
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "done"}, c.st()
    assert len(c.calls("A", "builder")) == 2, "seeded no-op was not caught"
    assert c.calls("A", "auditor")[0]["main_diff_prompt"], "auditor was not shown git diff main...HEAD"
    assert {"seed.txt", "a.txt", "m.txt"} <= c.on_main(), c.on_main()


@test
def T27_ops_protected_and_audit_committed_only_on_merge():
    c = Ctx("t27", [task("A", 2), task("B", 3), task("C", 3)],
            {"A.builder": [W("ops/BOARD.json")], "B.builder": [W("bad.txt")], "C.builder": [W("c.txt")]},
            audit_dir="ops/audits")
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "needs_human", "B": "needs_human", "C": "done"}, c.st()
    assert "ops/BOARD.json" not in c.on_main()
    assert "bad.txt" not in c.on_main()
    b_files = git(c.main, "ls-tree", "-r", "--name-only", "run2/B").splitlines()
    assert "ops/audits/B.1.md" not in b_files, f"stale PASS audit committed on failed branch: {b_files}"
    assert "ops/audits/C.1.md" in c.on_main() and "c.txt" in c.on_main(), c.on_main()


@test
def T28_missing_result_block_triggers_rework_not_ready():
    c = Ctx("t28", [task("A", 3)], {"A.builder": [dict(W("a.txt"), noblock=True), W("a2.txt")]})
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "done"}, c.st()
    assert len(c.calls("A", "builder")) == 2, "missing run2_result block did not trigger rework"
    assert len(c.calls("A", "auditor")) == 1 and {"a.txt", "a2.txt"} <= c.on_main()


@test
def T29_parked_sw_task_halts_subsequent_sw_tasks_not_twin_tasks():
    c = Ctx("t29", [task("SW1", 3, needs_sw=True), task("SW2", 3, needs_sw=True), task("TWIN1", 2, needs_sw=False)],
            {"SW1.builder": [{"status": "needs_human", "card": {"question": "sw stuck", "options": ["a"]}}],
             "SW2.builder": [W("sw2.txt")], "TWIN1.builder": [W("twin.txt")]})
    c.run("run", "--workers", "2", "--cad")
    assert c.st() == {"SW1": "needs_human", "SW2": "todo", "TWIN1": "done"}, c.st()
    assert not c.calls("SW2"), "SW2 ran after SW1 parked"
    assert "twin.txt" in c.on_main()


@test
def T30_reopen_command_reruns_done_task():
    c = Ctx("t30", [task("A", 3)], {"A.builder": [W("a.txt"), W("a2.txt")]})
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "done"} and "a.txt" in c.on_main(), c.st()
    rc, out = c.run("reopen", "A", "--note", "upstream changed")
    assert rc == 0, out
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "done"} and "a2.txt" in c.on_main(), c.st()
    assert len(c.calls("A", "builder")) == 2


@test
def T31_critical_path_priority_and_full_suite_on_tier2():
    c = Ctx("t31", [task("LEAF", 2), task("ROOT", 2), task("D1", 2, deps=("ROOT",)),
                    task("D2", 2, deps=("ROOT",)), task("BAD", 2)],
            {"LEAF.builder": [W("leaf.txt")], "ROOT.builder": [W("root.txt")],
             "D1.builder": [W("d1.txt")], "D2.builder": [W("d2.txt")], "BAD.builder": [W("bad.txt")]})
    c.run("run", "--workers", "1")
    bcalls = c.calls(role="builder")
    assert bcalls[0]["task"] == "ROOT", f"expected ROOT first by downstream fan-out, got {[r['task'] for r in bcalls]}"
    assert c.st() == {"LEAF": "done", "ROOT": "done", "D1": "done", "D2": "done", "BAD": "needs_human"}, c.st()
    assert "bad.txt" not in c.on_main()


@test
def T32_the_live_run_rereads_the_queue_and_refuses_a_bad_one():
    c = Ctx("t32", [task("A")], {"A.builder": [dict(W("a.txt"), sleep=30)], "B.builder": [W("b.txt")]})
    p = c.bg("run", "--workers", "2")
    assert wait_for(lambda: c.calls("A", "builder"), 40), "A never started"
    c.set_queue([task("A"), task("B", deps=("C",)), task("C", deps=("B",))])        # a cycle: refused, the run goes on
    assert wait_for(lambda: "cycle" in str(c.live().get("queue", {}).get("error")), 45), c.live()
    assert "refused" in c.text("STATUS.md") and set(c.st()) == {"A"}, c.st()
    c.inbox("done", "M")            # for a task the run does not know yet: kept until a reload brings it
    c.set_queue([task("A", title="renamed while it runs"), task("B", deps=("A",)), task("M", 1, "manual")])
    p.wait(timeout=180)
    assert c.st() == {"A": "done", "B": "done", "M": "done"}, (c.st(), c.text("STATUS.md")[-600:])
    assert len(c.calls("A", "builder")) == 1 and "b.txt" in c.on_main(), c.calls()
    assert "task A" in git(c.main, "log", "-1", "--format=%s", "--grep=run2(A)"), "a running task's definition was changed"
    assert not c.live().get("live") and not c.live().get("queue", {}).get("error"), c.live()


@test
def T33_hold_and_release_without_stopping_the_run():
    c = Ctx("t33", [task("A"), task("B", deps=("A",)), task("H")],
            {"A.builder": [dict(W("a.txt"), sleep=8)], "B.builder": [W("b.txt")], "H.builder": [W("h.txt")]})
    rc, out = c.run("hold", "H", "--note", "waits for a decision")      # no run alive: applied at once
    assert rc == 0 and c.state()["H"]["held"], out
    p = c.bg("run", "--workers", "2")
    assert wait_for(lambda: c.calls("A", "builder"), 40), "A never started"
    rc, out = c.run("hold", "B", "--note", "coordinator: not yet")       # while the run is alive
    assert rc == 0, out
    p.wait(timeout=120)
    assert c.st() == {"A": "done", "B": "todo", "H": "todo"}, c.st()
    assert not c.calls("B") and not c.calls("H"), "a held task was dispatched"
    status = c.text("STATUS.md")
    assert "todo (held)" in status and "not yet" in status and "waits for a decision" in status, status[-800:]
    c.run("release", "B")
    c.run("release", "H")
    c.run("run", "--workers", "2")
    assert c.st() == {"A": "done", "B": "done", "H": "done"}, c.st()


@test
def T34_a_task_built_by_a_coordinator_agent_is_shown_and_never_dispatched():
    c = Ctx("t34", [task("A", 1), task("A2", 1, deps=("A",)), task("A3", 1, deps=("A",)), task("T", 3), task("C", deps=("T",))],
            {"A.builder": [dict(W("a.txt"), sleep=10)], "A2.builder": [W("a2.txt")], "A3.builder": [W("a3.txt")],
             "T.builder": [W("t_by_the_run.txt")], "C.builder": [W("c.txt")]})
    p = c.bg("run", "--workers", "1")
    assert wait_for(lambda: c.calls("A", "builder"), 40), "A never started"
    rc, out = c.run("hand", "T", "--note", "coordinator agent: test brief")
    wt = os.path.join(c.root, "wt2", "hand_T")
    assert rc == 0 and os.path.isdir(wt), out
    assert wait_for(lambda: c.st().get("T") == "hand", 40), c.st()
    ts = c.state()["T"]
    assert "coordinator agent" in ts["hand_note"] and ts["hand_wt"].endswith("hand_T"), ts
    assert wait_for(lambda: c.st().get("A2") == "done" and c.st().get("A3") == "done", 120), c.st()
    time.sleep(4)
    assert p.poll() is None, "the run ended although a hand-built task is still to come"
    assert "Built outside the run" in c.text("STATUS.md") and "coordinator agent" in c.text("STATUS.md")
    rc, out = c.run("hand", "T")
    assert rc == 0, "hand is not idempotent: " + out
    open(os.path.join(wt, "t.txt"), "w").write("by the agent\n")
    git(wt, "add", "-A"); git(wt, "-c", "user.name=g", "-c", "user.email=g@example.invalid", "commit", "-qm", "by the agent")
    rc, out = c.run("submit", "T")
    assert rc == 0, out
    p.wait(timeout=180)
    assert set(c.st().values()) == {"done"}, c.st()
    assert not c.calls("T", "builder") and len(c.calls("T", "auditor")) == 1, c.calls("T")
    assert {"t.txt", "c.txt"} <= c.on_main() and "t_by_the_run.txt" not in c.on_main()


@test
def T35_a_hand_worktree_from_before_is_recognised_and_a_cycle_is_refused_at_start():
    c = Ctx("t35", [task("T", 3, "interactive"), task("U")], {})
    git(c.main, "worktree", "add", "-q", "-b", "run2/T", os.path.join(c.root, "wt2", "hand_T"), "main")
    rc, out = c.run("run", "--dry-run")
    assert rc == 0 and c.st()["T"] == "hand", (c.st(), out[-300:])
    assert "U" in out and "T" not in out.split("Ready tasks:")[-1], out
    c.set_queue([task("T", 3, "interactive", deps=("U",)), task("U", deps=("T",))])
    rc, out = c.run("run", "--dry-run")
    assert rc not in (0, 999) and "cycle" in out and "Traceback" not in out, out[-400:]


@test
def T36_a_solidworks_task_that_only_merges_frees_solidworks():
    c = Ctx("t36", [task("A", 1, needs_sw=True), task("B", 1, needs_sw=True), task("C", 1, needs_sw=True)],
            {"A.builder": [W("a.txt")], "B.builder": [dict(W("b.txt"), sleep=12)], "C.builder": [W("c.txt")]})
    open(os.path.join(c.main, "tests", "test_slow_merge.py"), "w", newline="\n").write(
        "import os, time\ndef test_slow_at_merge():\n    if os.path.basename(os.getcwd()) == 'merge':\n        time.sleep(30)\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "a full suite that is slow in the merge worktree")
    p = c.bg("run", "--workers", "3", "--cad", "--skip-preflight")
    assert wait_for(lambda: c.calls("B", "builder"), 90), "B never started"
    assert c.st()["A"] == "merge_queue", ("B waited for A's merge to end: SolidWorks stayed reserved", c.st())
    assert wait_for(lambda: c.live().get("sw", {}).get("merging") == ["A"] and c.live()["sw"]["busy_by"] == ["B"], 10), c.live().get("sw")
    time.sleep(6)       # B is still building (12 s): a third worker is free, but SolidWorks is not
    assert not c.calls("C"), "C started while B was building: two SolidWorks builders at once"
    p.wait(timeout=300)
    assert c.st() == {"A": "done", "B": "done", "C": "done"}, c.st()


@test
def T37_a_malformed_queue_is_refused_and_the_live_run_goes_on():
    c = Ctx("t37", [task("A")], {"A.builder": [dict(W("a.txt"), sleep=50)], "B.builder": [W("b.txt")]})
    p = c.bg("run", "--workers", "2")
    assert wait_for(lambda: c.calls("A", "builder"), 40), "A never started"
    c.set_queue([task("A"), dict(task("B"), deps=[["A"]])])         # a dep that is a list
    assert wait_for(lambda: "list of task ids" in str(c.live().get("queue", {}).get("error")), 45), c.live().get("queue")
    assert p.poll() is None and "refused" in c.text("STATUS.md"), "the run died on a malformed QUEUE.json"
    c.set_queue([task("A"), dict(task("B"), id=["B"])])               # an id that is a list
    assert wait_for(lambda: "task id must be" in str(c.live().get("queue", {}).get("error")), 45), c.live().get("queue")
    assert p.poll() is None, "the run died on a malformed QUEUE.json"
    c.set_queue([task("A"), task("B", deps=("A",))])
    p.wait(timeout=180)
    assert c.st() == {"A": "done", "B": "done"}, c.st()
    assert not c.live().get("live") and not c.live()["queue"]["error"] and "LIVE" not in c.text("STATUS.md")[:300], c.live()


@test
def T38_a_refused_submit_changes_nothing():
    c = Ctx("t38", [task("T", 1)], {})
    wt = os.path.join(c.root, "wt2", "hand_T")
    head = lambda: git(wt, "rev-parse", "--abbrev-ref", "HEAD")
    rc, out = c.run("hand", "T")
    assert rc == 0 and c.st()["T"] == "hand", out
    rc, out = c.run("submit", "T")
    assert rc == 1 and "no commit" in out and head() == "run2/T" and c.st()["T"] == "hand", (out, head())
    open(os.path.join(wt, "t.txt"), "w").write("by hand\n")
    git(wt, "add", "-A"); git(wt, "-c", "user.name=g", "-c", "user.email=g@example.invalid", "commit", "-qm", "by hand")
    p = os.path.join(c.root, "run2_state", "state.json")

    def set_status(s: str) -> None:
        d = json.load(open(p))
        d["tasks"]["T"]["status"] = s
        json.dump(d, open(p, "w"))

    set_status("doing")                 # as if a live run were building it
    rc, out = c.run("submit", "T")
    assert rc == 1 and "doing" in out and head() == "run2/T", (out, head())
    set_status("hand")
    rc, out = c.run("submit", "T")
    assert rc == 0 and head() == "HEAD" and c.st()["T"] == "needs_audit", (out, head(), c.st())
    c.run("run", "--workers", "1")
    assert c.st() == {"T": "done"} and "t.txt" in c.on_main(), c.st()
    rc, out = c.run("submit", "T")
    assert rc == 1 and "done" in out, out


@test
def T39_startup_never_switches_a_done_or_needs_human_task_and_drops_stale_orders():
    c = Ctx("t39", [task("D"), task("N", needs_sw=True), task("S", needs_sw=True), task("U")], {})
    os.makedirs(os.path.join(c.root, "run2_state"), exist_ok=True)
    card = {"question": "keep the limb root?", "options": ["yes", "no"], "recommendation": "yes"}
    json.dump({"merges_since_full": 0, "green_sha": "", "tasks": {"D": {"status": "done"},
               "N": {"status": "needs_human", "decision_card": card}}},
              open(os.path.join(c.root, "run2_state", "state.json"), "w"))
    for k in ("D", "N"):
        git(c.main, "worktree", "add", "-q", "-b", f"run2/{k}", os.path.join(c.root, "wt2", f"hand_{k}"), "main")
    c.inbox("done", "GONE")         # an order for a task that is not in the queue the run reads
    old = time.time() - 60
    os.utime(os.path.join(c.root, "run2_state", "inbox", "20990101_000000_000000_done_GONE.json"), (old, old))
    rc, out = c.run("run", "--dry-run", "--cad")
    s = c.state()
    assert rc == 0 and s["D"]["status"] == "done" and s["N"]["status"] == "needs_human", (c.st(), out[-400:])
    assert s["N"]["decision_card"] == card, s["N"]
    ready = out.split("Ready tasks:")[-1]
    assert "U" in ready and "S" not in ready and "N" not in ready, out      # the SolidWorks halt still holds
    assert os.path.exists(os.path.join(c.root, "run2_state", "inbox", "dropped", "20990101_000000_000000_done_GONE.json")), out
    assert "GONE" in c.text("inbox_dropped.log") and "dropped" in out, out


@test
def T40_two_hand_built_solidworks_tasks_in_a_chain_never_deadlock():
    c = Ctx("t40", [task("A", 1, needs_sw=True), task("B", 1, needs_sw=True, deps=("A",))], {})
    for k in ("A", "B"):
        rc, out = c.run("hand", k)
        assert rc == 0, out
        wt = os.path.join(c.root, "wt2", f"hand_{k}")
        open(os.path.join(wt, f"{k.lower()}.txt"), "w").write("by hand\n")
        git(wt, "add", "-A"); git(wt, "-c", "user.name=g", "-c", "user.email=g@example.invalid", "commit", "-qm", f"{k} by hand")
    rc, out = c.run("submit", "A")
    assert rc == 0, out
    p = c.bg("run", "--workers", "2", "--cad", "--skip-preflight")
    assert wait_for(lambda: c.st().get("A") == "done", 120), ("A's audit waited for B, which waits for A", c.st())
    assert wait_for(lambda: c.live().get("sw", {}).get("busy_by") == ["B"], 30), c.live().get("sw")    # B can be built now
    rc, out = c.run("submit", "B")
    assert rc == 0, out
    p.wait(timeout=180)
    assert c.st() == {"A": "done", "B": "done"} and {"a.txt", "b.txt"} <= c.on_main(), c.st()


@test
def T41_one_failing_or_hanging_shard_fails_the_whole_full_suite():
    c = Ctx("t41", [task("A", 2), task("BAD", 2), task("SLOW", 2)],
            {"A.builder": [W("a.txt")], "BAD.builder": [W("bad.txt")], "SLOW.builder": [W("slow.txt")]},
            suite_shards=3, suite_timeout_s=25, merge_retries=0)
    for k in range(4):      # enough files for three shards; test_slow hangs only once slow.txt is merged
        open(os.path.join(c.main, "tests", f"test_more{k}.py"), "w", newline="\n").write(f"def test_more{k}():\n    assert True\n")
    open(os.path.join(c.main, "tests", "test_slow.py"), "w", newline="\n").write(
        "import os, time\ndef test_hangs():\n    if os.path.exists('slow.txt'):\n        time.sleep(120)\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "more test files")
    rc, out = c.run("run", "--workers", "1", timeout=400)       # the preflight runs the sharded suite on main too
    s = c.state()
    assert c.st() == {"A": "done", "BAD": "needs_human", "SLOW": "needs_human"}, (c.st(), out[-600:])
    assert "a.txt" in c.on_main() and not {"bad.txt", "slow.txt"} & c.on_main(), c.on_main()
    bad = s["BAD"]["decision_card"]["recommendation"]
    assert "in 3 parallel shards" in bad and "test_no_bad" in bad and " fail " in bad, bad
    assert "timed out" in s["SLOW"]["decision_card"]["question"], s["SLOW"]["decision_card"]
    times = json.loads(c.text("suite_durations.json") or "{}")
    assert {"tests/test_ok.py", "tests/test_full_only.py", "tests/test_more3.py"} <= set(times), times


def slow_suite(c: Ctx, seconds: int = 20) -> None:
    """A full suite that takes `seconds` in the merge worktree and leaves one line per run in <root>/suite_runs.txt,
    so tasks pile up behind a merge and the number of suite runs can be counted. The tasks of these tests have no
    targeted tests: a targeted run would wait behind the suite (TEST_LOCK) and the tasks would arrive one by one."""
    open(os.path.join(c.main, "tests", "test_slow_merge.py"), "w", newline="\n").write(
        "import os, time\ndef test_slow_at_merge():\n    if os.path.basename(os.getcwd()) == 'merge':\n"
        "        open(os.path.join(os.environ['PX2_ROOT'], 'suite_runs.txt'), 'a').write('run\\n')\n"
        f"        time.sleep({seconds})\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "a full suite that is slow in the merge worktree")


def suite_runs(c: Ctx) -> int:
    p = os.path.join(c.root, "suite_runs.txt")
    return len(open(p).read().split()) if os.path.exists(p) else 0


@test
def T42_tasks_waiting_to_merge_go_in_one_train_with_one_suite_run():
    c = Ctx("t42", [task("A", tests=""), task("B", tests=""), task("C", tests="")],
            {"A.builder": [W("a.txt")], "B.builder": [dict(W("b.txt"), sleep=3)], "C.builder": [dict(W("c.txt"), sleep=3)]},
            audit_dir="ops/audits")
    slow_suite(c)
    rc, out = c.run("run", "--workers", "3", "--skip-preflight", timeout=300)
    assert c.st() == {"A": "done", "B": "done", "C": "done"}, (c.st(), out[-600:])
    assert {"a.txt", "b.txt", "c.txt"} <= c.on_main(), c.on_main()
    assert "merge train: B, C merged together" in out or "merge train: C, B merged together" in out, out[-900:]
    assert suite_runs(c) == 2, f"A alone, then B and C together: 2 suite runs expected, got {suite_runs(c)}"
    merges = git(c.main, "log", "--merges", "--format=%s").splitlines()
    assert sorted(merges) == ["run2(A): task A", "run2(B): task B", "run2(C): task C"], merges      # one merge commit each
    assert {"ops/audits/A.1.md", "ops/audits/B.1.md", "ops/audits/C.1.md"} <= c.on_main(), c.on_main()
    for k in "ABC":
        assert f"{k} merged into main" in out, out[-900:]
    assert git(c.main, "status", "--porcelain") == "", "main is not clean after the train"


@test
def T43_a_train_that_fails_sends_back_only_the_task_that_broke_it():
    c = Ctx("t43", [task("A", tests=""), task("GOOD", tests=""), task("BAD", tests="")],
            {"A.builder": [W("a.txt")], "GOOD.builder": [dict(W("good.txt"), sleep=3)],
             "BAD.builder": [dict(W("bad.txt"), sleep=3), {"sleep": 40}]})       # bad.txt fails tests/test_full_only.py
    slow_suite(c)
    p = c.bg("run", "--workers", "3", "--skip-preflight")
    try:
        assert wait_for(lambda: c.st().get("GOOD") == "done" and len(c.calls("BAD", "builder")) == 2, 240), c.st()
        s = c.state()
        note = s["BAD"]["rework_notes"]
        assert note.startswith("Tests fail once your branch is merged with main (full suite); main was not changed:\n(Merge train: "), note[:300]
        assert "test_no_bad" in note and "parallel shards" in note, note      # the suite's own output, as without a train
        assert s["BAD"]["merge_fails"] == 1 and s["GOOD"]["merge_fails"] == 0, (s["BAD"]["merge_fails"], s["GOOD"]["merge_fails"])
        assert len(c.calls("GOOD", "builder")) == 1 and len(c.calls("GOOD", "auditor")) == 1, "GOOD was sent back with BAD"
        assert {"a.txt", "good.txt"} <= c.on_main() and "bad.txt" not in c.on_main(), c.on_main()
        assert suite_runs(c) == 3, f"A, the train GOOD+BAD, then GOOD without BAD: 3 suite runs expected, got {suite_runs(c)}"
        assert s["BAD"]["merge_red"] == ["tests/test_full_only.py"] and not s["GOOD"].get("merge_red"), \
            "the innocent car must not carry (and run once more) the red files of the one that broke the train"
    finally:
        c.run("stop", "--now")
        p.wait(timeout=120)


@test
def T44_a_task_that_conflicts_with_one_ahead_in_the_train_waits_and_is_judged_against_main():
    c = Ctx("t44", [task("X", tests=""), task("A", tests=""), task("B", tests="")],
            {"X.builder": [W("x.txt")], "A.builder": [dict(W("shared.txt"), sleep=2)],
             "B.builder": [dict(W("shared.txt"), sleep=8), {"merge_main": True}]})
    slow_suite(c)
    rc, out = c.run("run", "--workers", "3", "--skip-preflight", timeout=300)
    assert c.st() == {"X": "done", "A": "done", "B": "done"}, (c.st(), out[-600:])
    assert "B does not merge on top of the tasks ahead of it" in out, out[-900:]
    assert len(c.calls("B", "builder")) == 2 and len(c.calls("A", "builder")) == 1, "the conflict did not go to B alone"
    assert c.state()["B"]["conflicts"] == 1, c.state()["B"]["conflicts"]


@test
def T45_the_number_of_shards_follows_free_memory_and_idle_cores():
    import importlib.util
    spec = importlib.util.spec_from_file_location("run2_under_test", os.path.join(KIT, "run2.py"))
    r2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r2)
    s = dict(r2.DEFAULTS, suite_shards=3)
    assert r2.pick_shards(s, (1.0, 2.0), 0.0)[0] == 3, "suite_shards_max 0 must keep the fixed number"
    s["suite_shards_max"] = 6
    n = lambda ram, commit, idle: r2.pick_shards(s, (ram, commit), idle)[0]
    why = lambda ram, commit, idle: r2.pick_shards(s, (ram, commit), idle)[1]
    assert n(12.0, 40.0, 10.0) == 6 and "decided by the maximum" in why(12.0, 40.0, 10.0), "an idle PC with free memory gets the maximum"
    # commit is the hard limit (MemoryError comes from it): the only thing that goes below suite_shards
    assert n(12.0, 9.0, 10.0) == 1, "SolidWorks or an FE run holds the commit: (9 - 6 reserve) / 2 GB a shard = 1"
    assert n(12.0, 10.5, 10.0) == 2 and "decided by free commit" in why(12.0, 10.5, 10.0), why(12.0, 10.5, 10.0)
    assert n(12.0, 2.0, 10.0) == 1, "never less than one process"
    assert n(12.0, 14.5, 10.0) == 4, "above suite_shards commit still limits: (14.5 - 6) / 2 = 4"
    # free RAM and idle cores are soft: they only limit going above suite_shards, never below it
    assert n(3.4, 40.0, 10.0) == 3, "tonight's PC (3.4 GB free RAM): suite_shards kept, not 2"
    assert "suite_shards kept (free RAM is low" in why(3.4, 40.0, 10.0), why(3.4, 40.0, 10.0)
    assert n(0.2, 40.0, 10.0) == 3 and n(12.0, 40.0, 0.4) == 3 and n(0.2, 40.0, 0.0) == 3, "soft limits never go below suite_shards"
    assert "suite_shards kept (idle cores is low" in why(12.0, 40.0, 0.4), why(12.0, 40.0, 0.4)
    assert n(5.5, 40.0, 10.0) == 4 and "decided by free RAM" in why(5.5, 40.0, 10.0), "above suite_shards RAM limits: (5.5 - 1) / 1 = 4"
    assert n(12.0, 40.0, 4.3) == 4 and "decided by idle cores" in why(12.0, 40.0, 4.3), "above suite_shards: one shard per idle core"
    assert n(3.4, 9.0, 0.0) == 1, "low commit wins over the floor: min(suite_shards, commit cap)"
    assert r2.pick_shards(s, None, None)[0] == 3, "memory not readable: the fixed number"
    assert r2.pick_shards(s, (12.0, 40.0), None)[0] == 6
    if os.name == "nt":
        mem, idle = r2.free_memory_gb(), r2.idle_cores(0.2)
        assert mem and 0 < mem[0] < 4096 and 0 < mem[1] < 4096, mem
        assert idle is not None and 0 <= idle <= (os.cpu_count() or 1) + 0.5, idle
    # end to end: the run reads the PC, never asks for more than the maximum, and says what it chose
    c = Ctx("t45", [task("BAD")], {"BAD.builder": [W("bad.txt")]}, suite_shards=2, suite_shards_max=3,
            suite_commit_reserve_gb=0.0, suite_ram_reserve_gb=0.0, suite_shard_commit_gb=0.1, suite_shard_ram_gb=0.1)
    c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    card = c.state()["BAD"]["decision_card"]["recommendation"]
    assert c.st() == {"BAD": "needs_human"} and "test_no_bad" in card, (c.st(), card)
    assert re.search(r"full suite in [23] parallel shards .*of at most 3, decided by [^)]+\)", card), card       # never below suite_shards here


def recorder(c: Ctx, rel: str, extra: str = "") -> None:
    """A passing test file that leaves its own name in <root>/test_runs.txt each time it runs in the merge worktree.
    `extra` is added to its text (a file name it 'reads', or a failing check)."""
    open(os.path.join(c.main, *rel.split("/")), "w", newline="\n").write(
        "import os\ndef test_rec():\n    if os.path.basename(os.getcwd()) == 'merge':\n"
        f"        open(os.path.join(os.environ['PX2_ROOT'], 'test_runs.txt'), 'a').write('{rel}\\n')\n{extra}")


def test_runs(c: Ctx) -> list[str]:
    p = os.path.join(c.root, "test_runs.txt")
    return open(p).read().split() if os.path.exists(p) else []


def light_setup(c: Ctx, readers: dict[str, str]) -> None:
    """The real light-merge readers as recorders, a test that reads nothing of it, a classification.json to edit,
    and a slow full suite that counts its runs (suite_runs)."""
    os.makedirs(os.path.join(c.main, "data", "cad_snapshots"))
    open(os.path.join(c.main, "data", "cad_snapshots", "classification.json"), "w", newline="\n").write("{}\n")
    for rel in ("tests/test_line_endings.py", "tests/test_drift.py", "tests/test_unrelated.py"):
        recorder(c, rel)
    for rel, extra in readers.items():
        recorder(c, rel, extra)
    slow_suite(c, 6)


@test
def T46_a_docs_and_snapshot_only_branch_takes_the_light_path():
    c = Ctx("t46", [task("A", 3)], {"A.builder": [W("docs/handoffs/A.md", "docs/cad/A.md", "data/cad_snapshots/2026_A.json",
                                                    "data/cad_snapshots/classification.json")]})
    light_setup(c, {"tests/test_reads_handoff.py": "# parses docs/handoffs/A.md\n"})
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"A": "done"}, (c.st(), out[-600:])
    assert {"docs/handoffs/A.md", "data/cad_snapshots/2026_A.json"} <= c.on_main(), c.on_main()
    assert suite_runs(c) == 0, "the full suite ran for a docs + new snapshot branch"
    assert "light merge of A: only light paths changed (4 file(s)" in out, out[-900:]
    ran = test_runs(c)
    assert {"tests/test_line_endings.py", "tests/test_drift.py", "tests/test_reads_handoff.py"} <= set(ran), ran
    assert "tests/test_unrelated.py" not in ran, ("a test that reads none of the changed files ran", ran)
    assert c.state()["A"]["suite_s"] > 0, "the light tests' time is not recorded like the suite's"


@test
def T47_a_failing_light_test_sends_the_task_to_rework_like_the_full_suite():
    c = Ctx("t47", [task("BAD", 3)], {"BAD.builder": [W("docs/handoffs/BAD.md"), W("docs/handoffs/BAD.md", "docs/cad/BAD.md")]})
    light_setup(c, {"tests/test_reads_bad.py": "def test_no_bad_handoff():\n    assert not os.path.exists('docs/handoffs/BAD.md')\n"})
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"BAD": "needs_human"}, (c.st(), out[-600:])
    assert len(c.calls("BAD", "builder")) == 2, "the first light failure did not send BAD back to its builder"
    s = c.state()["BAD"]
    card = s["decision_card"]
    assert "tests fail after merging with main, twice" in card["question"], card
    assert "test_no_bad_handoff" in card["recommendation"] and "light merge of BAD" in card["recommendation"], card
    assert suite_runs(c) == 0 and "docs/handoffs/BAD.md" not in c.on_main(), (suite_runs(c), c.on_main())


@test
def T48_which_changes_are_light():
    import importlib.util
    spec = importlib.util.spec_from_file_location("run2_under_test", os.path.join(KIT, "run2.py"))
    r2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r2)
    pats = r2.DEFAULTS["light_merge_paths"]
    dec = lambda changes, p=pats: r2.light_merge_decision(p, changes)
    cad = [("A", "data/cad_snapshots/2026-12-05_CAD-GAB2B_cam_mirror.json"), ("M", "data/cad_snapshots/classification.json"),
           ("A", "docs/cad/CAD-GAB2B.md"), ("M", "docs/handoffs/CAD-GAB2B.md"), ("D", "docs/old.md")]
    assert dec({"CAD": cad})[0], dec({"CAD": cad})
    # (2) anything else goes to the full suite, and the reason names the file
    for row in [("M", "x.py"), ("A", "px2_twin/core/new.py"), ("M", "px2_twin/web/3d/README.md"), ("M", "data/presets/p.json"),
                ("M", "run2/run2.py"), ("A", "docs/core/tool.py"), ("M", "docs/trigger_v3/spec.json"),
                ("M", "data/cad_snapshots/2026-12-01_asbuilt.json"), ("D", "data/cad_snapshots/old.json"),
                ("A", "data/cad_exports/x/mass_properties.json"), ("M", "README.md"), ("A", "docsx/a.md")]:
        light, why = dec({"CAD": cad, "T": [("A", "docs/handoffs/T.md"), row]})
        assert not light and why == f"T {dict(A='adds', D='deletes').get(row[0], 'changes')} {row[1]}, not a light path", (row, why)
    # (3) a train is light only when every task is
    light, why = dec({"A": cad, "B": [("M", "b.py")]})
    assert not light and why.startswith("B changes b.py"), why
    assert dec({"A": cad, "C": [("A", "docs/handoffs/C.md")]})[0]
    assert not dec({"A": cad, "E": []})[0], "a task with no file is not light"
    # (4) an empty setting turns it off
    for off in ([], None, ""):
        light, why = r2.light_merge_decision(r2.light_paths_setting({"light_merge_paths": off}), {"CAD": cad})
        assert not light and "off" in why, (off, why)
    g = r2.glob_regex("docs/**/*.md")
    assert g.match("docs/x.md") and g.match("docs/a/b/x.md") and not g.match("docs/x.mdx") and not g.match("docsx/a.md")
    assert not r2.glob_regex("docs/*.md").match("docs/a/x.md") and r2.glob_regex("data/cad_snapshots/**").match("data/cad_snapshots/a/b.json")
    # the test list: the tasks' own tests, the fixed ones that exist, the folder readers, the tests that name a file
    d = tempfile.mkdtemp(prefix="t48_", dir=BASE)
    for rel, text in {"tests/test_line_endings.py": "", "tests/test_drift.py": "", "tests/test_core_line_endings.py": "",
                      "tests/test_named.py": "x = 'docs/handoffs/AS-SIZE.md'\n", "tests/test_other.py": "",
                      "px2_twin/sims/s/test_sim.py": "p = 'AS-SIZE.md'\n", "px2_twin/sims/s/helper.py": "'AS-SIZE.md'\n"}.items():
        os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True)
        open(os.path.join(d, rel), "w").write(text)
    tl = r2.light_merge_tests(d, [{"tests": "tests/test_own.py tests/test_drift.py"}],
                              ["docs/handoffs/AS-SIZE.md", "data/cad_snapshots/new.json"])
    assert tl == ["tests/test_own.py", "tests/test_drift.py", "tests/test_line_endings.py",
                  "px2_twin/sims/s/test_sim.py", "tests/test_named.py"], tl
    assert "tests/test_core_line_endings.py" in r2.light_merge_tests(d, [], ["docs/core/x.md"])


@test
def T49_a_train_with_one_heavy_branch_runs_the_full_suite():
    c = Ctx("t49", [task("X", tests=""), task("A", tests=""), task("B", tests="")],
            {"X.builder": [W("x.txt")], "A.builder": [dict(W("data/cad_snapshots/classification.json"), sleep=3)],
             "B.builder": [dict(W("b.py"), sleep=3)]})
    slow_suite(c)
    rc, out = c.run("run", "--workers", "3", "--skip-preflight", timeout=300)
    assert c.st() == {"X": "done", "A": "done", "B": "done"}, (c.st(), out[-600:])
    assert "merge train: A, B merged together" in out or "merge train: B, A merged together" in out, out[-900:]
    assert "full suite for X: X adds x.txt, not a light path" in out, out[-900:]
    assert re.search(r"full suite for (A, B|B, A): B adds b\.py, not a light path", out), out[-900:]
    assert "light merge" not in out and suite_runs(c) == 2, (suite_runs(c), out[-900:])


@test
def T50_an_empty_light_merge_paths_turns_it_off():
    c = Ctx("t50", [task("A", 3)], {"A.builder": [W("docs/handoffs/A.md")]}, light_merge_paths=[])
    light_setup(c, {})
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"A": "done"}, (c.st(), out[-600:])
    assert suite_runs(c) == 1 and "full suite for A: light merge off (light_merge_paths is empty)" in out, (suite_runs(c), out[-900:])
    assert "tests/test_unrelated.py" in test_runs(c), "the full suite did not run every test file"


@test
def T51_broader_light_merge_handles_docs_fe_fields_and_cad_exports():
    pats = ["docs/**", "data/cad_snapshots/classification.json", "new:data/cad_snapshots/**",
            "new:data/fe_fields/**", "new:data/cad_exports/**"]
    c = Ctx("t51", [task("A", 3)],
            {"A.builder": [W("docs/carriage/MID-BR/bridge.py", "docs/ballistics/out.json",
                             "data/fe_fields/Slider/L1.json", "data/cad_exports/exp1/mass.json")]},
            light_merge_paths=pats)
    light_setup(c, {"tests/test_validation.py": ""})
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"A": "done"}, (c.st(), out[-600:])
    assert suite_runs(c) == 0, "the full suite ran for docs + new fe_fields/cad_exports"
    assert "light merge of A:" in out, out[-900:]
    ran = set(test_runs(c))
    assert {"tests/test_line_endings.py", "tests/test_validation.py"} <= ran, ran
    assert "tests/test_unrelated.py" not in ran, ran
    import importlib.util
    spec = importlib.util.spec_from_file_location("run2_t51", os.path.join(KIT, "run2.py"))
    r2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r2)
    assert r2.light_merge_decision(pats, {"X": [("A", "data/fe_fields/a/b.json")]})[0]
    assert not r2.light_merge_decision(pats, {"X": [("M", "data/fe_fields/a/b.json")]})[0]
    assert not r2.light_merge_decision(pats, {"X": [("M", "data/cad_exports/a/b.step")]})[0]


@test
def T52_affected_merge_runs_only_impacted_tests_and_periodic_full_suite():
    c = Ctx("t52",
            [task("A", 3), task("B", 3, deps=("A",)), task("C", 3, deps=("B",))],
            {"A.builder": [W("px2_twin/sims/bolt/rail.py")],
             "B.builder": [W("px2_twin/sims/shot/sim.py")],
             "C.builder": [W("px2_twin/sims/bolt/rail.py")]},
            merge_affected_only=True, tier3_always_full=False, full_suite_every=3, light_merge_paths=[], suite_shards=2)
    for d_rel in ("px2_twin/sims/bolt", "px2_twin/sims/shot"):
        os.makedirs(os.path.join(c.main, *d_rel.split("/")), exist_ok=True)
    open(os.path.join(c.main, "px2_twin", "__init__.py"), "w").write("")
    open(os.path.join(c.main, "px2_twin", "sims", "__init__.py"), "w").write("")
    open(os.path.join(c.main, "px2_twin", "sims", "bolt", "__init__.py"), "w").write("")
    open(os.path.join(c.main, "px2_twin", "sims", "shot", "__init__.py"), "w").write("")
    open(os.path.join(c.main, "px2_twin", "sims", "bolt", "rail.py"), "w").write("X = 1\n")
    open(os.path.join(c.main, "px2_twin", "sims", "shot", "sim.py"), "w").write("Y = 1\n")
    recorder(c, "tests/test_line_endings.py")
    recorder(c, "tests/test_unrelated.py")
    recorder(c, "px2_twin/sims/bolt/test_rail.py", "if False:\n    from px2_twin.sims.bolt import rail\n")
    recorder(c, "px2_twin/sims/shot/test_sim.py", "if False:\n    from px2_twin.sims.shot import sim\n")
    slow_suite(c, 2)
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "sim packages")
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"A": "done", "B": "done", "C": "done"}, (c.st(), out[-800:])
    assert suite_runs(c) == 1, f"expected full suite only on 3rd merge, got {suite_runs(c)}"
    assert "affected merge of A:" in out and "affected merge of B:" in out, out[-1200:]
    ran = test_runs(c)
    assert ran.count("tests/test_unrelated.py") == 1, ran
    assert ran.count("px2_twin/sims/bolt/test_rail.py") == 2, ran
    assert ran.count("px2_twin/sims/shot/test_sim.py") == 2, ran
    times = json.loads(c.text("suite_durations.json") or "{}")
    assert "tests/test_unrelated.py" in times, times


@test
def T53_browser_gate_skips_browser_tests_on_sim_change_and_runs_on_ui_change():
    c = Ctx("t53",
            [task("CORE", 3), task("UI", 3, deps=("CORE",))],
            {"CORE.builder": [W("px2_twin/core/engine.py")],
             "UI.builder": [W("px2_twin/web/3d/view.js")]},
            merge_affected_only=True, tier3_always_full=False, full_suite_every=5, browser_gate=True,
            light_merge_paths=[], suite_shards=2)
    for d_rel in ("px2_twin/core", "px2_twin/web/3d"):
        os.makedirs(os.path.join(c.main, *d_rel.split("/")), exist_ok=True)
    open(os.path.join(c.main, "px2_twin", "__init__.py"), "w").write("")
    open(os.path.join(c.main, "px2_twin", "core", "engine.py"), "w").write("E = 1\n")
    open(os.path.join(c.main, "px2_twin", "web", "3d", "view.js"), "w").write("// v1\n")
    recorder(c, "tests/test_line_endings.py")
    recorder(c, "px2_twin/web/3d/test_effort.py")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "core + web3d")
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"CORE": "done", "UI": "done"}, (c.st(), out[-800:])
    assert "browser tests gated" in out, out[-1200:]
    ran = test_runs(c)
    assert ran.count("px2_twin/web/3d/test_effort.py") == 1, ("expected browser test only on UI merge", ran)
    assert ran.count("tests/test_line_endings.py") == 2, ran


@test
def T54_browser_flake_retry_recovers_one_load_flake_but_fails_real_bug():
    c = Ctx("t54",
            [task("FLAKE", 3, tests=""), task("REAL", 3, tests="", deps=("FLAKE",))],
            {"FLAKE.builder": [W("px2_twin/web/3d/ok.js")],
             "REAL.builder": [W("px2_twin/web/3d/bad.txt"), W("px2_twin/web/3d/bad.txt")]},
            merge_affected_only=True, tier3_always_full=False, full_suite_every=5, browser_gate=True,
            browser_flake_retries=1, light_merge_paths=[], suite_shards=2)
    os.makedirs(os.path.join(c.main, "px2_twin", "web", "3d"), exist_ok=True)
    open(os.path.join(c.main, "px2_twin", "web", "3d", "test_effort.py"), "w", newline="\n").write(
        "import os\n"
        "def test_viewer():\n"
        "    if os.path.exists('px2_twin/web/3d/bad.txt'):\n"
        "        assert False, 'real geometry regression'\n"
        "    if os.path.basename(os.getcwd()) == 'merge':\n"
        "        flag = os.path.join(os.environ['PX2_ROOT'], 'flaked_once.txt')\n"
        "        if not os.path.exists(flag):\n"
        "            open(flag, 'w').write('1')\n"
        "            assert False, 'effort self-test did not run (viewer failed to load?)'\n"
    )
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "browser flake test")
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"FLAKE": "done", "REAL": "needs_human"}, (c.st(), out[-800:])
    assert "browser flake retry" in out, out[-1200:]
    assert len(c.calls("FLAKE", "builder")) == 1
    assert "real geometry regression" in c.state()["REAL"]["decision_card"]["recommendation"]


@test
def T55_browser_tests_grouped_onto_one_shard():
    import importlib.util
    spec = importlib.util.spec_from_file_location("run2_t55", os.path.join(KIT, "run2.py"))
    r2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r2)
    counts = {
        "px2_twin/web/3d/test_effort.py": 1,
        "px2_twin/web/3d/test_shot.py": 1,
        "px2_twin/web/3d/test_twin11.py": 1,
        "tests/test_a.py": 1, "tests/test_b.py": 1, "tests/test_c.py": 1, "tests/test_d.py": 1,
    }
    times = {
        "px2_twin/web/3d/test_effort.py": 100.0,
        "px2_twin/web/3d/test_shot.py": 80.0,
        "px2_twin/web/3d/test_twin11.py": 70.0,
        "tests/test_a.py": 150.0, "tests/test_b.py": 140.0, "tests/test_c.py": 130.0, "tests/test_d.py": 120.0,
    }
    shards = r2.plan_shards(counts, times, 3, group_pats=["px2_twin/web/3d/**"])
    assert len(shards) == 3, shards
    web_shards = [i for i, s in enumerate(shards) if any(f.startswith("px2_twin/web/3d/") for f in s)]
    assert len(web_shards) == 1, f"browser tests split across shards: {shards}"


@test
def M01_test_settings_follow_the_pc_and_leave_a_small_one_alone():
    import machine as mc
    small = {"logical": 12, "fast": 6, "small": 0, "ram_gb": 16}
    new = {"logical": 24, "fast": 8, "small": 16, "ram_gb": 32}
    s = {"suite_follow_machine": True, "suite_shards": 3, "suite_shards_max": 5, "full_bg_chunk_s": 480, "model": "m"}
    d = tempfile.mkdtemp(dir=BASE)
    assert mc.follow(s, d, small) == s, "the 12-thread PC must keep every QUEUE.json value"
    assert mc.follow(dict(s, suite_follow_machine=False), d, new)["suite_shards_max"] == 5, "off: nothing changes"
    got = mc.follow(s, d, new)
    assert (got["suite_shards"], got["suite_shards_max"], got["suite_browser_shards"], got["suite_shard_threads"],
            got["model"]) == (6, 12, 4, 1, "m") and got["full_bg_chunk_s"] > 480, got
    assert set(mc.larger_pc(new)) <= mc.TUNABLE, "a setting outside TUNABLE"
    # what the bench measured wins, on that PC only, and nothing but the spread can come from its file
    def save(machine):
        with open(os.path.join(d, mc.TUNING_FILE), "w", encoding="utf-8") as f:
            json.dump({"machine": machine, "settings": {"suite_shards_max": 9, "suite_timeout_s": 1, "merge_quick_marker": "x"}}, f)
    save(mc.signature(new))
    got = mc.follow(s, d, new)
    assert got["suite_shards_max"] == 9 and "suite_timeout_s" not in got and "merge_quick_marker" not in got, got
    assert mc.follow(s, d, small) == s, "another PC's measurements were used"
    p = mc.probe()
    assert p["logical"] == os.cpu_count() and p["fast"] + p["small"] >= 1, p


@test
def M02_browser_files_go_to_as_many_shards_as_allowed():
    r2, _ = fast_unit("m02")
    counts = {f"px2_twin/web/3d/test_{k}.py": 1 for k in "abcdef"} | {f"tests/test_{k}.py": 1 for k in "mnopq"}
    times = {f: 100.0 for f in counts}
    pats = ["px2_twin/web/3d/**"]
    web = lambda shards: sum(any(f.startswith("px2_twin/") for f in s) for s in shards)
    for k, n in ((1, 1), (2, 2), (3, 3)):
        shards = r2.plan_shards(counts, times, 6, group_pats=pats, group_shards=k)
        assert sorted(f for s in shards for f in s) == sorted(counts) and web(shards) == n, (k, shards)
    assert r2.plan_shards(counts, times, 6, group_pats=pats) == r2.plan_shards(counts, times, 6, group_pats=pats, group_shards=1)
    s = dict(r2.DEFAULTS, suite_browser_shards=4, suite_browser_commit_gb=2.0, suite_commit_reserve_gb=8.0, suite_shard_commit_gb=1.0)
    assert r2.pick_browser_shards(s, 12, (20.0, 60.0)) == 4 and r2.pick_browser_shards(s, 12, (20.0, 24.5)) == 3
    assert r2.pick_browser_shards(s, 12, (20.0, 10.0)) == 1 and r2.pick_browser_shards(s, 2, (20.0, 60.0)) == 2
    assert r2.pick_browser_shards(r2.DEFAULTS, 12, (99.0, 99.0)) == 1
    env = r2.compute_env(dict(s, suite_toy_jobs=3))
    assert (env["PX2_BROWSER_SLOTS"], env["PX2_TOY_BAKE_JOBS"]) == ("4", "3"), env
    env = r2.compute_env(r2.DEFAULTS)
    assert "PX2_BROWSER_SLOTS" not in env and "PX2_TOY_BAKE_JOBS" not in env


@test
def M03_nightly_tests_spread_with_the_frame_time_tests_alone_and_none_left_out():
    P, Q, T = "px2_twin/web/3d/test_perf.py", "tests/test_q.py", "tests/test_t.py"
    st = {"full_bg": {"sha0": "sha1" + "0" * 36, "n": 1, "todo": [], "night_todo": True, "red": [], "flaky": [],
                      "last_sha": "", "chunks": 1, "t0": time.time()}}
    r2, _, _ = bg_unit("m03", {P: True, Q: True, T: True}, st)
    open(os.path.join(r2.FULL_WT, "tests", "nightly_tests.txt"), "w").write(f"{P}::a  # 9 s\n{Q}::b\n{T}::c\n")
    runs, res = [], ["pass"]

    def fake(settings, cwd, tests, timeout_s, failed_files=None, only_files=None, exclude_pats=None, marker="", **kw):
        runs.append((only_files, exclude_pats, marker, settings["suite_shards"], bool(settings.get("_run_nightly"))))
        return res[0] if exclude_pats else "pass", 1.0, ""
    r2.run_tests = fake
    s = dict(r2.DEFAULTS, **BG_S, nightly_marker="nightly", nightly_spread=True, suite_shards=6, suite_shards_max=12, python=PY)
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        assert r2.bg_full_step(s, st) == "ran"
    # the second run is the whole suite's nightly tests without the files of the first: nothing can fall between them
    assert runs == [([Q, T], None, "nightly", 6, True), (None, [Q, T], "nightly", 1, True)], runs
    assert st.get("green_sha") == "sha1" + "0" * 36, st
    st["full_bg"].update(night_todo=True, red=[])
    res[0] = "fail"         # it failed and named no file: red all the same
    with contextlib.redirect_stdout(io.StringIO()):
        r2.bg_full_step(s, st)
    assert st["full_bg"]["red"] == ["(nightly-only tests)"], st["full_bg"]


@test
def M04_cold_toy_packs_are_baked_once_before_the_shards_that_read_them():
    r2, d = fast_unit("m04")
    os.makedirs(os.path.join(d, "px2_twin", "api"))
    open(os.path.join(d, "px2_twin", "api", "toy_bake.py"), "w").write('if argv[0] == "--all": pass\n')
    os.makedirs(os.path.join(d, "tests"))
    open(os.path.join(d, "tests", "test_a.py"), "w").write("from px2_twin.twin import toy_pack\n")
    open(os.path.join(d, "tests", "test_b.py"), "w").write("pass\n")
    calls = []

    def fake(cmd, cwd, timeout_s, env=None, **kw):
        calls.append("collect" if "--collect-only" in cmd else "bake" if "px2_twin.api.toy_bake" in cmd else "shard")
        return 0, "".join(f"{f}::test_x\n" for f in files) if calls[-1] == "collect" else "", "", "ok"
    r2.run_proc = fake
    s = dict(r2.DEFAULTS, python=PY, suite_shards=2, suite_fresh_builds=True)
    import contextlib, io
    for files, jobs, want in ((["tests/test_a.py", "tests/test_b.py"], 3, ["collect", "bake", "shard", "shard"]),
                              (["tests/test_a.py", "tests/test_b.py"], 0, ["collect", "shard", "shard"]),
                              (["tests/test_b.py"], 3, ["collect", "shard"])):
        calls.clear()
        with contextlib.redirect_stdout(io.StringIO()):
            res = r2.run_suite_sharded(dict(s, suite_toy_jobs=jobs), d, 60, only_files=files)
        assert res[0] == "pass" and calls == want, (files, jobs, calls, res)


@test
def M05_a_shared_set_up_never_makes_a_test_slow_and_old_wrong_times_do_not_last():
    r2, d = fast_unit("m05")
    A, B = "tests/test_a.py", "tests/test_b.py"
    for f in (A, B):
        open(os.path.join(r2.MAIN, *f.split("/")), "w").write("")
    s = dict(r2.DEFAULTS, merge_quick_budget_s=100, slow_min_test_s=15, merge_quick_marker="not slow", nightly_marker="nightly")
    # what a run measured, from its marker: the slow tests of a merge, run after it, are no quick run
    kinds = {"": "full", "not nightly": "full", "not slow": "quick", "(not slow) and not nightly": "quick",
             "not (not slow)": "part", "not (not slow) and not nightly": "part", "nightly": "part"}
    assert {m: r2.run_kind(s, m) for m in kinds} == kinds

    def record(kind, *rows):        # (file, test, JUnit seconds, own seconds)
        x = os.path.join(d, "x%d" % len(os.listdir(d)))
        os.makedirs(x)
        open(os.path.join(x, "shard0.xml"), "w").write("<testsuites><testsuite>" + "".join(
            f'<testcase classname="{f[:-3].replace("/", ".")}" name="{n}" file="{f}" time="{t}"><properties>'
            f'<property name="own_s" value="{o}"/></properties></testcase>' for f, n, t, o in rows) + "</testsuite></testsuites>")
        r2.record_suite_times(x, 1, {A: 4, B: 1}, prune=False, kind=kind)

    def pick(**kw):
        r2.refresh_slow_extra(dict(s, **kw), force=True)
        return {n.split("::")[1] for n in r2.slow_list_ids(r2.SLOW_EXTRA)}
    times = lambda: json.load(open(r2.TEST_TIMES))  # noqa: E731
    # the state the old way left: 300 s of set-up booked on three quick tests in turn, one never timed in a full run
    json.dump({f"{A}::test_1": {"q": 301.0, "f": 1.0}, f"{A}::test_2": {"q": 302.0, "f": 2.0}, f"{A}::test_3": {"q": 303.0},
               f"{A}::test_slow": {"q": 40.0, "f": 380.0}, f"{B}::test_b": {"q": 90.0, "f": 90.0}}, open(r2.TEST_TIMES, "w"))
    open(r2.SLOW_EXTRA, "w").write("".join(f"{A}::test_{n}\n" for n in ("1", "3", "slow")))
    assert pick() == {"test_3", "test_b", "test_slow"}, "timed in a full run: judged on that; test_3 is not yet"
    assert "test_3" in pick(merge_quick_budget_s=9999), "whatever the budget: it waits for its time from a full round"
    assert r2.measure_here(s) == {A}, "no own times yet: the next full pass keeps the files here"
    pick()
    assert r2.measure_here(dict(s, slow_measure_here_s=0)) == set() == r2.measure_here(dict(s, merge_quick_budget_s=0))
    assert r2.measure_here(dict(s, slow_measure_here_s=60)) == {A}, "the file with a test never timed here goes first"
    record("full", (A, "test_1", 301, 1), (A, "test_2", 2, 2), (A, "test_3", 3, 3), (A, "test_slow", 40, 40), (B, "test_b", 90, 90))
    row = times()
    assert row[f"{A}::test_1"] == {"q": 301.0, "f": 301.0, "fo": 1.0} and row[A] == {"fs": 300.0, "cold": [340.0, 300.0]} \
        and row[B] == {"fs": 0.0, "cold": [0.0, 0.0]}, row
    assert r2.load_suite_times()[A] == 346.0, "a file's own seconds keep the set-up: the shards are split by them"
    assert pick() == {"test_b", "test_slow"} and r2.measure_here(s) == set(), "the old quick time does not keep test_3 out"
    # the set-up counts for the budget, once, and only while a test of the file runs
    assert pick(merge_quick_budget_s=397) == {"test_b"} and pick(merge_quick_budget_s=346) == {"test_b"}
    assert pick(merge_quick_budget_s=345) == {"test_b", "test_slow"} and pick(merge_quick_budget_s=436) == set()
    # any test may pay the set-up in the next quick run: the list stays
    pick()
    for first in ("test_1", "test_2", "test_3"):
        record("quick", *((A, n, o + 300 * (n == first), o) for n, o in (("test_1", 1), ("test_2", 2), ("test_3", 3))))
        assert pick() == {"test_b", "test_slow"} and times()[A]["qs"] == 300.0, (first, times())
    # a build the test's own code makes is in its own time when it comes first; the other kind of run shows the real one
    record("quick", (A, "test_1", 301, 301), (A, "test_2", 2, 2), (A, "test_3", 3, 3))
    assert pick() == {"test_b", "test_slow"} and times()[A]["qs"] == 300.0, times()
    # the slow tests run after a merge: own times count, the file's seconds do not (they are not those of a whole run)
    quick, full = r2.load_suite_times(True), r2.load_suite_times()
    record("part", (A, "test_slow", 310, 10))
    assert (r2.load_suite_times(True), r2.load_suite_times()) == (quick, full) and pick(slow_min_test_s=5) == {"test_b", "test_slow"}
    assert pick() == {"test_b"}, "a test that got faster comes back"
    record("full", (A, "test_1", 330, 30), (A, "test_2", 2, 2))
    record("quick", (A, "test_1", 330, 30), (A, "test_2", 2, 2))
    assert "test_1" in pick(), "a test that got slower is listed"
    # Winder and GitHub leave the kept files of a full round to this PC, not those of a merge's slow tests
    st = {"post_merge": [{"sha": "a" * 40, "ids": ["P"], "files": [A, B], "marker": "", "t": "x"}]}
    r2.measure_here = lambda _: {A}
    r2.git_out, r2.main_sha = (lambda *a, **k: (0, "", "")), (lambda: "b" * 40)
    g = dict(s, gh_suite_min_files=1)
    assert r2.winder_pick(s, st)[2] == [A, B] == r2.gh_pick(g, st)[2]
    st = {"full_bg": {"started": "y", "todo": [A, B]}}
    assert r2.winder_pick(s, st)[2] == [B] == r2.gh_pick(g, st)[2]
    # a file that is out as a whole comes back only when its longest measured set-up fits what the others leave
    C = "tests/test_c.py"
    open(os.path.join(r2.MAIN, *C.split("/")), "w").write("")
    json.dump({f"{A}::test_1": {"fo": 60.0}, A: {"fs": 0.0, "cold": [0.0]}, f"{C}::test_c1": {"q": 700.0, "fo": 1.0}, f"{C}::test_c2": {"fo": 2.0},
               C: {"fs": 5.0, "cold": [650.0, 5.0]}}, open(r2.TEST_TIMES, "w"))
    whole = lambda: r2.slow_list_ids(r2.SLOW_EXTRA)  # noqa: E731
    open(r2.SLOW_EXTRA, "w").write(f"{C}::test_c1\n{C}::test_c2\n")
    line = r2.refresh_slow_extra(dict(s, merge_quick_budget_s=700), force=True)
    assert whole() == {C} and "2 extra slow test(s) (0 added, 0 dropped), 1 file(s) out as a whole" in line, (whole(), line)
    r2.refresh_slow_extra(dict(s, merge_quick_budget_s=709), force=True)
    assert whole() == {C}, "listed by its path: still out"
    r2.refresh_slow_extra(dict(s, merge_quick_budget_s=710), force=True)
    assert whole() == set(), "it fits: back, and a file that runs is not put out for its set-up"
    r2.refresh_slow_extra(dict(s, merge_quick_budget_s=66), force=True)
    assert whole() == {f"{A}::test_1"}, whole()
    # the root conftest.py: the time of a shared fixture, up or down, is not a test's own, its own fixtures are
    repo = os.path.dirname(KIT)
    if os.path.isfile(os.path.join(repo, "tests", "test_slow_list.py")):
        t = os.path.join(d, "own")
        os.makedirs(t)
        open(os.path.join(t, "test_own.py"), "w", newline="\n").write(
            "import time\nimport pytest\n\n\n@pytest.fixture(scope='session')\ndef deep():\n    time.sleep(0.6)\n    yield\n    time.sleep(0.6)\n\n\n"
            "@pytest.fixture(scope='module')\ndef big(request):\n    request.getfixturevalue('deep')\n    time.sleep(0.6)\n\n\n"
            "@pytest.fixture\ndef mine():\n    time.sleep(0.2)\n\n\n"
            "def test_first(big, mine):\n    time.sleep(0.2)\n\n\ndef test_last(big):\n    pass\n")
        x = os.path.join(t, "x.xml")
        r = sh([PY, "-m", "pytest", "-q", "-p", "conftest", "-p", "no:cacheprovider", "-o", "junit_family=xunit1",
                f"--junitxml={x}", os.path.join(t, "test_own.py")], repo)
        import xml.etree.ElementTree as ET
        got = {c.get("name"): (float(c.get("time")), float(next(p.get("value") for p in c.iter("property") if p.get("name") == "own_s")))
               for c in ET.parse(x).getroot().iter("testcase")}
        assert got["test_first"][0] > 1.5 and 0.39 < got["test_first"][1] < 1.1, (got, r.stdout[-500:])
        assert got["test_last"][0] > 0.55 and got["test_last"][1] < 0.3, got


@test
def T56_targeted_parallel_does_not_wait_behind_running_merge_suite():
    c = Ctx("t56",
            [task("A", 2, tests=""), task("B", 2, tests="tests/test_fast.py")],
            {"A.builder": [W("a.txt")], "B.builder": [dict(W("b.txt"), sleep=2)]},
            targeted_allow_parallel=True, targeted_parallel_commit_gb=0.0, suite_shards=1)
    open(os.path.join(c.main, "tests", "test_slow_merge.py"), "w", newline="\n").write(
        "import os, time\n"
        "def test_slow_at_merge():\n"
        "    if os.path.basename(os.getcwd()) == 'merge':\n"
        "        open(os.path.join(os.environ['PX2_ROOT'], 'ev.txt'), 'a').write('merge_start\\n')\n"
        "        time.sleep(15)\n"
        "        open(os.path.join(os.environ['PX2_ROOT'], 'ev.txt'), 'a').write('merge_end\\n')\n"
    )
    open(os.path.join(c.main, "tests", "test_fast.py"), "w", newline="\n").write(
        "import os\n"
        "def test_fast():\n"
        "    if os.path.basename(os.getcwd()) != 'merge':\n"
        "        open(os.path.join(os.environ['PX2_ROOT'], 'ev.txt'), 'a').write('targ_done\\n')\n"
    )
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "parallel targeted test")
    rc, out = c.run("run", "--workers", "2", "--skip-preflight", timeout=300)
    assert c.st() == {"A": "done", "B": "done"}, (c.st(), out[-600:])
    ev = open(os.path.join(c.root, "ev.txt")).read().splitlines()
    assert "targ_done" in ev and "merge_end" in ev, ev
    assert ev.index("targ_done") < ev.index("merge_end"), f"targeted test waited for merge suite: {ev}"


@test
def T57_persistent_build_cache_reused_across_merges_and_pruned():
    c = Ctx("t57",
            [task("A", 2, tests=""), task("B", 2, tests="", deps=("A",))],
            {"A.builder": [W("a.txt")], "B.builder": [W("b.txt")]},
            suite_persist_builds=True, suite_fresh_builds=True, suite_build_cache_max=2, suite_shards=2)
    open(os.path.join(c.main, "tests", "test_cache_probe.py"), "w", newline="\n").write(
        "import os\n"
        "def test_probe():\n"
        "    if os.path.basename(os.getcwd()) != 'merge':\n"
        "        return\n"
        "    d = os.environ['PX2_TWIN_CACHE_DIR']\n"
        "    prev = sorted(f for f in os.listdir(d) if f.endswith('.json'))\n"
        "    open(os.path.join(os.environ['PX2_ROOT'], 'seen_cache.txt'), 'a').write(f'{len(prev)}\\n')\n"
        "    for i in range(2):\n"     # two builds of one new key, named as the cache names them: <build>_<key[:24]>
        "        open(os.path.join(d, f'item{i}_{len(prev):024x}.json'), 'w').write('{}')\n"
    )
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "build cache probe")
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"A": "done", "B": "done"}, (c.st(), out[-600:])
    bdir = os.path.join(c.root, "run2_state", "twin_build_cache")
    assert os.path.isdir(bdir)
    kept = [f for f in os.listdir(bdir) if f.endswith(".json")]
    assert len(kept) == 2, f"expected cache pruned to 2 build keys' files, got {kept}"     # keys, not files (P-D)
    seen = [int(x) for x in open(os.path.join(c.root, "seen_cache.txt")).read().split()]
    assert seen == [0, 2], f"expected 0 cached on 1st merge and 2 on 2nd merge, got {seen}"


# Antigravity backend (AGY_PORT.md): a stand-in for `agentapi` that runs the `claude` stand-in above on the task part
# of the prompt and writes its answer to the RESULT_FILE the preamble names, plus a stand-in language server that
# answers every ConversationService / LanguageServerService call with an idle conversation.
FAKE_AGY = r'''
import json, os, re, subprocess, sys
a = sys.argv[1:]
if a[0] == "send-message":
    print(json.dumps({"response": {"sendMessage": {"recipientId": a[-2]}}})); sys.exit(0)
full, model = a[-1], [x for x in a if x.startswith("--model=")][0].split("=", 1)[1]
pre, prompt = full.split("\n---\n\n", 1)
resf = re.search(r"^RESULT_FILE: (.+)$", pre, re.M).group(1).strip()
with open(os.environ["FAKE_AGY_LOG"], "a") as f:
    f.write(json.dumps({"model": model, "cwd": os.getcwd(), "reads_claude_md": "CLAUDE.md" in pre,
                        "shell_only": "BypassSandbox" in pre, "has_ids": bool(os.environ.get("ANTIGRAVITY_CSRF_TOKEN"))}) + "\n")
p = subprocess.run([sys.executable, os.environ["FAKE_CLAUDE"], "-p", prompt, "--model", model], capture_output=True, text=True)
if p.returncode:
    print(p.stderr, file=sys.stderr); sys.exit(p.returncode)
text = json.loads(p.stdout)["result"]
if "```" in text:
    open(resf, "w", encoding="utf-8").write(text)
print(json.dumps({"response": {"newConversation": {"prompt": "...", "conversationId": "fake-%d" % os.getpid()}}}))
'''
AGY_SERVER: list = []


def agy_settings(name: str) -> dict:
    """Settings that point a Ctx at the Antigravity stand-ins (one stand-in language server for the whole selftest)."""
    import http.server
    import threading
    if not AGY_SERVER:
        class H(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length") or 0))
                ok = self.headers.get("x-antigravity-csrf-token") == "tok"
                body = json.dumps({"state": {"runState": "RUN_STATE_IDLE"}} if ok else {"code": "unauthenticated"}).encode()
                self.send_response(200 if ok else 401)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        AGY_SERVER.append(srv)
    home = os.path.join(BASE, name, "agy_home")
    os.makedirs(os.path.join(home, "daemon"))
    json.dump({"pid": 1, "httpPort": AGY_SERVER[0].server_address[1], "csrfToken": "tok"},
              open(os.path.join(home, "daemon", "hub_1.json"), "w"))
    fake = os.path.join(BASE, name + "_fake_agy.py")
    open(fake, "w", encoding="utf-8").write(FAKE_AGY)
    return {"agent_backend": "antigravity", "agy_exe": [PY, fake], "agy_home": home, "agy_poll_s": 0.2,
            "agy_idle_grace_s": 1, "agy_idle_settle_s": 1, "agy_models": {"default": "pro", "cheap": "flash"}}


def agy_env(c: Ctx) -> None:
    os.environ["FAKE_CLAUDE"] = os.path.join(c.root, "fake_claude.py")
    os.environ["FAKE_AGY_LOG"] = os.path.join(c.root, "agy_calls.jsonl")


@test
def T58_antigravity_backend_builds_audits_and_merges():
    c = Ctx("t58", [task("A", model="cheap")], {"A.builder": [W("a.txt")]}, **agy_settings("t58"))
    agy_env(c)
    rc, out = c.run("run", "--workers", "1", "--skip-preflight")
    assert c.st() == {"A": "done"} and "a.txt" in c.on_main(), (c.st(), out[-900:])
    assert [x["model"] for x in c.calls("A")] == ["flash", "pro"], "run2 model names were not mapped (agy_models)"
    rows = [json.loads(l) for l in open(os.environ["FAKE_AGY_LOG"])]
    assert all(r["reads_claude_md"] and r["shell_only"] and r["has_ids"] for r in rows), rows
    assert all(os.path.normcase(r["cwd"]).startswith(os.path.normcase(os.path.join(c.root, "wt2"))) for r in rows), rows
    m = [json.loads(l) for l in open(os.path.join(c.root, "run2_state", "metrics.jsonl"))]
    assert [x["model"] for x in m] == ["agy:flash", "agy:pro"] and all(x["cost_usd"] == 0.0 for x in m), m
    logs = os.listdir(os.path.join(c.root, "run2_state", "agy"))
    assert len([f for f in logs if f.endswith("_result.md")]) == 2, logs


@test
def T59_antigravity_rate_limit_and_missing_result_follow_the_claude_rules():
    c = Ctx("t59", [task("A")], {"A.builder": [{"rc": 1, "stderr": "RESOURCE_EXHAUSTED: quota"}, {"noblock": True},
                                               W("a.txt")]}, **agy_settings("t59"))
    agy_env(c)
    rc, out = c.run("run", "--workers", "1", "--skip-preflight")
    assert c.st() == {"A": "done"}, (c.st(), out[-900:])
    assert "rate/usage limit hit" in out, out[-900:]
    assert len(c.calls("A", "builder")) == 3, c.calls("A", "builder")


@test
def T60_no_language_server_is_an_infra_failure_not_a_verdict():
    s = agy_settings("t60")
    os.remove(os.path.join(s["agy_home"], "daemon", "hub_1.json"))
    c = Ctx("t60", [task("A")], {"A.builder": [W("a.txt")]}, infra_retries=1, **s)
    agy_env(c)
    saved = {k: os.environ.pop(k) for k in ("ANTIGRAVITY_LS_ADDRESS", "ANTIGRAVITY_CSRF_TOKEN") if k in os.environ}
    try:
        rc, out = c.run("run", "--workers", "1", "--skip-preflight")
    finally:
        os.environ.update(saved)
    assert c.st() == {"A": "needs_human"} and not c.calls("A"), (c.st(), out[-900:])
    assert "no language server answers" in out, out[-900:]


FAKE_AGY_CLI = r'''
import json, os, subprocess, sys
a = sys.argv[1:]
full, model = a[a.index("-p") + 1], a[a.index("--model") + 1]
pre, prompt = full.split("\n---\n\n", 1)
with open(os.environ["FAKE_AGY_LOG"], "a") as f:
    f.write(json.dumps({"model": model, "cwd": os.getcwd(), "reads_claude_md": "CLAUDE.md" in pre, "json": "json" in a,
                        "dirs": [a[i + 1] for i, x in enumerate(a) if x == "--add-dir"],
                        "temp": os.environ.get("TEMP", ""), "cwd_named": os.getcwd() in pre,
                        "settings": a[a.index("--settings") + 1] if "--settings" in a else None,
                        "head": prompt.splitlines()[0][:120] if prompt else ""}) + "\n")
p = subprocess.run([sys.executable, os.environ["FAKE_CLAUDE"], "-p", prompt, "--model", model], capture_output=True, text=True)
if p.returncode:
    print(json.dumps({"conversation_id": "", "status": "ERROR", "response": "", "error": p.stderr.strip(), "num_turns": 0,
                      "usage": {}, "finished_reason": "error"}))
    sys.exit(1)
print(json.dumps({"conversation_id": "c1", "status": "SUCCESS", "response": json.loads(p.stdout)["result"],
                  "duration_seconds": 1.0, "num_turns": 3, "usage": {"input_tokens": 10, "output_tokens": 5}}))
'''


@test
def T61_agy_cli_backend_builds_audits_and_merges_and_waits_out_a_quota():
    fake = os.path.join(BASE, "t61_fake_agy_cli.py")
    open(fake, "w", encoding="utf-8").write(FAKE_AGY_CLI)
    c = Ctx("t61", [task("A", model="cheap")], {"A.builder": [{"rc": 1, "stderr": "RESOURCE_EXHAUSTED: quota"}, W("a.txt")]},
            agent_backend="agy", agy_cli_exe=[PY, fake], agy_cli_models={"default": "hi", "cheap": "lo"})
    agy_env(c)
    rc, out = c.run("run", "--workers", "1", "--skip-preflight")
    assert c.st() == {"A": "done"} and "a.txt" in c.on_main(), (c.st(), out[-900:])
    assert "rate/usage limit hit" in out, out[-900:]
    assert [x["model"] for x in c.calls("A")] == ["lo", "lo", "hi"], c.calls("A")
    rows = [json.loads(l) for l in open(os.environ["FAKE_AGY_LOG"])]
    assert all(r["reads_claude_md"] and r["json"] and r["cwd_named"] for r in rows), rows
    assert all(os.path.normcase(r["cwd"]).startswith(os.path.normcase(os.path.join(c.root, "wt2"))) for r in rows), rows
    for r in rows:      # the sandbox must reach the worktree (last), the shared git folder and the private temp folder
        nd = [os.path.normcase(d) for d in r["dirs"]]
        assert nd[-1] == os.path.normcase(os.path.normpath(r["cwd"])), r
        assert os.path.normcase(os.path.join(c.main, ".git")) in nd and os.path.normcase(r["temp"]) in nd, r


@test
def T62_agy_cli_gives_the_cad_folder_and_sw_settings_to_solidworks_tasks_only():
    fake = os.path.join(BASE, "t62_fake_agy_cli.py")
    open(fake, "w", encoding="utf-8").write(FAKE_AGY_CLI)
    cad = os.path.join(BASE, "t62_cad")
    os.makedirs(cad, exist_ok=True)
    sws = '{"permissions": {"allow": ["mcp(solidworks-2025)"]}}'
    c = Ctx("t62", [task("SW", needs_sw=True), task("N")], {"SW.builder": [W("sw.txt")], "N.builder": [W("n.txt")]},
            agent_backend="agy", agy_cli_exe=[PY, fake], agy_cli_models={"default": "hi"}, cad_dir=cad,
            agy_cli_sw_settings=sws)
    agy_env(c)
    rc, out = c.run("run", "--workers", "1", "--cad", "--skip-preflight")
    assert c.st() == {"SW": "done", "N": "done"}, (c.st(), out[-900:])
    rows = [json.loads(l) for l in open(os.environ["FAKE_AGY_LOG"])]
    sw_rows = [r for r in rows if "SW" in r["head"].split()]
    n_rows = [r for r in rows if "N" in r["head"].split()]
    assert sw_rows and n_rows, [r["head"] for r in rows]
    for r in sw_rows:   # builder and auditor of the SolidWorks task: CAD folder before the worktree, the session settings
        nd = [os.path.normcase(d) for d in r["dirs"]]
        assert os.path.normcase(cad) in nd[:-1] and nd[-1] == os.path.normcase(os.path.normpath(r["cwd"])), r
        assert r["settings"] == sws, r
    for r in n_rows:    # any other task: neither
        assert os.path.normcase(cad) not in [os.path.normcase(d) for d in r["dirs"]] and r["settings"] is None, r


@test
def T63_ensure_solidworks_restarts_above_mem_limit():
    import importlib.util
    from types import SimpleNamespace

    spec = importlib.util.spec_from_file_location("run2_under_test", os.path.join(KIT, "run2.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # the module's paths point at the real run2_state: a STOP_NOW left there by a stopped run must not count here
    mod.STOP = os.path.join(BASE, "t63_no_stop")
    mod.STOP_NOW = os.path.join(BASE, "t63_no_stop_now")

    orig_mem = mod.sw_private_mem_gb
    orig_run = mod.subprocess.run
    orig_popen = mod.subprocess.Popen
    orig_isfile = mod.os.path.isfile
    orig_sleep = mod.time.sleep

    try:
        # Case a: COM responds & mem <= limit -> returns True without taskkill or Popen
        calls = []
        mod.sw_private_mem_gb = lambda: 2.5
        mod.os.path.isfile = lambda p: True
        mod.time.sleep = lambda _s: None

        def run_a(cmd, **_kw):
            calls.append(cmd)
            return SimpleNamespace(returncode=0, stdout="33.0\n", stderr="")

        popen_calls = []
        mod.subprocess.run = run_a
        mod.subprocess.Popen = lambda cmd, **_kw: popen_calls.append(cmd)
        ok, msg = mod.ensure_solidworks({"sw_exe": "fake_sw.exe", "sw_python": "fake_py.exe", "sw_max_mem_gb": 6.0})
        assert ok and msg == "33.0" and not popen_calls and len(calls) == 1, (ok, msg, popen_calls, calls)

        # Case b: COM responds & mem > limit & dirty doc -> returns False without taskkill or Popen
        calls.clear()
        popen_calls.clear()
        mod.sw_private_mem_gb = lambda: 7.5

        def run_b(cmd, **_kw):
            calls.append(cmd)
            joined = " ".join(str(x) for x in cmd)
            if "RevisionNumber" in joined:
                return SimpleNamespace(returncode=0, stdout="33.0\n", stderr="")
            if "sw_windows.ps1" in joined:
                return SimpleNamespace(returncode=0, stdout="SLDWORKS 1: responding True\n", stderr="")
            if "GetSaveFlag" in joined:
                return SimpleNamespace(returncode=2, stdout="DIRTY:NutV2.SLDPRT\n", stderr="")
            raise AssertionError(f"Unexpected cmd in dirty case: {cmd}")

        mod.subprocess.run = run_b
        ok, msg = mod.ensure_solidworks({"sw_exe": "fake_sw.exe", "sw_python": "fake_py.exe", "sw_max_mem_gb": 6.0})
        assert (not ok) and "unsaved dirty" in msg and not popen_calls, (ok, msg, popen_calls)

        # Case c: COM responds & mem > limit & clean docs -> closes clean, relaunches, waits COM -> True
        calls.clear()
        popen_calls.clear()
        mem_seq = iter([7.5, 0.0])
        rev_seq = iter(["33.0\n", "33.0\n"])
        mod.sw_private_mem_gb = lambda: next(mem_seq, 0.0)

        def run_c(cmd, **_kw):
            calls.append(cmd)
            joined = " ".join(str(x) for x in cmd)
            if "RevisionNumber" in joined:
                return SimpleNamespace(returncode=0, stdout=next(rev_seq, "33.0\n"), stderr="")
            if "sw_windows.ps1" in joined:
                return SimpleNamespace(returncode=0, stdout="SLDWORKS 1: responding True\n", stderr="")
            if "GetSaveFlag" in joined:
                return SimpleNamespace(returncode=0, stdout="EXITED_CLEAN\n", stderr="")
            if "taskkill" in joined:
                return SimpleNamespace(returncode=0, stdout="", stderr="")
            raise AssertionError(f"Unexpected cmd in clean restart case: {cmd}")

        mod.subprocess.run = run_c
        ok, msg = mod.ensure_solidworks({"sw_exe": "fake_sw.exe", "sw_python": "fake_py.exe", "sw_max_mem_gb": 6.0, "sw_start_timeout_s": 10})
        assert ok and msg == "33.0", (ok, msg)
        assert any("GetSaveFlag" in " ".join(str(x) for x in c) for c in calls), calls
        assert popen_calls == [["fake_sw.exe"]], popen_calls
    finally:
        mod.sw_private_mem_gb = orig_mem
        mod.subprocess.run = orig_run
        mod.subprocess.Popen = orig_popen
        mod.os.path.isfile = orig_isfile
        mod.time.sleep = orig_sleep



@test
def T64_a_silent_session_is_stopped_and_resumed_for_a_handover():
    c = Ctx("t64", [task("A")], {"A.builder": [dict(W("wip.txt"), nocommit=True, sleep=90),
                                               dict(W("wrap.txt"), status="continue", next="finish the last case"), W("a.txt")]},
            task_timeout_s=60, task_ceiling_s=120, stall_s=4)
    t0 = time.time()
    rc, out = c.run("run", "--workers", "1", "--skip-preflight")
    assert rc != 999 and time.time() - t0 < 80, "the silent session was not stopped before its ceiling"
    assert c.st() == {"A": "done"} and {"wip.txt", "wrap.txt", "a.txt"} <= c.on_main(), (c.st(), out[-900:])
    b = c.calls("A", "builder")
    assert len(b) == 3, b
    assert b[1]["resume"] and b[1]["wrapup"] and b[0]["sid"] and b[1]["sid"] == b[0]["sid"], "the killed session was not resumed for its handover"
    assert not b[2]["resume"] and b[2]["own_note"], "the next session did not get the handover note"
    s = c.state()["A"]
    assert s["pre_audit_fails"] == 0 and s["continues"] == 0, s


@test
def T65_continue_is_a_handover_and_is_capped():
    plan = {"A.builder": [dict(W("p1.txt"), status="continue", next="n1"), dict(W("p2.txt"), status="continue", next="n2"), W("a.txt")]}
    c = Ctx("t65", [task("A", effort="high")], plan)
    c.run("run", "--workers", "1", "--skip-preflight")
    assert c.st() == {"A": "done"} and {"p1.txt", "p2.txt", "a.txt"} <= c.on_main(), c.st()
    b = c.calls("A", "builder")
    assert len(b) == 3 and b[2]["own_note"] and not any(x["resume"] for x in b), b
    assert all(x["effort"] == "high" for x in b), "the task's effort level was not passed"
    c2 = Ctx("t65b", [task("A")], plan, max_continues=1)
    c2.run("run", "--workers", "1", "--skip-preflight")
    assert c2.st() == {"A": "needs_human"} and len(c2.calls("A", "builder")) == 2, (c2.st(), c2.calls("A"))


@test
def T66_a_result_block_is_read_from_the_transcript():
    import importlib.util
    spec = importlib.util.spec_from_file_location("run2_t66", os.path.join(KIT, "run2.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    home = os.path.join(BASE, "t66_home")
    d = os.path.join(home, ".claude", "projects", "C--x-wt2-w1")
    os.makedirs(d, exist_ok=True)
    sid = "0000-t66"
    fence = "`" * 3
    blk = fence + "run2_result\n" + json.dumps({"status": "ready", "summary": "s"}) + "\n" + fence
    rows = [{"type": "user", "message": {"content": fence + 'run2_result\n{"status": "needs_human"}\n' + fence}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "done\n" + blk}]}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "the background test finished, all good"}]}}]
    with open(os.path.join(d, sid + ".jsonl"), "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps(r) for r in rows) + "\n")
    saved = {k: os.environ.get(k) for k in ("USERPROFILE", "HOME")}
    os.environ["USERPROFILE"] = os.environ["HOME"] = home
    try:
        got = mod.parse_block(mod.transcript_reply(sid), "run2_result")
        assert got.get("status") == "ready", got
        assert mod.transcript_reply("no-such-session") == ""
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


SLOW_CONFTEST = ("import pytest\ndef pytest_configure(config):\n"
                 "    config.addinivalue_line('markers', 'slow: long test')\n")


@test
def T67_quick_merges_skip_slow_tests_and_a_red_main_is_not_blamed_on_the_next_train():
    c = Ctx("t67", [task("A", 2, tests=""), task("B", 2, deps=("A",), tests="")],
            {"A.builder": [W("px2_twin/sims/bolt/rail.py")], "B.builder": [W("px2_twin/sims/shot/sim.py")]},
            merge_affected_only=True, tier3_always_full=False, full_suite_every=2, light_merge_paths=[],
            suite_shards=2, merge_quick_marker="not slow")
    for d_rel in ("px2_twin/sims/bolt", "px2_twin/sims/shot"):
        os.makedirs(os.path.join(c.main, *d_rel.split("/")), exist_ok=True)
    for rel in ("px2_twin/__init__.py", "px2_twin/sims/__init__.py", "px2_twin/sims/bolt/__init__.py",
                "px2_twin/sims/shot/__init__.py"):
        open(os.path.join(c.main, *rel.split("/")), "w").write("")
    open(os.path.join(c.main, "px2_twin", "sims", "bolt", "rail.py"), "w").write("X = 1\n")
    open(os.path.join(c.main, "px2_twin", "sims", "shot", "sim.py"), "w").write("Y = 1\n")
    open(os.path.join(c.main, "conftest.py"), "w", newline="\n").write(SLOW_CONFTEST)
    # A's rail.py ("A work") no longer imports: only the slow test sees it
    recorder(c, "px2_twin/sims/bolt/test_rail.py",
             "import pytest\n@pytest.mark.slow\ndef test_rail_imports():\n"
             "    if os.path.basename(os.getcwd()) == 'merge':\n"
             "        open(os.path.join(os.environ['PX2_ROOT'], 'test_runs.txt'), 'a').write('rail_slow\\n')\n"
             "    from px2_twin.sims.bolt import rail\n    assert rail.X == 1\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "sim packages and a slow test")
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"A": "done", "B": "done"}, (c.st(), out[-1200:])
    assert "-m 'not slow'" in out, out[-1200:]
    ran = test_runs(c)
    assert ran.count("rail_slow") == 2, ("the slow test runs at the periodic full suite and on main alone, never "
                                         "in A's quick merge", ran)
    assert "MAIN IS RED: px2_twin/sims/bolt/test_rail.py" in out, out[-1200:]
    assert "px2_twin/sims/bolt/test_rail.py" in c.text("MAIN_RED.md"), c.text("MAIN_RED.md")
    st = json.load(open(os.path.join(c.root, "run2_state", "state.json")))
    assert st.get("main_red") == ["px2_twin/sims/bolt/test_rail.py"], st.get("main_red")
    assert st.get("merges_since_full") == 2 and not st.get("green_sha"), (st.get("merges_since_full"), st.get("green_sha"))
    quick = json.loads(c.text("suite_durations_quick.json") or "{}")
    assert "px2_twin/sims/bolt/test_rail.py" in quick, ("the quick run's file times go to their own file", quick)


@test
def T68_a_quick_run_that_selects_nothing_passes():
    import importlib.util
    spec = importlib.util.spec_from_file_location("run2_under_test", os.path.join(KIT, "run2.py"))
    r2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r2)
    d = os.path.join(BASE, "t68")
    os.makedirs(os.path.join(d, "tests"))
    open(os.path.join(d, "conftest.py"), "w", newline="\n").write(SLOW_CONFTEST)
    open(os.path.join(d, "tests", "test_long.py"), "w", newline="\n").write(
        "import pytest\n@pytest.mark.slow\ndef test_long():\n    assert False\n")
    s = dict(r2.DEFAULTS, python=PY, omp_threads=1, suite_shards=2)
    res, _, tail = r2.run_tests(s, d, None, 120, marker="not slow")
    assert res == "pass", (res, tail)
    res, _, tail = r2.run_tests(s, d, None, 120, only_files=["tests/test_long.py"], marker="not slow")
    assert res == "pass", (res, tail)
    res, _, tail = r2.run_tests(s, d, None, 120)
    assert res == "fail", ("without the marker the slow test runs", res, tail)



def bg_setup(c: "Ctx", rail_ok: bool) -> None:
    """Two sim packages, a quick test and a slow one that note where they run (worktree name) in test_runs.txt.
    rail_ok False: the slow test fails once A's rail.py lands ("A work" no longer imports)."""
    for d_rel in ("px2_twin/sims/bolt", "px2_twin/sims/shot"):
        os.makedirs(os.path.join(c.main, *d_rel.split("/")), exist_ok=True)
    for rel in ("px2_twin/__init__.py", "px2_twin/sims/__init__.py", "px2_twin/sims/bolt/__init__.py",
                "px2_twin/sims/shot/__init__.py"):
        open(os.path.join(c.main, *rel.split("/")), "w").write("")
    open(os.path.join(c.main, "px2_twin", "sims", "bolt", "rail.py"), "w").write("X = 1\n")
    open(os.path.join(c.main, "px2_twin", "sims", "shot", "sim.py"), "w").write("Y = 1\n")
    open(os.path.join(c.main, "conftest.py"), "w", newline="\n").write(SLOW_CONFTEST)
    note = ("    open(os.path.join(os.environ['PX2_ROOT'], 'test_runs.txt'), 'a').write("
            "'{}@' + os.path.basename(os.getcwd()) + '\\n')\n")
    open(os.path.join(c.main, "px2_twin", "sims", "bolt", "test_rail.py"), "w", newline="\n").write(
        "import os, pytest\n@pytest.mark.slow\ndef test_rail_imports():\n" + note.format("rail_slow")
        + ("    from px2_twin.sims.bolt import rail\n    assert rail.X == 1\n" if not rail_ok else ""))
    open(os.path.join(c.main, "px2_twin", "sims", "shot", "test_sim.py"), "w", newline="\n").write(
        "import os\ndef test_sim():\n" + note.format("sim_quick"))
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "sim packages, a quick and a slow test")


@test
def T69_background_full_suite_finds_a_red_main_without_gating_any_merge():
    c = Ctx("t69", [task("A", 2, tests=""), task("B", 2, deps=("A",), tests="")],
            {"A.builder": [W("px2_twin/sims/bolt/rail.py")], "B.builder": [W("px2_twin/sims/shot/sim.py")]},
            merge_affected_only=True, tier3_always_full=False, full_suite_every=1, light_merge_paths=[],
            suite_shards=2, merge_quick_marker="not slow", full_suite_background=True, full_bg_chunk_s=1)
    bg_setup(c, rail_ok=False)
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=400)
    assert c.st() == {"A": "done", "B": "done"}, (c.st(), out[-1500:])
    assert "full suite in the background" in out and "full suite for" not in out, out[-1500:]
    ran = test_runs(c)
    assert "rail_slow@merge" not in ran, ("full_suite_every=1 no longer puts the slow test in a merge", ran)
    assert "rail_slow@full" in ran, ("the background full suite ran the slow test on main", ran, out[-1500:])
    assert re.search(r"MAIN IS RED: px2_twin/sims/bolt/test_rail\.py fail on main \w+ \(background full suite", out), out[-1500:]
    assert "px2_twin/sims/bolt/test_rail.py" in c.text("MAIN_RED.md"), c.text("MAIN_RED.md")
    st = json.load(open(os.path.join(c.root, "run2_state", "state.json")))
    assert st.get("main_red") == ["px2_twin/sims/bolt/test_rail.py"], st.get("main_red")
    main_now = git(c.main, "rev-parse", "main")
    assert st["full_bg"]["last_sha"] == main_now and not st["full_bg"]["todo"], st.get("full_bg")
    assert st.get("green_sha") != main_now, "a red cycle is not green"
    assert "Run 2 stopped cleanly." in out, out[-800:]


@test
def T70_background_full_suite_green_sets_green_sha_and_clears_a_fixed_red_file():
    c = Ctx("t70", [task("A", 2, tests="")], {"A.builder": [W("px2_twin/sims/shot/sim.py")]},
            merge_affected_only=True, tier3_always_full=False, full_suite_every=1, light_merge_paths=[],
            suite_shards=2, merge_quick_marker="not slow", full_suite_background=True, full_bg_chunk_s=1)
    bg_setup(c, rail_ok=True)
    os.makedirs(os.path.join(c.root, "run2_state"), exist_ok=True)
    st0 = os.path.join(c.root, "run2_state", "state.json")
    state = json.load(open(st0)) if os.path.exists(st0) else {}
    state.setdefault("tasks", {}); state.setdefault("merges_since_full", 0)
    state["main_red"] = ["px2_twin/sims/bolt/test_rail.py"]      # red earlier, fixed since: the cycle clears it
    json.dump(state, open(st0, "w"))
    open(os.path.join(c.root, "run2_state", "MAIN_RED.md"), "w").write("# Main is red\n")
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=400)
    assert c.st() == {"A": "done"}, (c.st(), out[-1500:])
    ran = test_runs(c)
    assert "rail_slow@full" in ran and "rail_slow@merge" not in ran, ran
    assert "background full suite: green" in out, out[-1500:]
    st = json.load(open(st0))
    main_now = git(c.main, "rev-parse", "main")
    assert st.get("green_sha") == main_now and st.get("merges_since_full") == 0, (st.get("green_sha"), main_now, st.get("merges_since_full"))
    assert not st.get("main_red") and not os.path.exists(os.path.join(c.root, "run2_state", "MAIN_RED.md")), st.get("main_red")


def bg_unit(name: str, files: dict[str, bool], st: dict):
    """run2 loaded in-process for bg_full_step alone: git, the clock of main and pytest are stand-ins. `files` maps
    each test file of main to whether it passes; returns (module, list of the only_files of each test run, main sha
    holder: set [0] to move main)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"run2_{name}", os.path.join(KIT, "run2.py"))
    r2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r2)
    d = os.path.join(BASE, name)
    r2.STATE, r2.FULL_WT = os.path.join(d, "run2_state"), os.path.join(d, "full")
    for f in files:
        os.makedirs(os.path.dirname(os.path.join(r2.FULL_WT, f)), exist_ok=True)
        open(os.path.join(r2.FULL_WT, f), "w").write("")
    os.makedirs(r2.STATE, exist_ok=True)
    runs: list[list[str]] = []
    head = ["sha1" + "0" * 36]

    def fake_tests(settings, cwd, tests, timeout_s, failed_files=None, only_files=None, **kw):
        runs.append(list(only_files))
        bad = [f for f in only_files if not files[f]]
        if failed_files is not None:
            failed_files.extend(bad)
        return ("fail" if bad else "pass"), 1.0, ""
    r2.run_tests, r2.main_sha, r2.git_out = fake_tests, lambda: head[0], lambda *a: (0, "")
    r2.collect_test_files = lambda s, cwd: sorted(files)
    r2.load_suite_times = lambda quick=False: {f: 10.0 * (i + 1) for i, f in enumerate(sorted(files))}
    st.setdefault("tasks", {})
    if st.get("main_red"):
        r2.write_main_red(st)
    return r2, runs, head


BG_S = dict(suite_timeout_s=60, full_bg_chunk_s=25)


@test
def T71_red_files_are_re_checked_alone_as_soon_as_main_moves():
    st = {"main_red": ["tests/test_broken.py", "tests/test_fixed.py"],
          "main_red_at": {"tests/test_fixed.py": "sha0", "tests/test_broken.py": "sha0"}, "main_red_sha": "sha0",
          "full_bg": {"sha0": "sha0", "n": 4, "todo": ["tests/test_c.py", "tests/test_d.py"], "red": [], "flaky": [],
                      "last_sha": "", "chunks": 3, "t0": time.time()}}
    files = {"tests/test_fixed.py": True, "tests/test_broken.py": False, "tests/test_c.py": True, "tests/test_d.py": True}
    r2, runs, head = bg_unit("t71", files, st)
    import contextlib, io
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = r2.bg_full_step(BG_S, st)
    assert r == "ran" and runs == [["tests/test_broken.py", "tests/test_fixed.py"]], (r, runs)
    assert st["main_red"] == ["tests/test_broken.py"] and st["main_red_at"] == {"tests/test_broken.py": head[0]}, st
    assert st["full_bg"]["todo"] == ["tests/test_c.py", "tests/test_d.py"], ("the cycle walk waits", st["full_bg"])
    log = out.getvalue()
    assert re.search(r"background full suite: tests/test_fixed\.py green again on main sha1", log), log
    assert "tests/test_broken.py still red on main sha1" in log, log
    red_md = open(os.path.join(r2.STATE, "MAIN_RED.md")).read()
    assert "test_broken.py" in red_md and "test_fixed.py" not in red_md, red_md
    saved = json.load(open(os.path.join(r2.STATE, "state.json")))
    assert saved["main_red"] == ["tests/test_broken.py"], saved
    # main has not moved: no second re-check, the cycle goes on
    with contextlib.redirect_stdout(io.StringIO()):
        r2.bg_full_step(BG_S, st)
    assert runs[1:] == [["tests/test_c.py"]], runs
    # main moves and the last red file is fixed: cleared, MAIN_RED.md removed
    head[0], files["tests/test_broken.py"] = "sha2" + "0" * 36, True
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r2.bg_full_step(BG_S, st)
    assert runs[2:] == [["tests/test_broken.py"]], runs
    assert not st.get("main_red") and not st.get("main_red_at"), st
    assert not os.path.exists(os.path.join(r2.STATE, "MAIN_RED.md"))
    assert "green again on main sha2" in out.getvalue() and "MAIN_RED.md removed" in out.getvalue(), out.getvalue()


@test
def T71B_a_red_re_check_gives_way_to_a_merge():
    st = {"main_red": ["tests/test_broken.py"], "main_red_at": {"tests/test_broken.py": "sha0"}, "main_red_sha": "sha0",
          "full_bg": {"sha0": "sha0", "n": 2, "todo": ["tests/test_c.py"], "red": [], "flaky": [],
                      "last_sha": "", "chunks": 1, "t0": time.time()}}
    r2, runs, head = bg_unit("t71b", {"tests/test_broken.py": False, "tests/test_c.py": True}, st)
    r2.STOP_NOW = os.path.join(r2.STATE, "STOP_NOW")
    plain, waited = r2.run_tests, []

    def slow_tests(*a, abort=None, **kw):       # a merge arrives while the red file runs
        runs.append(list(kw["only_files"]))
        with r2.MERGE_WAIT_LOCK:
            r2.MERGE_WAIT["X"] = {}
        waited.append(abort is not None and abort.wait(10))
        return "stopped", 1.0, ""
    r2.run_tests = slow_tests
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        r = r2.bg_full_step(BG_S, st)
    assert waited == [True] and r == "busy", (waited, r)
    assert st["main_red"] == ["tests/test_broken.py"] and st["main_red_at"] == {"tests/test_broken.py": "sha0"}, st
    assert not r2.TEST_LOCK.locked(), "the merge can take the test lock"
    r2.MERGE_WAIT.clear()
    r2.run_tests = plain                        # the merge is over: the file is still due and is judged
    with contextlib.redirect_stdout(io.StringIO()):
        r2.bg_full_step(BG_S, st)
    assert runs[1:] == [["tests/test_broken.py"]] and st["main_red_at"] == {"tests/test_broken.py": head[0]}, (runs, st)


@test
def T72_no_re_check_while_main_has_not_moved():
    sha = "sha1" + "0" * 36
    st = {"main_red": ["tests/test_broken.py"], "main_red_at": {"tests/test_broken.py": sha},
          "full_bg": {"sha0": sha, "n": 3, "todo": ["tests/test_a.py", "tests/test_b.py"], "red": [], "flaky": [],
                      "last_sha": "", "chunks": 1, "t0": time.time()}}
    files = {"tests/test_broken.py": False, "tests/test_a.py": True, "tests/test_b.py": True}
    r2, runs, head = bg_unit("t72", files, st)
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        r2.bg_full_step(BG_S, st)
        r2.bg_full_step(BG_S, st)
    assert runs == [["tests/test_a.py"], ["tests/test_b.py"]], runs
    assert st["main_red"] == ["tests/test_broken.py"], st


@test
def T73_a_new_cycle_runs_the_red_files_first():
    st = {"main_red": ["tests/test_a_red.py"], "main_red_at": {"tests/test_a_red.py": "sha0"},
          "full_bg": {"last_sha": "sha0", "todo": []}}
    # load_suite_times: the later the name, the longer: longest first would put test_a_red.py last
    files = {"tests/test_a_red.py": False, "tests/test_b.py": True, "tests/test_c.py": True}
    r2, runs, head = bg_unit("t73", files, st)
    import contextlib, io
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r2.bg_full_step(BG_S, st)
    assert runs[0] == ["tests/test_a_red.py"], runs
    assert st["full_bg"]["todo"] == ["tests/test_c.py", "tests/test_b.py"], st["full_bg"]
    assert st["main_red"] == ["tests/test_a_red.py"] and st["main_red_at"] == {"tests/test_a_red.py": head[0]}, st
    with contextlib.redirect_stdout(io.StringIO()):
        r2.bg_full_step(BG_S, st)
    assert runs[2:] == [["tests/test_c.py"]], ("red again on this main: not re-checked, the cycle goes on", runs)



def fast_unit(name: str):
    """run2 loaded in-process with its state and main under the selftest folder (coord/faster tests)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"run2_{name}", os.path.join(KIT, "run2.py"))
    r2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r2)
    d = os.path.join(BASE, name)
    r2.STATE, r2.MAIN = os.path.join(d, "run2_state"), os.path.join(d, "main")
    r2.TEST_TIMES, r2.SLOW_EXTRA = os.path.join(r2.STATE, "test_durations.json"), os.path.join(r2.STATE, "slow_tests_auto.txt")
    r2.STOP, r2.STOP_NOW = os.path.join(d, "no_stop"), os.path.join(d, "no_stop_now")
    os.makedirs(os.path.join(r2.STATE, "logs"), exist_ok=True)
    os.makedirs(os.path.join(r2.MAIN, "tests"), exist_ok=True)
    return r2, d


@test
def T74_a_targeted_test_that_fails_under_load_is_run_again_alone_before_rework():
    r2, d = fast_unit("t74")
    wt = os.path.join(d, "w1")
    os.makedirs(os.path.join(wt, "tests"))
    # fails the first time it runs (the flag file is not there yet), passes the second: a load-timed test
    open(os.path.join(wt, "tests", "test_flaky.py"), "w", newline="\n").write(
        "import os\ndef test_ok():\n    assert True\ndef test_timed():\n    p = os.path.join(os.path.dirname(__file__), 'ran_once')\n"
        "    first = not os.path.exists(p)\n    open(p, 'w').write('x')\n    assert not first, 'timed out with the PC busy'\n")
    open(os.path.join(wt, "tests", "test_broken.py"), "w", newline="\n").write(
        "import os\ndef test_broken():\n    open(os.path.join(os.path.dirname(__file__), 'broken_runs'), 'a').write('x')\n    assert False\n")
    s = dict(r2.DEFAULTS, python=PY, omp_threads=1, suite_shards=1)
    import contextlib, io
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        res_off, _, _ = r2.run_targeted(s, wt, "tests/test_flaky.py", 120)
        os.remove(os.path.join(wt, "tests", "ran_once"))
        res_on, _, _ = r2.run_targeted(dict(s, targeted_retry_alone=True), wt, "tests/test_flaky.py", 120)
        res_bad, _, tail = r2.run_targeted(dict(s, targeted_retry_alone=True), wt, "tests/test_flaky.py tests/test_broken.py", 120)
    assert res_off == "fail", "without the setting a failure is a failure"
    assert res_on == "pass", ("failed busy, passed alone: not sent back", res_on, out.getvalue())
    assert "pass when run alone" in out.getvalue() and "tests/test_flaky.py::test_timed" in out.getvalue(), out.getvalue()
    log = [json.loads(l) for l in open(os.path.join(r2.STATE, "load_sensitive.jsonl"))]
    assert log and log[0]["tests"] == ["tests/test_flaky.py::test_timed"], log
    assert res_bad == "fail" and tail.startswith("(Failed twice"), (res_bad, tail[:200])
    assert open(os.path.join(wt, "tests", "broken_runs")).read() == "xx", "the failing test alone is run again, once"


@test
def T75_per_test_times_feed_an_extra_slow_list_that_keeps_quick_runs_in_budget():
    r2, d = fast_unit("t75")
    for f in ("tests/test_a.py", "tests/test_b.py", "tests/test_gone.py"):
        open(os.path.join(r2.MAIN, *f.split("/")), "w").write("")
    os.remove(os.path.join(r2.MAIN, "tests", "test_gone.py"))
    open(os.path.join(r2.MAIN, "tests", "slow_tests.txt"), "w", newline="\n").write("tests/test_b.py::test_listed  # 300 s\n")

    def junit(cases):
        x = os.path.join(d, "x%d" % len(os.listdir(d)))
        os.makedirs(x)
        open(os.path.join(x, "shard0.xml"), "w").write("<testsuites><testsuite>" + "".join(
            f'<testcase classname="{c}" name="{n}" file="{f}" time="{t}"/>' for f, c, n, t in cases) + "</testsuite></testsuites>")
        return x
    counts = {"tests/test_a.py": 4, "tests/test_b.py": 2, "tests/test_gone.py": 1}
    # a full run: the fixture cost (200 s) sits on the first test of test_a.py
    r2.record_suite_times(junit([("tests/test_a.py", "tests.test_a", "test_first", 200), ("tests/test_a.py", "tests.test_a", "test_p[1]", 30),
                                 ("tests/test_a.py", "tests.test_a", "test_p[2]", 30), ("tests/test_a.py", "tests.test_a.TestK", "test_small", 4),
                                 ("tests/test_b.py", "tests.test_b", "test_listed", 300), ("tests/test_b.py", "tests.test_b", "test_mid", 20),
                                 ("tests/test_gone.py", "tests.test_gone", "test_x", 500)]), 1, counts, prune=False)
    data = json.load(open(r2.TEST_TIMES))
    assert data["tests/test_a.py::test_p"] == {"f": 60.0} and data["tests/test_a.py::TestK::test_small"] == {"f": 4.0}, data
    s = dict(r2.DEFAULTS, merge_quick_budget_s=50, slow_min_test_s=15)
    line = r2.refresh_slow_extra(s, force=True)
    extra = r2.slow_list_ids(r2.SLOW_EXTRA)
    assert extra == {"tests/test_a.py::test_first", "tests/test_a.py::test_p"}, (extra, line)
    assert "2 extra slow test(s)" in line and "test_gone" not in open(r2.SLOW_EXTRA).read(), line
    assert r2.refresh_slow_extra(s) == "", "not rewritten before slow_refresh_s"
    # a quick run with that list: test_first is skipped, so the fixture cost moves to test_small. It is not listed for
    # that (until 12-30 it was, then the next one, until the whole file was out): 4 s is its own time
    r2.record_suite_times(junit([("tests/test_a.py", "tests.test_a.TestK", "test_small", 204), ("tests/test_b.py", "tests.test_b", "test_mid", 20)]),
                          1, counts, prune=False, kind="quick")
    assert json.load(open(r2.TEST_TIMES))["tests/test_a.py::TestK::test_small"] == {"f": 4.0, "q": 204.0}
    r2.refresh_slow_extra(s, force=True)
    assert "tests/test_a.py::TestK::test_small" not in r2.slow_list_ids(r2.SLOW_EXTRA), open(r2.SLOW_EXTRA).read()
    r2.refresh_slow_extra(dict(s, slow_never=["tests/test_a.py::test_first"]), force=True)
    assert "tests/test_a.py::test_first" not in r2.slow_list_ids(r2.SLOW_EXTRA), "slow_never keeps a test in the quick runs"
    assert r2.refresh_slow_extra(dict(s, merge_quick_budget_s=0), force=True) == "", "0 turns it off"
    assert r2.compute_env(s).get("PX2_SLOW_EXTRA") == r2.SLOW_EXTRA and "PX2_SLOW_EXTRA" not in r2.compute_env(dict(s, merge_quick_budget_s=0))
    # the root conftest.py marks the extra list slow as well
    repo = os.path.dirname(KIT)
    if os.path.isfile(os.path.join(repo, "tests", "test_slow_list.py")):
        lst = os.path.join(d, "extra.txt")
        open(lst, "w", newline="\n").write("tests/test_slow_list.py::test_comments_and_blank_lines_are_ignored  # 1 s\n")
        cmd = [PY, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "-m", "not slow", "tests/test_slow_list.py"]
        with_extra = sh(cmd, repo, env=dict(os.environ, PX2_SLOW_EXTRA=lst)).stdout
        without = sh(cmd, repo, env={k: v for k, v in os.environ.items() if k != "PX2_SLOW_EXTRA"}).stdout
        assert "test_slow_list.py: 4" in without and "test_slow_list.py: 3" in with_extra, (with_extra, without)


@test
def T76_a_task_waiting_to_merge_holds_no_worker():
    slow_merge = ("import os, time\ndef test_slow_at_merge():\n    if os.path.basename(os.getcwd()) == 'merge':\n        time.sleep(12)\n")
    for name, on in (("t76on", True), ("t76off", False)):
        c = Ctx(name, [task("A", 2, tests="tests/test_slow_merge.py"), task("B", 2, tests="")],
                {"A.builder": [W("a.txt")], "B.builder": [W("b.txt")]}, merge_frees_worker=on)
        open(os.path.join(c.main, "tests", "test_slow_merge.py"), "w", newline="\n").write(slow_merge)
        git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "a test that is slow in the merge worktree")
        rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=400)
        assert c.st() == {"A": "done", "B": "done"}, (name, c.st(), out[-1500:])
        assert {"a.txt", "b.txt"} <= set(c.on_main()), c.on_main()
        i_b, i_a = out.index("Dispatching B"), out.index("A merged into main")
        if on:
            assert "Merging A (merge_queue), no worker held" in out, out[-1500:]
            assert i_b < i_a, ("with one worker, B is built while A merges", out[-1500:])
        else:
            assert "no worker held" not in out and i_a < i_b, ("as before: the worker is held through the merge", out[-1500:])


@test
def T77_a_stray_established_file_is_put_back_and_cad_snapshots_get_their_tests_before_audit():
    c = Ctx("t77", [task("A", 2, tests=""), task("B", 2, tests="")],
            {"A.builder": [W("a.txt", "docs/established/OTHER.md")],
             "B.builder": [W("data/cad_snapshots/new/part.json"), W("data/cad_snapshots/new/part.json", "classified.txt")]},
            facts_dir="docs/established", cad_snapshot_tests=["tests/test_snap.py"])
    open(os.path.join(c.main, "tests", "test_snap.py"), "w", newline="\n").write(
        "import os\ndef test_new_snapshots_are_classified():\n"
        "    assert not os.path.isdir('data/cad_snapshots/new') or os.path.exists('classified.txt'), 'unclassified snapshot'\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "a test that reads the snapshot folder")
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=400)
    assert c.st() == {"A": "done", "B": "done"}, (c.st(), out[-1500:])
    assert "docs/established/OTHER.md" not in c.on_main() and "a.txt" in c.on_main(), c.on_main()
    assert "docs/established/OTHER.md written by the builder; put back as on main" in out, out[-1500:]
    assert len(c.calls("A", "builder")) == 1, "the stray file costs no builder pass"
    b = c.calls("B", "builder")
    assert len(b) == 2 and len(c.calls("B", "auditor")) == 1, ("the snapshot test fails before the audit, not at merge", len(b), out[-1500:])
    st = json.load(open(os.path.join(c.root, "run2_state", "state.json")))["tasks"]["B"]
    assert st["merge_fails"] == 0, st["merge_fails"]


@test
def T78_a_single_task_merge_does_not_run_its_own_test_files_twice():
    for name, on, want in (("t78on", True, 1), ("t78off", False, 2)):
        c = Ctx(name, [task("A", 2, tests="px2_twin/sims/bolt/test_rail.py")], {"A.builder": [W("px2_twin/sims/bolt/rail.py")]},
                merge_affected_only=True, tier3_always_full=False, full_suite_every=99, light_merge_paths=[],
                suite_shards=2, merge_skip_rerun_targeted=on)
        os.makedirs(os.path.join(c.main, "px2_twin", "sims", "bolt"))
        for rel in ("px2_twin/__init__.py", "px2_twin/sims/__init__.py", "px2_twin/sims/bolt/__init__.py"):
            open(os.path.join(c.main, *rel.split("/")), "w").write("")
        open(os.path.join(c.main, "px2_twin", "sims", "bolt", "rail.py"), "w").write("X = 1\n")
        recorder(c, "px2_twin/sims/bolt/test_rail.py")
        recorder(c, "px2_twin/sims/bolt/test_other.py")
        git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "a sim package with two test files")
        rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=400)
        assert c.st() == {"A": "done"}, (name, c.st(), out[-1500:])
        ran = test_runs(c)
        assert ran.count("px2_twin/sims/bolt/test_rail.py") == want, (name, ran, out[-1200:])
        assert ran.count("px2_twin/sims/bolt/test_other.py") == 1, (name, ran)


@test
def T79_workers_live_raises_and_lowers_the_worker_count_without_a_restart():
    gate = lambda k: os.path.join(BASE, "t79", f"go_{k}")
    tasks = [task(k, 1, tests="") for k in "ABCDEF"]
    plan = {f"{k}.builder": [dict(W(f"{k.lower()}.txt"), until=gate(k))] for k in "ABCD"}
    plan.update({f"{k}.builder": [W(f"{k.lower()}.txt")] for k in "EF"})
    c = Ctx("t79", tasks, plan, workers_live=3, task_timeout_s=600)
    out_path = os.path.join(c.root, "run_out.txt")
    out_f = open(out_path, "w")
    p = subprocess.Popen([PY, "-B", os.path.join(c.main, "run2", "run2.py"), "run", "--workers", "1", "--skip-preflight"],
                         cwd=c.main, env=c.env(), stdin=subprocess.DEVNULL, stdout=out_f, stderr=subprocess.STDOUT)
    out = lambda: open(out_path, encoding="utf-8", errors="replace").read()
    running = lambda: sorted(c.live().get("active", {}))
    worst: list[int] = []       # how many ran each time E or F was seen running, once the count was lowered

    def watch(cond):
        def f():
            r = running()
            if set(r) & {"E", "F"}:
                worst.append(len(r))
            return cond()
        return f
    try:
        assert wait_for(lambda: len(c.calls(role="builder")) >= 3, 60), c.calls()
        time.sleep(4)
        assert {x["task"] for x in c.calls(role="builder")} == {"A", "B", "C"}, ("workers_live 3 beats --workers 1", c.calls())
        assert c.live().get("workers") == 3, c.live()
        c.settings["workers_live"] = 4          # raise while A, B, C run: D starts in wt2\w4, no restart
        c.set_queue(tasks)
        assert wait_for(lambda: c.calls("D", "builder"), 60), out()[-1500:]
        assert wait_for(lambda: c.live().get("workers") == 4, 20), c.live()
        assert "workers now 4 (was 3)" in out() and c.live()["active"]["D"]["wt"] == "w4", (out()[-800:], c.live())
        assert not c.calls("E") and not c.calls("F"), "more than 4 sessions"
        c.settings["workers_live"] = 2          # lower while 4 run: none is stopped, nothing new until fewer than 2 run
        c.set_queue(tasks)
        assert wait_for(lambda: "workers now 2 (was 4)" in out(), 60), out()[-800:]
        assert wait_for(lambda: c.live().get("workers") == 2, 20), c.live()
        for k in "AB":
            open(gate(k), "w").close()
            assert wait_for(watch(lambda: k not in running() and c.st()[k] == "done"), 120), (k, c.live(), out()[-1500:])
        time.sleep(20)          # C and D still run: two sessions, two slots, nothing new
        assert running() == ["C", "D"] and not c.calls("E") and not c.calls("F"), (running(), c.calls())
        open(gate("C"), "w").close()        # one left: one slot is free again
        assert wait_for(watch(lambda: c.calls("E", "builder")), 120), out()[-1500:]
        open(gate("D"), "w").close()
        p.wait(timeout=300)
        assert c.st() == {k: "done" for k in "ABCDEF"}, (c.st(), out()[-1500:])
        assert all(len(c.calls(k, "builder")) == 1 for k in "ABCDEF"), ("no session was stopped or run twice", c.calls())
        assert worst and max(worst) <= 2, ("never more than 2 sessions once lowered to 2", worst)
        assert os.path.isdir(os.path.join(c.root, "wt2", "w4")), "the 4th slot made its worktree like the others"
    finally:
        for k in "ABCD":
            open(gate(k), "w").close()
        if p.poll() is None:
            p.wait(timeout=300)
        out_f.close()


PT_TESTS = {
    # burns CPU for 9 s, silent: past a 4-5 s deadline only the CPU says it is working
    "test_busy.py": "import time\ndef test_busy():\n    t = time.time()\n    while time.time() - t < 9:\n"
                    "        sum(range(20000))\n",
    "test_spin.py": "def test_spin():\n    while True:\n        sum(range(20000))\n",
    "test_hang.py": "import time\ndef test_hang():\n    time.sleep(120)\n",
}


def pt_unit(name: str, test_file: str, **settings):
    """run_targeted on one stand-in test with deadlines of seconds; returns (result, wall s, tail, log, records)."""
    r2, d = fast_unit(name)
    wt = os.path.join(d, "w1")
    os.makedirs(os.path.join(wt, "tests"))
    open(os.path.join(wt, "tests", test_file), "w", newline="\n").write(PT_TESTS[test_file])
    s = dict(r2.DEFAULTS, python=PY, omp_threads=1, suite_shards=1, **settings)
    import contextlib, io
    out = io.StringIO()
    t0 = time.time()
    with contextlib.redirect_stdout(out):
        res, _, tail = r2.run_targeted(s, wt, f"tests/{test_file}", 4)
    wall = time.time() - t0
    path = os.path.join(r2.STATE, "load_sensitive.jsonl")
    recs = [json.loads(l) for l in open(path)] if os.path.exists(path) else []
    return res, wall, tail, out.getvalue(), recs


PT_ON = dict(progress_timeout=True, progress_timeout_slice_s=3, progress_timeout_idle_s=4, progress_timeout_cpu_s=0.5)


@test
def T80_a_test_still_burning_cpu_at_the_deadline_is_extended_and_finishes():
    # idle 30 s here: with Defender busy, pytest's start-up can wait tens of seconds on file scans with no CPU of
    # its own (measured 12-15: 74 s, 0.9 s CPU). The window must outlast that for the burner to be seen.
    res, wall, tail, log, recs = pt_unit("t80", "test_busy.py", **dict(PT_ON, progress_timeout_max_factor=20,
                                                                       progress_timeout_idle_s=30))
    assert res == "pass", (res, tail[-600:], log)
    assert wall > 4 and re.search(r"timeout extended: targeted tests in w1 still progressing \(cpu \+[\d.]+ s, "
                                  r"output \+\d+ B\), now \d+ s of 80", log), (wall, log)
    assert "finished" in log and "thanks to the extension" in log, log
    assert len(recs) == 1 and recs[0]["where"] == "w1" and recs[0]["first"] == "timeout", recs
    assert recs[0]["tests"] == ["tests/test_busy.py"] and recs[0]["extended_s"] > 0 and recs[0]["rc"] == 0, recs


@test
def T81_a_test_silent_past_the_deadline_is_killed_after_the_idle_window_as_a_real_timeout():
    res, wall, tail, log, recs = pt_unit("t81", "test_hang.py", progress_timeout_max_factor=20, **PT_ON)
    assert res == "timeout", (res, log)
    assert re.search(r"targeted tests in w1 hung: no CPU or output for \d+ s", log), log
    assert "hung: no CPU or output" in tail, ("the verdict says why", tail[-400:])
    assert wall < 60 and not recs, (wall, recs)


@test
def T82_a_test_progressing_forever_is_killed_at_the_cap():
    # run_proc itself with a plain `python -c` spinner (starts in a second, unlike pytest on a busy PC)
    r2, d = fast_unit("t82")
    s = dict(r2.DEFAULTS, **dict(PT_ON, progress_timeout_max_factor=3, progress_timeout_idle_s=10))
    import contextlib, io
    out = io.StringIO()
    t0 = time.time()
    with contextlib.redirect_stdout(out):
        rc, _, err, flag = r2.run_proc([PY, "-c", "while True: sum(range(20000))"], d, 4,
                                       extend=r2.progress_watch(s, "targeted tests in t82", d, ["tests/test_spin.py"]))
    wall, log = time.time() - t0, out.getvalue()
    assert flag == "timeout" and rc == 124, (flag, rc, log)
    assert "timeout extended:" in log and re.search(r"timeout at the cap: targeted tests in t82 still progressing at "
                                                    r"\d+ s of 12 s \(3 x 4 s\), killed", log), log
    assert "timeout at the cap" in err, "the verdict says why"
    assert 12 <= wall < 60 and not os.path.exists(os.path.join(r2.STATE, "load_sensitive.jsonl")), wall


@test
def T83_without_the_setting_a_test_is_killed_at_the_deadline():
    res, wall, tail, log, recs = pt_unit("t83", "test_spin.py")
    assert res == "timeout" and wall < 30, (res, wall, log)     # 4 s, plus taskkill on a busy PC
    assert "extended" not in log and "hung" not in log and "cap" not in log and not recs, (log, recs)
    r2, _ = fast_unit("t83b")
    assert r2.progress_watch(dict(r2.DEFAULTS), "x", "w1") is None, "off by default"


@test
def T84_a_question_to_gabriel_carries_its_picture_kept_outside_the_worktree():
    pic = lambda t: f"docs/cards/{t}_spot.png"
    c = Ctx("t84", [task("P"), task("N"), task("M"), task("X")],
            {"P.builder": [dict(W(pic("P")), status="needs_human", card={"plain": "p", "question": "q", "picture": pic("P")})],
             "N.builder": [dict(W("docs/cards/spot.png"), status="not_needed", reason="done on main", picture="docs/cards/spot.png")],
             "M.builder": [{"status": "needs_human", "card": {"question": "q", "picture_missing": "no CAD open"}}],
             "X.builder": [dict(W("notes2.txt"), status="needs_human", card={"question": "q", "picture": "../notes.txt"})]})
    c.run("run", "--workers", "2")
    s = c.state()
    assert c.st() == {"P": "needs_human", "N": "needs_human", "M": "needs_human", "X": "needs_human"}, c.st()
    cards = os.path.join(c.root, "run2_state", "cards")
    p, n = s["P"]["decision_card"], s["N"]["decision_card"]
    assert p["picture"] == os.path.join(cards, "P_spot.png") and open(p["picture"]).read() == "P work\n", p
    assert p["plain"] == "p" and "picture_missing" not in p, p
    assert n["picture"] == os.path.join(cards, "N_spot.png") and "no longer needed" in n["question"], n   # ID prefixed
    assert "run2.py done N" in " ".join(n["options"]) and n["recommendation"] == "done on main", n
    assert s["M"]["decision_card"]["picture_missing"] == "no CAD open" and "picture" not in s["M"]["decision_card"]
    assert "refused" in s["X"]["decision_card"]["picture_missing"] and "picture" not in s["X"]["decision_card"]
    assert "P_spot.png" in c.text("NEEDS_GABRIEL.md"), c.text("NEEDS_GABRIEL.md")[:400]


@test
def T85_an_unaudited_task_files_no_established_facts_and_an_audited_one_still_does():
    c = Ctx("t85", [task("U", 1), task("A", 3)], {
        "U.builder": [dict(W("u.txt"), established=["a Tier 1 claim nobody audited"])],
        "A.builder": [dict(W("a.txt"), established=["an audited claim, docs/a.md"])]},
        facts_dir="docs/established")
    c.run("run", "--workers", "2")
    assert c.st() == {"U": "done", "A": "done"}, c.st()
    assert "u.txt" in c.on_main() and "docs/established/U.md" not in c.on_main(), c.on_main()
    assert "docs/established/A.md" in c.on_main(), c.on_main()
    head = git(c.main, "show", "main:docs/established/A.md").splitlines()[0]
    assert re.match(r"# A: established \(audit round [1-9]\d* passed, ", head), head


def unit_repo(r2, d: str, files: dict[str, str]) -> str:
    """A git repository at r2.MERGE_WT (under the test folder) with `files` committed on it; returns its sha."""
    r2.MERGE_WT = os.path.join(d, "merge")
    os.makedirs(r2.MERGE_WT, exist_ok=True)
    if not os.path.isdir(os.path.join(r2.MERGE_WT, ".git")):
        git(r2.MERGE_WT, "init", "-q", "-b", "main", ".")
        git(r2.MERGE_WT, "config", "user.name", "selftest")
        git(r2.MERGE_WT, "config", "user.email", "selftest@example.invalid")
    for rel, text in files.items():
        p = os.path.join(r2.MERGE_WT, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", newline="\n").write(text)
    git(r2.MERGE_WT, "add", "-A")
    git(r2.MERGE_WT, "commit", "-qm", "step")
    return git(r2.MERGE_WT, "rev-parse", "HEAD")


@test
def T86_train_blame_needs_a_second_failure_run_alone():
    r2, d = fast_unit("t86")
    flag = os.path.join(d, "ran_once").replace("\\", "/")
    # fails the first time it runs anywhere (a load-timed test), passes every time after
    flaky = (f"import os\ndef test_timed():\n    first = not os.path.exists({flag!r})\n    open({flag!r}, 'w').write('x')\n"
             "    assert not first, 'timed out with the PC busy'\n")
    real = "import os\ndef test_no_bad():\n    assert not os.path.exists('bad.txt'), 'bad.txt breaks it'\n"
    sha_a = unit_repo(r2, d, {"tests/test_flaky.py": flaky, "tests/test_real.py": real, "a.txt": "a\n"})
    sha_b = unit_repo(r2, d, {"b.txt": "b\n"})
    sha_bad = unit_repo(r2, d, {"bad.txt": "bad\n"})
    s = dict(r2.DEFAULTS, python=PY, omp_threads=1, suite_shards=1, targeted_timeout_s=120)
    import contextlib, io
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        load = r2.train_culprit(s, [({"id": "A"}, sha_a), ({"id": "B"}, sha_b)], ["tests/test_flaky.py"])
        bad = r2.train_culprit(s, [({"id": "A"}, sha_a), ({"id": "B"}, sha_b), ({"id": "BAD"}, sha_bad)],
                               ["tests/test_real.py"])
    assert load is None, ("A was blamed on one failing run of a load-timed test", load, out.getvalue())
    assert "pass when run alone" in out.getvalue() and "load-sensitive" in out.getvalue(), out.getvalue()
    recs = [json.loads(l) for l in open(os.path.join(r2.STATE, "load_sensitive.jsonl"))]
    assert recs and recs[0]["tests"] == ["tests/test_flaky.py::test_timed"], recs
    assert bad and bad["id"] == "BAD", ("a file red twice at BAD's step names BAD", bad, out.getvalue())


@test
def T87_put_off_tasks_go_first_and_docs_only_tasks_merge_alone_with_their_own_tests():
    r2, d = fast_unit("t87")
    assert r2.docs_only_paths(["docs/a.md", "README.md", "docs/cards/x.png", "px2_twin/notes.md"])
    for bad in (["docs/a.md", "run2/README.md"], ["tests/notes.md"], ["docs/a.md", "a.py"], []):
        assert not r2.docs_only_paths(bad), bad
    T, ids = (lambda k: {"id": k}), (lambda tr: [t["id"] for t in tr])
    w = [T("A"), T("B"), T("D"), T("C"), T("E")]
    doc = lambda t: t["id"] == "D"
    assert ids(r2.pick_train(w, [], 4, doc)) == ["A", "B", "C", "E"], "a docs-only task never rides with code tasks"
    assert ids(r2.pick_train(w, ["C"], 4, doc)) == ["C", "A", "B", "E"], "a task put off goes first in the next train"
    assert ids(r2.pick_train(w, ["E", "C"], 2, doc)) == ["E", "C"], "in the order they were put off"
    assert ids(r2.pick_train(w, ["D"], 4, doc)) == ["D"] and ids(r2.pick_train([T("D"), T("A")], [], 4, doc)) == ["D"]
    # end to end: README.md and a PNG under docs/ are no light_merge_paths, yet the task takes the light path alone
    c = Ctx("t87e", [task("DOC")], {"DOC.builder": [W("README.md", "docs/cards/DOC_x.png")]})
    slow_suite(c, 2)
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"DOC": "done"}, (c.st(), out[-900:])
    assert "light merge of DOC: docs only (2 file(s): README.md, docs/cards/DOC_x.png)" in out, out[-900:]
    assert suite_runs(c) == 0, "the full suite ran for a docs-only task"


@test
def T88_a_train_that_throws_a_car_out_retests_only_its_other_cars():
    c = Ctx("t88", [task(k, tests="") for k in ("A", "GOOD", "BAD", "LATE")], {}, task_timeout_s=900)
    gate = os.path.join(c.root, "train_running")
    json.dump({"A.builder": [W("a.txt")], "GOOD.builder": [dict(W("good.txt"), sleep=3)],
               "BAD.builder": [dict(W("bad.txt"), sleep=3), {"sleep": 60}],      # bad.txt fails tests/test_full_only.py
               "LATE.builder": [dict(W("late.txt"), until=gate)]}, open(c.plan, "w"))
    # the suite in the merge worktree holds each merge until the next arrivals wait in merge_queue (state.json)
    open(os.path.join(c.main, "tests", "test_slow_merge.py"), "w", newline="\n").write(
        "import json, os, time\n"
        "def wait_queued(root, names):\n"
        "    end = time.time() + 300\n"
        "    while time.time() < end:\n"
        "        try:\n"
        "            st = json.load(open(os.path.join(root, 'run2_state', 'state.json')))['tasks']\n"
        "            if all(st[k]['status'] == 'merge_queue' for k in names):\n"
        "                return\n"
        "        except (OSError, ValueError, KeyError):\n"
        "            pass\n"
        "        time.sleep(0.5)\n"
        "def test_gate():\n"
        "    if os.path.basename(os.getcwd()) != 'merge':\n        return\n"
        "    root = os.environ['PX2_ROOT']\n"
        "    here = ','.join(f for f in ('good.txt', 'bad.txt', 'late.txt') if os.path.exists(f))\n"
        "    open(os.path.join(root, 'suite_runs.txt'), 'a').write((here or 'a-only') + '\\n')\n"
        "    if os.path.exists('good.txt') and os.path.exists('bad.txt'):\n"
        "        open(os.path.join(root, 'train_running'), 'w').close()      # LATE arrives during this run\n"
        "        wait_queued(root, ['LATE'])\n"
        "    elif not here:\n"
        "        wait_queued(root, ['GOOD', 'BAD'])       # A alone: GOOD and BAD pile up behind it\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "a suite that lets LATE arrive during the GOOD+BAD train")
    p = c.bg("run", "--workers", "4", "--skip-preflight")
    try:
        assert wait_for(lambda: c.st().get("LATE") == "done" and c.st().get("GOOD") == "done", 1200), c.st()
        runs = open(os.path.join(c.root, "suite_runs.txt")).read().split()
        assert runs[:2] == ["a-only", "good.txt,bad.txt"], runs
        assert runs[2:] == ["good.txt", "good.txt,late.txt"], ("GOOD retested alone, LATE after it", runs)
        assert c.state()["BAD"]["status"] in ("rework", "doing"), c.st()
    finally:
        c.run("stop", "--now")
        p.wait(timeout=120)


@test
def T89_a_card_from_failing_tests_names_them_and_points_to_the_log():
    c = Ctx("t89", [task("BAD", tests="")], {"BAD.builder": [W("bad.txt"), W("bad.txt", "b2.txt")]}, suite_shards=2)
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=400)
    assert c.st() == {"BAD": "needs_human"}, (c.st(), out[-900:])
    card = c.state()["BAD"]["decision_card"]
    assert card["failing_tests"] == ["tests/test_full_only.py::test_no_bad"], card
    assert card["options"] == ["unblock (send back to merge)", "rework", "done as is"], card
    assert card["cause"].startswith("AssertionError"), card
    rec = card["recommendation"]
    assert rec.startswith("Failing tests (1): tests/test_full_only.py::test_no_bad. Cause: AssertionError"), rec
    assert "parallel shards" in rec and "short test summary" not in rec and "====" not in rec, ("no raw tail", rec)
    log = open(card["log"], encoding="utf-8").read()
    assert "short test summary" in log and "test_no_bad" in log, log[-600:]
    # an orchestrator card that is not about tests keeps its text; a timeout says so in one line
    r2, d = fast_unit("t89u")
    os.environ["PX2_NO_NOTIFY"] = "1"
    st = {"tasks": {k: dict(status="merge_queue") for k in ("G", "T")}}
    r2.park(st, "G", "G passed its audit but its branch has no commit ahead of main", "Nothing was merged.", park_from="merge_queue")
    assert st["tasks"]["G"]["decision_card"] == {"question": "G passed its audit but its branch has no commit ahead of main",
                                                 "options": [], "recommendation": "Nothing was merged."}
    r2.park(st, "T", "T: tests timed out 5 times at merge", "--- shard #1 (timeout; tests/test_x.py) ---\n..\n"
            "[run2] timeout: suite shard 1/2 in merge hung: no CPU or output for 181 s\n"
            "full suite in 2 parallel shards (1 BLAS thread(s) each): #1 timeout 900 s, #2 pass 30 s", park_from="merge_queue")
    t = st["tasks"]["T"]["decision_card"]
    assert t["cause"].startswith("timeout: suite shard 1/2 in merge hung") and t["failing_tests"] == [], t
    assert "Run: full suite in 2 parallel shards" in t["recommendation"] and os.path.isfile(t["log"]), t


STUB_SERVICE = r'''
import json, os, subprocess, time
class TwinService:
    def warm(self, name):
        root = os.environ["PX2_ROOT"]
        sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        try:
            import psutil
            low = psutil.Process().nice() == getattr(psutil, "BELOW_NORMAL_PRIORITY_CLASS", 10)
        except Exception:
            low = None
        rec = {"sha": sha, "cwd": os.path.basename(os.getcwd()), "cache": os.environ["PX2_TWIN_CACHE_DIR"], "low": low,
               "t0": time.time()}
        if not os.path.exists(os.path.join(root, "first_prewarm")):
            open(os.path.join(root, "first_prewarm"), "w").close()
            end = time.time() + 300     # the first pre-warm lasts until B has merged: no merge may wait for it
            while time.time() < end:
                try:
                    if json.load(open(os.path.join(root, "run2_state", "state.json")))["tasks"]["B"]["status"] == "done":
                        break
                except (OSError, ValueError, KeyError):
                    pass
                time.sleep(0.5)
        rec["t1"] = time.time()
        open(os.path.join(os.environ["PX2_TWIN_CACHE_DIR"], name + "_" + sha[:8] + ".json"), "w").write("{}")
        open(os.path.join(root, "prewarm_runs.jsonl"), "a").write(json.dumps(rec) + "\n")
'''


@test
def T90_after_a_merge_main_is_pre_warmed_in_the_background_one_at_a_time():
    c = Ctx("t90", [task("A", tests=""), task("B", tests="", deps=("A",))], {"A.builder": [W("a.txt")], "B.builder": [W("b.txt")]},
            suite_persist_builds=True, suite_fresh_builds=True, suite_prewarm_builds=["b1"], suite_shards=1)
    os.makedirs(os.path.join(c.main, "px2_twin", "twin"))
    for rel, text in (("px2_twin/__init__.py", ""), ("px2_twin/twin/__init__.py", ""), ("px2_twin/twin/service.py", STUB_SERVICE)):
        open(os.path.join(c.main, *rel.split("/")), "w", newline="\n").write(text)
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "a stand-in TwinService")
    runs_f = os.path.join(c.root, "prewarm_runs.jsonl")
    nruns = lambda: len(open(runs_f).read().split("\n")) - 1 if os.path.exists(runs_f) else 0
    p = c.bg("run", "--workers", "1", "--skip-preflight", "--stay")
    try:
        assert wait_for(lambda: nruns() >= 2, 900), (c.st(), nruns())
        time.sleep(3)
        recs = [json.loads(l) for l in open(runs_f) if l.strip()]
        merges = git(c.main, "log", "--merges", "--format=%H", "main").split()    # newest first: B, A
        assert len(recs) == 2 and [r["sha"] for r in recs] == merges[::-1], (recs, merges)
        assert recs[0]["t1"] - recs[0]["t0"] < 250, "B's merge waited for the pre-warm of A's main"
        assert recs[1]["t0"] >= recs[0]["t1"], "two pre-warms at once"
        bdir = os.path.join(c.root, "run2_state", "twin_build_cache")
        assert all(r["cwd"] == "prewarm" and os.path.normcase(r["cache"]) == os.path.normcase(bdir) for r in recs), recs
        assert os.name != "nt" or all(r["low"] is True for r in recs), ("not at BELOW_NORMAL priority", recs)
        assert {f"b1_{m[:8]}.json" for m in merges} <= set(os.listdir(bdir)), os.listdir(bdir)
    finally:
        c.run("stop")
        p.wait(timeout=300)


@test
def T91_cad_lock_files_skip_archive_folders():
    r2, d = fast_unit("t91")
    cad = os.path.join(d, "cad")
    for rel in ("Assemblies/~$A.SLDASM", "_archive/old/~$B.SLDPRT", "_Archive_2026-12/~$C.SLDPRT", "Parts/x_archive/~$D.SLDPRT",
                "Parts/_archive/~$E.SLDPRT", "Parts/plain.SLDPRT"):
        os.makedirs(os.path.dirname(os.path.join(cad, *rel.split("/"))), exist_ok=True)
        open(os.path.join(cad, *rel.split("/")), "w").close()
    locks = sorted(os.path.relpath(x, cad).replace("\\", "/") for x in r2.cad_lock_files(cad))
    assert locks == ["Assemblies/~$A.SLDASM", "Parts/x_archive/~$D.SLDPRT"], locks


@test
def T92_a_process_left_behind_by_a_clean_exit_is_killed_only_in_its_own_tree():
    outsider = subprocess.Popen([PY, "-c", "import time; time.sleep(600)"])      # not in any tree of the run
    try:
        c = Ctx("t92", [task("A", tests="")], {"A.builder": [dict(W("a.txt"), spawn_child=600, sleep=4)]})
        rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
        assert c.st() == {"A": "done"}, (c.st(), out[-900:])
        left = [int(x) for x in open(c.pids).read().split()]
        assert left and not any(alive(x) for x in left), ("the builder's child outlived its clean exit", left)
        assert "killed what was left of its tree: python" in out.lower(), out[-1500:]
        # a grandchild whose parent died before the root exited is found through the parent seen while it ran: the
        # parent lives past the snapshot taken about 18 s in (12-18: on the busy PC the 0.5 s and 3 s snapshots came
        # before python had even started it), then starts the grandchild in the session's folder and exits
        r2, d = fast_unit("t92u")
        pidf = os.path.join(d, "grandchild.pid")
        child = ("import os, subprocess, sys, time\ntime.sleep(20)\n"
                 "p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(300)'])\n"
                 "open(sys.argv[1] + '.tmp', 'w').write(str(p.pid))\nos.replace(sys.argv[1] + '.tmp', sys.argv[1])\ntime.sleep(1)\n")
        root = (f"import os, subprocess, sys, time\nsubprocess.Popen([sys.executable, '-c', {child!r}, sys.argv[1]])\n"
                "end = time.time() + 120\nwhile not os.path.exists(sys.argv[1]) and time.time() < end:\n    time.sleep(0.2)\n"
                "time.sleep(4)\n")
        import contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc2, _, _, flag = r2.run_proc([PY, "-c", root, pidf], d, 200)
        g = int(open(pidf).read())
        assert flag == "ok" and rc2 == 0 and not alive(g), (flag, rc2, alive(g), buf.getvalue())
        assert alive(outsider.pid), "a process outside the trees was killed"
    finally:
        outsider.kill()


@test
def T93_a_card_reaches_gabriel_only_once_the_coordinator_escalates_it():
    card = {"question": "which bore?", "options": ["a", "b"], "for": "gabriel", "gabriel_question": "self-escalated"}
    # no merge in this test (a loaded PC takes minutes per merge): A is Gabriel's manual task, never dispatched
    c = Ctx("t93", [task("A", mode="manual"), task("B")], {"B.builder": [
        {"status": "needs_human", "card": card}, {"status": "needs_human", "card": {"question": "again?"}}]})
    c.run("run", "--workers", "1")
    assert c.st() == {"A": "todo", "B": "needs_human"}, c.st()
    dc = c.state()["B"]["decision_card"]
    assert dc.get("for") is None and "gabriel_question" not in dc, ("a builder escalated its own card", dc)
    needs = c.text("NEEDS_GABRIEL.md")
    assert "## B — with the coordinator" in needs and "needs you" not in needs, needs[:400]
    rc, out = c.run("escalate", "B")
    assert rc == 2 and c.state()["B"]["decision_card"].get("for") is None, ("escalate without a question", rc, out)
    rc, out = c.run("escalate", "A", "--note", "not parked")
    assert rc == 0 and "dropped" in out and "for" not in str(c.state()["A"].get("decision_card") or {}), out
    rc, out = c.run("escalate", "B", "--note", "Bore 6 or 8 mm for the pin?")
    dc = c.state()["B"]["decision_card"]
    assert rc == 0 and dc.get("for") == "gabriel" and dc.get("gabriel_question") == "Bore 6 or 8 mm for the pin?", (out, dc)
    assert dc.get("question") == "which bore?" and dc.get("escalated_at"), dc
    needs = c.text("NEEDS_GABRIEL.md")
    assert "## B — needs you (escalated by the coordinator)" in needs and "with the coordinator (not" not in needs, needs[:400]
    c.run("unblock", "B", "--note", "6 mm")                 # the answer clears the card; a new park is not escalated
    c.run("run", "--workers", "1")
    dc = c.state()["B"]["decision_card"]
    assert c.st()["B"] == "needs_human" and dc.get("question") == "again?" and dc.get("for") is None, c.state()["B"]
    assert len(c.calls("B", "builder")) == 2 and not c.calls("A"), c.calls()


@test
def T94_targeted_runs_share_the_prewarmed_build_cache_when_asked():
    r2, d = fast_unit("t94")
    wt = os.path.join(d, "w1")
    os.makedirs(os.path.join(wt, "tests"))
    seen = os.path.join(d, "seen.txt")
    open(os.path.join(wt, "tests", "test_env.py"), "w", newline="\n").write(
        "import os\ndef test_env():\n    open(%r, 'a').write(os.environ.get('PX2_TWIN_CACHE_DIR', '-') + '\\n')\n" % seen)
    s = dict(r2.DEFAULTS, python=PY, omp_threads=1, suite_shards=1, suite_persist_builds=True, suite_fresh_builds=True,
             suite_prewarm_builds=["b1"])
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        res = [r2.run_targeted(x, wt, "tests/test_env.py", 120)[0] for x in (
            dict(s, targeted_shared_builds=True), s, dict(s, targeted_shared_builds=True, merge_prewarm=False))]
    bdir = os.path.join(r2.STATE, "twin_build_cache")
    got = open(seen).read().split()
    assert res == ["pass"] * 3 and len(got) == 3, (res, got)
    assert os.path.normcase(got[0]) == os.path.normcase(bdir) and os.path.isdir(bdir), (got, bdir)
    assert got[1:] == ["-", "-"], ("shared without the setting, or without the pre-warm", got)


@test
def T95_the_leftover_sweep_never_takes_a_process_through_a_reused_pid():
    # 12-18 03:42: w3's sweep killed the coordinator's watch (sh, grep, sed, run_watch.py), an orphan whose dead
    # parent's pid had been held by a process of w3's tree. Pure checks with made-up pids and creation times.
    r2, d = fast_unit("t95")
    wt = os.path.join(d, "wt")
    # live processes {pid: ppid}; root 100 (born 10) has exited; 200 (born 11, last seen alive at 20) is gone
    pmap = {300: 100, 301: 300, 302: 300, 500: 200, 501: 200, 502: 200, 503: 502, 600: 999, 400: 1, 700: 400,
            800: 100, 801: 100}
    cts = {300: 12, 301: 30, 302: 5, 500: 15, 501: 40, 502: 40, 503: 41, 600: 50, 400: 55, 700: 60, 800: 70, 801: 9}
    seen, last = {200: 11.0, 300: 12.0, 400: 13.0}, {200: 20.0, 300: 20.0, 400: 14.0}
    tree = r2.leftover_pids(100, 10.0, seen, last, pmap, lambda p: float(cts.get(p, 0)), lambda p: p == 501)
    # 302: older than its live parent; 502/503: born after the dead 200 was last seen, outside the session's folder
    # (the old sweep took them: younger than 200's first holder); 600: unknown dead parent; 400/700: 400 is another
    # process now; 801: older than the root
    assert tree == {300, 301, 500, 501, 800}, sorted(tree)
    # what is spared: the coordinator's toolkit and all below it, SolidWorks, an unreadable command line, run2 itself
    tree = {10, 11, 12, 20, 30, 40, 41, 50}
    pm = {10: 1, 11: 10, 12: 11, 20: 1, 30: 1, 40: 1, 41: 40, 50: 1, 60: 41}
    cmds = {10: "sh c:/px2work/main/run2/coord/watch_once.sh x 55", 11: "sh", 12: "grep -a x", 20: "sldworks",
            30: None, 40: "bash", 41: "python -i run2.py run", 50: "sleep 30"}
    keep = r2.sweep_spared(tree, pm, lambda p: "sldworks.exe" if p == 20 else "x.exe", lambda p: cmds.get(p, ""), 60)
    assert keep == {10, 11, 12, 20, 30, 40, 41}, sorted(keep)
    # tree_seen checks every parent link, not only against the root as psutil's children(recursive=True) does
    import types
    links = {100: 1, 101: 100, 102: 101, 103: 100, 104: 101, 105: 104}
    born = {100: 10.0, 101: 11.0, 102: 12.0, 103: 5.0, 104: 10.5, 105: 20.0}
    fake = types.ModuleType("psutil")
    fake._ppid_map = lambda: dict(links)
    fake.Process = lambda pid: types.SimpleNamespace(create_time=lambda: born[pid])
    real = sys.modules.get("psutil")
    sys.modules["psutil"] = fake
    try:
        got, when = {}, {}
        r2.tree_seen(100, got, when)
    finally:
        if real is not None:
            sys.modules["psutil"] = real
        else:
            sys.modules.pop("psutil", None)
    assert got == {101: 11.0, 102: 12.0} and set(when) == {101, 102}, (got, when)



@test
def T96_a_session_watched_for_stalls_keeps_its_stall_clock_and_its_tree():
    """12-20 02:16: run_proc's tree-sweep dict `last` (T95) shadowed the stall clock `last`; every agent session with
    stall_s and a progress probe died about 3 s in with TypeError("'float' object does not support item assignment"),
    its claude left running unwatched. Both must work together: the clock stalls a silent tree, the sweep still
    finds a grandchild once the root has exited."""
    r2, d = fast_unit("t96")
    pidf = os.path.join(d, "grandchild.pid")
    root = ("import os, subprocess, sys, time\n"
            "p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(300)'])\n"
            "open(sys.argv[1] + '.tmp', 'w').write(str(p.pid))\nos.replace(sys.argv[1] + '.tmp', sys.argv[1])\n"
            "time.sleep(6)\n")
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc, _, _, flag = r2.run_proc([PY, "-c", root, pidf], d, 120, progress=time.time, stall_s=60)
    g = int(open(pidf).read())
    assert flag == "ok" and rc == 0 and not alive(g), (flag, rc, alive(g), buf.getvalue())
    t0 = time.time()
    with contextlib.redirect_stdout(buf):
        rc, _, _, flag = r2.run_proc([PY, "-c", "import time; time.sleep(60)"], d, 120, progress=lambda: 0.0, stall_s=2)
    assert flag == "stalled" and time.time() - t0 < 30, (flag, rc, time.time() - t0, buf.getvalue())


@test
def T97_a_targeted_pass_on_the_same_main_and_tip_is_not_rerun_at_merge_and_anything_else_is():
    """Gabriel 12-20 ~12:35: TWIN-SEAR-1219's 54-min browser targeted run ran again at merge on the tree its worker
    had just passed. The decision alone, on a real repository: skip only on an unchanged tip and main."""
    r2, d = fast_unit("t97")
    m = r2.MAIN
    git(m, "init", "-q", "-b", "main", ".")
    git(m, "config", "user.name", "selftest"); git(m, "config", "user.email", "selftest@example.invalid")
    open(os.path.join(m, "tests", "test_a.py"), "w", newline="\n").write("def test_a():\n    assert True\n")
    git(m, "add", "-A"); git(m, "commit", "-qm", "init")
    wt = os.path.join(d, "w1")
    git(m, "worktree", "add", "-q", "-b", "run2/A", wt, "main")
    put = lambda where, rel: (open(os.path.join(where, rel), "w", newline="\n").write(rel + "\n"),
                              git(where, "add", "-A"), git(where, "commit", "-qm", rel))
    put(wt, "a.txt")
    cad = os.path.join(d, "cad")                       # Gabriel's CAD folder (outside git)
    os.makedirs(os.path.join(cad, "Components"))
    open(os.path.join(cad, "Components", "Cam.SLDPRT"), "w").write("v1")
    s = dict(r2.DEFAULTS, merge_skip_same_base_targeted=True, cad_dir=cad)
    rec = r2.targeted_pass_record(wt, "tests/test_a.py tests/test_cad.py", r2.cad_fingerprint(s))
    main0 = git(m, "rev-parse", "main")
    assert rec["tip"] == git(wt, "rev-parse", "HEAD") and rec["base"] == main0 and rec["wt"] == "w1", rec
    ts = {"branch": "run2/A", "targeted_pass": rec}
    line = r2.same_base_targeted(s, ts, "tests/test_a.py", main0)
    assert line == f"targeted tests in merge: skipped, passed in w1 on main {main0[:8]} (unchanged)", line
    def no(why, *a):
        got = r2.same_base_targeted(*a)
        assert got == "", (why, got)
    no("setting off", dict(s, merge_skip_same_base_targeted=False), ts, "tests/test_a.py", main0)
    no("failed run (no record)", s, {"branch": "run2/A", "targeted_pass": {}}, "tests/test_a.py", main0)
    no("never recorded", s, {"branch": "run2/A"}, "tests/test_a.py", main0)
    no("a test the run did not have", s, ts, "tests/test_a.py tests/test_b.py", main0)
    no("another task under it in the train", s, ts, "tests/test_a.py", rec["tip"])
    no("a record without a CAD fingerprint", s, {"branch": "run2/A", "targeted_pass": {k: v for k, v in rec.items()
                                                                                      if k != "cad"}}, "tests/test_a.py", main0)
    open(os.path.join(cad, "Components", "Cam.SLDPRT"), "w").write("v2 saved")   # a CAD task saved the part, main unmoved
    no("CAD changed since the pass", s, ts, "tests/test_a.py", main0)
    open(os.path.join(cad, "Components", "~$Cam.SLDPRT"), "w").write("lock")     # lock files are not the CAD
    rec = dict(rec, cad=r2.cad_fingerprint(s))
    ts = {"branch": "run2/A", "targeted_pass": rec}
    assert r2.same_base_targeted(s, ts, "tests/test_a.py", main0), "a pass on the saved CAD counts"
    open(os.path.join(cad, "Components", "~$Cam.SLDPRT"), "w").write("lock2")
    assert r2.same_base_targeted(s, ts, "tests/test_a.py", main0), "a lock file does not count as a CAD change"
    open(os.path.join(wt, "loose.txt"), "w").write("x")
    assert r2.targeted_pass_record(wt, "tests/test_a.py") == {}, "uncommitted files: not the branch, no record"
    os.remove(os.path.join(wt, "loose.txt"))
    put(wt, "b.txt")                                    # the branch moved after the run (an auditor's commit)
    no("branch moved", s, ts, "tests/test_a.py", main0)
    rec2 = r2.targeted_pass_record(wt, "tests/test_a.py", r2.cad_fingerprint(s))
    ts2 = {"branch": "run2/A", "targeted_pass": rec2}
    assert r2.same_base_targeted(s, ts2, "tests/test_a.py", main0), "a new pass on the new tip counts again"
    put(m, "m.txt")                                     # main moved: the merge makes a tree nobody tested
    main1 = git(m, "rev-parse", "main")
    no("main moved", s, ts2, "tests/test_a.py", main1)
    git(wt, "merge", "-q", "main")                      # the builder merged main, then passed again: skip
    rec3 = r2.targeted_pass_record(wt, "tests/test_a.py", r2.cad_fingerprint(s))
    assert rec3["base"] == main1 and r2.same_base_targeted(s, {"branch": "run2/A", "targeted_pass": rec3},
                                                           "tests/test_a.py", main1), rec3


@test
def T98_a_merge_skips_the_targeted_rerun_only_when_nothing_moved_since_the_builders_pass():
    import threading
    results = {}
    # t98aud: an auditor's commit is set aside (reset to the audited tip), so the branch did not move: still a skip.
    # A branch that moves for real gets a new builder pass and record (T97 covers a stale one).
    for name in ("t98skip", "t98aud", "t98main", "t98off"):
        gate = os.path.join(BASE, name, "go_audit")
        aud = {"t98aud": [{"write": ["aud.txt"], "commit": True}, {}], "t98main": [{"until": gate}]}.get(name, [{}])
        c = Ctx(name, [task("A", 2, tests="tests/test_rec_a.py")], {"A.builder": [W("a.txt")], "A.auditor": aud},
                merge_skip_same_base_targeted=(name != "t98off"))
        recorder(c, "tests/test_rec_a.py")
        git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "a recorder")
        box: dict = {}
        th = threading.Thread(target=lambda: box.update(r=c.run("run", "--workers", "1", "--skip-preflight", timeout=400)))
        th.start()
        if name == "t98main":
            assert wait_for(lambda: c.calls("A", "auditor"), 200), "no audit"
            open(os.path.join(c.main, "moved.txt"), "w", newline="\n").write("x\n")
            git(c.main, "add", "moved.txt"); git(c.main, "commit", "-qm", "main moves after the builder's pass")
            open(gate, "w").write("go")
        th.join(450)
        rc, out = box.get("r", (999, "no result"))
        assert c.st() == {"A": "done"}, (name, c.st(), out[-1500:])
        ran = test_runs(c).count("tests/test_rec_a.py")      # the full suite runs it once in the merge worktree
        skipped = "targeted tests in merge: skipped, passed in" in out
        results[name] = (skipped, ran)
        rec = c.state()["A"].get("targeted_pass") or {}
        assert rec.get("tests") == "tests/test_rec_a.py" and rec.get("base"), (name, rec)
    assert results == {"t98skip": (True, 1), "t98aud": (True, 1), "t98main": (False, 2), "t98off": (False, 2)}, results


# ---------------------------------------------------------------- P-C (audit 12-21): sessions, hooks, audit tiers, guards
def hook_run(script: str, ev: dict, env: dict, *args: str) -> dict:
    p = sh([PY, "-I", os.path.join(KIT, "hooks", script), *args], BASE, input=json.dumps(ev), env=dict(os.environ, **env))
    assert p.returncode == 0, (script, p.returncode, p.stderr[-400:])
    return json.loads(p.stdout) if p.stdout.strip() else {}


@test
def C1201_gabriels_dashboard_messages_reach_the_session_once():
    d = os.path.join(BASE, "c1201")
    box = os.path.join(d, "agent_msgs", "s1")
    os.makedirs(box, exist_ok=True)
    env = {"PX2_HOOK_DIR": os.path.join(d, "hooks"), "PX2_HOOK_ROLE": "builder", "PX2_TEST_BUDGET_S": "60"}
    ev = {"session_id": "s1", "tool_use_id": "u1", "tool_name": "Bash", "hook_event_name": "PostToolUse", "tool_input": {"command": "ls"}}

    def put(name, text):
        with open(os.path.join(box, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump({"task": "A", "t": "2026-12-27T10:31:00+01:00", "text": text}, f, ensure_ascii=False)
    assert hook_run("pytest_budget.py", ev, env, "post") == {} == hook_run("pytest_budget.py", ev, env, "stop"), "nothing waits"
    put("1", "Garde le congé à 2 mm")
    put("2", "and tell me why")
    assert hook_run("pytest_budget.py", ev, env, "pre") == {}, "only after a command"
    assert hook_run("pytest_budget.py", dict(ev, agent_id="sub"), env, "post") == {}, "a subagent took the worker's message"
    assert hook_run("pytest_budget.py", dict(ev, session_id="s2"), env, "post") == {}, "another session got it"
    out = hook_run("pytest_budget.py", ev, env, "post")["hookSpecificOutput"]
    assert out["hookEventName"] == "PostToolUse" and out["additionalContext"].startswith("MESSAGE FROM GABRIEL"), out
    assert "[10:31] Garde le congé à 2 mm\n[10:31] and tell me why" in out["additionalContext"], out
    assert sorted(os.listdir(box)) == ["1.seen.json", "2.seen.json"]
    assert hook_run("pytest_budget.py", ev, env, "post") == {} == hook_run("pytest_budget.py", ev, env, "stop"), "said twice"
    put("3", "one more thing")
    out = hook_run("pytest_budget.py", dict(ev, hook_event_name="Stop"), dict(env, PX2_HOOK_ROLE="auditor"), "stop")
    assert out["decision"] == "block" and "one more thing" in out["reason"] and "verdict stays yours" in out["reason"], out
    with open(os.path.join(box, "4.json"), "w") as f:
        f.write("{broken")
    assert hook_run("pytest_budget.py", ev, env, "post") == {}, "a broken file must not stop the agent"


@test
def C01_worker_hooks_refuse_past_the_test_budget_the_full_targeted_list_and_protected_edits():
    d = os.path.join(BASE, "c01")
    os.makedirs(d, exist_ok=True)
    env = {"PX2_HOOK_DIR": os.path.join(d, "hooks"), "PX2_HOOK_ROLE": "builder", "PX2_TEST_BUDGET_S": "60",
           "PX2_TARGETED": "tests/test_a.py tests/test_b.py"}
    ev = {"session_id": "s1", "tool_use_id": "u1", "tool_name": "Bash", "tool_input": {"command": "python -m pytest tests/test_a.py::test_x -q"}}
    assert hook_run("pytest_budget.py", ev, env, "pre") == {}, "a single test under budget was refused"
    hook_run("pytest_budget.py", dict(ev, duration_ms=61000), env, "post")
    tally = json.load(open(os.path.join(d, "hooks", "s1.json")))
    assert tally["test_s"] == 61.0 and tally["runs"] == 1, tally
    out = hook_run("pytest_budget.py", dict(ev, tool_use_id="u2"), env, "pre")
    assert out["hookSpecificOutput"]["permissionDecision"] == "deny" and "single tests" in out["hookSpecificOutput"]["permissionDecisionReason"], out
    assert hook_run("pytest_budget.py", dict(ev, tool_input={"command": "git status"}), env, "pre") == {}, "a non-pytest command was refused"
    full = dict(ev, session_id="s2", tool_input={"command": r"python -m pytest tests\test_a.py tests/test_b.py -q"})
    out = hook_run("pytest_budget.py", full, env, "pre")
    assert "whole targeted list" in out["hookSpecificOutput"]["permissionDecisionReason"], out
    assert hook_run("pytest_budget.py", full, dict(env, PX2_HOOK_ROLE="auditor"), "pre") == {}, "an auditor was refused the list"
    late = dict(env, PX2_SESSION_END=str(time.time() + 300), PX2_LONG_TEST_S="900")
    out = hook_run("pytest_budget.py", dict(ev, session_id="s3"), late, "pre")
    assert "session ceiling" in out["hookSpecificOutput"]["permissionDecisionReason"], out
    assert hook_run("pytest_budget.py", dict(ev, session_id="s3"), dict(late, PX2_SESSION_END=str(time.time() + 3600)), "pre") == {}
    wt = os.path.join(d, "wt")
    penv = {"PX2_WT": wt, "PX2_PROTECT": json.dumps([["run2/", "read-only rule"], ["**/frozen_*", "frozen rule"]])}
    edit = lambda rel: {"tool_name": "Edit", "tool_input": {"file_path": os.path.join(wt, *rel.split("/"))}}
    out = hook_run("protect_paths.py", edit("run2/run2.py"), penv)
    assert "read-only rule" in out["hookSpecificOutput"]["permissionDecisionReason"], out
    out = hook_run("protect_paths.py", edit("data/presets/frozen_cad_nut_z16.json"), penv)
    assert "frozen rule" in out["hookSpecificOutput"]["permissionDecisionReason"], out
    assert hook_run("protect_paths.py", edit("px2_twin/web/app.js"), penv) == {}, "an ordinary edit was refused"
    assert hook_run("protect_paths.py", {"tool_input": {"file_path": os.path.join(d, "elsewhere", "run2", "x.py")}}, penv) == {}


@test
def C02_guards_audit_tiers_and_the_reaudit_skip_read_the_branch():
    r2, d = fast_unit("c02")
    m = r2.MAIN
    git(m, "init", "-q", "-b", "main", ".")
    git(m, "config", "user.name", "selftest")
    git(m, "config", "user.email", "selftest@example.invalid")
    w = lambda rel, text: (os.makedirs(os.path.dirname(os.path.join(m, rel)) or m, exist_ok=True),
                           open(os.path.join(m, *rel.split("/")), "w", newline="\n").write(text))
    w("tests/test_x.py", "import pytest\ndef test_a():\n    assert abs(1.0 - 1.01) < 0.05\n")
    w("px2_twin/web/app.js", "a\n")
    w("sim.py", "x = 1\n")
    git(m, "add", "-A"); git(m, "commit", "-qm", "init")
    git(m, "checkout", "-q", "-b", "run2/A")
    w("tests/test_x.py", "import pytest\n@pytest.mark.skip\ndef test_a():\n    assert abs(1.0 - 1.01) < 0.5\n")
    git(m, "commit", "-qam", "weaken")
    flags = r2.test_weakening_flags("run2/A")
    assert any("skip" in f for f in flags) and any("tolerance" in f for f in flags), flags
    s = dict(r2.DEFAULTS, audit_tiers=True)
    ts = {"branch": "run2/A", "facts": {"established": [], "superseded": []}, "guard_flags": flags}
    assert r2.audit_tier(s, {"id": "A", "tier": 2}, ts)[0] == "full", "a weakened test went to the auto tier"
    git(m, "checkout", "-q", "main"); git(m, "checkout", "-q", "-b", "run2/B")
    w("px2_twin/web/app.js", "b\n"); w("docs/B.md", "Moved the button left.\n")
    git(m, "add", "-A"); git(m, "commit", "-qm", "ui")
    tsb = dict(ts, branch="run2/B", guard_flags=[])
    tier, why = r2.audit_tier(s, {"id": "B", "tier": 2}, tsb)
    assert tier == "auto", why
    assert r2.audit_tier(dict(s, audit_tiers=False), {"id": "B", "tier": 2}, tsb)[0] == "full"
    assert r2.audit_tier(s, {"id": "B", "tier": 3}, tsb)[0] == "full"
    w("docs/B.md", "The cam root now reads 212 MPa.\n"); git(m, "commit", "-qam", "number")
    assert r2.audit_tier(s, {"id": "B", "tier": 2}, tsb)[0] == "full", "a recorded number went to the auto tier"
    passed = git(m, "rev-parse", "HEAD")
    tsb.update(audit_pass_tip=passed, audit_pass_facts=tsb["facts"], rework_notes="")
    git(m, "checkout", "-q", "main"); w("other.txt", "main moves on\n"); git(m, "add", "-A"); git(m, "commit", "-qm", "main")
    git(m, "checkout", "-q", "run2/B"); git(m, "merge", "-q", "--no-edit", "main")
    assert "only merges of main" in r2.reaudit_skip_reason(s, tsb, git(m, "rev-parse", "HEAD"))
    w("tests/test_x.py", "def test_a():\n    assert True\n"); git(m, "commit", "-qam", "test only")
    assert "test/tool" in r2.reaudit_skip_reason(s, tsb, git(m, "rev-parse", "HEAD"))
    w("sim.py", "x = 2\n"); git(m, "commit", "-qam", "engineering change")
    assert r2.reaudit_skip_reason(s, tsb, git(m, "rev-parse", "HEAD")) == "", "an engineering change skipped its re-audit"
    assert r2.reaudit_skip_reason(s, dict(tsb, rework_notes="Reopened by Gabriel: redo"), passed) == ""
    assert r2.protected_touched(dict(s, protected_paths=["run2/"]), "run2/A") == []
    git(m, "checkout", "-q", "run2/A"); w("data/presets/frozen_x.json", "{}\n"); git(m, "add", "-A"); git(m, "commit", "-qm", "f")
    assert r2.protected_touched(dict(s, protected_paths=["run2/"]), "run2/A") == ["data/presets/frozen_x.json"]


@test
def C03_audit_notes_go_to_follow_ups_by_severity_and_an_answer_applies_as_the_unblock_note():
    r2, d = fast_unit("c03")
    r2.INBOX, r2.QUESTIONS = os.path.join(r2.STATE, "inbox"), os.path.join(r2.STATE, "questions")
    os.makedirs(r2.INBOX, exist_ok=True)
    fu, info = r2.split_notes(["plain note", {"text": "real defect", "severity": "follow_up"},
                                {"text": "wording", "severity": "info"}, ""])
    assert fu == ["plain note", "real defect"] and info == ["wording"], (fu, info)
    r2.follow_up("A", "real defect", "audit round 1 note")
    assert "`A`" in open(os.path.join(r2.STATE, "FOLLOW_UPS.md")).read()
    pic = os.path.join(d, "p.png")
    open(pic, "wb").write(b"\x89PNG")
    json.dump({"tasks": {"A": {"status": "needs_human", "decision_card": {"question": "q", "for": "gabriel"}}}},
              open(os.path.join(r2.STATE, "state.json"), "w"))
    assert r2.write_question("A", "Bore 6 or 8?", ["6 mm (Recommended)"], "")[0] == "", "one option was accepted"
    path, why = r2.write_question("A", "Bore 6 or 8?", ["6 mm (Recommended)", "8 mm"], pic)
    q = json.load(open(path))
    assert q["recommended"] == 0 and os.path.isfile(q["picture"]) and "for" not in q["card"] and q["status"] == "open", q
    json.dump({"id": "A", "option": 0, "text": "", "answered_at": "now"}, open(q["answer_file"], "w"))
    assert "applied" in r2.apply_answer("A")
    order = [json.load(open(os.path.join(r2.INBOX, n))) for n in os.listdir(r2.INBOX) if n.endswith(".json")]
    assert order and order[0]["cmd"] == "unblock" and order[0]["note"] == "6 mm (Recommended)", order
    assert "not open" in r2.apply_answer("A"), "an answer was applied twice"
    r2.write_question("A", "Again?", ["yes (Recommended)", "no"], "")
    assert not os.path.exists(q["answer_file"]) and os.listdir(os.path.join(r2.QUESTIONS, "archive")), "the old answer was not archived"
    json.dump({"id": "A", "option": 1, "text": "no, steel"}, open(q["answer_file"], "w"))
    assert "coordinator" in r2.apply_answer("A") and len(os.listdir(r2.INBOX)) == 1, os.listdir(r2.INBOX)


@test
def C04_a_rework_resumes_the_builders_own_session_and_falls_back_to_a_fresh_one():
    plan = {"A.builder": [W("a1.txt"), W("a2.txt")], "A.auditor": [{"verdict": "REWORK"}, {}],
            "B.builder": [W("b1.txt"), W("b2.txt")], "B.auditor": [{"verdict": "REWORK"}, {}]}
    c = Ctx("c04", [task("A", 3)], {k: v for k, v in plan.items() if k.startswith("A")})
    home = os.path.join(c.root, "home")
    base_env = c.env
    c.env = lambda: dict(base_env(), USERPROFILE=home, HOME=home, FAKE_TRANSCRIPT="1")
    c.run("run", "--workers", "1", "--skip-preflight")
    assert c.st() == {"A": "done"}, c.st()
    b = c.calls("A", "builder")
    assert len(b) == 2 and not b[0]["resume"] and b[1]["resume"] and b[1]["sid"] == b[0]["sid"] and b[1]["rework_resume"], b
    assert b[1]["passed_note"], "the resume did not list the tests already passed on this commit"
    assert all(x["settings"] and x["cache_ttl"] == "1h" and x["hook_role"] == "builder" for x in b), b
    assert all(x["hook_role"] == "auditor" for x in c.calls("A", "auditor"))
    m = [json.loads(l) for l in open(os.path.join(c.root, "run2_state", "metrics.jsonl"))]
    assert [x["purpose"] for x in m if x["role"].startswith("builder")] == ["build", "rework"], m
    assert m[0]["turns"] == 1 and m[0]["tool_calls"] == 1 and m[0]["tok_cache_r"] == 1000, m[0]
    c2 = Ctx("c04b", [task("B", 3)], {k: v for k, v in plan.items() if k.startswith("B")})
    c2.run("run", "--workers", "1", "--skip-preflight")         # no transcript: the rework starts fresh
    b2 = c2.calls("B", "builder")
    assert c2.st() == {"B": "done"} and len(b2) == 2 and not any(x["resume"] for x in b2), b2



@test
def T109_a_rework_goes_back_to_the_worktree_of_its_session():
    # Pilot 12-21: with two slots the freed one goes to the end of the free list, the rework went to the other slot
    # and its session could not be resumed (2 reworks of 2). Now the task's own worktree is taken when it is free.
    plan = {"A.builder": [W("a1.txt"), W("a2.txt")], "A.auditor": [{"verdict": "REWORK"}, {}]}
    c = Ctx("c04c", [task("A", 3)], plan)
    home = os.path.join(c.root, "home")
    base_env = c.env
    c.env = lambda: dict(base_env(), USERPROFILE=home, HOME=home, FAKE_TRANSCRIPT="1")
    c.run("run", "--workers", "2", "--skip-preflight")
    assert c.st() == {"A": "done"}, c.st()
    b = c.calls("A", "builder")
    assert len(b) == 2 and b[1]["resume"] and b[1]["sid"] == b[0]["sid"], ("the rework did not resume its session", b)
    r2, _ = fast_unit("c04c_u")
    ts = {"status": "rework", "resume_wt": os.path.join("x", "w2")}
    assert r2.pick_worktree([os.path.join("x", "w1"), os.path.join("x", "w2")], ts) == os.path.join("x", "w2")
    assert r2.pick_worktree([os.path.join("x", "w1"), os.path.join("x", "w3")], ts) == os.path.join("x", "w1"), "it waited"
    assert r2.pick_worktree([os.path.join("x", "w1"), os.path.join("x", "w2")], dict(ts, status="todo")) == os.path.join("x", "w1")


@test
def C05_lock_lines_come_from_the_spec_and_metrics_count_the_whole_session():
    r2, d = fast_unit("c05")
    wt = os.path.join(d, "wt")
    os.makedirs(os.path.join(wt, "run2", "lock"))
    os.makedirs(os.path.join(wt, "run2", "specs"))
    open(os.path.join(wt, "run2", "lock", "3_trigger.md"), "w").write("- 12-04 NutV2 frozen as ordered.\n- 12-19 sear edge 0.4 mm.\n")
    open(os.path.join(wt, "run2", "specs", "A.md"), "w").write(
        "# A\n\n## Lock lines\n- `run2/lock/3_trigger.md` `NutV2`\n\n## Files\n- x\n")
    t = {"id": "A", "spec": "run2/specs/A.md; px2_twin/x.py"}
    got = r2.lock_lines(t, wt)
    assert "NutV2 frozen" in got and "sear edge" not in got, got
    assert r2.lock_lines({"id": "B", "spec": "None."}, wt) == r2.LOCK_DEFAULT
    assert r2.test_budget_min({"test_budget_min": 20}, {"test_budget_min": 45}) == 45
    assert r2.test_budget_min({"test_budget_min": 20}, {}) == 20
    meta = {"num_turns": 3, "usage": {"cache_read_input_tokens": 5}, "total_cost_usd": 1.5,
            "modelUsage": {"opus": {"inputTokens": 10, "outputTokens": 20, "cacheReadInputTokens": 3000, "cacheCreationInputTokens": 400},
                           "haiku": {"inputTokens": 1, "outputTokens": 2, "cacheReadInputTokens": 100, "cacheCreationInputTokens": 0}}}
    row = r2.metrics_row(meta, "builder", "A", "m", "nosuchsession", "", time.time(), 0, "ok", 0, 0.0, "build")
    assert row["tok_cache_r"] == 3100 and row["tok_cache_w"] == 400 and row["tok_out"] == 22 and row["turns_cli"] == 3, row
    tp = os.path.join(d, "t.jsonl")
    with open(tp, "w") as f:
        for i, mid in enumerate(["a", "a", "b"]):
            f.write(json.dumps({"type": "assistant", "message": {"id": mid, "content": [{"type": "tool_use", "id": f"u{i}"}],
                                                                 "usage": {"output_tokens": 7, "cache_read_input_tokens": 100}}}) + "\n")
    st = r2.transcript_stats(tp)
    assert st["turns"] == 2 and st["tool_calls"] == 3 and st["out"] == 14 and st["cache_r"] == 200, st


@test
def C06_an_auditor_text_fix_passes_and_is_merged_and_counted():
    c = Ctx("c06", [task("A", 3)], {"A.builder": [W("a.txt", "docs/A.md")], "A.auditor": [{"append": ["docs/A.md"], "commit": True}]})
    c.run("run", "--workers", "1", "--skip-preflight")
    assert c.st() == {"A": "done"} and len(c.calls("A", "auditor")) == 1 and len(c.calls("A", "builder")) == 1, c.st()
    assert "fix" in git(c.main, "show", "main:docs/A.md"), "the auditor's minor fix was not merged"
    m = [json.loads(l) for l in open(os.path.join(c.root, "run2_state", "metrics.jsonl"))]
    assert [x for x in m if x["role"] == "audit_text_fix"], m
    assert not git(c.main, "for-each-ref", "refs/run2-kept")


# ---------------------------------------------------------------- scheduling (audit 12-21, package P-A)
@test
def T99_critical_tasks_merge_first_and_alone_and_priority_orders_dispatch():
    # a01 F1: SEAR-7075C rode 4 trains with heavy tasks for 7.6 h while the chain waited on it
    r2, d = fast_unit("t99")
    T, ids = (lambda k, **x: dict({"id": k}, **x)), (lambda tr: [t["id"] for t in tr])
    w = [T("A"), T("B"), T("CRIT"), T("C")]
    no_doc = lambda t: False
    r2.RANK.clear()
    assert ids(r2.pick_train(w, [], 4, no_doc)) == ["A", "B", "CRIT", "C"], "no rank: oldest first, as before"
    r2.RANK.update({"CRIT": (0.0, 3), "B": (0.0, 1)})
    assert ids(r2.pick_train(w, [], 4, no_doc)) == ["CRIT"], "the task with most dependents goes first, alone"
    r2.RANK.update({"A": (5.0, 0)})
    assert ids(r2.pick_train(w, ["C"], 4, no_doc)) == ["A"], "priority (critical-path hours) beats dependents and put-off tasks"
    r2.RANK.clear()
    assert ids(r2.pick_train(w, ["C"], 4, no_doc)) == ["C", "A", "B", "CRIT"]
    # set_rank from a queue index: priority and downstream count
    q = r2.index_queue([dict(T("R", priority=2.5), deps=[]), dict(T("S"), deps=["R"]), dict(T("L"), deps=[])])
    r2.set_rank(q)
    assert r2.RANK == {"R": (2.5, 1), "S": (0.0, 0), "L": (0.0, 0)}, r2.RANK
    # est_h gives the critical-path hours when no priority is set: the longest chain through the task
    q = r2.index_queue([dict(T("A", est_h=1), deps=[]), dict(T("B", est_h=2), deps=["A"]), dict(T("C", est_h=0.5), deps=["A"]),
                        dict(T("D", est_h=3), deps=["B"]), dict(T("E", est_h=4), deps=[]), dict(T("P", priority=9, est_h=1), deps=[])])
    assert q["crit"] == {"A": 6.0, "B": 5.0, "C": 0.5, "D": 3.0, "E": 4.0, "P": 9.0}, q["crit"]
    r2.set_rank(q)
    assert r2.RANK["A"] == (6.0, 3) and r2.RANK["P"] == (9.0, 0), r2.RANK
    # dispatch order: priority first, then stage, dependents, file order
    key = lambda t, stt, dn, i: r2.ready_key(t, stt, dn, i)
    order = sorted([(T("NEW"), "todo", 0, 0), (T("AUD"), "needs_audit", 0, 1), (T("HOT", priority=4), "todo", 0, 2),
                    (T("FAN"), "todo", 5, 3)], key=lambda x: key(*x))
    assert [x[0]["id"] for x in order] == ["HOT", "AUD", "FAN", "NEW"], order
    # the queue fields: accepted, normalised, refused with a message
    base = {"tier": 2, "mode": "auto", "deps": [], "tests": "", "title": "t", "acceptance": []}
    ok = [dict(base, id="A", priority=3, needs_sw="read", mem_class="heavy", test_budget_min=30, dep_reason={}),
          dict(base, id="B", needs_sw="edit"), dict(base, id="C", needs_sw="none"), dict(base, id="D", needs_sw=True)]
    _s, tasks, errs = r2.validate_queue({"settings": {}, "tasks": ok})
    assert not errs and [t["needs_sw"] for t in tasks] == ["read", True, False, True], (errs, tasks)
    _s, tasks, errs = r2.validate_queue({"settings": {}, "tasks": [dict(base, id="M", mem_class="h", est_h=1.5,
                                                                        tests_new=["tests/test_new.py"])]})
    assert not errs and tasks[0]["mem_class"] == "heavy", (errs, tasks)
    # test paths that are not in the repository (TRIG-INSERT 12-21), unless the task says it creates them
    os.makedirs(os.path.join(d, "repo", "tests"), exist_ok=True)
    open(os.path.join(d, "repo", "tests", "test_a.py"), "w").write("")
    t = dict(base, id="X", tests="tests/test_a.py::test_x tests/test_gone.py::test_y tests/test_new.py "
                                  "--deselect=tests/test_zz.py::t tests tests/test_gone.py")
    assert r2.missing_tests(t, os.path.join(d, "repo")) == ["tests/test_gone.py", "tests/test_new.py"]
    assert r2.missing_tests(dict(t, tests_new=["tests/test_new.py"]), os.path.join(d, "repo")) == ["tests/test_gone.py"]
    for bad, word in ((dict(base, id="X", priority="high"), "priority"), (dict(base, id="X", priority=-1), "priority"),
                      (dict(base, id="X", needs_sw="maybe"), "needs_sw"), (dict(base, id="X", mem_class="huge"), "mem_class"),
                      (dict(base, id="X", test_budget_min=0), "test_budget_min"), (dict(base, id="X", dep_reason=["A"]), "dep_reason"),
                      (dict(base, id="X", est_h="2h"), "est_h"), (dict(base, id="X", tests_new="tests/x.py"), "tests_new")):
        _s, _t, errs = r2.validate_queue({"settings": {}, "tasks": [bad]})
        assert errs and word in errs[0], (bad, errs)


@test
def T100B_a_parked_cad_task_halts_solidworks_only_when_the_cad_changed():
    r2, _ = fast_unit("t100b")
    tasks = [{"id": "A", "needs_sw": True}, {"id": "B", "needs_sw": True}, {"id": "R", "needs_sw": "read"}]
    calls = []
    fp = lambda: calls.append(1) or "now"
    st = lambda a, b="todo", **x: {"A": dict(status=a, **x), "B": {"status": b}, "R": {"status": "needs_human"}}
    assert r2.sw_halters(tasks, st("todo"), fp) == [] and not calls, "nothing parked that edits: no walk through the CAD"
    assert r2.sw_halters(tasks, st("needs_human"), fp) == ["A"] and not calls, "no record of the CAD before: halts"
    assert r2.sw_halters(tasks, st("needs_human", cad_before="old"), fp) == ["A"], "the CAD changed: halts"
    s = st("needs_human", cad_before="now")
    assert r2.sw_halters(tasks, s) == ["A"], "not looked at yet: halts"
    assert r2.sw_halters(tasks, s, fp) == [], "a question before the edit halts nobody"
    assert r2.sw_halters(tasks, s, lambda: "changed by B") == [], "still clean after a later task's own edit"
    assert r2.sw_halters(tasks, st("needs_human", "needs_human", cad_before="now"), fp) == ["B"]
    assert r2.sw_halters(tasks, st("needs_human", cad_before="now"), lambda: "") == ["A"], "no CAD folder: halts"


@test
def T100_solidworks_lanes_winder_for_read_tasks_memory_class_and_idle_causes():
    import socket
    r2, d = fast_unit("t100")
    T = lambda k, sw=False, **x: dict({"id": k, "needs_sw": sw}, **x)
    stat = {"E1": "todo", "E2": "todo", "R1": "todo", "R2": "needs_audit", "M": "merge_queue", "N": "todo"}.get
    c = [T("E1", True), T("R1", "read"), T("E2", True), T("R2", "read"), T("M", True), T("N")]
    kept, lanes, why = r2.assign_sw_lanes(c, stat, False, True, False)
    assert [t["id"] for t in kept] == ["E1", "R1", "M", "N"] and lanes == {"E1": "local", "R1": "winder"}, (kept, lanes)
    assert why == {"E2": "sw_busy", "R2": "sw_busy"}, why
    kept, lanes, why = r2.assign_sw_lanes(c, stat, True, False, False)     # this PC busy, Winder not reachable
    assert [t["id"] for t in kept] == ["M", "N"] and lanes == {}, "a read task falls back to this PC's lane, not Winder"
    kept, lanes, _ = r2.assign_sw_lanes([T("R1", "read")], stat, False, False, False)
    assert lanes == {"R1": "local"}, lanes
    # winder_lane_ok: the setting, the away file, the tunnel's address
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(4)
    away = os.path.join(d, "winder_away.json")
    s = {"winder_read_lane": True, "winder_sw_addr": f"127.0.0.1:{srv.getsockname()[1]}", "winder_away_file": away}
    try:
        assert r2.winder_lane_ok(s)
        assert not r2.winder_lane_ok(dict(s, winder_read_lane=False))
        json.dump({"from": "2000-01-01T00:00:00", "note": "away"}, open(away, "w"))
        assert not r2.winder_lane_ok(s), "marked away"
        json.dump({"from": "2999-01-01T00:00:00"}, open(away, "w"))
        assert r2.winder_lane_ok(s), "away only from 'from'"
    finally:
        srv.close()
    assert not r2.winder_lane_ok(s), "nothing listens: not reachable"
    # memory class: one heavy at a time, free commit as the gate, unreadable memory never blocks
    st = {"mem_heavy_commit_gb": 6.0}
    assert r2.mem_gate(T("H", mem_class="heavy"), False, 8.0, st) == ""
    assert "another heavy" in r2.mem_gate(T("H", mem_class="heavy"), True, 20.0, st)
    st2 = dict(st, mem_second_heavy_commit_gb=14)
    assert r2.mem_gate(T("H", mem_class="heavy"), True, 16.0, st2) == ""
    assert "another heavy" in r2.mem_gate(T("H", mem_class="heavy"), True, 12.0, st2)
    assert "another heavy" in r2.mem_gate(T("H", mem_class="heavy"), True, None, st2)
    assert "free commit 3.0 GB" in r2.mem_gate(T("H", mem_class="heavy"), False, 3.0, st)
    assert r2.mem_gate(T("H", mem_class="heavy"), False, None, st) == ""
    assert r2.mem_gate(T("B", mem_class="browser"), True, 0.5, st) == ""
    # idle causes: one per free slot, nearest to starting first; the dashboard's words
    why = {"A": "deps", "B": "deps", "C": "sw_busy", "D": "parked", "E": "dep_merge"}
    assert r2.idle_workers(["w2", "w3", "w4"], why) == [{"wt": "w2", "why": "solidworks"}, {"wt": "w3", "why": "merge"},
                                                         {"wt": "w4", "why": "dependency"}]
    assert r2.idle_workers(["w2"], {"D": "parked"}) == [{"wt": "w2", "why": "nothing-ready"}]
    assert r2.idle_workers(["w1"], why, stopping=True) == [{"wt": "w1", "why": "stopped"}]
    assert r2.idle_groups(why) == {"deps": ["A", "B"], "dep_merge": ["E"], "parked": ["D"], "sw_busy": ["C"]}


@test
def T101_every_status_change_is_logged_and_done_clears_a_hold():
    # baseline: half of each task's wall time had no name in the log; a11: HSS-FATIGUE showed "held" 12 h after it merged
    import contextlib, io
    r2, d = fast_unit("t101")
    st = r2.with_tasks({"tasks": {}}, [{"id": "A"}])
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r2.update_task(st, "A", status="doing")
        r2.update_task(st, "A", summary="no change of status")
        r2.update_task(st, "A", held=True, hold_note="land.py")
        r2.update_task(st, "A", status="done")
    lines = [l.split("] ", 1)[1] for l in out.getvalue().splitlines()]
    assert lines == ["A: todo -> doing", "A: doing -> doing (held)", "A: doing (held) -> done"], lines
    assert st["tasks"]["A"]["held"] is False and st["tasks"]["A"]["hold_note"] == "", st["tasks"]["A"]


@test
def T102_a_freed_slot_is_swept_by_working_folder_and_spares_the_toolkit():
    # a09 F2: three hung toy_bake in w4 for 14 h, their parent dead: invisible to the parent-link sweep
    r2, d = fast_unit("t102")
    slot = os.path.join(d, "wt2", "w4")
    procs = [(1, os.path.join(slot, "scratch"), "toy_bake.exe", "toy_bake --x"),
             (2, slot, "python.exe", "python -m pytest"),
             (3, os.path.join(d, "wt2", "w41"), "python.exe", "python x"),         # another slot whose name starts alike
             (4, slot, "sldworks.exe", "sldworks"),
             (5, slot, "bash.exe", "sh c:/px2work/main/run2/coord/watch_once.sh"),
             (6, slot, "python.exe", None),                                       # unreadable: not ours
             (7, slot, "python.exe", "python -m px2_twin.cli serve --port 8791"),
             (8, slot, "python.exe", "python run2.py run"),
             (9, slot, "claude.exe", "claude --resume x"),
             (10, slot, "python.exe", "python own ancestor"),
             (11, "", "x.exe", "x")]
    assert r2.slot_leftovers(procs, slot, {10}) == [1, 2], r2.slot_leftovers(procs, slot, {10})


@test
def T103_the_queue_lint_asks_for_a_dep_reason_and_a_resync():
    import importlib.util
    spec = importlib.util.spec_from_file_location("queue_lint_t103", os.path.join(KIT, "coord", "queue_lint.py"))
    ql = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ql)
    T = lambda k, deps=(), sw=False, spec="", tests="tests/test_line_endings.py", **x: dict(
        {"id": k, "deps": list(deps), "needs_sw": sw, "spec": spec, "tests": tests, "title": k}, **x)
    tasks = [T("A", spec="px2_twin/a.py; run2/DESIGN_LOCK.md"), T("B", ["A"], spec="px2_twin/b.py (note); run2/DESIGN_LOCK.md"),
             T("C", ["A"], spec="px2_twin/a.py"), T("D", ["A"], spec="docs/d.md", dep_reason={"A": "reads A's table"}),
             T("CAD1", sw=True, spec="run2/DESIGN_LOCK.md"), T("CAD2", sw=True, spec="run2/DESIGN_LOCK.md"),
             T("SYNC", ["CAD2"], title="CAD resync"), T("RD", sw="read"),     # DESIGN_LOCK.md in 4 of 10: shared by all
             T("E", ["B"], spec="px2_twin/e.py", priority=3), T("F", spec="px2_twin/f.py", priority=2)]
    warns = ql.lint(tasks, set())
    assert any(w.startswith("dep_reason: B waits for A") for w in warns), warns
    assert not any(w.startswith(("dep_reason: C", "dep_reason: D")) for w in warns), "shared path / reason given"
    assert any(w.startswith("dep_reason: E waits for B") for w in warns)
    res = [w.split()[1] for w in warns if w.startswith("resync:")]
    assert res == ["CAD1"], ("CAD2 has its resync after it; a read task edits nothing", res)
    pri = [w.split()[1] for w in warns if w.startswith("priority:")]
    assert pri == ["E", "F"], pri
    assert not any(w.startswith("dep_reason: B") for w in ql.lint(tasks, {"A"})), "a done dependency waits for nothing"
    assert ql.lint(tasks, {t["id"] for t in tasks}) == [], "a finished queue is quiet"
    root = os.path.join(BASE, "t103repo")
    os.makedirs(os.path.join(root, "tests"), exist_ok=True)
    open(os.path.join(root, "tests", "test_line_endings.py"), "w").write("")
    bad = [T("OK"), T("GONE", tests="tests/test_line_endings.py tests/test_trigger_v3.py::test_x"),
           T("NEW", tests="tests/test_mine.py", tests_new=["tests/test_mine.py"]), T("OLD", tests="tests/old.py")]
    errs = ql.lint_errors(bad, {"OLD"}, root)
    assert errs == ["tests_missing: GONE: tests/test_trigger_v3.py is not in the repository (fix `tests`, or list it in `tests_new`)"], errs


@test
def T104_tests_free_solidworks_and_the_audit_gets_a_lane_again():
    # a01 F4a: the lane was held for the whole of process_task, targeted tests included (15 h with no session)
    c = Ctx("t104", [task("A", needs_sw=True, tests="tests/test_slow_here.py"), task("B", needs_sw=True)],
            {"A.builder": [W("a.txt")], "B.builder": [dict(W("b.txt"), sleep=3)]})
    open(os.path.join(c.main, "tests", "test_slow_here.py"), "w", newline="\n").write(
        "import os, time\ndef test_slow_in_a_worker():\n    if os.path.basename(os.getcwd()).startswith('w'):\n        time.sleep(40)\n")
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "a targeted test slow in the worker slots")
    p = c.bg("run", "--workers", "2", "--cad", "--skip-preflight")
    assert wait_for(lambda: c.st().get("A") == "testing", 60), c.st()
    assert wait_for(lambda: c.calls("B", "builder"), 30), ("B waited while A only ran tests", c.st())
    assert c.st()["A"] == "testing", c.st()
    assert wait_for(lambda: c.live().get("sw", {}).get("testing") == ["A"] or c.st()["A"] != "testing", 10), c.live().get("sw")
    p.wait(timeout=300)
    assert c.st() == {"A": "done", "B": "done"}, c.st()
    assert c.calls("A", "auditor"), "A was never audited"


@test
def T105_priority_first_and_the_new_log_lines():
    c = Ctx("t105", [task("LEAF"), task("HOT", priority=6), task("NEXT", deps=("HOT",))],
            {"LEAF.builder": [W("leaf.txt")], "HOT.builder": [W("hot.txt")], "NEXT.builder": [W("next.txt")]})
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"LEAF": "done", "HOT": "done", "NEXT": "done"}, (c.st(), out[-1500:])
    assert c.calls(role="builder")[0]["task"] == "HOT", [r["task"] for r in c.calls(role="builder")]
    for line in ("HOT: todo -> doing", "HOT: doing -> testing", "HOT: testing -> needs_audit", "w1 free after HOT",
                 "merge lock taken after"):
        assert line in out, (line, out[-2000:])
    assert "LEAF merged into main" in out, [x for x in out.splitlines() if "LEAF" in x]      # the train sets done itself
    live = c.live()
    assert "idle_workers" in live and "gate" in live and "waiting_for" not in live, live


@test
def T106_a_read_only_solidworks_task_runs_on_winder_beside_a_cad_edit():
    import socket
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(16)
    try:
        for name, away in (("t106", False), ("t106away", True)):
            c = Ctx(name, [task("EDIT", needs_sw="edit"), task("READ", needs_sw="read")],
                    {"EDIT.builder": [dict(W("e.txt"), sleep=12)], "READ.builder": [W("r.txt")]},
                    winder_sw_addr=f"127.0.0.1:{srv.getsockname()[1]}", task_timeout_s=120)
            awayf = os.path.join(c.root, "fe_cache", "_winder_queue", "winder_away.json")
            if away:
                os.makedirs(os.path.dirname(awayf))
                json.dump({"from": "2000-01-01T00:00:00"}, open(awayf, "w"))
            rc, out = c.run("run", "--workers", "2", "--cad", "--skip-preflight", timeout=300)
            assert c.st() == {"EDIT": "done", "READ": "done"}, (name, c.st(), out[-1500:])
            rb = c.calls("READ", "builder")[0]
            eb = c.calls("EDIT", "builder")
            if not away:
                assert rb["winder_lane"] and "(SolidWorks on Winder, read-only)" in out, (rb, out[-1500:])
                assert len(c.calls("EDIT", "builder")) == 1 and out.index("Dispatching READ") < out.index("EDIT: doing -> testing"), \
                    ("READ waited for EDIT's build", out[-1500:])
            else:
                assert not rb["winder_lane"] and rb["read_only"], ("Winder away: this PC's lane, read-only note", rb)
                assert "on Winder" not in out, out[-1500:]
    finally:
        srv.close()


@test
def T107_a_task_whose_tests_are_not_in_main_is_parked_before_it_is_built():
    c = Ctx("t107", [task("A", tests="tests/test_ok.py tests/test_trigger_v3.py::test_x"),
                     task("N", tests="tests/test_n.py", tests_new=["tests/test_n.py"])],
            {"A.builder": [W("a.txt")], "N.builder": [W("tests/test_n.py")]})
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"A": "needs_human", "N": "done"}, (c.st(), out[-1500:])
    assert not c.calls("A"), "A was built with a test path that does not exist"
    card = c.state()["A"]["decision_card"]
    assert "tests/test_trigger_v3.py" in card["question"] and card.get("for") != "gabriel", card



@test
def T108_a_new_run_archives_the_old_tasks_and_an_archived_dep_counts_as_done():
    c = Ctx("t108", [task("A")], {f"{k}.builder": [W(f"{k.lower()}.txt")] for k in "ABC"})
    c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"A": "done"}, c.st()
    qpath = os.path.join(c.main, "run2", "QUEUE.json")
    rc, out = c.run("new-run", "--name", "Run 4")
    assert rc == 2 and "--old-name" in out, out                      # no run header: it must be told the old name
    rc, out = c.run("new-run", "--name", "Run 4", "--old-name", "Run 3")
    assert rc == 0 and "Dry run" in out and json.load(open(qpath))["tasks"], out
    rc, out = c.run("new-run", "--name", "Run 4", "--old-name", "Run 3", "--apply")
    q = json.load(open(qpath))
    assert rc == 0 and q["tasks"] == [] and q["run"]["name"] == "Run 4" and q["run"]["started"] and q["settings"], (out, q)
    arch = json.load(open(os.path.join(c.main, "run2", "queue_archive", "run3.json")))
    assert [t["id"] for t in arch["tasks"]] == ["A"] and arch["run"]["name"] == "Run 3", arch
    old_state = json.load(open(os.path.join(c.root, "run2_state", "_archive", "run3", "state.json")))
    assert old_state["tasks"]["A"]["status"] == "done" and c.st() == {}, (c.st(), old_state)
    q["tasks"] = [task("B", deps=("A",))]                            # an archived dep: done
    json.dump(q, open(qpath, "w"))
    git(c.main, "add", "-A")
    git(c.main, "commit", "-qm", "Run 4")
    rc, out = c.run("run", "--workers", "1", "--skip-preflight", timeout=300)
    assert c.st() == {"B": "done"} and c.calls("B"), (c.st(), out[-1200:])
    assert "run=Run 4" in out and c.live().get("run", {}).get("name") == "Run 4", out[-600:]
    q["tasks"] = [task("C", deps=("ZZ",))]                           # an unknown id is still an error
    json.dump(q, open(qpath, "w"))
    rc, out = c.run("status")
    assert rc != 0 and "unknown dep 'ZZ'" in out, out
    q["tasks"] = [task("B", deps=("A",)), task("C", deps=("B",)), task("D", mode="manual")]
    json.dump(q, open(qpath, "w"))
    p = c.bg("run", "--workers", "1", "--skip-preflight", "--stay")    # a live run: a second new-run is refused
    assert wait_for(lambda: c.st().get("C") == "done", 120), c.st()
    rc, out = c.run("new-run", "--name", "Run 5", "--apply")
    c.run("stop")
    p.wait(timeout=120)
    assert rc == 2 and "A run is alive" in out and json.load(open(qpath))["run"]["name"] == "Run 4", out


# ---------------------------------------------------------------- audit 12-21, package P-B (merge and suite): B01-B09
def _tree(root: str, files: dict[str, str]) -> None:
    for rel, text in files.items():
        p = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", newline="\n", encoding="utf-8").write(text)


B_TREE = {
    "px2_twin/__init__.py": "", "px2_twin/core/__init__.py": "", "px2_twin/sims/__init__.py": "",
    "px2_twin/util/__init__.py": "",
    "px2_twin/core/registry.py": "import importlib, pkgutil\nimport px2_twin.sims as S\n"
                                 "def discover():\n    for m in pkgutil.iter_modules(S.__path__):\n"
                                 "        importlib.import_module(f'px2_twin.sims.{m.name}.sim')\n",
    "px2_twin/sims/a/__init__.py": "", "px2_twin/sims/a/sim.py": "from . import helper\nTABLES = 'a_tables'\n",
    "px2_twin/sims/a/helper.py": "X = 1\n",
    "px2_twin/sims/b/__init__.py": "", "px2_twin/sims/b/sim.py": "Y = 2\n",
    "px2_twin/util/x.py": "def f():\n    return 1\n", "px2_twin/util/y.py": "Z = 3\n",
    "tests/test_t.py": "import importlib.util\nfrom px2_twin.util.x import f\n"
                       "SPEC = importlib.util.spec_from_file_location('lm', 'docs/study/load_me.py')\n"
                       "def test_t():\n    assert f() == 1\n",
    "tests/test_reg.py": "from px2_twin.core.registry import discover\ndef test_reg():\n    discover()\n",
    "docs/study/load_me.py": "V = 1\n", "docs/handoffs/OLD.md": "x\n",
    "data/a_tables/t1.json": "{}\n", "data/other/z.json": "{}\n",
}


@test
def B01_main_moved_skip_only_when_its_changes_cannot_reach_the_targeted_tests():
    """The targeted re-run at merge is skipped when main moved since the builder's pass only if none of main's changes
    can reach the tests. Every unsafe side below must say "reached" (non-empty)."""
    r2, d = fast_unit("b01")
    root = os.path.join(d, "tree")
    _tree(root, B_TREE)
    s = dict(r2.DEFAULTS)
    R = lambda rows, tests: r2.main_delta_reaches(root, rows, tests, s, r2.affected_merge_tests, r2._resolve_import_targets)
    # safe: a new handoff and an unrelated data file; an unimported module of a folder with no tests
    assert R([("A", "docs/handoffs/NEW.md"), ("A", "data/other/new.json")], "tests/test_t.py") == "", \
        R([("A", "docs/handoffs/NEW.md"), ("A", "data/other/new.json")], "tests/test_t.py")
    assert R([("M", "px2_twin/util/y.py")], "tests/test_t.py") == ""
    assert R([("M", "px2_twin/sims/b/sim.py")], "tests/test_t.py") == ""
    # the audit note every merge adds (pilot 12-21): safe unless the tests' code names the ops/ folder
    note = [("A", "ops/audits/T.1.md")]
    assert R(note, "tests/test_t.py") == "" and R(note + [("A", "docs/handoffs/NEW.md")], "tests/test_t.py") == ""
    _tree(root, {"px2_twin/core/validation.py": "from pathlib import Path\nA = Path('ops') / 'audits'\ndef seed():\n    pass\ndef evaluate():\n    pass\n",
                 "tests/test_eval.py": "from px2_twin.core.validation import evaluate\ndef test_e():\n    evaluate()\n",
                 "tests/test_seed.py": "from px2_twin.core import validation\ndef test_s():\n    validation.seed()\n"})
    assert R(note, "tests/test_eval.py") == "", "the registry's reader alone (evaluate) blocked the skip"
    _tree(root, {"tests/test_ops.py": "from pathlib import Path\nP = Path('ops') / 'audits'\ndef test_o():\n    pass\n"})
    unsafe = [
        ("audit note, tests that read ops/", note, "tests/test_ops.py"),
        ("audit note, tests that seed the validation registry", note, "tests/test_seed.py"),
        ("another ops file", [("A", "ops/state/T.json")], "tests/test_t.py"),
        ("imported module", [("M", "px2_twin/util/x.py")], "tests/test_t.py"),
        ("a conftest", [("M", "tests/conftest.py")], "tests/test_t.py"),
        ("outside the traced folders", [("M", "run2/run2.py")], "tests/test_t.py"),
        ("a root file", [("M", "pyproject.toml")], "tests/test_t.py"),
        ("script loaded by path", [("M", "docs/study/load_me.py")], "tests/test_t.py"),
        ("sim reached through the registry", [("M", "px2_twin/sims/a/helper.py")], "tests/test_reg.py"),
        ("data folder a sim names", [("A", "data/a_tables/t2.json")], "tests/test_reg.py"),
        ("core infrastructure", [("M", "px2_twin/core/registry.py")], "tests/test_t.py"),
        ("a preset", [("M", "data/presets/p.json")], "tests/test_t.py"),
        ("a deleted module the tests import", [("D", "px2_twin/util/gone.py")], "tests/test_gone.py"),
        ("a targeted file missing", [("A", "docs/handoffs/NEW.md")], "tests/test_missing.py"),
        ("the test file itself", [("M", "tests/test_t.py")], "tests/test_t.py::test_t"),
    ]
    _tree(root, {"tests/test_gone.py": "from px2_twin.util import gone\n"})
    for why, rows, tests in unsafe:
        assert R(rows, tests), (why, "the skip fired")
    # a computed import anywhere in the closure: any px2_twin code counts; and a file that does not parse
    _tree(root, {"px2_twin/util/x.py": "import importlib\ndef f(n='px2_twin.util.y'):\n    return importlib.import_module(n)\n"})
    assert R([("M", "px2_twin/util/y.py")], "tests/test_t.py"), "computed import: the skip fired"
    _tree(root, {"px2_twin/util/x.py": "def f(:\n"})
    assert R([("A", "docs/handoffs/NEW.md")], "tests/test_t.py"), "unparseable closure file: the skip fired"


@test
def B02_same_base_rule_with_a_moved_main_on_a_real_repository():
    r2, d = fast_unit("b02")
    m = r2.MAIN
    git(m, "init", "-q", "-b", "main", ".")
    git(m, "config", "user.name", "selftest"); git(m, "config", "user.email", "selftest@example.invalid")
    _tree(m, B_TREE)
    git(m, "add", "-A"); git(m, "commit", "-qm", "init")
    wt = os.path.join(d, "w1")
    git(m, "worktree", "add", "-q", "-b", "run2/A", wt, "main")
    _tree(wt, {"tests/test_new.py": "def test_new():\n    pass\n"})
    git(wt, "add", "-A"); git(wt, "commit", "-qm", "A")
    s = dict(r2.DEFAULTS, merge_skip_same_base_targeted=True, merge_skip_closure_targeted=True, cad_dir="")
    rec = r2.targeted_pass_record(wt, "tests/test_t.py", r2.cad_fingerprint(s))
    ts = {"branch": "run2/A", "targeted_pass": rec}
    _tree(m, {"docs/handoffs/B.md": "b\n"}); git(m, "add", "-A"); git(m, "commit", "-qm", "B")
    main1 = git(m, "rev-parse", "main")
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        line = r2.same_base_targeted(s, ts, "tests/test_t.py", main1, m)
        assert line.startswith("targeted tests in merge: skipped") and "reach none" in line, line
        both = {"branch": "run2/A", "targeted_pass": dict(rec, tests="tests/test_line_endings.py tests/test_t.py")}
        assert r2.same_base_targeted(s, both, "tests/test_line_endings.py tests/test_t.py", main1, m), \
            "the line-endings test (run on its own at merge) blocked the skip of the others"
        assert not r2.same_base_targeted(dict(r2.DEFAULTS, merge_skip_same_base_targeted=True, cad_dir=""), ts,
                                         "tests/test_t.py", main1, m), "the closure skip is on by default"
        _tree(m, {"px2_twin/util/x.py": "def f():\n    return 2\n"}); git(m, "add", "-A"); git(m, "commit", "-qm", "C")
        main2 = git(m, "rev-parse", "main")
        assert not r2.same_base_targeted(s, ts, "tests/test_t.py", main2, m), "main changed an imported module"


@test
def B03_pre_warm_only_for_a_selected_test_that_needs_the_twin_server():
    r2, d = fast_unit("b03")
    root = os.path.join(d, "tree")
    _tree(root, {
        "px2_twin/web/3d/conftest.py": "import pytest\n@pytest.fixture(scope='session')\ndef twin_server():\n    yield 1\n"
                                       "@pytest.fixture\ndef page(twin_server):\n    return twin_server\n",
        "px2_twin/web/3d/test_p.py": "import pytest\ndef test_data():\n    pass\ndef test_browser(page):\n    pass\n"
                                     "class TestK:\n    @pytest.mark.usefixtures('twin_server')\n    def test_k(self):\n        pass\n"
                                     "def test_param(x):\n    pass\n",
        "px2_twin/web/3d/test_auto.py": "import pytest\n@pytest.fixture(autouse=True)\ndef _a(page):\n    pass\n"
                                        "def test_any():\n    pass\n",
        "px2_twin/web/3d/test_bad.py": "def test_(:\n",
    })
    s = dict(r2.DEFAULTS)
    f = "px2_twin/web/3d/test_p.py"
    need = lambda ids: r2.prewarm_needed(s, root, sorted({i.split("::")[0] for i in ids}), ids)[0]
    assert need([f + "::test_data", f + "::test_param[a]"]) is False, "data checks only: no pre-warm"
    for why, ids in (("through a fixture", [f + "::test_browser"]), ("usefixtures in a class", [f + "::TestK::test_k"]),
                     ("autouse", ["px2_twin/web/3d/test_auto.py::test_any"]), ("unknown test", [f + "::test_nope"]),
                     ("unparseable", ["px2_twin/web/3d/test_bad.py::test_x"])):
        assert need(ids) is True, (why, "pre-warm skipped")
    assert r2.prewarm_needed(s, root, [f], [])[0] is True, "no node ids: pre-warm (safe side)"
    assert r2.prewarm_needed(dict(s, prewarm_fixture=""), root, [f], [f + "::test_data"])[0] is True, "old rule"


@test
def B04_browser_smoke_in_list_order_up_to_the_cap_and_the_quick_expression():
    r2, d = fast_unit("b04")
    root = os.path.join(d, "tree")
    _tree(root, {"tests/smoke_browser_tests.txt": "# head\na/test_1.py::t  # 500 s\nb/test_2.py::t  # 217 s\n"
                                                  "c/test_3.py::t  # about 75 s\nd/test_4.py::t  # 36 s\n"})
    s = dict(r2.DEFAULTS, merge_smoke_marker="smoke_browser")
    ids, tot = r2.merge_smoke_ids(s, root, ["a/test_1.py", "b/test_2.py", "c/test_3.py", "d/test_4.py"], r2.TEST_TIMES)
    assert ids == ["a/test_1.py::t"] and tot == 500, (ids, tot)       # the next would pass 600 s: stop there
    ids, tot = r2.merge_smoke_ids(s, root, ["b/test_2.py", "c/test_3.py", "d/test_4.py"], r2.TEST_TIMES)
    assert ids == ["b/test_2.py::t", "c/test_3.py::t", "d/test_4.py::t"] and tot == 328, (ids, tot)
    assert r2.merge_smoke_ids(s, root, ["x/test_9.py"], r2.TEST_TIMES) == ([], 0.0)
    q = dict(s, merge_quick_marker="not slow", nightly_marker="nightly")
    bn = lambda st_, p: r2.browser_needed(dict(r2.DEFAULTS, **st_), p)
    assert r2.merge_quick_expr(q, bn(q, ["px2_twin/toy/x.py"])) == ("(not slow) and not nightly", True)
    assert r2.merge_quick_expr(q, bn(q, ["px2_twin/sims/a/sim.py"])) == ("(not slow) and not nightly", False)
    assert r2.merge_quick_expr(dict(q, merge_smoke_marker=""), True)[1] is False
    assert r2.merge_quick_expr(dict(q, merge_quick_marker=""), True) == ("", False)
    assert not bn({}, ["px2_twin/toy/x.py"]), "smoke_trigger_paths counted with the smoke step off"


@test
def B05_one_background_cycle_a_day_with_full_bg_nightly_at():
    r2, d = fast_unit("b05")
    import datetime as dt
    day = dt.datetime(2026, 12, 21)
    at = lambda h, m=0: (day + dt.timedelta(hours=h, minutes=m)).timestamp()
    s = {"full_bg_nightly_at": "01:30"}
    assert r2.nightly_due({}, {"t0": at(12)}, at(12, 5)), "unset: loops as before"
    assert r2.nightly_due(s, {}, at(2)), "never ran: due"
    assert not r2.nightly_due(s, {"t0": at(1, 40)}, at(15)), "started after today's 01:30: not again today"
    assert r2.nightly_due(s, {"t0": at(1, 40)}, at(24 + 1, 31)), "the next night: due"
    assert not r2.nightly_due(s, {"t0": at(-2)}, at(1)), "before 01:30, the cycle of last evening counts"


@test
def B06_a_background_chunk_gives_way_to_a_merge_and_its_files_stay_queued():
    st = {"full_bg": {"sha0": "sha0", "n": 3, "todo": ["tests/test_a.py", "tests/test_b.py", "tests/test_c.py"],
                      "red": [], "flaky": [], "last_sha": "", "chunks": 0, "t0": time.time()}}
    files = {"tests/test_a.py": True, "tests/test_b.py": True, "tests/test_c.py": True}
    r2, runs, head = bg_unit("b06", files, st)
    seen = {}

    def slow_tests(settings, cwd, tests, timeout_s, failed_files=None, only_files=None, abort=None, low_priority=False, **kw):
        runs.append(list(only_files))
        seen["low"] = low_priority
        r2.MERGE_WAIT["M"] = {"id": "M"}            # a task arrives to merge while the chunk runs
        ok = abort is not None and abort.wait(10)
        return ("stopped" if ok else "pass"), 1.0, ""
    r2.run_tests = slow_tests
    import contextlib, io
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = r2.bg_full_step(dict(BG_S, full_bg_chunk_s=100), st)
    assert r == "busy" and "gave way" in out.getvalue(), (r, out.getvalue())
    assert st["full_bg"]["todo"] == ["tests/test_a.py", "tests/test_b.py", "tests/test_c.py"], st["full_bg"]
    assert seen["low"] is True, "chunk not at below-normal priority"
    assert not r2.TEST_LOCK.locked()
    # the unsafe side: nobody waits (and a run waiting only for TARGETED_LOCK does not count): never aborted
    r2.MERGE_WAIT.clear()
    with r2.TEST_WANT_LOCK:
        r2.TEST_WANT[0] += 1
    assert not r2.bg_should_yield(), "a TARGETED_LOCK waiter made the chunk give way"
    with r2.TEST_WANT_LOCK:
        r2.TEST_WANT[0] -= 1
    r2.run_tests = lambda settings, cwd, tests, timeout_s, failed_files=None, only_files=None, abort=None, **kw: (
        runs.append(list(only_files)) or (("stopped" if abort.wait(2) else "pass"), 1.0, ""))
    with contextlib.redirect_stdout(io.StringIO()):
        r = r2.bg_full_step(dict(BG_S, full_bg_chunk_s=100), st)
    assert r == "ran" and st["full_bg"]["todo"] == [], (r, st["full_bg"])


@test
def B07_post_merge_slow_tests_name_the_merge_that_turned_main_red():
    st = {"post_merge": [{"sha": "m1" + "0" * 38, "ids": ["A"], "files": ["tests/test_a.py", "tests/test_b.py"],
                          "marker": "not (not slow)", "t": "x"}], "full_bg": {"last_sha": "sha1" + "0" * 36, "todo": []}}
    files = {"tests/test_a.py": True, "tests/test_b.py": False}
    r2, runs, head = bg_unit("b07", files, st)
    import contextlib, io
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = r2.bg_full_step(dict(BG_S, full_bg_chunk_s=1000), st)
    assert r == "ran" and runs == [["tests/test_a.py", "tests/test_b.py"], ["tests/test_b.py"]], (r, runs)
    assert st["main_red"] == ["tests/test_b.py"] and st["main_red_by"]["tests/test_b.py"].startswith("A ("), st
    assert not st.get("post_merge"), st.get("post_merge")
    assert "MAIN IS RED right after the merge of A" in out.getvalue(), out.getvalue()
    assert "right after the merge of A" in open(os.path.join(r2.STATE, "MAIN_RED.md")).read()
    # queueing: capped, oldest dropped, the quick marker's complement minus the nightly tests
    s = dict(BG_S, merge_quick_marker="not slow", nightly_marker="nightly", post_merge_max_jobs=2)
    with contextlib.redirect_stdout(io.StringIO()):
        for k in ("X", "Y", "Z"):
            r2.queue_post_merge(s, st, k * 40, [k], ["tests/test_a.py"], False)
    assert [j["ids"] for j in st["post_merge"]] == [["Y"], ["Z"]], st["post_merge"]
    assert st["post_merge"][0]["marker"] == "not (not slow) and not nightly", st["post_merge"][0]


@test
def B08_pre_warm_memo_skips_only_a_tree_already_warm_with_its_files_on_disk():
    r2, d = fast_unit("b08")
    m = r2.MAIN
    git(m, "init", "-q", "-b", "main", ".")
    git(m, "config", "user.name", "selftest"); git(m, "config", "user.email", "selftest@example.invalid")
    _tree(m, {"a.txt": "a\n"}); git(m, "add", "-A"); git(m, "commit", "-qm", "init")
    cache = os.path.join(d, "cache")
    os.makedirs(cache)
    built = os.path.join(cache, "b1.json")
    open(built, "w").write("{}")
    s = dict(r2.DEFAULTS, python=PY, suite_prewarm_builds=["b1"])
    env = dict(os.environ, PX2_TWIN_CACHE_DIR=cache)
    tree = git(m, "rev-parse", "HEAD^{tree}")
    r2.PREWARM_MEMO[(os.path.normcase(cache), tree, ("b1",))] = [built]
    calls = []
    r2.run_proc = lambda *a, **k: calls.append(a) or (0, "PREWARM b1 1.0\n", "", "ok")
    res, secs, what = r2.prewarm_builds(s, m, env, time.time() + 100)
    assert res == "ok" and not calls and "already warm" in what, (res, what, calls)
    os.remove(built)                                            # pruned since: warm it again
    res, secs, what = r2.prewarm_builds(s, m, env, time.time() + 100)
    assert len(calls) == 1, "a pruned build was taken for warm"
    open(os.path.join(m, "a.txt"), "w").write("changed\n")      # uncommitted change: never memoised
    open(built, "w").write("{}")
    r2.prewarm_builds(s, m, env, time.time() + 100)
    assert len(calls) == 2, "a dirty tree used the memo"


@test
def B09_nightly_tests_wait_for_an_idle_pc_and_run_with_px2_run_nightly():
    st = {"full_bg": {"sha0": "sha1" + "0" * 36, "n": 1, "todo": [], "night_todo": True, "red": [], "flaky": [],
                      "last_sha": "", "chunks": 1, "t0": time.time()},
          "tasks": {"W": {"status": "doing"}}}
    r2, runs, head = bg_unit("b09", {"tests/test_a.py": True}, st)
    got = {}

    def fake(settings, cwd, tests, timeout_s, failed_files=None, only_files=None, marker="", **kw):
        got.update(marker=marker, env=r2.compute_env(dict(settings, omp_threads=1)).get("PX2_RUN_NIGHTLY"))
        return "pass", 1.0, ""
    r2.run_tests = fake
    s = dict(BG_S, nightly_marker="nightly", python=PY)
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        assert r2.bg_full_step(s, st) == "busy" and not got, "nightly tests ran beside a working session"
        st["tasks"]["W"]["status"] = "done"
        assert r2.bg_full_step(s, st) == "ran", st["full_bg"]
    assert got == {"marker": "nightly", "env": "1"}, got
    assert not st["full_bg"]["night_todo"] and st.get("green_sha") == st["full_bg"]["sha0"], st
    os.environ["PX2_RUN_NIGHTLY"], os.environ["PX2_TEST_TERSE"] = "1", "1"
    try:
        env = r2.compute_env(dict(r2.DEFAULTS, omp_threads=1))
        assert "PX2_RUN_NIGHTLY" not in env and "PX2_TEST_TERSE" not in env, "the run's tests inherited them"
    finally:
        os.environ.pop("PX2_RUN_NIGHTLY"); os.environ.pop("PX2_TEST_TERSE")


@test
def B11_a_red_nightly_test_is_not_cleared_by_a_run_that_skips_it():
    # 12-25: test_perf (nightly-only) failed at 04:13 and the first day chunk, which skips it, took it off the red list.
    import contextlib, io
    P = "tests/test_perf.py"
    st = {"main_red": [P], "main_red_at": {P: "sha1" + "0" * 36}, "main_red_sha": "sha1" + "0" * 36,
          "full_bg": {"sha0": "sha1" + "0" * 36, "n": 1, "todo": [P], "red": [], "flaky": [], "last_sha": "", "chunks": 0,
                      "t0": time.time()}}
    r2, _, head = bg_unit("b11", {P: True}, st)
    open(os.path.join(r2.FULL_WT, "tests", "nightly_tests.txt"), "w").write(f"# why\n{P}::test_ratio  # 90 s\n")
    envs = []

    def fake(settings, cwd, tests, timeout_s, failed_files=None, only_files=None, marker="", **kw):
        envs.append((marker, r2.compute_env(dict(settings, omp_threads=1)).get("PX2_RUN_NIGHTLY")))
        return "pass", 1.0, ""
    r2.run_tests = fake
    s = dict(BG_S, nightly_marker="nightly", python=PY)
    with contextlib.redirect_stdout(io.StringIO()):
        assert r2.bg_full_step(s, st) == "ran" and st["main_red"] == [P], ("cleared by a day chunk", st, envs)
        assert r2.bg_full_step(s, st) == "ran" and not st.get("main_red"), ("the nightly run clears it", st, envs)
        assert envs == [("not nightly", None), ("nightly", "1")], envs
        # main moves: re-checked with its nightly-only test, and only on an idle PC
        st.update(main_red=[P], main_red_at={P: head[0]}, main_red_sha=head[0], tasks={"W": {"status": "doing"}})
        st["full_bg"].update(todo=["tests/test_z.py"], night_todo=False)
        head[0] = "sha2" + "0" * 36
        r2.bg_full_step(s, st)
        assert st["main_red"] == [P], ("judged beside a working session", st, envs)
        st["tasks"]["W"]["status"] = "done"
        st["full_bg"].update(todo=["tests/test_z.py"], night_todo=False)
        assert r2.bg_full_step(s, st) == "ran" and not st.get("main_red") and envs[-1] == ("", "1"), (st, envs)


@test
def B10_queue_errors_and_heavy_tasks():
    """A missing test path is the queue's error (no second run); the background suite pauses while a heavy task
    runs; only the merge train's runs ask for browser-lock priority, only the nightly run for the nightly tests."""
    r2, d = fast_unit("b10")
    q = r2.pytest_queue_error
    assert q(4, "ERROR: file or directory not found: tests/test_gone.py\n").endswith("tests/test_gone.py")
    assert q(5, "no tests ran in 0.1s") and not q(1, "FAILED tests/test_a.py::t") and not q(2, "errors during collection")
    assert not q(4, "ImportError while loading conftest 'tests/conftest.py'."), "a broken conftest is the code's failure"
    st = {"tasks": {"H": {"status": "doing"}}}
    open(os.path.join(d, "Q.json"), "w").write(json.dumps({"tasks": [{"id": "H", "mem_class": "heavy"}]}))
    r2.QUEUE_PATH = os.path.join(d, "Q.json")
    assert r2.heavy_running(st) and r2.bg_full_step(dict(r2.DEFAULTS), st) == "busy"
    st["tasks"]["H"]["status"] = "done"
    assert not r2.heavy_running(st)
    env = lambda **k: r2.compute_env(dict(r2.DEFAULTS, omp_threads=1, **k))
    assert env(_browser_priority=True).get("PX2_BROWSER_PRIORITY") == "1" and "PX2_BROWSER_PRIORITY" not in env()


@test
def T110_green_says_what_is_not_covered_and_a_heavy_pause_is_logged_once():
    # Pilot 12-21: "main green" while a slow test failed for three hours, and a heavy task held every slow test back
    # with nothing in the log. Now green names the slow tests pending, and the pause and its end are one line each.
    st = {"tasks": {"H": {"status": "doing"}},
          "post_merge": [{"sha": "abc1234567" + "0" * 30, "ids": ["P"], "files": ["tests/test_a.py", "tests/test_b.py"],
                          "marker": "not quick", "t": "2026-12-21T18:38:00"}]}
    r2, runs, head = bg_unit("t110", {"tests/test_a.py": True, "tests/test_b.py": True}, st)
    open(os.path.join(r2.STATE, "Q.json"), "w").write(json.dumps({"tasks": [{"id": "H", "mem_class": "heavy"}]}))
    r2.QUEUE_PATH = os.path.join(r2.STATE, "Q.json")
    import contextlib, io
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        assert r2.bg_full_step(BG_S, st) == "busy" and r2.bg_full_step(BG_S, st) == "busy" and not runs
        words = r2.main_words(st)
        st["tasks"]["H"]["status"] = "done"
        assert r2.bg_full_step(BG_S, st) == "ran" and runs, runs
    log = out.getvalue()
    assert log.count("background tests paused by H (heavy)") == 1, log
    assert log.count("background tests go on (H no longer running)") == 1, log
    assert words == "green on the quick tests; slow tests pending since abc1234567 (2 files), paused by H (heavy)", words
    while st.get("post_merge"):
        with contextlib.redirect_stdout(io.StringIO()):
            r2.bg_full_step(BG_S, st)
    assert r2.main_words(st) == "green", r2.main_words(st)
    assert r2.main_words(dict(st, main_red=["tests/test_a.py"])).startswith("RED")
    q = [{"id": "H", "tier": 1, "mode": "auto", "title": "t", "deps": []}]
    r2.write_reports(q, {"tasks": {"H": dict(r2.blank_task(q[0]), status="done")},
                         "full_bg": {"todo": ["tests/test_c.py"], "started": "x", "sha0": "def4567890"}}, False)
    md = open(os.path.join(r2.STATE, "STATUS.md"), encoding="utf-8").read()
    assert "**Main:** green on the quick tests; slow tests pending since def4567890 (1 files)" in md, md[:600]

@test
def T113_slow_tests_go_to_winder_and_only_this_pc_marks_red():
    # Gabriel 12-22: slow tests waited up to 14 h behind heavy tasks. Winder takes them; a pass there comes off the
    # list, a failure or a skip is judged here, a file running there is not run here, away or no answer changes nothing.
    import contextlib, io, types
    names = {f"tests/test_{c}.py": c != "b" for c in "abcd"}
    st = {"tasks": {"H": {"status": "doing"}}, "full_bg": {},
          "post_merge": [{"sha": "abc1234567" + "0" * 30, "ids": ["P"], "files": sorted(names), "marker": "not quick", "t": "x"}]}
    r2, runs, head = bg_unit("t113", names, st)
    open(os.path.join(r2.STATE, "Q.json"), "w").write(json.dumps({"tasks": [{"id": "H", "mem_class": "heavy"}]}))
    r2.QUEUE_PATH = os.path.join(r2.STATE, "Q.json")
    r2.save_state_unlocked = lambda s: None
    away = os.path.join(r2.STATE, "away.json")
    cfg = dict(BG_S, winder_ssh_config="x", winder_away_file=away)
    seen, during = [], []

    def batch(c, sha, files, marker, extra, limits, shards, stop, note):
        seen.append((sha, list(files), marker))
        st["tasks"]["H"]["status"] = "done"
        during.append(r2.bg_full_step(cfg, st))         # everything left is on Winder: this PC runs none of it
        st["tasks"]["H"]["status"] = "doing"
        for f, v in zip(files, ("pass", "fail", "skip", "none")):
            note({"file": f, "v": v})
        return [], ""
    r2.coord_module = lambda n: types.SimpleNamespace(run_batch=batch)
    ev, out = r2.threading.Event(), io.StringIO()
    with contextlib.redirect_stdout(out):
        open(away, "w").write(json.dumps({"from": "2020-01-01T00:00:00+01:00"}))
        assert r2.winder_suite_step(cfg, st, ev) == "idle" and not seen, "Winder was used while away"
        os.remove(away)
        assert r2.winder_suite_step(cfg, st, ev) == "ran"           # a heavy task runs here: Winder works on
        assert seen == [("abc1234567" + "0" * 30, sorted(names), "not quick")] and during == ["busy"] and not runs, (seen, during, runs)
        assert not st.get("main_red"), "Winder marked main red"
        kept = [json.loads(ln) for ln in open(os.path.join(r2.STATE, "winder_suite.jsonl"), encoding="utf-8")]
        assert [r["v"] for r in kept] == ["pass", "fail", "skip", "none"] and kept[0]["sha"] == "abc1234567", kept
        assert r2.slow_pending(st)["files"] == 2, r2.slow_pending(st)
        assert r2.winder_suite_step(cfg, st, ev) == "idle", "a file it tried went back to Winder"
        st["tasks"]["H"]["status"] = "done"
        while st.get("post_merge"):
            assert r2.bg_full_step(cfg, st) == "ran"
    ran = {f for r in runs for f in r}
    assert ran == {"tests/test_b.py", "tests/test_c.py"} and st["main_red"] == ["tests/test_b.py"], (runs, st.get("main_red"))
    r2.coord_module = lambda n: types.SimpleNamespace(run_batch=lambda *a: ([], "Winder does not answer"))
    st["post_merge"] = [{"sha": "d" * 40, "ids": ["Q"], "files": ["tests/test_a.py"], "marker": "", "t": "x"}]
    with contextlib.redirect_stdout(out):
        assert r2.winder_suite_step(cfg, st, ev) == "error"
        assert r2.bg_full_step(cfg, st) == "ran" and runs[-1] == ["tests/test_a.py"], runs


@test
def T114_a_draft_edits_copies_on_winder_and_never_takes_this_pcs_solidworks():
    # Gabriel 12-22: Winder's SolidWorks may edit copies of his parts; the final change and save stay on this PC.
    r2, _ = fast_unit("t114")
    assert r2.SW_NAMES["draft"] == r2.SW_DRAFT == "draft"
    T = lambda i, sw: {"id": i, "needs_sw": sw}
    stat = lambda k: "todo"
    kept, lanes, why = r2.assign_sw_lanes([T("E", True), T("D1", "draft"), T("D2", "draft"), T("R", "read")], stat, False, True, False)
    assert [t["id"] for t in kept] == ["E", "D1"] and lanes == {"E": "local", "D1": "winder"}, (kept, lanes)
    assert why == {"D2": "sw_busy", "R": "sw_busy"}, why
    kept, lanes, why = r2.assign_sw_lanes([T("D1", "draft")], stat, False, False, False)      # Winder down: it waits
    assert not kept and not lanes and why == {"D1": "winder_down"}, (kept, why)
    assert "winder_down" in r2.IDLE_CAUSE
    env = lambda sw: (r2.lane_settings({}, T("D1", sw), {"sw_lane": "winder"}).get("session_env"))
    assert env("draft") == {"WINDER_SW_DRAFT": "D1"} and env("read") == {"WINDER_SW_READ_ONLY": "1"} and env(True) is None
    note = r2.sw_lane_note(T("D1", "draft"), {"sw_lane": "winder"})
    assert "on copies only" in note and "sw_jobs/D1/" in note and "Never call this PC's SolidWorks" in note, note
    assert r2.on_winder_lane(T("D1", "draft"), {}), "a draft without a lane must not reach this PC's CAD"


@test
def T115_what_fails_on_winder_is_settled_here_even_when_its_list_is_dropped():
    # 12-22: three test files were red on main all day under "green": they failed on Winder, and this PC's turn at them
    # kept giving way until their list was dropped.
    import contextlib, io, types
    names = {"tests/test_a.py": True, "tests/test_bad.py": False, "tests/test_here_ok.py": True}
    st = {"tasks": {"H": {"status": "doing"}}, "full_bg": {},
          "post_merge": [{"sha": "abc1234567" + "0" * 30, "ids": ["P"], "files": sorted(names), "marker": "m", "t": "x"}]}
    r2, runs, head = bg_unit("t115", names, st)
    open(os.path.join(r2.STATE, "Q.json"), "w").write(json.dumps({"tasks": [{"id": "H", "mem_class": "heavy"}]}))
    r2.QUEUE_PATH = os.path.join(r2.STATE, "Q.json")
    r2.save_state_unlocked = lambda s: None
    r2.free_memory_gb = lambda: (6.0, 9.0)
    cfg = dict(BG_S, winder_ssh_config="x", winder_away_file="")

    def batch(c, sha, files, marker, extra, limits, shards, stop, note):
        for f in files:
            note({"file": f, "v": "pass" if f == "tests/test_a.py" else "fail"})
        return [], ""
    r2.coord_module = lambda n: types.SimpleNamespace(run_batch=batch)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        assert r2.winder_suite_step(cfg, st, r2.threading.Event()) == "ran"
        assert set(st["winder_unsettled"]) == {"tests/test_bad.py", "tests/test_here_ok.py"}, st["winder_unsettled"]
        assert "2 file(s) did not pass on Winder" in r2.main_words(st), r2.main_words(st)
        st["post_merge"] = []                       # dropped, as on 12-22
        assert r2.bg_full_pending(st)
        assert r2.bg_full_step(cfg, st) == "busy" and not runs, "a heavy task runs and the wait is short"
        for d in st["winder_unsettled"].values():
            d["t"] = "2026-12-22T00:00:00+01:00"
        r2.free_memory_gb = lambda: (2.0, 9.0)
        assert r2.bg_full_step(cfg, st) == "busy" and not runs, "no memory to spare beside a heavy task"
        r2.free_memory_gb = lambda: (6.0, 9.0)
        r2.MERGE_NOW["train"] = ["X"]               # waited too long: neither the heavy task nor a merge holds it back
        assert r2.bg_full_step(cfg, st) == "ran" and runs[-1] == ["tests/test_bad.py"], runs
        assert st["main_red"] == ["tests/test_bad.py"], st.get("main_red")
        assert r2.bg_full_step(cfg, st) == "ran" and runs[-1] == ["tests/test_here_ok.py"], runs
        r2.MERGE_NOW.clear()
    assert not st["winder_unsettled"] and st["main_red"] == ["tests/test_bad.py"], st
    log = out.getvalue()
    assert "tests/test_bad.py did not pass on Winder or GitHub; here on main" in log and "FAILS" in log, log


@test
def T116_background_tests_go_on_after_a_failed_worktree():
    # 12-22: `git worktree add` failed once in T70; the background tests were over for the whole run.
    import contextlib, io
    st = {"tasks": {}, "full_bg": {}}
    r2, runs, head = bg_unit("t116", {"tests/test_a.py": True}, st)
    r2.save_state_unlocked = lambda s: None
    full, git_out, fail = r2.FULL_WT, r2.git_out, [6]
    r2.FULL_WT = full + "_new"

    def flaky_git(cwd, *a):
        if a[:2] == ("worktree", "add"):
            fail[0] -= 1
            if fail[0] >= 0:
                return 128, "fatal: hiccup"
            shutil.copytree(full, r2.FULL_WT)
            return 0, ""
        return git_out(cwd, *a)
    r2.git_out = flaky_git
    with contextlib.redirect_stdout(io.StringIO()) as out:
        got = [r2.bg_full_step(BG_S, st) for _ in range(7)]
    assert got == ["busy"] * 4 + ["error"] * 2 + ["ran"], got
    assert "cannot make" in out.getvalue() and not r2.TEST_LOCK.locked() and r2.BG_WT_FAILS == [0]


@test
def T117_a_hold_stops_a_task_that_already_waits_for_the_merge_lock():
    # 12-22: land.py --drain held two tasks whose merge threads waited on MERGE_LOCK; both merged all the same.
    import contextlib, io, threading
    r2, _ = fast_unit("t117")
    st = {"tasks": {k: {"status": "merge_queue", "held": False} for k in "ABC"}}
    trains = []

    def train(settings, st_, tasks):
        trains.append([t["id"] for t in tasks])
        return [t["id"] for t in tasks]
    r2.merge_train, r2.task_docs_only = train, lambda s, t: False

    def go(*ids):
        ths = [threading.Thread(target=r2.merge_task, args=({"merge_train_max": 4}, st, {"id": k})) for k in ids]
        with r2.MERGE_LOCK:                         # a train is running: the others wait
            for th in ths:
                th.start()
            end = time.time() + 10
            while len(r2.MERGE_WAIT) < len(ids) and time.time() < end:
                time.sleep(0.01)
            assert sorted(r2.MERGE_WAIT) == sorted(ids), r2.MERGE_WAIT
            yield
        for th in ths:
            th.join(10)
            assert not th.is_alive(), "a merge thread never came back"
    with contextlib.redirect_stdout(io.StringIO()):
        for _ in go("A", "B", "C"):
            st["tasks"]["A"]["held"] = st["tasks"]["B"]["held"] = True
        assert trains == [["C"]], trains            # neither drives a train nor rides in one
        assert not r2.MERGE_WAIT and not r2.MERGE_FRONT and not r2.MERGE_LOCK.locked()
        assert st["tasks"]["A"]["status"] == "merge_queue", "still ready to merge, only held"
        st["tasks"]["A"]["held"] = False            # released: it merges at its next start
        for _ in go("A"):
            pass
    assert trains == [["C"], ["A"]], trains


@test
def T118_a_task_its_train_settled_does_not_wait_for_the_next_train():
    # 12-22: a merge train sent CAD-RESYNC-NEXT to rework at 21:47; its thread stayed for the lock behind the next
    # train, so the run counted it as active and no free worker could rebuild it.
    import contextlib, io, threading
    r2, _ = fast_unit("t118")
    st = {"tasks": {k: {"status": "merge_queue", "held": False} for k in "AB"}}
    gate, second = threading.Event(), threading.Event()

    def train(settings, st_, tasks):
        if not second.is_set() and len(tasks) == 2:     # first train: the other task is settled, the driver is put off
            return [k for k in "AB" if k != driver[0]]
        second.set()
        gate.wait(20)
        return [t["id"] for t in tasks]
    driver, real_pick = [], r2.pick_train

    def pick(waiting, front, n, docs_only):
        driver[:] = driver or [threading.current_thread().name]
        return real_pick(waiting, front, n, docs_only)
    r2.merge_train, r2.pick_train, r2.task_docs_only = train, pick, lambda s, t: False
    ths = {k: threading.Thread(target=r2.merge_task, name=k, args=({"merge_train_max": 4}, st, {"id": k})) for k in "AB"}
    with contextlib.redirect_stdout(io.StringIO()):
        with r2.MERGE_LOCK:
            for th in ths.values():
                th.start()
            end = time.time() + 10
            while len(r2.MERGE_WAIT) < 2 and time.time() < end:
                time.sleep(0.01)
        assert second.wait(10), "the second train never began"
        other = ths["B" if driver[0] == "A" else "A"]
        other.join(6)
        left = not other.is_alive()
        st["tasks"][driver[0]]["held"] = True           # held while its train is tested: it stays in that train
        time.sleep(1.5)
        kept = driver[0] in r2.MERGE_WAIT
        gate.set()
        for th in ths.values():
            th.join(10)
    assert left, "the settled task's thread waits for the next train"
    assert kept and not r2.MERGE_WAIT and not r2.MERGE_LOCK.locked()


@test
def T119_slow_tests_go_to_github_from_pushed_commits_only_and_only_passes_count():
    # Gabriel 12-22: tests offloaded to GitHub as far as it speeds the run up. Same lists as Winder; the two and this
    # PC never run a file of a list at the same time.
    import contextlib, inspect, io, types
    names = {f"tests/test_{c}.py": c != "b" for c in "abcdefg"}
    A, B, C, D, E, F, G = sorted(names)
    sha, pushed = "abc1234567" + "0" * 30, [False]
    st = {"tasks": {}, "full_bg": {}, "post_merge": [{"sha": sha, "ids": ["P"], "files": sorted(names), "marker": "", "t": "x"}]}
    r2, runs, head = bg_unit("t119", names, st)
    r2.save_state_unlocked = lambda s: None
    r2.git_out = lambda cwd, *a: (0 if pushed[0] or a[0] != "merge-base" else 1, "")
    off = dict(BG_S, winder_ssh_config="x", winder_away_file="", gh_suite_min_files=5)
    cfg = dict(off, gh_suite=True)
    real = r2.coord_module("gh_tests")
    assert real and real.NOT_THERE and all(real.FILE_RE.fullmatch(f) for f in real.NOT_THERE), "gh_tests.py changed"
    rows, err = real.run_batch(".", sha, ["px2_twin/effort"], "b")       # a folder in a task's tests: no request, no lost batch (12-23)
    assert [(r["file"], r["v"]) for r in rows] == [("px2_twin/effort", "none")] and not err, (rows, err)
    sent, on_winder, during, answer = [], [], [], [None]

    def winder(c, sha_, files, marker, extra, limits, shards, stop, note):
        on_winder.append(list(files))
        return [], ""

    def github(*a, **kw):
        inspect.signature(real.run_batch).bind(*a, **kw)        # the call fits the real tool
        sent.append((a[1], list(a[2]), a[3], kw["tool"]))
        during.append(r2.bg_full_step(cfg, st))                 # here: G alone is free, GitHub cannot run it
        r2.winder_suite_step(cfg, st, ev)
        return answer[0]
    fake = {"gh_tests": types.SimpleNamespace(run_batch=github, NOT_THERE={G: "why"}), "winder_suite": types.SimpleNamespace(run_batch=winder)}
    r2.coord_module = fake.get
    ev, out = r2.threading.Event(), io.StringIO()
    with contextlib.redirect_stdout(out):
        assert r2.winder_pick(cfg, st)[2][0] == G and r2.winder_pick(off, st)[2][0] == A, "Winder first takes what GitHub cannot"
        assert r2.gh_suite_step(cfg, st, ev) == "idle" and not sent, "a commit not on origin/main was sent"
        pushed[0] = True
        assert r2.gh_suite_step(dict(cfg, gh_suite_min_files=7), st, ev) == "idle" and not sent, "too few files: not worth it"
        r2.WINDER_NOW.update(key=r2.winder_key(st, st["post_merge"][0]), files={F})
        answer[0] = [{"file": f, "v": v, "why": "x"} for f, v in ((A, "pass"), (B, "fail"), (C, "none"), (D, "pass"), (G, "pass"))], "1 file(s) without an answer"
        real_winder, r2.winder_suite_step = r2.winder_suite_step, lambda *a: "idle"     # Winder is busy with F
        assert r2.gh_suite_step(cfg, st, ev) == "ran"
        r2.WINDER_NOW.clear()
        r2.winder_suite_step = real_winder
        assert sent == [(sha, [A, B, C, D, E], "gh-tests/slow", "origin/main")], sent
        assert during == ["ran"] and runs == [[G]], (during, runs)
        assert not st.get("main_red") and not r2.GH_NOW, "GitHub marked main red"
        w = st["winder_suite"][r2.winder_key(st, st["post_merge"][0])]
        assert w["ok"] == [A, D] and w["tried"] == [A, B, C, D] and w["gh_none"] == [E], w
        assert sorted(st["winder_unsettled"]) == [B, C], st["winder_unsettled"]
        answer[0] = [{"file": F, "v": "pass"}], ""
        assert r2.gh_suite_step(dict(cfg, gh_suite_min_files=1), st, ev) == "ran" and sent[-1][1] == [F], sent
        while st.get("post_merge") or st.get("winder_unsettled"):
            assert r2.bg_full_step(cfg, st) == "ran"
        assert st["main_red"] == [B], (runs, st.get("main_red"))
        assert not {A, D, F} & {f for r in runs for f in r}, "a pass on GitHub ran here again"
        st["post_merge"] = [{"sha": sha, "ids": ["Q"], "files": [A, C, D, E, F], "marker": "", "t": "x"}]
        answer[0] = [], "GitHub does not answer (403)"
        assert r2.gh_suite_step(cfg, st, ev) == "error" and not r2.GH_NOW
        assert r2.winder_left(st, r2.winder_key(st, st["post_merge"][0]), [A, C]) == [A, C], "no answer changes nothing"
    kept = [json.loads(ln) for ln in open(os.path.join(r2.STATE, "gh_suite.jsonl"), encoding="utf-8")]
    assert [r["v"] for r in kept][:4] == ["pass", "fail", "none", "pass"], kept


@test
def T111_a_task_with_a_stop_line_parks_above_it_instead_of_going_to_audit():
    # Pilot 12-21: TENSIONER-RESOLVE's spec said park above u 0.85; it ended ready with a row at 0.85-1.02 and no
    # card reached the coordinator. Now QUEUE.json stop_above_u + the block's worst_u park it with a card.
    plan = {"A.builder": [W("a.txt") | {"worst_u": 1.02}], "B.builder": [W("b.txt") | {"worst_u": 0.76}],
            "C.builder": [W("c.txt")], "D.builder": [W("d.txt")]}
    c = Ctx("t111", [task("A", stop_above_u=0.85), task("B", stop_above_u=0.85), task("C", stop_above_u=0.85), task("D")], plan)
    c.run("run", "--workers", "2", "--skip-preflight")
    assert c.st() == {"A": "needs_human", "B": "done", "C": "needs_human", "D": "done"}, c.st()
    s = c.state()
    assert "worst u 1.02, above the task's stop line u 0.85" in s["A"]["decision_card"]["question"], s["A"]
    assert "no number in worst_u" in s["C"]["decision_card"]["question"], s["C"]
    assert s["A"]["park_from"] == "needs_audit" and not c.calls("A", "auditor"), "it went on to the audit"
    assert all(x["stop_line"] for x in c.calls("A", "builder")) and not any(x["stop_line"] for x in c.calls("D", "builder"))
    r2, _ = fast_unit("t111_u")
    errs = r2.check_schedule_fields({"id": "X", "stop_above_u": "0.85"})
    assert errs and "stop_above_u" in errs[0], errs
    assert not r2.check_schedule_fields({"id": "X", "stop_above_u": 0.85})

@test
def T112_status_prints_on_a_cp1252_console():
    # Pilot 12-21: `run2.py status` crashed on non-ASCII text unless PYTHONIOENCODING was set
    c = Ctx("t112", [task("A", title="Tensioner \u2192 u \u2264 0.85 \u2713")], {})
    base_env = c.env
    c.env = lambda: dict(base_env(), PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
    rc, out = c.run("status")
    assert rc == 0 and "Tensioner" in out and "Traceback" not in out, out[-800:]

@test
def TPD_the_build_cache_pruner_keeps_or_drops_a_build_key_with_all_its_files():
    # Audit P-D 12-21: the old pruner kept the 20 newest *.json, toy packs included, and evicted main's p2_sized build
    # while its packs stayed. Now whole keys go, newest kept, main's keys and keys being built never; answers/ by age.
    r2, d = fast_unit("tpd")
    b = os.path.join(d, "cache")
    os.makedirs(os.path.join(b, "answers"))
    now = time.time()

    def mk(fn, age_s):
        fp = os.path.join(b, fn)
        open(fp, "w").write("{}")
        os.utime(fp, (now - age_s, now - age_s))
        return fp

    k = {n: (c * 24) for n, c in (("new", "a"), ("old", "b"), ("main", "c"), ("busy", "d"), ("older", "e"))}
    for n, age in (("new", 10), ("old", 500), ("main", 9000), ("busy", 8000), ("older", 7000)):
        mk(f"p2_sized_{k[n]}.json", age)
        for part in ("cocking", "lever"):
            mk(f"p2_sized_{k[n]}_toy_{part}_1.json", age - 5)
        mk(f"p2_sized_{k[n]}{'0' * 40}_ring_table_1.pkl", age)
    mk(f"p2_sized_{k['busy']}.json.claim", 60)
    mk("p2_sized_" + "f" * 24 + ".123.tmp", 4000)          # a stale temp file of a crashed write
    old_ans, new_ans = mk(os.path.join("answers", "p2_sized_x.json"), 3 * 86400), mk(os.path.join("answers", "p2_sized_y.json"), 60)
    r2.prune_build_cache(b, 2, protect={k["main"]})
    left = sorted(os.listdir(b))
    for n, kept in (("new", True), ("old", True), ("main", True), ("busy", True), ("older", False)):
        files = [f for f in left if f.startswith(f"p2_sized_{k[n]}")]
        assert (len(files) >= 4) if kept else not files, (n, files, left)
    assert not any(f.endswith(".tmp") for f in left), left
    assert not os.path.exists(old_ans) and os.path.exists(new_ans)


@test
def T120_the_solidworks_probe_reads_the_revision_with_and_without_the_com_wrappers():
    """12-23 17:59 and 18:05: pywin32's cache index was empty, RevisionNumber came back as a string, and the run and
    the watchdog took a healthy SolidWorks for dead."""
    import contextlib
    import importlib.util
    import io
    import types
    codes = []
    for name, path in (("run2_t120", os.path.join(KIT, "run2.py")), ("wd_t120", os.path.join(KIT, "coord", "sw_watchdog.py"))):
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod          # a dataclass looks its module up there
        spec.loader.exec_module(mod)
        if name == "run2_t120":
            codes.append(mod.SW_PROBE)
        else:
            mod._run = lambda cmd, **_kw: (codes.append(cmd[2]), types.SimpleNamespace(returncode=0, stdout="33"))[1]
            assert mod.com_probe("py")
    assert len(codes) == 2
    old = {k: sys.modules.get(k) for k in ("win32com", "win32com.client")}
    try:
        for rev in ("33.5.0", lambda: "33.5.0"):
            pkg, cl = types.ModuleType("win32com"), types.ModuleType("win32com.client")
            cl.GetActiveObject = lambda _n, rev=rev: types.SimpleNamespace(RevisionNumber=rev)
            pkg.client = cl
            sys.modules.update({"win32com": pkg, "win32com.client": cl})
            for c in codes:
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    exec(c, {})
                assert out.getvalue().strip() == "33.5.0", (c, out.getvalue())

        def only_2025(n):                # 12-31: 2027 beside it took the plain name, a running 2025 is only found as .33
            if n != "SldWorks.Application.33":
                raise OSError("Operation unavailable")
            return types.SimpleNamespace(RevisionNumber="33.5.0")
        cl.GetActiveObject = only_2025
        for c in codes:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                exec(c, {})
            assert out.getvalue().strip() == "33.5.0", (c, out.getvalue())
    finally:
        for k, v in old.items():
            sys.modules.pop(k, None) if v is None else sys.modules.__setitem__(k, v)


@test
def T121_solidworks_that_answers_just_after_the_limit_does_not_park_the_task():
    # 12-23 18:05: it came up after the 240 s limit and the task was parked.
    from types import SimpleNamespace
    r2, _ = fast_unit("t121")
    clock, started, killed = [0.0], [], []

    class Clock:
        time = staticmethod(lambda: clock[0])
        sleep = staticmethod(lambda s: clock.__setitem__(0, clock[0] + s))
    answers_at, alive_ = [250.0], [True]

    def run(cmd, **_kw):
        joined = " ".join(str(x) for x in cmd)
        if "taskkill" in joined:
            killed.append(cmd)
        if "RevisionNumber" in joined:
            up = clock[0] >= answers_at[0]
            return SimpleNamespace(returncode=0 if up else 1, stdout="33.5.0" if up else "", stderr="")
        return SimpleNamespace(returncode=0, stdout="SLDWORKS.exe 1" if alive_[0] else "INFO: No tasks", stderr="")
    real = r2.subprocess, r2.time, r2.os.path.isfile
    r2.time, r2.say = Clock, lambda *_a: None
    r2.subprocess = SimpleNamespace(run=run, Popen=lambda cmd, **_kw: started.append(cmd))
    r2.os.path.isfile = lambda p: str(p).endswith("sw.exe")
    try:
        cfg = {"sw_exe": "sw.exe", "sw_python": "py", "sw_start_timeout_s": 240, "sw_start_again_s": 240, "cad_dir": ""}
        assert r2.ensure_solidworks(cfg) == (True, "33.5.0") and len(started) == 1 and len(killed) == 1, (started, killed)
        clock[0], alive_[0] = 0.0, False            # it died meanwhile: started once more, no second kill
        assert r2.ensure_solidworks(cfg)[0] and len(started) == 3 and len(killed) == 2, (started, killed)
        clock[0], answers_at[0] = 0.0, 1e9          # never: still parked, and in bounded time
        assert not r2.ensure_solidworks(cfg)[0] and clock[0] < 500, clock
    finally:
        r2.subprocess, r2.time, r2.os.path.isfile = real


@test
def T122_a_train_waits_a_little_for_tasks_that_become_ready_and_never_when_one_is_urgent():
    # 12-23 11:38: six released tasks, the first one's merge left alone after 0 s.
    import contextlib, io, threading
    r2, _ = fast_unit("t122")
    now, T = 1000.0, [{"id": k} for k in "ABC"]
    cfg, arr, no = {"merge_gather_s": 120, "merge_train_max": 3}, {"A": 940.0, "B": 990.0}, lambda t: False
    assert r2.gather_left(T[:2], arr, cfg, now, no) == 60.0, "counted from the oldest, so nobody waits longer than that"
    assert r2.gather_left(T[:1], {"A": 800.0}, cfg, now, no) == 0.0
    assert r2.gather_left(T, arr, cfg, now, no) == 0.0, "a full train goes"
    assert r2.gather_left(T[:1], arr, dict(cfg, merge_train_max=1), now, no) == 0.0
    assert r2.gather_left(T[:1], arr, dict(cfg, merge_gather_s=0), now, no) == 0.0
    assert r2.gather_left(T[:1], arr, cfg, now, lambda t: True) == 0.0, "a docs-only task goes alone anyway"
    r2.RANK["B"] = (1.0, 0)
    assert r2.gather_left(T[:2], arr, cfg, now, no) == 0.0, "an urgent task waits for nobody"
    r2.RANK.clear()
    soon = lambda **ts: r2.may_join({"tasks": {"A": {"status": "merge_queue"}, "B": ts}}, T[:1], now, 120)
    assert soon(status="auditing") == soon(status="testing") == soon(status="merge_queue") == ["B"]
    assert soon(status="merge_retry", retry_after=now + 60) == ["B"] and not soon(status="merge_retry", retry_after=now + 600)
    assert not (soon(status="doing") or soon(status="done") or soon(status="auditing", held=True)), "nobody can come: no wait"
    st = {"tasks": {k: {"status": "merge_queue", "held": False} for k in "AB"}}
    trains = []
    r2.merge_train = lambda s, st_, tasks: (trains.append(sorted(t["id"] for t in tasks)), [t["id"] for t in tasks])[1]
    r2.task_docs_only = lambda s, t: False
    with contextlib.redirect_stdout(io.StringIO()):
        ths = [threading.Thread(target=r2.merge_task, args=(dict(cfg, merge_gather_s=4), st, {"id": k})) for k in "AB"]
        ths[0].start()
        time.sleep(1.5)
        ths[1].start()
        for th in ths:
            th.join(20)
    assert trains == [["A", "B"]] and not r2.MERGE_ARRIVED and not r2.MERGE_LOCK.locked(), trains
    st["tasks"]["B"]["status"], t0 = "doing", time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        r2.merge_task(dict(cfg, merge_gather_s=30), st, {"id": "A"})
    assert trains[1:] == [["A"]] and time.time() - t0 < 10, "a lone merge waited although nobody could join it"


@test
def T123_after_a_failed_merge_run_its_red_files_run_first_and_a_pass_still_needs_the_whole_set():
    c = Ctx("t123", [task("A", tests="")], {"A.builder": [W("bad.txt"), W("more.txt"), W("fixed.txt")]}, merge_quick_marker="not slow")
    with open(os.path.join(c.main, "tests", "test_full_only.py"), "w", newline="\n") as f:
        f.write("import os\ndef test_no_bad():\n    assert os.path.exists('fixed.txt') or not os.path.exists('bad.txt')\n")
    slow_suite(c, 1)
    git(c.main, "add", "-A"); git(c.main, "commit", "-qm", "suite")
    c.run("run", "--workers", "1", "--skip-preflight")
    assert c.state()["A"]["status"] == "needs_human" and c.state()["A"]["merge_red"] == ["tests/test_full_only.py"], c.state()["A"]
    assert suite_runs(c) == 1, f"the second merge failed on the red file alone, without the whole set: {suite_runs(c)}"
    card = c.state()["A"]["decision_card"]["recommendation"]
    assert "affected suite" in card and "full suite" in card, f"the card must also name the last whole run: {card}"
    assert "bad.txt" not in c.on_main()
    c.run("reopen", "A", "--note", "fix it")
    rc, out = c.run("run", "--workers", "1", "--skip-preflight")
    assert c.st() == {"A": "done"} and c.state()["A"]["merge_red"] == [], (c.st(), out[-900:])
    assert "failed last time run first: tests/test_full_only.py" in out, out[-900:]
    assert suite_runs(c) == 2, f"a pass of the red file must not replace the whole set: {suite_runs(c)}"


@test
def T124_a_restart_frees_the_branches_the_killed_run_left_in_its_slots():
    # 12-23: tasks sent to another slot than before the crash parked as "Worktree error" (w1, w3, w4).
    c = Ctx("t124", [task("A"), task("B")], {"A.builder": [W("a.txt")], "B.builder": [W("b.txt")]})
    for i, k in ((1, "B"), (2, "A")):       # the other way round than the dispatch gives them out
        wt = os.path.join(c.root, "wt2", f"w{i}")
        git(c.main, "worktree", "add", "-q", "-b", f"run2/{k}", wt, "main")
        open(os.path.join(wt, f"left_{k}.txt"), "w").write("not committed when the run died\n")
    rc, out = c.run("run", "--workers", "2")
    assert c.st() == {"A": "done", "B": "done"}, (c.st(), out[-900:])
    assert "restart: w1 let go of run2/B" in out and "restart: w2 let go of run2/A" in out, out[-900:]
    assert {"left_A.txt", "left_B.txt"} <= c.on_main(), "uncommitted work of the killed session was lost"


@test
def T125_needs_sw_none_frees_the_lane_at_the_reload_and_nothing_else_changes():
    # 12-23: CAM-FLOW was changed to needs_sw none while it ran and held SolidWorks 20 minutes more.
    r2, _ = fast_unit("t125")
    r2.QUEUE_PATH = os.path.join(r2.MAIN, "QUEUE.json")
    a = task("A", needs_sw=True)
    st = r2.with_tasks({}, [a])
    st["tasks"]["A"]["status"] = "doing"
    active = {"A": (None, "w1")}
    Q = dict(r2.index_queue([a]), latest=None)
    assert r2.sw_users(Q["tasks"], st, active) == ["A"]
    Q["latest"] = [dict(a, needs_sw=False, title="new title")]
    r2.adopt_queue(st, Q, active)
    assert r2.sw_users(Q["tasks"], st, active) == [] and Q["tmap"]["A"]["title"] == "task A", Q["tmap"]["A"]
    assert a["needs_sw"] is True, "the running session keeps its own definition: the CAD checks after it still run"
    Q = dict(r2.index_queue([dict(a, needs_sw=False)]), latest=[a])
    r2.adopt_queue(st, Q, active)
    assert r2.sw_users(Q["tasks"], st, active) == [], "a lane is never taken in the middle of a session"


@test
def T126_a_hold_for_a_task_not_in_the_queue_yet_is_kept_until_it_arrives():
    c = Ctx("t126", [task("A")], {"A.builder": [W("a.txt")], "NEW.builder": [W("new.txt")]})
    rc, out = c.run("hold", "NEW", "--note", "wait for me")
    assert rc == 0 and "not in QUEUE.json yet" in out, out
    rc, out = c.run("done", "NEW")
    assert rc == 1 and "Unknown task" in out, "only a hold or a release may come early"
    c.run("run", "--workers", "1")                      # a whole run without it: still kept
    c.set_queue([task("A"), task("NEW")])
    rc, out = c.run("run", "--workers", "1")
    assert c.st() == {"A": "done", "NEW": "todo"} and c.state()["NEW"]["held"], (c.st(), out[-600:])
    c.run("release", "NEW")
    c.run("run", "--workers", "1")
    assert c.st()["NEW"] == "done", c.st()


@test
def T127_winder_starts_nothing_on_low_memory_and_tries_a_clean_copy_once():
    import importlib.util
    from types import SimpleNamespace
    spec = importlib.util.spec_from_file_location("ws_t127", os.path.join(KIT, "coord", "winder_suite.py"))
    ws = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ws)
    assert not ws.may_start(0, 3, 2.0, 4.0), "the first file started whatever the memory"
    assert ws.may_start(0, 3, 6.0, 4.0) and ws.may_start(2, 3, 6.0, 4.0) and not ws.may_start(3, 3, 60.0, 4.0)
    root = os.path.join(BASE, "t127")
    ws.REPO_W, ws.REPO_CLEAN = os.path.join(root, "repo"), os.path.join(root, "repo_clean")
    os.makedirs(ws.REPO_W)
    g = lambda where, *a: sh(["git", "-C", where, *a], root)
    git(ws.REPO_W, "init", "-q", "-b", "main", ".")
    git(ws.REPO_W, "-c", "user.name=s", "-c", "user.email=s@example.invalid", "commit", "-q", "--allow-empty", "-m", "one")
    sha = git(ws.REPO_W, "rev-parse", "HEAD")
    assert ws.check_out(g, sha) == (ws.REPO_W, "")
    open(os.path.join(ws.REPO_W, ".git", "index.lock"), "w").close()        # what a killed git leaves behind
    for _ in range(2):              # made the first time, reused the second
        assert ws.check_out(g, sha) == (ws.REPO_CLEAN, ""), ws.check_out(g, sha)
    assert git(ws.REPO_CLEAN, "rev-parse", "HEAD") == sha
    where, why = ws.check_out(g, "0" * 40)
    assert where == "" and "clean copy" in why, why


@test
def T128_the_selftest_leaves_no_process_and_no_zip_in_the_real_backup_folder():
    c = Ctx("t128", [], {})
    assert os.path.normcase(c.settings["cad_backup_dir"]).startswith(os.path.normcase(BASE))
    if os.name != "nt":
        return
    code = ("import importlib.util, subprocess, sys\n"
            f"s = importlib.util.spec_from_file_location('st', {os.path.abspath(__file__)!r}); m = importlib.util.module_from_spec(s)\n"
            "s.loader.exec_module(m); job = m.contain(); assert job\n"
            "p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'], creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,\n"
            "                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
            "print(p.pid, flush=True); sys.exit(7)\n")
    p = sh([PY, "-c", code], BASE, timeout=60)
    assert p.returncode == 7, (p.returncode, p.stderr[-400:])
    assert wait_for(lambda: not alive(int(p.stdout.split()[-1])), 10), "a child outlived the selftest"


@test
def T129_the_queue_lint_finds_a_key_written_twice_and_a_folder_given_as_a_test():
    root = os.path.join(BASE, "t129")
    os.makedirs(os.path.join(root, "tests"))
    open(os.path.join(root, "tests", "test_ok.py"), "w").write("")
    q = os.path.join(root, "QUEUE.json")

    def lint(text: str) -> tuple[int, str]:
        open(q, "w").write(text)
        p = sh([PY, os.path.join(KIT, "coord", "queue_lint.py"), "--queue", q, "--root", root, "--state", "none"], root)
        return p.returncode, p.stdout + p.stderr
    one = lambda t: json.dumps({"settings": {}, "tasks": [task("A", tests=t)]})
    assert lint(one("tests/test_ok.py"))[0] == 0, lint(one("tests/test_ok.py"))
    rc, out = lint(one("tests/test_ok.py").replace('"settings": {}', '"settings": {"workers_live": 3, "workers_live": 4}'))
    assert rc == 1 and 'duplicate_key: "workers_live"' in out, out
    rc, out = lint(one("tests/test_ok.py").replace('"tier": 2', '"tier": 2, "tier": 3'))
    assert rc == 1 and 'duplicate_key: "tier"' in out and "(task A)" in out, out
    for folder in ("tests", "tests/"):
        rc, out = lint(one("tests/test_ok.py " + folder))
        assert rc == 1 and "tests_folder: A" in out, out
    rc, out = lint(one("tests/test_ok.py").replace('"tier": 2', '"tier": 1, "audit": "full"'))
    assert rc == 1 and "tier1_audit: A" in out, out


@test
def T130_a_restart_leaves_a_slot_whose_session_is_alive_or_whose_files_cannot_be_committed():
    # freeing the branch of a session that outlived run2.py would let a second one build the same task beside it
    r2, d = fast_unit("t130")
    r2.WT_DIR = os.path.join(d, "wt2")
    git(r2.MAIN, "init", "-q", "-b", "main", ".")
    git(r2.MAIN, "config", "user.name", "s"); git(r2.MAIN, "config", "user.email", "s@example.invalid")
    git(r2.MAIN, "commit", "-q", "--allow-empty", "-m", "one")
    wt = {i: os.path.join(r2.WT_DIR, f"w{i}") for i in (1, 2, 3)}
    for i, p in wt.items():
        git(r2.MAIN, "worktree", "add", "-q", "-b", f"run2/T{i}", p, "main")
        open(os.path.join(p, "left.txt"), "w").write("not committed\n")
    lock = os.path.join(r2.MAIN, ".git", "worktrees", "w2", "index.lock")
    open(lock, "w").close()                                 # what a killed git leaves behind
    fake = os.path.join(d, "fake_claude.py")
    open(fake, "w").write("import time; time.sleep(120)\n")
    p = subprocess.Popen([PY, fake], cwd=wt[1], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        assert wait_for(lambda: r2.slot_sessions().get("w1"), 30), "the live session was not seen"
        out = r2.free_old_slots(True)
        assert p.poll() is None, "a live session was killed"
    finally:
        subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True) if os.name == "nt" else p.kill()
        p.wait(30)
    on = {i: git(w, "rev-parse", "--abbrev-ref", "HEAD") for i, w in wt.items()}
    assert on == {1: "run2/T1", 2: "run2/T2", 3: "HEAD"}, (on, out)
    assert "still alive" in out[0] and "could not be committed" in out[1] and out[2] == "w3 let go of run2/T3", out
    assert all(os.path.isfile(os.path.join(wt[i], "left.txt")) for i in (1, 2)), "uncommitted work was touched"
    assert "left.txt" in git(r2.MAIN, "ls-tree", "--name-only", "run2/T3"), "uncommitted work was lost"


@test
def T131_a_run_killed_from_outside_is_named_and_not_blamed_on_the_test():
    c = Ctx("t131", [task("A")], {})
    open(os.path.join(c.main, "run2", "run2.py"), "w").write("import os; os._exit(143)\n")
    try:
        c.run("run")
    except RuntimeError as exc:
        assert "killed from outside" in str(exc), exc
        return
    raise AssertionError("a run2.py that was killed passed for one that ended")


@test
def T132_the_number_of_the_shell_that_started_a_run_is_not_given_out_again():
    # Git Bash kills a tree by parent number alone; the run's own parent ends at once, so its number must stay taken
    if os.name != "nt":
        return
    import ctypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.restype = ctypes.c_void_p
    k.OpenProcess.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32]
    k.CloseHandle.argtypes = [ctypes.c_void_p]

    def taken(pid: int) -> bool:        # the ended process still exists for Windows: somebody holds a handle on it
        h = k.OpenProcess(0x1000, 0, pid)
        if h:
            k.CloseHandle(h)
        return bool(h)
    root = os.path.join(BASE, "t132")
    os.makedirs(root)
    hold = os.path.join(KIT, "coord", "hold_parent.ps1")
    for n, line in enumerate((f". '{hold}'; Hold-Parent", "'nothing held'")):
        said = os.path.join(root, f"said{n}.txt")
        child = os.path.join(root, f"child{n}.ps1")
        open(child, "w").write(f"{line} | Out-File -Encoding ascii '{said}.tmp'\nMove-Item '{said}.tmp' '{said}'\nStart-Sleep 60\n")
        # the starting shell: starts the child detached, waits until it has had its say, and ends
        code = ("import os, subprocess, sys, time\n"
                f"p = subprocess.Popen(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', {child!r}], creationflags=0x08000000,\n"
                "                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
                f"while not os.path.exists({said!r}): time.sleep(0.2)\n"
                "print(os.getpid(), p.pid, flush=True)\n")
        out = sh([getattr(sys, "_base_executable", PY), "-c", code], root, timeout=120).stdout.split()
        parent, pid = int(out[0]), int(out[1])
        try:
            time.sleep(1)
            assert taken(parent) == (n == 0), (n, open(said).read())
            assert n or f"parent {parent} held" in open(said).read(), open(said).read()
        finally:
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)


@test
def T133_a_submitted_task_that_is_still_held_is_said_by_submit_and_once_by_the_watch():
    # 12-30: submitted at 10:34 under their old hold, released at 11:22: nothing had said so
    import importlib.util
    c = Ctx("t133", [task("T", 3, "interactive"), task("OLD")], {})
    c.run("hold", "OLD", "--note", "waits for a decision")
    c.run("hold", "T", "--note", "built by hand")
    c.run("hand", "T")
    wt = os.path.join(c.root, "wt2", "hand_T")
    open(os.path.join(wt, "t.txt"), "w").write("by hand\n")
    git(wt, "add", "-A"); git(wt, "-c", "user.name=g", "-c", "user.email=g@example.invalid", "commit", "-qm", "by hand")
    rc, out = c.run("submit", "T")
    assert rc == 0 and out.count("still HELD (built by hand): release it too: run2.py release T") == 1, out
    st = c.state()
    assert st["T"]["status"] == "needs_audit" and st["T"]["held"] and st["OLD"]["held"], st      # no automatic release
    spec = importlib.util.spec_from_file_location("run_watch_t133", os.path.join(KIT, "coord", "run_watch.py"))
    rw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rw)
    seen, said = {}, {}
    assert rw.held_submitted(st, seen, said) == []                  # one reading: a release may follow the submit
    lines = rw.held_submitted(st, seen, said)
    assert len(lines) == 1 and lines[0].startswith("HELD_SUBMITTED T ") and "HELD_IDLE" not in lines[0], lines
    assert rw.held_submitted(st, seen, said) == [] and rw.held_submitted(st, dict(seen), dict(said)) == []
    st["T"]["held_at"] = "a later hold"
    assert rw.held_submitted(st, seen, said) == [] and len(rw.held_submitted(st, seen, said)) == 1
    st["T"].update(held_at="a drain", hold_note="land.py --drain: held while the coordinator lands x")
    assert rw.held_submitted(st, seen, said) == rw.held_submitted(st, seen, said) == []
    c.run("release", "T")
    rc, out = c.run("submit", "T")
    assert rc == 0 and "still HELD" not in out, out


@test
def T134_frozen_cad_list_is_read_live_and_a_missing_list_parks():
    """run2/frozen_cad.json (the trigger nut, 1 January 2027): same file passes, another file or no list is a change."""
    import hashlib, importlib.util
    spec = importlib.util.spec_from_file_location("run2_t134", os.path.join(KIT, "run2.py"))
    r2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r2)
    here, cad = os.path.join(BASE, "t134_run2"), os.path.join(BASE, "t134_cad")
    os.makedirs(here, exist_ok=True)
    os.makedirs(os.path.join(cad, "Components"), exist_ok=True)
    nut, r2.HERE = os.path.join(cad, "Components", "NutV2.SLDPRT"), here
    open(nut, "wb").write(b"old")
    s = dict(r2.DEFAULTS, cad_dir=cad)
    assert r2.frozen_cad_changed(s), "no list must count as a change"
    write = lambda data: open(os.path.join(here, "frozen_cad.json"), "w").write(json.dumps({"Components/NutV2.SLDPRT": hashlib.sha256(data).hexdigest()}))
    write(b"old")
    assert r2.frozen_cad_changed(s) == []
    open(nut, "wb").write(b"new")
    assert r2.frozen_cad_changed(s), "another file must be seen"
    write(b"new")
    assert r2.frozen_cad_changed(s) == [], "the list is read at every check"


def main() -> int:
    job = contain()         # noqa: F841 - held open until this process ends
    for k in [k for k in os.environ if k.startswith("PX2_")]:       # started from a worker session, it would inherit
        del os.environ[k]                                           # the live run's settings (T75 failed on one)
    want =[a.upper() for a in sys.argv[1:]]
    failed = []
    for fn in TESTS:
        if want and fn.__name__.split("_")[0] not in want:      # T10 is not T100
            continue
        t0 = time.time()
        try:
            fn()
            print(f"PASS  {fn.__name__}  ({time.time() - t0:.0f} s)", flush=True)
        except Exception as exc:
            failed.append(fn.__name__)
            print(f"FAIL  {fn.__name__}  ({time.time() - t0:.0f} s)\n      {type(exc).__name__}: {str(exc)[:700]}", flush=True)
    print(f"\n{len(TESTS) - len(failed) if not want else '-'} / {len(TESTS)} passed. Scratch folder: {BASE}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
