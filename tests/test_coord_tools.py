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
    assert not any("queue-level audit due" in x for x in coord.view_state())     # none recorded: not nagged
    assert any("No queue-level audit recorded" in x for x in coord.view_up())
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
    # the shape run2.py escalate writes (run2/README.md, "Questions to Gabriel")
    q = {"id": "B", "status": "open", "asked_at": "2026-12-21T11:00:00+01:00",
         "question": "Are you okay for a R2 fillet on the sear, for margin?",
         "options": ["Yes, R2 (Recommended)", "No, keep R1"], "recommended": 0, "picture": "",
         "card": {"recommendation": "R2 adds margin at no cost"}, "answer_file": str(qd / "B.answer.json")}
    _write(qd / "B.json", q)
    assert asker.cmd_wait(0.01) == 0
    out = capsys.readouterr().out
    assert "option 1: Yes, R2 (Recommended)" in out and "option 2: No, keep R1" in out and "push: PX2 B:" in out
    asker.cmd_wait(0)                                   # seen: not printed again
    assert "QUIET" in capsys.readouterr().out
    _write(qd / "B.json", dict(q, asked_at="2026-12-21T12:00:00+01:00"))   # escalated again later: asked again
    asker.cmd_wait(0.01)
    assert "QUESTION B" in capsys.readouterr().out
    asker.cmd_answer("B", "Yes, R2 (Recommended)", "", apply=False)
    a = json.loads((qd / "B.answer.json").read_text(encoding="utf-8"))
    assert a["option"] == 0 and a["text"] == "" and a["by"] == "gabriel"
    assert asker.open_questions(include_seen=True) == []
    # own words instead of an option: kept verbatim, option null
    _write(qd / "D.json", dict(q, id="D"))
    asker.cmd_answer("D", "Make it R1.5 instead", "", apply=False)
    a = json.loads((qd / "D.answer.json").read_text(encoding="utf-8"))
    assert a["option"] is None and a["text"] == "Make it R1.5 instead"


def test_watch_answer_followups_and_dependents(tmp_path, monkeypatch):
    rw = _load("run_watch")
    qd = tmp_path / "questions"
    monkeypatch.setattr(rw, "QUESTIONS", str(qd))
    monkeypatch.setattr(rw, "STATE", str(tmp_path))
    opts = ["Yes (Recommended)", "No"]
    _write(qd / "B.json", {"id": "B", "status": "applied", "options": opts,
                           "answer": {"option": 0, "answered_at": "t1"}})
    _write(qd / "D.json", {"id": "D", "status": "needs_coordinator", "options": opts,
                           "answer": {"option": 1, "answered_at": "t2"}})
    said: set = set()
    assert rw.answers_needing_coordinator({}, said) == ["ANSWER D: No (not the recommended option: you apply it)"]
    assert rw.answers_needing_coordinator({}, said) == []
    (tmp_path / "FOLLOW_UPS.md").write_text("# x\n- [ ] `A` (t, audit round 1 note): check EA\n- [x] `B` done\n",
                                            encoding="utf-8")
    assert rw.followup_lines() == ["- [ ] `A` (t, audit round 1 note): check EA"]
    q = {"tasks": [{"id": "B", "deps": ["A"]}, {"id": "C", "deps": ["B"]}, {"id": "F", "deps": ["C"]}]}
    assert rw.waiting_on("A", q, {"B": {"status": "needs_human"}, "C": {"status": "todo"}, "F": {"status": "done"}}) == 2


def test_state_shows_questions_and_followups(tmp_path, monkeypatch):
    state, main = _run(tmp_path)
    coord = _load("coord")
    monkeypatch.setattr(coord, "STATE", str(state))
    monkeypatch.setattr(coord, "MAIN", str(main))
    _write(state / "questions" / "B.json", {"id": "B", "status": "open", "options": ["a", "b"]})
    _write(state / "questions" / "D.json", {"id": "D", "status": "needs_coordinator", "options": ["a", "b"],
                                            "answer": {"option": 1}})
    (state / "FOLLOW_UPS.md").write_text("- [ ] `A` (t, note): x\n", encoding="utf-8")
    text = "\n".join(coord.view_state())
    assert "questions to Gabriel: 1 open (B), 1 answered and need you | D: b" in text
    assert "follow-ups open: 1" in text



def test_state_says_green_only_on_the_quick_tests_while_slow_tests_wait(tmp_path, monkeypatch):
    # pilot 12-21: "main green" hid a failing slow test for three hours
    state, main = _run(tmp_path)
    coord = _load("coord")
    monkeypatch.setattr(coord, "STATE", str(state))
    monkeypatch.setattr(coord, "MAIN", str(main))
    assert any(x.startswith("main green |") for x in coord.view_state())
    full = json.loads((state / "state.json").read_text(encoding="utf-8"))
    full["post_merge"] = [{"sha": "abc1234567ffff", "files": ["tests/a.py", "tests/b.py"], "t": "2026-12-21T18:38:00"}]
    _write(state / "state.json", full)
    line = [x for x in coord.view_state() if x.startswith("main ")][0]
    assert line.startswith("main green on quick tests; slow pending since abc1234567 (2 files) |"), line
    sl = __import__("subprocess").run([sys.executable, "-I", str(COORD / "status_line.py")], capture_output=True, text=True,
                                      env=dict(os.environ, PX2_STATE=str(state)))
    assert "main green (quick tests; 2 slow files pending)" in sl.stdout, sl.stdout + sl.stderr


def test_state_and_up_warn_when_the_winder_runner_heartbeat_is_stale(tmp_path, monkeypatch):
    # pilot 12-21: `up` said "Winder runner 3m old" with no warning while the runner process was dead
    import time
    state, main = _run(tmp_path)
    coord = _load("coord")
    monkeypatch.setattr(coord, "STATE", str(state))
    monkeypatch.setattr(coord, "MAIN", str(main))
    qdir = tmp_path / "q"
    monkeypatch.setattr(coord, "QDIR", str(qdir))
    _write(qdir / "runner_alive.json", {"pid": 1, "t": time.time() - 5})
    assert not any("Winder runner DOWN" in x for x in coord.view_state())
    _write(qdir / "runner_alive.json", {"pid": 1, "t": time.time() - 180})
    for lines in (coord.view_state(), coord.view_up()):
        warn = [x for x in lines if x.startswith("WARNING Winder runner DOWN: heartbeat 3m old")]
        assert warn and "keep_runner.ps1" in lines[lines.index(warn[0]) + 1], lines
        assert all(len(x) <= coord.W for x in lines)
    (qdir / "runner_alive.json").unlink()
    assert any(x.startswith("WARNING Winder runner DOWN: heartbeat missing") for x in coord.view_state())

def _git(cwd, *a):
    import subprocess
    r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def test_land_syncs_the_worktree_itself(tmp_path, monkeypatch, capsys):
    land = _load("land")
    main, wt = tmp_path / "main", tmp_path / "wt"
    main.mkdir()
    _git(main, "init", "-q", "-b", "main")
    (main / "a.txt").write_text("1\n", encoding="utf-8", newline="\n")
    _git(main, "add", "a.txt")
    _git(main, "commit", "-q", "-m", "one")
    _git(main, "worktree", "add", "-q", str(wt), "-b", "coord/x")
    (main / "b.txt").write_text("2\n", encoding="utf-8", newline="\n")       # main moves on
    _git(main, "add", "b.txt")
    _git(main, "commit", "-q", "-m", "two")
    monkeypatch.setattr(land, "MAIN", str(main))
    monkeypatch.setattr(land, "git", lambda cwd, *a: (lambda r: (r.returncode, (r.stdout + r.stderr).strip()))(
        __import__("subprocess").run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd,
                                     capture_output=True, text=True)))

    class A:
        worktree = str(wt)
    ready = lambda check_only=False: True
    # nothing to land: the branch is fast-forwarded to main, no hand merge
    assert land.land(A, "coord/x", ready) == 0
    assert "NOTHING_TO_LAND" in capsys.readouterr().out
    assert (wt / "b.txt").exists()
    # an uncommitted change stops it before anything else
    (wt / "a.txt").write_text("changed\n", encoding="utf-8", newline="\n")
    assert land.land(A, "coord/x", ready) == 1
    assert "uncommitted changes" in capsys.readouterr().out
    _git(wt, "commit", "-q", "-am", "work")
    (main / "c.txt").write_text("3\n", encoding="utf-8", newline="\n")       # main moves again: land rebases, no hand merge
    _git(main, "add", "c.txt")
    _git(main, "commit", "-q", "-m", "three")
    assert land.land(A, "coord/x", ready) == 0                  # the push fails (no remote): reported, still landed
    out = capsys.readouterr().out
    assert "LANDED" in out and _git(main, "log", "-1", "--format=%s") == "work" and (wt / "c.txt").exists()


def test_land_waits_again_when_main_moved_and_refuses_new_cr_endings(tmp_path, monkeypatch, capsys):
    """12-22: two landings took one gap (the second gave up); a note with CR endings turned every merge red."""
    from types import SimpleNamespace
    land = _load("land")
    main, wt = tmp_path / "main", tmp_path / "wt"
    main.mkdir()
    _git(main, "init", "-q", "-b", "main")
    for k, v in (("user.name", "t"), ("user.email", "t@t"), ("core.autocrlf", "false")):
        _git(main, "config", k, v)
    (main / "old.txt").write_bytes(b"a\r\n")
    _git(main, "add", "-A")
    _git(main, "commit", "-qm", "one")
    _git(main, "worktree", "add", "-q", "-b", "coord/y", str(wt))
    monkeypatch.setattr(land, "MAIN", str(main))
    A = SimpleNamespace(worktree=str(wt))
    (wt / "note.md").write_bytes(b"x\r\n")
    _git(wt, "add", "-A")
    _git(wt, "commit", "-qm", "note")
    assert land.land(A, "coord/y", lambda check_only=False: True) == 1
    assert "note.md" in capsys.readouterr().out
    (wt / "note.md").write_bytes(b"x\n")
    (wt / "old.txt").write_bytes(b"a\r\nb\r\n")          # CR in main's copy already: not this branch's doing
    _git(wt, "commit", "-qam", "note fixed")
    moved = []

    def ready(check_only=False):
        if check_only and not moved:                        # another landing wins this gap after our rebase
            (main / "other.txt").write_bytes(b"1\n")
            _git(main, "add", "-A")
            _git(main, "commit", "-qm", "other landing")
            moved.append(1)
        return True
    assert land.land(A, "coord/y", ready) == 0
    out = capsys.readouterr().out
    assert "main moved during the landing" in out and "LANDED" in out
    assert _git(main, "log", "-1", "--format=%s") == "note fixed" and (main / "other.txt").exists()


def test_land_refuses_a_queue_change_the_lint_refuses(tmp_path, monkeypatch, capsys):
    """land.py lints run2/QUEUE.json only when the branch changes it, and refuses it on a lint error."""
    import shutil
    land = _load("land")
    main, wt = tmp_path / "main", tmp_path / "wt"
    (main / "run2" / "coord").mkdir(parents=True)
    (main / "tests").mkdir()
    for mod in COORD.parent.glob("*.py"):                # run2.py and the modules it imports (mergegate.py)
        if mod.name != "selftest.py":
            shutil.copy(mod, main / "run2" / mod.name)
    shutil.copy(COORD / "queue_lint.py", main / "run2" / "coord" / "queue_lint.py")
    (main / "tests" / "test_a.py").write_text("def test_a():\n    pass\n", encoding="utf-8", newline="\n")
    base = {"tier": 2, "mode": "auto", "deps": [], "title": "t", "acceptance": []}
    queue = lambda tests: json.dumps({"settings": {}, "tasks": [dict(base, id="A", tests=tests)]})
    (main / "run2" / "QUEUE.json").write_text(queue("tests/test_a.py"), encoding="utf-8", newline="\n")
    _git(main, "init", "-q", "-b", "main")
    _git(main, "add", "-A")
    _git(main, "commit", "-q", "-m", "one")
    _git(main, "worktree", "add", "-q", str(wt), "-b", "coord/q")
    monkeypatch.setenv("PX2_ROOT", str(tmp_path))         # no state.json there: every task is open
    monkeypatch.setattr(land, "MAIN", str(main))
    monkeypatch.setattr(land, "git", lambda cwd, *a: (lambda r: (r.returncode, (r.stdout + r.stderr).strip()))(
        __import__("subprocess").run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd,
                                     capture_output=True, text=True)))

    class A:
        worktree = str(wt)
    ready = lambda check_only=False: True
    (wt / "notes.md").write_text("x\n", encoding="utf-8", newline="\n")      # QUEUE.json untouched: no lint, lands
    _git(wt, "add", "-A")
    _git(wt, "commit", "-q", "-m", "notes")
    assert land.queue_lint_fails(str(wt)) == ""
    assert land.land(A, "coord/q", ready) == 0 and "LANDED" in capsys.readouterr().out
    (wt / "run2" / "QUEUE.json").write_text(queue("tests/test_a.py tests/test_gone.py::test_x"), encoding="utf-8", newline="\n")
    _git(wt, "commit", "-q", "-am", "a test path that does not exist")
    assert land.land(A, "coord/q", ready) == 1
    out = capsys.readouterr().out
    assert "LAND_FAIL queue_lint" in out and "tests/test_gone.py" in out, out
    assert _git(main, "log", "-1", "--format=%s") == "notes", "main moved on a refused queue"
    (wt / "run2" / "QUEUE.json").write_text(queue("tests/test_a.py::test_a"), encoding="utf-8", newline="\n")
    _git(wt, "commit", "-q", "-am", "fixed")
    assert land.land(A, "coord/q", ready) == 0 and _git(main, "log", "-1", "--format=%s") == "fixed"


def test_run2_loads_every_coord_module_it_names():
    """12-21 pilot: run2 started without its SolidWorks watchdog because coord_module() could not load a module
    that uses @dataclass. Every module run2 loads this way must load."""
    import importlib.util
    import re
    src = (COORD.parent / "run2.py").read_text(encoding="utf-8")
    names = sorted(set(re.findall(r'coord_module\("([a-z_]+)"\)', src)))
    assert "sw_watchdog" in names
    sys.path.insert(0, str(COORD.parent))
    try:
        spec = importlib.util.spec_from_file_location("run2_under_test", COORD.parent / "run2.py")
        run2 = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = run2
        spec.loader.exec_module(run2)
        said = []
        run2.say = said.append
        for name in names:
            assert run2.coord_module(name) is not None, (name, said)
    finally:
        sys.path.remove(str(COORD.parent))
        sys.modules.pop("run2_under_test", None)


def test_winder_suite_counts_a_file_as_passed_only_when_every_test_ran_and_passed(tmp_path):
    """Gabriel 12-22: slow tests on Winder. A skip or an empty run there is not a pass; "nothing selected" is, as here."""
    w = _load("winder_suite")

    def junit(*cases: str) -> dict:
        x = tmp_path / "r.xml"
        x.write_text("<testsuites><testsuite>" + "".join(f'<testcase classname="m" name="t{i}">{c}</testcase>'
                                                         for i, c in enumerate(cases)) + "</testsuite></testsuites>")
        return w.read_junit(str(x))
    assert w.verdict(0, junit("", "")) == "pass"
    assert w.verdict(0, junit("", "<skipped/>")) == "skip"
    assert w.verdict(1, junit("", "<failure/>")) == "fail"
    assert w.verdict(1, junit("<error/>")) == "fail"
    assert w.verdict(5, junit()) == "none" and w.verdict(5, None) == "none"
    assert w.verdict(0, junit()) == "error" and w.verdict(3, junit("")) == "error" and w.verdict(0, None) == "error"


def test_run_watch_soft_stop_is_not_run_down():
    rw = _load("run_watch")
    assert rw.is_up(True, 10, False)
    assert not rw.is_up(True, 400, False)       # a hung loop
    assert rw.is_up(True, 4000, True)           # soft stop: the last sessions are finishing
    assert not rw.is_up(False, 10, True) and not rw.is_up(False, 10, False)


def test_land_waits_for_a_merge_live_json_does_not_show_yet(tmp_path, monkeypatch):
    import time
    land = _load("land")
    live, state = tmp_path / "live.json", tmp_path / "state.json"
    monkeypatch.setattr(land, "LIVE", str(live))
    monkeypatch.setattr(land, "STATE", str(state))
    _write(live, {"live": True, "merge": {}})
    def tasks(**t):
        _write(state, {"tasks": {"A": {"status": "done"}, "B": t}})
    tasks(status="merge_queue")                                 # 12-22 03:42: its merge had just begun
    assert not land.merge_idle()
    tasks(status="merge_queue", held=True)
    assert land.merge_idle()
    tasks(status="merge_retry", retry_after=time.time() + 600)  # a retry minutes away leaves room
    assert land.merge_idle()
    tasks(status="merge_retry", retry_after=time.time() + 30)
    assert not land.merge_idle()
    _write(live, {"live": True, "merge": {"train": ["C"]}})
    tasks(status="doing")
    assert not land.merge_idle()


def test_sign_in_is_shown_and_said_only_when_it_is_near_or_gone(tmp_path, monkeypatch, capsys):
    """12-30: the sign-in ran out at night and the workers were down until the morning."""
    import datetime as dt
    state, main = _run(tmp_path)
    coord, rw = _load("coord"), _load("run_watch")
    monkeypatch.setattr(coord, "STATE", str(state))
    monkeypatch.setattr(coord, "MAIN", str(main))
    monkeypatch.setattr(rw, "sign_in", coord.sign_in)
    fake, reply, calls = tmp_path / "claude.py", tmp_path / "reply.txt", tmp_path / "calls.txt"
    fake.write_text(f"open({str(calls)!r}, 'a').write('x')\nprint(open({str(reply)!r}).read())\n", encoding="utf-8")
    monkeypatch.setattr(coord, "CLAUDE", [sys.executable, str(fake)])

    def auth(days=None, **fields):
        end = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=days or 0)
        d = {"email": "someone@example.invalid", **({"loginExpiresAt": end.isoformat().replace("+00:00", "Z")} if days else {})}
        reply.write_text(json.dumps({**d, **fields}), encoding="utf-8")

    def shown(cmd: str) -> list:
        coord.main([cmd])
        out = capsys.readouterr().out
        assert "example.invalid" not in out
        return [x for x in out.splitlines() if "sign-in" in x]
    auth(28, loggedIn=True)
    assert shown("state") == [] and "in 28 days" in shown("up")[0]
    auth(3, loggedIn=True)
    assert shown("state") == shown("up") and "WARNING sign-in ends" in shown("state")[0] and "in 3.0 days" in shown("up")[0]
    said: dict = {}
    calls.unlink()
    assert rw.sign_in_line(said).startswith("SIGN_IN sign-in ends")
    assert rw.sign_in_line(said) == "" and calls.read_text() == "x"         # within 30 min: not even asked
    said["t"] -= 1801
    assert rw.sign_in_line(said) == "" and calls.read_text() == "xx"        # asked again, said once a day
    said.update(t=0, soon="2000-01-01")
    assert rw.sign_in_line(said).startswith("SIGN_IN ")
    for gone in (dict(loggedIn=False), dict(days=-1, loggedIn=True)):
        auth(**gone)
        assert "WARNING" in shown("state")[0]
        said["t"] = 0
        assert "sign in again" in rw.sign_in_line(said)                     # the same day as "soon": at once
        said["t"] = 0
        assert rw.sign_in_line(said) == ""
        auth(28, loggedIn=True)
        said["t"] = 0
        assert rw.sign_in_line(said) == "" and "out" not in said
    assert "example.invalid" not in json.dumps(said)
    for bad in (dict(loggedIn=True), dict(days=3), dict(loggedIn=True, loginExpiresAt=5), dict(days=3, loggedIn="yes")):
        auth(**bad)
        said["t"] = 0
        assert shown("up") == ["sign-in end unknown"] and shown("state") == [] and rw.sign_in_line(said) == "", bad
    reply.write_text("not json someone@example.invalid", encoding="utf-8")
    assert shown("up") == ["sign-in end unknown"]
    monkeypatch.setattr(coord, "CLAUDE", ["no-such-command-px2"])
    assert shown("up") == ["sign-in end unknown"] and shown("state") == []


def test_watch_keeps_what_it_said_over_a_restart_and_the_drop_list_lets_the_new_lines_through(tmp_path, monkeypatch):
    import re
    rw = _load("run_watch")
    monkeypatch.setattr(rw, "SAID", str(tmp_path / "coord_watch" / "said.json"))
    rw.save_said({"held": {"T": "t1"}, "sign_in": {"t": 1.0}})
    assert rw.load(rw.SAID) == {"held": {"T": "t1"}, "sign_in": {"t": 1.0}}
    drop = re.search(r'^DROP="(.*)"$', (COORD / "watch_once.sh").read_text(encoding="utf-8"), re.M).group(1) + "|HELD_IDLE"
    st, seen = {"T": {"status": "needs_audit", "held": True, "held_at": "t2", "hold_note": "HELD_IDLE"}}, {}
    rw.held_submitted(st, seen, {})
    monkeypatch.setattr(rw, "sign_in", lambda: ("out", "sign-in: LOGGED OUT"))
    for line in rw.held_submitted(st, seen, {}) + [rw.sign_in_line({})]:
        assert line and not re.search(drop, f"RUN 10:34 {line}"), line


def test_claude_is_found_where_its_installer_puts_it(tmp_path, monkeypatch):
    """12-31: installed on the new PC, but its folder was not on the PATH: `up` said "sign-in end unknown"."""
    coord = _load("coord")
    find = coord.machine.find_claude
    monkeypatch.setattr(coord.machine.shutil, "which", lambda n: None)
    assert find("claude", str(tmp_path)) is None
    exe = tmp_path / ".local" / "bin" / ("claude.exe" if os.name == "nt" else "claude")
    exe.parent.mkdir(parents=True)
    exe.write_bytes(b"")
    assert find("claude", str(tmp_path)) == str(exe)
    assert find("no-such-command-px2", str(tmp_path)) is None       # only claude itself is looked for there
    monkeypatch.setattr(coord.machine.shutil, "which", lambda n: "C:/on/the/path/claude.exe")
    assert find("claude", str(tmp_path)) == "C:/on/the/path/claude.exe"     # the PATH goes first
