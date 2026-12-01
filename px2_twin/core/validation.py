"""Validation registry and aggregation gate (CORE-05).

``data/validation.json`` records, for every simulation, which passed audit covers each of its files
(task, audit report, audited commit, sha256 of the file bytes at that commit) and which CAD the
audit ran on (the engine's ``CadSnapshot`` id and sha256, plus the CAD files the sim reads directly).

:func:`evaluate` compares that record with the files on disk and the CAD of a run:

* ``audited``    every file of the sim package has the bytes an audit passed, and the CAD is the same;
* ``changed``    code or CAD differ from the audited state (``reasons`` lists every difference);
* ``unaudited``  no audit has passed on this sim.

``audit_current`` is the per-sim flag; ``chain_current`` also requires every upstream sim to be
current. The aggregation gate (``gate.open``) is True only when every sim in the run is chain-current
(NORTH_STAR section 2: subsystems are aggregated into the showcase only after their audits).

Wording: NORTH_STAR reserves "validated" for physical tests. An audit is not a physical test, so the
flags say "audited" / "audit_current", never "validated". The file keeps the name the board gave it.

Recording a new audit (after the supervisor merges a task whose audit passed)::

    python -m px2_twin.core.validation record --task TRIG-18 --commit <audited sha>
    python -m px2_twin.core.validation seed     # rebuild the whole file from ops/state + git
    python -m px2_twin.core.validation status   # table of the current flags

See docs/core/validation.md.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterable, Literal

from pydantic import BaseModel, Field

from px2_twin.core.paths import DATA_DIR, PROJECT_DIR

REGISTRY_FILE = DATA_DIR / "validation.json"
REGISTRY_SCHEMA = 1
SIMS_REL = "px2_twin/sims"
ENGINE_CAD_ID = "2026-11-29_baseline"  # engine default (cad_import.load_snapshot); every audit so far ran on it

# CAD files a sim reads directly, outside the engine's CadSnapshot (found by grep of each package,
# 2026-12-01). A new export or snapshot matching a pattern changes the sim's CAD fingerprint.
CAD_INPUTS: dict[str, list[str]] = {
    "latch_contact": [
        "data/cad_snapshots/2026-12-01_asbuilt.json",   # read by latch_contact (as-built latch polygons)
        "data/cad_snapshots/trigger_v3_*.json",          # profile specs and midarm keep-out
    ],
    "shot_energy": [  # masses.py cad_export="auto": newest data/cad_exports/<id>/ with mass_properties.json
        "data/cad_exports/*/mass_properties.json",
        "data/cad_exports/*/groups.json",
        "data/cad_exports/*/transforms.json",
    ],
}

Status = Literal["audited", "changed", "unaudited"]


# ---------------------------------------------------------------- hashing


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _skip(rel_parts: tuple[str, ...]) -> bool:
    return any(p == "__pycache__" or p.startswith(".") for p in rel_parts) or rel_parts[-1].endswith(".pyc")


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


def cad_input_files(sim: str, root: Path = PROJECT_DIR, patterns: list[str] | None = None) -> dict[str, str]:
    pats = CAD_INPUTS.get(sim, []) if patterns is None else patterns
    out: dict[str, str] = {}
    for pat in pats:
        for p in sorted(root.glob(pat)):
            if p.is_file():
                out[p.relative_to(root).as_posix()] = sha256_bytes(p.read_bytes())
    return out


def cad_model_hash(cad: Any) -> str:
    raw = json.dumps(cad.model_dump(), sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- report model


class AuditRef(BaseModel):
    task: str
    audit_report: str | None = None
    commit: str
    merged_as: str | None = None


class SimValidation(BaseModel):
    sim: str
    status: Status
    audit_current: bool
    chain_current: bool
    audits: list[AuditRef] = Field(default_factory=list)
    whole_package_one_audit: bool = False   # False when files come from several audits (merged together)
    cad_snapshot_audited: str | None = None
    cad_snapshot_run: str | None = None
    reasons: list[str] = Field(default_factory=list)
    upstream_not_current: list[str] = Field(default_factory=list)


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
    out: dict[str, SimValidation] = {}
    for name, requires in sim_requires.items():
        rec = (reg.get("sims") or {}).get(name)
        audits = [AuditRef(**a) for a in (rec or {}).get("audits", [])]
        if not rec or not audits:
            out[name] = SimValidation(
                sim=name, status="unaudited", audit_current=False, chain_current=False,
                cad_snapshot_run=getattr(cad, "version", None),
                reasons=[(rec or {}).get("note") or "no passed audit recorded for this sim"],
            )
            continue
        rec = {**rec, "sim": name}
        reasons: list[str] = []
        files_rec: dict[str, dict[str, Any]] = rec.get("files", {})
        files_now = package_files(name, root)
        for path in sorted(set(files_rec) | set(files_now)):
            r = files_rec.get(path)
            if path not in files_now:
                reasons.append(f"code: {path} removed since the audit")
            elif r is None:
                reasons.append(f"code: {path} added since the audit")
            elif r.get("sha256") is None:
                reasons.append(f"code: {path} not covered by any passed audit")
            elif r["sha256"] != files_now[path]:
                reasons.append(f"code: {path} changed since audit {r.get('task')}")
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
            reasons=reasons,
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
        for n in allnames:
            if any(fnmatch.fnmatchcase(n, p) and n.count("/") == p.count("/") for p in pats):
                files[n] = sha256_bytes(_git_bytes(root, "show", f"{commit}:{n}"))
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


def _merged_tasks(root: Path, ref: str) -> list[dict[str, str]]:
    """Done tasks with an audited commit merged into ``ref``, oldest merge first."""
    merges = _git(root, "log", "--merges", "--first-parent", "--format=%H %P", ref).splitlines()
    by_parent: dict[str, tuple[int, str, str]] = {}
    for i, line in enumerate(merges):  # newest first
        h, p1, *ps = line.split()
        for p in ps:
            by_parent.setdefault(p, (i, h, p1))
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
        out.append({"task": s["task"], "commit": c, "merged_as": h, "base": p1, "order": i, "audit_report": report})
    out.sort(key=lambda t: -int(t["order"]))
    return out


def _touched(root: Path, base: str, commit: str, prefix: str) -> bool:
    return bool(_git(root, "diff", "--name-only", base, commit, "--", prefix))


def seed(root: Path = PROJECT_DIR, ref: str = "HEAD", sims: list[str] | None = None) -> dict[str, Any]:
    """Rebuild the registry from ops/state (done tasks), ops/audits (PASS reports) and git.

    A file of a sim is attributed to the latest merged audit whose branch changed the sim package and
    whose audited commit has the file's current bytes (at ``ref``). A file with no such audit is
    recorded with sha256 None: the sim is then not current until an audit covers it.
    """
    from px2_twin.core.registry import discover_sims

    names = sorted(discover_sims()) if sims is None else sims
    tasks = _merged_tasks(root, ref)
    reg: dict[str, Any] = {
        "schema": REGISTRY_SCHEMA,
        "about": "CORE-05 validation registry: per sim, the passed audits that cover each file of its package and the CAD they ran on. "
        "'audited' is not 'validated' (physical test). Regenerate: python -m px2_twin.core.validation seed; see docs/core/validation.md.",
        "generated_from": {"ref": _git(root, "rev-parse", ref), "states": "ops/state/*.json (state done)", "audits": "ops/audits/<task>.<n>.md (PASS)"},
        "sims": {},
    }
    for name in names:
        prefix = f"{SIMS_REL}/{name}"
        now = _files_at(root, ref, prefix)
        covering = [t for t in reversed(tasks) if _touched(root, t["base"], t["commit"], prefix)]  # newest first
        files: dict[str, dict[str, Any]] = {}
        at_cache: dict[str, dict[str, str]] = {}
        used: list[dict[str, str]] = []
        for path, sha in now.items():
            hit = None
            for t in covering:
                if t["commit"] not in at_cache:
                    at_cache[t["commit"]] = _files_at(root, t["commit"], prefix)
                if at_cache[t["commit"]].get(path) == sha:
                    hit = t
                    break
            files[path] = {"sha256": sha if hit else None, "task": hit["task"] if hit else None}
            if hit and hit not in used:
                used.append(hit)
        if not covering:
            reg["sims"][name] = {"audits": [], "files": {}, "note": "no passed audit has changed or reviewed this sim package (seed from ops/state)"}
            continue
        latest = max(used or covering, key=lambda t: -int(t["order"]))
        snap_rel = f"data/cad_snapshots/{ENGINE_CAD_ID}.json"
        reg["sims"][name] = {
            "audits": [
                {"task": t["task"], "audit_report": t["audit_report"], "commit": t["commit"], "merged_as": t["merged_as"]}
                for t in sorted(used, key=lambda t: -int(t["order"]))
            ],
            "cad_snapshot": {
                "id": ENGINE_CAD_ID,
                "sha256": sha256_bytes(_git_bytes(root, "show", f"{latest['commit']}:{snap_rel}")),
                "basis": "assumed: engine default snapshot; the audits reran the frozen/as-built presets on it (no other CadSnapshot loads)",
            },
            "cad_inputs": _cad_inputs_at(root, latest["commit"], name),
            "files": files,
        }
    return reg


def _task_base(root: Path, commit: str, ref: str = "HEAD") -> tuple[str, str | None]:
    """(where the task branch left main, merge commit or None) for an audited commit."""
    for line in _git(root, "log", "--merges", "--first-parent", "--format=%H %P", ref).splitlines():
        h, p1, *ps = line.split()
        if commit in ps:
            return p1, h
    return _git(root, "merge-base", commit, ref), None


def record(task: str, commit: str, root: Path = PROJECT_DIR, sims: list[str] | None = None,
           path: Path | None = None, audit_report: str | None = None, at_merge: bool = False) -> dict[str, Any]:
    """Add one passed audit to the registry, against the files on disk (the merged tree).

    For each sim package the task changed (or ``sims``), each file on disk is attributed to this task if
    its bytes equal those at ``commit``; otherwise it keeps its previous attribution if its bytes are
    still the recorded ones; otherwise it is recorded as not covered (sha256 None). The CAD record is
    taken at ``commit``. ``at_merge``: called inside the merge, before the merge commit is final, so
    ``merged_as`` is left None.
    """
    from px2_twin.core.registry import discover_sims

    reg = load_registry(path)
    report = audit_report or _audit_report_for(root, task)
    if report is None:
        raise ValueError(f"no PASS audit report ops/audits/{task}.<n>.md: refusing to record {task}")
    base, merged_as = _task_base(root, commit)
    if at_merge:
        merged_as = None
    names = sims if sims is not None else [
        n for n in sorted(discover_sims()) if _touched(root, base, commit, f"{SIMS_REL}/{n}")
    ]
    snap_rel = f"data/cad_snapshots/{ENGINE_CAD_ID}.json"
    for name in names:
        at = _files_at(root, commit, f"{SIMS_REL}/{name}")
        now = package_files(name, root)
        rec = reg.setdefault("sims", {}).setdefault(name, {})
        rec.pop("note", None)
        old = rec.get("files", {})
        files: dict[str, dict[str, Any]] = {}
        for p, sha in now.items():
            if at.get(p) == sha:
                files[p] = {"sha256": sha, "task": task}
            elif old.get(p, {}).get("sha256") == sha:
                files[p] = old[p]
            else:
                files[p] = {"sha256": None, "task": None}
        rec["files"] = files
        used = {v["task"] for v in files.values() if v["task"]}
        rec["audits"] = [a for a in ([{"task": task, "audit_report": report, "commit": commit, "merged_as": merged_as}]
                                     + [a for a in rec.get("audits", []) if a["task"] != task]) if a["task"] in used]
        rec["cad_snapshot"] = {
            "id": ENGINE_CAD_ID,
            "sha256": sha256_bytes(_git_bytes(root, "show", f"{commit}:{snap_rel}")),
            "basis": "assumed: engine default snapshot; the audits reran the frozen/as-built presets on it (no other CadSnapshot loads)",
        }
        rec["cad_inputs"] = _cad_inputs_at(root, commit, name)
    return reg


def write_registry(reg: dict[str, Any], path: Path | None = None) -> Path:
    p = Path(path) if path is not None else REGISTRY_FILE
    p.write_text(json.dumps(reg, indent=1, sort_keys=False) + "\n", encoding="utf-8", newline="\n")
    return p


# ---------------------------------------------------------------- CLI


def _status_table(rep: ValidationReport) -> str:
    lines = [f"{'sim':18s} {'status':10s} {'own':5s} {'chain':5s} audits / first reason"]
    for n, sv in rep.sims.items():
        aud = "+".join(a.task for a in sv.audits) or "-"
        why = sv.reasons[0] if sv.reasons else (f"upstream {sv.upstream_not_current}" if sv.upstream_not_current else "")
        lines.append(f"{n:18s} {sv.status:10s} {str(sv.audit_current):5s} {str(sv.chain_current):5s} {aud}  {why}")
    lines.append(f"gate open: {rep.gate.open}  blocking: {rep.gate.blocking}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m px2_twin.core.validation")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s_seed = sub.add_parser("seed", help="rebuild data/validation.json from ops/state, ops/audits and git")
    s_seed.add_argument("--ref", default="HEAD")
    s_seed.add_argument("--check", action="store_true", help="do not write; exit 1 if the file differs")
    s_rec = sub.add_parser("record", help="add one passed audit")
    s_rec.add_argument("--task", required=True)
    s_rec.add_argument("--commit", required=True)
    s_rec.add_argument("--sims", default=None, help="comma list; default: the sim packages the task changed")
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
