"""BAL-02 study: the tables of docs/ballistics/shot_energy.md and its CSV.

python -m px2_twin.sims.shot_energy.study [preset] [csv_out] [--convergence]

Everything printed is simulated (draw_force + BAL-01 virtual masses + energy.py) on assumed
masses, assumed string EA, assumed kappa and the preset's assumed limb E.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from px2_twin.sims.shot_energy.energy import (
    EA_BAND_N,
    EA_NOMINAL_N,
    KAPPA_BAND,
    KAPPA_NOMINAL,
    LATCHED_X_CORE04,
    ShotPath,
    dry_fire_speed,
    launch,
)
from px2_twin.sims.shot_energy.masses import GRAIN_G, _rot, load_mass_model, virtual_mass

# Energy for the shot, J above brace, frozen preset, E 35 GPa (simulated, E assumed).
# STR-09 is in rework: the auditor's scratch figures (audit STR-09.1, SUP 2026-12-01 03:50) are inputs here.
ENERGY_CASES: list[tuple[str, float | None, str]] = [
    ("latched x -183.126, nut bend y 5.352 (draw_force here; = CORE-04 19.78 - 0.285; = STR-09 as first submitted 19.497)",
     None, "simulated here"),
    ("today's CAD nut, face y 3.4 (AUD scratch, STR-09.1) - lowest", 18.766, "AUD scratch, not audited"),
    ("nut pivot z 16.0, first geometry, latched x -182.058 (AUD scratch; draw_force here gives 18.956)", 18.956,
     "AUD scratch, reproduced here"),
]

STEEL_DENSITY = 7.7  # g/cm^3, CAD-01 "Alloy Steel"
WHATIF_DENSITY = {"aluminium (2.70)": 2.70, "titanium (4.43)": 4.43}  # assumed, database values


def _setup(preset: str, overrides: dict | None = None, design=None, cad=None, draw_out=None):
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.draw_force.sim import SIM as DRAW

    design = design or load_preset(preset)
    cad = cad or load_snapshot()
    if draw_out is None:
        draw_out, _ = DRAW.run(design, cad, {})
    mm = load_mass_model(design, cad, overrides=overrides)
    vm = virtual_mass(draw_out, mm, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
    return design, cad, draw_out, mm, ShotPath(draw_out, vm)


def steel_swap_overrides(mm, rho_new: float, label: str) -> tuple[dict, float]:
    """Overrides for the tip rest with every steel part (pin, M4 set, M3 screws) at density rho_new.

    Mass, CoM (tip frame) and Izz of the tip rest are recomputed part by part from the CAD export.
    Returns (overrides, grams removed per side). No part is redesigned: same volumes.
    """
    exp = Path(mm.cad_export)
    comps = json.loads((exp / "mass_properties.json").read_text(encoding="utf-8"))
    comps = comps.get("components", comps)
    members = json.loads((exp / "groups.json").read_text(encoding="utf-8"))["groups"]["limb_tip_left"]["members"]
    rows = [comps[n] for n in members if n in comps and comps[n].get("mass_g") is not None and comps[n].get("kind", "part") != "assembly"]

    def group(f_steel: float):
        ms = np.array([float(c["mass_g"]) * (f_steel if str(c.get("material", "")).startswith("Alloy Steel") else 1.0) for c in rows])
        cs = np.array([c["com_B_mm"][:2] for c in rows], float)
        iz = np.array([float(np.asarray(c["inertia_com_B_gmm2"], float)[2, 2]) for c in rows])
        iz = iz * ms / np.array([float(c["mass_g"]) for c in rows])
        m = ms.sum()
        com = (ms[:, None] * cs).sum(0) / m
        izz = float((iz + ms * ((cs - com) ** 2).sum(1)).sum())
        return m, com, izz

    m0, c0, _ = group(1.0)
    m1, c1, i1 = group(rho_new / STEEL_DENSITY)
    r = _rot(float(mm.v("tip_angle_cad_load")))
    d_local = r.T @ (c1 - c0)
    com_local = np.asarray(mm.v("tip_rest_com_local"), float) + d_local
    src = f"what-if: steel parts of the tip at {label} g/cm^3 (same volumes), CAD-01 parts recomputed"
    ov = {
        "tip_rest_mass": {"value": m1, "provenance": "assumed", "source": src},
        "tip_rest_com_local": {"value": [float(com_local[0]), float(com_local[1])], "provenance": "assumed", "source": src},
        "tip_rest_radius_of_gyration": {"value": math.sqrt(i1 / m1), "provenance": "assumed", "source": src},
    }
    if abs(m0 - float(mm.v("tip_rest_mass"))) > 1e-6:
        raise ValueError(f"tip rest from parts {m0} g differs from the model's {mm.v('tip_rest_mass')} g")
    return ov, m0 - m1


def tip_mass_cases(mm) -> list[tuple[str, dict, float]]:
    """(label, overrides, grams removed per side)."""
    cases: list[tuple[str, dict, float]] = [("CAD-01 as drawn (63.06 g per side)", {}, 0.0)]
    for lab, rho in WHATIF_DENSITY.items():
        ov, dm = steel_swap_overrides(mm, rho, lab)
        cases.append((f"steel hardware at the density of {lab}", ov, dm))
    tot, cam = float(mm.v("tip_assembly_total")), float(mm.v("cam_mass"))
    for f in (0.9, 0.8, 0.7):
        src = f"what-if: whole tip assembly x {f} (cam and rest scaled, CoMs and radii of gyration kept)"
        ov = {
            "cam_mass": {"value": cam * f, "provenance": "assumed", "source": src},
            "tip_assembly_total": {"value": tot * f, "provenance": "assumed", "source": src},
        }
        cases.append((f"tip mass {round((f - 1) * 100):+d} %", ov, tot * (1 - f)))
    return cases


def main(preset: str = "frozen_2026_11_29", csv_out: str | None = None, convergence: bool = False) -> dict[str, Any]:
    design, cad, out, mm, path = _setup(preset)
    s_l = path.s_at_x(LATCHED_X_CORE04)
    bolts_gr = [float(g) for g in mm.v("bolt_mass_candidates_gr")]
    bolts = [g * GRAIN_G for g in bolts_gr]
    res: dict[str, Any] = {"preset": preset, "s_release_mm": s_l}
    print(f"preset {preset}; latched x {LATCHED_X_CORE04} -> draw {s_l:.3f} mm; brace U {path.U_brace:.4f} J; "
          f"m0 (bow at the first solved point, {path.s[0]:.2f} mm) {path.m[0]:.3f} g")
    e_l = path.energy_above_brace(s_l)
    e_f = path.energy_above_brace(float(path.s[-1]))
    print(f"E above brace: latched {e_l:.4f} J, full draw {e_f:.4f} J (U latched {e_l + path.U_brace:.4f}, full {e_f + path.U_brace:.4f})")
    print(f"dry-fire nock speed (no bolt, rigid path): {dry_fire_speed(path, s_l):.1f} m/s")
    print(f"18.956 J check: draw_force at x -182.058 gives {path.energy_above_brace(path.s_at_x(-182.058)):.4f} J")

    # 1. bolt sweep at nominal, rigid bound, and the coupling band
    print(f"\n## Bolt sweep, latched start, EA {EA_NOMINAL_N/1e3:.0f} kN, kappa {KAPPA_NOMINAL}")
    print("| bolt gr | g | v m/s | fps | KE bolt J | eff | KE string exit J | KE bow kept J | s_d mm | t ms | Tp_dyn at s_d N | peak Tp_dyn on path N (at mm) | rigid bound eff | rigid v m/s |")
    print("|---" * 14 + "|")
    sweep_rows = []
    for gr, b in zip(bolts_gr, bolts):
        r = launch(path, b, s_l)
        rr = launch(path, b, s_l, None)
        sweep_rows.append((r, rr))
        print(f"| {gr:.0f} | {b:.3f} | {r['v_mps']:.1f} | {r['v_fps']:.0f} | {r['KE_bolt_J']:.2f} | {r['efficiency']:.3f} | "
              f"{r['KE_string_exit_J']:.2f} | {r['KE_bow_retained_J']:.2f} | {r['s_decouple_mm']:.1f} | {r['time_to_decouple_ms']:.2f} | "
              f"{r['Tp_dyn_at_decouple_N']:.0f} | {r['peak_Tp_dyn_on_path_N']:.0f} ({r['peak_Tp_dyn_at_mm']:.1f}) | {rr['efficiency']:.3f} | {rr['v_mps']:.1f} |")
    res["sweep"] = [r for r, _ in sweep_rows]
    print("\nKE kept by the bow at 154 gr, by term (J):", {k: round(v, 3) for k, v in sweep_rows[0][0]["KE_bow_retained_by_term_J"].items()})

    print("\n## Limiting cases")
    for lab, b in (("bolt 0 g", 0.0), ("bolt 1e-4 g", 1e-4), ("bolt 0.01 g", 0.01)):
        r = launch(path, b, s_l)
        print(f"  {lab}: nock/bolt v {r['v_mps']:.2f} m/s (dry fire {dry_fire_speed(path, s_l):.2f})")
    _, _, _, _, p_massless = _setup(preset, design=design, cad=cad, draw_out=out)
    for k in p_massless.terms:
        p_massless.terms[k] = np.zeros_like(p_massless.terms[k])
    p_massless.m = np.zeros_like(p_massless.m)
    for b in bolts[:1] + bolts[-1:]:
        r = launch(p_massless, b, s_l)
        print(f"  massless bow, {b / GRAIN_G:.0f} gr: efficiency {r['efficiency']:.6f}, v {r['v_mps']:.2f} = sqrt(2E/m) {math.sqrt(2 * e_l / (b * 1e-3)):.2f}")

    # 2. coupling band (EA x kappa enters only as their product)
    print("\n## Coupling band: efficiency at each bolt for kappa*EA (kN)")
    prods = sorted({k * e for k in (KAPPA_BAND[0], 1.0, KAPPA_BAND[1]) for e in (EA_BAND_N[0], EA_NOMINAL_N, EA_BAND_N[1])})
    print("| kappa*EA kN | " + " | ".join(f"{g:.0f} gr" for g in bolts_gr) + " |")
    print("|---" * (len(bolts) + 1) + "|")
    band = {}
    for p in prods:
        effs = [launch(path, b, s_l, p, 1.0)["efficiency"] for b in bolts]
        band[p] = effs
        print(f"| {p/1e3:.0f} | " + " | ".join(f"{e:.3f}" for e in effs) + " |")
    print("| rigid | " + " | ".join(f"{rr['efficiency']:.3f}" for _, rr in sweep_rows) + " |")
    res["band"] = band

    # 3. energy cases
    print("\n## Energy cases (bolt energy J / efficiency, nominal coupling)")
    print("| case | E J | " + " | ".join(f"{g:.0f} gr" for g in bolts_gr) + " |")
    print("|---" * (len(bolts) + 2) + "|")
    for lab, e, _src in ENERGY_CASES + [("full draw (comparison only, not the shot)", e_f, "simulated here")]:
        rs = [launch(path, b, s_l, e_shot_j=e) for b in bolts]
        print(f"| {lab} | {rs[0]['E_shot_J']:.3f} | " + " | ".join(f"{r['KE_bolt_J']:.2f} / {r['efficiency']:.3f}" for r in rs) + " |")

    # 4. tip mass
    couplings = (75e3, 150e3, EA_NOMINAL_N * KAPPA_NOMINAL)
    print("\n## Tip mass: bolt energy J (efficiency) at nominal coupling; rigid bound efficiency in brackets")
    print("| case | tip g/side | removed g/side | " + " | ".join(f"{g:.0f} gr" for g in bolts_gr) + " |")
    print("|---" * (len(bolts) + 3) + "|")
    base = None
    tip_rows = []
    for lab, ov, dm in tip_mass_cases(mm):
        _, _, _, mmc, pc = _setup(preset, overrides=ov or None, design=design, cad=cad, draw_out=out)
        per_c = {}
        for cpl in couplings:
            per_c[cpl] = [launch(pc, b, s_l, cpl, 1.0) for b in bolts]
        rs = per_c[couplings[-1]]
        rg = [launch(pc, b, s_l, None) for b in bolts]
        if base is None:
            base = per_c
        jpg = {cpl: [(r["KE_bolt_J"] - b0["KE_bolt_J"]) / dm if dm > 0 else None for r, b0 in zip(per_c[cpl], base[cpl])]
               for cpl in couplings}
        tip_rows.append({"case": lab, "removed_g_per_side": dm, "tip_total_g": float(mmc.v("tip_assembly_total")),
                         "KE": [r["KE_bolt_J"] for r in rs], "eff": [r["efficiency"] for r in rs],
                         "rigid_eff": [r["efficiency"] for r in rg], "J_per_g": jpg, "m_full_g": float(pc.m[-1]),
                         "KE_by_coupling": {c: [r["KE_bolt_J"] for r in v] for c, v in per_c.items()}})
        print(f"| {lab} | {float(mmc.v('tip_assembly_total')):.2f} | {dm:.2f} | "
              + " | ".join(f"{r['KE_bolt_J']:.2f} ({r['efficiency']:.3f}) [{q['efficiency']:.3f}]" for r, q in zip(rs, rg)) + " |")
    print("\n## Tip mass: J at the bolt per gram removed per side, by coupling kappa*EA (154 gr / 250 gr / 400 gr)")
    print("| case | " + " | ".join(f"{c/1e3:.0f} kN" for c in couplings) + " | bow m_eq full draw g |")
    print("|---" * (len(couplings) + 2) + "|")
    i250 = bolts_gr.index(250.0) if 250.0 in bolts_gr else len(bolts_gr) // 2
    for row in tip_rows[1:]:
        cells = []
        for c in couplings:
            j = row["J_per_g"][c]
            cells.append(f"{j[0]:.3f} / {j[i250]:.3f} / {j[-1]:.3f}")
        print(f"| {row['case']} | " + " | ".join(cells) + f" | {row['m_full_g']:.2f} |")
    print("  bolt energy J at 154 gr by coupling: " + "; ".join(
        f"{row['case']}: " + ", ".join(f"{row['KE_by_coupling'][c][0]:.2f}" for c in couplings) for row in tip_rows))
    res["tip"] = tip_rows

    if convergence:
        from px2_twin.sims.draw_force.sim import SIM as DRAW

        print("\n## Convergence: draw_force step / elastica steps (bolt 154 and 400 gr, nominal coupling)")
        for step, rk in ((0.5, 60), (0.25, 120), (0.125, 240)):
            d2 = design.model_copy(update={"solver": design.solver.model_copy(update={"draw_step_mm": step, "elastica_rk4_steps": rk})})
            o2, _ = DRAW.run(d2, cad, {})
            _, _, _, _, p2 = _setup(preset, design=d2, cad=cad, draw_out=o2)
            s2 = p2.s_at_x(LATCHED_X_CORE04)
            r1, r2 = launch(p2, bolts[0], s2), launch(p2, bolts[-1], s2)
            q1 = launch(p2, bolts[0], s2, None)
            print(f"  {step} / {rk}: E {p2.energy_above_brace(s2):.4f} J; 154 gr v {r1['v_mps']:.3f} eff {r1['efficiency']:.4f} s_d {r1['s_decouple_mm']:.2f} "
                  f"t {r1['time_to_decouple_ms']:.3f} ms; 400 gr v {r2['v_mps']:.3f} eff {r2['efficiency']:.4f}; rigid 154 gr v {q1['v_mps']:.3f}")

    if csv_out:
        keys = ["bolt_gr", "bolt_g", "v_mps", "v_fps", "KE_bolt_J", "efficiency", "KE_string_exit_J", "KE_bow_retained_J",
                "s_decouple_mm", "time_to_decouple_ms", "Tp_dyn_at_decouple_N"]
        with open(csv_out, "w", encoding="utf-8") as f:
            f.write(f"# BAL-02 energy balance, preset {preset}, start at latched x {LATCHED_X_CORE04} (E {e_l:.4f} J above brace), "
                    f"EA {EA_NOMINAL_N:.0f} N, kappa {KAPPA_NOMINAL}. provenance: simulated on assumed masses, EA, kappa, limb E. "
                    "rigid_* = rigid-string upper bound\n")
            f.write(",".join(keys) + ",rigid_v_mps,rigid_efficiency\n")
            for r, rr in sweep_rows:
                f.write(",".join(f"{r[k]:.4f}" for k in keys) + f",{rr['v_mps']:.4f},{rr['efficiency']:.4f}\n")
        print(f"\nwrote {csv_out}")
    return res


if __name__ == "__main__":
    import sys

    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*(args[0:1] or ["frozen_2026_11_29"]), csv_out=(args[1] if len(args) > 1 else None), convergence="--convergence" in sys.argv)
