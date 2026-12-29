"""tests/slow_tests.txt names tests that exist: a renamed or removed test must not leave a line that marks nothing
(the merge train's quick runs skip what this list marks, conftest.py)."""

from __future__ import annotations

import ast
import glob
import importlib.util
import os
import re
import subprocess
import sys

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


# ---- tests that tie a part to the CAD by hash run at the merge that changes the part (CAM-FACTOR-TEST, 12-30)
CAM = "px2_twin/twin/test_build.py::test_bolt190_cad_cam_fatigue_factor"
LATCH = "px2_twin/sims/latch_contact/test_cad_contact.py::test_latch_reads_only_the_parts_of_its_export"


def _cad_pins() -> dict[str, list[str]]:
    """{test file: its tests that pin the CAD}, read from the source as conftest.cad_pin does."""
    out: dict[str, list[str]] = {}
    for f in glob.glob("px2_twin/**/test_*.py", root_dir=ROOT, recursive=True) + glob.glob("tests/**/test_*.py", root_dir=ROOT, recursive=True):
        text = open(os.path.join(ROOT, f), encoding="utf-8").read()
        for n in ast.walk(ast.parse(text)):
            if isinstance(n, ast.FunctionDef) and n.name.startswith("test_"):
                body = "\n".join(text.splitlines()[min([n.lineno, *(d.lineno for d in n.decorator_list)]) - 1:n.end_lineno])
                if "mark.cad_pin" in body or any(w in body for w in conftest.CAD_PIN_WORDS):
                    out.setdefault(f.replace("\\", "/"), []).append(n.name)
    return out


def test_a_cad_pin_is_never_marked_slow(tmp_path):
    """The merge's quick run (-m "not slow") keeps them, listed by file (tests/slow_tests.txt) or by the run's own list."""
    extra = tmp_path / "auto.txt"
    extra.write_text(LATCH + "\n", encoding="utf-8", newline="\n")
    r = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-o", "addopts=", "-m", "not slow", CAM.split("::")[0], LATCH.split("::")[0]],
                       cwd=ROOT, env=dict(os.environ, PX2_SLOW_EXTRA=str(extra), PX2_TEST_TERSE="0"), capture_output=True, text=True, timeout=300)
    assert CAM in r.stdout and LATCH in r.stdout, r.stdout + r.stderr
    assert "test_build.py::test_returns_twinresult_for_the_definition" not in r.stdout      # the rest of the listed file stays slow


def test_a_changed_part_brings_every_cad_pin_into_the_merge():
    """A CAD resync rewrites data/cad_sync/derived.json: the merge's own selection (run2.py affected_merge_tests) then takes each file
    with a CAD pin. When it runs everything quick instead, the test above is enough."""
    pins = _cad_pins()
    assert CAM.split("::")[1] in pins[CAM.split("::")[0]] and LATCH.split("::")[1] in pins[LATCH.split("::")[0]]
    spec = importlib.util.spec_from_file_location("run2_for_slow_list", os.path.join(ROOT, "run2", "run2.py"))
    run2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(run2)
    files, why = run2.affected_merge_tests(ROOT, [], {"resync": [("M", "data/cad_sync/derived.json")]}, {})
    assert files is not None, why
    assert not set(pins) - set(files), f"name derived.json in these files, so the merge finds them: {sorted(set(pins) - set(files))}"
