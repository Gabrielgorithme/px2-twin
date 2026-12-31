"""SOLVE-HOST: the solve PC comes from one settings file, and each new result names the PC that solved it.
No ssh, no solver: the last step before CalculiX is replaced."""

from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

from tools import fe
from tools.fe import api, case, ccx, pyjob
from tools.fe.case import FEError

ENV = ("PX2_FE_SSH_HOST", "PX2_FE_SSH_CONFIG", "PX2_FE_THREADS_WINDER", "PX2_WINDER_RAM_GB")


@pytest.fixture
def host_file(tmp_path, monkeypatch):
    """Path of a settings file that does not exist yet; no environment variable set."""
    for v in ENV:
        monkeypatch.delenv(v, raising=False)
    p = tmp_path / "solve_host.json"
    monkeypatch.setenv("PX2_SOLVE_HOST_FILE", str(p))
    case._solve_host_file.cache_clear()
    yield p
    case._solve_host_file.cache_clear()


def good(p: Path, **change) -> dict:
    cfg = p.with_name("ssh_config")
    cfg.write_text("", encoding="utf-8")
    d = {"host": "newpc", "ssh_config": str(cfg), "threads": 8, "ram_gb": 32, **change}
    p.write_text(json.dumps({k: v for k, v in d.items() if v is not None}), encoding="utf-8")
    return d


def test_no_file_is_winder_as_before(host_file):
    s = fe.case.settings()
    assert (s["ssh_host"], s["threads_winder"]) == ("winder", 6)
    assert Path(s["ssh_config"]) == Path("C:/PX2work/run2_state/winder/ssh_config")
    h = case.solve_host()
    assert h["ram_gb"] == 16.0 and set(h["source"].values()) == {"default"}
    assert "winder (default)" in case.solve_host_line() and "not there" in case.solve_host_line()


def test_a_good_file_is_used_everywhere(host_file):
    d = good(host_file)
    s = case.settings()
    assert (s["ssh_host"], s["ssh_config"], s["threads_winder"]) == ("newpc", d["ssh_config"], 8)
    h = case.solve_host()
    assert h["ram_gb"] == 32.0 and set(h["source"].values()) == {"file"}
    line = case.solve_host_line()
    assert "newpc (file)" in line and "32 GB" in line and d["ssh_config"] not in line


def test_a_file_written_by_powershell_is_read(host_file):
    good(host_file)
    host_file.write_bytes(b"\xef\xbb\xbf" + host_file.read_bytes())
    assert case.solve_host()["host"] == "newpc"


def test_environment_wins_over_the_file(host_file, monkeypatch):
    good(host_file)
    monkeypatch.setenv("PX2_FE_SSH_HOST", "other")
    monkeypatch.setenv("PX2_WINDER_RAM_GB", "24")
    h = case.solve_host()
    assert (h["host"], h["threads"], h["ram_gb"]) == ("other", 8, 24.0)
    assert h["source"] == {"host": "environment", "ssh_config": "file", "threads": "file", "ram_gb": "environment"}


@pytest.mark.parametrize("change, says", [
    ({"host": None}, "no host"), ({"ssh_config": None}, "no ssh_config"), ({"threads": None}, "no threads"),
    ({"ram_gb": None}, "no ram_gb"), ({"host": "-oProxyCommand=x"}, "host must"), ({"ssh_config": "C:/nowhere/x"}, "not an existing"),
    ({"threads": "8"}, "threads must"), ({"threads": 0}, "threads must"), ({"ram_gb": True}, "ram_gb must")])
def test_a_wrong_field_stops_with_a_message(host_file, change, says):
    good(host_file, **change)
    with pytest.raises(FEError, match=says):
        case.settings()


@pytest.mark.parametrize("text", [b"", b"{", b"[]", b"\xff\xfe{}"])
def test_a_broken_file_never_falls_back_to_winder(host_file, monkeypatch, text):
    host_file.write_bytes(text)
    monkeypatch.setattr(ccx.subprocess, "run", lambda *a, **k: pytest.fail("a command was sent"))
    for call in (case.settings, ccx.winder_ok, lambda: ccx.run_ccx(host_file.with_name("x.inp"))):
        with pytest.raises(FEError, match="solve_host.json"):
            call()


def test_a_file_changed_under_a_running_process_waits_for_the_next_start(host_file):
    good(host_file)
    assert case.settings()["ssh_host"] == "newpc"
    good(host_file, host="third")
    assert case.settings()["ssh_host"] == "newpc"


def test_ssh_goes_to_the_pc_in_the_file_and_errors_name_it(host_file, monkeypatch):
    good(host_file)
    seen = []

    def run(cmd, **k):
        seen.append(cmd)
        return ccx.subprocess.CompletedProcess(cmd, 255, "", "")
    monkeypatch.setattr(ccx.subprocess, "run", run)
    with pytest.raises(FEError, match="newpc unreachable"):
        ccx._ssh(["echo"], 5)
    assert seen[0][-2:] == ["newpc", "echo"]


def test_solver_lines_with_and_without_the_name():
    assert ccx.solved_by("CCX_DONE 0 1073741824 2500 pc=NEW-PC\r\n") == "NEW-PC"
    assert ccx.solved_by("CCX_TIMEOUT pc=WINDER") == "WINDER"
    assert ccx.solved_by("PYJOB_DONE 0 5 6 pc=A") == "A"
    assert ccx.solved_by("CCX_DONE 0 1073741824 2500") is None
    assert pyjob.parse_done("PYJOB_DONE 0 4220000000 660000 pc=A")[2] == 660.0


@pytest.mark.parametrize("tail, pc", [(" pc=NEWPC", "NEWPC"), ("", None)])
def test_the_result_record_names_the_pc_and_keeps_its_key(host_file, tmp_path, monkeypatch, tail, pc):
    """A whole solve() with CalculiX replaced; then the same case is found again, from a record with or without "pc"."""
    monkeypatch.setenv("PX2_FE_CACHE", str(tmp_path / "cache"))
    c = dict(name="cube", geometry={"box": [0, 0, 0, 4, 4, 4]}, material="steel", h=2.0, converge=False, allowable=100.0,
             fix=[fe.fix(fe.plane("x", 0))], loads=[fe.force(fe.plane("x", 4), [10.0, 0, 0])])
    key = fe.case_key(c)

    def fake(inp, timeout_s, threads=None):
        (inp.parent / f"{inp.stem}.frd").write_text("", encoding="utf-8")
        return "CCX_DONE 0 1073741824 2500" + tail, None
    monkeypatch.setattr(ccx, "_run_winder_direct", fake)
    monkeypatch.setattr(ccx, "read_frd", lambda p, n: {"DISP": api.np.zeros((n, 3)), "STRESS": api.np.ones((n, 6))})
    monkeypatch.setattr(ccx, "read_reactions", lambda p: {"FIX0": [-10.0, 0.0, 0.0], "FIXALL": [-10.0, 0.0, 0.0]})
    r = fe.solve(c, quiet=True)
    rec = json.loads((tmp_path / "cache" / key / "result.json").read_text(encoding="utf-8"))
    assert rec.get("pc") == pc and ("pc" in rec) == (pc is not None) and rec["where"] == "winder"
    good(host_file)                                    # another solve PC: the key and the stored result stay
    case._solve_host_file.cache_clear()
    monkeypatch.setattr(ccx, "run_ccx", lambda *a, **k: pytest.fail("solved again"))
    r2 = fe.solve(c, quiet=True)
    assert r2["cached"] and r2["key"] == r["key"] == key and r2["peak_vm"] == r["peak_vm"]
    assert ("(PC NEWPC)" in r2.summary) == (pc is not None)


def load_runner(monkeypatch, log: Path):
    monkeypatch.setenv("PX2_WINDER_RUNNER_LOG", str(log))
    monkeypatch.setenv("PX2_WINDER_DIRECT", os.environ.get("PX2_WINDER_DIRECT", ""))    # the runner sets it: put back after
    monkeypatch.setattr(ccx, "_ssh", ccx._ssh)                                          # the runner replaces it: same
    spec = importlib.util.spec_from_file_location("winder_runner_sh", case.REPO / "run2" / "coord" / "winder_runner.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_runner_takes_its_memory_from_the_file(host_file, tmp_path, monkeypatch):
    assert load_runner(monkeypatch, tmp_path / "r.log").RAM_BUDGET_GB == 12.5      # no file: Winder
    good(host_file)
    case._solve_host_file.cache_clear()
    r = load_runner(monkeypatch, tmp_path / "r.log")
    assert r.RAM_BUDGET_GB == 28.5 and r.SOLVE_HOST["host"] == "newpc"


def test_the_runner_does_not_start_on_a_broken_file(host_file, tmp_path, monkeypatch):
    host_file.write_text("{", encoding="utf-8")
    with pytest.raises(FEError, match="solve_host.json"):
        load_runner(monkeypatch, tmp_path / "r.log")
    assert "not started" in (tmp_path / "r.log").read_text(encoding="utf-8")


# ---------------------------------------------------------------- solves on this PC (12-31: the run moved to one that solves for itself)
def _program(tmp_path, text: str) -> str:
    """A job CalculiX's place is taken by: python runs <job>. The base interpreter, as a venv's is only a launcher."""
    (tmp_path / "job.py").write_text(text, encoding="utf-8")
    return getattr(sys, "_base_executable", sys.executable)


def test_a_local_solve_past_the_memory_limit_is_stopped(tmp_path, monkeypatch):
    monkeypatch.setattr(ccx, "WINDER_MAX_GB", 0.25)
    exe = _program(tmp_path, "import time\nb=[]\nfor _ in range(200):\n    b.append(bytearray(8<<20)); time.sleep(0.02)\n"
                             "open('ended','w').close()\n")
    out = ccx._run_local(exe, tmp_path, "job.py", 1, 60.0)
    kind, peak, pc = out.split()
    assert kind == "CCX_MEMORY" and int(peak) > 0.25 * 2**30 and pc == f"pc={case.this_pc()}"
    assert not (tmp_path / "ended").exists()


def test_a_local_solve_below_the_limit_ends_and_gives_its_peak(tmp_path):
    exe = _program(tmp_path, "import time\nb=bytearray(150<<20); time.sleep(0.6)\n")
    out = ccx._run_local(exe, tmp_path, "job.py", 1, 60.0)
    kind, code, peak, _, _ = out.split()
    assert (kind, code) == ("CCX_DONE", "0") and 150 * 2**20 < int(peak) < 400 * 2**20


def test_the_memory_message_names_the_pc_that_stopped_it(tmp_path, monkeypatch):
    (tmp_path / "ccx.exe").write_text("", encoding="utf-8")
    monkeypatch.setenv("PX2_CCX", str(tmp_path / "ccx.exe"))
    monkeypatch.setattr(ccx, "_run_local", lambda *a: "CCX_MEMORY 99 pc=THISPC")
    with pytest.raises(FEError, match="past 12 GB on THISPC and was stopped"):
        ccx.run_ccx(tmp_path / "a.inp", where="local")


def test_threads_of_a_local_solve(tmp_path, monkeypatch):
    f = tmp_path / "local.json"
    monkeypatch.setattr(case, "LOCAL_FILE", str(f))
    monkeypatch.delenv("PX2_FE_THREADS", raising=False)
    assert case.settings()["threads_local"] == 4                 # no file
    for text, n in (('{"solve_threads": 8}', 8), ('{"pc": "x"}', 4), ('{"solve_threads": 0}', 4), ("not json", 4), ("[]", 4)):
        f.write_text(text, encoding="utf-8")
        assert case.settings()["threads_local"] == n, text
    f.write_text('{"solve_threads": 8}', encoding="utf-8")
    monkeypatch.setenv("PX2_FE_THREADS", "2")
    assert case.settings()["threads_local"] == 2
