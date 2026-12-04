"""TWIN-UI: the run's passed audits, read from ``docs/established/<TASK>.md`` (read-only).

Each established-facts file opens with ``# <TASK>: established (audit round <n> passed, <yyyy-mm-dd>)``. That line
is the record that an independent auditor passed the task's analysis. The twin's own register
(``data/validation.json``, the ``validation`` block of a cycle answer) says something different: whether each sim's
*code* is unchanged since the audit that covered it. The workstation's validation matrix shows both, side by side.
Nothing here computes or changes a result.
"""

from __future__ import annotations

import re
from pathlib import Path

from px2_twin.core.paths import PROJECT_DIR

ESTABLISHED_DIR = PROJECT_DIR / "docs" / "established"
_HEAD = re.compile(r"^#\s*(?P<task>[A-Z0-9][A-Z0-9-]*):\s*established\s*\(audit round\s*(?P<round>\d+)\s*passed,\s*"
                   r"(?P<date>\d{4}-\d{2}-\d{2})\)")


def passed_audits(directory: Path = ESTABLISHED_DIR) -> dict:
    """``{"audits": {task: {round, date, file}}, "unparsed": [file, ...], "source": ...}`` (first line of each file)."""
    audits: dict[str, dict] = {}
    unparsed: list[str] = []
    for f in sorted(directory.glob("*.md")) if directory.exists() else []:
        with f.open(encoding="utf-8") as fh:
            first = fh.readline().strip()
        m = _HEAD.match(first)
        if not m:
            unparsed.append(f.name)
            continue
        audits[m["task"]] = {"round": int(m["round"]), "date": m["date"],
                             "file": (f.relative_to(PROJECT_DIR) if f.is_relative_to(PROJECT_DIR) else f).as_posix()}
    return {"audits": audits, "unparsed": unparsed,
            "source": "docs/established/<task>.md, first line: '<task>: established (audit round n passed, date)'",
            "meaning": "an independent auditor passed the task's analysis; not a physical validation"}
