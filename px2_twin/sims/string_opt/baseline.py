"""STR-01 baseline: metrics of today's target build, E sweep, convergence, cross-checks.

Usage (from the repo root):
    python -m px2_twin.sims.string_opt.baseline [--handoff <OneDrive PX2>/Handoff_2026-11-29] [--out docs/strings]

Writes <out>/baseline_metrics.json and <out>/baseline_curve_E35.csv. Read-only on presets and snapshots.
"""

from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path

import numpy as np

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.string_opt.metrics import run_metrics, with_overrides, with_solver

E_RANGE = (30.0, 35.0, 40.0)  # GPa, assumed (HANDOFF 3.1; fix #33 hang test pending)


def _handoff_compare(out, handoff: Path) -> dict | None:
    f = handoff / "data" / "draw_curve_TARGET_20mm_E35_primary+20.json"
    if not f.exists():
        return None
    ref = json.loads(f.read_text(encoding="utf-8"))
    sx = np.array([p.string_x_B for p in out.points])
    order = np.argsort(sx)
    sx = sx[order]
    cols = {
        "hook": np.array([p.hook_N for p in out.points])[order],
        "Tp": np.array([p.Tp_N for p in out.points])[order],
        "Ts": np.array([p.Ts_N for p in out.points])[order],
        "strain": np.array([p.strain_pct for p in out.points])[order],
    }
    err = {k: 0.0 for k in cols}
    n = 0
    for r in ref["rows"]:
        x = r["string_x"]
        if x < sx[0] - 1e-6 or x > sx[-1] + 1e-6:
            continue
        n += 1
        for k, v in cols.items():
            err[k] = max(err[k], abs(float(np.interp(x, sx, v)) - r[k]))
    u_ref = ref["rows"][0]["U"] - ref["brace"]["U"]
    return dict(
        file=f.name,
        rows_compared=n,
        max_abs_err=err,
        brace_x_ref=ref["brace"]["x"],
        brace_Tp_ref=ref["brace"]["Tp"],
        stored_energy_ref_J=u_ref,
        peak_hook_ref_N=ref["rows"][0]["hook"],
    )


def main(argv: list[str] | None = None) -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--handoff", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=Path("docs/strings"))
    a = ap.parse_args(argv)

    cad = load_snapshot()
    base = load_preset("frozen_2026_11_29")
    res: dict = {"preset": "frozen_2026_11_29", "snapshot": "2026-11-29_baseline", "provenance": "simulated",
                 "E_provenance": "assumed"}

    # 1. E sweep (positions/strains E-free, forces scale with E*I)
    res["E_sweep"] = {}
    out35 = None
    for e in E_RANGE:
        t0 = time.perf_counter()
        out, m = run_metrics(with_overrides(base, E_GPa=e), cad)
        # STR-06 (audit STR-01.1 O8): the run time goes to stdout, not to the committed JSON, so a rerun is
        # byte-identical
        res["E_sweep"][f"{e:.0f}"] = m.model_dump()
        print(f"E {e:.0f}: {time.perf_counter() - t0:.1f} s", flush=True)
        if e == 35.0:
            out35 = out

    # 2. Convergence: halve each solver step twice
    conv = {}
    variants = {
        "nominal": {},
        "draw_step_0.25": {"draw_step_mm": 0.25},
        "draw_step_0.125": {"draw_step_mm": 0.125},
        "rk4_120": {"elastica_rk4_steps": 120},
        "rk4_240": {"elastica_rk4_steps": 240},
        "cam_poly_0.0125": {"cam_polyline_step_mm": 0.0125},
        "cam_poly_0.00625": {"cam_polyline_step_mm": 0.00625},
    }
    keys = ("peak_hook_N", "stored_energy_J", "work_hook_J", "work_energy_diff_J", "peak_strain_pct",
            "stroke_mm", "fill_factor", "cam_rotation_deg", "brace_x_B", "brace_Tp_N", "brace_Ts_N",
            "full_Ts_N", "n_points", "first_draw_mm")
    for name, sv in variants.items():
        _, m = run_metrics(with_solver(base, **sv), cad)
        d = m.model_dump()
        conv[name] = {k: d[k] for k in keys}
    res["convergence"] = conv

    # 3. Reference case: CAD Load strings, 25 mm limbs, E 40 (handoff 3.1: 1054 N, 44.4 J, 1.19 %)
    _, mb = run_metrics(load_preset("cad_baseline"), cad)
    res["cad_baseline_load_strings_E40_25mm"] = mb.model_dump()

    # 4. Cross-check vs the handoff solver's target curve (same physics, separate code)
    if a.handoff is not None:
        res["handoff_compare"] = _handoff_compare(out35, a.handoff)

    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "baseline_metrics.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    with open(a.out / "baseline_curve_E35.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["draw_mm", "string_x_B", "hook_N", "Tp_N", "Ts_N", "Fx_N", "Fy_N", "axle_x_B", "axle_y_B",
                    "phi_deg", "strain_pct", "U_J", "tip_deg"])
        b = out35.brace
        w.writerow([0.0, round(b.x_B, 3), 0.0, round(b.Tp_N, 3), round(b.Ts_N, 3), round(b.Fx_N, 3),
                    round(b.Fy_N, 3), round(b.axle_xy[0], 3), round(b.axle_xy[1], 3), round(b.phi_deg, 3),
                    round(b.strain_pct, 5), round(b.U_J, 5), round(b.tip_deg, 3)])
        for p in out35.points:
            w.writerow([round(p.draw_mm, 3), round(p.string_x_B, 3), round(p.hook_N, 3), round(p.Tp_N, 3),
                        round(p.Ts_N, 3), round(p.Fx_N, 3), round(p.Fy_N, 3), round(p.axle_xy[0], 3),
                        round(p.axle_xy[1], 3), round(p.phi_deg, 3), round(p.strain_pct, 5), round(p.U_J, 5),
                        round(p.tip_deg, 3)])
    return res


if __name__ == "__main__":
    r = main()
    m = r["E_sweep"]["35"]
    print(f"E35: peak {m['peak_hook_N']:.1f} N, dU {m['stored_energy_J']:.3f} J, strain {m['peak_strain_pct']:.4f} %, "
          f"stroke {m['stroke_mm']:.2f} mm, fill {m['fill_factor']:.4f}")
