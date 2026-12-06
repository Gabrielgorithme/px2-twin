"""Engine nodes shared inside one suite run (px2_twin/core/node_cache.py, run2 FASTMERGE).

What must hold: off unless the folder is named; a second engine (another test file, another shard) gets the stored
node and the same result; a stand-in sim is never stored or served; a test file that patches anything gets no
shared node, and such files are recognised (the repository conftest.py applies the rule).

This file changes the process environment by hand (try/finally) and names the switch explicitly, because a file
using pytest's patching fixture is, by the rule under test, never given a shared node.
"""

from __future__ import annotations

import os
import pickle
from typing import ClassVar

import pytest
from pydantic import BaseModel

from px2_twin.core import node_cache
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.registry import SimModule

TARGETS = ["slider_beam"]  # draw_force -> carriage_statics -> slider_beam: the cheapest chain of real sims


class shared_folder:
    """PX2_TWIN_NODE_CACHE set to `path` (or unset for None) and sharing switched on, both put back on exit."""

    def __init__(self, path) -> None:
        self.path = path

    def __enter__(self):
        self.old = os.environ.get(node_cache.ENV)
        if self.path is None:
            os.environ.pop(node_cache.ENV, None)
        else:
            os.environ[node_cache.ENV] = str(self.path)
        node_cache.set_enabled(True)
        return self

    def __exit__(self, *exc) -> None:
        if self.old is None:
            os.environ.pop(node_cache.ENV, None)
        else:
            os.environ[node_cache.ENV] = self.old


@pytest.fixture(scope="module")
def inputs():
    return load_preset("frozen_2026_11_29"), load_snapshot()


@pytest.fixture(scope="module")
def plain(inputs):
    """The result with no folder named: the engine exactly as the product runs it."""
    with shared_folder(None):
        return TwinEngine().run(inputs[0], cad=inputs[1], targets=TARGETS)


def _dump(res) -> dict:
    return res.model_dump(mode="json", exclude={"timings_ms", "cache_hits"})


def test_off_without_the_variable(plain, tmp_path):
    assert node_cache.folder() is None or os.environ.get(node_cache.ENV)  # whatever the suite set is put back
    with shared_folder(None):
        assert node_cache.folder() is None
    assert not list(tmp_path.iterdir())
    assert not any(plain.cache_hits.values())


def test_a_second_engine_reads_the_stored_nodes_and_gets_the_same_result(inputs, plain, tmp_path):
    with shared_folder(tmp_path):
        first = TwinEngine().run(inputs[0], cad=inputs[1], targets=TARGETS)
        stored = sorted(p.name for p in tmp_path.glob("*.pkl"))
        assert len(stored) == 3, stored  # one per node of the chain
        assert _dump(first) == _dump(plain)
        second = TwinEngine().run(inputs[0], cad=inputs[1], targets=TARGETS)
        assert _dump(second) == _dump(plain)
        assert not any(second.cache_hits.values())  # cache_hits still means: reused inside this engine
        assert sorted(p.name for p in tmp_path.glob("*.pkl")) == stored

        # proof that the second engine reads the folder: a node replaced on disk shows up in the next engine's result
        by_sim = {}
        for p in tmp_path.glob("*.pkl"):
            model, checks, out_hash = pickle.loads(p.read_bytes())
            by_sim[type(model).__name__] = (p, model, checks, out_hash)
        p, model, checks, out_hash = next(v for k, v in by_sim.items() if "Slider" in k or "Beam" in k)
        field = next(k for k, v in model.model_dump().items() if isinstance(v, float))
        marked = model.model_copy(update={field: -12345.5})
        p.write_bytes(pickle.dumps((marked, checks, out_hash)))
        third = TwinEngine().run(inputs[0], cad=inputs[1], targets=TARGETS)
        assert third.sims["slider_beam"][field] == -12345.5


def test_a_file_that_patches_gets_no_shared_node(inputs, plain, tmp_path):
    with shared_folder(tmp_path):
        node_cache.set_enabled(False)  # what the repository conftest does around every test of such a file
        try:
            res = TwinEngine().run(inputs[0], cad=inputs[1], targets=TARGETS)
        finally:
            node_cache.set_enabled(True)
        assert _dump(res) == _dump(plain)
        assert not list(tmp_path.iterdir()), "a patched run must neither read nor leave a node"


class _Out(BaseModel):
    value: float


class _StandIn(SimModule):
    name: ClassVar[str] = "stand_in"
    label: ClassVar[str] = "stand-in"
    plane: ClassVar[str] = "0D"
    OutputModel: ClassVar[type[BaseModel]] = _Out
    value: float = 1.0

    def run(self, design, cad, upstream):
        return _Out(value=self.value), []


def test_a_stand_in_sim_is_never_shared(inputs, tmp_path):
    """Two tests may give a stand-in the same name and version and different behaviour: it always runs."""
    with shared_folder(tmp_path):
        out = []
        for v in (1.0, 2.0):
            eng = TwinEngine()
            sim = _StandIn()
            sim.value = v
            eng.sims = {"stand_in": sim}
            out.append(eng.run(inputs[0], cad=inputs[1]).sims["stand_in"]["value"])
        assert out == [1.0, 2.0]
        assert not list(tmp_path.iterdir())
        real = TwinEngine().sims["draw_force"]
        assert node_cache.shareable(real) and not node_cache.shareable(_StandIn())


def test_two_processes_asking_for_the_same_node_compute_it_once(tmp_path):
    path = tmp_path / "k.pkl"
    assert node_cache.claim_or_wait(path, wait_s=0.0) is False  # first: claimed, compute it
    assert node_cache.claim_or_wait(path, wait_s=0.6) is False  # second: waited, the first never delivered
    path.write_bytes(b"x")
    assert node_cache.claim_or_wait(path, wait_s=0.0) is True


def test_files_that_patch_are_recognised(tmp_path):
    words = ["def test_a(monkey" + "patch):\n    pass\n", "from unittest import mo" + "ck\n",
             "def test_a():\n    set" + "attr(S, 'STEP', 1)\n", "import importlib\nimportlib.re" + "load(S)\n",
             "sys.path.insert(0, str(ROOT / 'do" + "cs' / 'trigger_v3'))\n"]
    for i, text in enumerate(words):
        p = tmp_path / f"test_p{i}.py"
        p.write_text(text, encoding="utf-8", newline="\n")
        assert node_cache.file_patches(str(p)), text
    clean = tmp_path / "test_clean.py"
    clean.write_text("import sys\nsys.path.insert(0, str(REPO))\ndef test_a():\n    assert True\n",
                     encoding="utf-8", newline="\n")
    assert not node_cache.file_patches(str(clean))
    assert node_cache.file_patches(str(tmp_path / "absent.py"))  # unreadable: no sharing
    assert not node_cache.file_patches(__file__), "this file must stay free of the patch words"


def test_class_patched_sim_is_not_shared(inputs, tmp_path):
    """Class-level sim.run replacement (e.g. study helpers) bypasses node_cache and runs the wrapper."""
    real = TwinEngine().sims["draw_force"]
    cls = type(real)
    orig_run = cls.run
    calls = 0

    def wrapper(self, design, cad, upstream, **kw):
        nonlocal calls
        calls += 1
        return orig_run(self, design, cad, upstream, **kw)

    with shared_folder(tmp_path):
        TwinEngine().run(inputs[0], cad=inputs[1], targets=TARGETS)  # warm the cache with the unpatched sim
        cls.run = wrapper
        try:
            assert not node_cache.shareable(real)
            TwinEngine().run(inputs[0], cad=inputs[1], targets=TARGETS)
            assert calls == 1
        finally:
            cls.run = orig_run
        assert node_cache.shareable(real)
