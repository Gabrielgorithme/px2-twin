"""CORE-20: per shipped preset, which check rows change when Gabriel's limits of 2026-12-01 are applied.

Before: the preset as shipped (defaults 100 N, 1.0 %, 135 deg). After: the same preset with the overrides
of docs/core/make_gabriel_limits_preset.py (120 N, 0.77 %, 140 deg). Full engine run, every row compared on
status, limit and value. For asbuilt_2026_12_01_gabriel_limits, before is its base asbuilt_2026_12_01.

Usage, from the repo root:
    PYTHONPATH=. python docs/core/limits_before_after.py <out.json>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_gabriel_limits_preset import BASE, GABRIEL_2026_12_01, NAME  # noqa: E402

from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.core.engine import TwinEngine, apply_overrides, list_presets, load_preset  # noqa: E402


def rows(res):
    return {c.id: {"status": c.status, "limit": c.limit, "value": c.value} for c in res.checks}


def main(out_path: str) -> None:
    eng, cad = TwinEngine(), load_snapshot()
    report = {}
    for name in list_presets():
        if name == NAME:
            before_d, after_d = load_preset(BASE), load_preset(NAME)
        else:
            before_d = load_preset(name)
            after_d = apply_overrides(before_d, GABRIEL_2026_12_01)
        b, a = rows(eng.run(before_d, cad=cad)), rows(eng.run(after_d, cad=cad))
        assert set(a) == set(b), (name, set(a) ^ set(b))
        changed = {k: {"before": b[k], "after": a[k]} for k in b if a[k] != b[k]}
        report[name] = {"n_rows": len(b), "changed": changed}
        print(f"\n== {name}: {len(b)} rows, {len(changed)} differ")
        for k, v in changed.items():
            print(f"  {k}: {v['before']} -> {v['after']}")
    Path(out_path).write_text(json.dumps(report, indent=1, sort_keys=True), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1])
