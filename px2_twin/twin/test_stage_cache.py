"""Audit P-D (12-21): the stage caches' keys and files (px2_twin/twin/stage_cache.py). Pure, a few seconds, no build.

The staged build itself is proven equal to the monolithic one by tools/twin_stage_compare.py (a full build, not here).
"""

from __future__ import annotations

import ast
import pickle

import numpy as np
import pytest

from px2_twin.twin import stage_cache as S


def _rel(p):
    return p.relative_to(S.REPO).as_posix()


def test_closures_hold_the_stage_code():
    hand = {_rel(p) for p in S.import_closure(S.STAGE_ROOTS["handover"])}
    df = {_rel(p) for p in S.import_closure(S.STAGE_ROOTS["draw_force"])}
    assert {"px2_twin/core/string_handover.py", "px2_twin/core/string_seat.py", "px2_twin/sims/draw_force/sim.py",
            "px2_twin/sims/draw_force/root_table.py", "px2_twin/sims/draw_force/crown.py"} <= hand
    assert {"px2_twin/sims/draw_force/sim.py", "px2_twin/sims/draw_force/root.py", "px2_twin/core/schema.py",
            "px2_twin/sims/__init__.py"} <= df
    assert df <= hand  # the hand-over calls draw_force
    # the closure is closed: every px2_twin module a closure file imports is in it
    for stage, files in (("handover", hand), ("draw_force", df)):
        for f in files:
            for m in S._imports_of(S.REPO / f):
                assert _rel(S._module_file(m)) in files, (stage, f, m)


def _data_paths(path):
    """'data/...' paths built in a module with Path / "data" / "x" / "y" chains."""
    out = set()

    def chain(n):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):
            return chain(n.left) + chain(n.right)
        return [n.value] if isinstance(n, ast.Constant) and isinstance(n.value, str) else [None]

    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            parts = chain(node)
            if "data" in parts:
                tail = parts[parts.index("data"):]
                tail = tail[: tail.index(None)] if None in tail else tail
                out.add("/".join(tail))
    return out


def test_every_data_file_the_stage_code_reads_is_in_the_key():
    listed = set(S.STAGE_DATA)
    for stage, roots in S.STAGE_ROOTS.items():
        for f in S.import_closure(roots):
            for d in _data_paths(f):
                assert any(d == x or d.startswith(x + "/") or x.startswith(d + "/") for x in listed), \
                    f"{_rel(f)} reads {d}: add it to stage_cache.STAGE_DATA (stage {stage})"


def test_digest_is_exact_and_order_free():
    a = {"x": 1.0, "y": np.array([1.0, 2.0]), "t": (1, "s", None)}
    assert S.digest(a) == S.digest({"t": (1, "s", None), "y": np.array([1.0, 2.0]), "x": 1.0})
    assert S.digest(a) != S.digest({**a, "x": float(np.nextafter(1.0, 2.0))})  # one ulp
    assert S.digest(a) != S.digest({**a, "y": np.array([1.0, 2.0], dtype=np.float32)})
    assert S.digest(a) != S.digest({**a, "t": [1, "s", None]})
    assert S.digest(1) != S.digest(1.0)
    with pytest.raises(TypeError):
        S.digest({1, 2})


def test_cached_computes_once_and_reads_back_the_same(tmp_path):
    calls = []

    def go():
        calls.append(1)
        return {"v": [0.1, 0.2, np.float64(1) / 3], "arr": np.arange(3.0)}

    args = {"design": None, "x": 0.5}
    v1, hit1 = S.cached(tmp_path, "draw_force", args, go)
    v2, hit2 = S.cached(tmp_path, "draw_force", args, go)
    assert (hit1, hit2, len(calls)) == (False, True, 1)
    assert pickle.dumps(v1) == pickle.dumps(v2)
    S.cached(tmp_path, "draw_force", {"design": None, "x": 0.25}, go)
    assert len(calls) == 2 and len(list((tmp_path / "stages").glob("draw_force_*.pkl"))) == 2
    assert not list((tmp_path / "stages").glob("*.claim")) and not list((tmp_path / "stages").glob("*.tmp"))


def test_atomic_write_leaves_one_whole_file(tmp_path):
    p = tmp_path / "x.pkl"
    S.atomic_write(p, b"first")
    S.atomic_write(p, b"second")  # a second writer of the same key: the file is whole either way
    assert p.read_bytes() == b"second" and [q.name for q in tmp_path.iterdir()] == ["x.pkl"]
