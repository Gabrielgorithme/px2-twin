"""sw_watchdog.classify: when the watchdog restarts SolidWorks and when it must not (pure, no process touched)."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

_P = Path(__file__).resolve().parents[1] / "run2" / "coord" / "sw_watchdog.py"
_spec = importlib.util.spec_from_file_location("sw_watchdog", _P)
wd = importlib.util.module_from_spec(_spec)
sys.modules["sw_watchdog"] = wd          # dataclasses look the module up while the class is built
_spec.loader.exec_module(wd)

CLEAN = "SOLIDWORKS Premium 2025 SP5.0 - [PX2.SLDASM]"
DIRTY = "SOLIDWORKS Premium 2025 SP5.0 - [PX2.SLDASM *]"


def proc(responding=True, title=CLEAN, dialog=None, pid=100):
    wins = [{"title": title, "class": "Afx:main"}]
    if dialog:
        wins.append({"title": dialog, "class": "#32770"})
    return {"pid": pid, "responding": responding, "cpu_s": 10.0, "title": title, "windows": wins}


def F(**kw):
    base = dict(procs=[proc(responding=False)], holder="CAD-X", nr_s=0.0, cpu_per_30s=0.1)
    base.update(kw)
    return wd.Facts(**base)


CASES = [
    # (name, facts, expected verdict)
    ("responding with unsaved work", F(procs=[proc(True, DIRTY)], nr_s=0), "ok"),
    ("responding with a dialog", F(procs=[proc(True, dialog="What's Wrong")]), "ok"),
    ("crash reporter up", F(crash_pids=[7], procs=[proc(False, DIRTY)]), "crash"),
    ("crash reporter, no holder", F(crash_pids=[7], holder=None), "crash"),
    ("gone with holder: start one", F(procs=[]), "gone"),
    ("gone, nobody holds the lane", F(procs=[], holder=None), "idle"),
    ("two SLDWORKS", F(procs=[proc(False), proc(False, pid=101)]), "multi"),
    ("hung with a dialog", F(procs=[proc(False, dialog="SOLIDWORKS")], nr_s=4000, com_ok=False), "dialog"),
    ("hung, no holder (Gabriel's own session?)", F(holder=None, nr_s=4000, com_ok=False), "hung_not_touched"),
    ("short hang, flat CPU", F(nr_s=60), "busy"),
    ("hard hang, flat CPU, COM not probed", F(nr_s=200), "suspect"),
    ("hard hang, flat CPU, COM silent", F(nr_s=200, com_ok=False), "crash"),
    ("hard hang but COM answers", F(nr_s=200, com_ok=True), "busy"),
    ("flat CPU but a fresh MCP job (long rebuild)", F(nr_s=200, mcp_job_age_s=100, com_ok=False), "busy"),
    ("CPU moving, 10 min", F(nr_s=600, cpu_per_30s=15.0, com_ok=False), "busy"),
    ("CPU unknown yet, 10 min", F(nr_s=600, cpu_per_30s=None, com_ok=False), "busy"),
    ("spin-hang 31 min, no job", F(nr_s=1860, cpu_per_30s=18.0, com_ok=False), "crash"),
    ("spin-hang 31 min, job still young", F(nr_s=1860, cpu_per_30s=18.0, mcp_job_age_s=300, com_ok=False), "busy"),
    ("spin-hang 31 min, old job", F(nr_s=1860, cpu_per_30s=18.0, mcp_job_age_s=2000, com_ok=False), "crash"),
    ("unsaved, flat, 10 min", F(procs=[proc(False, DIRTY)], nr_s=600, com_ok=False), "busy"),
    ("unsaved, flat, 31 min, COM silent", F(procs=[proc(False, DIRTY)], nr_s=1860, com_ok=False), "crash"),
    ("unsaved, spinning, 40 min", F(procs=[proc(False, DIRTY)], nr_s=2400, cpu_per_30s=18.0, com_ok=False),
     "hung_not_touched"),
    ("STOP_NOW", F(crash_pids=[7], stop_now=True), "skip"),
    ("restart in progress", F(procs=[], locked=True), "skip"),
]


@pytest.mark.parametrize("name,facts,want", CASES, ids=[c[0] for c in CASES])
def test_classify(name, facts, want):
    v = wd.classify(facts)
    assert v.kind == want, f"{name}: {v.kind} ({v.why})"
    assert v.acts == (want in ("crash", "gone"))


def test_never_acts_on_a_responding_solidworks():
    for title in (CLEAN, DIRTY):
        for dlg in (None, "x"):
            for holder in (None, "T"):
                v = wd.classify(wd.Facts(procs=[proc(True, title, dlg)], holder=holder, nr_s=99999,
                                         cpu_per_30s=0.0, com_ok=False))
                assert not v.acts


def test_dirty_title():
    assert wd.is_dirty(proc(title=DIRTY)) and not wd.is_dirty(proc(title=CLEAN))
    assert wd.is_dirty(proc(title="SOLIDWORKS - Sear.SLDPRT *"))
    assert wd.is_dirty(proc(title="SOLIDWORKS Student Edition - [A. Cam * [Read-only]]"))
    assert not wd.is_dirty(proc(title="SOLIDWORKS Student Edition - [A. Cam [Read-only]]"))


def test_tracker_rate_and_reset():
    tr = wd.Tracker()
    p = proc(False)
    for i in range(8):                       # 8 readings, 30 s apart, 0.3 CPU s each
        p = dict(p, cpu_s=10.0 + 0.3 * i)
        nr, rate = tr.update(p, 1000.0 + 30 * i)
    assert nr == pytest.approx(210)
    assert rate == pytest.approx(0.3, abs=1e-6)
    nr, rate = tr.update(dict(p, pid=999), 2000.0)   # a new process: history starts again
    assert nr == 0 and rate is None
    nr, _ = tr.update(dict(p, pid=999, responding=True), 2030.0)
    assert nr == 0


def test_running_job_age_reads_the_mcp_jobs_file():
    now = 10_000.0
    data = {"server_pid": 1, "t": now, "jobs": [
        {"job_id": 1, "label": "script", "t_start": now - 900, "state": "done"},
        {"job_id": 2, "label": "script", "t_start": now - 120, "state": "running"},
        {"job_id": 3, "label": "script", "t_start": now - 5, "state": "queued"}]}
    assert wd.running_job_age(data, now) == pytest.approx(120)
    assert wd.running_job_age({"jobs": [{"t_start": now - 900, "state": "done"}]}, now) is None
    assert wd.running_job_age({"jobs": []}, now) is None


def test_helper_pids_only_children_of_the_dead_instance():
    rows = [{"pid": 30060, "ppid": 24772, "name": "sldProcMon.exe"},
            {"pid": 1304, "ppid": 24772, "name": "swCefSubProc.exe"},
            {"pid": 19468, "ppid": 9936, "name": "sldworks_fs.exe"},
            {"pid": 13284, "ppid": 24772, "name": "sldBgDwld.exe"},     # never, even under the dead pid
            {"pid": 555, "ppid": 29088, "name": "swCefSubProc.exe"}]    # child of a live instance
    assert wd.helper_pids(rows, [24772]) == [30060, 1304]
    assert wd.helper_pids(rows, []) == []


class _Sim:
    """Fake start / process count / clock for start_once_seen."""

    def __init__(self, appear_after_start):          # e.g. [None, 10]: 1st start never, 2nd after 10 s
        self.appear, self.starts, self.t, self.at, self.logs = list(appear_after_start), 0, 0.0, None, []

    def start(self):
        d = self.appear[self.starts]
        self.starts += 1
        if d is not None and self.at is None:
            self.at = self.t + d

    def count(self):
        return 1 if self.at is not None and self.t >= self.at else 0

    def sleep(self, s):
        self.t += s

    def log(self, kind, text):
        self.logs.append(kind)


def test_start_seen_first_time_no_retry():
    s = _Sim([10])
    assert wd.start_once_seen(s.start, s.count, s.sleep, s.log) == (True, False)
    assert s.starts == 1 and s.logs == []


def test_start_retried_once_when_no_process_appears():
    s = _Sim([None, 10])
    assert wd.start_once_seen(s.start, s.count, s.sleep, s.log) == (True, True)
    assert s.starts == 2 and s.logs == ["SW_START_RETRY"]
    assert s.t >= wd.START_SEEN_S + wd.START_RETRY_WAIT_S


def test_no_retry_when_the_process_shows_up_late():
    s = _Sim([50])                                    # after the 45 s window but within the 15 s wait
    assert wd.start_once_seen(s.start, s.count, s.sleep, s.log) == (True, False)
    assert s.starts == 1


def test_never_more_than_one_retry():
    s = _Sim([None, None])
    assert wd.start_once_seen(s.start, s.count, s.sleep, s.log) == (False, True)
    assert s.starts == 2


STACK = """boolstatus = Part.ForceRebuild3(True)
'The stack trace for this error is:
'Build: d250926.005.WZO sw2025_SP05
'{d3d11:7FF9B65169E1:001969E1}\td3d11:D3DKMTOpenResource
'{nvoglv64:7FF92D360B3A:00A30B3A}\tnvoglv64:DrvPresentBuffers
"""


def test_last_stack():
    frames = ["d3d11:D3DKMTOpenResource", "nvoglv64:DrvPresentBuffers"]
    assert wd.last_stack(STACK) == (frames, 0)
    survived = STACK.replace("d3d11", "old") + "swApp.ActivateDoc2 x\n" + STACK + "\nPart.Save\nPart.Save\n"
    assert wd.last_stack(survived) == (frames, 2)       # the last trace, and the journal went on after it
    assert wd.last_stack("' MSGBOX\n") == ([], 0)
    assert len(wd.last_stack(STACK + "'{a:1:2}\ta:b\n" * 20)[0]) == wd.STACK_FRAMES


MOVED = []


def _fake_restart(monkeypatch, tmp_path):
    """restart() with every process, clock and COM call faked. Returns the ordered list of what it did."""
    state = tmp_path / "state"
    state.mkdir()
    did = []
    exe = tmp_path / "SLDWORKS.exe"
    exe.write_text("")
    monkeypatch.setattr(wd, "STATE", str(state))
    monkeypatch.setattr(wd, "_run", lambda cmd, **k: did.append(" ".join(cmd[:3])))
    monkeypatch.setattr(wd, "_sw_pids", lambda: [])
    monkeypatch.setattr(wd, "read_children", lambda: [])
    monkeypatch.setattr(wd, "start_once_seen", lambda *a: did.append("start") or (True, False))
    monkeypatch.setattr(wd, "com_probe", lambda py: True)
    monkeypatch.setattr(wd.time, "sleep", lambda s: None)
    MOVED.clear()
    monkeypatch.setattr(wd, "to_the_right_display", MOVED.append)
    ok = wd.restart(F(crash_pids=[7]), wd.Verdict("crash", "reporter up"), {"sw_exe": str(exe), "sw_python": "py"})
    rows = [json.loads(x) for x in (state / "sw_events.jsonl").read_text().splitlines()]
    return ok, did, next(r for r in rows if r["kind"] == "crash_detected"), state / "sw_crash_logs"


def test_restart_saves_the_journals_before_the_kill(monkeypatch, tmp_path):
    src = tmp_path / "jrnl"
    src.mkdir()
    (src / "swxJRNL.swj").write_bytes(b"' caf\xe9\r\n" + STACK.replace("\n", "\r\n").encode())
    (src / "swxJRNL.BAK").write_text("older")
    monkeypatch.setenv("SW_JOURNAL_DIR", str(src))
    order = []
    copy = wd.shutil.copyfile
    monkeypatch.setattr(wd.shutil, "copyfile", lambda a, b: order.append("copy") or copy(a, b))
    ok, did, ev, logs = _fake_restart(monkeypatch, tmp_path)
    assert ok and did == ["taskkill /PID 7", "taskkill /PID 100", "start"] and order == ["copy", "copy"]
    assert ev["stack"] == ["d3d11:D3DKMTOpenResource", "nvoglv64:DrvPresentBuffers"] and ev["lines_after_stack"] == 0
    assert sorted(p.name for p in logs.iterdir()) == sorted(ev["journals"]) and len(ev["journals"]) == 2
    assert "journal_error" not in ev


def test_a_restarted_solidworks_goes_to_the_right_display(monkeypatch, tmp_path):
    """Gabriel 2027-01-01: the left display is an OLED. A failure there never fails the restart."""
    real = wd.to_the_right_display
    monkeypatch.setenv("SW_JOURNAL_DIR", str(tmp_path / "nowhere"))
    assert _fake_restart(monkeypatch, tmp_path)[0] and MOVED == ["SLDWORKS.exe"]
    seen = []
    monkeypatch.setattr(wd, "event", lambda kind, **k: seen.append(kind))
    for fake, kind in ((lambda names: ["main: (0, 0) -> (2560, 0)"], "moved_right"), (lambda names: 1 / 0, "moved_right_failed")):
        monkeypatch.setitem(sys.modules, "right_display", type("M", (), {"move": staticmethod(fake)}))
        real("SLDWORKS.exe")
        assert seen.pop() == kind and not seen


@pytest.mark.skipif(sys.platform != "win32", reason="windows of Windows")
def test_where_a_window_goes():
    spec = importlib.util.spec_from_file_location("right_display", Path(__file__).parents[1] / "run2/coord/right_display.py")
    rd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rd)
    right = (2560, 139, 4480, 1219)
    assert rd.target((2700, 200, 4000, 1000), right) is None                  # there already, also when it hangs over the edge
    assert rd.target((2400, 200, 4000, 1000), right) is None
    assert rd.target((849, 451, 1709, 987), right) == (3090, 411, 860, 536)   # its size kept, in the middle
    assert rd.target((0, 0, 2560, 1440), right) == (2560, 139, 1920, 1080)    # too big: made to fit


@pytest.mark.parametrize("how", ["no journals", "copy denied", "no folder"])
def test_a_failed_copy_never_stops_the_restart(monkeypatch, tmp_path, how):
    monkeypatch.setenv("SW_JOURNAL_DIR", str(tmp_path / "nowhere"))

    def boom(*a, **k):
        raise PermissionError("locked")
    if how == "copy denied":
        monkeypatch.setattr(wd.shutil, "copyfile", boom)
    if how == "no folder":
        monkeypatch.setattr(wd.os, "makedirs", boom)
    ok, did, ev, _logs = _fake_restart(monkeypatch, tmp_path)
    assert ok and did[-1] == "start"
    assert ev["stack"] == [] and ev["journal_error"]


# SW-CRASH-2: SolidWorks caught an internal fault and went on
FAULT_CASES = [
    ("internal fault, nothing open", F(procs=[proc()], fault="threw", docs=[]), "fault"),
    ("internal fault, nothing open, no holder", F(procs=[proc()], fault="threw", docs=[], holder=None), "fault"),
    ("internal fault, nothing open, a dead server's old job", F(procs=[proc()], fault="threw", docs=[], mcp_job_age_s=9000), "fault"),
    ("internal fault, a saved document open", F(procs=[proc()], fault="threw", docs=["Gabriel.SLDPRT"]), "fault_wait"),
    ("internal fault, an unsaved document open", F(procs=[proc()], fault="threw", docs=["x.SLDPRT*"]), "fault_wait"),
    ("internal fault, documents unknown", F(procs=[proc()], fault="threw", docs=None), "fault_wait"),
    ("internal fault, a dialog", F(procs=[proc(dialog="Save?")], fault="threw", docs=[]), "fault_wait"),
    ("internal fault, a script still running", F(procs=[proc()], fault="threw", docs=[], mcp_job_age_s=5), "fault_wait"),
    ("internal fault, then a short hang", F(fault="threw", docs=None, nr_s=60), "busy"),
    ("internal fault under STOP_NOW", F(procs=[proc()], fault="threw", docs=[], stop_now=True), "skip"),
]


@pytest.mark.parametrize("name, facts, want", FAULT_CASES, ids=[c[0] for c in FAULT_CASES])
def test_internal_fault(name, facts, want):
    v = wd.classify(facts)
    assert v.kind == want, v.why
    assert v.acts == (want == "fault")


def _step(monkeypatch, tmp_path, docs, sw_pid=100, rows=()):
    """One real pass of step() on a SLDWORKS that responds; returns (verdict, restarts, log)."""
    monkeypatch.setattr(wd, "STATE", str(tmp_path))
    monkeypatch.setenv("SWMCP_DATA_DIR", str(tmp_path))
    if sw_pid:
        (tmp_path / "restart_needed.json").write_text(json.dumps({"sw_pid": sw_pid, "reason": "threw"}), encoding="utf-8")
    done = []
    monkeypatch.setattr(wd, "read_procs", lambda: [dict(proc(), name="SLDWORKS")])
    monkeypatch.setattr(wd, "read_docs", lambda py: docs)
    monkeypatch.setattr(wd, "read_events_1000", lambda *a: list(rows))
    monkeypatch.setattr(wd, "process_usage", lambda pid: dict(pid=pid, private_mb=1, handles=2, gdi=3, user=4, commit_free_gb=5))
    monkeypatch.setattr(wd, "restart", lambda f, v, s: done.append(v.kind))
    last = {}
    for _ in range(2):
        v = wd.step(wd.Tracker(), {"sw_python": "x", "sw_exe": "y"}, last, True)
    log = tmp_path / "sw_watchdog.log"
    return v.kind, done, log.read_text(encoding="utf-8") if log.exists() else ""


def test_restarts_after_a_recorded_fault_when_nothing_is_open(monkeypatch, tmp_path):
    assert _step(monkeypatch, tmp_path, [])[:2] == ("fault", ["fault", "fault"])


def test_an_open_document_is_never_closed_and_is_reported_once(monkeypatch, tmp_path):
    kind, done, log = _step(monkeypatch, tmp_path, ["Gabriel.SLDPRT"])
    assert (kind, done, log.count("SW_FAULT_WAIT")) == ("fault_wait", [], 1)
    assert "Gabriel.SLDPRT" in log


def test_a_fault_of_an_earlier_solidworks_does_not_count(monkeypatch, tmp_path):
    assert _step(monkeypatch, tmp_path, [], sw_pid=99)[:2] == ("ok", [])


def test_windows_event_1000_is_recorded_for_the_mcp(monkeypatch, tmp_path):
    row = {"app": "SLDWORKS.exe", "pid": "0x64", "module": "slduiu.dll", "offset": "205972", "at": "2026-12-24T01:00:00"}
    assert _step(monkeypatch, tmp_path, [], sw_pid=None, rows=[dict(row, pid="0x65")])[0] == "ok"
    kind, done, log = _step(monkeypatch, tmp_path, [], sw_pid=None, rows=[row])
    assert kind == "fault" and log.count("SW_FAULT ") == 1
    rec = json.loads((tmp_path / "restart_needed.json").read_text(encoding="utf-8"))
    assert rec["sw_pid"] == 100 and "slduiu.dll" in rec["reason"]


def test_usage_row_once_a_minute_with_a_header(monkeypatch, tmp_path):
    _step(monkeypatch, tmp_path, [], sw_pid=None)
    rows = (tmp_path / "sw_process.csv").read_text(encoding="utf-8").splitlines()
    assert rows[0] == "time,pid,private_mb,handles,gdi,user,commit_free_gb" and len(rows) == 2
    assert rows[1].endswith(",100,1,2,3,4,5")


@pytest.mark.skipif(sys.platform != "win32", reason="Windows API")
def test_usage_reads_a_real_process():
    import os
    u = wd.process_usage(os.getpid())
    assert u["private_mb"] > 5 and u["handles"] > 10 and u["commit_free_gb"] > 0


def test_the_solidworks_to_start_is_the_one_on_this_pc(tmp_path):
    here, other, local = tmp_path / "a.exe", tmp_path / "b.exe", tmp_path / "local.json"
    ask = lambda: wd.machine.solidworks_exe(str(here), str(local))      # noqa: E731
    assert ask() == str(here)                                           # neither: the usual place
    other.write_text("")
    local.write_text(json.dumps({"solidworks_exe": str(other)}), encoding="utf-8")
    assert ask() == str(other)                                          # only this PC's own path exists
    here.write_text("")
    assert ask() == str(here)                                           # the usual place wins where it is installed
    here.unlink()
    for text in ('{"solidworks_exe": "C:/no/such.exe"}', "{}", "[]", "not json"):
        local.write_text(text, encoding="utf-8")
        assert ask() == str(here), text
