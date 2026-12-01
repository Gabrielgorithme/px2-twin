"""Command-line interface for PX2 Digital Twin."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import uvicorn

from px2_twin.core.cad_import import diff_snapshots, load_snapshot
from px2_twin.core.engine import TwinEngine, apply_overrides, load_preset


def _parse_val(raw: str) -> Any:
    low = raw.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    try:
        if "." not in raw and "e" not in low:
            return int(raw)
        return float(raw)
    except ValueError:
        return raw


def _parse_overrides(items: list[str] | None) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for item in items or []:
        if "=" not in item:
            raise ValueError(f"Expected key=value, got: {item}")
        k, v = item.split("=", 1)
        out[k.strip()] = _parse_val(v.strip())
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="px2-twin", description="PX2 Unified Digital Twin CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list-sims", help="List discovered simulation plugins and DAG order")

    p_run = sub.add_parser("run", help="Run the full digital twin")
    p_run.add_argument("--preset", default="frozen_2026_11_29")
    p_run.add_argument("--cad", default="2026-11-29_baseline")
    p_run.add_argument("--set", action="append", dest="sets", help="Override field, e.g. plates_sliders.mu=0.15")
    p_run.add_argument("--out", help="Write full JSON TwinResult to path")
    p_run.add_argument("--json", action="store_true", help="Print JSON summary instead of table")

    p_sw = sub.add_parser("sweep", help="Sweep a parameter across values")
    p_sw.add_argument("--preset", default="frozen_2026_11_29")
    p_sw.add_argument("--cad", default="2026-11-29_baseline")
    p_sw.add_argument("--param", required=True, help="Dotted field path, e.g. plates_sliders.mu")
    p_sw.add_argument("--values", required=True, help="Comma-separated values")
    p_sw.add_argument("--set", action="append", dest="sets")

    p_cy = sub.add_parser("cycle", help="Cycle timeline contract v1 (docs/core/cycle_contract.md)")
    p_cy.add_argument("--preset", default="frozen_2026_11_29")
    p_cy.add_argument("--cad", default="2026-11-29_baseline")
    p_cy.add_argument("--set", action="append", dest="sets")
    p_cy.add_argument("--u", type=float, help="Print one sample at cycle coordinate u in [0, 1]")
    p_cy.add_argument("--n", type=int, default=241, help="Timeline samples uniform in u; 0 = every native sample")
    p_cy.add_argument("--no-shapes", action="store_true", help="Leave limb and string polylines out")
    p_cy.add_argument("--out", help="Write the timeline JSON to this path")

    p_df = sub.add_parser("diff-cad", help="Diff two CAD snapshot JSON files")
    p_df.add_argument("snap_a")
    p_df.add_argument("snap_b")

    sub.add_parser("drift", help="Drift detector: CAD as built vs a preset, exit 1 on unexplained drift (options: drift -h)")

    p_srv = sub.add_parser("serve", help="Start FastAPI server and interactive web cockpit")
    p_srv.add_argument("--host", default="127.0.0.1")
    p_srv.add_argument("--port", type=int, default=8765)

    raw = list(sys.argv[1:] if argv is None else argv)
    if raw[:1] == ["drift"]:
        from tools.drift import run as drift_run  # needs the repository root on sys.path (run from the repo root)

        return drift_run(raw[1:])

    args = ap.parse_args(argv)

    if args.cmd == "list-sims":
        eng = TwinEngine()
        order = eng.execution_order()
        print("DAG execution order:", " -> ".join(order))
        for name in order:
            s = eng.sims[name]
            deps = ", ".join(s.requires) if s.requires else "(root)"
            print(f"  - {s.name:18s} [{s.plane:2s}] v{s.version} | requires: {deps} | {s.label}")
        return 0

    if args.cmd == "run":
        eng = TwinEngine()
        design = apply_overrides(load_preset(args.preset), _parse_overrides(args.sets))
        cad = load_snapshot(args.cad)
        res = eng.run(design, cad=cad, preset_name=args.preset)
        if args.out:
            Path(args.out).write_text(res.model_dump_json(indent=2), encoding="utf-8")
        if args.json:
            print(json.dumps({"summary": res.summary, "timings_ms": res.timings_ms}, indent=2))
            return 0
        print(f"PX2 Digital Twin | preset={res.preset_name} | cad={res.cad_version}")
        print(f"Summary: {json.dumps(res.summary, indent=2)}")
        print("\nScorecard:")
        for c in res.checks:
            fix = f" ({c.fix_id})" if c.fix_id else ""
            lim = f" / {c.limit}" if c.limit is not None else ""
            unit = f" {c.unit}" if c.unit else ""
            print(f"  [{c.status:4s}] {c.sim:16s} | {c.name}{fix}: {c.value}{lim}{unit} [{c.validation_level}]")
        return 0

    if args.cmd == "sweep":
        eng = TwinEngine()
        design = apply_overrides(load_preset(args.preset), _parse_overrides(args.sets))
        cad = load_snapshot(args.cad)
        vals = [_parse_val(v.strip()) for v in args.values.split(",") if v.strip()]
        rows = eng.sweep(design, args.param, vals, cad=cad)
        print(f"Sweep {args.param} on {args.preset}:")
        for r in rows:
            s = r["summary"]
            print(
                f"  {r['value']!r:>8s} | hook={s.get('peak_hook_N', 0):.0f}N | "
                f"flank={s.get('carriage_max_flank_MPa', 0):.1f}/{s.get('beam_worst_flank_MPa', 0):.1f}MPa | "
                f"hand={s.get('max_hand_force_N', 0):.1f}N | "
                f"latch={s.get('latch_captured')}/{s.get('latch_released')} | fails={r['fail_count']}"
            )
        return 0

    if args.cmd == "cycle":
        from px2_twin.core.cycle_adapters import CycleModel

        eng = TwinEngine()
        design = apply_overrides(load_preset(args.preset), _parse_overrides(args.sets))
        cad = load_snapshot(args.cad)
        res = eng.run(design, cad=cad, preset_name=args.preset)
        cm = CycleModel.from_result(res, cad=cad, engine=eng)
        if args.u is not None:
            print(cm.sample(args.u).model_dump_json(indent=2))
            return 0
        tl = cm.timeline(n=None if args.n == 0 else args.n, include_shapes=not args.no_shapes)
        if args.out:
            Path(args.out).write_text(tl.model_dump_json(), encoding="utf-8")
        print(f"Cycle contract v{tl.contract_version} | preset={tl.preset_name} | cad={tl.cad_version} | "
              f"{len(tl.samples)} samples")
        for sg in tl.segments:
            print(f"  u {sg.u0:.3f}-{sg.u1:.3f}  {sg.phase:12s} {sg.name:14s} {sg.coord_name} "
                  f"{sg.coord_start:.3f} -> {sg.coord_end:.3f} {sg.coord_unit}  native={sg.n_native}"
                  f"{'' if sg.simulated else '  NOT SIMULATED'}")
        print("Seams (jumps where two sources meet):")
        for sm in tl.seams:
            print(f"  u {sm.u:.3f} {sm.between}: {sm.quantity} {sm.before:.3f} -> {sm.after:.3f} "
                  f"(delta {sm.delta:+.3f} {sm.unit})")
        return 0

    if args.cmd == "diff-cad":
        a = load_snapshot(args.snap_a)
        b = load_snapshot(args.snap_b)
        diffs = diff_snapshots(a, b)
        if not diffs:
            print("No differences.")
        else:
            for k, (va, vb) in diffs.items():
                print(f"  {k}: {va!r} -> {vb!r}")
        return 0

    if args.cmd == "serve":
        uvicorn.run("px2_twin.api.server:app", host=args.host, port=args.port, reload=False)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
