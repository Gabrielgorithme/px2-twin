"""CAD-STALE: which derived geometry files are behind Gabriel's CAD (read-only, no SolidWorks).

Every derived geometry file that the studies or the twin load (outline JSONs, faces files, snapshots, STEP copies, mesh
sets, parameter/spec files) has one row in ``data/cad_sync/derived.json``: the CAD file(s) it was read from (path
relative to the CAD folder), each file's SHA-256 and mtime **at extraction**, the read date and the task. A source
recorded as ``unknown`` (no hash was kept when it was read, and the CAD was saved after the read) counts as stale.

    python -m px2_twin.cad_stale            # plain list; exit 0 when nothing is stale, 1 otherwise
    python -m px2_twin.cad_stale --json     # the same as JSON (for CUT-READY and the coordinator's dashboard)
    python -m px2_twin.cad_stale --cad <folder>   # another CAD folder (default: PX2_ONEDRIVE or OneDrive\\PX2)
    python -m px2_twin.cad_stale --parts Sear TriggerLeft   # only what concerns these parts (a CAD-RESYNC task)

It also lists the open ``cad_sync`` refusals committed under ``data/cad_sync/pending/`` (CAD-STALE part 3): a part
the guard refused and nobody has accepted yet is a pending resync, and it counts in the exit code too.

Shared loaders (``docs/trigger_hw/hw_geom.py``) call :func:`require_current` before they read a derived file: a stale
row raises :class:`StaleGeometry` unless the caller passes ``allow_stale=True`` or the environment variable
``PX2_ALLOW_STALE_GEOM=1`` is set (a script that must reproduce a historical row on the old file says so).

Rows with ``pinned`` are kept on the old CAD on purpose (a frozen baseline, drift's dated references: drift itself
compares them to the CAD); rows with ``superseded_by`` name the newer file that replaced them for current work. Both
are listed apart and do not count in the exit code.

Governing checks (audit 12-21, a06 F5: the 12-18 stale trigger outline and TRIG-INSERT's hand-made outline 0.8 mm off
the CAD insert were both found by people, not by this tool). A row's optional ``governing`` lists the readers whose
result decides a margin or a check (a sim, a study, a test with a limit; path prefixes like the ``readers`` entries).
Such a row must be current whatever else it says: an ``unknown`` source (no CAD hash recorded), a changed or missing
one, fails it even when the row is ``pinned`` or ``superseded_by``. These rows are listed under GOVERNING and count in
the exit code. A governing loader calls ``require_current(path, governing=True)``, which ignores ``allow_stale`` and
``PX2_ALLOW_STALE_GEOM``. ``merge_problems(changed_paths)`` is the orchestrator's merge check (see its docstring).

Effort rows (CAD-RESYNC-LAST): every active typed row of ``px2_twin/effort/rows.json`` and ``rows_hand.json`` names in
``px2_twin/effort/geometry.json`` the CAD file(s) and SHA-256 its stress stands on. A row whose file differs, or that
names none, is listed under EFFORT ROWS and counts in the exit code.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MANIFEST = REPO / "data" / "cad_sync" / "derived.json"
PENDING_DIR = REPO / "data" / "cad_sync" / "pending"
EFFORT = REPO / "px2_twin" / "effort"
ENV_ALLOW = "PX2_ALLOW_STALE_GEOM"
ENV_CAD = "PX2_ONEDRIVE"
DEFAULT_CAD = Path(r"C:\Users\gabri\OneDrive\PX2")
# CAD files frozen by Gabriel: a different hash is a red line and counts in the exit code (audit 12-21, a06 F4).
# NutV2: ordered from the maker 12-04, frozen as saved 2026-12-03 20:25 (run2/lock/3_trigger.md). That file was 9614f194...;
# since 12-31 the same shape as SolidWorks 2027 saved it (53 of 53 faces equal, CAD-HASH-2027; Gabriel's yes).
# The hash itself lives in run2/frozen_cad.json, one place for the run and for this tool.
FROZEN_CAD = json.loads((REPO / "run2" / "frozen_cad.json").read_text(encoding="utf-8"))


class StaleGeometry(RuntimeError):
    """A derived geometry file is behind its CAD source."""


class NoCadFolder(RuntimeError):
    """The CAD folder is not there (another machine, OneDrive not synced)."""


def cad_dir(cad: str | Path | None = None) -> Path:
    return Path(cad) if cad else Path(os.environ.get(ENV_CAD, str(DEFAULT_CAD)))


def load_manifest(path: Path = MANIFEST) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _mtime_iso(ns: int) -> str:
    return _dt.datetime.fromtimestamp(ns / 1e9).strftime("%Y-%m-%d %H:%M")


class _Hasher:
    """Hashes each CAD file once per run (several rows share a part)."""

    def __init__(self, root: Path):
        self.root = root
        self._c: dict[str, dict] = {}

    def now(self, rel: str) -> dict:
        if rel not in self._c:
            p = self.root / rel
            if not p.is_file():
                self._c[rel] = {"exists": False}
            else:
                st = p.stat()
                self._c[rel] = {"exists": True, "sha256": sha256(p), "mtime": _mtime_iso(st.st_mtime_ns),
                                "mtime_ns": st.st_mtime_ns}
        return self._c[rel]


def source_state(src: dict, h: _Hasher) -> dict:
    """One source of a row against the current CAD file: current / changed / unknown / missing."""
    now = h.now(src["cad"])
    out = {"cad": src["cad"], "at_read": src.get("sha256", "unknown"), "read_mtime": src.get("mtime")}
    if not now["exists"]:
        out.update(state="missing", why="the CAD file is not in the CAD folder any more")
    elif src.get("sha256", "unknown") == "unknown":
        out.update(state="unknown", now_mtime=now["mtime"],
                   why=src.get("why") or "no hash recorded at the read; the CAD was saved after it")
    elif src["sha256"] == now["sha256"]:
        out.update(state="current", now_mtime=now["mtime"])
    else:
        out.update(state="changed", now_mtime=now["mtime"], why="the CAD file was saved since the read")
    return out


def row_state(row: dict, h: _Hasher) -> dict:
    srcs = [source_state(s, h) for s in row.get("sources", [])]
    bad = [s for s in srcs if s["state"] != "current"]
    if not row.get("sources"):
        state = "unknown"
    else:
        state = "stale" if bad else "current"
    if row.get("pinned"):
        kind = "pinned"
    elif row.get("superseded_by"):
        kind = "superseded"
    else:
        kind = "live"
    return {"derived": row["derived"], "what": row.get("what", ""), "task": row.get("task"),
            "read_on": row.get("read_on"), "readers": row.get("readers", []), "state": state, "kind": kind,
            "behind": bad, "n_sources": len(srcs), "why_unknown": row.get("why_unknown"),
            "pinned": row.get("pinned"), "superseded_by": row.get("superseded_by"),
            "governing": list(row.get("governing") or [])}


def open_pending(pending_dir: Path = PENDING_DIR) -> list[dict]:
    """Committed cad_sync refusals whose parts are not all accepted yet (CAD-STALE part 3)."""
    out = []
    if not pending_dir.exists():
        return out
    for p in sorted(pending_dir.glob("*.pending.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("status", "open") == "open":
            out.append(dict(d, file=str(p.relative_to(REPO)).replace("\\", "/") if p.is_relative_to(REPO) else str(p)))
    return out


def effort_stale(h: "_Hasher", folder: Path = EFFORT) -> list[dict]:
    """The active typed Effort rows whose part was saved since (or that name no part file): id, basis, files behind."""
    geom = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))["rows"]
    out = []
    for f in ("rows.json", "rows_hand.json"):
        for r in json.loads((folder / f).read_text(encoding="utf-8"))["rows"]:
            if not r.get("active", True) or r["derive"]["kind"] == "identity":
                continue
            g = geom.get(r["id"])
            if g is None:
                out.append({"row": r["id"], "basis": "", "behind": [{"cad": ", ".join(r["cad_products"]), "state": "unknown",
                                                                      "why": "no entry in px2_twin/effort/geometry.json"}]})
                continue
            bad = [s for s in (source_state(p, h) for p in g["parts"]) if s["state"] != "current"]
            if bad:
                out.append({"row": r["id"], "basis": g["basis"], "behind": bad})
    return out


def stale_report(cad: str | Path | None = None, manifest: Path = MANIFEST, pending_dir: Path = PENDING_DIR,
                 effort: Path | None = None) -> dict:
    """``effort``: the folder of the Effort tables; by default the repo's, with the repo's own manifest only (a test's
    temporary CAD folder and manifest have no Effort rows)."""
    root = cad_dir(cad)
    if not root.is_dir():
        raise NoCadFolder(f"CAD folder not found: {root}. Set {ENV_CAD} to Gabriel's PX2 CAD folder or pass --cad.")
    man = load_manifest(manifest)
    h = _Hasher(root)
    rows = [row_state(r, h) for r in man["rows"]]
    pend = open_pending(pending_dir)
    live_stale = [r for r in rows if r["kind"] == "live" and r["state"] != "current"]
    gov = [r for r in rows if r["governing"] and r["state"] != "current"]
    frozen = frozen_changed(h)
    folder = effort or (EFFORT if Path(manifest) == MANIFEST else None)
    eff = effort_stale(h, folder) if folder else []
    return {"cad_folder": str(root), "checked": _dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "n_rows": len(rows), "stale": live_stale, "governing_stale": gov,
            "current": [r["derived"] for r in rows if r["kind"] == "live" and r["state"] == "current"],
            "pinned": [r for r in rows if r["kind"] == "pinned"],
            "superseded": [r for r in rows if r["kind"] == "superseded"],
            "pending_refusals": pend, "frozen_changed": frozen, "effort_stale": eff,
            "ok": not live_stale and not eff and not pend and not gov and not [f for f in frozen if f["state"] == "changed"]}


def frozen_changed(h: "_Hasher", frozen: dict | None = None) -> list[dict]:
    """Frozen CAD files whose hash differs from the frozen one ("changed": red, counts in the exit code), or that are
    not in this CAD folder ("missing": printed only; another folder, or a rename that cad_sync's inventory reports)."""
    out = []
    for rel, want in (FROZEN_CAD if frozen is None else frozen).items():
        now = h.now(rel)
        if not now["exists"]:
            out.append({"cad": rel, "state": "missing", "frozen": want})
        elif now["sha256"] != want:
            out.append({"cad": rel, "state": "changed", "frozen": want, "now": now["sha256"], "now_mtime": now["mtime"]})
    return out


def _part_of(cad_rel: str) -> str:
    return cad_rel.replace(chr(92), "/").rsplit("/", 1)[-1].rsplit(".", 1)[0].lower()


def for_parts(rep: dict, parts: list[str]) -> dict:
    """The report narrowed to some parts (CAD file names without extension, or cad_sync component names): the live
    stale rows with a source behind among them (only those sources kept) and the open refusals naming them (only
    those parts kept). ``ok`` is recomputed on what is left. A CAD-RESYNC task ends on this (CAD-RESYNC-AUTO)."""
    want = {x.lower() for x in parts}
    stale = []
    for r in rep["stale"]:
        hit = [b for b in r["behind"] if _part_of(b["cad"]) in want]
        if hit:
            stale.append(dict(r, behind=hit))
    pend = []
    for d in rep["pending_refusals"]:
        hit = [x for x in d.get("refused", []) if x.lower() in want]
        if hit:
            pend.append(dict(d, refused=hit))
    gov = [dict(r, behind=[b for b in r["behind"] if _part_of(b["cad"]) in want])
           for r in rep.get("governing_stale", []) if any(_part_of(b["cad"]) in want for b in r["behind"])]
    eff = [dict(r, behind=[b for b in r["behind"] if _part_of(b["cad"]) in want])
           for r in rep.get("effort_stale", []) if any(_part_of(b["cad"]) in want for b in r["behind"])]
    return dict(rep, parts=sorted(parts, key=str.lower), stale=stale, pending_refusals=pend, governing_stale=gov,
                effort_stale=eff, ok=not stale and not pend and not gov and not eff)


def _row_for(path: str | Path, man: dict) -> dict | None:
    p = Path(path)
    rel = (str(p.resolve().relative_to(REPO)) if p.is_absolute() else str(p)).replace("\\", "/")
    for r in man["rows"]:
        if r["derived"] == rel or r.get("derived_part") == rel:
            return r
    return None


def require_current(path: str | Path, allow_stale: bool = False, cad: str | Path | None = None,
                    manifest: Path = MANIFEST, governing: bool = False) -> dict:
    """Check a derived file against its CAD before loading it. Returns the row state.

    Raises StaleGeometry when the row is stale (changed, unknown or missing source) unless ``allow_stale`` or
    ``PX2_ALLOW_STALE_GEOM=1``. A file with no manifest row is refused the same way (it cannot be checked). With no CAD
    folder on this machine, a row whose sources all have a recorded hash is let through with a warning on stderr (it
    cannot be checked here); an ``unknown`` source is stale anywhere.

    ``governing=True`` (a loader whose result decides a margin or a check): no override; ``allow_stale`` and
    ``PX2_ALLOW_STALE_GEOM`` are ignored, so a governing check can never run on geometry with no recorded CAD source.
    """
    allow = not governing and (allow_stale or os.environ.get(ENV_ALLOW, "") not in ("", "0"))
    man = load_manifest(manifest)
    row = _row_for(path, man)
    hint = (f"Re-extract it from the current CAD (python -m px2_twin.cad_stale lists what is behind), or, to reproduce a "
            f"historical row on purpose, pass allow_stale=True or set {ENV_ALLOW}=1.")
    if row is None:
        if allow:
            return {"derived": str(path), "state": "unlisted"}
        raise StaleGeometry(f"{path}: not in data/cad_sync/derived.json, so its CAD source cannot be checked. {hint}")
    root = cad_dir(cad)
    if not root.is_dir():
        if all(s.get("sha256", "unknown") != "unknown" for s in row.get("sources", [])) and row.get("sources"):
            print(f"cad_stale: CAD folder {root} not found; {row['derived']} not checked against the CAD",
                  file=sys.stderr)
            return {"derived": row["derived"], "state": "unchecked"}
        st = {"derived": row["derived"], "state": "stale", "behind": [{"cad": s["cad"], "state": "unknown"}
                                                                     for s in row.get("sources", [])]}
    else:
        st = row_state(row, _Hasher(root))
    if st["state"] != "current" and not allow:
        lines = "; ".join(f"{b['cad']} {b['state']}" + (f" (saved {b.get('now_mtime')})" if b.get("now_mtime") else "")
                          for b in st.get("behind", []))
        newer = f" Newer file: {row['superseded_by']}." if row.get("superseded_by") else ""
        raise StaleGeometry(f"{row['derived']} (read {row.get('read_on')} by {row.get('task')}) is behind its CAD: "
                            f"{lines or 'no CAD source recorded'}.{newer} {hint}")
    return st


def _reader_path(reader: str) -> str:
    return reader.strip().split(" ", 1)[0].strip("/").replace("\\", "/")


def _touches(path: str, prefix: str) -> bool:
    return bool(prefix) and (path == prefix or path.startswith(prefix.rstrip("/") + "/"))


def merge_problems(changed: list[str], cad: str | Path | None = None, manifest: Path = MANIFEST,
                   pending_dir: Path = PENDING_DIR) -> list[str]:
    """For the orchestrator's merge (audit 12-21, a06 F5): why this branch must not merge, given the repo paths it
    changes ([] = nothing against it). Scoped to the branch, so stale rows it does not touch never block it:

    * a derived file it changes that has a manifest row whose sources are not current (a re-extraction that did not
      record the CAD hash it read, or that read an older CAD) — pinned rows excepted (they cannot change on purpose);
    * a governing reader it changes (``governing`` prefixes of any row) while that row is not current: the check would
      decide on geometry with no recorded or an outdated CAD source;
    * an open committed cad_sync refusal for a part whose rows it changes.
    Temporary exemption (coordinator, 12-28, under Gabriel's 12-16 rule): a row or refusal may name, in ``waits_for``, the
    queued task that takes up the rest. A row's exemption covers only the CAD files it lists, only at the exact hash it
    lists (any later save blocks again), never a governing reader; ``cad_stale`` still reports the row as stale.
    With no CAD folder on this machine it cannot check, and says so in one line (the merge runs where the CAD is)."""
    man = load_manifest(manifest)
    ch = [c.replace("\\", "/").strip("/") for c in changed if c]
    root = cad_dir(cad)
    if not root.is_dir():
        return [f"cad_stale: CAD folder {root} not found, geometry sources not checked"] if any(
            _row_for(c, man) for c in ch) else []
    h = _Hasher(root)
    out: list[str] = []
    parts_touched: set[str] = set()
    for row in man["rows"]:
        derived = row["derived"].split("#", 1)[0]
        hit_file = [c for c in ch if c == derived or _touches(c, derived) or c == row.get("derived_part")]
        hit_gov = [c for c in ch for g in row.get("governing") or [] if _touches(c, _reader_path(g))]
        if not hit_file and not hit_gov:
            continue
        st = row_state(row, h)
        if hit_file:
            parts_touched.update(_part_of(s["cad"]) for s in row.get("sources", []))
        if st["state"] == "current":
            continue
        behind = "; ".join(f"{b['cad']} {b['state']}" for b in st["behind"]) or "no CAD source recorded"
        waits = (row.get("waits_for") or {}).get("cad", {}) if (row.get("waits_for") or {}).get("task") else {}
        waiting = bool(st["behind"]) and all(
            b["state"] == "changed" and waits.get(b["cad"]) == h.now(b["cad"])["sha256"] for b in st["behind"])
        if hit_file and not row.get("pinned") and not waiting:
            out.append(f"{row['derived']} changed on this branch but its CAD source is not current ({behind}): "
                       "re-extract it from the current CAD and record the hash in data/cad_sync/derived.json")
        if hit_gov:
            out.append(f"{', '.join(sorted(set(hit_gov)))} is a governing check on {row['derived']}, whose CAD source "
                       f"is not current ({behind}): build that geometry from a current CAD export first")
    for d in open_pending(pending_dir):
        w = d.get("waits_for") or {}
        later = set(w.get("parts", [])) if w.get("task") else set()
        hit = [x for x in d.get("refused", []) if x.lower() in parts_touched and x not in later]
        if hit:
            out.append(f"open cad_sync refusal {d['file']} for {', '.join(hit)}: accept or resync it before merging")
    return out


# --------------------------------------------------------------------------------------------------------- CLI
def _print(rep: dict) -> None:
    print(f"CAD folder {rep['cad_folder']}, checked {rep['checked']}: {rep['n_rows']} derived files in "
          f"data/cad_sync/derived.json")
    if rep.get("parts"):
        print(f"Only what concerns the parts: {', '.join(rep['parts'])}")
    if rep["stale"]:
        print(f"\nSTALE ({len(rep['stale'])}): derived file, read on / by, CAD source behind, who reads it")
        for r in rep["stale"]:
            print(f"- {r['derived']}  (read {r['read_on']} by {r['task']}): {r['what']}")
            for b in r["behind"][:8]:
                when = f", CAD saved {b['now_mtime']}" if b.get("now_mtime") else ""
                print(f"    {b['cad']}: {b['state']}{when}" + (f" ({b['why']})" if b.get("why") else ""))
            if len(r["behind"]) > 8:
                print(f"    ... and {len(r['behind']) - 8} more of {r['n_sources']} sources")
            if r.get("why_unknown"):
                print(f"    why unknown: {r['why_unknown']}")
            if r["readers"]:
                print(f"    read by: {', '.join(r['readers'][:6])}" + (" ..." if len(r["readers"]) > 6 else ""))
    else:
        print("\nNo live derived file is behind its CAD.")
    for f in rep.get("frozen_changed", []):
        print(f"\nFROZEN FILE {f['state'].upper()}: {f['cad']}" + (f" (saved {f['now_mtime']})" if f.get("now_mtime")
              else "") + f"; frozen hash {f['frozen'][:12]}... A frozen part changes only with Gabriel's yes.")
    if rep.get("governing_stale"):
        print(f"\nGOVERNING ({len(rep['governing_stale'])}): a check that decides a margin reads geometry whose CAD "
              "source is not current (pinned or superseded does not excuse it):")
        for r in rep["governing_stale"]:
            print(f"- {r['derived']}  (read {r['read_on']} by {r['task']}), governing: {', '.join(r['governing'][:4])}")
            for b in r["behind"][:4]:
                print(f"    {b['cad']}: {b['state']}" + (f" ({b['why']})" if b.get("why") else ""))
    if rep.get("effort_stale"):
        print(f"\nEFFORT ROWS ({len(rep['effort_stale'])}): the part was saved since the row was solved. Re-solve it, or record "
              "the new hash in px2_twin/effort/geometry.json with why the edit does not reach the row:")
        for r in rep["effort_stale"]:
            print(f"- {r['row']}: " + "; ".join(f"{b['cad']} {b['state']}" + (f" ({b['why']})" if b.get("why") else "") for b in r["behind"]))
    if rep["pending_refusals"]:
        print(f"\nPENDING RESYNC ({len(rep['pending_refusals'])} committed cad_sync refusal(s), parts not accepted yet):")
        for p in rep["pending_refusals"]:
            print(f"- {p['file']}: read {p.get('date')} by {p.get('task')}, refused: {', '.join(p.get('refused', []))}")
    print(f"\nCurrent: {len(rep['current'])}. Pinned on purpose: {len(rep['pinned'])}. "
          f"Superseded (historical, newer file named): {len(rep['superseded'])}.")
    for r in rep["superseded"]:
        print(f"  superseded: {r['derived']} -> {r['superseded_by']} ({r['state']})")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m px2_twin.cad_stale", description=__doc__.split("\n\n")[0])
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    ap.add_argument("--cad", help=f"CAD folder (default ${ENV_CAD} or {DEFAULT_CAD})")
    ap.add_argument("--manifest", default=str(MANIFEST))
    ap.add_argument("--pending", default=str(PENDING_DIR))
    ap.add_argument("--parts", nargs="+", metavar="PART",
                    help="only the rows and refusals that concern these parts (CAD file names without extension)")
    a = ap.parse_args(argv)
    try:
        rep = stale_report(a.cad, Path(a.manifest), Path(a.pending))
    except NoCadFolder as exc:
        print(f"cad_stale: {exc}", file=sys.stderr)
        return 2
    if a.parts:
        rep = for_parts(rep, a.parts)
    if a.json:
        print(json.dumps(rep, indent=1))
    else:
        _print(rep)
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
