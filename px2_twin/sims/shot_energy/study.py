"""BAL-02 study: the tables of docs/ballistics/shot_energy.md and its CSV.

python -m px2_twin.sims.shot_energy.study [preset] [csv_out] [--convergence]

Everything printed is simulated (draw_force + BAL-01 virtual masses + energy.py + elastic.py) on
assumed masses, assumed string EA and damping, and the preset's assumed limb E.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from px2_twin.sims.shot_energy.elastic import ElasticFields, bow_response, reference_2dof
from px2_twin.sims.shot_energy.energy import (
    CLOSURE_KEPT_MAX,
    CLOSURE_ZETA_MIN,
    EA_BAND_N,
    EA_NOMINAL_N,
    LATCHED_X_CORE04,
    ZETA_BAND,
    ZETA_NOMINAL,
    ClosureDomainError,
    ShotPath,
    dry_fire_rigid_bound,
    dry_fire_speed,
    launch,
)
from px2_twin.sims.shot_energy.sim import ENERGY_RANGE_E35
from px2_twin.sims.shot_energy.masses import GRAIN_G, _rot, load_mass_model, virtual_mass

# Energy for the shot, J above brace, frozen preset, E 35 GPa (simulated, E assumed). SUP 2026-12-01 06:55: STR-09 is
# merged (docs/strings/baseline.md section 8); the string (STR-11) and the nut pivot (TRIG-14) are open, so the shot is
# shown over the range 18.7 to 19.6 J and no single figure is called as-built. The range is in sim.ENERGY_RANGE_E35.
ENERGY_CASES: list[tuple[str, float | None, str]] = [(f"{lab} [range]", e, src) for lab, e, src in ENERGY_RANGE_E35] + [
    ("draw_force path: latched x -183.126 on the 2026-11-29 CAD Load kink y 5.352 (comparison only; the path of "
     "the detailed tables below)", None, "simulated here"),
    ("nut pivot z 16.0, latched x -182.058, CAD Load kink (comparison only; TRIG-14)", 18.956, "simulated here"),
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


EA_TABLE_N = (75e3, EA_BAND_N[0], EA_NOMINAL_N, EA_BAND_N[1], 1200e3)  # the assumed band 150-600 kN and a factor 2 outside it
STRING_DENSITIES = (4.0, 5.0, 6.9)  # g/m, BAL-01 band
LIMB_E_GPA = (30.0, 35.0, 40.0)  # audit standard: sensitivity to the assumed E


def _cell(r: dict) -> str:
    """Efficiency, starred when the row is outside the closure's domain (reference solution)."""
    return f"{r['efficiency']:.3f}" + ("" if r["method"] in ("closure", "rigid") else "*")


def _string_overrides(mu: float) -> dict:
    src = {"provenance": "assumed", "source": f"sensitivity: string linear density {mu} g/m (BAL-01 band 4.0-6.9)"}
    return {k: {"value": mu, **src} for k in ("string_primary_linear_density", "string_secondary_linear_density")}


def main(preset: str = "frozen_2026_11_29", csv_out: str | None = None, convergence: bool = False,
         latched_x_B: float = LATCHED_X_CORE04) -> dict[str, Any]:
    design, cad, out, mm, path = _setup(preset)
    fld = ElasticFields(path)
    s_l = path.s_at_x(latched_x_B)
    bolts_gr = [float(g) for g in mm.v("bolt_mass_candidates_gr")]
    bolts = [g * GRAIN_G for g in bolts_gr]
    i3 = [0, bolts_gr.index(250.0) if 250.0 in bolts_gr else len(bolts) // 2, len(bolts) - 1]
    res: dict[str, Any] = {"preset": preset, "s_release_mm": s_l}
    print(f"preset {preset}; latched x {latched_x_B} -> draw {s_l:.3f} mm; brace U {path.U_brace:.4f} J; "
          f"m0 (bow at the first solved point, {path.s[0]:.2f} mm) {path.m[0]:.3f} g")
    e_l = path.energy_above_brace(s_l)
    e_f = path.energy_above_brace(float(path.s[-1]))
    print(f"E above brace: latched {e_l:.4f} J, full draw {e_f:.4f} J (U latched {e_l + path.U_brace:.4f}, full {e_f + path.U_brace:.4f})")
    print(f"dry fire (no bolt), elastic string EA {EA_NOMINAL_N/1e3:.0f} kN, zeta {ZETA_NOMINAL}: nock crosses brace at "
          f"{dry_fire_speed(path, s_l, fields=fld):.1f} m/s; rigid-string bound sqrt(2E/m0) {dry_fire_rigid_bound(path, s_l):.1f} m/s (not a result)")
    print(f"18.956 J check: draw_force at x -182.058 gives {path.energy_above_brace(path.s_at_x(-182.058)):.4f} J")
    k_half = EA_NOMINAL_N / float(fld.leff[0])
    print(f"string spring per half at EA {EA_NOMINAL_N/1e3:.0f} kN: {k_half:.0f} N/mm (length {fld.leff[0]:.1f} mm); bow mass on the string "
          f"mu {fld.mu[0]:.1f} g at brace, {fld.mu[-1]:.1f} g at full draw; bow-on-string period at brace "
          f"{2 * math.pi / math.sqrt(2 * k_half * 1e3 / (fld.mu[0] * 1e-3)) * 1e3:.2f} ms")

    # 1. bolt sweep at nominal, with the rigid bound
    print(f"\n## Bolt sweep, latched start, EA {EA_NOMINAL_N/1e3:.0f} kN, zeta {ZETA_NOMINAL}")
    print("| bolt gr | g | v m/s | fps | KE bolt J | eff | KE string exit J | KE bow J | string stretch J | string damping J | "
          "peak Tp N per half (at mm) | time to brace ms | rigid bound eff | rigid v m/s | method (kept fraction) |")
    print("|---" * 15 + "|")
    sweep_rows = []
    for gr, b in zip(bolts_gr, bolts):
        r = launch(path, b, s_l, fields=fld)
        rr = launch(path, b, s_l, None)
        sweep_rows.append((r, rr))
        print(f"| {gr:.0f} | {b:.3f} | {r['v_mps']:.1f} | {r['v_fps']:.0f} | {r['KE_bolt_J']:.2f} | {r['efficiency']:.3f} | "
              f"{r['KE_string_exit_J']:.2f} | {r['KE_bow_retained_J']:.2f} | {r['E_string_stretch_J']:.2f} | {r['E_string_damping_J']:.2f} | "
              f"{r['T_peak_N']:.0f} ({r['T_peak_at_mm']:.1f}) | {r['time_to_brace_ms']:.2f} | {rr['efficiency']:.3f} | {rr['v_mps']:.1f} | "
              f"{r['method']} ({r['closure_kept_fraction']:.3f}) |")
    res["sweep"] = [r for r, _ in sweep_rows]
    print("  dynamic tension the rigid path asks of the string (N per half, at mm): "
          + "; ".join(f"{g:.0f} gr {r['T_rigid_peak_N']:.0f}" for g, (r, _) in zip(bolts_gr, sweep_rows))
          + f"; static at the latch {float(np.interp(s_l, path.s, path.Tp)):.0f}")

    print("\n## Limiting cases")
    print(f"  zero bolt mass, elastic string (EA {EA_NOMINAL_N/1e3:.0f} kN, zeta {ZETA_NOMINAL}); closure domain: kept fraction <= "
          f"{CLOSURE_KEPT_MAX}, zeta >= {CLOSURE_ZETA_MIN}")
    print("| bolt g | method | v m/s | efficiency | closure kept fraction | residual mJ |")
    print("|---" * 6 + "|")
    for b in (0.0, 1e-6, 1e-4, 1e-2, 0.1, 0.5, 1.0, 2.0, 5.0, 8.0, 8.5, 10.0):
        r = launch(path, b, s_l, fields=fld)
        kf = r["closure_kept_fraction"]
        print(f"| {b:g} | {r['method']} | {r['v_mps']:.2f} | {r['efficiency']:.4f} | {'-' if kf is None else f'{kf:.3f}'} | "
              f"{r['balance_residual_J'] * 1e3:+.1f} |")
    print(f"  rigid path (bound, not a result): bolt 0 g {launch(path, 0.0, s_l, None)['v_mps']:.2f} m/s, "
          f"1e-4 g {launch(path, 1e-4, s_l, None)['v_mps']:.2f} m/s")
    _, _, _, _, p_massless = _setup(preset, design=design, cad=cad, draw_out=out)
    for k in p_massless.terms:
        p_massless.terms[k] = np.zeros_like(p_massless.terms[k])
    p_massless.m = np.zeros_like(p_massless.m)
    for b in bolts[:1] + bolts[-1:]:
        r = launch(p_massless, b, s_l)
        print(f"  massless bow, elastic string, {b / GRAIN_G:.0f} gr: efficiency {r['efficiency']:.6f}, v {r['v_mps']:.2f} = sqrt(2E/m) {math.sqrt(2 * e_l / (b * 1e-3)):.2f}")
    for ea in (3e6, 3e7, 3e8):
        r = launch(path, bolts[0], s_l, ea, fields=fld)
        print(f"  stiff string EA {ea/1e3:.0f} kN, 154 gr: efficiency {r['efficiency']:.4f} (rigid bound {sweep_rows[0][1]['efficiency']:.4f})")

    # 2. string stiffness and damping bands
    print(f"\n## String stiffness: efficiency at each bolt, zeta {ZETA_NOMINAL}")
    print("| EA kN | " + " | ".join(f"{g:.0f} gr" for g in bolts_gr) + " |")
    print("|---" * (len(bolts) + 1) + "|")
    band = {}
    for ea in EA_TABLE_N:
        rs = [launch(path, b, s_l, ea, fields=fld) for b in bolts]
        effs = [r["efficiency"] for r in rs]
        band[ea] = effs
        print(f"| {ea/1e3:.0f} | " + " | ".join(_cell(r) for r in rs) + " |")
    print("| rigid (bound) | " + " | ".join(f"{rr['efficiency']:.3f}" for _, rr in sweep_rows) + " |")
    res["band"] = band
    # steps in bolt energy between the three bolts and 300 gr, one method on both sides of each step (audit BAL-02.3
    # finding 2, the rule of the J/g table): where the two bolts fall on different methods, both are the reference
    step_gr = [g for g in (154.0, 250.0, 300.0, 400.0) if g in bolts_gr]
    print("\n## Steps in bolt energy J, one method per step (result; reference solution in brackets; "
          "'ref' = the two bolts fell on different methods, both taken from the reference)")
    print("| EA kN | " + " | ".join(f"{a:.0f} -> {b:.0f} gr" for a, b in zip(step_gr, step_gr[1:])) + " |")
    print("|---" * len(step_gr) + "|")
    steps = {}
    for ea in (EA_BAND_N[0], EA_NOMINAL_N, EA_BAND_N[1]):
        ra = [launch(path, g * GRAIN_G, s_l, ea, fields=fld) for g in step_gr]
        rq = [launch(path, g * GRAIN_G, s_l, ea, fields=fld, use="reference") for g in step_gr]
        cells, st = [], []
        for i in range(len(step_gr) - 1):
            dq = rq[i + 1]["KE_bolt_J"] - rq[i]["KE_bolt_J"]
            if ra[i]["method"] == ra[i + 1]["method"]:
                d, tag = ra[i + 1]["KE_bolt_J"] - ra[i]["KE_bolt_J"], ra[i]["method"]
            else:
                d, tag = dq, "ref"
            st.append((d, dq, tag))
            cells.append(f"{d:+.2f} [{dq:+.2f}]" + (" ref" if tag == "ref" else ("*" if tag != "closure" else "")))
        steps[ea] = st
        print(f"| {ea/1e3:.0f} | " + " | ".join(cells) + " |")
    res["steps"] = steps
    print(f"\n## String damping: efficiency at each bolt, EA {EA_NOMINAL_N/1e3:.0f} kN")
    print("| zeta | " + " | ".join(f"{g:.0f} gr" for g in bolts_gr) + " |")
    print("|---" * (len(bolts) + 1) + "|")
    for z in (ZETA_BAND[0], 0.02, ZETA_NOMINAL, 0.1, ZETA_BAND[1]):
        print(f"| {z} | " + " | ".join(_cell(launch(path, b, s_l, EA_NOMINAL_N, z, fields=fld)) for b in bolts) + " |")
    print("  * = outside the closure's domain: the reference solution's value")

    # 3. the closure against the direct solution of the same elastic system
    print("\n## Closure against the two-degree-of-freedom reference (efficiency: closure / reference / difference in points; "
          "'out' = closure outside its domain, kept fraction in brackets, the reference is the result there)")
    print("| EA kN | zeta | " + " | ".join(f"{bolts_gr[i]:.0f} gr" for i in i3) + " | reference energy drift mJ (max) |")
    print("|---" * (len(i3) + 3) + "|")
    ref_rows = []
    cases = [(ea, ZETA_NOMINAL) for ea in EA_TABLE_N] + [(5000e3, ZETA_NOMINAL), (EA_NOMINAL_N, 0.2), (EA_NOMINAL_N, 0.0),
                                                         (EA_BAND_N[0], 0.02), (EA_NOMINAL_N, 0.02)]
    for ea, z in cases:
        cells, drift = [], 0.0
        for i in i3:
            q = reference_2dof(fld, bolts[i], s_l, ea, z)
            drift = max(drift, abs(q["energy_drift_J"]))
            try:
                r = launch(path, bolts[i], s_l, ea, z, fields=fld, use="closure")
                cells.append(f"{r['efficiency']:.3f} / {q['efficiency']:.3f} / {(r['efficiency'] - q['efficiency']) * 100:+.1f}")
            except ClosureDomainError:
                rb = bow_response(fld, bolts[i], s_l, ea, z)
                kf = (rb["KE_bow_J"] + rb["E_stretch_J"] + rb["D_damp_J"]) / q["E_shot_J"]
                r = launch(path, bolts[i], s_l, ea, z, fields=fld)  # the reference row, kept for ref_rows
                cells.append(f"out ({kf:.2f}) / {q['efficiency']:.3f}")
            ref_rows.append({"ea_N": ea, "zeta": z, "bolt_gr": bolts_gr[i], "closure": r, "reference": q})
        print(f"| {ea/1e3:.0f} | {z} | " + " | ".join(cells) + f" | {drift * 1e3:.1f} |")
    res["reference"] = ref_rows
    print("  reference at nominal (EA 300 kN, zeta 0.05), what the bow holds when the bolt leaves:")
    for row in ref_rows:
        if row["ea_N"] == EA_NOMINAL_N and row["zeta"] == ZETA_NOMINAL:
            q, r = row["reference"], row["closure"]
            print(f"    {row['bolt_gr']:.0f} gr: reference v {q['v_bolt_mps']:.2f} m/s, KE bow {q['KE_bow_J']:.2f} J, stretch + limb energy above brace "
                  f"{q['E_pot_above_brace_J']:.2f} J, damping {q['D_damp_J']:.2f} J, peak Tp before exit {q['T_peak_before_exit_N']:.0f} N, "
                  f"peak to the end of the run {q['T_peak_N']:.0f} N; closure v {r['v_mps']:.2f} m/s, peak Tp {r['T_peak_N']:.0f} N")
    q0 = reference_2dof(fld, 0.0, s_l, EA_NOMINAL_N, ZETA_NOMINAL)
    print(f"  reference dry fire (no bolt), EA 300 kN: nock crosses brace at {q0['v_bolt_mps']:.0f} m/s after {q0['t_exit_ms']:.2f} ms; "
          f"peak Tp {q0['T_peak_N']:.0f} N per half; all {q0['E_shot_J']:.1f} J stay in the bow and strings")
    print("\n## Domain of the closure: closure against reference along the bolt mass (EA kN / zeta; cells kept fraction: closure / reference eff)")
    scan_g = (2.0, 5.0, 7.0, 8.0, 8.5, 10.0, 13.0, 16.2, 25.9)
    print("| EA kN | zeta | " + " | ".join(f"{g:g} g" for g in scan_g) + " |")
    print("|---" * (len(scan_g) + 2) + "|")
    for ea, z in ((EA_BAND_N[0], ZETA_NOMINAL), (EA_NOMINAL_N, ZETA_NOMINAL), (EA_NOMINAL_N, 0.2), (EA_NOMINAL_N, 0.0), (EA_BAND_N[1], ZETA_NOMINAL)):
        cells = []
        for g in scan_g:
            rb = bow_response(fld, g, s_l, ea, z)
            q = reference_2dof(fld, g, s_l, ea, z)
            kf = (rb["KE_bow_J"] + rb["E_stretch_J"] + rb["D_damp_J"]) / e_l
            ec = max(e_l * (1 - kf), 0.0) * g / (g + path.m[0]) / e_l
            mark = "" if (kf <= CLOSURE_KEPT_MAX and z >= CLOSURE_ZETA_MIN) else "*"
            cells.append(f"{kf:.2f}: {ec:.3f}{mark} / {q['efficiency']:.3f}")
        print(f"| {ea/1e3:.0f} | {z} | " + " | ".join(cells) + " |")
    print("  * = outside the domain (the reference is the result); step at the edge: closure below reference by the last in-domain difference")
    if convergence:
        print("  reference time step, 154 gr, EA 300 kN, zeta 0.05:")
        for dtq in (2.0, 1.0, 0.5):
            q = reference_2dof(fld, bolts[0], s_l, EA_NOMINAL_N, ZETA_NOMINAL, dtq)
            print(f"    dt {dtq} us: v {q['v_bolt_mps']:.3f} m/s, eff {q['efficiency']:.4f}, drift {q['energy_drift_J'] * 1e3:+.1f} mJ")

    # 4. energy cases
    print("\n## Energy cases (bolt energy J / efficiency, nominal string)")
    print("| case | E J | " + " | ".join(f"{g:.0f} gr" for g in bolts_gr) + " |")
    print("|---" * (len(bolts) + 2) + "|")
    for lab, e, _src in ENERGY_CASES + [("full draw on the CAD Load kink (comparison only, not the shot)", e_f, "simulated here")]:
        rs = [launch(path, b, s_l, e_shot_j=e, fields=fld) for b in bolts]
        print(f"| {lab} | {rs[0]['E_shot_J']:.3f} | " + " | ".join(f"{r['KE_bolt_J']:.2f} / {_cell(r)}" for r in rs) + " |")
    print("  speeds m/s at 154 / 250 / 400 gr: " + "; ".join(
        f"{e if e is not None else e_l:.3f} J " + " / ".join(f"{launch(path, g * GRAIN_G, s_l, e_shot_j=e, fields=fld)['v_mps']:.1f}" for g in (154.0, 250.0, 400.0))
        for _l, e, _s in ENERGY_CASES[:3]))

    # 5. tip mass
    eas = (EA_BAND_N[0], EA_NOMINAL_N, EA_BAND_N[1])
    print("\n## Tip mass: bolt energy J (efficiency) at the nominal string; rigid bound efficiency in brackets")
    print("| case | tip g/side | removed g/side | " + " | ".join(f"{g:.0f} gr" for g in bolts_gr) + " |")
    print("|---" * (len(bolts) + 3) + "|")
    base = None
    tip_rows = []
    for lab, ov, dm in tip_mass_cases(mm):
        _, _, _, mmc, pc = _setup(preset, overrides=ov or None, design=design, cad=cad, draw_out=out)
        fc = ElasticFields(pc)
        per_c = {ea: [launch(pc, b, s_l, ea, fields=fc) for b in bolts] for ea in eas}
        if base is not None:  # a J/g difference must come from one method: where either side is outside, both are the reference
            for ea in eas:
                for j, b in enumerate(bolts):
                    if per_c[ea][j]["method"] != base[ea][j]["method"]:
                        per_c[ea][j] = launch(pc, b, s_l, ea, fields=fc, use="reference")
                        base[ea][j] = launch(path, b, s_l, ea, fields=fld, use="reference")
        rs = per_c[EA_NOMINAL_N]
        rg = [launch(pc, b, s_l, None) for b in bolts]
        if base is None:
            base = per_c
        jpg = {ea: [(r["KE_bolt_J"] - b0["KE_bolt_J"]) / dm if dm > 0 else None for r, b0 in zip(per_c[ea], base[ea])] for ea in eas}
        tip_rows.append({"case": lab, "removed_g_per_side": dm, "tip_total_g": float(mmc.v("tip_assembly_total")),
                         "KE": [r["KE_bolt_J"] for r in rs], "eff": [r["efficiency"] for r in rs],
                         "rigid_eff": [r["efficiency"] for r in rg], "J_per_g": jpg, "m_full_g": float(pc.m[-1]),
                         "KE_by_ea": {c: [r["KE_bolt_J"] for r in v] for c, v in per_c.items()}})
        print(f"| {lab} | {float(mmc.v('tip_assembly_total')):.2f} | {dm:.2f} | "
              + " | ".join(f"{r['KE_bolt_J']:.2f} ({r['efficiency']:.3f}{'*' if r['method'] != 'closure' else ''}) [{q['efficiency']:.3f}]"
                           for r, q in zip(rs, rg)) + " |")
    print("\n## Tip mass: J at the bolt per gram removed per side, by string EA (154 gr / 250 gr / 400 gr)")
    print("| case | " + " | ".join(f"{c/1e3:.0f} kN" for c in eas) + " | bow m_eq full draw g |")
    print("|---" * (len(eas) + 2) + "|")
    for row in tip_rows[1:]:
        cells = []
        for c in eas:
            j = row["J_per_g"][c]
            cells.append(" / ".join(f"{j[i]:.3f}" for i in i3))
        print(f"| {row['case']} | " + " | ".join(cells) + f" | {row['m_full_g']:.2f} |")
    # the same derivative from the reference solution, for the -20 % case
    lab, ov, dm = tip_mass_cases(mm)[4]
    _, _, _, _, pc = _setup(preset, overrides=ov, design=design, cad=cad, draw_out=out)
    fc = ElasticFields(pc)
    cells = []
    for i in i3:
        qa = reference_2dof(fld, bolts[i], s_l, EA_NOMINAL_N, ZETA_NOMINAL)
        qb = reference_2dof(fc, bolts[i], s_l, EA_NOMINAL_N, ZETA_NOMINAL)
        cells.append(f"{(qb['KE_bolt_J'] - qa['KE_bolt_J']) / dm:.3f}")
    print(f"  reference solution, {lab}, EA 300 kN: " + " / ".join(cells) + " J per gram per side")
    res["tip"] = tip_rows

    # 6. sensitivity to the assumed limb E and string linear density (audit BAL-02.1 finding 4)
    from px2_twin.sims.draw_force.sim import SIM as DRAW

    print("\n## Sensitivity: limb E (GPa, assumed; latched x kept): E_shot J, then bolt energy J / efficiency")
    print("| E GPa | E_shot J | " + " | ".join(f"{bolts_gr[i]:.0f} gr" for i in i3) + " |")
    print("|---" * (len(i3) + 2) + "|")
    for e_gpa in LIMB_E_GPA:
        if abs(e_gpa - design.limbs_strings.E_GPa) < 1e-9:
            pe, fe = path, fld
        else:
            d2 = design.model_copy(update={"limbs_strings": design.limbs_strings.model_copy(update={"E_GPa": e_gpa})})
            o2, _ = DRAW.run(d2, cad, {})
            _, _, _, _, pe = _setup(preset, design=d2, cad=cad, draw_out=o2)
            fe = ElasticFields(pe)
        se = pe.s_at_x(latched_x_B)
        rs = [launch(pe, bolts[i], se, fields=fe) for i in i3]
        print(f"| {e_gpa:.0f} | {pe.energy_above_brace(se):.3f} | " + " | ".join(f"{r['KE_bolt_J']:.2f} / {r['efficiency']:.3f}" for r in rs) + " |")
    print("\n## Sensitivity: string linear density (g/m, assumed, primary and cable): m0 g, bolt energy J / efficiency, [rigid bound]")
    print("| g/m | m0 g | " + " | ".join(f"{bolts_gr[i]:.0f} gr" for i in i3) + " |")
    print("|---" * (len(i3) + 2) + "|")
    dens = []
    for mu in STRING_DENSITIES:
        _, _, _, _, pm = _setup(preset, overrides=_string_overrides(mu), design=design, cad=cad, draw_out=out)
        fm = ElasticFields(pm)
        rs = [launch(pm, bolts[i], s_l, fields=fm) for i in i3]
        rg = [launch(pm, bolts[i], s_l, None) for i in i3]
        dens.append((mu, [r["KE_bolt_J"] for r in rs]))
        print(f"| {mu} | {pm.m[0]:.3f} | " + " | ".join(f"{r['KE_bolt_J']:.2f} / {r['efficiency']:.3f} [{g['efficiency']:.3f}]" for r, g in zip(rs, rg)) + " |")
    res["string_density"] = dens

    if convergence:
        print("\n## Convergence: draw_force step / elastica steps / closure time step (bolt 154 and 400 gr, nominal string)")
        for step, rk, dtu in ((0.5, 60, 2.0), (0.25, 120, 1.0), (0.125, 240, 0.5)):
            d2 = design.model_copy(update={"solver": design.solver.model_copy(update={"draw_step_mm": step, "elastica_rk4_steps": rk})})
            o2, _ = DRAW.run(d2, cad, {})
            _, _, _, _, p2 = _setup(preset, design=d2, cad=cad, draw_out=o2)
            s2 = p2.s_at_x(latched_x_B)
            f2 = ElasticFields(p2)
            r1, r2 = launch(p2, bolts[0], s2, fields=f2, dt_us=dtu), launch(p2, bolts[-1], s2, fields=f2, dt_us=dtu)
            q1 = launch(p2, bolts[0], s2, None)
            print(f"  {step} / {rk} / {dtu} us: E {p2.energy_above_brace(s2):.4f} J; 154 gr v {r1['v_mps']:.3f} eff {r1['efficiency']:.4f} "
                  f"peak Tp {r1['T_peak_N']:.0f} t {r1['time_to_brace_ms']:.3f} ms; 400 gr v {r2['v_mps']:.3f} eff {r2['efficiency']:.4f}; rigid 154 gr v {q1['v_mps']:.3f}")
        print("  closure time step alone (draw step 0.5 mm), 154 gr:")
        for dtu in (4.0, 2.0, 1.0, 0.5):
            r = launch(path, bolts[0], s_l, fields=fld, dt_us=dtu)
            print(f"    dt {dtu} us: v {r['v_mps']:.4f} m/s, eff {r['efficiency']:.5f}")

    if csv_out:
        keys = ["bolt_gr", "bolt_g", "v_mps", "v_fps", "KE_bolt_J", "efficiency", "KE_string_exit_J", "KE_bow_retained_J",
                "E_string_stretch_J", "E_string_damping_J", "T_peak_N", "time_to_brace_ms", "closure_kept_fraction"]
        with open(csv_out, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# BAL-02 energy balance, preset {preset}, start at latched x {latched_x_B} (E {e_l:.4f} J above brace), "
                    f"EA {EA_NOMINAL_N:.0f} N, zeta {ZETA_NOMINAL}. provenance: simulated on assumed masses, EA, string damping, limb E. "
                    "rigid_* = rigid-string upper bound, not a result\n")
            f.write(",".join(keys) + ",method,rigid_v_mps,rigid_efficiency\n")
            for r, rr in sweep_rows:
                f.write(",".join(f"{r[k]:.4f}" for k in keys) + f",{r['method']},{rr['v_mps']:.4f},{rr['efficiency']:.4f}\n")
        print(f"\nwrote {csv_out}")
    return res


if __name__ == "__main__":
    import sys

    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*(args[0:1] or ["frozen_2026_11_29"]), csv_out=(args[1] if len(args) > 1 else None), convergence="--convergence" in sys.argv)
