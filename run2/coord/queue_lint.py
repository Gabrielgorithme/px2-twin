"""Queue lint for the coordinator: what run2.py accepts but the 12-21 audit found costly. Read-only.

    python -I C:/PX2work/main/run2/coord/queue_lint.py [--queue PATH] [--root REPO] [--state PATH] [--all]

Checks (open tasks only unless --all; "open" = not done in run2_state/state.json; done tasks are never reported):
  * errors: what run2.py itself refuses (validate_queue: fields, deps, cycles, priority, needs_sw, mem_class, est_h,
    tests_new, test_budget_min, stop_above_u, dep_reason);
  * error tests_missing: a path in `tests` (the part before "::"; options like --deselect skipped) that does not exist
    in the repository `--root` (default: the one this file is in) and is not listed in the task's `tests_new` (test
    files the task or one of its deps will create). run2.py parks such a task at dispatch too;
  * error duplicate_key: a key written twice in one object (JSON keeps the last one silently: a second workers_live
    was ignored in Run 3), wherever it is in the file;
  * error tests_folder: a folder in an open task's `tests`, where a test file is expected (it would run every test in it);
  * error tier1_audit: a tier 1 task with an `audit`: tier 1 merges on its tests alone, whatever `audit` says
    (TRIGGER-TOUCH, a safety fix, went in unaudited on 12-28): give it tier 2;
  * dep_reason: a dependency between two tasks that do not use SolidWorks and share no path in `spec` or `tests`
    needs a `dep_reason` entry ({"DEP-ID": "why"}): 35 such pairs waited in Run 3 and then started right after their
    dependency merged (a01 F6). Paths that a quarter of the tasks share (DESIGN_LOCK.md, test_line_endings.py ...)
    do not count as shared;
  * resync: a task that edits the CAD (needs_sw edit / true) with no open task after it that resyncs the CAD (an id or title
    with RESYNC): queue the resync with the edit (a01 F7: 11 resyncs were added mid-run);
  * priority: a task with a priority that nothing waits on is listed,
    so priorities stay on the critical path.
Exit 0 when there is no error (warnings are printed), 1 on an error, 2 when a file cannot be read.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN2 = os.path.dirname(HERE)
RESYNC_RX = re.compile(r"RESYNC", re.I)


def load_run2():
    spec = importlib.util.spec_from_file_location("run2_for_lint", os.path.join(RUN2, "run2.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def task_paths(t: dict) -> set[str]:
    """Repository paths named in a task's `spec` (";"-separated, a note in brackets after a path is dropped) and `tests`
    (space-separated, "::test" dropped), without its own spec file."""
    out = set()
    for part in str(t.get("spec") or "").split(";"):
        p = part.strip().split(" ", 1)[0].strip().replace("\\", "/")
        if p and ("/" in p or p.endswith((".py", ".md", ".json"))):
            out.add(p)
    for p in str(t.get("tests") or "").split():
        out.add(p.split("::", 1)[0].replace("\\", "/"))
    out.discard(f"run2/specs/{t.get('id')}.md")
    return out


def shares(a: set[str], b: set[str]) -> bool:
    """A path in both, or a folder of one holding a path of the other."""
    for x in a:
        for y in b:
            if x == y or (x.endswith("/") and y.startswith(x)) or (y.endswith("/") and x.startswith(y)):
                return True
    return False


def lint(tasks: list[dict], done: set[str], all_tasks: bool = False) -> list[str]:
    """Warning lines for a valid task list (pure)."""
    tmap = {t["id"]: t for t in tasks}
    open_ids = {t["id"] for t in tasks if all_tasks or t["id"] not in done}
    paths = {t["id"]: task_paths(t) for t in tasks}
    count: dict[str, int] = {}
    for ps in paths.values():
        for p in ps:
            count[p] = count.get(p, 0) + 1
    common = {p for p, n in count.items() if n * 4 >= max(len(tasks), 8)}
    own = {k: v - common for k, v in paths.items()}
    after: dict[str, list[str]] = {t["id"]: [] for t in tasks}
    for t in tasks:
        for d in t["deps"]:
            after.setdefault(d, []).append(t["id"])
    out = []
    for t in tasks:
        if t["id"] not in open_ids:
            continue
        reasons = t.get("dep_reason") or {}
        for d in t["deps"]:
            dt_ = tmap.get(d, {})
            if t.get("needs_sw") or dt_.get("needs_sw") or d in reasons or (d in done and not all_tasks):
                continue
            if not shares(own[t["id"]], own.get(d, set())):
                out.append(f"dep_reason: {t['id']} waits for {d} but they share no path in spec/tests: add "
                           f"\"dep_reason\": {{\"{d}\": \"why\"}} or drop the dependency")
    for t in tasks:
        if t["id"] not in open_ids or t.get("needs_sw") is not True or RESYNC_RX.search(t["id"]):
            continue
        seen, stack, found = set(), list(after.get(t["id"], [])), False
        while stack and not found:
            k = stack.pop()
            if k in seen:
                continue
            seen.add(k)
            found = bool(RESYNC_RX.search(k) or RESYNC_RX.search(str(tmap.get(k, {}).get("title", ""))))
            stack.extend(after.get(k, []))
        if not found:
            out.append(f"resync: {t['id']} edits the CAD and no task after it resyncs it: queue the CAD resync with it "
                       "(or say in its acceptance why none is needed)")
    for t in tasks:
        if t["id"] in open_ids and float(t.get("priority") or 0) > 0 and not after.get(t["id"]):
            out.append(f"priority: {t['id']} has priority {t['priority']} but no task waits on it: is it on the critical path?")
    return out


def read_queue(path: str) -> tuple[dict, list[str]]:
    """(the file's data as json.load gives it, an error line per key written twice in one object)."""
    dup: list[str] = []

    def pairs(rows: list) -> dict:
        out: dict = {}
        for k, v in rows:
            if k in out:
                near = next((f" (task {x[1]})" for x in rows if x[0] == "id"), "")
                dup.append(f"duplicate_key: \"{k}\" is written twice in one object{near}: only the last one counts")
            out[k] = v
        return out
    with open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=pairs), dup


def folder_errors(tasks: list[dict], done: set[str], root: str, all_tasks: bool = False) -> list[str]:
    out = []
    for t in tasks:
        for tok in str(t.get("tests") or "").split() if all_tasks or t["id"] not in done else ():
            p = tok.split("::", 1)[0].replace("\\", "/")
            if not tok.startswith("-") and p and (p.endswith("/") or os.path.isdir(os.path.join(root, *p.split("/")))):
                out.append(f"tests_folder: {t['id']}: {p} is a folder: name the test files")
    return out


def lint_errors(tasks: list[dict], done: set[str], root: str, all_tasks: bool = False) -> list[str]:
    """Error lines beyond validate_queue's (pure but for the file checks under `root`)."""
    r2 = load_run2()
    return [f"tests_missing: {t['id']}: {p} is not in the repository (fix `tests`, or list it in `tests_new`)"
            for t in tasks if all_tasks or t["id"] not in done for p in r2.missing_tests(t, root)] + [
        f"tier1_audit: {t['id']}: tier 1 is never audited, `audit: {t['audit']}` would be ignored: use tier 2"
        for t in tasks if (all_tasks or t["id"] not in done) and t.get("tier") == 1 and t.get("audit")]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--queue", default=os.path.join(RUN2, "QUEUE.json"))
    ap.add_argument("--state", default=os.path.join(os.environ.get("PX2_ROOT", r"C:\PX2work"), "run2_state", "state.json"))
    ap.add_argument("--root", default=os.path.dirname(RUN2), help="the repository the test paths must exist in")
    ap.add_argument("--all", action="store_true", help="lint done tasks too")
    a = ap.parse_args(argv)
    try:
        data, dup = read_queue(a.queue)
    except (OSError, ValueError) as exc:
        print(f"cannot read {a.queue}: {exc}")
        return 2
    done: set[str] = set()
    try:
        with open(a.state, encoding="utf-8") as f:
            done = {k for k, v in (json.load(f).get("tasks") or {}).items() if v.get("status") == "done"}
    except (OSError, ValueError):
        pass        # no state: every task is open
    _settings, tasks, errs = load_run2().validate_queue(data)
    if not errs:
        errs = lint_errors(tasks, done, a.root, a.all) + folder_errors(tasks, done, a.root, a.all)
    errs = dup + errs
    for e in errs:
        print(f"error: {e}")
    if errs:
        return 1
    warns = lint(tasks, done, a.all)
    for w in warns:
        print(w)
    print(f"{len(tasks)} tasks, {len(tasks) - len(done & {t['id'] for t in tasks})} open: {len(warns)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
