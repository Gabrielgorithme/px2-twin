"""Coordinator tools in run2/coord (audit 12-21): coord.py views, asker.py question/answer files, run_watch helpers.

Pure file tests on a temporary run2_state: no run, no server, no browser.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COORD = ROOT / "run2" / "coord"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"_coordtool_{name}", COORD / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    old = sys.argv
    sys.argv = [str(COORD / f"{name}.py")]          # run_watch reads --milestone from argv at import
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.argv = old
    return mod


def _write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8", newline="\n")


def _run(tmp_path: Path):
    state, main = tmp_path / "state", tmp_path / "main"
    tasks = {
        "A": {"status": "done"},
        "B": {"status": "needs_human", "summary": "which fillet?",
              "decision_card": {"question": "R1 or R2 fillet on the sear?"}},
        "C": {"status": "todo"},
        "D": {"status": "needs_human", "summary": "lonely", "decision_card": {"for": "gabriel",
                                                                              "gabriel_question": "Are you okay?"}},
        "E": {"status": "todo", "held": True, "hold_note": "order"},
    }
    _write(state / "state.json", {"tasks": tasks})
    _write(state / "live.json", {"live": True, "updated": "2000-01-01T00:00:00+00:00", "workers": 2,
                                 "active": {"C": {"wt": "w2", "status": "doing", "since": "2000-01-01T00:00:00+00:00"}}})
    q = [{"id": "A", "title": "first", "deps": []}, {"id": "B", "title": "the sear", "deps": ["A"]},
         {"id": "C", "title": "after B", "deps": ["B"]}, {"id": "D", "title": "leaf", "deps": []},
         {"id": "E", "title": "held one", "deps": ["A"], "mode": "auto"}]
    _write(main / "run2" / "QUEUE.json", {"tasks": q})
    return state, main


def test_state_puts_critical_park_first(tmp_path, monkeypatch):
    state, main = _run(tmp_path)
    coord = _load("coord")
    monkeypatch.setattr(coord, "STATE", str(state))
    monkeypatch.setattr(coord, "MAIN", str(main))
    lines = coord.view_state()
    parked = [x for x in lines if x.startswith("PARKED")]
    assert parked[0].startswith("PARKED B (CRITICAL, 1 waiting, with you)")
    assert parked[1].startswith("PARKED D (no dependents, with Gabriel)")
    assert any(x.startswith("held and ready") and "E" in x for x in lines)
    assert lines[0].startswith("run DOWN")                 # live.json is stale
    assert all(len(x) <= coord.W for x in lines)


def test_task_and_queue_audit(tmp_path, monkeypatch):
    state, main = _run(tmp_path)
    coord = _load("coord")
    monkeypatch.setattr(coord, "STATE", str(state))
    monkeypatch.setattr(coord, "MAIN", str(main))
    out = "\n".join(coord.view_task("B"))
    assert "waiting on it: 1: C" in out and "R1 or R2" in out and "deps: A(done)" in out
    assert "did you mean" in coord.view_task("b")[0] or coord.view_task("b")[0].startswith("no task")
    assert any("queue-level audit due" in x for x in coord.view_state())
    coord.queue_audit_done()
    assert json.loads((state / "queue_audit.json").read_text(encoding="utf-8"))["done_at_audit"] == 1
    assert not any("queue-level audit due" in x for x in coord.view_state())


def test_out_finds_job_output_and_caps(tmp_path, monkeypatch):
    coord = _load("coord")
    f = tmp_path / "claude" / "proj" / "sess" / "tasks" / "bjob123.output"
    f.parent.mkdir(parents=True)
    f.write_text("\n".join(f"line {i} " + "x" * 500 for i in range(100)), encoding="utf-8")
    monkeypatch.setattr(coord, "CLAUDE_TEMP", str(tmp_path / "claude"))
    lines = coord.view_out("bjob123", n=5, grep=r"line 9\d")
    assert "10 match" in lines[0] and len(lines) == 6
    assert lines[-1].startswith("line 99") and len(lines[-1]) == 300
    assert coord.view_out("nope")[0].startswith("no output file")


def test_msg_names_the_worker(tmp_path, monkeypatch):
    state, main = _run(tmp_path)
    coord = _load("coord")
    monkeypatch.setattr(coord, "STATE", str(state))
    monkeypatch.setattr(coord, "PROJECTS", str(tmp_path / "projects"))
    assert "starts with 'w2-'" in "\n".join(coord.view_msg("C"))
    assert "not running" in coord.view_msg("B")[0]


def test_asker_question_answer_cycle(tmp_path, monkeypatch, capsys):
    asker = _load("asker")
    qd = tmp_path / "questions"
    monkeypatch.setattr(asker, "QD", str(qd))
    monkeypatch.setattr(asker.time, "sleep", lambda s: None)
    q = {"id": "B-20261221-110000", "task": "B", "question": "Are you okay for a R2 fillet, for margin?",
         "header": "Sear", "options": [{"label": "Yes, R2", "description": "more margin", "recommended": True},
                                       {"label": "No, keep R1", "description": "as drawn"}],
         "picture": "", "push": "PX2: sear fillet?", "asked_at": "2026-12-21T11:00:00+01:00"}
    _write(qd / f"{q['id']}.json", q)
    assert asker.cmd_wait(0.01) == 0
    out = capsys.readouterr().out
    assert "option 1: Yes, R2 (Recommended)" in out and (qd / f"{q['id']}.seen").exists()
    asker.cmd_wait(0)                                   # seen: not printed again
    assert "QUIET" in capsys.readouterr().out
    asker.cmd_answer(q["id"], "Yes, R2 (Recommended)", "")
    a = json.loads((qd / f"{q['id']}.answer.json").read_text(encoding="utf-8"))
    assert a["choice"] == "Yes, R2" and a["recommended"] is True and a["applied"] is False
    # own words instead of an option: kept verbatim, not recommended
    _write(qd / "D-1.json", dict(q, id="D-1", task="D"))
    asker.cmd_answer("D-1", "Make it R1.5 instead", "")
    a = json.loads((qd / "D-1.answer.json").read_text(encoding="utf-8"))
    assert a["choice"] == "" and a["text"] == "Make it R1.5 instead" and a["recommended"] is False


def test_watch_answer_and_dependents(tmp_path, monkeypatch):
    rw = _load("run_watch")
    qd = tmp_path / "questions"
    monkeypatch.setattr(rw, "QUESTIONS", str(qd))
    _write(qd / "B-1.answer.json", {"task": "B", "choice": "Yes", "recommended": True, "text": ""})
    _write(qd / "D-1.answer.json", {"task": "D", "choice": "No", "recommended": False, "text": ""})
    said: set = set()
    lines = rw.answers_needing_coordinator({"B": {"status": "needs_human"}, "D": {"status": "needs_human"}}, said)
    assert lines == ["ANSWER D: No (not the recommended option)"]     # B is run2's to apply (fresh, recommended)
    assert rw.answers_needing_coordinator({}, said) == []
    q = {"tasks": [{"id": "B", "deps": ["A"]}, {"id": "C", "deps": ["B"]}, {"id": "F", "deps": ["C"]}]}
    assert rw.waiting_on("A", q, {"B": {"status": "needs_human"}, "C": {"status": "todo"}, "F": {"status": "done"}}) == 2
    assert os.path.basename(rw.QUESTIONS) == "questions"
