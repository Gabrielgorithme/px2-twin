"""Reviewer wrapper: runs docs/trigger_v2/gate3_tolerance.py unmodified on Windows.

The driver asks multiprocessing for the "fork" context, which Windows does not have. This wrapper maps it to
"spawn" and sets GATE3_RUNS_DIR (the runner passes no extra environment). Same CLI as the driver:
    python docs/trigger_v2/viz/review/gate3_win.py corners audit_out/review_runs/corners.jsonl
Optional env REVIEW_PROCS caps the worker count.
"""
import multiprocessing as mp
import os
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
os.environ.setdefault("GATE3_RUNS_DIR", str(ROOT / "audit_out" / "review_runs"))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v2"))
import gate3_tolerance as G3  # noqa: E402

_orig_get_context = mp.get_context


def _get_context(method=None):
    return _orig_get_context("spawn" if method == "fork" else method)


mp.get_context = _get_context

if __name__ == "__main__":
    mp.freeze_support()
    mode = sys.argv[1]
    if mode == "mc":
        G3.mc(*sys.argv[2:6])
    elif mode == "r14":
        G3.r14(*sys.argv[2:])
    elif mode == "corners":
        G3.corners(sys.argv[2])
    else:
        raise SystemExit(f"unknown mode {mode}")
