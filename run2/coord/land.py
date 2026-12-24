"""Land a coordinator branch on main at a merge gap (fast-forward only), then push.

Usage: python -I C:/PX2work/main/run2/coord/land.py [--branch coord/timeouts] [--worktree C:/PX2work/wt2/coord_run3]
                                                     [--drain] [--sync]

Waits until live.json shows no merge train and state.json no task about to merge, rebases the branch onto main in its worktree, then
fast-forwards main and pushes. Exits 0 when landed, 1 on a rebase or ff conflict (nothing is forced).

How the run merges (run2.py merge_train, checked 12-17): live.json `merge` is the train in the merge worktree, and
its `waiting` is that train's own roster, not a queue: `train` empty with `waiting` set is a train joining its first
task on top of main it has already checked out. Back-to-back trains leave no visible gap. If main moves during a train,
the train's `merge --ff-only` fails and its tasks go to merge_retry (one merge try, 10 min wait, retested): nothing is
lost, but the train's test run is wasted, so landing only ever happens with no train at all. When merges follow each
other without a gap, use --drain.
It syncs the worktree itself (audit 12-21: 74 hand-made `git merge` of main in coord_run3 in Run 3): an uncommitted
change in the worktree stops it with a clear LAND_FAIL before anything else; a branch with nothing new is fast-forwarded
to main (NOTHING_TO_LAND); after a landing the worktree sits on the new main. `--sync` only does that fast-forward, to
start new work on a fresh main; no merge of main into the branch is ever needed.
--drain: makes that gap come: holds (inbox `hold`, applied at the run's next tick, before it dispatches) every
merge_queue / merge_retry task that is not held yet, waits until live.json, read twice from two different writes,
shows no train and no merge-pool task, re-checks right before the ff, lands, then releases exactly the holds it made
(also on failure). Tasks already in a train finish it normally.
"""
import argparse, datetime as dt, json, os, subprocess, sys, time

LIVE = "C:/PX2work/run2_state/live.json"
STATE = "C:/PX2work/run2_state/state.json"
INBOX = "C:/PX2work/run2_state/inbox"
MAIN = "C:/PX2work/main"
MERGE_STATES = ("merge_queue", "merge_retry")


def git(cwd, *a):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def read_json(path):
    for _ in range(20):         # the run replaces these files atomically; retry a read that raced it
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            time.sleep(0.2)
    return None


def merge_due():
    """Tasks that merge now or next, from state.json, which the run writes at each status change. live.json is up to
    15 s old: on 12-22 a landing took a merge 12 s old for a gap, and that merge's 60 min of tests were wasted."""
    st = read_json(STATE)
    if st is None:
        return ["(state.json not readable)"]
    soon = time.time() + 120
    return [t for t, v in (st.get("tasks") or {}).items() if v.get("status") in MERGE_STATES and not v.get("held")
            and not (v.get("status") == "merge_retry" and float(v.get("retry_after") or 0) > soon)]


def merge_idle():
    d = read_json(LIVE)
    if d is None or merge_due():
        return False
    m = d.get("merge") or {}
    return not m.get("train") and not m.get("waiting")


def gap_now():
    """(idle, updated): no train in the merge worktree and no task in the merge pool, per one live.json write."""
    d = read_json(LIVE)
    if not d or not d.get("live"):
        return False, ""
    m = d.get("merge") or {}
    pool = [k for k, v in (d.get("active") or {}).items() if not v.get("wt") and v.get("status") in MERGE_STATES]
    return (not m and not pool), str(d.get("updated") or "")


def post(cmd, tid, note):
    name = f"{dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{cmd}_{tid}.json"
    tmp = os.path.join(INBOX, name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"cmd": cmd, "task": tid, "note": note, "t": dt.datetime.now().astimezone().isoformat(timespec="seconds")}, f)
    os.replace(tmp, os.path.join(INBOX, name))


def hold_new(held, br):
    """Hold the merge-ready tasks not held yet (by us or anyone); remember ours."""
    st = read_json(STATE) or {}
    for tid, ts in (st.get("tasks") or {}).items():
        if ts.get("status") in MERGE_STATES and not ts.get("held") and tid not in held:
            post("hold", tid, f"land.py --drain: held while the coordinator lands {br} at a merge gap; released right after")
            held.append(tid)
            print("held", tid, flush=True)


def dirty(wt):
    rc, out = git(wt, "status", "--porcelain", "--untracked-files=no")
    return out if rc == 0 else f"git status failed: {out}"


def ahead(wt):
    rc, out = git(wt, "rev-list", "--count", "main..HEAD")
    return int(out) if rc == 0 and out.isdigit() else -1


def sync(wt):
    """Fast-forward the worktree's branch to main when it has nothing main lacks."""
    if ahead(wt) != 0:
        return False
    rc, out = git(wt, "merge", "--ff-only", "-q", "main")
    if rc:
        print("SYNC_FAIL:", out[-200:])
        return False
    return True


def queue_lint_fails(wt):
    """The queue lint's errors when the branch (already rebased on main) changes run2/QUEUE.json, else "" (a branch
    that leaves QUEUE.json alone is not linted). A queue the lint refuses (a test path not in the repository, a bad
    field, a cycle) never reaches main: run2 would refuse or park it later, hours after it was queued (TRIG-INSERT)."""
    rc, out = git(wt, "diff", "--name-only", "main...HEAD", "--", "run2/QUEUE.json")
    if rc or not out.strip():
        return ""
    r = subprocess.run([sys.executable, "-I", os.path.join(wt, "run2", "coord", "queue_lint.py"),
                        "--queue", os.path.join(wt, "run2", "QUEUE.json"), "--root", wt], capture_output=True, text=True)
    return "" if r.returncode == 0 else ((r.stdout + r.stderr).strip() or f"queue_lint exit {r.returncode}")


def line_ending_fails(wt):
    """CR bytes in a text file the branch changes, where main's copy has none, else "". Every merge runs
    tests/test_line_endings.py: on 12-22 one landed note with CR endings turned all of them red."""
    def blob(ref):          # as committed: git may write CR endings into the working copy by itself
        return subprocess.run(["git", "-C", wt, "show", ref], capture_output=True).stdout
    rc, out = git(wt, "diff", "--name-only", "--diff-filter=AMR", "main...HEAD")
    bad = []
    for f in out.splitlines() if rc == 0 else []:
        if f.lower().endswith((".step", ".stp")):     # SolidWorks writes CR; the test leaves them out and their hash is recorded
            continue
        b = blob(f"HEAD:{f}")
        if b"\r\n" in b and b"\0" not in b and b"\r\n" not in blob(f"main:{f}"):
            bad.append(f)
    return ", ".join(bad)


def land(a, br, ready):
    d = dirty(a.worktree)
    if d:
        print("LAND_FAIL uncommitted changes in", a.worktree, "(commit them, or move them to another worktree):", d[:300])
        return 1
    if ahead(a.worktree) == 0:
        sync(a.worktree)
        print("NOTHING_TO_LAND", br, "has no commit main lacks; worktree now on", git(a.worktree, "log", "--oneline", "-1")[1])
        return 0
    while True:
        ready()
        # main already inside the branch: nothing to rebase (a rebase would flatten its merge commits and replay their conflicts)
        rc, out = (0, "") if git(a.worktree, "merge-base", "--is-ancestor", "main", "HEAD")[0] == 0 else git(a.worktree, "rebase", "main")
        if rc:
            git(a.worktree, "rebase", "--abort")
            print("LAND_FAIL rebase:", out[-300:]); return 1
        bad = queue_lint_fails(a.worktree)
        if bad:
            print("LAND_FAIL queue_lint (fix run2/QUEUE.json on the branch):", bad[-600:]); return 1
        cr = line_ending_fails(a.worktree)
        if cr:
            print("LAND_FAIL line endings (write with newline='\\n'; every merge runs this test):", cr[-400:]); return 1
        if not ready(check_only=True):  # a merge started while rebasing: wait again
            continue
        base = git(MAIN, "rev-parse", "main")[1]
        rc, out = git(MAIN, "merge", "--ff-only", br)
        if rc:
            if git(MAIN, "merge-base", "--is-ancestor", base, br)[0] or git(MAIN, "rev-parse", "main")[1] != base:
                print("main moved during the landing: waiting for the next gap", flush=True)     # two landings, one gap (12-22)
                continue
            print("LAND_FAIL ff:", out[-300:]); return 1
        rc, out = git(MAIN, "push", "-q", "origin", "HEAD")
        print("LANDED", git(MAIN, "log", "--oneline", "-1")[1], "push ok" if rc == 0 else "PUSH_FAIL " + out[-200:])
        return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--branch", default=None)
    ap.add_argument("--worktree", default="C:/PX2work/wt2/coord_run3")
    ap.add_argument("--poll", type=float, default=20.0)
    ap.add_argument("--drain", action="store_true", help="hold merge-ready tasks until the train in progress ends, land, release")
    ap.add_argument("--sync", action="store_true", help="only fast-forward the worktree's branch to main (nothing to land)")
    a = ap.parse_args()
    br = a.branch or git(a.worktree, "rev-parse", "--abbrev-ref", "HEAD")[1]
    if a.sync:
        if dirty(a.worktree) or ahead(a.worktree) != 0:
            print("SYNC_FAIL", a.worktree, "has uncommitted changes or commits main lacks: land them first")
            return 1
        ok = sync(a.worktree)
        print(("SYNCED " if ok else "SYNC_FAIL ") + git(a.worktree, "log", "--oneline", "-1")[1])
        return 0 if ok else 1
    if not a.drain:
        def ready(check_only=False):
            while not merge_idle():
                if check_only:
                    return False
                time.sleep(a.poll)
            return True
        return land(a, br, ready)
    held = []

    def ready(check_only=False):
        seen = None             # the live.json write that last showed a gap; a second, newer one must agree
        while True:
            hold_new(held, br)
            idle, upd = gap_now()
            if idle and seen is not None and upd != seen:
                return True
            if check_only and not idle:
                return False
            seen = upd if idle else None
            time.sleep(min(a.poll, 5.0) if idle else a.poll)
    try:
        return land(a, br, ready)
    finally:
        for tid in held:
            post("release", tid, f"land.py --drain: {br} landing attempt over")
            print("released", tid, flush=True)


if __name__ == "__main__":
    sys.exit(main())
