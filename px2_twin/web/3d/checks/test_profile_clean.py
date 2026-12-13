"""PROF-CLEAN: browser profiles are removed after use, guarded to the one folder the run made (no browser needed).

Every folder here is made with mkdtemp in scratch/ (or pytest's tmp_path for the outside case) and removed by the test.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import browser_life as bl  # noqa: E402
from browser_lock import ENV as LOCK_ENV  # noqa: E402


def _fill(d: Path) -> None:
    (d / "Default" / "Cache").mkdir(parents=True)
    (d / "Default" / "Cache" / "data_0").write_bytes(b"x" * 4096)
    (d / "Local State").write_text("{}", encoding="utf-8")


@pytest.fixture()
def pair():
    """Two sibling profiles in scratch/: the one this run made, and a neighbour that must survive."""
    bl.SCRATCH.mkdir(exist_ok=True)
    mine = Path(tempfile.mkdtemp(prefix="px2pctest_", dir=str(bl.SCRATCH)))
    other = Path(tempfile.mkdtemp(prefix="px2pctest_", dir=str(bl.SCRATCH)))
    _fill(mine)
    _fill(other)
    try:
        yield mine, other
    finally:
        for d in (mine, other):
            if d.exists() and d.parent == bl.SCRATCH and d.name.startswith("px2pctest_"):
                bl.remove_profile(d, d, retry_s=0)


def test_removes_own_folder_and_leaves_neighbour(pair, monkeypatch):
    monkeypatch.delenv(bl.KEEP_ENV, raising=False)
    mine, other = pair
    assert bl.remove_profile(mine, mine) is True
    assert not mine.exists()
    assert other.is_dir() and (other / "Local State").exists()


def test_refuses_a_folder_it_did_not_make(pair, monkeypatch):
    monkeypatch.delenv(bl.KEEP_ENV, raising=False)
    mine, other = pair
    assert bl.remove_profile(other, mine) is False
    assert other.is_dir() and mine.is_dir()


def test_refuses_outside_scratch_and_scratch_itself(tmp_path, monkeypatch):
    monkeypatch.delenv(bl.KEEP_ENV, raising=False)
    out = tmp_path / "px2fake_prof"
    out.mkdir()
    _fill(out)
    assert bl.remove_profile(out, out) is False
    assert (out / "Local State").exists()
    assert bl.remove_profile(bl.SCRATCH, bl.SCRATCH) is False  # never scratch/ itself
    assert bl.SCRATCH.is_dir()
    deep = Path(tempfile.mkdtemp(prefix="px2pctest_", dir=str(bl.SCRATCH)))
    try:
        sub = deep / "child"
        sub.mkdir()
        assert bl.remove_profile(sub, sub) is False  # not a direct child of scratch/
        assert sub.is_dir()
    finally:
        bl.remove_profile(deep, deep, retry_s=0)
    assert not deep.exists()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows junctions")
def test_refuses_a_junction_and_keeps_its_target(pair, monkeypatch):
    monkeypatch.delenv(bl.KEEP_ENV, raising=False)
    mine, other = pair
    link = bl.SCRATCH / (mine.name + "_j")
    subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(other)], check=True, capture_output=True)
    try:
        assert bl.remove_profile(link, link) is False
        assert (other / "Local State").exists()
    finally:
        os.rmdir(link)  # removes the junction only, never its target
    assert (other / "Local State").exists()


def test_keep_env_keeps_the_profile(pair, monkeypatch):
    monkeypatch.setenv(bl.KEEP_ENV, "1")
    mine, _ = pair
    assert bl.remove_profile(mine, mine) is False
    assert mine.is_dir()


def test_headless_close_and_failed_launch_remove_their_profile(monkeypatch):
    """Headless with a stand-in that exits at once (python rejects the browser flags), then a launch that fails."""
    monkeypatch.delenv(bl.KEEP_ENV, raising=False)
    monkeypatch.setenv(LOCK_ENV, "off")  # no machine-wide browser turn for a non-browser
    hb = bl.Headless(sys.executable, 100, 100, [], [], tag="px2pctest_")
    prof = Path(hb.prof)
    assert prof.is_dir() and prof.parent == bl.SCRATCH
    hb.close(wait_s=0.5)
    assert hb.profile_removed and not prof.exists()

    before = set(bl.SCRATCH.glob("px2pctest_*"))
    with pytest.raises(OSError):
        bl.Headless(str(bl.SCRATCH / "no_such_browser.exe"), 100, 100, [], [], tag="px2pctest_")
    assert set(bl.SCRATCH.glob("px2pctest_*")) == before
