"""tests/slow_tests.txt names tests that exist: a renamed or removed test must not leave a line that marks nothing
(the merge train's quick runs skip what this list marks, conftest.py)."""

from __future__ import annotations

import importlib.util
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The root conftest.py, loaded by path: a plain `import conftest` can return px2_twin/web/3d/conftest.py when the
# whole suite is collected (both are top-level modules named conftest).
_spec = importlib.util.spec_from_file_location("px2_root_conftest", os.path.join(ROOT, "conftest.py"))
conftest = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(conftest)


def test_every_slow_entry_names_an_existing_test():
    ids = conftest.slow_ids()
    assert ids, "tests/slow_tests.txt is empty or missing"
    stale = []
    for nid in sorted(ids):
        parts = nid.split("::")
        path = os.path.join(ROOT, *parts[0].split("/"))
        if not os.path.isfile(path):
            stale.append(f"{nid}: no such file")
            continue
        if len(parts) == 1:
            continue
        text = open(path, encoding="utf-8").read()
        for name in parts[1:-1]:
            if not re.search(rf"^\s*class {re.escape(name)}\b", text, re.M):
                stale.append(f"{nid}: no class {name}")
        if not re.search(rf"^\s*(async\s+)?def {re.escape(parts[-1])}\(", text, re.M):
            stale.append(f"{nid}: no test {parts[-1]}")
    assert not stale, "stale lines in tests/slow_tests.txt (rerun tools/slow_tests.py or edit by hand):\n" + "\n".join(stale)


def test_comments_and_blank_lines_are_ignored(tmp_path):
    p = tmp_path / "slow.txt"
    p.write_text("# header\n\na/test_x.py::test_y  # 12 s\nb\\test_z.py\n", encoding="utf-8")
    assert conftest.slow_ids(str(p)) == {"a/test_x.py::test_y", "b/test_z.py"}
