"""Winder compute (audit 12-21, P-I): the runner's two lanes, the pyjob path checks and the memory gate.
Pure functions only: no ssh, no solver, no browser (well under a second)."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import tarfile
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
