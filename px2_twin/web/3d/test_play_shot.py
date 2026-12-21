"""Alias for test_toy_shot.py::test_play_shot (TRIG-INSERT, 12-21): the run's targeted list names this file. The test itself lives
in test_toy_shot.py, unchanged; this file only lets it be named by its function's name. conftest.py collects this file only
when it is named on the command line, and runs one copy when both files are named."""

from test_toy_shot import test_play_shot  # noqa: F401
