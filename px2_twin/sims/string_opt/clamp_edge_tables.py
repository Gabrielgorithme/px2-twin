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


# ------------------------------------------------------------------------------------- STR-03's build (Run 2)
RIGID_PICK = dict(N=333.9, U=15.24, eps=0.7700)  # STR-03 rigid clamp, E 35 (docs/handoffs/STR-03.md section 4)
PICK_GEO = ["asis", "R80", "R60", "R50", "R40"]
STATES = ("brace", "full", "rear_stop")


def _margin(r: dict, s: dict) -> tuple[float, float]:
    """Crown left before the front blend: degrees of root rotation and mm along s (contact end to face end)."""
    c = s["contacts"]["metal"]["crown"]
    return r["crown_front_tangent_deg"] - abs(s["root_rotation_deg"]), r["crown_face_s"][1] - c["s_hi"]


def _row_faces(P, s: dict) -> None:
    P("| s, mm | " + " | ".join(f"{x:.0f}" for x in s["face_grid_s"][::2]) + " |")
    P("|---|" + "---|" * len(s["face_grid_s"][::2]))
    P("| tension face | " + " | ".join(f"{x:.3f}" for x in s["tension_face_pct"][::2]) + " |")
    P("| compression face | " + " | ".join(f"{x:.3f}" for x in s["compression_face_pct"][::2]) + " |")
    P("")


def print_tables_pick(path: str) -> None:
    d = json.load(open(path, encoding="utf-8"))
    R = d["results"]
    P = print
    fw = d["assumed"]["flat_width_mm"]

    P("### Table P1. Draw curve per retainer crown, STR-03 build (cam D, 30 x 5), root + tip, E 35 (E 40 rows: solved)")
    P("")
    P("| Case | Peak at nut, N | vs rigid x E/35 | Stored, J | Strain at full draw, bending / +membrane, % | Rear stop: N, strain +membrane % | W − ΔU, mJ | Valid |")
    P("|---|---|---|---|---|---|---|---|")
    for k in [f"{g}_E35" for g in PICK_GEO] + ["asis_E40", "R60_E40", "R40_E40"]:
        r = R.get(k)
        if not r:
            continue
        e = r["case"]["E"]
        rs = r["states"]["rear_stop"]
        P(f"| {k}: {r['label']} | {r['peak_hook_N']:.1f} | {r['peak_hook_N'] - RIGID_PICK['N'] * e / 35:+.1f} | "
          f"{r['stored_energy_J']:.2f} | {r['peak_strain_bending_pct']:.4f} / **{r['peak_strain_total_pct']:.4f}** | "
          f"{r['rear_stop_hook_N']:.1f}, {_f(rs.get('strain_total_pct'), '.4f')} | {r['work_minus_dU_mJ']:+.2f} | {r['valid']} |")
    P("")
    P(f"Rigid clamp reference (STR-03, E 35): {RIGID_PICK['N']} N, {RIGID_PICK['U']} J, {RIGID_PICK['eps']} %.")
    P("")

    P(f"### Table P2. Where the limb bears on the retainer (bare 6061, compression face), E 35; line load on the {fw:.0f} mm flat")
    P("")
    P("| Case | State | Root rotation, deg | Front tangent, deg | Margin, deg / mm of crown | Contact s from..to | On | p max, MPa (n 120 / 240 / 480) | Line load, N/mm | Strain at last metal contact, % (/ peak) |")
    P("|---|---|---|---|---|---|---|---|---|---|")
    for g in PICK_GEO:
        r = R.get(f"{g}_E35")
        if not r:
            continue
        for st in STATES:
            s = r["states"][st]
            c = s["contacts"]["metal"]["crown"]
            md, mm = _margin(r, s)
            conv = " / ".join(f"{x['p_max']:.1f}" for x in c["conv"])
            P(f"| {g} | {st} | {abs(s['root_rotation_deg']):.2f} | {r['crown_front_tangent_deg']:.2f} | {md:+.2f} / {mm:+.2f} | "
              f"{c['s_lo']:.2f}..{c['s_hi']:.2f} | {c['on']} | {conv} | {c['q_N_per_mm']:.1f} | "
              f"{s['strain_at_last_metal_pct']:.4f} ({s['last_metal_fraction_of_peak']:.3f}) |")
    P("")

    P("### Table P3. Cushion preload (TPU 95A, 0.50 mm squeeze, E_TPU assumed 25 / 50 / 100 MPa, 5 mm wide) and E 40")
    P("")
    P("| Case | Peak at nut, N | Strain full draw +membrane, % | Rear stop strain, % | Cushion reaction full, N/limb | p max full / rear stop, MPa | On (full / rear) | Margin at rear stop, deg / mm | M3x8 gap min, mm |")
    P("|---|---|---|---|---|---|---|---|---|")
    for g in ("asis", "R60", "R40"):
        for k in (f"{g}_E35", f"{g}_tpu25w5_E35", f"{g}_tpu50w5_E35", f"{g}_tpu100w5_E35", f"{g}_E40", f"{g}_tpu100w5_E40"):
            r = R.get(k)
            if not r:
                continue
            f, rs = r["states"]["full"], r["states"]["rear_stop"]
            cf, cr = f["contacts"]["metal"]["crown"], rs["contacts"]["metal"]["crown"]
            md, mm = _margin(r, rs)
            gap = min(r["states"][x]["gap_to_M3x8_tip_mm"] for x in STATES)
            P(f"| {k} | {r['peak_hook_N']:.1f} | {r['peak_strain_total_pct']:.4f} | {_f(rs.get('strain_total_pct'), '.4f')} | "
              f"{f['cushion_R_N_per_limb']:.0f} | {cf['p_max']:.1f} / {cr['p_max']:.1f} | {cf['on']} / {cr['on']} | "
              f"{md:+.2f} / {mm:+.2f} | {gap:.3f} |")
    P("")

    P("### Table P4. Peak pressure on the crown, E 35: limb transverse modulus E2 and liners (assumed moduli), MPa")
    P("")
    P("| Case | State | bare, E2 8 / 12 / 16 GPa | polyimide 0.08, E 1.0 / 2.5 / 3.0 GPa | UHMW-PE 0.25, E 0.5 / 0.7 / 1.0 GPa | TPU 1.0, E 25 / 50 / 100 MPa |")
    P("|---|---|---|---|---|---|")
    for g in ("asis", "R40"):
        r = R.get(f"{g}_E35")
        for st in ("full", "rear_stop"):
            c = r["states"][st]["contacts"]

            def j(ks):
                return " / ".join(f"{c[k]['crown']['p_max']:.1f}" for k in ks)

            P(f"| {g} | {st} | {j(('E2_8GPa', 'metal', 'E2_16GPa'))} | {j(('pi0.08_Elo', 'pi0.08', 'pi0.08_Ehi'))} | "
              f"{j(('uhmw0.25_Elo', 'uhmw0.25', 'uhmw0.25_Ehi'))} | {j(('tpu1.0_Elo', 'tpu1.0', 'tpu1.0_Ehi'))} |")
    P("")

    P("### Table P5. Surface strain on both faces along the root, R 40 (bending + membrane, %; + tension)")
    P("")
    for k in ("R40_E35", "R40_tpu100w5_E35"):
        r = R.get(k)
        if not r:
            continue
        for st in STATES:
            s = r["states"][st]
            P(f"{k}, {st}: tension face max {s['tension_face_max_pct']:.4f} % at s {s['s_tension_face_max']:.2f}; "
              f"compression face min {s['compression_face_min_pct']:.4f} %; peak-strain section s {s['peak_strain_s']:.2f} "
              f"({s['peak_strain_where']}); last metal contact s {s['s_last_metal']:.2f}.")
            P("")
            _row_faces(P, s)

    P("### Table P6. Rear holder (6061, tension face) and the M3x8 tip gap, E 35")
    P("")
    P("| Case | State | Rear reaction, N/limb | Contact s | On | p max, MPa (n 120 / 240 / 480) | M3x8 tip gap, mm |")
    P("|---|---|---|---|---|---|---|")
    for g in ("asis", "R40"):
        r = R.get(f"{g}_E35")
        for st in STATES:
            s = r["states"][st]
            c = s["contacts"]["metal"]["rear"]
            if not c:
                continue
            conv = " / ".join(f"{x['p_max']:.1f}" for x in c["conv"])
            P(f"| {g} | {st} | {s['rear_R_N_per_limb']:.1f} | {c['s_lo']:.2f}..{c['s_hi']:.2f} | {c['on']} | {conv} | "
              f"{s['gap_to_M3x8_tip_mm']:.3f} |")
    P("")

    P("### Table P7. Checks on R 40: beam mesh, elastica junction, E scaling")
    P("")
    P("| Case | Peak N | Strain +membrane, % | Contact s to (full) | p max full, MPa | Rear-stop rotation, deg |")
    P("|---|---|---|---|---|---|")
    for k in ("R40_E35", "R40_refine2_E35", "R40_sj24_E35", "R40_E40"):
        r = R.get(k)
        if not r:
            continue
        c = r["states"]["full"]["contacts"]["metal"]["crown"]
        P(f"| {k} | {r['peak_hook_N']:.2f} | {r['peak_strain_total_pct']:.4f} | {c['s_hi']:.3f} | {c['p_max']:.1f} | "
          f"{abs(r['states']['rear_stop']['root_rotation_deg']):.3f} |")
    r = R["R40_E35"]
    pf = r["states"]["full"]["contacts"]["metal"]["crown"]["p_max"]
    P(f"| R40_E35 x 40/35 (p x sqrt) | {r['peak_hook_N'] * 40 / 35:.2f} | – | – | {pf * (40 / 35) ** 0.5:.1f} | – |")
    P("")

    P("### Table P8. Tip: exit loads (both limbs of a cam, simulated) and the LimbClamp per limb (hand statics, assumed method)")
    P("")
    P("| Case | State | M, N·mm | Shear V, N | Axial, N (− = toward the root) | Axial per limb, N | Friction grip with a clearance fit, N | Interference for friction alone, mm (μ 0.15 / 0.30) | Wall σ at that interference, MPa (μ 0.15) | End-face p, MPa | End wall σ, MPa (margin to yield) |")
    P("|---|---|---|---|---|---|---|---|---|---|---|")
    for k in ("R40_E35", "R40_E40", "R40_tpu100w5_E40", "asis_tpu100w5_E40"):
        r = R.get(k)
        if not r:
            continue
        for st in STATES:
            s = r["states"][st]
            t, a = s["tip"], s["tip_axial"]
            dn = a["interference_needed_mm"]
            P(f"| {k} | {st} | {t['M_Nmm']:.0f} | {t['V_N']:.1f} | {t['N_N']:.1f} | {a['N_per_limb']:.1f} | "
              f"{a['friction_grip_clearance_fit_N']:.0f} | {dn['mu 0.15']:.3f} / {dn['mu 0.30']:.3f} | "
              f"{a['wall_sigma_at_needed_MPa']['mu 0.15']:.0f} | {a['end_face_p_MPa']:.2f} | "
              f"{a['end_wall_sigma_MPa']:.1f} ({a['end_wall_margin']:.0f}) |")
    P("")
    for k in ("R40_E35", "R40_tpu100w5_E40"):
        if k not in R:
            continue
        s = R[k]["states"]["rear_stop"]
        P(f"{k}, rear stop: exit edge, upper bound (rigid slot, line contact on the {fw:.0f} mm flat)")
        P("")
        P("| Variant | Grip, mm | Exit-edge force, N | Far-end force, N | Line load, N/mm | p max on limb, MPa | Wall bending, MPa (strip 10 / 20 mm) |")
        P("|---|---|---|---|---|---|---|")
        for row in s["tip_table"]:
            P(f"| {row['case']} | {row['grip_mm']:.0f} | {row['F_exit_N_per_limb']:.1f} | {row['F_far_N_per_limb']:.1f} | "
              f"{row['q_exit_N_per_mm']:.2f} | {row['p_edge_MPa']:.0f} | {row['wall_sigma_MPa'][0]:.0f} / {row['wall_sigma_MPa'][1]:.0f} |")
        P("")


if __name__ == "__main__":
    pth = sys.argv[1] if len(sys.argv) > 1 else "docs/strings/clamp_edge_results.json"
    (print_tables_pick if json.load(open(pth, encoding="utf-8")).get("build") == "pick" else print_tables)(pth)
