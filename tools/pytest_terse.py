"""Short pytest output for agent sessions (audit P-E, 2026-12-21; area 10, item 7).

Inert unless PX2_TEST_TERSE=1, which run2 sets in the environment of its worker sessions. Then:
- no progress dots; one line per test file when the file is done: ``path: 12 passed, 1 skipped (34.2 s)``;
- a failure keeps its assertion and its first traceback frames (``--tb=short`` unless --tb was given); a report
  longer than PX2_TEST_TERSE_LINES lines (default 80) keeps its first 40 and last 30 lines;
- each captured stdout / stderr / log section of a failure is cut to PX2_TEST_TERSE_CHARS characters (default
  2000: its first quarter and its last three quarters);
- the untrimmed failure reports go to scratch/pytest_full/<pid>.log, named at the end of the run.
Nothing about which tests run, or what they assert, changes.
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import pytest

ON = os.environ.get("PX2_TEST_TERSE") == "1"
MAX_LINES = int(os.environ.get("PX2_TEST_TERSE_LINES") or 80)
MAX_CHARS = int(os.environ.get("PX2_TEST_TERSE_CHARS") or 2000)
HEAD_LINES, TAIL_LINES = 40, 30


def cut_lines(text: str, max_lines: int = MAX_LINES, where: str = "") -> str:
    """The text, or its first HEAD_LINES and last TAIL_LINES lines with a note of how many were cut."""
    lines = text.splitlines()
    if len(lines) <= max_lines:
        return text
    head, tail = min(HEAD_LINES, max_lines // 2), min(TAIL_LINES, max_lines - max_lines // 2)
    note = f"... {len(lines) - head - tail} lines cut" + (f" (full report: {where})" if where else "") + " ..."
    return "\n".join(lines[:head] + [note] + lines[-tail:])


def cut_chars(text: str, max_chars: int = MAX_CHARS) -> str:
    """The text, or its first quarter and last three quarters of ``max_chars`` with a note of how much was cut."""
    if len(text) <= max_chars:
        return text
    head = max_chars // 4
    tail = max_chars - head
    return text[:head] + f"\n... {len(text) - max_chars} characters cut ...\n" + text[-tail:]


def assertion_lines(text: str, keep: int = 6) -> list[str]:
    """The last block of pytest's ``E   `` lines (what failed), at most ``keep`` lines, put first in a cut report so the
    short summary line names the failure."""
    lines = text.splitlines()
    end = max((i for i, ln in enumerate(lines) if ln.startswith("E ")), default=None)
    if end is None:
        return []
    start = end
    while start > 0 and lines[start - 1].startswith("E "):
        start -= 1
    return [ln[1:].strip() for ln in lines[start:end + 1]][:keep]


class _Terse:
    def __init__(self, config):
        self.config = config
        self.files: dict[str, dict] = {}
        root = Path(str(config.rootpath))
        self.full_log = root / "scratch" / "pytest_full" / f"{os.getpid()}.log"
        self.wrote_full = False

    def _tw(self):
        return self.config.pluginmanager.get_plugin("terminalreporter")

    @pytest.hookimpl(tryfirst=True)
    def pytest_report_teststatus(self, report, config):
        # same category and word as pytest's own, but no progress letter: the per-file line replaces the dots
        if report.when == "call" or (report.when == "setup" and report.outcome != "passed") \
                or (report.when == "teardown" and report.outcome == "failed"):
            cat = report.outcome
            if hasattr(report, "wasxfail"):
                cat = "xfailed" if report.skipped else "xpassed"
            elif report.when != "call" and report.outcome == "failed":
                cat = "error"
            return cat, "", cat.upper()
        return None

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_makereport(self, item, call):
        outcome = yield
        rep = outcome.get_result()
        f = self.files.setdefault(str(item.path), {"t0": time.time(), "counts": {}})
        if rep.when == "call" or (rep.when == "setup" and not rep.passed) or (rep.when == "teardown" and rep.failed):
            key = rep.outcome if rep.when == "call" or rep.skipped else "error"
            if hasattr(rep, "wasxfail"):
                key = "xfailed" if rep.skipped else "xpassed"
            f["counts"][key] = f["counts"].get(key, 0) + 1
        if rep.failed:
            full = str(rep.longrepr)
            try:
                self.full_log.parent.mkdir(parents=True, exist_ok=True)
                with open(self.full_log, "a", encoding="utf-8", newline="\n") as fh:
                    fh.write(f"===== {rep.nodeid} ({rep.when})\n{full}\n")
                    for title, content in rep.sections:
                        fh.write(f"----- {title}\n{content}\n")
                self.wrote_full = True
            except OSError:
                pass
            if len(full.splitlines()) > MAX_LINES:
                rep.longrepr = "\n".join(assertion_lines(full) + [cut_lines(full, MAX_LINES, str(self.full_log))])
            rep.sections = [(title, cut_chars(content)) for title, content in rep.sections]

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_protocol(self, item, nextitem):
        yield
        if nextitem is None or nextitem.path != item.path:
            f = self.files.pop(str(item.path), None)
            if f is None:
                return
            order = ("failed", "error", "passed", "skipped", "xfailed", "xpassed")
            parts = [f"{f['counts'][k]} {k}" for k in order if f["counts"].get(k)]
            try:
                rel = Path(str(item.path)).relative_to(Path(str(self.config.rootpath))).as_posix()
            except ValueError:
                rel = str(item.path)
            tw = self._tw()
            if tw is not None:
                tw.ensure_newline()
                tw.write_line(f"{rel}: {', '.join(parts) or 'no tests'} ({time.time() - f['t0']:.1f} s)")

    def pytest_sessionstart(self, session):
        tr = self._tw()
        if tr is not None and hasattr(tr, "_show_progress_info"):
            tr._show_progress_info = False  # no "[ 40%]" fillers: the per-file lines say it

    def pytest_terminal_summary(self, terminalreporter):
        if self.wrote_full:
            terminalreporter.write_line(f"untrimmed failure reports: {self.full_log}")


def pytest_configure(config):
    if not ON:
        return
    if config.option.tbstyle == "auto":
        config.option.tbstyle = "short"
    config.pluginmanager.register(_Terse(config), "px2_terse")
