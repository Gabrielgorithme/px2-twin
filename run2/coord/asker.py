"""The asker's side of a question to Gabriel (audit 12-21: one ask path instead of seven hops).

`run2.py escalate <ID> --note "..." --option "..." --option "..." --picture <png>` writes a question file
run2_state/questions/<qid>.json. A permanent asker session (brief: OneDrive PX2/px2_asker_brief.md) waits for it with
`asker.py wait`, sends Gabriel the picture, a push and a multiple-choice question, and writes his answer with
`asker.py answer`. run2.py applies a plain pick of the recommended option as the unblock note itself; anything else
wakes the coordinator through the watch (ANSWER line).

    python -I C:/PX2work/main/run2/coord/asker.py wait [--max-min 55]   blocks until open questions exist; prints them
    python -I C:/PX2work/main/run2/coord/asker.py pending               lists open questions now, asked or not
    python -I C:/PX2work/main/run2/coord/asker.py answer <qid> --choice "<label>" [--text "<his words>"]

Question file (written by run2.py escalate; one file per question):
    {"id": "<TASK>-<YYYYmmdd-HHMMSS>", "task": "<TASK>",
     "question": "Are you okay for changing X, for purpose Y?", "header": "<= 12 chars",
     "options": [{"label": "1-5 words", "description": "one line", "recommended": true}, ...],   # 2-4, one recommended
     "picture": "C:/PX2work/run2_state/cards/<file>.png" or "", "push": "<under 200 chars>",
     "asked_at": "<ISO time>"}
Answer file <qid>.answer.json (written here, never by hand):
    {"id": ..., "task": ..., "choice": "<label as given>", "recommended": true|false, "text": "<free text or ''>",
     "answered_at": "<ISO time>", "applied": false}      # run2.py sets "applied": true when it has used it
`wait` marks a question it has printed with <qid>.seen, so a restarted asker does not ask twice; `pending` shows all.
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import os
import sys
import time

STATE = os.environ.get("PX2_STATE", "C:/PX2work/run2_state")
QD = os.path.join(STATE, "questions")


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def load(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def open_questions(include_seen: bool) -> list:
    out = []
    for p in sorted(glob.glob(os.path.join(QD, "*.json")), key=os.path.getmtime):
        if p.endswith(".answer.json") or p.endswith(".tmp"):
            continue
        base = p[:-5]
        if os.path.exists(base + ".answer.json"):
            continue
        if not include_seen and os.path.exists(base + ".seen"):
            continue
        q = load(p)
        if q.get("question") and q.get("options"):
            out.append(q)
    return out


def show(q: dict) -> str:
    lines = [f"QUESTION {q.get('id')} (task {q.get('task')}, asked {q.get('asked_at', '?')})",
             f"  question: {q.get('question')}",
             f"  header: {q.get('header') or str(q.get('task') or '')[:12]}",
             f"  picture: {q.get('picture') or '(none)'}",
             f"  push: {q.get('push') or q.get('question')}"]
    for i, o in enumerate(q.get("options") or [], 1):
        rec = " (Recommended)" if o.get("recommended") else ""
        lines.append(f"  option {i}: {o.get('label')}{rec} | {o.get('description', '')}")
    return "\n".join(lines)


def mark_seen(q: dict) -> None:
    try:
        with open(os.path.join(QD, f"{q['id']}.seen"), "w", encoding="utf-8", newline="\n") as f:
            f.write(now_iso() + "\n")
    except OSError:
        pass


def cmd_wait(max_min: float) -> int:
    end = time.time() + max_min * 60
    while True:
        qs = open_questions(include_seen=False)
        if qs:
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


def cmd_answer(qid: str, choice: str, text: str) -> int:
    qp = os.path.join(QD, f"{qid}.json")
    q = load(qp)
    if not q:
        print(f"no question file {qp}")
        return 2
    labels = [str(o.get("label", "")) for o in q.get("options") or []]
    clean = choice.replace("(Recommended)", "").strip()
    match = next((lab for lab in labels if lab.strip().lower() == clean.lower()), None)
    rec = next((str(o.get("label")) for o in q.get("options") or [] if o.get("recommended")), None)
    if match is None and not text:
        text, match = choice, ""                  # he typed his own answer ("Other"): keep it verbatim as text
    ans = {"id": qid, "task": q.get("task"), "choice": match or "", "recommended": bool(match) and match == rec,
           "text": text or "", "answered_at": now_iso(), "applied": False}
    tmp = os.path.join(QD, f"{qid}.answer.json.tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ans, f, ensure_ascii=False, indent=1)
    os.replace(tmp, os.path.join(QD, f"{qid}.answer.json"))
    print(f"ANSWERED {qid}: {ans['choice'] or '(own words)'}{' (recommended)' if ans['recommended'] else ''}"
          f"{' | ' + ans['text'] if ans['text'] else ''}")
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
