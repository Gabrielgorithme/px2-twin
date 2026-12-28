"""mergegate.py: the pure parts of run2's merge gate and background suite (audit 12-21, package P-B), kept out of
run2.py so it does not grow. No state, no locks, no processes: run2.py imports these names and passes in what they
need of it. Unit-tested in selftest.py (B01-B10). Each skip rule says in its docstring when it is safe; FASTMERGE2.md
has the table."""
from __future__ import annotations

import ast
import datetime as dt
import json
import os
import re
import time


def _fixture_info(path: str) -> tuple[dict[str, set[str]], set[str], dict[str, set[str]], set[str]] | None:
    """What a test or conftest file asks of pytest's fixtures: ({fixture: names it requests}, autouse fixture names,
    {test "name" or "Class::name": names it requests}, names requested module-wide by `pytestmark`). A function
    "requests" its arguments and every string constant in its decorators and body (usefixtures("x"),
    request.getfixturevalue("x")): over-counting only pre-warms more. None when the file does not parse."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            tree = ast.parse(fh.read())
    except (OSError, SyntaxError, ValueError):
        return None

    def strings(nodes) -> set[str]:
        return {n.value for x in nodes for n in ast.walk(x) if isinstance(n, ast.Constant) and isinstance(n.value, str)}

    def is_fixture(dec) -> tuple[bool, bool, str]:
        f = dec.func if isinstance(dec, ast.Call) else dec
        name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
        if name != "fixture":
            return False, False, ""
        kw = {k.arg: k.value for k in getattr(dec, "keywords", [])}
        auto = isinstance(kw.get("autouse"), ast.Constant) and bool(kw["autouse"].value)
        alias = kw["name"].value if isinstance(kw.get("name"), ast.Constant) else ""
        return True, auto, alias

    fixtures: dict[str, set[str]] = {}
    autouse: set[str] = set()
    tests: dict[str, set[str]] = {}
    module_marks: set[str] = set()

    def visit(fn, prefix: str, extra: set[str]) -> None:
        req = {a.arg for a in fn.args.args + fn.args.kwonlyargs} | strings(fn.decorator_list) | strings(fn.body) | extra
        for dec in fn.decorator_list:
            fx, auto, alias = is_fixture(dec)
            if fx:
                name = alias or fn.name
                fixtures[name] = req
                if auto:
                    autouse.add(name)
                return
        if fn.name.startswith("test"):
            tests[prefix + fn.name] = req

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            visit(node, "", set())
        elif isinstance(node, ast.ClassDef):
            cls_marks = strings(node.decorator_list) | {s for st_ in node.body if isinstance(st_, ast.Assign)
                                                        and any(getattr(t, "id", "") == "pytestmark" for t in st_.targets)
                                                        for s in strings([st_.value])}
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    visit(sub, node.name + "::", cls_marks)
        elif isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "pytestmark" for t in node.targets):
            module_marks |= strings([node.value])
    return fixtures, autouse, tests, module_marks


def prewarm_needed(settings: dict, cwd: str, bfiles: list[str], node_ids: list[str]) -> tuple[bool, str]:
    """Does a selected test need the twin server (`prewarm_fixture`, default twin_server)? (yes/no, why for the log).
    A browser-folder file's quick run often keeps only its data checks, which need no server: pre-warming for them
    cost 3.5 h of cold builds in 5 days (audit 12-21, a02 F4). Safe side: any doubt answers yes (no node ids, a file or
    conftest that does not parse, a selected test not found by name, an autouse or module-wide request). Skipping a
    pre-warm never changes a verdict: it is advisory, the browser test would build the twin itself. `bfiles`: the
    selected files under browser_test_paths."""
    fixture = str(settings.get("prewarm_fixture", "twin_server") or "")
    if not fixture or not bfiles:
        return bool(bfiles), ""
    if not node_ids:
        return True, ""
    root = os.path.normcase(os.path.abspath(cwd))
    for f in bfiles:
        sel = [n for n in node_ids if n.startswith(f + "::")]
        if not sel:
            continue
        chain, d = [], os.path.dirname(os.path.abspath(os.path.join(cwd, *f.split("/"))))
        while True:     # conftest.py files from the root down to the test's folder: nearer ones override
            chain.insert(0, os.path.join(d, "conftest.py"))
            if os.path.normcase(d) == root or os.path.dirname(d) == d:
                break
            d = os.path.dirname(d)
        fixtures: dict[str, set[str]] = {}
        autouse: set[str] = set()
        for c in [p for p in chain if os.path.isfile(p)] + [os.path.join(cwd, *f.split("/"))]:
            info = _fixture_info(c)
            if info is None:
                return True, ""
            fixtures.update(info[0])
            autouse |= info[1]
        tests, module_marks = info[2], info[3]
        need, grew = {fixture}, True
        while grew:
            grew = False
            for name, req in fixtures.items():
                if name not in need and req & need:
                    need.add(name)
                    grew = True
        if autouse & need or module_marks & need:
            return True, ""
        for nid in sel:
            key = re.sub(r"\[.*\]$", "", "::".join(nid.split("::")[1:]))
            if key not in tests or tests[key] & need:
                return True, ""
    return False, (f"no selected test needs {fixture} ({sum(1 for n in node_ids if any(n.startswith(f + '::') for f in bfiles))} "
                   "browser-folder test(s) selected, data checks only)")


CLOSURE_TOPS = ("px2_twin", "tools", "tests", "docs", "data")     # where a change can be traced to a test (else: reached)
AUDIT_NOTE = re.compile(r"ops/audits/[^/]+\.md")     # written by the run at every merge
AUDIT_NOTE_READER = "px2_twin/core/validation.py"       # the one twin module that reads them (seed, record)


CLOSURE_PY_ROOTS = ("px2_twin", "tools", "tests", "docs")         # Python files indexed for imports and loaded scripts


DYNAMIC_CALLS = ("import_module", "__import__")


FILE_LOADERS = ("spec_from_file_location", "run_path", "exec")


def _py_index(cwd: str) -> tuple[dict[str, str], dict[str, list[str]]]:
    """(module -> file for px2_twin and tools, file stem -> files under CLOSURE_PY_ROOTS) of the tree in `cwd`."""
    mod_to_file: dict[str, str] = {}
    by_stem: dict[str, list[str]] = {}
    for root in CLOSURE_PY_ROOTS:
        for d, subs, files in os.walk(os.path.join(cwd, root)):
            subs[:] = sorted(s for s in subs if s not in ("__pycache__", "node_modules") and not s.startswith("."))
            for fn in sorted(files):
                if not fn.endswith(".py"):
                    continue
                rel = os.path.relpath(os.path.join(d, fn), cwd).replace("\\", "/")
                by_stem.setdefault(fn[:-3], []).append(rel)
                if root in ("px2_twin", "tools"):
                    parts = rel[:-3].split("/")
                    if parts[-1] == "__init__":
                        parts = parts[:-1]
                    if parts:
                        mod_to_file[".".join(parts)] = rel
    return mod_to_file, by_stem


def tests_import_closure(cwd: str, roots: list[str], resolve) -> tuple[dict[str, str], bool, str]:
    """Every Python file the test files `roots` (and their conftest.py files) can run, in `cwd`: ({file: its text},
    any-code flag, why it cannot be told). Followed: imports (relative, absolute, and a bare name made importable by
    sys.path edits: any indexed file of that stem), string constants naming a .py file (spec_from_file_location,
    subprocess "tools/x.py") or a module ("-m tools.fe.run", import_module("px2_twin.x")), and the twin's sim
    registry (pkgutil over px2_twin/sims: every sims/<name>/sim.py). A dynamic import of a computed name (latch
    profile generators named in data, tools/fe/case.py) sets the any-code flag: then every px2_twin or tools .py counts
    as reached, and the loader's own folder is followed for its reads. A file that does not parse cannot be told."""
    mod_to_file, by_stem = _py_index(cwd)
    seen: dict[str, str] = {}
    any_code, why = False, ""
    stack = list(roots)
    root_abs = os.path.normcase(os.path.abspath(cwd))
    for r in roots:        # pytest loads every conftest.py from the root down to a test's folder
        d = os.path.dirname(os.path.abspath(os.path.join(cwd, *r.split("/"))))
        while os.path.normcase(d).startswith(root_abs):
            c = os.path.join(d, "conftest.py")
            if os.path.isfile(c):
                stack.append(os.path.relpath(c, cwd).replace("\\", "/"))
            if os.path.normcase(d) == root_abs or os.path.dirname(d) == d:
                break
            d = os.path.dirname(d)
    while stack:
        rel = stack.pop()
        if rel in seen:
            continue
        try:
            with open(os.path.join(cwd, *rel.split("/")), encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            tree = ast.parse(text)
        except (OSError, SyntaxError, ValueError) as exc:
            seen[rel] = ""
            why = why or f"{rel} cannot be read or parsed ({type(exc).__name__})"
            continue
        seen[rel] = text
        found: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                lvl = getattr(node, "level", 0) or 0
                pairs = ([(a.name, []) for a in node.names] if isinstance(node, ast.Import)
                         else [(node.module or "", [a.name for a in node.names])])
                for mod, names in pairs:
                    hit = resolve(rel, lvl, mod, names, mod_to_file)
                    if not hit and lvl == 0:        # a bare name importable through sys.path: any file of that stem
                        for part in [*mod.split("."), *names]:
                            hit |= set(by_stem.get(part, []))
                    found |= hit
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                v = node.value.strip().replace("\\", "/")
                if v.endswith(".py"):
                    found |= set(by_stem.get(v.rsplit("/", 1)[-1][:-3], []))
                elif v in mod_to_file:
                    found.add(mod_to_file[v])
            elif isinstance(node, ast.Call):
                f = node.func
                name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                if name in DYNAMIC_CALLS:
                    arg = node.args[0] if node.args else None
                    if not (isinstance(arg, ast.Constant) and isinstance(arg.value, str)):
                        any_code = True
                        d = rel.rsplit("/", 1)[0]
                        found |= {p for ps in by_stem.values() for p in ps if p.rsplit("/", 1)[0] == d}
                elif name in ("iter_modules", "walk_packages"):
                    if rel == "px2_twin/core/registry.py":
                        found |= {p for p in mod_to_file.values() if re.fullmatch(r"px2_twin/sims/[^/]+/sim\.py", p)}
                    else:
                        any_code = True
        stack.extend(x for x in found if x not in seen)
    return seen, any_code, why


def main_delta_reaches(cwd: str, rows: list[tuple[str, str]], tests: str, settings: dict, affected, resolve) -> str:
    """Why main's changes since a builder's pass (`rows`: git --name-status letter, path) may change the result of
    its targeted `tests` in the merged tree `cwd`, or "" when they cannot. Safe-side rules, each enough to say
    "reached": a path outside CLOSURE_TOPS (run2/, root files, pyproject.toml ...), the run's own audit notes
    (AUDIT_NOTE) excepted unless the closure's code names ops/audits or calls the validation registry's seed/record; any conftest.py; what makes
    affected_merge_tests run the full suite (core infrastructure, presets, an edited snapshot); a targeted file that
    affected_merge_tests would select for these changes (reverse imports, folder rules, file names, folder readers,
    LIGHT_MERGE_ALWAYS); a changed .py in the tests' import closure (tests_import_closure), or any px2_twin/tools .py
    when that closure imports a computed name; a deleted .py whose name the closure mentions; any other changed file
    (data, docs, web assets, test files) whose name, stem or one of its folder names (below the top folder) appears in
    a string constant of the closure's code, or under a top folder the closure walks recursively (rglob, os.walk,
    a "**" glob, next to the folder's name). A closure file that cannot be parsed, or a targeted entry that is
    missing, is "reached". Not covered (said in FASTMERGE2.md): a read through a path computed with no literal of the
    file's name or folders, code reached only through a data-named module's own reads, and the Python environment.
    `affected` and `resolve`: run2's affected_merge_tests and _resolve_import_targets."""
    entries = [e.split("::", 1)[0].replace("\\", "/").rstrip("/") for e in (tests or "").split()]
    if not rows or not entries:
        return ""
    # ops/audits/<task>.<n>.md: the run adds one at every merge, so without this rule the skip can never fire (pilot
    # 12-21: 0 of 4). Only code that builds a path from "ops" can read them; the closure check below looks for that.
    notes = [p for _, p in rows if AUDIT_NOTE.fullmatch(p)]
    rows = [r for r in rows if not AUDIT_NOTE.fullmatch(r[1])]
    for st_l, p in rows:
        if p.split("/")[0] not in CLOSURE_TOPS:
            return f"{p} is outside the folders the rule can trace"
        if p.rsplit("/", 1)[-1] == "conftest.py":
            return f"{p} is a conftest"
    aff, aff_why = affected(cwd, [], {"main": rows}, dict(settings, browser_gate=False)) if rows else ([], "")
    if aff is None:
        return aff_why
    roots: list[str] = []
    for e in entries:
        full = os.path.join(cwd, *e.split("/"))
        if os.path.isdir(full):
            for d, subs, files in os.walk(full):
                subs[:] = sorted(s for s in subs if s not in ("__pycache__", "node_modules") and not s.startswith("."))
                roots += [os.path.relpath(os.path.join(d, fn), cwd).replace("\\", "/")
                          for fn in sorted(files) if fn.startswith("test") and fn.endswith(".py")]
        elif os.path.isfile(full):
            roots.append(e)
        else:
            return f"targeted entry {e} is not in the merged tree"
    hit = [f for f in aff if f in roots or any(f.startswith(e + "/") for e in entries)]
    if hit:
        return f"main's changes select {', '.join(hit[:3])}"
    closure, any_code, why = tests_import_closure(cwd, roots, resolve)
    if why:
        return why
    texts = list(closure.values())
    consts = [_code_strings(t) for t in texts]      # what code can build a path from (comments, docstrings left out)
    walked = set()      # top folders a closure file walks recursively (rglob, os.walk, glob "**" next to "data")
    for t, c in zip(texts, consts):
        lines = set(c.splitlines())
        if re.search(r"\b(rglob|walk)\(", t) or ("**" in c and re.search(r"\bi?glob\(", t)):
            walked |= {top for top in CLOSURE_TOPS if top in lines}
    if notes:
        # px2_twin/core/validation.py is in most twin tests' closure (engine -> evaluate) and reads ops/audits only in
        # seed() / record() (_audit_report_for): it counts only when other closure code calls those
        for rel, t, c in zip(closure, texts, consts):
            if rel == AUDIT_NOTE_READER:
                continue
            if re.search(r"^(ops|audits)$|ops[/\\]audits", c, re.M):
                return f"{notes[0]}: {rel} names the ops/audits folder"
            if "validation" in t and re.search(r"\.(seed|record)\(|import[^\n]*\b(seed|record)\b|_audit_report_for", t):
                return f"{notes[0]}: {rel} calls the validation registry's seed/record, which read ops/audits"
    for st_l, p in rows:
        base = p.rsplit("/", 1)[-1]
        if p.endswith(".py") and p.startswith(("px2_twin/", "tools/")):
            if p in closure:
                return f"{p} is imported by the targeted tests"
            if any_code and st_l != "D":
                return f"{p}: the targeted tests import a computed module name (any px2_twin/tools code counts)"
            if st_l == "D" and any(base[:-3] in t for t in texts):
                return f"{p} was deleted and the targeted tests' code names it"
            continue
        if p in closure:
            return f"{p} is run by the targeted tests"
        if p.split("/")[0] in walked:
            return f"{p}: the targeted tests' code walks {p.split('/')[0]}/ recursively"
        stem = base.rsplit(".", 1)[0]
        names = {base} | ({stem} if len(stem) >= 3 else set()) | set(p.split("/")[1:-1])
        for n in sorted(names):
            if any(n in t for t in consts):
                return f"{p}: the targeted tests' code mentions {n!r}"
    return ""


def _code_strings(text: str) -> str:
    """Every string constant of a Python file's code (f-string parts included), docstrings left out, one per line."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return text         # cannot tell: the whole text counts
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                docs.add(id(first.value))
    return "\n".join(n.value for n in ast.walk(tree)
                     if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs)


def merge_quick_expr(settings: dict, browser: bool) -> tuple[str, bool]:
    """The pytest -m expression of a merge's quick run (merge_quick_marker, "not slow",
    with the `nightly_marker` tests left out), and whether the browser smoke set runs after it (`merge_smoke_marker`
    set and a path can affect the browser tests: `browser`, run2's browser_needed). "" stays "" (run all)."""
    quick = str(settings.get("merge_quick_marker") or "")
    if not quick:
        return "", False
    smoke_on = bool(settings.get("merge_smoke_marker")) and browser
    night = str(settings.get("nightly_marker") or "")
    return (f"({quick}) and not {night}" if night else quick), smoke_on


def merge_smoke_ids(settings: dict, cwd: str, affected: list[str], times_path: str) -> tuple[list[str], float]:
    """The browser smoke tests a merge runs: the entries of `merge_smoke_list` (tests/smoke_browser_tests.txt, ranked
    by the tests' owners: node ids, "# 500 s" comments) whose file is among the `affected` files, in list order, while
    the expected total stays within `merge_smoke_cap_s` (about 600 s; the first one is always taken). Expected time:
    the measured full-run seconds of `times_path` (run2_state/test_durations.json), else the list's own comment, else 120 s.
    Returns (node ids, expected seconds)."""
    path = os.path.join(cwd, *str(settings.get("merge_smoke_list") or "tests/smoke_browser_tests.txt").split("/"))
    try:
        with open(path, encoding="utf-8") as fh:
            rows = [ln for ln in fh.read().splitlines() if ln.split("#", 1)[0].strip()]
    except OSError:
        return [], 0.0
    try:
        with open(times_path, encoding="utf-8") as fh:
            measured = json.load(fh)
    except (OSError, ValueError):
        measured = {}
    cap, aff = float(settings.get("merge_smoke_cap_s") or 600), set(affected)
    ids, total = [], 0.0
    for ln in rows:
        nid = ln.split("#", 1)[0].strip().replace("\\", "/")
        if nid.split("::", 1)[0] not in aff:
            continue
        m = re.search(r"#\s*(?:about\s+)?(\d+(?:\.\d+)?)\s*s\b", ln)
        rec = measured.get(nid) if isinstance(measured.get(nid), dict) else {}
        secs = float(rec.get("f") or 0) or (float(m.group(1)) if m else 120.0)
        if ids and total + secs > cap:
            break
        ids.append(nid)
        total += secs
    return ids, total


# A build already warm for its present key is not warmed again (audit 12-21, a08 F5: 489 warm pre-warms cost 20-50 s
# each, loading a build only to throw it away). With the twin package's own checks (build.is_warm and
# toy_bake.packs_ready, both true); before those exist, its build JSON and ring table on disk. Any doubt (an import or
# the key fails, a file is missing) warms it as before. PREWARM_FILES lines name the build file(s), for the memo.
PREWARM_SCRIPT = ("import sys, time\n"
                  "from px2_twin.twin.service import TwinService\n"
                  "def warm_state(name):\n"
                  "    try:\n"
                  "        from px2_twin.twin import build as B\n"
                  "        from px2_twin.core.engine import TwinEngine\n"
                  "        key = B.cache_key(name, B.load_definition(name), TwinEngine())\n"
                  "        if hasattr(B, 'is_warm') and hasattr(B, 'cache_path'):\n"
                  "            try:\n"
                  "                from px2_twin.api.toy_bake import packs_ready\n"
                  "                packs = packs_ready(name)\n"
                  "            except Exception:\n"
                  "                packs = False\n"
                  "            return bool(B.is_warm(name) and packs), [B.cache_path(name, key)]\n"
                  "        from px2_twin.twin.ring import RING_VERSION\n"
                  "        files = [B.CACHE_DIR / f'{name}_{key[:24]}.json',\n"
                  "                 B.CACHE_DIR / f'{name}_{key}_ring_table_{RING_VERSION}.pkl']\n"
                  "        return all(f.is_file() for f in files), files\n"
                  "    except Exception:\n"
                  "        return False, []\n"
                  "svc = TwinService()\n"
                  "for name in sys.argv[1:]:\n"
                  "    t = time.time()\n"
                  "    warm, files = warm_state(name)\n"
                  "    if warm:\n"
                  "        print(f'PREWARM_WARM {name}', flush=True)\n"
                  "    else:\n"
                  "        svc.warm(name)\n"
                  "        warm, files = warm_state(name)\n"
                  "    if warm and files:\n"
                  "        print('PREWARM_FILES ' + name + ' ' + '|'.join(str(f) for f in files), flush=True)\n"
                  "    print(f'PREWARM {name} {time.time() - t:.1f}', flush=True)\n")


CAD_STALE_SCRIPT = ("import json, sys\n"
                    "from px2_twin.cad_stale import merge_problems\n"
                    "kw = {'cad': sys.argv[2]} if len(sys.argv) > 2 and sys.argv[2] else {}\n"
                    "a = sys.argv[1]\n"      # @file: the list of a big branch is longer than a Windows command line (12-28)
                    "a = open(a[1:], encoding='utf-8').read() if a.startswith('@') else a\n"
                    "print('CADSTALE ' + json.dumps(merge_problems(json.loads(a), **kw)), flush=True)\n")


def budget_chunk(files: list[str], times: dict[str, float], budget: float) -> list[str]:
    """The first `files` whose expected seconds (`times`, 30 s when unknown) fit in `budget`; at least one."""
    chunk, tot = [], 0.0
    for f in files:
        if chunk and tot + times.get(f, 30.0) > budget:
            break
        chunk.append(f)
        tot += times.get(f, 30.0)
    return chunk


def nightly_due(settings: dict, cyc: dict, now: float | None = None) -> bool:
    """With `full_bg_nightly_at` "HH:MM": True once that local time has passed since the last cycle started (one
    cycle a day). Unset or unreadable: True (the cycle loops, as before)."""
    m = re.fullmatch(r"\s*(\d{1,2}):(\d{2})\s*", str(settings.get("full_bg_nightly_at") or ""))
    if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
        return True
    now_dt = dt.datetime.fromtimestamp(time.time() if now is None else now)
    edge = now_dt.replace(hour=int(m.group(1)), minute=int(m.group(2)), second=0, microsecond=0)
    if edge > now_dt:
        edge -= dt.timedelta(days=1)
    return float(cyc.get("t0") or 0) < edge.timestamp()


def full_output(tail: str) -> str:
    """The whole pytest output a run's tail points to ("Full output: <file>"), else the tail itself."""
    m = re.match(r"Full output: (.+)", tail)
    try:
        with open(m.group(1).strip(), encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except (AttributeError, OSError):
        return tail


def failed_ids(text: str, among: list[str]) -> list[str]:
    """The entries of `among` (node ids) that a failed pytest output names on its FAILED / ERROR lines (a
    parametrised id counts for its test); all of `among` when it names none of them (safe side: all failed)."""
    named = set(re.findall(r"^(?:FAILED|ERROR) (\S+)", text, re.M))
    return [s for s in among if any(n == s or n.startswith(s + "[") or n.split("[", 1)[0] == s for n in named)] \
        or list(among)


def pytest_queue_error(rc: int, out: str) -> str:
    """A targeted run that cannot test anything is the queue's error, not the code's: pytest exit 4 naming a file or
    directory not found, or exit 5 (no tests collected). The line naming what is missing, else "" (an exit 4 for
    anything else, a conftest that fails to import for one, is the code's failure).
    A second run cannot fix it (TRIG-INSERT 12-21: a missing path cost 30 min and a "failed twice")."""
    if rc not in (4, 5):
        return ""
    miss = re.findall(r"(?:file or directory not found|not found):\s*(\S+)", out)
    if miss:
        return "the task's test list names what is not in the tree: " + ", ".join(dict.fromkeys(miss))
    return "the task's test list collects no test (pytest exit 5)" if rc == 5 else ""
