"""Worker hook (run2 passes it with --settings): a pytest time budget per session, no full targeted list, and
Gabriel's messages from the dashboard.

    pytest_budget.py pre    PreToolUse on Bash / PowerShell: refuse a pytest command past the session's budget,
                            and refuse a builder's run of its whole targeted list (run2 runs it after "ready").
    pytest_budget.py post   PostToolUse / PostToolUseFailure: add the pytest command's duration to the session tally,
                            and hand over what Gabriel typed on the dashboard for this session (12-27).
    pytest_budget.py stop   Stop: a message still waiting when the session wants to end keeps it going to answer.

A message is one file, <run2_state>/agent_msgs/<session id>/<stamp>.json ({"task", "t", "text"}), written by the
dashboard's POST /api/message; handing it over renames it to <stamp>.seen.json (its mtime = when).

Reads the hook's JSON on stdin. The session's context comes from the environment run2 gives the claude process:
PX2_HOOK_DIR (tally folder), PX2_HOOK_ROLE (builder / auditor), PX2_TEST_BUDGET_S (0 = no budget),
PX2_TARGETED (the task's targeted tests, space separated), PX2_SESSION_END (epoch of the session ceiling) and
PX2_LONG_TEST_S (no new pytest that close to the ceiling; 0 = off). Measured 12-02..12-21: tests took 38 % of builder wall
time and a prose rule did not change it (audit a03 F1). A pytest started with run_in_background is not timed.
Fails open: any error in this script lets the command run. Standard library only.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time

PYTEST_RX = re.compile(r"\bpytest\b")


def tally_path(sid: str) -> str:
    d = os.environ.get("PX2_HOOK_DIR") or ""
    return os.path.join(d, re.sub(r"[^A-Za-z0-9_.-]", "_", sid or "nosession") + ".json") if d else ""


def read_tally(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def write_tally(path: str, d: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + f".{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f)
    os.replace(tmp, path)


def norm(s: str) -> str:
    return s.replace("\\", "/").strip().strip("'\"")


def runs_whole_targeted(cmd: str, targeted: str) -> bool:
    """True when the command names every file of a targeted list of two or more entries."""
    items = [norm(x) for x in targeted.split() if norm(x)]
    if len(items) < 2:
        return False
    c = norm(cmd)
    return all(x in c for x in items)


def deny(reason: str) -> int:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": reason}}))
    return 0


def pre(ev: dict) -> int:
    cmd = str((ev.get("tool_input") or {}).get("command") or "")
    if not PYTEST_RX.search(cmd):
        return 0
    role = os.environ.get("PX2_HOOK_ROLE") or ""
    targeted = os.environ.get("PX2_TARGETED") or ""
    if role == "builder" and runs_whole_targeted(cmd, targeted):
        return deny("Refused by run2 (test rule): do not run the whole targeted list (" + targeted + "). run2 runs it "
                    "itself after you report \"ready\", and sends the failures back to you. Run only the single tests "
                    "of the files you changed instead, e.g. `python -m pytest path/to/test_x.py::test_name -q`.")
    end_t, long_s = float(os.environ.get("PX2_SESSION_END") or 0), float(os.environ.get("PX2_LONG_TEST_S") or 0)
    if end_t and long_s and time.time() > end_t - long_s:
        return deny(f"Refused by run2 (session ceiling): about {max(end_t - time.time(), 0) / 60:.0f} min are left "
                    f"before this session is stopped, and a test file can take {long_s / 60:.0f} min alone. Do not "
                    "start a test now: commit what you have and report; run2 runs the targeted list itself.")
    path = tally_path(str(ev.get("session_id") or ""))
    budget = float(os.environ.get("PX2_TEST_BUDGET_S") or 0)
    if not path:
        return 0
    d = read_tally(path)
    used = float(d.get("test_s") or 0)
    if budget > 0 and used >= budget:
        return deny(f"Refused by run2 (test budget): this session has used {used / 60:.0f} of its {budget / 60:.0f} "
                    "minutes of pytest. Do not start another test run. Run only the single tests of the files you "
                    "changed if one is still essential after this, otherwise finish: commit, and report \"ready\"; "
                    "run2 runs the targeted list itself and sends any failure back to you. If the task truly needs "
                    "more test time, say so in your result block (the spec field test_budget_min raises the budget).")
    tid = str(ev.get("tool_use_id") or "")
    if tid and not (ev.get("tool_input") or {}).get("run_in_background"):
        d.setdefault("starts", {})[tid] = time.time()
        write_tally(path, d)
    return 0


def post(ev: dict) -> int:
    path = tally_path(str(ev.get("session_id") or ""))
    tid = str(ev.get("tool_use_id") or "")
    if not path or not tid:
        return 0
    d = read_tally(path)
    t0 = (d.get("starts") or {}).pop(tid, None)
    if t0 is None:
        return 0
    ms = ev.get("duration_ms")
    dur = float(ms) / 1000.0 if isinstance(ms, (int, float)) and ms > 0 else max(time.time() - float(t0), 0.0)
    d["test_s"] = round(float(d.get("test_s") or 0) + dur, 1)
    d["runs"] = int(d.get("runs") or 0) + 1
    write_tally(path, d)
    return 0


def gabriel_messages(ev: dict) -> str:
    """What Gabriel typed for this session and it has not read yet, as one text; '' = nothing. Each message once."""
    base, sid = os.environ.get("PX2_HOOK_DIR") or "", str(ev.get("session_id") or "")
    if not base or not sid or ev.get("agent_id"):          # a subagent's tool call: the message is for the worker itself
        return ""
    d = os.path.join(os.path.dirname(os.path.abspath(base)), "agent_msgs", re.sub(r"[^A-Za-z0-9_.-]", "_", sid))
    try:
        names = sorted(n for n in os.listdir(d) if n.endswith(".json") and not n.endswith(".seen.json"))
    except OSError:
        return ""
    said = []
    for n in names:
        src, dst = os.path.join(d, n), os.path.join(d, n[:-5] + ".seen.json")
        try:
            with open(src, encoding="utf-8") as f:
                m = json.load(f)
            os.replace(src, dst)                           # whoever renames it says it: parallel tool calls run this at once
            os.utime(dst)
        except (OSError, ValueError):
            continue
        text = str(m.get("text") or "").strip() if isinstance(m, dict) else ""
        if text:
            said.append(f"[{str(m.get('t') or '')[11:16]}] {text}")
    if not said:
        return ""
    own = ("You are the auditor: use it as information or as a request, but the verdict stays yours, on the evidence. "
           if os.environ.get("PX2_HOOK_ROLE") == "auditor" else
           "If it changes what the task asks for, write his words and the date under `## Decisions` in your handoff. ")
    return ("MESSAGE FROM GABRIEL, typed by him on the run's dashboard for you (the coordinator has a copy):\n"
            + "\n".join(said) + "\n\nAnswer him first, in one to three plain sentences of ordinary text before your next "
            "tool call: he reads it on the dashboard. Then do what he asks, within run2/DESIGN_LOCK.md; if it goes against "
            "a rule there, tell him so in the answer instead. " + own + "Then go on with your task and end with your "
            "closing block as usual.")


def hand_over(ev: dict, mode: str) -> int:
    text = gabriel_messages(ev)
    if text and mode == "stop":
        print(json.dumps({"decision": "block", "reason": text}))
    elif text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": str(ev.get("hook_event_name") or "PostToolUse"),
                                                 "additionalContext": text}}))
    return 0


def main(argv: list[str]) -> int:
    try:
        ev = json.loads(sys.stdin.read() or "{}")
        if not isinstance(ev, dict):
            return 0
        if argv[:1] == ["pre"]:
            return pre(ev)
        if argv[:1] != ["stop"]:
            try:
                post(ev)
            except Exception as exc:    # the tally never costs him a message
                print(f"pytest_budget tally error (ignored): {exc!r}", file=sys.stderr)
        return hand_over(ev, "stop" if argv[:1] == ["stop"] else "post")
    except Exception as exc:        # fail open: a broken hook must never stop the agent's work
        print(f"pytest_budget hook error (ignored): {exc!r}", file=sys.stderr)
        return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
