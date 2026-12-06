"""Engine nodes shared between the processes of one test-suite run (run2 FASTMERGE, 12-04). Off unless asked.

Why: about twenty test files each build their own ``TwinEngine`` and run the same presets, so the same latch and
shot solves (30 to 40 s each) were recomputed in every file and in every shard of the merge suite.

How: when the environment variable ``PX2_TWIN_NODE_CACHE`` names a folder, ``TwinEngine.run`` looks there for a node
it has not got in memory, under the engine's own content key (sim, version, design slice, CAD, upstream hashes,
calibration), and writes what it computes. Nothing else changes: the value is what ``sim.run`` returned, pickled.

What keeps it honest:
  * the folder is made new for each suite run by whoever sets the variable (run2.py), on one checked-out tree, and
    is thrown away after it: an entry can never outlive the code that computed it;
  * only the registered sims are shared (``px2_twin.sims.<name>.sim.SIM`` itself): a stand-in sim built by a test
    always runs;
  * a test that changes a sim's internals must not be served a node computed without that change: the repository
    ``conftest.py`` turns sharing off (``set_enabled(False)``) for every test file that patches anything
    (``monkeypatch``, ``mock``, ``setattr``), so those tests compute everything themselves, as before;
  * ``cache_hits`` keeps its meaning (reused inside this engine): a node read from the folder reports False.

The product (API server, CLI) never sets the variable, so it is unaffected.
"""

from __future__ import annotations

import os
import pickle
import re
import sys
import time
from pathlib import Path
from typing import Any

ENV = "PX2_TWIN_NODE_CACHE"
WAIT_S = 300.0  # how long to wait for another process that is computing the same node before computing it too
_enabled = True
# A test file with any of these in its text may change a sim's internals: its tests get no shared node.
PATCH_WORDS = re.compile(r"monkeypatch|mock|setattr\(|importlib\.reload|sys\.modules|sys\.path\.insert[^\n]*docs")
_patches: dict[str, bool] = {}


def file_patches(path: str) -> bool:
    """True when the test file at ``path`` patches anything, by its text (or cannot be read)."""
    if path not in _patches:
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                _patches[path] = bool(PATCH_WORDS.search(f.read()))
        except OSError:
            _patches[path] = True
    return _patches[path]


def set_enabled(on: bool) -> None:
    """Sharing on or off for this process (the test harness turns it off around tests that patch internals)."""
    global _enabled
    _enabled = bool(on)


def folder() -> Path | None:
    d = os.environ.get(ENV, "")
    return Path(d) if d and _enabled and os.path.isdir(d) else None


def shareable(sim: Any) -> bool:
    """Only the unpatched sim instance its own package registers: not a subclass, a wrapper, a test's stand-in,
    or a sim whose class or instance `run` method has been replaced."""
    cls = type(sim)
    mod = cls.__module__
    cls_run = getattr(cls, "run", None)
    return (mod.startswith("px2_twin.sims.") and getattr(sys.modules.get(mod), "SIM", None) is sim
            and "run" not in vars(sim)
            and getattr(cls_run, "__module__", None) == mod
            and getattr(cls_run, "__qualname__", None) == f"{cls.__qualname__}.run")


def claim_or_wait(path: Path, wait_s: float = WAIT_S) -> bool:
    """True when ``path`` exists (now, or after waiting for the process that is computing it). False when the
    caller should compute it: nobody had claimed it (it is claimed for the caller now), or the wait ran out."""
    claim = path.with_name(path.name + ".claim")
    end = time.time() + wait_s
    while not path.exists():
        try:
            os.close(os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            return False
        except FileExistsError:
            if time.time() > end:
                return False
            time.sleep(0.5)
        except OSError:
            return False
    return True


def load(key: str) -> Any | None:
    """The stored node, or None. If another process is computing it right now, wait for it (bounded)."""
    d = folder()
    if d is None or not claim_or_wait(d / f"{key}.pkl"):
        return None
    try:
        return pickle.loads((d / f"{key}.pkl").read_bytes())
    except Exception:  # unreadable: compute it here
        return None


def store(key: str, value: Any) -> None:
    """Best effort and atomic: a failure here never fails a run."""
    d = folder()
    if d is None:
        return
    tmp = d / f"{key}.{os.getpid()}.tmp"
    try:
        tmp.write_bytes(pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL))
        os.replace(tmp, d / f"{key}.pkl")
    except Exception:
        try:
            tmp.unlink()
        except OSError:
            pass


def release(key: str) -> None:
    """The computation failed: let the next process that needs this node compute it at once instead of waiting."""
    d = folder()
    if d is not None:
        try:
            (d / f"{key}.pkl.claim").unlink()
        except OSError:
            pass
