"""Validation registry and aggregation gate (CORE-05).

``data/validation.json`` records, for every simulation, which passed audit covers each file of its code
(task, audit report, audited commit, sha256 of the file bytes at that commit) and which CAD the audit
ran on (the engine's ``CadSnapshot`` id and sha256, plus the CAD files the sim reads directly).

The code of a sim is its package ``px2_twin/sims/<sim>/`` (every file, tests and data included) plus the
``px2_twin`` modules it imports, found by a static import closure (:func:`code_closure`): e.g.
``core/sections.py`` for draw_force, ``core/frames.py`` for stow_kinematics and latch_contact, and
``core/cad_import.py`` (with ``frames.py``) for every sim, because it builds the ``CadSnapshot`` the engine
hands to each sim. Not part of it: the packages of upstream sims (``chain_current`` covers them) and the
interface modules in :data:`CORE_INTERFACE`, each listed with its reason.

:func:`evaluate` compares that record with the files on disk and the CAD of a run:

* ``audited``    every code file has the bytes an audit passed, and the CAD is the same;
* ``changed``    code or CAD differ from the audited state (``reasons`` lists every difference);
* ``unaudited``  no audit has passed on this sim.

``audit_current`` is the per-sim flag; ``chain_current`` also requires every upstream sim to be
current. The aggregation gate (``gate.open``) is True only when every sim in the run is chain-current
(NORTH_STAR section 2: subsystems are aggregated into the showcase only after their audits).

Which audit covers a sim (:func:`credits`): a passed, merged task whose board entry lists the sim in
``audits_sims``, or whose own branch changes (``git diff <merge-base> <audited commit>``) touch the sim
package and whose lane owns that package (``BOARD.json`` ``lanes.<lane>.owns``). ``audits`` lists the
covering audits newest merge first, in ``seed``, ``record`` and the report alike.

Wording: NORTH_STAR reserves "validated" for physical tests. An audit is not a physical test, so the
flags say "audited" / "audit_current", never "validated". The file keeps the name the board gave it.

    python -m px2_twin.core.validation seed     # rebuild the whole file from ops/state, ops/audits, the board and git
    python -m px2_twin.core.validation record --task TRIG-18 --commit <audited sha>
    python -m px2_twin.core.validation status   # table of the current flags

See docs/core/validation.md.
"""

from __future__ import annotations

import argparse
import ast
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Iterable, Literal

from pydantic import BaseModel, Field

from px2_twin.core.paths import DATA_DIR, PROJECT_DIR

REGISTRY_FILE = DATA_DIR / "validation.json"
REGISTRY_SCHEMA = 1
SIMS_REL = "px2_twin/sims"
PKG_ROOT = "px2_twin"
ENGINE_CAD_ID = "2026-11-29_baseline"  # engine default (cad_import.load_snapshot); every audit so far ran on it

# Builds the CadSnapshot that the engine (and the API) hands to every sim: part of every sim's code.
ENGINE_CAD_LOADER = "px2_twin/core/cad_import.py"

# px2_twin modules that a sim imports but that are not part of its code fingerprint. Each is an interface
# that every sim and every CORE task touches; counting it would mark every sim changed at each CORE merge.
# The closure stops at these files (their own imports are not followed). What is NOT caught because of
# this list is stated in docs/core/validation.md ("What the flag does not see").
CORE_INTERFACE: dict[str, str] = {
    "px2_twin/core/schema.py": "pydantic data models (DesignSpec, CadSnapshot, CheckResult) and their defaults; "
    "imported by every sim for types; changed by most CORE tasks",
    "px2_twin/core/registry.py": "SimModule base class, discovery and DAG order; computes no number",
    "px2_twin/core/engine.py": "orchestration and load_preset; sims import it only inside CLI/study helpers "
    "(shot_energy masses.main, study._setup), never in SIM.run",
    "px2_twin/core/paths.py": "folder constants; the CAD files a sim reads are fingerprinted by CAD_INPUTS",
}

# CAD files a sim reads directly, outside the engine's CadSnapshot (found by grep of each package,
# 2026-12-01). A new export or snapshot matching a pattern changes the sim's CAD fingerprint.
# Pattern forms (:func:`match_cad_inputs`):
#   "a/b/*.json"           fnmatch on the path, same depth (a "*" never crosses a "/");
#   "a/*/**"               every file at any depth below each directory matching "a/*";
#   "a/*{marker}/**"       the same, only for directories that hold the file ``marker`` directly.
CAD_INPUTS: dict[str, list[str]] = {
    # stow_kinematics (STOW-01): the engine sim.py reads no CAD file, but the package's independent check
    # (independent.py, stops.py, asbuilt_plate.py) reads these, and its tests are part of the audited package.
    "stow_kinematics": [
        "data/cad_snapshots/2026-11-29_baseline.json",                   # independent.SNAP_BASE (sim plate)
        "data/cad_snapshots/2026-12-01_asbuilt.json",                    # independent.SNAP_ASBUILT (strings, pins)
        "data/cad_snapshots/2026-12-01_asbuilt_2.json",                  # independent.SNAP_ASBUILT_2
        "data/cad_exports/2026-12-01_CAD-09_raw/part2_PlateSliderV3.json",  # asbuilt_plate.RAW
    ],
    "latch_contact": [
        "data/cad_snapshots/2026-12-01_asbuilt.json",   # read by latch_contact (as-built latch polygons)
        "data/cad_snapshots/trigger_v3_*.json",          # profile specs and midarm keep-out
    ],
    # masses.py cad_export="auto" reads the newest data/cad_exports/<id>/ that holds mass_properties.json:
    # the JSON files and the STL meshes named inside transforms.json (paths built from data, so the whole
    # folder is fingerprinted, not a list of names; audit CORE-05.2 finding 1). Every candidate folder is
    # covered, so a new export that would become "newest" also counts.
    "shot_energy": [
        "data/cad_exports/*{mass_properties.json}/**",
    ],
    # shot_dynamics (BAL-03, merged 2026-12-01): sim.ASBUILT_SNAPSHOT, the NutV2 arc offset (found by
    # test_cad_inputs_cover_the_cad_files_sims_name after the merge of main).
    "shot_dynamics": [
        "data/cad_snapshots/2026-12-01_asbuilt.json",
    ],
    # carriage_statics (STR-16): plate_notch_geom.CAD09_PART (PlateSliderV3 faces) and CAD11_SNAP (C frame).
    "carriage_statics": [
        "data/cad_exports/2026-12-01_CAD-09_raw/part2_PlateSliderV3.json",
        "data/cad_snapshots/2026-12-01_cam_grooves_hooks.json",
    ],
}

# bolt (BAL-08, extended by BAL-05; CORE-37, request CORE-1796168982): design.NUT_SNAPSHOT (NutV2
# latch_polygons), and the BoltGuide, BoltSpring and Bolt transforms and meshes of the newest export through
# shot_energy.masses.latest_cad_export() (same folder rule as shot_energy). Added only while the package's
# sim.py exists: CORE-37 can merge before BAL-08/BAL-05 without leaving an entry for an absent sim
# (tests/test_validation.py::test_cad_inputs_cover_the_cad_files_sims_name requires every entry to be a
# discovered sim). The guard is on the folder, not on the sim name, so a renamed sim still fails that test.
# Once the package is on main the guard is inert; it can be folded into the dict above by a later CORE task.
if (PROJECT_DIR / SIMS_REL / "bolt" / "sim.py").is_file():
    CAD_INPUTS["bolt"] = [
        "data/cad_snapshots/2026-12-01_asbuilt.json",
        "data/cad_exports/*{mass_properties.json}/**",
    ]

Status = Literal["audited", "changed", "unaudited"]


# ---------------------------------------------------------------- hashing


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _skip(rel_parts: tuple[str, ...]) -> bool:
    return any(p == "__pycache__" or p.startswith(".") for p in rel_parts) or rel_parts[-1].endswith(".pyc")


def _is_test(path: str) -> bool:
    base = path.rsplit("/", 1)[-1]
    return base.startswith("test_") or base == "conftest.py"


def package_files(sim: str, root: Path = PROJECT_DIR) -> dict[str, str]:
    """{repo-relative posix path: sha256 of the bytes} for every file of the sim package on disk.

    Everything counts, tests and data files included, except __pycache__, *.pyc and dot-folders.
    The repository stores bytes as-is (.gitattributes ``* -text``), so disk bytes equal git blobs.
    """
    base = root / SIMS_REL / sim
    out: dict[str, str] = {}
    if not base.is_dir():
        return out
    for p in sorted(base.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if _skip(rel.parts):
            continue
        out[rel.as_posix()] = sha256_bytes(p.read_bytes())
    return out


# ---------------------------------------------------------------- import closure (the code a sim computes with)

_IMPORTS_CACHE: dict[tuple[str, str], frozenset[str]] = {}


def _imported_modules(path: str, src: bytes) -> frozenset[str]:
    """Dotted names of every px2_twin module named by an import in ``src`` (any nesting level, relative
    imports resolved; ``from m import n`` gives both m and m.n, the caller keeps those that are files)."""
    key = (path, sha256_bytes(src))
    hit = _IMPORTS_CACHE.get(key)
    if hit is not None:
        return hit
    parts = path[:-3].split("/")
    pkg = parts[:-1]  # the package a module (or an __init__) lives in
    out: set[str] = set()
    for node in ast.walk(ast.parse(src, filename=path)):
        if isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = pkg[: len(pkg) - (node.level - 1)] if node.level > 1 else list(pkg)
                mod = ".".join(base + ([node.module] if node.module else []))
            else:
                mod = node.module or ""
            out.add(mod)
            out.update(f"{mod}.{a.name}" for a in node.names if a.name != "*")
    res = frozenset(m for m in out if m == PKG_ROOT or m.startswith(PKG_ROOT + "."))
    _IMPORTS_CACHE[key] = res
    return res


def _module_files(mod: str, exists: Callable[[str], bool]) -> list[str]:
    """Files executed by importing ``mod``: each parent package's __init__.py, then the module itself."""
    parts = mod.split(".")
    out = [f for i in range(1, len(parts)) if exists(f := "/".join(parts[:i]) + "/__init__.py")]
    base = "/".join(parts)
    if exists(base + ".py"):
        out.append(base + ".py")
    elif exists(base + "/__init__.py"):
        out.append(base + "/__init__.py")
    return out


def _sim_of(path: str) -> str | None:
    p = path.split("/")
    return p[2] if len(p) > 3 and p[0] == "px2_twin" and p[1] == "sims" else None


def code_closure(sim: str, listing: set[str], read: Callable[[str], bytes], upstream: Iterable[str] = ()) -> list[str]:
    """px2_twin files outside the sim package that its non-test modules import, transitively.

    ``listing``: every file path of the tree (repo-relative posix); ``read``: path -> bytes. Static (AST),
    module-level and function-level imports alike. Starts from the package's non-test ``.py`` files and
    from :data:`ENGINE_CAD_LOADER`. Not followed and not returned: the packages of ``upstream`` sims (the
    chain flag covers them) and :data:`CORE_INTERFACE`. Other sims' packages that a sim imports without
    a ``requires`` edge are returned (no chain covers them).
    """
    own = f"{SIMS_REL}/{sim}/"
    ups = set(upstream)
    todo = sorted(p for p in listing if p.startswith(own) and p.endswith(".py") and not _is_test(p)
                  and not _skip(tuple(p.split("/"))))
    deps: set[str] = {f for f in _module_files(f"{SIMS_REL.replace('/', '.')}.{sim}", listing.__contains__)
                      if not f.startswith(own)}  # parent packages, executed by any import of the sim
    if ENGINE_CAD_LOADER in listing:
        todo.append(ENGINE_CAD_LOADER)
        deps.add(ENGINE_CAD_LOADER)
    seen: set[str] = set()
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        for m in sorted(_imported_modules(p, read(p))):
            for q in _module_files(m, listing.__contains__):
                if q in seen or q in deps and q != p:
                    continue
                if q.startswith(own):
                    todo.append(q)
                    continue
                u = _sim_of(q)
                if (u is not None and u in ups) or q in CORE_INTERFACE:
                    continue
                deps.add(q)
                todo.append(q)
    return sorted(deps)


def _disk_listing(root: Path) -> set[str]:
    base = root / PKG_ROOT
    out: set[str] = set()
    if base.is_dir():
        for p in base.rglob("*.py"):
            rel = p.relative_to(root)
            if not _skip(rel.parts):
                out.add(rel.as_posix())
    return out


def code_files(sim: str, root: Path = PROJECT_DIR, upstream: Iterable[str] = (),
               listing: set[str] | None = None) -> tuple[dict[str, str], list[str]]:
    """({path: sha256} of the sim's code on disk: package files and imported files, [imported files])."""
    files = package_files(sim, root)
    lst = _disk_listing(root) if listing is None else listing
    deps = code_closure(sim, lst, lambda p: (root / p).read_bytes(), upstream)
    for d in deps:
        files[d] = sha256_bytes((root / d).read_bytes())
    return files, deps


def transitive_upstream(sim_requires: dict[str, Iterable[str]]) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}

    def walk(n: str, stack: tuple[str, ...] = ()) -> set[str]:
        if n in out:
            return out[n]
        acc: set[str] = set()
        for u in sim_requires.get(n, ()):
            if u not in stack:
                acc |= {u} | walk(u, stack + (n,))
        out[n] = acc
        return acc

    for n in sim_requires:
        walk(n)
    return out


_DIR_PAT = re.compile(r"^(?P<dir>.+?)(?:\{(?P<marker>[^{}/]+)\})?/\*\*$")


def match_cad_inputs(names: Iterable[str], patterns: Iterable[str]) -> list[str]:
    """The paths in ``names`` (posix, relative to the repo root) that a ``CAD_INPUTS`` pattern selects."""
    names = sorted(set(names))
    present = set(names)
    out: set[str] = set()
    for pat in patterns:
        m = _DIR_PAT.match(pat)
        if m is None:
            out.update(n for n in names if fnmatch.fnmatchcase(n, pat) and n.count("/") == pat.count("/"))
            continue
        dglob, marker = m.group("dir"), m.group("marker")
        depth = dglob.count("/") + 1
        for n in names:
            parts = n.split("/")
            if len(parts) <= depth:
                continue
            d = "/".join(parts[:depth])
            if fnmatch.fnmatchcase(d, dglob) and (marker is None or f"{d}/{marker}" in present):
                out.add(n)
    return sorted(out)


def _pattern_top(pat: str) -> str:
    """The fixed leading folders of a pattern (where to start listing files)."""
    fixed = []
    for part in pat.split("/"):
        if any(c in part for c in "*?[{"):
            break
        fixed.append(part)
    return "/".join(fixed[:-1] if len(fixed) == len(pat.split("/")) else fixed)


def cad_input_files(sim: str, root: Path = PROJECT_DIR, patterns: list[str] | None = None) -> dict[str, str]:
    pats = CAD_INPUTS.get(sim, []) if patterns is None else patterns
    names: set[str] = set()
    for top in {_pattern_top(p) for p in pats}:
        base = root / top if top else root
        if base.is_dir():
            names.update(
                q.relative_to(root).as_posix()
                for q in base.rglob("*")
                if q.is_file() and not _skip(q.relative_to(root).parts)
            )
    return {n: sha256_bytes((root / n).read_bytes()) for n in match_cad_inputs(names, pats)}


def cad_model_hash(cad: Any) -> str:
    raw = json.dumps(cad.model_dump(), sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- report model


class AuditRef(BaseModel):
    task: str
    audit_report: str | None = None
    commit: str
    merged_as: str | None = None
    credited_by: str | None = None   # why this audit covers the sim: "lane <X> owns the package" or "board audits_sims"


class SimValidation(BaseModel):
    sim: str
    status: Status
    audit_current: bool
    chain_current: bool
    audits: list[AuditRef] = Field(default_factory=list)   # newest merge first
    whole_package_one_audit: bool = False   # False when files come from several audits (merged together)
    cad_snapshot_audited: str | None = None
    cad_snapshot_run: str | None = None
    imported_code: list[str] = Field(default_factory=list)   # px2_twin files outside the package counted as its code
    reasons: list[str] = Field(default_factory=list)
    upstream_not_current: list[str] = Field(default_factory=list)
    # TWIN-CHK: why each code file without an audit is open (registry ``files.<path>.open``, written by ``seed``):
    # e.g. a clean merge of two audited versions that no auditor read as one file. Additive; ``reasons`` unchanged.
    open_notes: list[str] = Field(default_factory=list)


class AggregationGate(BaseModel):
    open: bool
    blocking: list[str]
    rule: str = "every sim in the run audited, its code and CAD unchanged since the audit, and the same for its upstream sims"


class ValidationReport(BaseModel):
    registry: str
    registry_schema: int
    label_note: str = "audit status, not a physical validation (NORTH_STAR section 2: 'validated' only for physical tests)"
    sims: dict[str, SimValidation]
    gate: AggregationGate


# ---------------------------------------------------------------- evaluation


def load_registry(path: Path | str | None = None) -> dict[str, Any]:
    p = Path(path) if path is not None else REGISTRY_FILE
    if not p.exists():
        return {"schema": REGISTRY_SCHEMA, "sims": {}}
    reg = json.loads(p.read_text(encoding="utf-8"))
    if reg.get("schema") != REGISTRY_SCHEMA:
        raise ValueError(f"{p}: registry schema {reg.get('schema')!r}, expected {REGISTRY_SCHEMA}")
    return reg


def _cad_reasons(rec: dict[str, Any], cad: Any | None, root: Path, snapshots_dir: Path) -> tuple[list[str], str | None]:
    reasons: list[str] = []
    snap = rec.get("cad_snapshot") or {}
    sid, ssha = snap.get("id"), snap.get("sha256")
    run_id = getattr(cad, "version", None) if cad is not None else sid
    if cad is not None and sid is not None:
        if cad.version != sid:
            reasons.append(f"CAD snapshot of the run is {cad.version!r}, the audit ran on {sid!r}")
        else:
            f = snapshots_dir / f"{sid}.json"
            if not f.exists():
                reasons.append(f"CAD snapshot file {f.name} is missing")
            else:
                if sha256_bytes(f.read_bytes()) != ssha:
                    reasons.append(f"CAD snapshot file {f.name} changed since the audit")
                from px2_twin.core.cad_import import load_snapshot

                if cad_model_hash(cad) != cad_model_hash(load_snapshot(f)):
                    reasons.append(f"CAD snapshot of the run differs from {f.name} (edited in memory)")
    elif sid is not None:
        f = snapshots_dir / f"{sid}.json"
        if not f.exists() or sha256_bytes(f.read_bytes()) != ssha:
            reasons.append(f"CAD snapshot file {sid}.json changed or missing since the audit")
    rec_inputs = rec.get("cad_inputs") or {}
    now_inputs = cad_input_files(rec["sim"], root, rec_inputs.get("patterns"))
    old = rec_inputs.get("files") or {}
    for path in sorted(set(old) | set(now_inputs)):
        if path not in now_inputs:
            reasons.append(f"CAD input {path} removed since the audit")
        elif path not in old:
            reasons.append(f"CAD input {path} added since the audit")
        elif old[path] != now_inputs[path]:
            reasons.append(f"CAD input {path} changed since the audit")
    return reasons, run_id


def evaluate(
    sim_requires: dict[str, Iterable[str]],
    cad: Any | None = None,
    registry: dict[str, Any] | None = None,
    root: Path = PROJECT_DIR,
    snapshots_dir: Path | None = None,
    registry_path: str = "data/validation.json",
) -> ValidationReport:
    """Flag every sim in ``sim_requires`` ({name: upstream names}, in topological order).

    ``cad``: the CadSnapshot of the run; None compares the snapshot file only.
    """
    reg = load_registry() if registry is None else registry
    snapshots_dir = snapshots_dir or (root / "data" / "cad_snapshots")
    ups = transitive_upstream({k: list(v) for k, v in sim_requires.items()})
    listing = _disk_listing(root)
    out: dict[str, SimValidation] = {}
    for name, requires in sim_requires.items():
        rec = (reg.get("sims") or {}).get(name)
        audits = [AuditRef(**a) for a in (rec or {}).get("audits", [])]
        files_now, deps_now = code_files(name, root, ups.get(name, set()), listing)
        if not rec or not audits:
            out[name] = SimValidation(
                sim=name, status="unaudited", audit_current=False, chain_current=False,
                cad_snapshot_run=getattr(cad, "version", None), imported_code=deps_now,
                reasons=[(rec or {}).get("note") or "no passed audit recorded for this sim"],
            )
            continue
        rec = {**rec, "sim": name}
        reasons: list[str] = []
        open_notes: list[str] = []
        files_rec: dict[str, dict[str, Any]] = rec.get("files", {})
        for path in sorted(set(files_rec) | set(files_now)):
            r = files_rec.get(path)
            lab = f"{path} (imported)" if path in deps_now or (r or {}).get("via") == "import" else path
            if path not in files_now:
                reasons.append(f"code: {lab} removed or no longer imported since the audit")
            elif r is None:
                reasons.append(f"code: {lab} added since the audit")
            elif r.get("sha256") is None:
                reasons.append(f"code: {lab} not covered by any passed audit of this sim")
                if r.get("open"):
                    open_notes.append(f"{path}: {r['open']}")
            elif r["sha256"] != files_now[path]:
                reasons.append(f"code: {lab} changed since audit {r.get('task')}")
        cad_r, run_id = _cad_reasons(rec, cad, root, snapshots_dir)
        reasons += cad_r
        tasks = {f.get("task") for f in files_rec.values()}
        out[name] = SimValidation(
            sim=name,
            status="changed" if reasons else "audited",
            audit_current=not reasons,
            chain_current=False,  # set below
            audits=audits,
            whole_package_one_audit=len(tasks) == 1 and None not in tasks,
            cad_snapshot_audited=(rec.get("cad_snapshot") or {}).get("id"),
            cad_snapshot_run=run_id,
            imported_code=deps_now,
            reasons=reasons,
            open_notes=open_notes,
        )
    # chain: own flag and every upstream chain-current (topological order given)
    for name, requires in sim_requires.items():
        sv = out[name]
        bad = sorted({u for u in requires if u in out and not out[u].chain_current}
                     | {x for u in requires if u in out for x in out[u].upstream_not_current})
        sv.upstream_not_current = bad
        sv.chain_current = sv.audit_current and not bad
    blocking = [n for n, sv in out.items() if not sv.chain_current]
    return ValidationReport(
        registry=registry_path,
        registry_schema=int(reg.get("schema", REGISTRY_SCHEMA)),
        sims=out,
        gate=AggregationGate(open=not blocking and bool(out), blocking=blocking),
    )


# ---------------------------------------------------------------- recording from git


def _git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


def _git_bytes(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=True).stdout


def _git_blobs(root: Path, commit: str, names: list[str]) -> dict[str, bytes]:
    """Bytes of many files at one commit in one ``git cat-file --batch`` call (one ``git show`` each is slow)."""
    if not names:
        return {}
    req = "".join(f"{commit}:{n}\n" for n in names).encode("utf-8")
    raw = subprocess.run(["git", "cat-file", "--batch"], cwd=root, input=req, capture_output=True, check=True).stdout
    out: dict[str, bytes] = {}
    pos = 0
    for n in names:
        eol = raw.index(b"\n", pos)
        head = raw[pos:eol].split()
        if len(head) != 3 or head[1] != b"blob":
            raise ValueError(f"git cat-file: {commit}:{n} -> {raw[pos:eol]!r}")
        size = int(head[2])
        out[n] = raw[eol + 1 : eol + 1 + size]
        pos = eol + 1 + size + 1
    return out


class _Tree:
    """Read-only view of the repository at one commit (listing and bytes), cached."""

    def __init__(self, root: Path, commit: str):
        self.root, self.commit = root, commit
        self._list: set[str] | None = None
        self._bytes: dict[str, bytes | None] = {}

    @property
    def listing(self) -> set[str]:
        if self._list is None:
            names = _git(self.root, "ls-tree", "-r", "--name-only", self.commit, "--", PKG_ROOT).splitlines()
            self._list = {n for n in names if not _skip(tuple(n.split("/")))}
        return self._list

    def read(self, path: str) -> bytes:
        b = self.get(path)
        if b is None:
            raise FileNotFoundError(f"{path} at {self.commit[:10]}")
        return b

    def get(self, path: str) -> bytes | None:
        if path not in self._bytes:
            try:
                self._bytes[path] = _git_bytes(self.root, "show", f"{self.commit}:{path}")
            except subprocess.CalledProcessError:
                self._bytes[path] = None
        return self._bytes[path]

    def sha(self, path: str) -> str | None:
        b = self.get(path)
        return None if b is None else sha256_bytes(b)

    def code(self, sim: str, upstream: Iterable[str]) -> tuple[dict[str, str], list[str]]:
        prefix = f"{SIMS_REL}/{sim}/"
        names = _git(self.root, "ls-tree", "-r", "--name-only", self.commit, "--", prefix.rstrip("/")).splitlines()
        files = {n: sha256_bytes(self.read(n)) for n in names if not _skip(tuple(n.split("/")))}
        deps = code_closure(sim, self.listing, self.read, upstream)
        for d in deps:
            files[d] = sha256_bytes(self.read(d))
        return files, deps


def _files_at(root: Path, commit: str, prefix: str) -> dict[str, str]:
    """{path: sha256} of the files under ``prefix`` at ``commit`` (same skip rules as on disk)."""
    names = _git(root, "ls-tree", "-r", "--name-only", commit, "--", prefix).splitlines()
    out: dict[str, str] = {}
    for n in names:
        if _skip(tuple(n.split("/"))):
            continue
        out[n] = sha256_bytes(_git_bytes(root, "show", f"{commit}:{n}"))
    return out


def _cad_inputs_at(root: Path, commit: str, sim: str) -> dict[str, Any]:
    pats = CAD_INPUTS.get(sim, [])
    files: dict[str, str] = {}
    if pats:
        allnames = _git(root, "ls-tree", "-r", "--name-only", commit, "--", "data").splitlines()
        sel = match_cad_inputs((a for a in allnames if not _skip(tuple(a.split("/")))), pats)
        files = {n: sha256_bytes(b) for n, b in _git_blobs(root, commit, sel).items()}
    return {"patterns": pats, "files": dict(sorted(files.items()))}


def _audit_report_for(root: Path, task: str) -> str | None:
    best: tuple[int, str] | None = None
    for p in (root / "ops" / "audits").glob(f"{task}.*.md"):
        m = re.fullmatch(rf"{re.escape(task)}\.(\d+)\.md", p.name)
        if not m:
            continue
        head = p.read_text(encoding="utf-8").splitlines()[:1]
        if head and "PASS" in head[0] and (best is None or int(m.group(1)) > best[0]):
            best = (int(m.group(1)), p.relative_to(root).as_posix())
    return best[1] if best else None


def _board(root: Path) -> dict[str, Any]:
    p = root / "ops" / "BOARD.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"lanes": {}, "tasks": []}


def package_owner(sim: str, board: dict[str, Any]) -> str | None:
    """The lane whose ``owns`` list contains the sim package (BOARD.json), or None."""
    pkg = f"{SIMS_REL}/{sim}/"
    for lane, spec in (board.get("lanes") or {}).items():
        for own in (spec or {}).get("owns", []):
            o = own.replace("\\", "/")
            if pkg.startswith(o if o.endswith("/") else o + "/"):
                return lane
    return None


def credits(task: dict[str, Any], sim: str, touched_own: bool, owner: str | None) -> str | None:
    """Why a passed audit of ``task`` covers ``sim``, or None if it does not.

    The board names the sim in the task's ``audits_sims``; or the task's own branch changes touch the sim
    package (``touched_own``) and the task's lane owns that package. A task of another lane that edits a
    sim file (a hook, a comment) is not an audit of that sim: its files then read "not covered".
    """
    if sim in (task.get("audits_sims") or []):
        return "board audits_sims"
    if touched_own and owner is not None and task.get("lane") == owner:
        return f"lane {owner} owns the package"
    return None


def _merges_by_parent(root: Path, ref: str) -> dict[str, tuple[int, str, str]]:
    """{merged-in commit: (rank, merge commit, first parent)}, rank 0 = newest merge.

    Merges on the first-parent line of ``ref`` (main's task merges) take precedence; the other merges
    reachable from ``ref`` fill in, so a task branch that merged origin/main sees the task merges it
    brought in (audit CORE-05.1, O4).
    """
    allm = [ln.split() for ln in _git(root, "log", "--merges", "--date-order", "--format=%H %P", ref).splitlines()]
    rank = {m[0]: i for i, m in enumerate(allm)}
    fp = [ln.split() for ln in _git(root, "log", "--merges", "--first-parent", "--format=%H %P", ref).splitlines()]
    out: dict[str, tuple[int, str, str]] = {}
    for group in (fp, allm):
        for h, p1, *ps in group:
            for p in ps:
                out.setdefault(p, (rank[h], h, p1))
    return out


def _task_merge(root: Path, commit: str, ref: str = "HEAD") -> tuple[str, str] | None:
    """(merge commit, its first parent) of the merge that brought ``commit`` into ``ref``, or None."""
    hit = _merges_by_parent(root, ref).get(commit)
    return (hit[1], hit[2]) if hit else None


def own_changes(root: Path, base: str, commit: str, prefix: str = SIMS_REL) -> list[str]:
    """Files under ``prefix`` changed by the task branch itself: ``git diff <merge-base(base, commit)> <commit>``.

    ``base`` is main just before the task merge. Diffing ``base`` against ``commit`` directly would also
    count main's own changes made after the branch was cut (audit CORE-05.1, finding 1).
    """
    mb = _git(root, "merge-base", base, commit)
    return _git(root, "diff", "--name-only", mb, commit, "--", prefix).splitlines()


def own_changes_touch(root: Path, base: str, commit: str, prefix: str) -> bool:
    return bool(own_changes(root, base, commit, prefix))


def _touches(changed: list[str], prefix: str) -> bool:
    return any(c == prefix or c.startswith(prefix.rstrip("/") + "/") for c in changed)


def _merged_tasks(root: Path, ref: str) -> list[dict[str, Any]]:
    """Done tasks with an audited commit merged into ``ref`` and a PASS report, newest merge first."""
    by_parent = _merges_by_parent(root, ref)
    board_tasks = {t["id"]: t for t in _board(root).get("tasks", [])}
    out = []
    for f in sorted((root / "ops" / "state").glob("*.json")):
        s = json.loads(f.read_text(encoding="utf-8"))
        c = s.get("commit")
        if s.get("state") != "done" or not c or c not in by_parent:
            continue
        report = _audit_report_for(root, s["task"])
        if report is None:
            continue  # merged without a passed audit report: not an audit
        i, h, p1 = by_parent[c]
        bt = board_tasks.get(s["task"], {})
        out.append({"task": s["task"], "commit": c, "merged_as": h, "base": p1, "order": i, "audit_report": report,
                    "lane": bt.get("lane") or s["task"].split("-")[0], "audits_sims": list(bt.get("audits_sims") or [])})
    out.sort(key=lambda t: int(t["order"]))
    return out


RUN2_MERGE = re.compile(r"^run2\((?P<task>[A-Z0-9][A-Z0-9-]*)\): ")
RUN2_CREDIT = "run2: its audited branch changed these files"


def _run2_tasks(root: Path, ref: str) -> list[dict[str, Any]]:
    """Run 2 tasks (TWIN-CHK): merges on the first-parent line of ``ref`` titled ``run2(<TASK>): ...`` (the merge
    ``run2/run2.py`` makes, ``--no-ff``, second parent = the audited branch tip) with a PASS report
    ``ops/audits/<TASK>.<n>.md``. Run 2 has no lanes and no board: such a task covers only the ``px2_twin`` files its
    own branch changed (``own_code_changes``), not the rest of the package. Newest merge first."""
    by_parent = _merges_by_parent(root, ref)
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for ln in _git(root, "log", "--merges", "--first-parent", "--format=%H %P%x09%s", ref).splitlines():
        head, _, subj = ln.partition("\t")
        hs = head.split()
        m = RUN2_MERGE.match(subj)
        if m is None or len(hs) != 3 or m["task"] in seen:
            continue
        report = _audit_report_for(root, m["task"])
        if report is None:
            continue  # merged without a passed audit (a Tier 1 task, or a hand task): not an audit
        seen.add(m["task"])
        h, p1, c = hs
        out.append({"task": m["task"], "commit": c, "merged_as": h, "base": p1,
                    "order": by_parent.get(c, (len(by_parent), h, p1))[0], "audit_report": report, "run2": True,
                    "own_code_changes": own_changes(root, p1, c, PKG_ROOT)})
    return out


def _open_reason(root: Path, ref: str, path: str, covering: list[dict[str, Any]], trees: dict[str, "_Tree"]) -> str:
    """Why a code file has no audit (TWIN-CHK item 4), stated, never credited: either its bytes are the clean
    three-way merge of two covering audits' versions (checked here with ``git merge-file``; the merged file itself
    was read by no auditor), or the commit that last changed it is named."""
    want = trees.setdefault(ref, _Tree(root, _git(root, "rev-parse", ref))).get(path)
    vers = []
    for t in covering:
        if t.get("run2") and path not in t["own_code_changes"]:
            continue  # a Run 2 audit vouches only for what its branch changed
        b = trees.setdefault(t["commit"], _Tree(root, t["commit"])).get(path)
        if b is not None and b != want:  # a version equal to the file would have been credited, not merged
            vers.append((t, b))
    for i, (ta, a) in enumerate(vers):
        for tb, b in vers[i + 1:]:
            if a == b:
                continue
            mb = _git(root, "merge-base", ta["commit"], tb["commit"])
            base = _Tree(root, mb).get(path) or b""
            with tempfile.TemporaryDirectory() as d:
                fa, fo, fb = (Path(d) / n for n in ("a", "o", "b"))
                fa.write_bytes(a), fo.write_bytes(base), fb.write_bytes(b)
                rc = subprocess.run(["git", "merge-file", "-p", str(fa), str(fo), str(fb)], capture_output=True)
            if rc.returncode == 0 and rc.stdout == want:
                return (f"clean three-way merge of the versions audited in {ta['task']} and {tb['task']} (git merge-file, "
                        f"checked by seed); the merged file was not itself audited")
    last = _git(root, "log", "-1", "--format=%h %s", ref, "--", path)
    return f"last changed by {last or 'an unknown commit'}, which is not an audited commit covering this sim"


def _sim_upstreams() -> dict[str, set[str]]:
    from px2_twin.core.registry import discover_sims

    sims = discover_sims()
    return transitive_upstream({n: list(s.requires) for n, s in sims.items()})


def _cad_record(root: Path, commit: str, name: str) -> tuple[dict[str, Any], dict[str, Any]]:
    snap_rel = f"data/cad_snapshots/{ENGINE_CAD_ID}.json"
    snap = {
        "id": ENGINE_CAD_ID,
        "sha256": sha256_bytes(_git_bytes(root, "show", f"{commit}:{snap_rel}")),
        "basis": "assumed: engine default snapshot; the audits reran the frozen/as-built presets on it (no other CadSnapshot loads)",
    }
    return snap, _cad_inputs_at(root, commit, name)


def _audit_entry(t: dict[str, Any], why: str) -> dict[str, Any]:
    return {"task": t["task"], "audit_report": t["audit_report"], "commit": t["commit"], "merged_as": t["merged_as"],
            "credited_by": why}


def seed(root: Path = PROJECT_DIR, ref: str = "HEAD", sims: list[str] | None = None) -> dict[str, Any]:
    """Rebuild the registry from ops/state (done tasks), ops/audits (PASS reports), the board and git.

    For each sim, the covering audits are those :func:`credits` accepts. Each code file (package and
    imported) is attributed to the newest covering audit whose audited commit has the file's bytes at
    ``ref``. A file with no such audit is recorded with sha256 None: the sim is then not current until an
    audit covers it.
    """
    ups = _sim_upstreams()
    names = sorted(ups) if sims is None else sims
    run1 = _merged_tasks(root, ref)
    known = {t["commit"] for t in run1}
    tasks = sorted(run1 + [t for t in _run2_tasks(root, ref) if t["commit"] not in known],
                   key=lambda t: int(t["order"]))  # newest first, Run 1 and Run 2 together
    board = _board(root)
    head = _Tree(root, _git(root, "rev-parse", ref))
    trees: dict[str, _Tree] = {}
    reg: dict[str, Any] = {
        "schema": REGISTRY_SCHEMA,
        "about": "CORE-05 validation registry: per sim, the passed audits that cover each file of its code (package and imported "
        "px2_twin modules) and the CAD they ran on; audits newest merge first. 'audited' is not 'validated' (physical test). "
        "Regenerate: python -m px2_twin.core.validation seed; see docs/core/validation.md.",
        "generated_from": {"ref": head.commit, "states": "ops/state/*.json (state done)", "audits": "ops/audits/<task>.<n>.md (PASS)",
                           "board": "ops/BOARD.json (lanes.<lane>.owns, tasks[].audits_sims)"},
        "sims": {},
    }
    for name in names:
        prefix = f"{SIMS_REL}/{name}"
        owner = package_owner(name, board)
        now, deps = head.code(name, ups.get(name, set()))
        covering: list[tuple[dict[str, Any], str]] = []
        for t in tasks:
            if t.get("run2"):
                # Run 2: no lanes; the audit vouches for what the branch changed (TWIN-CHK item 4)
                if set(t["own_code_changes"]) & set(now):
                    covering.append((t, RUN2_CREDIT))
                continue
            if "own_sims_changes" not in t:
                t["own_sims_changes"] = own_changes(root, t["base"], t["commit"])
            why = credits(t, name, _touches(t["own_sims_changes"], prefix), owner)
            if why:
                covering.append((t, why))
        files: dict[str, dict[str, Any]] = {}
        used: list[str] = []
        for path, sha in now.items():
            hit = None
            for t, _why in covering:  # newest first
                if t.get("run2") and path not in t["own_code_changes"]:
                    continue
                tr = trees.setdefault(t["commit"], _Tree(root, t["commit"]))
                if tr.sha(path) == sha:
                    hit = t
                    break
            files[path] = {"sha256": sha if hit else None, "task": hit["task"] if hit else None}
            if not hit:
                files[path]["open"] = _open_reason(root, ref, path, [t for t, _ in covering], trees)
            if path in deps:
                files[path]["via"] = "import"
            if hit and hit["task"] not in used:
                used.append(hit["task"])
        if not covering:
            reg["sims"][name] = {"audits": [], "files": {}, "owner": owner,
                                 "note": f"no passed audit covers this sim (owner lane {owner}; seed from ops/state and the board)"}
            continue
        audits = [_audit_entry(t, why) for t, why in covering if t["task"] in used]  # newest first
        latest = next((t for t, _ in covering if t["task"] in used), covering[0][0])
        snap, cad_inputs = _cad_record(root, latest["commit"], name)
        reg["sims"][name] = {"audits": audits, "owner": owner, "cad_snapshot": snap, "cad_inputs": cad_inputs, "files": files}
    return reg


def record(task: str, commit: str, root: Path = PROJECT_DIR, sims: list[str] | None = None,
           path: Path | None = None, audit_report: str | None = None, at_merge: bool = False) -> dict[str, Any]:
    """Add one passed audit to the registry, against the code on disk (the merged tree).

    The sims are those :func:`credits` accepts for the task (or ``sims``, for a test or a manual fix; a
    later ``seed`` keeps only what the board and the branch support). For each, each code file on disk is
    attributed to this task if its bytes equal those at ``commit``; otherwise it keeps its previous
    attribution if its bytes are still the recorded ones; otherwise it is recorded as not covered (sha256
    None). The new audit goes first in ``audits`` (newest first). The CAD record is taken at ``commit``.
    ``at_merge``: called inside the merge, before the merge commit is final, so ``merged_as`` is left None.
    """
    reg = load_registry(path)
    report = audit_report or _audit_report_for(root, task)
    if report is None:
        raise ValueError(f"no PASS audit report ops/audits/{task}.<n>.md: refusing to record {task}")
    board = _board(root)
    bt = next((t for t in board.get("tasks", []) if t.get("id") == task), {})
    tinfo = {"task": task, "lane": bt.get("lane") or task.split("-")[0], "audits_sims": list(bt.get("audits_sims") or [])}
    tm = _task_merge(root, commit)
    merged_as, base = tm if tm else (None, _git(root, "rev-parse", "HEAD"))
    if at_merge:
        merged_as = None
    ups = _sim_upstreams()
    changed = own_changes(root, base, commit)
    why_of: dict[str, str] = {}
    for n in (sims if sims is not None else sorted(ups)):
        owner = package_owner(n, board)
        why = credits(tinfo, n, _touches(changed, f"{SIMS_REL}/{n}"), owner)
        if why or sims is not None:
            why_of[n] = why or "named on the record command line"
    at = _Tree(root, commit)
    for name, why in why_of.items():
        now, deps = code_files(name, root, ups.get(name, set()))
        rec = reg.setdefault("sims", {}).setdefault(name, {})
        rec.pop("note", None)
        rec["owner"] = package_owner(name, board)
        old = rec.get("files", {})
        files: dict[str, dict[str, Any]] = {}
        for p, sha in now.items():
            if at.sha(p) == sha:
                files[p] = {"sha256": sha, "task": task}
            elif old.get(p, {}).get("sha256") == sha:
                files[p] = {k: v for k, v in old[p].items() if k != "via"}
            else:
                files[p] = {"sha256": None, "task": None}
            if p in deps:
                files[p]["via"] = "import"
        rec["files"] = files
        used = {v["task"] for v in files.values() if v["task"]}
        new = {"task": task, "audit_report": report, "commit": commit, "merged_as": merged_as, "credited_by": why}
        rec["audits"] = [a for a in [new] + [a for a in rec.get("audits", []) if a["task"] != task] if a["task"] in used]
        # CAD as at the newest covering audit, audits[0] (as seed does)
        rec["cad_snapshot"], rec["cad_inputs"] = _cad_record(root, rec["audits"][0]["commit"] if rec["audits"] else commit, name)
    return reg


def write_registry(reg: dict[str, Any], path: Path | None = None) -> Path:
    p = Path(path) if path is not None else REGISTRY_FILE
    p.write_text(json.dumps(reg, indent=1, sort_keys=False) + "\n", encoding="utf-8", newline="\n")
    return p


# ---------------------------------------------------------------- CLI


def _status_table(rep: ValidationReport) -> str:
    lines = [f"{'sim':18s} {'status':10s} {'own':5s} {'chain':5s} audits (newest first) / first reason"]
    for n, sv in rep.sims.items():
        aud = "+".join(a.task for a in sv.audits) or "-"
        why = sv.reasons[0] if sv.reasons else (f"upstream {sv.upstream_not_current}" if sv.upstream_not_current else "")
        lines.append(f"{n:18s} {sv.status:10s} {str(sv.audit_current):5s} {str(sv.chain_current):5s} {aud}  {why}")
    lines.append(f"gate open: {rep.gate.open}  blocking: {rep.gate.blocking}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m px2_twin.core.validation")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s_seed = sub.add_parser("seed", help="rebuild data/validation.json from ops/state, ops/audits, the board and git")
    s_seed.add_argument("--ref", default="HEAD")
    s_seed.add_argument("--check", action="store_true", help="do not write; exit 1 if the file differs")
    s_rec = sub.add_parser("record", help="add one passed audit")
    s_rec.add_argument("--task", required=True)
    s_rec.add_argument("--commit", required=True)
    s_rec.add_argument("--sims", default=None, help="comma list; default: the sims the audit covers (see credits())")
    s_rec.add_argument("--at-merge", action="store_true", help="called by px2ops merge-audited inside the merge")
    s_st = sub.add_parser("status", help="print the flags for the engine's sims")
    s_st.add_argument("--cad-snapshot", default=ENGINE_CAD_ID)
    s_st.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "seed":
        reg = seed(ref=a.ref)
        if a.check:
            same = REGISTRY_FILE.exists() and json.loads(REGISTRY_FILE.read_text(encoding="utf-8"))["sims"] == reg["sims"]
            print("registry matches the seed" if same else "registry differs from the seed")
            return 0 if same else 1
        print(f"wrote {write_registry(reg)}")
        return 0
    if a.cmd == "record":
        reg = record(a.task, a.commit, sims=a.sims.split(",") if a.sims else None, at_merge=a.at_merge)
        print(f"wrote {write_registry(reg)}")
        return 0
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import TwinEngine

    eng = TwinEngine()
    rep = eng.validation(cad=load_snapshot(a.cad_snapshot))
    print(rep.model_dump_json(indent=1) if a.json else _status_table(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
