"""TENS-OPT: the handoff's tables from the committed JSON (no solve here).

Inputs (all in docs/tens_opt/): sensitivity.json, map.json, candidates.json (anchor_study.py), dryfire_anchor.json
(dryfire_anchor.py), tradeoff.json (tradeoff.py). Output: tables.json and the markdown tables printed to stdout.
Labels: forces, energies, strains simulated (E 35 GPa assumed, E 40 = x40/35); dry-fire EA band, masses, hand-check
methods and allowables assumed (AS-SIZE's); the Tensioner wing outline growth and its mass are assumed (a sketch-level
estimate, no CAD yet).

    python docs/tens_opt/report_tables.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from tradeoff import EAR, LIMITS, ea_at, ear_root_per_N  # noqa: E402

G = 0.06479891e-3
E40 = 40.0 / 35.0
SY = {"6061-T6": 276.0, "7075-T6": 503.0}
SU = {"6061-T6": 310.0, "7075-T6": 572.0}  # Goodman (AS-SIZE)
SN = {"6061-T6": 130.0, "7075-T6": 240.0}  # 10^5 fully reversed (AS-SIZE)
RHO = {"6061-T6": 2.70e-3, "7075-T6": 2.81e-3}  # g/mm3
TODAY_OUTER = 32.8 - 27.677  # ear outer edge at the root section, outboard of the knob axis (AS-SIZE root_y)
SLOT_LEN = 5.07  # knob travel, today's slot (STR-03 section 8)
SLOT_R = 3.05  # slot end radius (6.1 wide)
WING_LEN = 30.0  # assumed mean length (x) of the band added to the wing when it grows outward
TODAY_SLOT_DIR = (-0.955, -0.296)  # today's slot, forward end -> rear end (STR-03 section 8 end points)


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def bolt(run):
    return 0.5 * run["gr"] * G * run["v"] ** 2


def dyn(case):
    r = {(x["gr"], x["ea"]): x for x in case["runs"]}
    return dict(b154=bolt(r[(154.0, 300.0)]), b250=bolt(r[(250.0, 300.0)]), b400=bolt(r[(400.0, 300.0)]),
                v154=r[(154.0, 300.0)]["v"], v250=r[(250.0, 300.0)]["v"], v400=r[(400.0, 300.0)]["v"],
                s154=r[(154.0, 300.0)]["peaks"], d75=r[(0.0, 75.0)]["peaks"], d300=r[(0.0, 300.0)]["peaks"],
                d1200=r[(0.0, 1200.0)]["peaks"])


def static(r):
    f, s, b = r["full"], r["rear_stop"], r["brace"]
    return dict(dU=r["dU_J"], latched_dU=r["latched_dU_J"], peak40=r["peak_N"] * E40, latched_nut35=r["latched_N"],
                hand40=r.get("hand_N", float("nan")) * E40,
                hooks_rs40=r.get("hooks_rear_stop_N", float("nan")) * E40,
                Tp_full=f["Tp"], Ts_full=f["Ts"], Ts_rs40=s["Ts"] * E40, Tp_rs40=s["Tp"] * E40,
                axle_full=f["axle_F"], axial_full=f["axial_clamp"], Fy_full=f["Fy"], Fx_full=f["Fx"],
                m_root_full=f["m_root_Nmm"], m_root_rs=s["m_root_Nmm"], strain_full=f["strain_total"],
                strain_rs=r["ov_strain_total"], membrane_full=f["strain_total"] - f["strain_bend"],
                U_full=r["U_full"], U_brace=r["U_brace"], brace_Tp30=r["brace_Tp"] * 30 / 35, rot=r["rot"],
                catch=r["catch_margin_mm"], cable_deg_full=f["cable_angle_to_x_deg"], Ls=r["Ls"],
                post_to_axle=r["post_to_axle_min"])


def caps(d):
    loads = {75.0: d["d75"], 300.0: d["d300"], 1200.0: d["d1200"]}
    out = {name: ea_at({ea: loads[ea][key] for ea in loads}, lim) for name, (key, lim) in LIMITS.items()}
    return out


def wing(anchor, brace_dir, rs_dir, grown=True):
    """AS-SIZE's ear-root model (hand, assumed) for a knob at `anchor` (nominal, forward end of a 5.07 mm slot along
    the full-draw cable line). Root section 0.95 mm behind the slot's rear edge (as today: x -197 vs slot edge
    -196.05), inner edge y 17.6 kept; outer edge at the root = knob y + 5.12 (as today) if `grown`, else today's
    32.8 (the as-drawn section with only the knob moved)."""
    u = rs_dir  # slot direction = cable line cam -> knob at the rear stop (unit, rearward)
    rear = (anchor[0] + SLOT_LEN * u[0], anchor[1] + SLOT_LEN * u[1])
    root_x = min(anchor[0], rear[0]) - SLOT_R - 0.95
    root_y = (17.6, anchor[1] + TODAY_OUTER) if grown else (17.6, 32.8)
    th_b = math.degrees(math.atan2(-brace_dir[1], -brace_dir[0]))  # knob -> cam
    th_s = math.degrees(math.atan2(-rs_dir[1], -rs_dir[0]))
    old = EAR["root_x"]
    EAR["root_x"] = root_x
    try:
        k_b = ear_root_per_N(anchor, th_b, root_y=root_y)
        k_s = ear_root_per_N(anchor, th_s, root_y=root_y)
    finally:
        EAR["root_x"] = old
    return dict(root_x=root_x, root_y=root_y, b=root_y[1] - root_y[0], th_brace=th_b, th_rs=th_s,
                MPa_per_N_brace=k_b, MPa_per_N_rs=k_s, slot_rear_end=rear)


def main():
    sens = load("sensitivity.json")
    cand = {r["name"]: r for r in load("candidates.json")["rows"]}
    dfa = {c["case"]: c for c in load("dryfire_anchor.json")["cases"]}
    out = {}

    # ---------------- 1. sensitivity per mm of anchor move (static: +-5 mm one at a time; dynamic: named moves)
    rows = sens["rows"]
    base = static(rows[0])
    names = {(5.0, 0.0): "x +5 (forward)", (-5.0, 0.0): "x -5 (rearward)", (0.0, 5.0): "y +5 (outward)",
             (0.0, -5.0): "y -5 (inward)"}
    per_mm = {}
    for r in rows[1:]:
        dx, dy = r["anchor"][0] - rows[0]["anchor"][0], r["anchor"][1] - rows[0]["anchor"][1]
        s = static(r)
        per_mm[names[(round(dx, 3), round(dy, 3))]] = {k: (s[k] - base[k]) / 5.0 for k in base}
    # central differences per +1 mm (forward x, outward y)
    sx = {k: (per_mm["x +5 (forward)"][k] - per_mm["x -5 (rearward)"][k]) / 2 for k in base}
    sy = {k: (per_mm["y +5 (outward)"][k] - per_mm["y -5 (inward)"][k]) / 2 for k in base}
    d0 = dyn(dfa["today"])
    dyn_per_mm = {}
    for case, (ax, mm) in {"fwd_13": ("x", 13.187), "rear_12": ("x", -11.813), "out_7": ("y", 7.323),
                           "out_15": ("y", 14.823)}.items():
        dc = dyn(dfa[case])
        dyn_per_mm[case] = dict(axis=ax, mm=mm, **{k: (dc[k] - d0[k]) / mm for k in ("b154", "b250", "b400", "v154")},
                                **{f"{grp}_{k}": (dc[grp][k] - d0[grp][k]) / mm for grp in ("s154", "d300", "d1200")
                                   for k in ("Tp", "Ts", "axle", "clamp")})
    out["sensitivity"] = dict(base=base, per_mm_forward_x=sx, per_mm_outward_y=sy, one_sided=per_mm,
                              dynamic_per_mm=dyn_per_mm, dynamic_base=d0)

    # ---------------- 2. frontier (trade-off curve), level A
    front = {}
    for n in ("today", "H110", "H115", "H120"):
        r = cand[n]
        s = static(r)
        dc = dyn(dfa[n])
        cp = caps(dc)
        w_g = wing(r["anchor"], r["brace"]["cable_dir_cam_to_knob"], r["rear_stop"]["cable_dir_cam_to_knob"], True)
        w_a = wing(r["anchor"], r["brace"]["cable_dir_cam_to_knob"], r["rear_stop"]["cable_dir_cam_to_knob"], False)
        ts = {"154 gr": dc["s154"]["Ts"], "dry fire EA 300": dc["d300"]["Ts"], "dry fire EA 1200": dc["d1200"]["Ts"]}
        wing_rows = {}
        for lab, w in (("grown", w_g), ("as drawn section", w_a)):
            for mat in SY:
                st = {k: v * w["MPa_per_N_brace"] for k, v in ts.items()}
                st["rear stop E40 static"] = s["Ts_rs40"] * w["MPa_per_N_rs"]
                sm = st["154 gr"]
                eq = (sm / 2) / (1 - (sm / 2) / SU[mat])
                lim = SY[mat] / w["MPa_per_N_brace"]
                wing_rows[f"{lab}, {mat}"] = dict(
                    stress=st, margin={k: SY[mat] / v for k, v in st.items()}, fatigue_margin=SN[mat] / eq,
                    largest_EA=ea_at({75.0: dc["d75"]["Ts"], 300.0: dc["d300"]["Ts"], 1200.0: dc["d1200"]["Ts"]}, lim))
        dy = r["anchor"][1] - 27.677
        front[n] = dict(anchor=r["anchor"], static=s, dyn={k: v for k, v in dc.items() if k[0] in "bv"},
                        shot154=dc["s154"], dry300=dc["d300"], dry1200=dc["d1200"], caps=cp,
                        cap_system=min(cp.values()), cap_governing=min(cp, key=cp.get),
                        wing_geom=dict(grown=w_g, as_drawn=w_a), wing=wing_rows, wing_growth_y=dy,
                        wing_mass_delta_g_6061=2 * WING_LEN * dy * EAR["t"] * RHO["6061-T6"],
                        cable_band=r["cable_band"],
                        # cable taken up per mm of knob travel (first order: cosine between the slot and the cable)
                        slot_take_up_brace=(r["brace"]["cable_dir_cam_to_knob"][0] * r["rear_stop"]["cable_dir_cam_to_knob"][0]
                                            + r["brace"]["cable_dir_cam_to_knob"][1] * r["rear_stop"]["cable_dir_cam_to_knob"][1]),
                        today_slot_take_up_brace=(TODAY_SLOT_DIR[0] * r["brace"]["cable_dir_cam_to_knob"][0]
                                                  + TODAY_SLOT_DIR[1] * r["brace"]["cable_dir_cam_to_knob"][1]),
                        today_slot_take_up_full=(TODAY_SLOT_DIR[0] * r["full"]["cable_dir_cam_to_knob"][0]
                                                 + TODAY_SLOT_DIR[1] * r["full"]["cable_dir_cam_to_knob"][1]))
    out["frontier"] = front
    (HERE / "tables.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")

    # ---------------- print
    keys = [("dU", "stored dU J"), ("U_full", "limb energy full draw J"), ("U_brace", "limb energy brace J"),
            ("m_root_full", "limb root moment full N mm"), ("strain_full", "strain full %"),
            ("strain_rs", "strain rear stop %"), ("membrane_full", "membrane strain full %"),
            ("axial_full", "limb axial (lengthwise) N, full"), ("Fy_full", "axle lateral Fy N, full"),
            ("axle_full", "axle resultant N, full"), ("Tp_full", "Tp N full"), ("Ts_full", "Ts N full"),
            ("Ts_rs40", "Ts N rear stop E40"), ("peak40", "peak on nut kink E40"), ("latched_nut35", "latched nut E35"),
            ("hooks_rs40", "hooks rear stop E40"), ("hand40", "hand E40 N"), ("brace_Tp30", "brace Tp E30"),
            ("rot", "cam rotation deg"), ("catch", "brace behind catch mm"), ("cable_deg_full", "cable angle to x deg")]
    print("| quantity | today | per mm forward (+x) | per mm outward (+y) |")
    print("|---|---|---|---|")
    for k, lab in keys:
        print(f"| {lab} | {base[k]:.4g} | {sx[k]:+.4g} | {sy[k]:+.4g} |")
    print()
    for case, v in dyn_per_mm.items():
        print(case, {k: round(x, 4) for k, x in v.items() if k not in ("axis",)})
    print()
    for n, f in front.items():
        s, d = f["static"], f["dyn"]
        print(n, f["anchor"], f"dU {s['dU']:.3f} b154 {d['b154']:.3f} b250 {d['b250']:.3f} b400 {d['b400']:.3f} "
              f"v {d['v154']:.2f}/{d['v250']:.2f}/{d['v400']:.2f} hand {s['hand40']:.1f} hooksRS {s['hooks_rs40']:.1f} "
              f"latched {s['latched_nut35']:.1f} TsRS40 {s['Ts_rs40']:.1f} cap {f['cap_system']:.0f} ({f['cap_governing']}) "
              f"dy {f['wing_growth_y']:.2f} dm {f['wing_mass_delta_g_6061']:.1f} g")
        print("    caps", {k: round(v) for k, v in f["caps"].items()})
        print("    wing", {k: (f["wing_geom"][k]["root_x"], [round(v, 2) for v in f["wing_geom"][k]["root_y"]],
                             round(f["wing_geom"][k]["MPa_per_N_brace"], 4), round(f["wing_geom"][k]["th_brace"], 1))
                         for k in ("grown", "as_drawn")})
        for k, w in f["wing"].items():
            print("     ", k, {kk: round(v, 1) for kk, v in w["stress"].items()},
                  "margins", {kk: round(v, 2) for kk, v in w["margin"].items()},
                  "fatigue", round(w["fatigue_margin"], 2), "EA", round(w["largest_EA"] or 0))
        print("    take-up/mm slot at brace: new", round(f["slot_take_up_brace"], 3), "today's slot",
              round(f["today_slot_take_up_brace"], 3), "/ full", round(f["today_slot_take_up_full"], 3),
              "slot rear end", [round(v, 2) for v in f["wing_geom"]["grown"]["slot_rear_end"]])
        print("    band", {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in f["cable_band"].items()})


if __name__ == "__main__":
    main()
