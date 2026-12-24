"""gmsh must not leave this process with a cut PATH: the next test that starts git then fails (tools/process_env.py)."""

from __future__ import annotations

import os
import subprocess
import sys

import pytest

from tools import process_env

STEP = process_env.__file__.replace("\\", "/").rsplit("/", 2)[0] + "/docs/cad/TRIG-STOP-TRIM/TriggerLeft_before.step"


def _child_env() -> list[str]:
    probe = "import os; print(os.environ.get('PATH', '')); print(os.environ.get('PYTHONPATH', ''))"
    return subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, check=True).stdout.splitlines()[:2]


def _here() -> list[str]:
    return [os.environ.get("PATH", ""), os.environ.get("PYTHONPATH", "")]


def test_step_volume_leaves_the_process_environment_alone():
    pytest.importorskip("gmsh")
    from tools.fe.field_shape import step_volume

    assert step_volume(STEP) > 0
    assert _child_env() == _here()


@pytest.mark.skipif(os.name != "nt", reason="gmsh changes the Windows process block only")
def test_1_a_test_that_leaves_a_cut_path():
    """First half of a pair: leaves the PATH cut on purpose; conftest.py puts it back once this test is over."""
    import ctypes

    ctypes.windll.kernel32.SetEnvironmentVariableW("PATH", "C:/nowhere")
    ctypes.windll.kernel32.SetEnvironmentVariableW("PYTHONPATH", "C:/nowhere")


def test_2_does_not_break_the_next_test():
    assert _child_env() == _here()
