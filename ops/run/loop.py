#!/usr/bin/env python3
"""loop.py: one PX2 loop (lane worker, auditor or supervisor). No AI in here.

Each iteration starts one fresh headless Claude Code session for one task and waits for it.
Normally started by ensure_loops.py, not by hand:

    python loop.py --name TRIG

Stops after the current run when <ROOT>/STOP exists; kills the run when <ROOT>/STOP_NOW exists.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True  # no __pycache__ inside the git clone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import px2ops as ops  # noqa: E402

ROOT, MAIN, RUN = ops.ROOT, ops.MAIN, ops.RUN
HELPER = os.path.join(HERE, "px2ops.py")


def log(name: str, msg: str) -> None:
    line = f"{ops.now()} [{name}] {msg}"
    print(line, flush=True)


def cfg() -> dict:
    with open(os.path.join(HERE, "pcs.json"), encoding="utf-8") as f:
        return json.load(f)


def my_def(name: str) -> dict:
    c = cfg()
    for d in c["pcs"].get(ops.pc_name(), {}).get("loops", []):
        if d["name"] == name:
            return d
    raise SystemExit(f"loop {name} is not defined for PC {ops.pc_name()} in pcs.json")


def helper(*args: str, cwd: str | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ, PX2_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, HELPER, *args], cwd=cwd or ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env)


def hb(name: str, phase: str, task: str = "", child: int | None = None) -> None:
    os.makedirs(RUN, exist_ok=True)
    tmp = os.path.join(RUN, name + ".hb.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"name": name, "time": ops.now(), "epoch": time.time(), "pid": os.getpid(), "child": child,
                   "phase": phase, "task": task}, f)
    for _ in range(3):  # on Windows a reader holding the file makes the replace fail; a missed heartbeat is harmless
        try:
            os.replace(tmp, os.path.join(RUN, name + ".hb"))
            return
        except OSError:
            time.sleep(0.1)


def stop_requested() -> bool:
    return os.path.exists(os.path.join(ROOT, "STOP")) or os.path.exists(os.path.join(ROOT, "STOP_NOW"))


def nap(name: str, seconds: float, phase: str = "idle") -> None:
    t_end = time.time() + seconds
    while time.time() < t_end and not stop_requested():
        hb(name, phase)
        time.sleep(min(20, max(0.2, t_end - time.time())))


def kill_tree(p: subprocess.Popen) -> None:
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
        else:
            os.killpg(os.getpgid(p.pid), signal.SIGKILL)
    except Exception:
        pass


def pick_model(name: str, task_def: dict | None = None, state: dict | None = None) -> str | None:
    """Model tier for a session: the task's, else the loop's, else the default. Rework after a failed audit goes to the top tier."""
    s = cfg()["settings"]
    tier = (task_def or {}).get("model") or my_def(name).get("model") or s.get("default_model")
    if state and state.get("audits", 0) >= 1 and s.get("escalate_to"):
        tier = s["escalate_to"]
    return (s.get("models") or {}).get(tier, tier)


def run_claude(name: str, task: str, prompt: str, cwd: str, add_dirs: list[str], timeout_s: float,
               model: str | None = None) -> tuple[int, dict]:
    """Start one headless session and wait. Returns (exit code, parsed result or {})."""
    s = cfg()["settings"]
    exe = shutil.which(s.get("claude_exe") or "claude")
    if not exe:
        log(name, "claude executable not found on PATH")
        return 127, {}
    cmd = [exe, "-p", prompt] + list(s["claude_args"])
    model = model or pick_model(name)
    if model:
        cmd += ["--model", model]
    for d in add_dirs:
        if d and os.path.isdir(d):
            cmd += ["--add-dir", d]
    logdir = os.path.join(ROOT, "logs", name)
    os.makedirs(logdir, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    out_path = os.path.join(logdir, f"{stamp}_{task or 'tick'}.json")
    env = dict(os.environ, PX2_ROOT=ROOT, PX2_NAME=name, PYTHONUTF8="1")
    kw = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    t0 = time.time()
    with open(out_path, "w", encoding="utf-8") as fo, open(out_path + ".err", "w", encoding="utf-8") as fe:
        p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=fo, stderr=fe, env=env, **kw)
        why = ""
        try:
            while p.poll() is None:
                hb(name, "running", task, p.pid)
                if os.path.exists(os.path.join(ROOT, "STOP_NOW")):
                    why = "STOP_NOW"
                elif time.time() - t0 > timeout_s:
                    why = f"timeout after {int(timeout_s)} s"
                if why:
                    kill_tree(p)
                    p.wait(timeout=60)
                    break
                time.sleep(15)
        finally:
            if p.poll() is None:  # the loop is being interrupted: never leave a session running without its loop
                kill_tree(p)
    rc = p.returncode if not why else 124
    res: dict = {}
    try:
        with open(out_path, encoding="utf-8", errors="replace") as f:
            txt = f.read().strip()
        res = json.loads(txt) if txt.startswith("{") else json.loads(txt.splitlines()[-1])
    except Exception:
        pass
    denials = res.get("permission_denials") or []
    log(name, f"run {task or 'tick'} [{model or 'default model'}] ended rc={rc} {why} in {int(time.time() - t0)} s; error={res.get('is_error')} "
              f"denials={len(denials)} cost={res.get('total_cost_usd')}")
    if denials:
        with open(os.path.join(logdir, "denials.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": ops.now(), "task": task, "denials": denials}) + "\n")
    if res.get("is_error") and rc == 0:
        rc = 1
    return rc, res


# ---------------------------------------------------------------- clones

def g(args: list[str], cwd: str, check: bool = True):
    return ops.git(args, cwd=cwd, check=check)


def ensure_clone(name: str) -> str:
    d = os.path.join(ROOT, "wt", name)
    if not os.path.isdir(os.path.join(d, ".git")):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        url = g(["remote", "get-url", "origin"], MAIN).stdout.strip()
        g(["clone", url, d], ROOT)
    set_identity(d)
    return d


def set_identity(d: str) -> None:
    """Give the clone its own committer identity. These PCs have no global git identity, and a session's plain
    `git commit`, `git merge` or `git pull --rebase` fails without one."""
    who = f"px2-{ops.pc_name().lower()}"
    g(["config", "user.name", who], d, check=False)
    g(["config", "user.email", who + "@users.noreply.github.com"], d, check=False)


def stash_if_dirty(d: str, name: str) -> None:
    if g(["status", "--porcelain"], d).stdout.strip():
        g(["stash", "push", "-u", "-m", f"auto-stash by loop {name} {ops.now()}"], d, check=False)


def prep_lane_clone(name: str, task: str) -> tuple[str, str]:
    """Put the lane clone on branch task/<ID>. Uncommitted work on that same branch is kept (resume)."""
    d = ensure_clone(name)
    br = f"task/{task}"
    g(["fetch", "origin", "--prune"], d)
    cur = g(["rev-parse", "--abbrev-ref", "HEAD"], d).stdout.strip()
    if cur != br:
        stash_if_dirty(d, name)
        if g(["rev-parse", "--verify", "--quiet", f"origin/{br}"], d, check=False).returncode == 0:
            g(["checkout", "-B", br, f"origin/{br}"], d)
        else:
            g(["checkout", "-B", br, "origin/main"], d)
    merge_note = "up to date"
    if not g(["status", "--porcelain"], d).stdout.strip():
        m = g(["merge", "--no-edit", "origin/main"], d, check=False)
        if m.returncode != 0:
            g(["merge", "--abort"], d, check=False)
            merge_note = "CONFLICT: origin/main does not merge cleanly into this branch. Merge it yourself first."
    else:
        merge_note = "uncommitted work from an earlier session is present; origin/main was not merged"
    return d, merge_note


def paths_block(name: str, clone: str) -> dict:
    lc = ops.local_cfg()
    py = lc.get("python") or sys.executable
    return {"root": ROOT, "main_clone": MAIN, "your_clone": clone, "python": py,
            "helper": f'"{py}" "{HELPER}"', "onedrive_px2": lc.get("onedrive_px2", ""),
            "scratch": os.path.join(RUN, name + ".scratch"), "pc": ops.pc_name()}


def write_taskfile(name: str, obj: dict) -> str:
    os.makedirs(RUN, exist_ok=True)
    os.makedirs(os.path.join(RUN, name + ".scratch"), exist_ok=True)
    p = os.path.join(RUN, name + ".task.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
    return p


def P(*parts: str) -> str:
    return os.path.join(MAIN, "ops", "run", "prompts", *parts)


# ---------------------------------------------------------------- iterations

def lane_iter(name: str, d: dict) -> str:
    s = cfg()["settings"]
    lane = d["lane"]
    t = ops.next_for_lane(lane)
    if not t:
        return "idle"
    tid = t["id"]
    st = ops.state_of(tid)
    if st["state"] == "doing" and st.get("attempts", 0) >= s["max_attempts"]:
        helper("park", tid, f"{st['attempts']} sessions without a submission. Last note: {st.get('note', '')}", "--by", name)
        log(name, f"{tid} parked: stalled")
        return "worked"
    r = helper("start", tid, "--by", name)
    if r.returncode != 0:
        log(name, "start failed: " + r.stderr.strip()[-300:])
        return "error"
    clone, merge_note = prep_lane_clone(name, tid)
    audits = sorted(glob.glob(os.path.join(MAIN, "ops", "audits", tid + ".*.md")))
    tf = write_taskfile(name, {"role": "lane", "name": name, "lane": lane, "task": t, "state": ops.state_of(tid),
                               "branch": f"task/{tid}", "main_merge": merge_note, "audit_reports_to_answer": audits,
                               "wip_note": os.path.join(clone, "ops", "reports", tid + ".wip.md"),
                               "paths": paths_block(name, clone)})
    prompt = (f"You are the PX2 lane worker '{name}' on the PC '{ops.pc_name()}'. Nobody is available to answer questions. "
              f"Read these three files in full, in this order, then carry out the task they describe: "
              f"(1) {P('lane.md')} (2) {P('lanes', lane + '.md')} (3) {tf}")
    add = [MAIN, RUN, ops.local_cfg().get("onedrive_px2", "")]
    rc, _ = run_claude(name, tid, prompt, clone, add, d.get("timeout_s") or s["task_timeout_s"],
                       pick_model(name, t, ops.state_of(tid)))
    if rc == 0 and helper("sync").returncode == 0 and ops.state_of(tid)["state"] == "doing":
        helper("bump", tid, "--by", name)  # a normal end without a submission; errors and limits are not counted
    return "worked" if rc == 0 else "error"


def auditor_iter(name: str, d: dict) -> str:
    s = cfg()["settings"]
    args = ["claim-audit", "--name", name] + (["--cad"] if d.get("cad") else []) + (["--cad-only"] if d.get("cad_only") else [])
    r = helper(*args)
    if r.returncode != 0:
        log(name, "claim failed: " + r.stderr.strip()[-300:])
        return "error"
    picked = json.loads(r.stdout.strip() or "null")
    if not picked:
        return "idle"
    t, st = picked["task"], picked["state"]
    tid = t["id"]
    clone = ensure_clone(name)
    stash_if_dirty(clone, name)
    g(["fetch", "origin", "--prune"], clone)
    g(["checkout", "--detach", st["commit"]], clone)
    base = g(["merge-base", "HEAD", "origin/main"], clone).stdout.strip()
    report = os.path.join(RUN, f"{name}.audit.md")
    if os.path.exists(report):
        os.remove(report)
    tf = write_taskfile(name, {"role": "auditor", "name": name, "task": t, "state": st, "commit": st["commit"],
                               "base_commit": base, "diff_cmd": f"git diff {base[:12]} HEAD",
                               "earlier_audits": sorted(glob.glob(os.path.join(MAIN, "ops", "audits", tid + ".*.md"))),
                               "write_your_report_to": report, "paths": paths_block(name, clone)})
    prompt = (f"You are the PX2 auditor '{name}' on the PC '{ops.pc_name()}'. You did not do this work. Nobody is available to answer questions. "
              f"Read these files in full, in this order, then audit the task: "
              f"(1) {P('auditor.md')} (2) {os.path.join(MAIN, 'ops', 'AUDIT_STANDARD.md')} "
              f"(3) {os.path.join(MAIN, 'ops', 'NORTH_STAR.md')} (4) {tf}")
    add = [MAIN, RUN, ops.local_cfg().get("onedrive_px2", "")]
    rc, _ = run_claude(name, tid, prompt, clone, add, d.get("timeout_s") or s["audit_timeout_s"])
    ops_state = ops.state_of(tid) if helper("sync").returncode == 0 else {}
    if ops_state.get("state") == "auditing":
        helper("release", tid, "--by", name, "--note", "audit session ended without a verdict")
        log(name, f"{tid} released: no verdict")
        return "error"
    return "worked" if rc == 0 else "error"


def helper_with_hb(name: str, phase: str, *args: str) -> tuple[int, str]:
    """Run a long helper command (merge-audited runs the test suite) while keeping this loop's heartbeat fresh,
    so the watchdog never takes the loop for dead. Returns (exit code, combined output)."""
    env = dict(os.environ, PX2_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    os.makedirs(RUN, exist_ok=True)
    out_path = os.path.join(RUN, f"{name}.{phase}.out")
    with open(out_path, "w", encoding="utf-8") as fo:
        p = subprocess.Popen([sys.executable, HELPER, *args], cwd=ROOT, stdin=subprocess.DEVNULL, stdout=fo,
                             stderr=subprocess.STDOUT, env=env)
        try:
            while p.poll() is None:
                hb(name, phase)
                try:
                    p.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if p.poll() is None:
                kill_tree(p)
    try:
        with open(out_path, encoding="utf-8", errors="replace") as f:
            out = f.read().strip()
    except OSError:
        out = ""
    return p.returncode, out


def prep_sup_clone(name: str) -> str:
    """The supervisor's own clone, on main at origin/main. Its session never works in the main clone, where the
    helper pulls with rebase for every other loop on this PC."""
    d = ensure_clone(name)
    g(["rebase", "--abort"], d, check=False)
    g(["fetch", "origin", "--prune"], d)
    stash_if_dirty(d, name)  # leftovers of a tick that could not push are kept in the stash, never lost
    g(["checkout", "-B", "main", "origin/main"], d)
    g(["reset", "--hard", "origin/main"], d)
    return d


def commit_sup_clone(d: str) -> str:
    """Commit what the supervisor session changed under ops/ in its clone and push it to main."""
    g(["add", "-A", "ops"], d)
    if g(["diff", "--cached", "--quiet"], d, check=False).returncode == 0:
        return "nothing to commit"
    g(["commit", "-m", "supervisor tick"], d)
    last = ""
    for _ in range(6):
        r = g(["pull", "--rebase", "origin", "main"], d, check=False)
        if r.returncode != 0:
            g(["rebase", "--abort"], d, check=False)
            raise ops.OpsError("rebase conflict on the supervisor's ops files:\n" + (r.stdout + r.stderr)[-600:])
        r = g(["push", "origin", "HEAD:main"], d, check=False)
        if r.returncode == 0:
            return "pushed"
        last = r.stdout + r.stderr
        time.sleep(2)
    raise ops.OpsError("could not push the supervisor's ops commit:\n" + last[-600:])


def supervisor_iter(name: str, d: dict) -> str:
    s = cfg()["settings"]
    t0 = time.time()
    mrc, mout = helper_with_hb(name, "merge-audited", "merge-audited")
    log(name, f"merge-audited rc={mrc}: " + mout[-300:])
    hb(name, "preparing tick")
    sup_clone = prep_sup_clone(name)
    tf = write_taskfile(name, {"role": "supervisor", "name": name, "tick_started": ops.now(),
                               "merge_result": mout[-2000:],
                               "local_health_files": sorted(glob.glob(os.path.join(RUN, "*.hb"))),
                               "paths": paths_block(name, sup_clone)})
    prompt = (f"You are the PX2 supervisor on the PC '{ops.pc_name()}'. Gabriel is asleep and nobody else can decide. "
              f"Read these files in full, in this order, then do one supervisor tick: "
              f"(1) {os.path.join(sup_clone, 'ops', 'NORTH_STAR.md')} "
              f"(2) {os.path.join(sup_clone, 'ops', 'run', 'prompts', 'supervisor.md')} (3) {tf}")
    rc, _ = run_claude(name, "tick", prompt, sup_clone, [MAIN, RUN, ops.local_cfg().get("onedrive_px2", "")],
                       d.get("timeout_s") or s["sup_timeout_s"])
    hb(name, "committing tick")
    try:
        log(name, "tick commit: " + commit_sup_clone(sup_clone))
    except Exception as e:
        log(name, f"tick commit failed: {type(e).__name__}: {str(e)[-300:]}")
        helper("event", "blocker", "supervisor could not push its ops changes; see C:\\PX2work\\logs\\SUP\\loop.out")
    od = ops.local_cfg().get("onedrive_px2", "")
    src = os.path.join(sup_clone, "ops", "MORNING.md")
    if od and os.path.isdir(os.path.join(od, "Ops")) and os.path.exists(src):
        try:
            shutil.copyfile(src, os.path.join(od, "Ops", "MORNING.md"))
        except OSError:
            pass
    nap(name, max(0, s["sup_tick_s"] - (time.time() - t0)), "waiting for next tick")
    return "worked" if rc == 0 else "error"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--once", action="store_true", help="one iteration, then exit (for tests)")
    a = ap.parse_args()
    name = a.name
    d = my_def(name)
    fn = {"lane": lane_iter, "auditor": auditor_iter, "supervisor": supervisor_iter}[d["role"]]
    backoff = 0
    log(name, f"loop started, role {d['role']}, pc {ops.pc_name()}, root {ROOT}")
    set_identity(MAIN)
    while not stop_requested():
        hb(name, "sync")
        r = helper("sync")
        if r.returncode != 0:
            log(name, "sync failed: " + r.stderr.strip()[-300:])
            nap(name, 60, "sync failed")
            if a.once:
                break
            continue
        t_iter = time.time()
        try:
            d = my_def(name)
            outcome = fn(name, d)
        except Exception as e:  # a loop must not die on one bad iteration
            log(name, f"iteration error: {type(e).__name__}: {e}")
            outcome = "error"
        if a.once:
            break
        s = cfg()["settings"]
        if outcome == "idle":
            backoff = 0
            nap(name, s["idle_s"])
        elif outcome == "error":
            # A session that worked for minutes before failing (killed, crashed, timed out) is not a usage limit,
            # which fails in seconds: start again from the short backoff instead of inheriting a long one (drill D5).
            if time.time() - t_iter > 300:
                backoff = 0
            backoff = min(max(120, backoff * 2), 1800)
            log(name, f"backing off {backoff} s")
            nap(name, backoff, "backoff")
        else:
            backoff = 0
            nap(name, 5)
    hb(name, "stopped")
    log(name, "loop stopped")


if __name__ == "__main__":
    main()
