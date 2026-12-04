"""TENS-OPT follow-up: the slot table (knob settings from the forward end F through (b) and (c) to the end of the
take-up leg), every limit at each setting, from the committed JSON (no solve here).

Inputs (docs/tens_opt/): slot_dial.json, slot_leg.json, slot_grad.json (slot_study.py), slot_dry.json, dryfire_r02.json
(dryfire_r02.py), candidates.json and dryfire_anchor.json (today, first pass). Output: slot_tables.json, and the
markdown rows printed to stdout. Labels: forces, energies, strains, speeds simulated (E 35 GPa assumed; E 40 = x 40/35;
E 30 = x 30/35); root FE and allowables assumed models; cable lengths from the twin (simulated geometry).

    python docs/tens_opt/slot_report.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
G = 0.06479891e-3
E40, E30 = 40 / 35, 30 / 35
LS_TODAY = 170.853  # STR-03 pick, twin cable length; CableKnob centre -> R11 fixed point 160.87, -> throat 168.87
F_PT = (-189.98, 38.38)


def _mm(v):
    return "" if v is None else f"{v:.2f}"


def g(d):
    """154 gr entry of a dict read back from JSON (float keys become strings)."""
    return d.get("154.0", d.get(154.0))


def load(n):
    return json.loads((HERE / n).read_text(encoding="utf-8"))


def main():
    dial, leg = load("slot_dial.json"), load("slot_leg.json")
    dry = {tuple(round(v, 3) for v in c["anchor"]): c for c in load("slot_dry.json")["cases"]}
    r02 = {tuple(round(v, 3) for v in c["anchor"]): c["table"] for c in load("dryfire_r02.json")["cases"]}
    cand = {r["name"]: r for r in load("candidates.json")["rows"]}
    da = {c["case"]: c for c in load("dryfire_anchor.json")["cases"]}
    pts = [("(a) today", cand["today"], da["today"], None)]
    for s, r in zip(dial["s"], dial["rows"]):
        name = {-0.08: "F forward end", 0.0: "(b)", 1.0: "(c) as specified"}.get(s, f"dial {s:.2f}")
        pts.append((name, r, dry[tuple(round(v, 3) for v in r["anchor"])], ("dial", s)))
    for k, r in zip(leg["k"], leg["rows"]):
        name = "C, (c) setting" if k == 0 else f"leg {k:.1f}"
        pts.append((name, r, dry[tuple(round(v, 3) for v in r["anchor"])], ("leg", k)))
    rows = []
    p0 = np.array(F_PT)
    for name, r, d, where in pts:
        a = np.array(r["anchor"])
        runs = {(x["gr"], x["ea"]): x for x in d["runs"]}
        bolt = {gr: 0.5 * gr * G * runs[(gr, 300.0)]["v"] ** 2 for gr in (154.0, 250.0, 400.0)}
        t = r02.get(tuple(round(v, 3) for v in r["anchor"]))
        if where is None:
            path_mm = None
        elif where[0] == "dial":
            path_mm = float(np.hypot(*(a - p0)))
        else:
            c = np.array(leg["rows"][0]["anchor"])
            path_mm = float(np.hypot(*(c - p0))) + where[1]
        dls = r["dLs"]
        row = dict(
            name=name, knob_pY=[round(float(a[0]), 3), round(float(a[1]), 3)],
            knob_mY=[round(float(a[0]), 3), round(float(-0.1 - a[1]), 3)], path_from_F_mm=path_mm,
            Ls=r["Ls"], dLs=dls, knob_to_fixed_point=160.87 + dls, knob_to_throat=168.87 + dls,
            dU_J=r["dU_J"], bolt_J=bolt, v154=runs[(154.0, 300.0)]["v"],
            hand_E40=r["hand_N"] * E40, hooks_rs_E40=r["hooks_rear_stop_N"] * E40,
            nut_latched_E35=r["latched_N"], nut_latched_E40=r["latched_N"] * E40, peak_E40=r["peak_N"] * E40,
            brace_Tp_E30=r["brace_Tp"] * E30, catch_mm=r["catch_margin_mm"], rot=r["rot"],
            strain_full=r["full"]["strain_total"], strain_rs=r.get("ov_strain_total"),
            Ts_rs_E40=r["rear_stop"]["Ts"] * E40, Ts_full=r["full"]["Ts"], Tp_full=r["full"]["Tp"],
            cab_s=r["cab_s"], post_to_axle=r["post_to_axle_min"],
            Ts_154=runs[(154.0, 300.0)]["peaks"]["Ts"], Tp_154=runs[(154.0, 300.0)]["peaks"]["Tp"],
            Ts_ea300=runs[(0.0, 300.0)]["peaks"]["Ts"], Ts_ea1200=runs[(0.0, 1200.0)]["peaks"]["Ts"],
            Tp_ea300=runs[(0.0, 300.0)]["peaks"]["Tp"],
            cable_deg_brace=float(np.degrees(np.arctan2(-r["brace"]["cable_dir_cam_to_knob"][1], -r["brace"]["cable_dir_cam_to_knob"][0]))),
            cable_deg_rs=float(np.degrees(np.arctan2(-r["rear_stop"]["cable_dir_cam_to_knob"][1], -r["rear_stop"]["cable_dir_cam_to_knob"][0]))),
        )
        if t:
            h1m, pom = g(t["roots"]["H1 boss root R0.2"]["margin"]), g(t["roots"]["post root R0.2"]["margin"])
            # stiffest limbs (E, GPa) this setting takes: hand <= 120 N and both cam roots at margin >= 1.0 on the
            # 154 gr shot (forces scale with E; the energy and the root stresses with it)
            e_max = dict(hand=35.0 * 120.0 / r["hand_N"], h1_root=35.0 * h1m, post_root=35.0 * pom)
            row.update(cap_E35=t["cap"], cap_E35_by=t["cap_by"], cap_E40=t["cap_E40"], cap_E40_by=t["cap_E40_by"],
                       roots=t["roots"], E_max=e_max, E_max_all=min(e_max.values()),
                       E_max_by=min(e_max, key=e_max.get))
        rows.append(row)
    out = dict(note=__doc__.split("\n\n")[1], rows=rows)
    (HERE / "slot_tables.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("| Setting | knob +Y / -Y | along the slot from F, mm | centre -> throat, mm (dLs) | stored J | bolt 154/250/400 J | hand E40 | hooks RS E40 | nut latched E35/E40 | brace Tp E30 | catch mm | rot deg |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for w in rows:
        print(f"| {w['name']} | ({w['knob_pY'][0]:.2f}, {w['knob_pY'][1]:.2f}) / ({w['knob_mY'][0]:.2f}, {w['knob_mY'][1]:.2f}) | "
              f"{_mm(w['path_from_F_mm'])} | "
              f"{w['knob_to_throat']:.2f} ({w['dLs']:+.2f}) | {w['dU_J']:.3f} | "
              f"{w['bolt_J'][154.0]:.2f}/{w['bolt_J'][250.0]:.2f}/{w['bolt_J'][400.0]:.2f} | {w['hand_E40']:.2f} | {w['hooks_rs_E40']:.1f} | "
              f"{w['nut_latched_E35']:.1f}/{w['nut_latched_E40']:.1f} | {w['brace_Tp_E30']:.1f} | {w['catch_mm']:.2f} | {w['rot']:.1f} |")
    print()
    print("| Setting | stiffest limbs it takes, E GPa (set by) |")
    print("|---|---|")
    for w in rows:
        if "E_max" in w:
            print(f"| {w['name']} | {w['E_max_all']:.1f} ({w['E_max_by']}; hand {w['E_max']['hand']:.1f}, H1 {w['E_max']['h1_root']:.1f}, post {w['E_max']['post_root']:.1f}) |")
    print()
    print("| Setting | Ts RS E40 | Ts 154 gr | Ts EA300 / EA1200 | dry-fire cap E35 / E40 (governs) | H1 root 154 gr margin E35/E40 | post root 154 gr margin E35/E40 | 1e5 H1 / post | cable s on R11 | strain RS % |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for w in rows:
        if "roots" not in w:
            continue
        h1, po = w["roots"]["H1 boss root R0.2"], w["roots"]["post root R0.2"]
        print(f"| {w['name']} | {w['Ts_rs_E40']:.0f} | {w['Ts_154']:.0f} | {w['Ts_ea300']:.0f} / {w['Ts_ea1200']:.0f} | "
              f"{w['cap_E35']:.0f} / {w['cap_E40']:.0f} ({'H1' if 'H1' in w['cap_E35_by'] else 'post'}) | "
              f"{g(h1['margin']):.2f} / {g(h1['margin_E40']):.2f} | {g(po['margin']):.2f} / {g(po['margin_E40']):.2f} | "
              f"{h1['fatigue_1e5_margin']:.2f} / {po['fatigue_1e5_margin']:.2f} | {w['cab_s'][0]:.1f}-{w['cab_s'][1]:.1f} | {w['strain_rs']:.4f} |")


if __name__ == "__main__":
    main()
