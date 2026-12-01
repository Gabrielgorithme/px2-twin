"""STR-06: the frozen build's baseline per limb section mode, E 30 / 35 / 40 GPa.

Usage (repo root, about 10 min on Winder with 3 worker processes):
    python -m px2_twin.sims.string_opt.sections_baseline [--out docs/strings] [--workers 3]

Writes <out>/sections_metrics.json. Read-only on presets and snapshots.

Preset frozen_2026_11_29 (20 x 5 mm limbs, 4 limbs), only `section_mode` changed: scaled_25mm (the preset's),
ripped_one_edge (25 mm stadium stock ripped on one edge to 20) and rectangular (both round edges ripped off).
Each (mode, E) is solved, not scaled. Positions and holders are those of docs/strings/baseline.md section 8
(STR-09): full draw on the CAD Load kink (draw_force `points`, STR-01's "at the nut"), the latched position with
the string on the as-built nut, the rear stop on the carriage hooks (inner and outer face of the plate band,
assumed; limits judged on the outer face). The latched and rear-stop string x are read from a live
latch_contact run for each (mode, E).

Limits (North Star section 4), reported, never changed: 517 N nominal and 600 N overload at the holder,
1.0 % strain. Every value is `simulated`; E is `assumed`; the hook bearing y is `assumed`.
"""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
from px2_twin.sims.draw_force.sim import _compute_A, _compute_I
from px2_twin.sims.string_opt.metrics import with_overrides
from px2_twin.sims.string_opt.positions import (
    E_RANGE,
    HOOK_NOMINAL_N,
    HOOK_OVERLOAD_N,
    STRAIN_LIMIT_PCT,
    holders,
    latch_positions,
    solve_positions,
)

PRESET = "frozen_2026_11_29"
MODES = ("scaled_25mm", "ripped_one_edge", "rectangular")
# (holder, positions solved on it)
CASES = (
    ("cad_load_kink", ("full_draw",)),
    ("nut_asbuilt", ("latched",)),
    ("hook_inner", ("full_draw", "rear_stop", "rear_stop_hx_seat")),
    ("hook_outer", ("full_draw", "rear_stop", "rear_stop_hx_seat")),
)
KEEP = ("string_x_B", "kink_y_B", "draw_mm", "hook_N", "U_above_brace_J", "strain_bending_pct",
        "strain_with_membrane_pct", "axial_clamp_N", "Tp_N", "Ts_N", "axle_F_N", "cam_rotation_deg")


def _design(mode: str, e: float):
    return with_overrides(load_preset(PRESET), section_mode=mode, E_GPa=e)


def _run_mode(mode: str) -> dict:
    cad = load_snapshot()
    base = load_preset(PRESET)
    hd = holders(base, cad)
    ls = base.limbs_strings
    res: dict = dict(
        I_single_mm4=_compute_I(ls.limb_width_mm, ls.limb_thickness_mm, mode),
        A_single_mm2=_compute_A(ls.limb_width_mm, ls.limb_thickness_mm, mode),
        E={},
    )
    for e in E_RANGE:
        d = _design(mode, e)
        lp = latch_positions(d, cad)
        df_full = None
        xs = {"full_draw": None, "latched": lp["latched_string_x_B"], "rear_stop": lp["rear_stop_string_x_B"],
              "rear_stop_hx_seat": lp["rear_stop_hx_string_x_B"]}
        ek = f"{e:.0f}"
        res["E"][ek] = {"latch_contact_positions": lp, "holders": {}}
        for h, poss in CASES:
            ky = None if h == "cad_load_kink" else hd[h]["kink_y"]
            if df_full is None:
                df_full, checks = DRAW_SIM.run(d, cad, {})
                xs["full_draw"] = float(df_full.points[-1].string_x_B)
                res["E"][ek]["draw_force"] = dict(
                    peak_hook_N=df_full.peak_hook_N, stored_energy_J=df_full.stored_energy_J,
                    peak_strain_pct=df_full.peak_strain_pct, stroke_mm=df_full.stroke_mm,
                    cam_rotation_deg=df_full.cam_rotation_deg, EI_2limbs_Nmm2=df_full.EI_2limbs_Nmm2,
                    brace_Tp_N=df_full.brace.Tp_N, brace_Ts_N=df_full.brace.Ts_N,
                    work_energy_diff_J=df_full.work_energy_diff_J,
                    peak_strain_with_membrane_pct=max(p.strain_total_pct for p in df_full.points),
                    checks={c.id: dict(value=c.value, status=c.status, validation_level=c.validation_level)
                            for c in checks})
            _, pos = solve_positions(d, cad, {p: xs[p] for p in poss}, kink_y=ky)
            res["E"][ek]["holders"][h] = {
                p: (None if pos[p] is None else dict({k: pos[p][k] for k in KEEP}, work_check=pos[p]["work_from_brace"]))
                for p in poss}
    return res


def _limits(res: dict) -> list[dict]:
    rows = []
    for mode, r in res["modes"].items():
        for ek, er in r["E"].items():
            for h, hp in er["holders"].items():
                for pos, m in hp.items():
                    for key, lim, name in (("hook_N", HOOK_NOMINAL_N, "517 N nominal"),
                                           ("hook_N", HOOK_OVERLOAD_N, "600 N overload"),
                                           ("strain_bending_pct", STRAIN_LIMIT_PCT, "1.0 % strain (bending)"),
                                           ("strain_with_membrane_pct", STRAIN_LIMIT_PCT,
                                            "1.0 % strain (bending + membrane)")):
                        rows.append(dict(mode=mode, E_GPa=float(ek), holder=h, position=pos, quantity=key,
                                         limit_name=name, limit=lim, value=m[key], over=bool(m[key] > lim),
                                         excess=m[key] - lim))
    return rows


def tables(res: dict) -> str:
    """Markdown tables of docs/strings/baseline.md section 9 from sections_metrics.json."""
    L = []
    rows = (("Peak hook, full draw, CAD Load kink (N) = STR-01 \"at the nut\"", "cad_load_kink", "full_draw", "hook_N", 1),
            ("Stored energy above brace, full draw (J)", "cad_load_kink", "full_draw", "U_above_brace_J", 3),
            ("Peak strain, full draw, bending / + membrane (%)", "cad_load_kink", "full_draw", "strain", 4),
            ("Latched, on the nut as built: nut force (N)", "nut_asbuilt", "latched", "hook_N", 1),
            ("Latched, on the nut: energy for the shot (J)", "nut_asbuilt", "latched", "U_above_brace_J", 3),
            ("Latched, on the nut: strain bending / + membrane (%)", "nut_asbuilt", "latched", "strain", 4),
            ("Hooks passing full-draw x, inner — outer face (N)", "hooks", "full_draw", "hook_N", 1),
            ("Rear stop (latch seat), hooks inner — outer (N)", "hooks", "rear_stop", "hook_N", 1),
            ("Rear stop (latch seat), hooks inner — outer (J)", "hooks", "rear_stop", "U_above_brace_J", 3),
            ("Rear stop (latch seat), strain bending / + membrane, outer (%)", "hook_outer", "rear_stop", "strain", 4),
            ("Rear stop (hx seat), hooks inner — outer (N)", "hooks", "rear_stop_hx_seat", "hook_N", 1),
            ("Rear stop (hx seat), strain bending / + membrane, outer (%)", "hook_outer", "rear_stop_hx_seat", "strain", 4))
    modes = list(res["modes"])
    L.append("| Quantity | E | " + " | ".join(f"`{m}` (I {res['modes'][m]['I_single_mm4']:.2f})" for m in modes) + " |")
    L.append("|---|---|" + "---|" * len(modes))
    for name, h, pos, key, nd in rows:
        for ek in ("30", "35", "40"):
            cells = []
            for m in modes:
                H = res["modes"][m]["E"][ek]["holders"]
                if key == "strain":
                    v = H[h][pos]
                    cells.append(f"{v['strain_bending_pct']:.{nd}f} / {v['strain_with_membrane_pct']:.{nd}f}")
                elif h == "hooks":
                    cells.append(f"{H['hook_inner'][pos][key]:.{nd}f} — {H['hook_outer'][pos][key]:.{nd}f}")
                else:
                    cells.append(f"{H[h][pos][key]:.{nd}f}")
            L.append(f"| {name} | {ek} | " + " | ".join(cells) + " |")
    L.append("")
    L.append("| Over a force limit | mode | E | holder | position | value N | excess N |")
    L.append("|---|---|---|---|---|---|---|")
    for r in res["limit_table"]:
        if r["quantity"] == "hook_N" and r["over"]:
            L.append(f"| {r['limit_name']} | {r['mode']} | {r['E_GPa']:.0f} | {r['holder']} | {r['position']} | "
                     f"{r['value']:.1f} | +{r['excess']:.1f} |")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("docs/strings"))
    ap.add_argument("--workers", type=int, default=3)  # SUP 01:50: at most 4 on Winder
    ap.add_argument("--tables", action="store_true", help="print the markdown tables from an existing JSON, no run")
    a = ap.parse_args(argv)
    if a.tables:
        res = json.loads((a.out / "sections_metrics.json").read_text(encoding="utf-8"))
        print(tables(res))
        return res
    workers = max(1, min(4, a.workers))
    res: dict = {"preset": PRESET, "snapshot": "2026-11-29_baseline", "provenance": "simulated",
                 "E_provenance": "assumed", "section_provenance": "assumed (which rip Gabriel makes)",
                 "hook_kink_y_provenance": "assumed (plate band; bearing edge not read from the CAD, CAD-11)",
                 "limb": "20 x 5 mm, 4 limbs (2 per cam)",
                 "limits": {"hook_nominal_N": HOOK_NOMINAL_N, "hook_overload_N": HOOK_OVERLOAD_N,
                            "strain_pct": STRAIN_LIMIT_PCT},
                 "modes": {}}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for mode, r in zip(MODES, ex.map(_run_mode, MODES)):
            res["modes"][mode] = r
    res["limit_table"] = _limits(res)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "sections_metrics.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    main()
