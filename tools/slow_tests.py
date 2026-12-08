"""Write tests/slow_tests.txt from the JUnit reports of a timed suite run.

    python tools/slow_tests.py <full run JUnit dir> [--budget 900] [--min-test 15] [--quick-dir DIR] [--fixture-s 60]

The merge train runs `-m "not slow"` on affected merges (conftest.py marks the listed tests) and runs everything on
the periodic full suite. This picks the slow tests so the quick run fits `--budget` seconds of serial test time:

- tests are taken from the slowest down, never one under `--min-test` seconds;
- a module fixture's setup is charged to the first test that uses it, so listing single tests of such a file only
  moves that cost to the next test. Two passes find those files: write the list from a full run, time a quick run
  with it (`-m "not slow"`, JUnit), then run this again with `--quick-dir` on that quick run: every file whose
  slowest remaining test still takes `--fixture-s` is listed whole.

Done on 2026-12-08: full run 7471 s serial (35 min on 4 shards), quick run 1636 s (8 min) before the second pass.

Times are per test from JUnit (setup + call + teardown). The list is a plain file in git: edit it by hand when a
test must always run (remove its line) or is slow for a reason the timings do not show (add it).
"""

from __future__ import annotations

import argparse
import glob
import os
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tests", "slow_tests.txt")


def read_times(xml_dir: str) -> dict[str, dict[str, float]]:
    """{test file: {node id: seconds}} from every *.xml in xml_dir (JUnit, xunit1 or xunit2)."""
    out: dict[str, dict[str, float]] = {}
    for path in sorted(glob.glob(os.path.join(xml_dir, "*.xml"))):
        for case in ET.parse(path).getroot().iter("testcase"):
            f = (case.get("file") or "").replace("\\", "/")
            cls, name = case.get("classname") or "", case.get("name") or ""
            if not f:       # xunit2: classname is the dotted module path, plus a class when there is one
                parts = cls.split(".")
                for k in range(len(parts), 0, -1):
                    cand = "/".join(parts[:k]) + ".py"
                    if os.path.isfile(os.path.join(ROOT, cand)):
                        f, cls = cand, ".".join(parts[k:])
                        break
            if not f:
                continue
            mod = f[:-3].replace("/", ".")
            inner = cls[len(mod):].lstrip(".") if cls.startswith(mod) else ""
            nid = "::".join([f, *([inner.replace(".", "::")] if inner else []), name.split("[", 1)[0]])
            secs = float(case.get("time") or 0.0)
            row = out.setdefault(f, {})
            row[nid] = row.get(nid, 0.0) + secs        # parametrized cases add up under one id
    return out


def pick(times: dict[str, dict[str, float]], budget: float, min_test: float, file_share: float) -> list[tuple[str, float]]:
    total = sum(s for row in times.values() for s in row.values())
    flat = sorted(((s, nid, f) for f, row in times.items() for nid, s in row.items()), reverse=True)
    taken: dict[str, list[str]] = {}
    left = total
    for s, nid, f in flat:
        if left <= budget or s < min_test:
            break
        taken.setdefault(f, []).append(nid)
        left -= s
    rows: list[tuple[str, float]] = []
    for f, nids in taken.items():
        ftime = sum(times[f].values())
        tsum = sum(times[f][n] for n in nids)
        if tsum >= file_share * ftime:
            rows.append((f, ftime))
        else:
            rows.extend((n, times[f][n]) for n in nids)
    return sorted(rows, key=lambda r: -r[1])


def whole_files(quick: dict[str, dict[str, float]], fixture_s: float) -> list[str]:
    """Files whose slowest test in a quick run (slow tests already left out) still takes `fixture_s` or more: the
    cost is a module fixture that moved onto the next test, so only the whole file can leave the quick run."""
    return sorted(f for f, row in quick.items() if row and max(row.values()) >= fixture_s)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("xml_dir")
    ap.add_argument("--budget", type=float, default=900.0, help="serial seconds left for the quick run")
    ap.add_argument("--min-test", type=float, default=15.0)
    ap.add_argument("--file-share", type=float, default=2.0,
                    help="list a whole file when its picked tests reach this share of its time (2 = never)")
    ap.add_argument("--quick-dir", default="",
                    help="JUnit files of a quick run (-m 'not slow') made with the list from xml_dir: a file whose "
                         "slowest remaining test still takes --fixture-s is listed whole")
    ap.add_argument("--fixture-s", type=float, default=60.0)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    times = read_times(a.xml_dir)
    if not times:
        print("no test cases found", file=sys.stderr)
        return 1
    total = sum(s for row in times.values() for s in row.values())
    rows = pick(times, a.budget, a.min_test, a.file_share)
    if a.quick_dir:
        whole = whole_files(read_times(a.quick_dir), a.fixture_s)
        rows = [r for r in rows if r[0].split("::", 1)[0] not in whole]
        rows += [(f, sum(times.get(f, {}).values())) for f in whole]
        rows.sort(key=lambda r: -r[1])
    slow = sum(s for _, s in rows)
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# Slow tests: skipped by the merge train's quick runs, run by its periodic full suite.\n"
                 "# Written by tools/slow_tests.py from a timed suite run; edit by hand when needed.\n"
                 f"# Suite {total:.0f} s serial; listed {slow:.0f} s; quick run about {total - slow:.0f} s.\n")
        for nid, s in rows:
            fh.write(f"{nid}  # {s:.0f} s\n")
    print(f"suite {total:.0f} s, listed {len(rows)} entries = {slow:.0f} s, quick run about {total - slow:.0f} s -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
