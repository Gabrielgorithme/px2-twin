"""STR-06: prove draw_force results bit-identical across a code change, for the existing section modes.

Usage (repo root):
    python -m px2_twin.sims.string_opt.bit_identity dump <file.json>      # on the old code (e.g. a worktree at origin/main)
    python -m px2_twin.sims.string_opt.bit_identity dump <file2.json>     # on the new code
    python -m px2_twin.sims.string_opt.bit_identity compare <file.json> <file2.json>

`dump` runs draw_force on every preset in data/presets, once per existing section mode (scaled_25mm,
stadium, rectangular), at the preset's own width and at 20 mm, and writes the whole output (every field,
every point, over-travel included) and every check, with floats written by repr so that equality of the
files is equality of the bits. `compare` lists every key that differs. Read-only on presets and snapshots.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM

REPO = Path(__file__).resolve().parents[3]
MODES = ("scaled_25mm", "stadium", "rectangular")


def _cases() -> list[tuple[str, str, float | None]]:
    presets = sorted(p.stem for p in (REPO / "data" / "presets").glob("*.json"))
    return [(p, m, w) for p in presets for m in MODES for w in (None, 20.0)]


def _flat(obj, prefix: str = "") -> dict[str, str]:
    """Flatten to {path: repr(leaf)}; repr of a float is exact."""
    out: dict[str, str] = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(_flat(v, f"{prefix}.{k}" if prefix else str(k)))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            out.update(_flat(v, f"{prefix}[{i}]"))
    else:
        out[prefix] = repr(obj)
    return out


def dump(path: Path) -> None:
    cad = load_snapshot()
    res: dict = {}
    for preset, mode, width in _cases():
        d = load_preset(preset)
        upd = {"section_mode": mode}
        if width is not None:
            upd["limb_width_mm"] = width
        ls = d.limbs_strings.model_copy(update=upd)
        d = d.model_copy(update={"limbs_strings": ls})
        key = f"{preset}|{mode}|{'preset_w' if width is None else width}"
        try:
            out, checks = DRAW_SIM.run(d, cad, {})
        except Exception as e:  # noqa: BLE001 - record and compare the failure too
            res[key] = {"error": repr(e)}
            continue
        res[key] = _flat({"output": out.model_dump(), "checks": [c.model_dump() for c in checks]})
        print(key, len(res[key]), flush=True)
    path.write_text(json.dumps(res, indent=0, sort_keys=True), encoding="utf-8")


def compare(a: Path, b: Path) -> int:
    da = json.loads(a.read_text(encoding="utf-8"))
    db = json.loads(b.read_text(encoding="utf-8"))
    n_diff = 0
    for case in sorted(set(da) | set(db)):
        ca, cb = da.get(case), db.get(case)
        if ca is None or cb is None:
            print(f"{case}: only in {'b' if ca is None else 'a'}")
            n_diff += 1
            continue
        keys = sorted(set(ca) | set(cb))
        diffs = [k for k in keys if ca.get(k) != cb.get(k)]
        n_same = len(keys) - len(diffs)
        print(f"{case}: {len(keys)} leaves, {n_same} identical, {len(diffs)} differ")
        for k in diffs:
            print(f"    {k}: {ca.get(k)} -> {cb.get(k)}")
        n_diff += len(diffs)
    print(f"total leaves differing: {n_diff}")
    return n_diff


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("dump")
    p1.add_argument("path", type=Path)
    p2 = sub.add_parser("compare")
    p2.add_argument("a", type=Path)
    p2.add_argument("b", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "dump":
        dump(a.path)
        return 0
    compare(a.a, a.b)
    return 0


if __name__ == "__main__":
    sys.exit(main())
