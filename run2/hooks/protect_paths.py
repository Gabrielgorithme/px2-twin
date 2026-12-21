"""Worker hook (run2 passes it with --settings): refuse edits to protected and frozen paths when they are made.

PreToolUse on Edit / Write / MultiEdit / NotebookEdit. run2 gives the claude process PX2_WT (the worktree root) and
PX2_PROTECT, a JSON list of [pattern, rule] pairs: a pattern without * is a path prefix ("run2/", "CLAUDE.md"), one
with * is a glob ("**" crosses folders, "*" does not). A refused edit is told which rule it broke. Before this hook a
protected-file edit was found only after the session and cost a whole builder attempt (audit a12 P4, a10 #13).
Writes through the shell are not seen here: run2's own check after the session still catches those.
Fails open: any error in this script lets the edit through. Standard library only.
"""
from __future__ import annotations

import json
import os
import re
import sys


def glob_regex(pattern: str) -> re.Pattern:
    """The same glob as run2.py's glob_regex: "**" is any number of folders, "*" and "?" stay inside one folder."""
    parts, rx = pattern.strip("/").split("/"), ""
    for k, part in enumerate(parts):
        last = k == len(parts) - 1
        if part == "**":
            rx += ".*" if last else "(?:[^/]+/)*"
        else:
            rx += "".join("[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c) for c in part) + ("" if last else "/")
    return re.compile(rx + r"\Z")


def matches(pattern: str, rel: str) -> bool:
    """A pattern with * or ? is a glob; any other is a path prefix, as run2's protected_paths ("run2/", "CLAUDE.md")."""
    if "*" in pattern or "?" in pattern:
        return bool(glob_regex(pattern).match(rel))
    return rel.startswith(pattern)


def rule_for(rel: str, rules: list) -> str:
    for item in rules:
        if isinstance(item, (list, tuple)) and len(item) == 2 and matches(str(item[0]), rel):
            return f"`{rel}` matches `{item[0]}`: {item[1]}"
    return ""


def main() -> int:
    try:
        ev = json.loads(sys.stdin.read() or "{}")
        ti = ev.get("tool_input") or {}
        path = str(ti.get("file_path") or ti.get("notebook_path") or ti.get("path") or "")
        wt = os.environ.get("PX2_WT") or ev.get("cwd") or ""
        if not path or not wt:
            return 0
        rel = os.path.relpath(os.path.abspath(path), os.path.abspath(wt)).replace("\\", "/")
        if rel.startswith("../") or rel == ".." or os.path.isabs(rel):
            return 0
        why = rule_for(rel, json.loads(os.environ.get("PX2_PROTECT") or "[]"))
        if not why:
            return 0
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": "Refused by run2: " + why + " Leave this file as it is on main; if the task "
                                        "really needs it changed, say so in your result block."}}))
        return 0
    except Exception as exc:        # fail open
        print(f"protect_paths hook error (ignored): {exc!r}", file=sys.stderr)
        return 0


if __name__ == "__main__":
    sys.exit(main())
