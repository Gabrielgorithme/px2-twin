"""STR-08: print the report tables of docs/strings/clamp_edge.md from the study JSON (verbatim source of section 3).

    python -m px2_twin.sims.string_opt.clamp_edge_tables docs/strings/clamp_edge_results.json
"""

from __future__ import annotations

import json
import sys

# frozen build, rigid clamp, E 35 (STR-10 docs/strings/root_model.md, simulated)
RIGID = dict(N=517.012, U=19.762, eps=1.0004)
GEO_CASES = ["asis", "asis_tangent", "blendR3", "R40", "R40_blendR2", "R60_apex13.34", "R40_tangent"]


def _f(x, fmt=".1f"):
    return "–" if x is None or x != x else format(x, fmt)


def print_tables(path: str) -> None:
    d = json.load(open(path, encoding="utf-8"))
    R = d["results"]
    asis = R.get("asis_E35")
    P = print

    P("### Table 1. Draw curve per retainer variant (root + tip, E 35 simulated; E 30 / 40 = E 35 x E/35, exact without the cushion)")
    P("")
    P("| Case | Peak at nut, N (E 30 / 35 / 40) | vs rigid | vs as drawn | Stored, J | Fill | Peak strain bending / +membrane, % | Rear stop N (E 35), strain % | W − ΔU, mJ | Valid |")
    P("|---|---|---|---|---|---|---|---|---|---|")
    for g in GEO_CASES:
        r = R.get(f"{g}_E35")
        if not r:
            continue
        n = r["peak_hook_N"]
        P(f"| {g}: {r['label']} | {n * 30 / 35:.1f} / **{n:.1f}** / {n * 40 / 35:.1f} | {n - RIGID['N']:+.1f} | "
          f"{n - asis['peak_hook_N']:+.1f} | {r['stored_energy_J']:.2f} ({r['stored_energy_J'] - asis['stored_energy_J']:+.2f}) | "
          f"{r['fill_factor']:.4f} | {r['peak_strain_bending_pct']:.4f} / {r['peak_strain_total_pct']:.4f} | "
          f"{_f(r['rear_stop_hook_N'])}, {_f(r['rear_stop_strain_pct'], '.4f')} | {r['work_minus_dU_mJ']:+.2f} | {r['valid']} |")
    P("")
    P(f"Rigid clamp reference (STR-10, E 35): {RIGID['N']} N, {RIGID['U']} J, {RIGID['eps']} %.")
    P("")

    P("### Table 2. Where the limb bears on the retainer (metal on the compression face), E 35")
    P("")
    P("| Case | State | Root rotation, deg | Crown front tangent, deg | Contact s (part), from..to | On | p max, MPa (n 120 / 240 / 480) | Line load, N/mm (15 mm flat) | Strain at last metal contact, % | / peak |")
    P("|---|---|---|---|---|---|---|---|---|---|")
    for g in GEO_CASES:
        r = R.get(f"{g}_E35")
        if not r:
            continue
        for st in ("brace", "full", "rear_stop"):
            s = r["states"].get(st)
            if not s:
                continue
            c = s["contacts"]["metal"]["crown"]
            conv = " / ".join(f"{x['p_max']:.1f}" for x in c["conv"])
            P(f"| {g} | {st} | {abs(s['root_rotation_deg']):.2f} | {r['crown_front_tangent_deg']:.2f} | {c['s_lo']:.2f}..{c['s_hi']:.2f} | "
              f"{c['on']} | {conv} | {c['q_N_per_mm']:.1f} | {s['strain_at_last_metal_pct']:.4f} | {s['last_metal_fraction_of_peak']:.3f} |")
    P("")

    P("### Table 3. Liner on the retainer (contact on the liner; nothing metal touches the limb), E 35, peak pressure MPa (n 240)")
    P("")
    P("| Case | State | bare 6061 | polyimide tape 0.08 mm, E 1.0 / 2.5 / 3.0 GPa | UHMW-PE 0.25 mm, E 0.5 / 0.7 / 1.0 GPa | its contact s from..to | TPU 95A 1.0 mm, E 25 / 50 / 100 MPa | its contact s from..to |")
    P("|---|---|---|---|---|---|---|---|")
    for g in GEO_CASES:
        r = R.get(f"{g}_E35")
        if not r:
            continue
        for st in ("full", "rear_stop"):
            s = r["states"].get(st)
            if not s:
                continue
            c = s["contacts"]
            u = " / ".join(f"{c[k]['crown']['p_max']:.1f}" for k in ("uhmw0.25_Elo", "uhmw0.25", "uhmw0.25_Ehi"))
            t = " / ".join(f"{c[k]['crown']['p_max']:.1f}" for k in ("tpu1.0_Elo", "tpu1.0", "tpu1.0_Ehi"))
            pi = " / ".join(f"{c[k]['crown']['p_max']:.1f}" for k in ("pi0.08_Elo", "pi0.08", "pi0.08_Ehi"))
            P(f"| {g} | {st} | {c['metal']['crown']['p_max']:.1f} | {pi} | {u} | {c['uhmw0.25']['crown']['s_lo']:.2f}..{c['uhmw0.25']['crown']['s_hi']:.2f} | "
              f"{t} | {c['tpu1.0']['crown']['s_lo']:.2f}..{c['tpu1.0']['crown']['s_hi']:.2f} |")
    P("")

    P("### Table 4. Sensitivity of the bare-metal peak pressure to the limb's transverse modulus (assumed 12 GPa; 8 / 16), full draw, MPa")
    P("")
    P("| Case | E2 8 GPa | 12 GPa | 16 GPa |")
    P("|---|---|---|---|")
    for g in GEO_CASES:
        r = R.get(f"{g}_E35")
        if not r:
            continue
        c = r["states"]["full"]["contacts"]
        P(f"| {g} | {c['E2_8GPa']['crown']['p_max']:.1f} | {c['metal']['crown']['p_max']:.1f} | {c['E2_16GPa']['crown']['p_max']:.1f} |")
    P("")

    P("### Table 5. Rear holder (metal on the tension face), E 35")
    P("")
    P("| Case | State | Reaction per limb, N | Contact s from..to | On | p max, MPa (n 120 / 240 / 480) | Strain at that section, % |")
    P("|---|---|---|---|---|---|---|")
    for g in ("asis", "R40"):
        r = R.get(f"{g}_E35")
        if not r:
            continue
        for st in ("brace", "full", "rear_stop"):
            s = r["states"].get(st)
            c = s["contacts"]["metal"]["rear"]
            if not c:
                continue
            k = min(range(len(s["face_grid_s"])), key=lambda i: abs(s["face_grid_s"][i] - c["s_pmax"]))
            conv = " / ".join(f"{x['p_max']:.1f}" for x in c["conv"])
            P(f"| {g} | {st} | {s['rear_R_N_per_limb']:.1f} | {c['s_lo']:.2f}..{c['s_hi']:.2f} | {c['on']} | {conv} | "
              f"{s['tension_face_pct'][k]:.3f} (grid s {s['face_grid_s'][k]:.0f}) |")
    P("")

    P("### Table 6. Surface strain along the root, full draw, E 35 (bending + membrane, %; + tension)")
    P("")
    for g in ("asis", "R40"):
        r = R.get(f"{g}_E35")
        if not r:
            continue
        s = r["states"]["full"]
        P(f"{g}: peak tension face {s['tension_face_max_pct']:.4f} % at s {s['s_tension_face_max']:.2f}; "
          f"compression face min {s['compression_face_min_pct']:.4f} %.")
        P("")
        P("| s, mm | " + " | ".join(f"{x:.0f}" for x in s["face_grid_s"][::2]) + " |")
        P("|---|" + "---|" * len(s["face_grid_s"][::2]))
        P("| tension face | " + " | ".join(f"{x:.3f}" for x in s["tension_face_pct"][::2]) + " |")
        P("| compression face | " + " | ".join(f"{x:.3f}" for x in s["compression_face_pct"][::2]) + " |")
        P("")

    P("### Table 7. Distance from the limb's tension face to the M3x8 tip (CAD-13: tip n 4.5, s 10.43..13.43), mm (E-free without the cushion)")
    P("")
    P("| Case | brace | full draw | rear stop |")
    P("|---|---|---|---|")
    for k, r in R.items():
        st = r["states"]
        P(f"| {k} | {st['brace']['gap_to_M3x8_tip_mm']:.3f} | {st['full']['gap_to_M3x8_tip_mm']:.3f} | "
          f"{_f(st.get('rear_stop', {}).get('gap_to_M3x8_tip_mm'), '.3f')} |")
    P("")

    P("### Table 8. Elastically supported root: the TPU cushion's 0.50 mm squeeze as preload (E_TPU assumed, width 5 mm)")
    P("")
    P("| Case | Peak at nut, N | vs rigid 517.0 x E/35 | Peak strain bending / +membrane, % | Peak-strain section s | Cushion reaction per limb, full draw, N | Retainer p max full draw, MPa | Stored, J | W − ΔU, mJ | Valid |")
    P("|---|---|---|---|---|---|---|---|---|---|")
    for k in ("asis_E35", "asis_tpu25w5_E35", "asis_tpu50w5_E35", "asis_tpu100w5_E35", "asis_tpu50w5_E40", "R40_E35",
              "R40_tpu50w5_E35", "R40_tpu50w5_E40"):
        r = R.get(k)
        if not r:
            continue
        e = r["case"]["E"]
        s = r["states"]["full"]
        P(f"| {k} | {r['peak_hook_N']:.1f} | {r['peak_hook_N'] - RIGID['N'] * e / 35:+.1f} | {r['peak_strain_bending_pct']:.4f} / "
          f"{r['peak_strain_total_pct']:.4f} | {s['peak_strain_s']:.2f} ({s['peak_strain_where']}) | {s['cushion_R_N_per_limb']:.1f} | "
          f"{s['contacts']['metal']['crown']['p_max']:.1f} | {r['stored_energy_J']:.2f} | {r['work_minus_dU_mJ']:+.2f} | {r['valid']} |")
    P("")

    P("### Table 9. Checks: beam discretisation, junction position, E scaling")
    P("")
    P("| Pair | Peak N | Peak strain % | Contact s to (full) | p max full, MPa |")
    P("|---|---|---|---|---|")
    for a, b, sc in (("R40_E35", "R40_refine2_E35", 1.0), ("asis_E35", "asis_sj24_E35", 1.0), ("R40_E35", "R40_E40", 40 / 35)):
        ra, rb = R.get(a), R.get(b)
        if not ra or not rb:
            continue
        for lab, r, f in ((a + (" x 40/35" if sc != 1 else ""), ra, sc), (b, rb, 1.0)):
            c = r["states"]["full"]["contacts"]["metal"]["crown"]
            P(f"| {lab} | {r['peak_hook_N'] * f:.2f} | {r['peak_strain_bending_pct']:.4f} | {c['s_hi']:.3f} | {c['p_max']:.1f} |")
    P("")

    P("### Table 10. Tip grip (LimbClamp exit), hand statics on the simulated exit loads, per limb, as-drawn root, E 35 (assumed method)")
    P("")
    if asis:
        for st in ("full", "rear_stop"):
            s = asis["states"].get(st)
            if not s:
                continue
            tl = s["tip"]
            P(f"{st}: exit loads (both limbs of a cam, simulated) M {tl['M_Nmm']:.0f} N·mm, shear {tl['V_N']:.1f} N, axial {tl['N_N']:.1f} N, |F| {tl['F_N']:.1f} N.")
            P("")
            P("| Variant | Grip, mm | Exit-edge force, N | Far-end force, N | Line load, N/mm | p max on limb, MPa | Wall bending, MPa (strip 10 / 20 mm) |")
            P("|---|---|---|---|---|---|---|")
            for row in s["tip_table"]:
                P(f"| {row['case']} | {row['grip_mm']:.0f} | {row['F_exit_N_per_limb']:.1f} | {row['F_far_N_per_limb']:.1f} | "
                  f"{row['q_exit_N_per_mm']:.2f} | {row['p_edge_MPa']:.0f} | {row['wall_sigma_MPa'][0]:.0f} / {row['wall_sigma_MPa'][1]:.0f} |")
            P("")


if __name__ == "__main__":
    print_tables(sys.argv[1] if len(sys.argv) > 1 else "docs/strings/clamp_edge_results.json")
