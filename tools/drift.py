"""Drift detector CLI: compare the CAD as built against a twin preset.

    python -m tools.drift                                # preset frozen_2026_11_29
    python -m tools.drift --preset asbuilt_2026_11_30
    python -m tools.drift --all-presets --json audit_out/drift.json
    px2-twin drift --preset asbuilt_2026_11_30          # same thing through the twin CLI

Exit codes: 0 no unexplained drift; 1 unexplained drift, or a CAD value the tool is built to read could
not be read (status `unread`); 2 usage error, missing or unparsable snapshot file, or a missing or malformed
data/cad_snapshots/classification.json (also with --allow-stale);
3 a file in data/cad_snapshots/ is not classified in classification.json "snapshots" (KNOWN_SNAPSHOTS), or an entry of
data/cad_exports/ is not classified in its "exports" (KNOWN_EXPORTS), i.e. a CAD pass this version has not seen
(use --allow-stale to run anyway). The CAD lane owns classification.json and adds its own entries (CORE-28).
With --strict, rows whose CAD value is still pending also give exit 1.
A match printed as MATCH-DOC rests on a value quoted from a document, not on a snapshot read.
Logic and the field map live in px2_twin/core/drift.py.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.drift import (
    ClassificationError,
    compare,
    newer_unread_snapshots,
    read_cad,
    summarize,
    unclassified_exports,
)
from px2_twin.core.engine import load_preset
from px2_twin.core.paths import PRESETS_DIR

ORDER = {"unread": 0, "drift": 1, "explained": 2, "pending": 3, "info": 4, "match": 5}


def _fmt(v) -> str:
    if isinstance(v, float):
        return f"{v:.8g}"
    if isinstance(v, (list, tuple)):
        return "(" + ", ".join(_fmt(x) for x in v) + ")"
    return str(v)


def _quoted_only(r) -> bool:
    """A match whose CAD side is only a quoted document value (no snapshot read behind it)."""
    return r.status == "match" and r.kind == "document"


def run(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="drift", description="PX2 drift detector: CAD vs twin parameters")
    ap.add_argument("--preset", action="append", dest="presets", help="preset name (repeatable); default frozen_2026_11_29")
    ap.add_argument("--all-presets", action="store_true", help="check every preset in data/presets")
    ap.add_argument("--cad", default="2026-11-29_baseline", help="twin CadSnapshot to check beside the preset")
    ap.add_argument("--snapshot-dir", help="folder holding the CAD readings (default data/cad_snapshots)")
    ap.add_argument("--exports-dir", help="folder holding the CAD export packs (default data/cad_exports)")
    ap.add_argument("--json", dest="json_out", help="write all rows to this JSON file")
    ap.add_argument("--strict", action="store_true", help="pending CAD values also fail")
    ap.add_argument("--allow-stale", action="store_true", help="run even if a newer as-built snapshot is unread")
    ap.add_argument("--classification", help="drift classification file (default data/cad_snapshots/classification.json)")
    ap.add_argument("--quiet", action="store_true", help="print only drift and explained rows")
    args = ap.parse_args(argv)

    sdir = Path(args.snapshot_dir) if args.snapshot_dir else None
    edir = Path(args.exports_dir) if args.exports_dir else None
    cls = Path(args.classification) if args.classification else None
    try:
        unread = newer_unread_snapshots(sdir, cls)
        unread_exp = unclassified_exports(edir, cls)
    except ClassificationError as exc:  # never skipped, --allow-stale included
        print(f"error: ClassificationError: {exc}")
        return 2
    where = args.classification or "data/cad_snapshots/classification.json"
    if (unread or unread_exp) and not args.allow_stale:
        if unread:
            print(f"STALE: snapshot file(s) {unread} are not classified in {where} "
                  "\"snapshots\" (KNOWN_SNAPSHOTS).")
        if unread_exp:
            print(f"STALE: CAD export(s) {unread_exp} in data/cad_exports are not classified in "
                  f"{where} \"exports\" (KNOWN_EXPORTS).")
        print("Classify each entry in data/cad_snapshots/classification.json (the CAD lane adds its own entries; "
              "a reader for a new value is a CORE task), or rerun with --allow-stale.")
        return 3

    if args.all_presets:
        presets = sorted(p.stem for p in PRESETS_DIR.glob("*.json"))
    else:
        presets = args.presets or ["frozen_2026_11_29"]
    try:
        readings = read_cad(sdir, edir)
        cad = load_snapshot(args.cad)
        designs = {p: load_preset(p) for p in presets}
    except (FileNotFoundError, KeyError, ValueError) as exc:  # ValueError: a snapshot file that is not JSON
        print(f"error: {type(exc).__name__}: {exc}")
        return 2

    worst = 0
    report = {"failed_readings": dict(getattr(readings, "failed", {})),
              "readings": {k: {"value": r.value, "unit": r.unit, "source": r.source, "kind": r.kind, "note": r.note}
                           for k, r in readings.items()},
              "presets": {}}
    for name, design in designs.items():
        rows = compare(design, readings, cad)
        counts = summarize(rows)
        print(f"\n=== drift: preset {name} vs CAD (snapshots, CAD-01 pack, change log) | {counts}")
        for r in sorted(rows, key=lambda r: (ORDER[r.status], r.field)):
            if args.quiet and r.status not in ("unread", "drift", "explained"):
                continue
            unit = f" {r.unit}" if r.unit else ""
            d = f"  delta {_fmt(r.delta)}" if r.delta not in (None, 0, 0.0) and r.status != "match" else ""
            tag = "MATCH-DOC" if _quoted_only(r) else r.status.upper()
            print(f"[{tag:9s}] {r.field:44s} twin {_fmt(r.twin)} | CAD {_fmt(r.cad)}{unit}{d}")
            if r.status != "match" or not args.quiet:
                print(f"{'':12s}source ({r.kind or '-'}): {r.source}")
            if r.note and r.status != "match":
                print(f"{'':12s}note: {r.note}")
        bad = counts.get("drift", 0) + counts.get("unread", 0) + (counts.get("pending", 0) if args.strict else 0)
        if bad:
            worst = 1
        quoted = sorted(r.field for r in rows if _quoted_only(r))
        print(f"{len(quoted)} of the {counts.get('match', 0)} match rows are MATCH-DOC: the CAD side is a value quoted from a document, "
              "not read from a snapshot, so these rows cannot turn red after a CAD pass until a snapshot exports the value.")
        report["presets"][name] = {"counts": counts, "match_on_document_only": quoted, "rows": [r.__dict__ for r in rows]}
    if args.json_out:
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json_out).write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print("\nRESULT:", "unexplained drift or unread CAD value" if worst else "no unexplained drift")
    return worst


if __name__ == "__main__":
    sys.exit(run())
