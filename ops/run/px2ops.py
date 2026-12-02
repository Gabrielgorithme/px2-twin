#!/usr/bin/env python3
"""px2ops: the only way loops and agents change PX2 ops state.

Standard library only. Works from any directory. All state lives in the
`main` clone under <ROOT>/main/ops and is pushed to GitHub after every change.

ROOT is C:\\PX2work on Windows (override with the PX2_ROOT environment variable).
Run `python px2ops.py -h` for the commands.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import shutil
import socket
import subprocess
import sys
import time

sys.dont_write_bytecode = True  # no __pycache__ inside the git clone

ROOT = os.environ.get("PX2_ROOT") or (r"C:\PX2work" if os.name == "nt" else os.path.expanduser("~/PX2work"))
MAIN = os.path.join(ROOT, "main")
OPS = os.path.join(MAIN, "ops")
LOCKS = os.path.join(ROOT, "locks")
RUN = os.path.join(ROOT, "run")

STATES = ["todo", "doing", "needs_audit", "auditing", "audited", "rework", "done", "parked"]
ALLOWED = {
    "todo": {"doing", "parked"},
    "doing": {"needs_audit", "audited", "parked", "doing"},
    "rework": {"doing", "parked"},
    "needs_audit": {"auditing", "parked"},
    "auditing": {"audited", "rework", "parked", "needs_audit"},
    "audited": {"done", "rework", "parked"},
    "done": set(),
    "parked": {"todo", "rework"},
}
MAX_AUDIT_FAILS = 3


class OpsError(Exception):
    pass


def now() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def local_cfg() -> dict:
    p = os.path.join(ROOT, "local.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


def pc_name() -> str:
    return local_cfg().get("pc") or socket.gethostname().upper()


def git(args: list[str], cwd: str = MAIN, check: bool = True) -> subprocess.CompletedProcess:
    ident = ["-c", f"user.name=px2-{pc_name().lower()}", "-c", f"user.email=px2-{pc_name().lower()}@users.noreply.github.com"]
    r = subprocess.run(["git"] + ident + args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise OpsError(f"git {' '.join(args)} failed in {cwd}:\n{r.stdout}\n{r.stderr}")
    return r


def pid_alive(pid) -> bool:
    """False only when we are sure the process is gone. Any doubt counts as alive."""
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return True
    if pid <= 0:
        return True
    if os.name == "nt":
        try:
            r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH", "/FO", "CSV"], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=30)
        except Exception:
            return True
        if r.returncode != 0:
            return True
        for line in r.stdout.splitlines():
            cells = [c.strip().strip('"') for c in line.split('","')]
            if len(cells) > 1 and cells[1] == str(pid):
                return True
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:
        return True
    return True


class Lock:
    """Cross-process lock on this PC, made with an atomic mkdir."""

    def __init__(self, name: str, wait_s: float = 600, stale_s: float = 1800):
        self.path = os.path.join(LOCKS, name + ".lock")
        self.wait_s, self.stale_s = wait_s, stale_s

    def _owner_pid(self):
        try:
            with open(os.path.join(self.path, "owner.json"), encoding="utf-8") as f:
                return json.load(f).get("pid")
        except (OSError, ValueError):
            return None  # being created or being removed: no opinion

    def _remove_stale(self) -> None:
        # rename first: it is atomic, so two waiters cannot both remove, and a fresh lock is not swept away
        gone = f"{self.path}.stale.{os.getpid()}.{int(time.time() * 1000)}"
        try:
            os.rename(self.path, gone)
        except OSError:
            return
        shutil.rmtree(gone, ignore_errors=True)

    def __enter__(self):
        os.makedirs(LOCKS, exist_ok=True)
        t0 = time.time()
        next_pid_check = 0.0
        while True:
            try:
                os.mkdir(self.path)
                with open(os.path.join(self.path, "owner.json"), "w", encoding="utf-8") as f:
                    json.dump({"pid": os.getpid(), "time": now()}, f)
                return self
            except FileExistsError:
                try:
                    age = time.time() - os.path.getmtime(self.path)
                except OSError:
                    continue
                if age > self.stale_s:
                    self._remove_stale()
                    continue
                if time.time() >= next_pid_check:
                    # the holder was killed (taskkill, closed window, crash): do not wait for the age limit
                    next_pid_check = time.time() + 5
                    pid = self._owner_pid()
                    if pid is not None and not pid_alive(pid) and self._owner_pid() == pid:
                        self._remove_stale()
                        continue
                if time.time() - t0 > self.wait_s:
                    raise OpsError(f"lock {self.path} held for more than {self.wait_s} s")
                time.sleep(0.5)

    def __exit__(self, *a):
        shutil.rmtree(self.path, ignore_errors=True)


# ---------------------------------------------------------------- ops channel

def _pull() -> None:
    r = git(["pull", "--rebase", "--autostash"], check=False)
    if r.returncode != 0:
        git(["rebase", "--abort"], check=False)
        out = r.stdout + r.stderr
        # an empty remote or no upstream yet is fine during bootstrap
        if "no tracking information" in out or "couldn't find remote ref" in out or "no such ref" in out.lower():
            return
        raise OpsError("pull failed in main clone:\n" + out)


def mutate(fn, msg: str) -> None:
    """Apply fn() on top of the latest remote state, commit only the paths it returns, push. Retries on a race."""
    with Lock("ops"):
        last = ""
        for _ in range(6):
            _pull()
            paths = fn() or []
            if not paths:
                return
            git(["add", "--"] + paths)
            if git(["diff", "--cached", "--quiet", "--"] + paths, check=False).returncode == 0:
                return
            git(["commit", "-m", msg, "--"] + paths)
            r = git(["push"], check=False)
            if r.returncode == 0:
                return
            last = r.stdout + r.stderr
            # lost a race: undo our commit and our file changes, then redo on the new state
            git(["reset", "--mixed", "HEAD~1"])
            for p in paths:
                if git(["ls-files", "--error-unmatch", p], check=False).returncode == 0:
                    git(["checkout", "--", p])
                else:
                    try:
                        os.remove(os.path.join(MAIN, p))
                    except OSError:
                        pass
            time.sleep(2)
        raise OpsError("could not push ops change after 6 tries:\n" + last)


def rel(*parts: str) -> str:
    return "/".join(("ops",) + parts)


def absp(relpath: str) -> str:
    return os.path.join(MAIN, *relpath.split("/"))


def write_json(relpath: str, obj) -> None:
    os.makedirs(os.path.dirname(absp(relpath)), exist_ok=True)
    with open(absp(relpath), "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def write_text(relpath: str, text: str, append: bool = False) -> None:
    os.makedirs(os.path.dirname(absp(relpath)), exist_ok=True)
    with open(absp(relpath), "a" if append else "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# ---------------------------------------------------------------- board and state

def board() -> dict:
    with open(absp(rel("BOARD.json")), encoding="utf-8") as f:
        return json.load(f)


def task_def(task: str) -> dict:
    for t in board()["tasks"]:
        if t["id"] == task:
            return t
    raise OpsError(f"unknown task {task}")


def state_of(task: str) -> dict:
    p = absp(rel("state", task + ".json"))
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {"task": task, "state": "todo", "audits": 0, "attempts": 0, "history": []}


def set_state(task: str, new: str, by: str, note: str = "", **extra) -> dict:
    """Validated state change, pushed. Returns the new state dict."""
    task_def(task)
    result = {}

    def fn():
        s = state_of(task)
        old = s["state"]
        if new not in ALLOWED[old]:
            raise OpsError(f"{task}: {old} -> {new} is not allowed")
        s.update(extra)
        s["state"], s["by"], s["time"], s["note"] = new, by, now(), note
        s.setdefault("history", []).append({"t": s["time"], "from": old, "to": new, "by": by, "note": note[:300]})
        s["history"] = s["history"][-30:]
        write_json(rel("state", task + ".json"), s)
        result.update(s)
        return [rel("state", task + ".json")]

    mutate(fn, f"state {task}: {new} ({by})")
    return result


def deps_done(t: dict) -> bool:
    return all(state_of(d)["state"] == "done" for d in t["deps"])


def next_for_lane(lane: str) -> dict | None:
    cands = []
    for i, t in enumerate(board()["tasks"]):
        if t["lane"] != lane:
            continue
        st = state_of(t["id"])["state"]
        if st in ("doing", "rework", "todo") and deps_done(t):
            cands.append(({"doing": 0, "rework": 1, "todo": 2}[st], t["priority"], i, t))
    cands.sort(key=lambda c: c[:3])
    return cands[0][3] if cands else None


def event(kind: str, text: str) -> None:
    line = json.dumps({"t": now(), "pc": pc_name(), "kind": kind, "text": text}, ensure_ascii=False) + "\n"
    relp = rel("health", f"events.{pc_name()}.jsonl")

    def fn():
        write_text(relp, line, append=True)
        return [relp]

    mutate(fn, f"event {kind}: {text[:60]}")


# ---------------------------------------------------------------- commands

def c_sync(a):
    with Lock("ops"):
        _pull()
    print("synced")


def _fresh() -> None:
    """Best-effort pull before a read command, so it never answers from a stale clone."""
    try:
        with Lock("ops"):
            _pull()
    except OpsError:
        pass


def c_next(a):
    _fresh()
    t = next_for_lane(a.lane)
    print(json.dumps(({"task": t, "state": state_of(t["id"])} if t else None), ensure_ascii=False))


def c_start(a):
    s = set_state(a.task, "doing", a.by, a.note or "", branch=f"task/{a.task}")
    print(json.dumps(s))


def c_force_done(a):
    """Bootstrap only: mark a setup task (lane OPS) done without the lane/audit/merge cycle."""
    if task_def(a.task)["lane"] != "OPS":
        raise OpsError("force-done is only for OPS (bootstrap) tasks")

    def fn():
        s = state_of(a.task)
        old_state = s["state"]
        s["state"], s["by"], s["time"], s["note"] = "done", a.by, now(), a.note or "done during bootstrap"
        s.setdefault("history", []).append({"t": s["time"], "from": old_state, "to": "done", "by": a.by, "note": s["note"][:300]})
        write_json(rel("state", a.task + ".json"), s)
        return [rel("state", a.task + ".json")]

    mutate(fn, f"state {a.task}: done (bootstrap)")
    print("done")


def c_bump(a):
    """Count one session that ended normally without submitting. The loop parks the task after too many."""
    s = state_of(a.task)
    if s["state"] == "doing":
        set_state(a.task, "doing", a.by, s.get("note", ""), attempts=s.get("attempts", 0) + 1)
    print("ok")


NOREPLY = "@users.noreply.github.com"


def known_pcs() -> set[str]:
    """PC names allowed in commit identities: the keys of ops/run/pcs.json, plus this PC."""
    names = {pc_name().lower()}
    try:
        with open(os.path.join(OPS, "run", "pcs.json"), encoding="utf-8") as f:
            names |= {k.lower() for k in json.load(f).get("pcs", {})}
    except (OSError, ValueError, AttributeError):
        pass  # unreadable: only this PC is accepted, which is stricter
    return names


def foreign_identities(cwd: str, rng: str) -> list[str]:
    """Commits in rng whose author or committer is not exactly px2-<pc> <px2-<pc>@users.noreply.github.com>
    for a PC in pcs.json (the repository is public). Each entry names the commit and the fields only,
    never the name or the address, so it can go into a state note."""
    ok = {f"px2-{p}" for p in known_pcs()}
    mails = {o + NOREPLY for o in ok}
    out = git(["log", "--format=%H%x00%an%x00%ae%x00%cn%x00%ce", rng, "--"], cwd=cwd).stdout
    bad = []
    for line in out.splitlines():
        sha, an, ae, cn, ce = (line.split("\x00") + [""] * 4)[:5]
        fields = []
        for role, n, e in (("author", an, ae), ("committer", cn, ce)):
            fields += [f"{role} name"] * (n not in ok) + [f"{role} e-mail"] * (e not in mails)
        if fields:
            bad.append(f"{sha[:10]} ({', '.join(fields)})")
    return bad


def identity_fix_cmd(who: str) -> str:
    """One git command, same text in PowerShell 5.1 and bash, that rewrites origin/main..HEAD under px2-<pc>.
    It changes identities only: trees, parents' content, messages and dates are kept, merges resolved by hand
    included (filter-branch replays nothing)."""
    env = " ".join(f"GIT_{r}_{k}={who}{sfx}" for r in ("AUTHOR", "COMMITTER") for k, sfx in (("NAME", ""), ("EMAIL", NOREPLY)))
    return f"git filter-branch -f --env-filter 'export {env}' origin/main..HEAD"


def c_submit(a):
    """Run from the lane clone, on branch task/<ID>, with everything committed."""
    cwd = os.getcwd()
    br = git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd).stdout.strip()
    if br != f"task/{a.task}":
        raise OpsError(f"submit must run on branch task/{a.task}; you are on {br}")
    if git(["status", "--porcelain"], cwd=cwd).stdout.strip():
        raise OpsError("uncommitted changes: commit your work before submitting")
    rep = os.path.join(cwd, "ops", "reports", a.task + ".md")
    if not os.path.exists(rep) or os.path.getsize(rep) < 200:
        raise OpsError(f"missing or empty report ops/reports/{a.task}.md on this branch")
    git(["fetch", "origin", "main"], cwd=cwd, check=False)
    bad = foreign_identities(cwd, "origin/main..HEAD")
    if bad:
        who = f"px2-{pc_name().lower()}"
        raise OpsError(
            f"nothing pushed: {len(bad)} commit(s) in origin/main..HEAD are not exactly px2-<pc> <px2-<pc>{NOREPLY}> "
            f"(public repository):\n  " + "\n  ".join(bad) + "\nFix, in this clone (identities only; trees, merges and dates kept):\n"
            f"  git config user.name {who}\n  git config user.email {who}{NOREPLY}\n  {identity_fix_cmd(who)}\n"
            f"Check, every field must read {who} or {who}{NOREPLY}:\n"
            f"  git log origin/main..HEAD --format=%an/%ae/%cn/%ce\n"
            f"Only if the branch was pushed before:\n  git push --force-with-lease origin HEAD:refs/heads/task/{a.task}\n"
            f"If the rewrite stops on an error it has changed nothing. To undo a finished rewrite:\n"
            f"  git reset --hard refs/original/refs/heads/task/{a.task}\n"
            f"then submit again. Do not write the old name or address anywhere.")
    git(["push", "origin", f"HEAD:refs/heads/task/{a.task}"], cwd=cwd)
    sha = git(["rev-parse", "HEAD"], cwd=cwd).stdout.strip()
    new = "needs_audit" if task_def(a.task)["needs_audit"] else "audited"
    set_state(a.task, new, a.by, a.note or "", commit=sha, branch=f"task/{a.task}", attempts=0)
    print(f"{a.task} submitted at {sha[:10]} -> {new}")


def c_claim_audit(a):
    """Pick the next task to audit and take it. CAD-lane work is audited only where SolidWorks is (--cad)."""
    picked = {}

    def fn():
        picked.clear()
        for t in sorted(board()["tasks"], key=lambda t: (not (a.cad and t["lane"] == "CAD"), t["priority"])):
            s = state_of(t["id"])
            mine_stale = s["state"] == "auditing" and s.get("auditor") == a.name
            if s["state"] != "needs_audit" and not mine_stale:
                continue
            if t["lane"] == "CAD" and not a.cad:
                continue
            if a.cad_only and t["lane"] != "CAD":
                continue
            if not mine_stale:
                old = s["state"]
                s["state"], s["by"], s["time"], s["auditor"] = "auditing", a.name, now(), a.name
                s.setdefault("history", []).append({"t": s["time"], "from": old, "to": "auditing", "by": a.name, "note": ""})
                write_json(rel("state", t["id"] + ".json"), s)
            picked.update({"task": t, "state": s})
            return [rel("state", t["id"] + ".json")]
        return []

    mutate(fn, f"audit claim ({a.name})")
    print(json.dumps(picked or None, ensure_ascii=False))


def c_release(a):
    set_state(a.task, "needs_audit", a.by, a.note or "released without a verdict")
    print("released")


def c_verdict(a):
    s = state_of(a.task)
    if s["state"] != "auditing":
        raise OpsError(f"{a.task} is {s['state']}, not auditing")
    if not os.path.exists(a.file) or os.path.getsize(a.file) < 200:
        raise OpsError("audit report file missing or empty")
    with open(a.file, encoding="utf-8") as f:
        text = f.read()
    n = s.get("audits", 0) + 1
    relp = rel("audits", f"{a.task}.{n}.md")

    def fn():
        write_text(relp, text)
        return [relp]

    mutate(fn, f"audit {a.task} #{n}: {a.verdict}")
    if a.verdict == "pass":
        set_state(a.task, "audited", a.by, f"audit #{n} pass", audits=n)
    elif a.verdict == "rework":
        if n >= MAX_AUDIT_FAILS:
            set_state(a.task, "parked", a.by, f"failed audit {n} times; see ops/audits/{a.task}.*.md", audits=n)
            event("blocker", f"{a.task} parked after {n} failed audits")
        else:
            set_state(a.task, "rework", a.by, f"audit #{n}: rework, see {relp}", audits=n)
    else:  # block
        set_state(a.task, "parked", a.by, f"audit #{n}: needs Gabriel, see {relp}", audits=n)
        event("blocker", f"{a.task} blocked by audit: needs Gabriel")
    print(f"{a.task}: audit #{n} {a.verdict}")


def c_park(a):
    relp = rel("parked", a.id + ".md")
    body = f"# {a.id}\n\n{now()} by {a.by}\n\n{a.text}\n"

    def fn():
        write_text(relp, body)
        return [relp]

    mutate(fn, f"parked {a.id}")
    try:
        task_def(a.id)
        is_task = True
    except OpsError:
        is_task = False
    if is_task:
        set_state(a.id, "parked", a.by, a.text[:300])
    event("blocker", f"parked {a.id}: {a.text[:120]}")
    print("parked")


def c_unpark(a):
    set_state(a.task, a.to, a.by, a.note or "unparked")
    print("unparked")


def _append_cmd(relp: str, line: str, msg: str):
    def fn():
        write_text(relp, line, append=True)
        return [relp]

    mutate(fn, msg)


def c_decision(a):
    _append_cmd(rel("decisions", a.lane + ".md"), f"- {now()} {a.text}\n", f"decision {a.lane}")
    print("logged")


def c_request(a):
    rid = f"{a.to}-{int(time.time())}"
    relp = rel("requests", rid + ".md")

    def fn():
        write_text(relp, f"# Request to {a.to}\n\n{now()} from {a.by}\n\n{a.text}\n")
        return [relp]

    mutate(fn, f"request to {a.to}")
    print(rid)


def c_gui(a):
    rid = f"gui-{int(time.time())}"
    relp = rel("gui_requests", rid + ".json")

    def fn():
        write_json(relp, {"id": rid, "time": now(), "by": a.by, "text": a.text, "status": "open"})
        return [relp]

    mutate(fn, "gui request")
    event("info", f"gui request {rid}: {a.text[:100]}")
    print(rid)


def c_gui_done(a):
    """Operator only: close a GUI request with what was done and seen. Pushed at once, nothing left dirty."""
    relp = rel("gui_requests", a.id + ".json")

    def fn():
        if not os.path.exists(absp(relp)):
            raise OpsError(f"unknown gui request {a.id}")
        with open(absp(relp), encoding="utf-8") as f:
            req = json.load(f)
        req["status"], req["result"], req["handled"], req["handled_by"] = a.status, a.result, now(), a.by
        write_json(relp, req)
        return [relp]

    mutate(fn, f"gui request {a.id}: {a.status}")
    event("info", f"gui request {a.id} {a.status}: {a.result[:100]}")
    print(f"{a.id}: {a.status}")


def c_event(a):
    event(a.kind, a.text)
    print("ok")


def c_commit_ops(a):
    """Commit whatever changed under ops/ in the main clone (supervisor edits) and push."""
    with Lock("ops"):
        git(["add", "-A", "ops"])
        if git(["diff", "--cached", "--quiet"], check=False).returncode == 0:
            print("nothing to commit")
            return
        git(["commit", "-m", a.msg])
        for _ in range(6):
            if git(["push"], check=False).returncode == 0:
                print("pushed")
                return
            r = git(["pull", "--rebase", "--autostash"], check=False)
            if r.returncode != 0:
                git(["rebase", "--abort"], check=False)
                raise OpsError("rebase conflict on ops files:\n" + r.stdout + r.stderr)
        raise OpsError("could not push ops commit")


def _merge_clone() -> str:
    """A separate clone used only for merging and testing, so the main clone never holds an unpushed merge."""
    d = os.path.join(ROOT, "merge")
    if not os.path.isdir(os.path.join(d, ".git")):
        url = git(["remote", "get-url", "origin"]).stdout.strip()
        git(["clone", url, d], cwd=ROOT)
    return d


def _record_validation(d: str, tid: str, sha: str) -> None:
    """CORE-05: fold the passed audit into data/validation.json inside the merge commit, so the registry
    follows main. Best effort: on any failure the file is left as it was (the sims the task changed then
    show as changed since their audit, the safe side) and an info event says so. The suite runs after."""
    if not os.path.exists(os.path.join(d, "px2_twin", "core", "validation.py")):
        return
    try:
        # seed: every task already done (self-healing); record: the task being merged (its state is still 'audited')
        for args in (["seed"], ["record", "--task", tid, "--commit", sha, "--at-merge"]):
            r = subprocess.run([sys.executable, "-m", "px2_twin.core.validation", *args], cwd=d, capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=600)
            if r.returncode != 0:
                raise OpsError((r.stdout + r.stderr)[-400:])
        if git(["status", "--porcelain", "--", "data/validation.json"], cwd=d).stdout.strip():
            git(["add", "--", "data/validation.json"], cwd=d)
            git(["commit", "--amend", "--no-edit"], cwd=d)
    except Exception as exc:  # never block a merge on the registry
        git(["checkout", "--", "data/validation.json"], cwd=d, check=False)
        try:
            event("info", f"validation registry not updated for {tid}: {exc}")
        except Exception:
            pass


def c_merge_audited(a):
    """Supervisor only. Merge every audited task into main, test, push. A red suite or a conflict sends it back."""
    merged = []
    for t in board()["tasks"]:
        tid = t["id"]
        s = state_of(tid)
        if s["state"] != "audited":
            continue
        sha = s.get("commit")
        if not sha:
            set_state(tid, "rework", "SUP", "audited without a commit: submit again")
            continue
        with Lock("merge", wait_s=7200, stale_s=7200):
            d = _merge_clone()
            outcome = ("rework", "could not push the merge; resubmit")
            timed_out = False
            tested = a.skip_tests
            for _ in range(4):
                git(["fetch", "origin"], cwd=d)
                git(["checkout", "-B", "main", "origin/main"], cwd=d)
                git(["reset", "--hard", "origin/main"], cwd=d)
                try:
                    bad = foreign_identities(d, f"origin/main..{sha}")
                except OpsError:
                    outcome = ("rework", f"commit {sha[:10]} not found on origin: push the branch and resubmit")
                    break
                if bad:
                    outcome = ("rework", f"not merged: commit(s) whose identity is not exactly px2-<pc> <px2-<pc>{NOREPLY}>: {', '.join(bad[:5])}. "
                                         "Rewrite them under the px2-<pc> identity (submit prints how) and resubmit")
                    break
                m = git(["merge", "--no-ff", "--no-edit", "-m", f"merge {tid} (audited)", sha], cwd=d, check=False)
                if m.returncode != 0:
                    git(["merge", "--abort"], cwd=d, check=False)
                    outcome = ("rework", "merge conflict with main: merge origin/main into your branch, resolve, resubmit")
                    break
                _record_validation(d, tid, sha)
                if not tested:
                    extra = os.path.join(d, "ops", "run", "requirements.extra.txt")
                    if os.path.exists(extra):
                        # packages a lane installed on its own PC: install them here before judging its tests
                        try:
                            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-warn-script-location", "-r", extra],
                                           cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
                        except Exception:
                            pass
                    cmd = local_cfg().get("test_cmd") or [sys.executable, "-m", "pytest", "-q"]
                    try:
                        r = subprocess.run(cmd, cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                           timeout=local_cfg().get("test_timeout_s", 1800))
                        ok, out = r.returncode == 0, (r.stdout + r.stderr)[-1500:]
                    except subprocess.TimeoutExpired:
                        timed_out = True
                        break
                    if not ok:
                        outcome = ("rework", "tests fail on main after merge:\n" + out)
                        break
                    tested = True
                if git(["push", "origin", "HEAD:main"], cwd=d, check=False).returncode == 0:
                    outcome = ("done", "merged into main")
                    break
                time.sleep(3)  # main moved (ops files from the other PC): redo the merge on top of it, no need to retest
        if timed_out:
            event("info", f"merge {tid}: test suite timed out; leaving in audited for next merge pass")
            break
        set_state(tid, outcome[0], "SUP", outcome[1])
        if outcome[0] == "done":
            merged.append(tid)
            event("milestone", f"{tid} done: {t['title']}")
        break
    print(json.dumps({"merged": merged}))


def c_status(a):
    _fresh()
    b = board()
    counts = {}
    rows = []
    for t in b["tasks"]:
        s = state_of(t["id"])
        counts[s["state"]] = counts.get(s["state"], 0) + 1
        if a.all or s["state"] not in ("todo", "done"):
            rows.append(f"{t['id']:9} {t['lane']:5} {s['state']:12} {s.get('by', ''):7} {s.get('time', '')[:16]}  {s.get('note', '')[:70]}")
    print("  ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print("\n".join(rows))


def c_show(a):
    _fresh()
    print(json.dumps({"task": task_def(a.task), "state": state_of(a.task)}, indent=1, ensure_ascii=False))


def c_lock(a):
    """Named resource lock on this PC (SolidWorks). acquire prints 'ok' or 'busy <holder>'."""
    p = os.path.join(LOCKS, a.resource + ".res")
    os.makedirs(LOCKS, exist_ok=True)
    if a.action == "release":
        try:
            os.remove(p)
        except OSError:
            pass
        print("released")
        return
    if os.path.exists(p):
        try:
            with open(p, encoding="utf-8") as f:
                cur = json.load(f)
        except (OSError, ValueError):
            cur = {}
        age = time.time() - os.path.getmtime(p)
        holder = cur.get("holder")
        # Stale after 3 h (a CAD session lasts up to 3 h and must not lose SolidWorks mid-edit), or as soon as
        # the holder's loop says its session is over: heartbeat phase not "running", or heartbeat older than 600 s.
        stale = age >= 10800
        hb_path = os.path.join(RUN, f"{holder}.hb")
        if not stale and holder and os.path.exists(hb_path):
            try:
                with open(hb_path, encoding="utf-8") as f:
                    h = json.load(f)
                stale = h.get("phase") != "running" or time.time() - h.get("epoch", 0) > 600
            except (OSError, ValueError):
                pass  # heartbeat being rewritten: no opinion
        if holder != a.holder and not stale:
            print(f"busy {holder} {int(age)}s")
            sys.exit(3)
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"holder": a.holder, "task": a.task, "time": now()}, f)
    print("ok")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="px2ops", description=__doc__.split("\n")[0])
    sp = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, *args):
        p = sp.add_parser(name)
        for arg in args:
            if isinstance(arg, tuple):
                p.add_argument(*arg[0], **arg[1])
            else:
                p.add_argument(arg)
        p.set_defaults(fn=fn)
        return p

    by = (("--by",), {"default": os.environ.get("PX2_NAME", "?")})
    note = (("--note",), {"default": ""})
    add("sync", c_sync)
    add("status", c_status, (("--all",), {"action": "store_true"}))
    add("show", c_show, "task")
    add("next", c_next, (("--lane",), {"required": True}))
    add("start", c_start, "task", by, note)
    add("bump", c_bump, "task", by)
    add("force-done", c_force_done, "task", by, note)
    add("submit", c_submit, "task", by, note)
    add("claim-audit", c_claim_audit, (("--name",), {"required": True}), (("--cad",), {"action": "store_true"}),
        (("--cad-only",), {"action": "store_true", "dest": "cad_only"}))
    add("release", c_release, "task", by, note)
    add("verdict", c_verdict, "task", (("verdict",), {"choices": ["pass", "rework", "block"]}), (("--file",), {"required": True}), by)
    add("park", c_park, "id", "text", by)
    add("unpark", c_unpark, "task", (("--to",), {"choices": ["todo", "rework"], "default": "todo"}), by, note)
    add("decision", c_decision, "lane", "text")
    add("request", c_request, "to", "text", by)
    add("gui", c_gui, "text", by)
    add("gui-done", c_gui_done, "id", (("status",), {"choices": ["done", "failed"]}), "result",
        (("--by",), {"default": "OPERATOR"}))
    add("event", c_event, (("kind",), {"choices": ["milestone", "blocker", "info"]}), "text")
    add("commit-ops", c_commit_ops, "msg")
    add("merge-audited", c_merge_audited, (("--skip-tests",), {"action": "store_true", "dest": "skip_tests"}))
    add("lock", c_lock, (("action",), {"choices": ["acquire", "release"]}), "resource",
        (("--holder",), {"default": os.environ.get("PX2_NAME", "?")}), (("--task",), {"default": ""}))
    a = ap.parse_args(argv)
    try:
        a.fn(a)
    except OpsError as e:
        print("px2ops error: " + str(e), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
