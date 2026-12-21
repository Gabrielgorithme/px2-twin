"""The asker's side of a question to Gabriel (audit 12-21: one ask path instead of seven hops).

`run2.py escalate <ID> --note "..." --option "<recommended> (Recommended)" --option "..." --picture <png>` writes
run2_state/questions/<ID>.json (shape: run2/README.md, "Questions to Gabriel"). A permanent asker session (brief:
OneDrive PX2/px2_asker_brief.md) waits for it with `asker.py wait`, sends Gabriel the picture, a push and a
multiple-choice question, and records his answer with `asker.py answer`, which writes <ID>.answer.json and runs
`run2.py answer <ID>`: the recommended option becomes the unblock note; anything else is left to the coordinator,
whom the watch wakes (ANSWER line).

    python -I C:/PX2work/main/run2/coord/asker.py wait [--max-min 55]   blocks until open questions exist; prints them
    python -I C:/PX2work/main/run2/coord/asker.py pending               lists open questions now, asked or not
    python -I C:/PX2work/main/run2/coord/asker.py answer <ID> --choice "<label>" [--text "<his words>"]

Question file (run2.py): {"id", "status": "open"|"applied"|"needs_coordinator", "asked_at", "question",
"options": ["... (Recommended)", "..."], "recommended": 0, "picture", "card", "answer_file"}.
Answer file (here): {"id", "option": <index or null>, "text", "answered_at", "by": "gabriel"}.
`wait` marks a question it has printed with <ID>.seen (holding its asked_at), so a restarted asker does not ask twice.
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import os
import subprocess
import sys
import time

STATE = os.environ.get("PX2_STATE", "C:/PX2work/run2_state")
MAIN = os.environ.get("PX2_MAIN", "C:/PX2work/main")
PY = os.environ.get("PX2_PYTHON", sys.executable)     # the project venv that runs this script
QD = os.path.join(STATE, "questions")
REC = "(Recommended)"


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def load(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def bare(label: object) -> str:
    return " ".join(str(label or "").replace(REC, "").split())


def seen_stamp(qid: str) -> str:
    try:
        with open(os.path.join(QD, f"{qid}.seen"), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def open_questions(include_seen: bool) -> list:
    out = []
    for p in sorted(glob.glob(os.path.join(QD, "*.json")), key=os.path.getmtime):
        if p.endswith(".answer.json"):
            continue
        q = load(p)
        qid = str(q.get("id") or os.path.basename(p)[:-5])
        if q.get("status", "open") != "open" or os.path.exists(os.path.join(QD, f"{qid}.answer.json")):
            continue
        if not include_seen and seen_stamp(qid) == str(q.get("asked_at") or ""):
            continue
        if q.get("question") and q.get("options"):
            out.append(dict(q, id=qid))
    return out


def show(q: dict) -> str:
    opts = list(q.get("options") or [])
    rec = q.get("recommended", 0)
    push = f"PX2 {q['id']}: {' '.join(str(q.get('question')).split())}"
    lines = [f"QUESTION {q['id']} (asked {q.get('asked_at', '?')})",
             f"  question: {q.get('question')}",
             f"  header: {q['id'][:12]}",
             f"  picture: {q.get('picture') or '(none)'}",
             f"  push: {push[:190]}"]
    card = q.get("card") or {}
    if card.get("recommendation"):
        lines.append(f"  why recommended: {' '.join(str(card['recommendation']).split())[:200]}")
    for i, o in enumerate(opts):
        lines.append(f"  option {i + 1}: {bare(o)}{' ' + REC if i == rec else ''}")
    return "\n".join(lines)


def mark_seen(q: dict) -> None:
    try:
        with open(os.path.join(QD, f"{q['id']}.seen"), "w", encoding="utf-8", newline="\n") as f:
            f.write(str(q.get("asked_at") or "") + "\n")
    except OSError:
        pass


def cmd_wait(max_min: float) -> int:
    end = time.time() + max_min * 60
    while True:
        if open_questions(include_seen=False):
            time.sleep(20)                       # a second question escalated with the first goes in the same batch
            qs = open_questions(include_seen=False)[:4]   # AskUserQuestion takes at most 4 questions at once
            print("\n".join(show(q) for q in qs))
            for q in qs:
                mark_seen(q)
            return 0
        if time.time() > end:
            print(f"QUIET {max_min:g} min: no question. Start the wait again.")
            return 0
        time.sleep(10)


def cmd_pending() -> int:
    qs = open_questions(include_seen=True)
    print("\n".join(show(q) for q in qs) if qs else "no open question")
    return 0


def cmd_answer(qid: str, choice: str, text: str, apply: bool = True) -> int:
    q = load(os.path.join(QD, f"{qid}.json"))
    if not q:
        print(f"no question file for {qid} in {QD}")
        return 2
    labels = [bare(o).lower() for o in q.get("options") or []]
    want = bare(choice).lower()
    idx = labels.index(want) if want in labels else None
    if idx is None and not text:
        text = choice                            # his own words instead of an option: kept verbatim
    ans = {"id": qid, "option": idx, "text": text or "", "answered_at": now_iso(), "by": "gabriel"}
    tmp = os.path.join(QD, f"{qid}.answer.json.tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ans, f, ensure_ascii=False, indent=1)
    os.replace(tmp, os.path.join(QD, f"{qid}.answer.json"))
    rec = idx is not None and idx == q.get("recommended", 0)
    print(f"ANSWERED {qid}: {'option ' + str(idx + 1) if idx is not None else '(own words)'}"
          f"{' (recommended)' if rec else ''}{' | ' + text if text else ''}")
    if apply:
        try:
            r = subprocess.run([PY, os.path.join(MAIN, "run2", "run2.py"), "answer", qid], cwd=MAIN,
                               capture_output=True, text=True, timeout=120)
            print((r.stdout or r.stderr or "").strip()[-300:] or f"run2.py answer exited {r.returncode}")
        except Exception as exc:                 # the run loop applies waiting answers by itself too
            print(f"run2.py answer {qid} did not run ({exc}); the run applies it at its next tick")
    return 0


def main(argv: list) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    opts, pos, i = {}, [], 0
    while i < len(rest):
        if rest[i].startswith("--") and i + 1 < len(rest):
            opts[rest[i][2:]] = rest[i + 1]
            i += 2
        else:
            pos.append(rest[i])
            i += 1
    if cmd == "wait":
        return cmd_wait(float(opts.get("max-min", 55)))
    if cmd == "pending":
        return cmd_pending()
    if cmd == "answer" and pos and "choice" in opts:
        return cmd_answer(pos[0], opts["choice"], opts.get("text", ""))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
