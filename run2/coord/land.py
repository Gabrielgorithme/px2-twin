"""Land a coordinator branch on main at a merge gap (fast-forward only), then push.

Usage: python -I C:/PX2work/main/run2/coord/land.py [--branch coord/timeouts] [--worktree C:/PX2work/wt2/coord_run3]
                                                     [--drain]

Waits until live.json shows no merge train and nothing waiting, rebases the branch onto main in its worktree, then
fast-forwards main and pushes. Exits 0 when landed, 1 on a rebase or ff conflict (nothing is forced).

How the run merges (run2.py merge_train, checked 12-17): live.json `merge` is the train in the merge worktree, and
its `waiting` is that train's own roster, not a queue: `train` empty with `waiting` set is a train joining its first
task on top of main it has already checked out. Back-to-back trains leave no visible gap. If main moves during a train,
the train's `merge --ff-only` fails and its tasks go to merge_retry (one merge try, 10 min wait, retested): nothing is
lost, but the train's test run is wasted, so landing only ever happens with no train at all.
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


def merge_idle():
    d = read_json(LIVE)
    if d is None:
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


def land(a, br, ready):
    while True:
        ready()
        rc, out = git(a.worktree, "rebase", "main")
        if rc:
            git(a.worktree, "rebase", "--abort")
            print("LAND_FAIL rebase:", out[-300:]); return 1
        if not ready(check_only=True):  # a merge started while rebasing: wait again
            continue
        rc, out = git(MAIN, "merge", "--ff-only", br)
        if rc:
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
    a = ap.parse_args()
    br = a.branch or git(a.worktree, "rev-parse", "--abbrev-ref", "HEAD")[1]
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
