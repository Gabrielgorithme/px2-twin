"""Remove leftover headless-Edge profiles that the twin's browser tests left in the worktrees' scratch folders.

    python -I run2/coord/clean_profiles.py --before "2026-12-12 15:40"            # list only (default)
    python -I run2/coord/clean_profiles.py --before "2026-12-12 15:40" --delete   # delete what the list shows

Why (12-12): every browser test makes a fresh profile of about 170 MB under <worktree>/scratch and nothing removed
it: 582 profiles, 98 GB in four days. Deleting needs Gabriel's yes (given 12-12 for the profiles idle since 15:40).

A folder is deleted only if ALL of these hold; anything else is skipped and counted:
- it sits directly in C:/PX2work/wt2/<w1..w4, merge, full>/scratch, and its name is px2<tag>_<8 characters>;
- it is a real folder and holds no link or junction anywhere inside;
- it is an Edge profile: it has the folder `Default` and the file `Local State`;
- git tracks nothing in it;
- its newest file or folder is older than --before;
- no running process names it on its command line.
Folders go one by one, each by its full path. No path is ever built from a string with backslashes.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import shutil
import subprocess
import sys

BASE = "C:/PX2work/wt2"
TREES = ("w1", "w2", "w3", "w4", "merge", "full")
NAME = re.compile(r"px2[a-z0-9]*_[a-z0-9_]{8}")
REPARSE = 0x400


def scan(path: str) -> tuple[int, float, bool]:
    """(bytes, newest mtime, clean): clean is False when a link, a junction or an unreadable entry is inside."""
    total, newest, stack = 0, os.lstat(path).st_mtime, [path]
    while stack:
        try:
            entries = list(os.scandir(stack.pop()))
        except OSError:
            return total, newest, False
        for e in entries:
            try:
                s = e.stat(follow_symlinks=False)
            except OSError:
                return total, newest, False
            if s.st_file_attributes & REPARSE:
                return total, newest, False
            newest = max(newest, s.st_mtime)
            if e.is_dir(follow_symlinks=False):
                stack.append(e.path)
            else:
                total += s.st_size
    return total, newest, True


def command_lines() -> str:
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-CimInstance Win32_Process | ForEach-Object { $_.CommandLine }"],
                       capture_output=True, text=True, errors="replace", timeout=120)
    if r.returncode != 0 or not r.stdout.strip():
        raise SystemExit("cannot read the running processes: nothing deleted")
    return r.stdout.replace("\\", "/").lower()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", required=True, help='"YYYY-MM-DD HH:MM": only profiles untouched since then')
    ap.add_argument("--delete", action="store_true")
    a = ap.parse_args()
    cutoff = dt.datetime.strptime(a.before, "%Y-%m-%d %H:%M").timestamp()
    skipped: dict[str, int] = {}
    found: list[tuple[str, int]] = []

    def skip(why: str) -> None:
        skipped[why] = skipped.get(why, 0) + 1

    running = command_lines()
    for tree in TREES:
        scratch = f"{BASE}/{tree}/scratch"
        if not os.path.isdir(scratch) or os.lstat(scratch).st_file_attributes & REPARSE:
            continue
        tracked = subprocess.run(["git", "-C", f"{BASE}/{tree}", "ls-files", "--", "scratch"],
                                 capture_output=True, text=True, check=True).stdout
        for name in sorted(os.listdir(scratch)):
            path = f"{scratch}/{name}"
            if not name.startswith("px2"):
                continue
            if not NAME.fullmatch(name) or not os.path.isdir(path) or os.lstat(path).st_file_attributes & REPARSE:
                skip("name or type")
            elif not (os.path.isdir(f"{path}/Default") and os.path.isfile(f"{path}/Local State")):
                skip("not an Edge profile")
            elif f"scratch/{name}/" in tracked:
                skip("tracked by git")
            elif path.lower() in running:
                skip("in use")
            else:
                size, newest, clean = scan(path)
                if not clean:
                    skip("link or unreadable entry inside")
                elif newest >= cutoff:
                    skip("used since the cutoff")
                else:
                    found.append((path, size))
    print(f"{len(found)} profiles, {sum(s for _, s in found) / 1e9:.1f} GB, untouched since {a.before}; skipped {skipped}")
    if not a.delete:
        for p, s in found[:3] + found[-3:]:
            print(f"  {s / 1e6:6.0f} MB  {p}")
        print("list only: nothing deleted")
        return 0
    done = freed = 0
    for path, size in found:
        try:
            shutil.rmtree(path)
            done, freed = done + 1, freed + size
        except OSError as e:
            print(f"  kept (error) {path}: {e}")
    print(f"deleted {done} of {len(found)} profiles, {freed / 1e9:.1f} GB")
    return 0 if done == len(found) else 1


if __name__ == "__main__":
    raise SystemExit(main())
