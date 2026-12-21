"""Stage caches inside one twin build (audit P-D, 12-21): the hand-over table and the draw_force solves.

Why: ``build.cache_key`` hashes every .py of core/twin/sims/effort, so any sim edit re-runs the whole build (about
14 min cold). ``HandoverModel.table()`` is about 63 % of a cold build and the draw_force solves about 18 %, and 40 of
50 real main re-keys (12-05 to 12-21) touched neither. Each stage gets its own disk cache here, keyed on:

* the stage's name and ``STAGE_VERSION`` (bump it to drop every stage entry at once);
* exactly the arguments the stage is called with (design dump, CAD snapshot dump, cam polylines, length kink,
  latched x, nut over-travel, seats), hashed by value (numpy arrays by dtype, shape and bytes; floats by repr);
* the contents of the data files the stage's code reads at run time (``STAGE_DATA``, see below) and of any file the
  design names (the latch profile spec);
* the source of every px2_twin module in the stage's import closure (``import_closure``: every ``import`` and
  ``from ... import`` anywhere in the module, function-local ones included, followed recursively inside px2_twin,
  plus each package's ``__init__.py``). Third-party libraries (numpy, scipy) are not hashed, as in build.cache_key.

When unsure a file is included: the closure is a superset (a function-local import counts even if never reached).

The value is the stage's return value, pickled (exact round trip of every float). Entries are written to a temp name
and renamed into place (``atomic_write``), so two processes building the same key at once are safe: the loser's
rename either replaces an identical file or fails and leaves the winner's file, which is then read.

Off by default (``build.STAGED_CACHE``) until ``tools/twin_stage_compare.py`` has shown a staged build equal to a
monolithic one field by field. Without it nothing here runs and builds are exactly as before.
"""

from __future__ import annotations

import ast
import hashlib
import os
import pickle
import threading
from pathlib import Path
from typing import Any, Callable

PKG = Path(__file__).resolve().parents[1]  # .../px2_twin
REPO = PKG.parent
STAGE_VERSION = "1"

# The roots of each stage: the modules whose code the stage runs. The closure of each is computed from imports.
# handover: HandoverModel(...).table() lives in px2_twin.core.string_handover (it calls draw_force itself);
# draw_force: the registered sim's _solve in px2_twin.sims.draw_force.sim.
STAGE_ROOTS: dict[str, tuple[str, ...]] = {
    "handover": ("px2_twin.core.string_handover",),
    "draw_force": ("px2_twin.sims.draw_force.sim",),
}
# Data files the stages' code reads at run time that are not passed in as arguments (found by reading the closure's
# open / read_text / json.load calls; tests/test_stage_cache.py fails if a closure module names a data file that is
# not listed here). Whole folders are hashed file by file.
#   string_seat: data/string_spec.json and the two CAD snapshots it reads (hooks, nut);
#   draw_force root_table: data/twin/root_table/ (stored exact root solves; hashed although they do not change values).
# The build's own CAD snapshot and presets reach the stages as the ``cad`` and ``design`` arguments.
STAGE_DATA: tuple[str, ...] = (
    "data/string_spec.json",
    "data/cad_snapshots/2026-12-01_cam_grooves_hooks.json",
    "data/cad_snapshots/2026-12-03_CAD-D1_nut.json",
    "data/twin/root_table",
)

_closure_memo: dict[tuple[str, ...], list[Path]] = {}
_fp_memo: dict[str, str] = {}


def _module_file(mod: str) -> Path | None:
    """The source file of a px2_twin module name (package -> its __init__.py), or None outside px2_twin."""
    if mod != "px2_twin" and not mod.startswith("px2_twin."):
        return None
    rel = Path(*mod.split("."))
    f = REPO / rel.with_suffix(".py")
    if f.is_file():
        return f
    f = REPO / rel / "__init__.py"
    return f if f.is_file() else None


def _module_name(path: Path) -> str:
    rel = path.relative_to(REPO).with_suffix("")
    parts = list(rel.parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _imports_of(path: Path) -> set[str]:
    """Every px2_twin module name ``path`` imports anywhere (top level or inside functions), with ``from a import b``
    giving ``a.b`` too when ``b`` is a module, and every parent package of each."""
    name = _module_name(path)
    is_pkg = path.name == "__init__.py"
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = name.split(".") if is_pkg else name.split(".")[:-1]
                base = base[: len(base) - (node.level - 1)] if node.level > 1 else base
                mod = ".".join(base + ([node.module] if node.module else []))
            else:
                mod = node.module or ""
            out.add(mod)
            out.update(f"{mod}.{a.name}" for a in node.names)
    full: set[str] = set()
    for m in out:
        parts = m.split(".")
        full.update(".".join(parts[:i]) for i in range(1, len(parts) + 1))
    return {m for m in full if _module_file(m) is not None}


def import_closure(roots: tuple[str, ...]) -> list[Path]:
    """The source files of ``roots`` and of every px2_twin module they import, recursively, sorted."""
    if roots not in _closure_memo:
        todo = [m for r in roots for m in _with_parents(r)]
        seen: dict[str, Path] = {}
        while todo:
            m = todo.pop()
            if m in seen:
                continue
            f = _module_file(m)
            if f is None:
                continue
            seen[m] = f
            todo.extend(_imports_of(f) - set(seen))
        _closure_memo[roots] = sorted(set(seen.values()))
    return _closure_memo[roots]


def _with_parents(mod: str) -> list[str]:
    parts = mod.split(".")
    return [".".join(parts[:i]) for i in range(1, len(parts) + 1)]


def _data_files() -> list[Path]:
    out: list[Path] = []
    for d in STAGE_DATA:
        p = REPO / d
        out.extend(sorted(q for q in p.rglob("*") if q.is_file()) if p.is_dir() else [p])
    return out


def code_fingerprint(stage: str) -> str:
    """SHA-256 of the stage's import closure and data files (paths and bytes)."""
    if stage not in _fp_memo:
        h = hashlib.sha256()
        for p in import_closure(STAGE_ROOTS[stage]) + _data_files():
            h.update(p.relative_to(REPO).as_posix().encode("utf-8") + b"\0")
            h.update(p.read_bytes() if p.exists() else b"<missing>")
            h.update(b"\0")
        _fp_memo[stage] = h.hexdigest()
    return _fp_memo[stage]


def _feed(h: Any, obj: Any) -> None:
    """Hash ``obj`` by value: exact for floats (repr), numpy arrays (dtype, shape, bytes), pydantic models (dump)."""
    try:
        import numpy as np
    except ImportError:  # pragma: no cover
        np = None
    if hasattr(obj, "model_dump"):
        h.update(b"M" + type(obj).__qualname__.encode())
        _feed(h, obj.model_dump())
    elif np is not None and isinstance(obj, np.ndarray):
        a = np.ascontiguousarray(obj)
        h.update(b"A" + str(a.dtype).encode() + repr(a.shape).encode() + a.tobytes())
    elif np is not None and isinstance(obj, np.generic):
        _feed(h, obj.item())
    elif isinstance(obj, dict):
        h.update(b"{%d" % len(obj))
        for k in sorted(obj, key=repr):
            _feed(h, k)
            _feed(h, obj[k])
    elif isinstance(obj, (list, tuple)):
        h.update((b"[" if isinstance(obj, list) else b"(") + b"%d" % len(obj))
        for v in obj:
            _feed(h, v)
    elif isinstance(obj, (str, int, float, bool)) or obj is None:
        h.update(type(obj).__name__.encode() + b":" + repr(obj).encode() + b";")
    elif isinstance(obj, Path):
        _feed(h, str(obj))
    elif hasattr(obj, "__dict__"):  # a plain object (e.g. a seat): its class and attributes
        h.update(b"O" + type(obj).__qualname__.encode())
        _feed(h, vars(obj))
    else:
        raise TypeError(f"stage_cache cannot hash {type(obj).__name__}; add it to _feed")


def digest(obj: Any) -> str:
    h = hashlib.sha256()
    _feed(h, obj)
    return h.hexdigest()


def _named_files(design: Any) -> dict[str, str]:
    """Contents hash of files the design names and the stages read (the latch profile spec)."""
    out: dict[str, str] = {}
    f = getattr(getattr(design, "latch", None), "profile_spec_file", None)
    if f:
        p = Path(f) if Path(f).is_absolute() else REPO / f
        out["latch.profile_spec_file"] = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "<missing>"
    return out


def stage_key(stage: str, args: dict[str, Any]) -> str:
    design = args.get("design")
    return digest({"stage": stage, "stage_version": STAGE_VERSION, "code": code_fingerprint(stage),
                   "files": _named_files(design), "args": args})


def atomic_write(path: Path, data: bytes) -> None:
    """Write ``data`` to ``path`` through a temp name and a rename. If another process got there first and the rename
    fails (Windows: the file is open in a reader), the winner's file stays and the temp file is dropped."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_bytes(data)
    try:
        os.replace(tmp, path)
    except OSError:
        try:
            tmp.unlink()
        except OSError:
            pass
        if not path.exists():
            raise


def cached(cache_dir: Path, stage: str, args: dict[str, Any], compute: Callable[[], Any]) -> tuple[Any, bool]:
    """(value, hit): the stage's value from ``cache_dir/stages/<stage>_<key>.pkl``, or ``compute()`` stored there.
    One process computes a key while the others wait (node_cache.claim_or_wait). An unreadable entry is recomputed."""
    from px2_twin.core import node_cache

    try:
        key = stage_key(stage, args)
    except TypeError:  # an argument this module cannot hash by value: no cache, compute as before
        return compute(), False
    path = Path(cache_dir) / "stages" / f"{stage}_{key[:32]}.pkl"
    path.parent.mkdir(parents=True, exist_ok=True)
    if node_cache.claim_or_wait(path):
        try:
            value = pickle.loads(path.read_bytes())
            try:
                os.utime(path)  # last use, for prune_build_cache's age limit
            except OSError:
                pass
            return value, True
        except Exception:
            pass
    claim = path.with_name(path.name + ".claim")
    try:
        value = compute()
        atomic_write(path, pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL))
    finally:
        try:
            claim.unlink()
        except OSError:
            pass
    if path.exists():  # the winner's file when two computed at once (identical by construction)
        try:
            return pickle.loads(path.read_bytes()), False
        except Exception:
            pass
    return value, False
