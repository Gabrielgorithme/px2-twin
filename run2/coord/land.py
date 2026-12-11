"""Land a coordinator branch on main at a merge gap (fast-forward only), then push.

Usage: python -I C:/PX2work/main/run2/coord/land.py [--branch coord/timeouts] [--worktree C:/PX2work/wt2/coord_run3]

Waits until live.json shows no merge train and nothing waiting, rebases the branch onto main in its worktree, then
fast-forwards main and pushes. Exits 0 when landed, 1 on a rebase or ff conflict (nothing is forced).
"""
import argparse, json, subprocess, sys, time

LIVE = "C:/PX2work/run2_state/live.json"
MAIN = "C:/PX2work/main"


def git(cwd, *a):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def merge_idle():
    try:
        m = json.load(open(LIVE, encoding="utf-8")).get("merge") or {}
    except (OSError, ValueError):
        return False
    return not m.get("train") and not m.get("waiting")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--branch", default=None)
    ap.add_argument("--worktree", default="C:/PX2work/wt2/coord_run3")
    ap.add_argument("--poll", type=float, default=20.0)
    a = ap.parse_args()
    br = a.branch or git(a.worktree, "rev-parse", "--abbrev-ref", "HEAD")[1]
    while True:
        while not merge_idle():
            time.sleep(a.poll)
        rc, out = git(a.worktree, "rebase", "main")
        if rc:
            git(a.worktree, "rebase", "--abort")
            print("LAND_FAIL rebase:", out[-300:]); return 1
        if not merge_idle():  # a merge started while rebasing: wait again
            continue
        rc, out = git(MAIN, "merge", "--ff-only", br)
        if rc:
            print("LAND_FAIL ff:", out[-300:]); return 1
        rc, out = git(MAIN, "push", "-q", "origin", "HEAD")
        print("LANDED", git(MAIN, "log", "--oneline", "-1")[1], "push ok" if rc == 0 else "PUSH_FAIL " + out[-200:])
        return 0


if __name__ == "__main__":
    sys.exit(main())
