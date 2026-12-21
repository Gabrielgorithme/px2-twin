"""The test sets of TEST_SETS.md (audit P-E, 2026-12-21): every list line names a test that exists, the nightly set is
skipped unless asked for, and the terse output plugin trims without hiding the failure."""

from __future__ import annotations

import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("px2_root_conftest_sets", os.path.join(ROOT, "conftest.py"))
conftest = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(conftest)


def _stale(ids: set[str]) -> list[str]:
    out = []
    for nid in sorted(ids):
        parts = nid.split("::")
        path = os.path.join(ROOT, *parts[0].split("/"))
        if not os.path.isfile(path):
            out.append(f"{nid}: no such file")
            continue
        if len(parts) == 1:
            continue
        text = open(path, encoding="utf-8").read()
        name, _, param = parts[-1].partition("[")
        if not re.search(rf"^\s*(async\s+)?def {re.escape(name)}\(", text, re.M):
            out.append(f"{nid}: no test {name}")
        elif param and param.rstrip("]") not in text:
            out.append(f"{nid}: no parameter id {param.rstrip(']')}")
    return out


def test_every_set_entry_names_an_existing_test():
    for marker, path in conftest.SET_LISTS.items():
        ids = conftest.slow_ids(path)
        assert ids, f"{path} is empty or missing"
        stale = _stale(ids)
        assert not stale, f"stale lines in {os.path.basename(path)} for `{marker}` (see TEST_SETS.md):\n" + "\n".join(stale)


def test_set_documented_with_reason_and_date():
    doc = open(os.path.join(ROOT, "TEST_SETS.md"), encoding="utf-8").read()
    for marker, path in conftest.SET_LISTS.items():
        assert f"`{marker}`" in doc and os.path.basename(path) in doc, marker
    assert "2026-12-21" in doc


def test_listed_matches_id_base_and_file():
    ids = {"a/test_x.py::test_y", "b/test_z.py", "c/test_p.py::test_q[phone]"}
    assert conftest.listed("a/test_x.py::test_y", ids)
    assert conftest.listed("a/test_x.py::test_y[1]", ids)
    assert conftest.listed("b/test_z.py::test_any", ids)
    assert conftest.listed("c/test_p.py::test_q[phone]", ids)
    assert not conftest.listed("c/test_p.py::test_q[desktop]", ids)
    assert not conftest.listed("a/test_x.py::test_other", ids)


class _Item:
    def __init__(self, path, name):
        self.path = path
        self.nodeid = f"{path.name}::{name}"
        self.marks = []

    def add_marker(self, m):
        self.marks.append(m.mark if hasattr(m, "mark") else m)

    def get_closest_marker(self, name):
        return next((m for m in self.marks if m.name == name), None)

    def skipped(self):
        return any(m.name == "skip" for m in self.marks)


class _Config:
    def __init__(self, root, args, markexpr=""):
        self.args, self._m = args, markexpr
        self.invocation_params = type("P", (), {"dir": root})()

    def getoption(self, name, default=None):
        return self._m if name == "markexpr" else default


def _collect(tmp_path, monkeypatch, args, markexpr="", env=None):
    (tmp_path / "nightly.txt").write_text("test_probe.py::test_night  # probe\n", encoding="utf-8", newline="\n")
    monkeypatch.setattr(conftest, "SET_LISTS", {"nightly": str(tmp_path / "nightly.txt")})
    monkeypatch.setattr(conftest, "SLOW_LIST", str(tmp_path / "none.txt"))
    monkeypatch.delenv("PX2_SLOW_EXTRA", raising=False)
    monkeypatch.delenv("PX2_RUN_NIGHTLY", raising=False)
    for k, v in (env or {}).items():
        monkeypatch.setenv(k, v)
    f = tmp_path / "test_probe.py"
    f.write_text("", encoding="utf-8")
    items = [_Item(f, "test_day"), _Item(f, "test_night")]
    conftest.pytest_collection_modifyitems(_Config(tmp_path, args, markexpr), items)
    return {it.nodeid.split("::")[1]: it.skipped() for it in items}


def test_nightly_skipped_unless_asked(tmp_path, monkeypatch):
    assert _collect(tmp_path, monkeypatch, ["test_probe.py"]) == {"test_day": False, "test_night": True}
    assert _collect(tmp_path, monkeypatch, ["test_probe.py"], env={"PX2_RUN_NIGHTLY": "1"})["test_night"] is False
    assert _collect(tmp_path, monkeypatch, ["test_probe.py"], markexpr="nightly")["test_night"] is False
    assert _collect(tmp_path, monkeypatch, ["test_probe.py::test_night"])["test_night"] is False  # named by the caller
    assert _collect(tmp_path, monkeypatch, ["test_probe.py::test_day"])["test_night"] is True


def test_terse_cuts_long_text_but_keeps_both_ends():
    sys.path.insert(0, ROOT)
    from tools import pytest_terse as T

    text = "\n".join(f"line {i}" for i in range(500))
    cut = T.cut_lines(text, 80, "x.log")
    assert cut.startswith("line 0") and cut.endswith("line 499") and "lines cut (full report: x.log)" in cut
    assert len(cut.splitlines()) <= 80 + 1
    assert T.cut_chars("a" * 100, 2000) == "a" * 100
    c = T.cut_chars("h" + "m" * 10000 + "t", 2000)
    assert c.startswith("h") and c.endswith("t") and "characters cut" in c
    rep = "x\n>   assert f()\nE   AssertionError: what failed\nE   assert 1 == 2\n\nfile.py:3: AssertionError"
    assert T.assertion_lines(rep) == ["AssertionError: what failed", "assert 1 == 2"]
