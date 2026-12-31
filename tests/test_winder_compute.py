"""Winder compute (audit 12-21, P-I): the runner's two lanes, the pyjob path checks and the memory gate.
No ssh, no solver, no browser: pure functions, and the runner's main loop on a temp queue with fake solves (2 s)."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import sys
import tarfile
import threading
import time
import types
from pathlib import Path

import pytest

from tools.fe import memgate, pyjob
from tools.fe.case import FEError

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def runner():
    old = os.environ.get("PX2_WINDER_DIRECT")
    spec = importlib.util.spec_from_file_location("winder_runner_t", REPO / "run2" / "coord" / "winder_runner.py")
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    finally:   # the runner sets PX2_WINDER_DIRECT=1 for itself; other tests must not see it
        if old is None:
            os.environ.pop("PX2_WINDER_DIRECT", None)
        else:
            os.environ["PX2_WINDER_DIRECT"] = old
    return mod


PC16, PC32 = 15.9, 31.7      # installed GB as Windows counts them


@pytest.fixture(autouse=True)
def a_16_gb_pc(monkeypatch):
    """The cases below are a 16 GB PC's whichever PC runs them; the 32 GB cases set PC32 themselves."""
    monkeypatch.setattr(memgate, "installed_gb", lambda: PC16)


# ---------------------------------------------------------------------------------------------- runner lanes
def test_short_jobs_do_not_wait_behind_a_long_one(runner):
    busy = {"long": 4.8, "short": None}
    assert runner.pick_lane(True, 2.0, busy, long_waiting=False, away=False) == "short"
    assert runner.pick_lane(False, 2.0, busy, long_waiting=False, away=False) is None


def test_long_job_never_takes_the_short_lane_and_is_not_starved(runner):
    busy = {"long": None, "short": 1.0}
    assert runner.pick_lane(False, 5.0, busy, long_waiting=False, away=False) == "long"
    # a short job does not take the free long lane while a long job is waiting for it
    assert runner.pick_lane(True, 1.0, {"long": None, "short": 1.0}, long_waiting=True, away=False) is None
    assert runner.pick_lane(True, 1.0, {"long": None, "short": 1.0}, long_waiting=False, away=False) == "long"


def test_two_jobs_only_when_their_peaks_fit_winder(runner):
    big = runner.RAM_BUDGET_GB - 1.0
    assert runner.pick_lane(True, 2.0, {"long": big, "short": None}, False, False) is None
    assert runner.pick_lane(True, 0.5, {"long": big, "short": None}, False, False) == "short"
    # a job bigger than the budget still runs alone
    assert runner.pick_lane(False, 17.0, {"long": None, "short": None}, False, False) == "long"


def test_away_runs_one_job_at_a_time(runner):
    assert runner.pick_lane(True, 1.0, {"long": None, "short": None}, False, True) == "long"
    assert runner.pick_lane(True, 1.0, {"long": 3.0, "short": None}, False, True) is None


def test_threads_share_the_six_cores(runner):
    assert runner.threads_for("long", {"long": None, "short": None}, 6) == 6
    assert runner.threads_for("long", {"long": None, "short": 1.0}, 6) == 4
    assert runner.threads_for("short", {"long": 5.0, "short": None}, 6) == 2


def test_predict_prefers_declared_then_history_then_size(runner):
    hist = {"midbr_a": {"secs": 210.0, "peak_gb": 9.7}}
    assert runner.predict({"expect_s": 30, "peak_gb": 1}, "midbr_a", 10**7, hist)[2] == "declared"
    e, pk, how = runner.predict({}, "midbr_a", 10**7, hist)
    assert (e, pk, how) == (210.0, 9.7, "last run") and not runner.is_short(e, pk)   # short in time, too big
    e, pk, _ = runner.predict({"nonlinear": False}, "new", 8 * 10**6, hist)
    assert runner.is_short(e, pk)                       # linear 8 MB: about 74 s, 2.7 GB
    e, pk, _ = runner.predict({}, "new", 8 * 10**6, hist)
    assert not runner.is_short(e, pk)                   # unknown linearity counts as nonlinear (long)


def test_history_from_the_runner_log(runner, tmp_path):
    log = tmp_path / "winder_runner.log"
    log.write_text(
        "[t] solve done  1_2_ab: job_a.inp in 220.0s -> CCX_DONE 0 9739669504 208334\n"
        "[t] solve done  1_2_cd: job_b.inp in 5.0s -> CCX_DONE 1 100 5000\n"
        "[t] solve start 1_2_ef on msi (Winder away): x\n", encoding="utf-8")
    h = runner.load_history(log)
    assert set(h) == {"job_a"} and h["job_a"]["secs"] == pytest.approx(208.334)
    assert h["job_a"]["peak_gb"] == pytest.approx(9.07, abs=0.01)


def _wait(rid, nodes=None, short=False, peak=2.0, how="declared", op="solve", prio=0.0):
    return (rid, None, {"op": op, "n_nodes": nodes}, None, short, peak, f"expect 900 s, {peak} GB by {how}", prio)


def test_a_waiting_long_solve_fills_the_idle_short_lane(runner):
    busy = {"long": 5.0, "short": None}
    line = [_wait("a", 200_000), _wait("b", 85_000), _wait("c", 39_000), _wait("d", 20_000), _wait("e")]
    assert runner.pick_filler(line, busy, 0.0) == ("c", 2.0)              # up to 40k at once, oldest first
    assert runner.pick_filler(line, busy, 299.0) == ("c", 2.0)
    assert runner.pick_filler(line, busy, 301.0) == ("b", 2.0)            # up to 90k after 5 idle minutes
    none = (None, 0.0)
    assert runner.pick_filler(line, {"long": 5.0, "short": 1.0}, 0.0) == none
    assert runner.pick_filler(line, {"long": None, "short": None}, 0.0) == none
    assert runner.pick_filler([*line, _wait("s", short=True)], busy, 999.0) == none     # a real short job waits
    assert runner.pick_filler([_wait("p", 9_000, op="pyjob"), _wait("q", "9000")], busy, 999.0) == none


def test_a_filler_keeps_the_memory_rule(runner):
    line = [_wait("a", 38_000, peak=6.0), _wait("b", 22_000, peak=0.7, how="inp size, nonlinear")]
    assert runner.pick_filler(line, {"long": runner.RAM_BUDGET_GB - 6.0, "short": None}, 0.0) == ("a", 6.0)
    # a does not fit; b counts 2.0 GB, not the low guess from its size
    assert runner.pick_filler(line, {"long": runner.RAM_BUDGET_GB - 2.0, "short": None}, 0.0) == ("b", 2.0)
    assert runner.pick_filler(line, {"long": runner.RAM_BUDGET_GB - 1.9, "short": None}, 0.0) == (None, 0.0)


def test_priority_from_the_side_file_or_the_request(runner, tmp_path):
    assert runner.read_priority(tmp_path) == {}
    for bad in ("not json", "[1]"):
        (tmp_path / runner.PRIORITY_NAME).write_text(bad, encoding="utf-8")
        assert runner.read_priority(tmp_path) == {}
    (tmp_path / runner.PRIORITY_NAME).write_text('{"77": 5, "1_77_ab": 9}', encoding="utf-8")
    table = runner.read_priority(tmp_path)
    assert runner.priority_of("1_77_ab", {}, table) == 9 and runner.priority_of("2_77_cd", {"priority": 1}, table) == 5
    assert runner.priority_of("3_8_ef", {"priority": 2}, table) == 2
    for req in ({}, {"priority": None}, {"priority": "high"}, {"priority": float("nan")}):
        assert runner.priority_of("plain", req, table) == 0


def test_a_wrong_short_declaration_counts_as_long(runner):
    hist = {"slow": {"secs": 1700.0, "peak_gb": 3.0}, "near": {"secs": 500.0, "peak_gb": 3.0}}
    e, pk, how = runner.predict({"expect_s": 200, "peak_gb": 4}, "slow", 10**6, hist)
    assert (e, pk) == (1700.0, 4.0) and "last run" in how and not runner.is_short(e, pk)
    assert runner.predict({"expect_s": 200, "peak_gb": 4}, "near", 10**6, hist) == (200.0, 4.0, "declared")
    assert runner.predict({"expect_s": 900, "peak_gb": 4}, "slow", 10**6, hist) == (900.0, 4.0, "declared")


def test_a_long_job_waiting_for_memory_is_not_overtaken(runner):
    busy = {"long": None, "short": 5.0}
    assert runner.pick_lane(False, 9.0, busy, long_waiting=False, away=False) is None
    assert runner.pick_lane(False, 2.0, busy, long_waiting=True, away=False) is None


class _Sim:
    """main() on a temp queue: solves are fake and end when the test says so; time is the test's own clock."""

    def __init__(self, runner, tmp_path, monkeypatch):
        self.r, self.t, self.q = runner, 1000.0, tmp_path / "_winder_queue"
        self.q.mkdir()
        self.tmp, self.started, self.ends = tmp_path, [], {}
        monkeypatch.setenv("PX2_FE_CACHE", str(tmp_path))
        monkeypatch.setattr(runner, "LOG_PATH", tmp_path / "runner.log")
        monkeypatch.setattr(runner.ccx, "winder_ok", lambda: True)
        monkeypatch.setattr(runner.ccx, "_run_winder_direct", self._solve)
        monkeypatch.setattr(runner, "time", types.SimpleNamespace(
            time=lambda: self.t, strftime=time.strftime, sleep=self._sleep))

    def _solve(self, inp, timeout_s, threads=None):
        self.started.append(inp.stem)
        assert self.ends.setdefault(inp.stem, threading.Event()).wait(20)
        return "CCX_DONE 0 1000000000 1000", None

    def add(self, name, size=1, **req):
        (self.tmp / f"{name}.inp").write_bytes(b"*" * size)
        rid = f"{1000 + len(self.ends)}_{req.pop('pid', 5)}_{name}"
        self.ends[name] = threading.Event()
        body = {"id": rid, "op": "solve", "inp_path": str(self.tmp / f"{name}.inp"), "timeout_s": 60.0, **req}
        (self.q / f"req_{rid}.json").write_text(json.dumps(body), encoding="utf-8")

    def end(self, name):
        self.ends[name].set()
        stop = time.time() + 10
        while time.time() < stop and (list(self.q.glob(f"req_*_{name}.json")) or name in self._lanes()):
            time.sleep(0.01)

    def _lanes(self):
        fr = sys._getframe()
        while fr and fr.f_code.co_name != "main":
            fr = fr.f_back
        return [j["req_id"].split("_")[2] for j in fr.f_locals["lanes"].values() if j]

    def _sleep(self, _):
        time.sleep(0.03)      # lets the lane threads reach the fake solve
        try:
            next(self.steps)
        except StopIteration:
            raise KeyboardInterrupt from None

    def play(self, steps):
        self.steps = steps
        try:
            assert self.r.main() == 0
        finally:
            for e in self.ends.values():
                e.set()
            for th in threading.enumerate():    # a late lane thread would write to the run's own log
                if th.name in ("winder-long", "winder-short"):
                    th.join(10)


@pytest.fixture
def sim(runner, tmp_path, monkeypatch):
    return _Sim(runner, tmp_path, monkeypatch)


LONG = {"expect_s": 2000.0, "peak_gb": 4.0}


def test_the_runner_fills_its_short_lane_from_the_queue(sim):
    sim.add("run", n_nodes=200_000, **LONG)
    sim.add("big", n_nodes=200_000, **LONG)
    sim.add("mid", n_nodes=80_000, **LONG)
    sim.add("old", 2_000_000, n_nodes=30_000, nonlinear=True)      # an old request: nothing declared, no priority

    def steps():
        yield
        yield
        assert sim.started == ["run", "old"]            # small enough at once
        sim.end("old")
        yield
        sim.t += 290
        yield
        assert sim.started == ["run", "old"]
        sim.t += 20
        yield
        assert sim.started == ["run", "old", "mid"]     # 5 idle minutes later
        sim.end("run")
        yield
        assert sim.started == ["run", "old", "mid", "big"]
    sim.play(steps())
    assert "fills the idle short lane" in (sim.tmp / "runner.log").read_text(encoding="utf-8")


def test_the_runner_takes_higher_priority_first(sim):
    for name, extra in (("run", {}), ("plain", {}), ("own", {"priority": 3}), ("side", {"pid": 77}), ("last", {})):
        sim.add(name, n_nodes=200_000, **LONG, **extra)
    (sim.q / "priority.json").write_text('{"77": 10}', encoding="utf-8")

    def steps():
        yield
        for name in ("side", "own", "run", "plain", "last"):
            assert sim.started[-1] == name
            sim.end(name)
            yield
    sim.play(steps())


def test_short_jobs_go_first_while_a_wrong_estimate_holds_their_lane(sim):
    short = {"expect_s": 60.0, "peak_gb": 1.0}
    sim.add("run", **LONG)
    sim.add("wrong", **short)

    def steps():
        yield
        assert sorted(sim.started) == ["run", "wrong"]
        sim.add("next", **LONG)
        sim.add("quick", **short)
        sim.t += 599
        yield
        assert len(sim.started) == 2
        sim.t += 2
        sim.end("run")
        yield
        assert sim.started[2:] == ["quick"]
        sim.end("quick")
        yield
        assert sim.started[2:] == ["quick", "next"]     # the long one is next, in its own lane
    sim.play(steps())


# ---------------------------------------------------------------------------------------------- pyjob paths
def test_paths_map_to_the_same_place_both_ways(tmp_path):
    wt, cache = tmp_path / "wt", tmp_path / "cache"
    (wt / "docs").mkdir(parents=True)
    cache.mkdir()
    assert pyjob.map_local(cache / "k1" / "fields.npz", wt, cache) == "fe_cache/k1/fields.npz"
    assert pyjob.map_local("docs/a.json", wt, cache) == "repo/docs/a.json"
    assert pyjob.unmap("fe_cache/k1/fields.npz", wt, cache) == (cache / "k1" / "fields.npz").resolve()
    with pytest.raises(FEError):
        pyjob.map_local(tmp_path / "elsewhere.txt", wt, cache)
    for bad in ("repo/../x", "fe_cache/a/../../b", "other/x", "repo/a b", "repo"):
        with pytest.raises(FEError):
            pyjob.unmap(bad, wt, cache)


def test_script_and_argument_rules():
    assert pyjob._safe_rel("docs/fe/x.py", pyjob.SCRIPT_RE) == "docs/fe/x.py"
    for bad in ("run2/run2.py", "docs/../x.py", "docs/fe/x.txt"):
        with pytest.raises(FEError):
            pyjob._safe_rel(bad, pyjob.SCRIPT_RE)
    assert pyjob.ARG_RE.fullmatch("--force") and not pyjob.ARG_RE.fullmatch("a;b") and not pyjob.ARG_RE.fullmatch("a b")


def test_parse_done_lines():
    assert pyjob.parse_done("PYJOB_DONE 0 4220000000 660000") == (0, pytest.approx(3.93, abs=0.01), 660.0)
    for out in ("PYJOB_TIMEOUT", "PYJOB_BADINPUT hash fe_cache/k/fields.npz", "something else"):
        with pytest.raises(FEError):
            pyjob.parse_done(out)


def _tgz(path: Path, files: dict) -> None:
    with tarfile.open(path, "w:gz") as t:
        for name, data in files.items():
            ti = tarfile.TarInfo(name)
            ti.size = len(data)
            t.addfile(ti, io.BytesIO(data))


def test_results_are_checked_and_placed(tmp_path):
    import hashlib
    wt, cache, stage = tmp_path / "wt", tmp_path / "cache", tmp_path / "stage"
    for d in (wt, cache, stage):
        d.mkdir()
    a, b = b"stations", b'{"n": 1}'
    man = {"files": {"fe_cache/st_v7/stations.npz": hashlib.sha256(a).hexdigest(),
                     "repo/docs/fe/summary.json": hashlib.sha256(b).hexdigest()}}
    _tgz(stage / "out.tgz", {"out_manifest.json": json.dumps(man).encode(), "pyjob.log": b"done\n",
                             "fe_cache/st_v7/stations.npz": a, "repo/docs/fe/summary.json": b,
                             "../escape.txt": b"x"})
    got = pyjob.unpack_results(stage / "out.tgz", stage)
    assert set(got) == set(man["files"])
    assert pyjob.outputs_found(got, ["fe_cache/st_v7", "repo/docs/fe/other.json"]) == ["fe_cache/st_v7"]
    job = {"worktree": wt.resolve()}
    pyjob.place_results(got, job, cache)
    assert (cache / "st_v7" / "stations.npz").read_bytes() == a
    assert (wt / "docs" / "fe" / "summary.json").read_bytes() == b
    assert not (tmp_path / "escape.txt").exists()


def test_a_damaged_result_is_refused(tmp_path):
    stage = tmp_path / "stage"
    stage.mkdir()
    man = {"files": {"fe_cache/k/x.npz": "0" * 64}}
    _tgz(stage / "out.tgz", {"out_manifest.json": json.dumps(man).encode(), "fe_cache/k/x.npz": b"data"})
    with pytest.raises(FEError, match="checksum"):
        pyjob.unpack_results(stage / "out.tgz", stage)


# ---------------------------------------------------------------------------------------------- memory gate
def test_cad_resync_would_have_started_at_once():
    # CAD-RESYNC-1220: peak 3.93 GB, free RAM 2.9-4.1 GB, free commit >= 11.8 GB; it waited 1.5-2 h for ">= 8 GB"
    assert memgate.fits(3.93, (3.2, 11.8))[0]
    assert not memgate.fits(3.93, (3.2, 7.0))[0]          # commit is the hard limit
    assert not memgate.fits(3.93, (2.0, 20.0))[0]
    assert not memgate.fits(9.7, (14.0, 40.0))[0]          # above 6 GB: Winder only


def test_wait_for_memory_needs_the_room_held():
    t = [0.0]
    reads = iter([(1.0, 3.0), (4.0, 12.0), (4.0, 12.0), (4.0, 12.0)])
    why = memgate.wait_for_memory(3.93, hold_s=20.0, poll_s=15.0, read=lambda: next(reads),
                                  sleep=lambda s: t.__setitem__(0, t[0] + s), now=lambda: t[0], say=lambda m: None)
    assert "commit" in why and t[0] == 45.0
    with pytest.raises(FEError):
        memgate.wait_for_memory(7.0, read=lambda: (20.0, 40.0))


def test_a_solve_run_here_while_winder_is_away_gives_the_next_estimate(runner, tmp_path, monkeypatch):
    """The run on a PC that solves for itself (12-31): away for good, and it still learns times and peaks."""
    q = tmp_path / "_winder_queue"
    q.mkdir()
    (q / "winder_away.json").write_text('{"from": "2026-01-01T00:00:00"}', encoding="utf-8")
    monkeypatch.setattr(runner, "LOG_PATH", tmp_path / "runner.log")
    monkeypatch.setattr(runner, "settings", lambda: {"cache": str(tmp_path), "threads_winder": 6})
    monkeypatch.setattr(runner, "run_here", lambda inp, t, careful, expected: f"CCX_DONE 0 {3 * 2**30} 41000 pc=HERE")
    monkeypatch.setattr(runner, "this_pc", lambda: "HERE")

    def add(n: int) -> None:
        (tmp_path / "job.inp").write_text("x", encoding="utf-8")
        (q / f"req_{n}_1_aa.json").write_text(json.dumps({"op": "solve", "inp_path": str(tmp_path / "job.inp")}), encoding="utf-8")

    def wait(n: int) -> None:
        for _ in range(200):
            if (q / f"resp_{n}_1_aa.json").exists():
                return
            real_sleep(0.05)
        raise AssertionError("no answer")
    real_sleep, state = time.sleep, {"n": 0}

    def step(_s: float) -> None:        # the runner's own pause: one request, its answer, the next, then stop
        state["n"] += 1
        if state["n"] in (1, 3):
            add(state["n"])
        elif state["n"] in (2, 4):
            wait(state["n"] - 1)
            real_sleep(0.1)
        elif state["n"] > 4:
            raise KeyboardInterrupt
    monkeypatch.setattr(runner, "time", types.SimpleNamespace(**{k: getattr(time, k) for k in ("time", "strftime")}, sleep=step))
    seen = []
    old = runner.predict
    monkeypatch.setattr(runner, "predict", lambda *a: seen.append(old(*a)) or seen[-1])
    assert runner.main() == 0
    assert seen[0][2].startswith("inp size") and seen[-1] == (41.0, 3.0, "last run")
    log = (tmp_path / "runner.log").read_text(encoding="utf-8")
    assert "on HERE (Winder away)" in log and "msi" not in log
    assert runner.load_history(tmp_path / "runner.log")["job"] == {"secs": 41.0, "peak_gb": 3.0}


# ---------------------------------------------------------------------------------------------- a 32 GB PC (SOLVE-ROOM)
@pytest.mark.parametrize("installed, limit, beyond", [(0.0, 6.0, 0.0), (PC16, 6.0, 0.0), (23.7, 6.0, 3.7), (PC32, 11.7, 11.7)])
def test_the_python_limit_follows_the_installed_memory(monkeypatch, installed, limit, beyond):
    monkeypatch.setattr(memgate, "installed_gb", lambda: installed)
    assert memgate.local_max_gb() == pytest.approx(limit) and memgate.beyond_reserve_gb() == pytest.approx(beyond)


def test_a_python_job_above_6_gb_runs_on_a_32_gb_pc(monkeypatch):
    monkeypatch.setattr(memgate, "installed_gb", lambda: PC32)
    assert memgate.fits(9.7, (14.0, 40.0))[0]
    assert not memgate.fits(9.7, (14.0, 15.0))[0]          # the start conditions are the same: 1.2 x 9.7 + 4 = 15.6 GB
    assert not memgate.fits(9.7, (5.0, 40.0))[0]
    assert not memgate.fits(12.0, (30.0, 60.0))[0]
    with pytest.raises(FEError, match="above this PC's 11.7 GB limit.*make the job smaller"):
        memgate.wait_for_memory(12.0, read=lambda: (30.0, 60.0))


def test_a_guessed_peak_counts_at_a_careful_value(runner):
    for how, f in (("inp size, nonlinear", 2.7), ("inp size, linear", 1.8), ("last run", 1.7), ("declared", 1.6),
                   ("last run, declared 60 s", 1.7), ("something new", 2.7)):
        assert runner.careful_peak(2.0, f"expect 9 s, 2.0 GB by {how}") == pytest.approx(2.0 * f), how
    assert runner.careful_peak(9.0, "last run") == runner.ccx.WINDER_MAX_GB == 12.0      # no solve gets past its stop


def test_room_for_a_second_solve(runner, monkeypatch):
    free = (20.0, 25.0)
    assert not runner.room_beside(1.0, 1.0, 0.0, free, 4, 24)[0]            # 16 GB: never
    monkeypatch.setattr(memgate, "installed_gb", lambda: PC32)
    assert runner.room_beside(5.3, 5.3, 0.0, free, 8, 24)[0]
    assert not runner.room_beside(5.3, 5.3, 0.0, free, 8, 12)[0]            # threads of both within the PC's
    assert not runner.room_beside(6.0, 6.0, 0.0, (28.0, 40.0), 8, 24)[0]    # both peaks within 11.7 GB
    assert not runner.room_beside(5.3, 5.3, 0.0, (20.0, 16.0), 8, 24)[0]    # 1.2 x 10.6 + 4 = 16.7 GB of commit
    assert runner.room_beside(5.3, 5.3, 3.0, (20.0, 16.0), 8, 24)[0]        # the first one holds 3 GB of it already
    assert not runner.room_beside(5.3, 5.3, 8.0, (20.0, 25.0), 8, 24)[0]    # the first one has outgrown its estimate
    assert not runner.room_beside(5.3, 5.3, 0.0, (6.0, 25.0), 8, 24)[0]     # 0.5 x 10.6 + 1 = 6.3 GB of RAM
    assert not runner.room_beside(5.3, 5.3, 0.0, None, 8, 24)[0]


def test_away_takes_a_second_solve_only_with_room_and_never_a_third(runner):
    one, two = {"long": 3.0, "short": None}, {"long": 3.0, "short": 3.0}
    assert runner.pick_lane(False, 1.0, one, False, True, room=True) == "short"
    assert runner.pick_lane(False, 1.0, {"long": None, "short": 3.0}, False, True, room=True) == "long"
    assert runner.pick_lane(True, 1.0, two, False, True, room=True) is None
    assert runner.pick_lane(True, 1.0, one, False, True, room=False) is None


def _here(sim, monkeypatch, installed):
    (sim.q / "winder_away.json").write_text('{"from": "1970-01-01T00:00:00+00:00"}', encoding="utf-8")
    monkeypatch.setattr(memgate, "installed_gb", lambda: installed)
    monkeypatch.setattr(memgate, "free_memory_gb", lambda: (20.0, 25.0))
    monkeypatch.setattr(sim.r, "ccx_now_gb", lambda: 0.0)
    monkeypatch.setattr(sim.r, "this_pc_threads", lambda: 1)
    monkeypatch.setattr(sim.r, "run_here", lambda inp, t, careful, expected: sim._solve(inp, t)[0])


def test_a_32_gb_pc_solves_two_at_a_time_in_order(sim, monkeypatch):
    _here(sim, monkeypatch, PC32)
    for name, gb in (("one", 3.0), ("two", 3.0), ("big", 5.0), ("small", 0.5)):
        sim.add(name, expect_s=2000.0, peak_gb=gb)

    def steps():
        yield
        yield
        assert sorted(sim.started) == ["one", "two"]
        sim.end("one")
        yield
        yield
        assert len(sim.started) == 2           # 1.6 x (3 + 5) GB is too much; the small one behind it does not overtake
        sim.end("two")
        yield
        yield
        assert sorted(sim.started[2:]) == ["big", "small"]
    sim.play(steps())
    log = (sim.tmp / "runner.log").read_text(encoding="utf-8")
    assert log.count("solve waits") == 1 and "over the 11.7 GB beyond this PC's reserve" in log


def test_a_16_gb_pc_solves_one_at_a_time(sim, monkeypatch):
    _here(sim, monkeypatch, PC16)
    for name in ("one", "two"):
        sim.add(name, expect_s=20.0, peak_gb=0.5)

    def steps():
        yield
        yield
        assert sim.started == ["one"]
        sim.end("one")
        yield
        yield
        assert sim.started == ["one", "two"]
    sim.play(steps())


# ---------------------------------------------------------------------------------------------- the first solve too (SOLVE-GUARD)
def _gated(sim, monkeypatch, installed):
    """The runner's real run_here with only CalculiX replaced; the wait runs on the test's clock."""
    real = sim.r.run_here
    _here(sim, monkeypatch, installed)
    monkeypatch.setattr(sim.r, "run_here", real)
    monkeypatch.setattr(memgate, "solves_here", lambda: [])
    monkeypatch.setattr(memgate.StartLock, "NAME", f"Local\\px2_test_{os.getpid()}")
    wait = memgate.wait_for_room
    monkeypatch.setattr(memgate, "wait_for_room", lambda c, e, what, say: wait(
        c, e, what, say, sleep=lambda s: time.sleep(0.01), now=lambda: sim.t))

    def solver(exe, d, job, threads, timeout_s, careful_gb, release):
        release()
        return sim._solve(d / f"{job}.inp", timeout_s)[0]
    monkeypatch.setattr(sim.r.ccx, "_run_local", solver)


def test_the_first_solve_waits_for_memory_and_is_not_overtaken(sim, monkeypatch):
    _gated(sim, monkeypatch, PC32)
    free = [(20.0, 10.0)]
    monkeypatch.setattr(memgate, "free_memory_gb", lambda: free[0])
    sim.add("big", expect_s=2000.0, peak_gb=5.0)              # 1.6 x 5 GB: needs 13.6 GB of commit
    sim.add("small", expect_s=20.0, peak_gb=0.5)

    def steps():
        yield
        yield
        yield
        assert sim.started == []
        free[0] = (20.0, 25.0)
        for _ in range(20):
            yield
        assert sorted(sim.started) == ["big", "small"]
    sim.play(steps())
    log = (sim.tmp / "runner.log").read_text(encoding="utf-8")
    assert "solve big waits for memory: needs RAM 5.0 / commit 13.6 GB" in log and "free RAM 20.0 / commit 10.0 GB" in log


def test_a_first_solve_that_never_fits_answers_and_the_next_one_runs(sim, monkeypatch):
    _gated(sim, monkeypatch, PC32)
    monkeypatch.setattr(memgate, "free_memory_gb", lambda: (20.0, 7.0))
    sim.add("big", expect_s=2000.0, peak_gb=5.0)              # even its expected 5 GB needs 10 GB of commit
    sim.add("small", expect_s=20.0, peak_gb=0.5)

    def steps():
        for t in (0, 3500, 101):
            sim.t += t
            yield
            yield
            yield
        for _ in range(20):
            yield
        assert sim.started == ["small"]
    sim.play(steps())
    (answer,) = [json.loads(p.read_text(encoding="utf-8")) for p in sim.q.glob("resp_*_big.json")]
    assert not answer["ok"] and "no room for solve big on this PC after 60 min" in answer["error"]
