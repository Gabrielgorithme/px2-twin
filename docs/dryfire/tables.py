"""DRY-LOADS: the tables of the handoff, from dry_loads.json (part A) and stop_study.json (part C).

    python docs/dryfire/tables.py     -> docs/dryfire/tables.json and the markdown tables on stdout

Scaled margins: stress = (MPa per N of the part's latest audited FE) x load, margin = Sy / stress, linear in the load
(labelled scaled; contact rows conservative). Coefficients: FE-CAM full-cam elastic solve at DRY-PAST (b) EA 300
(post root 989 MPa at Tp 1756.7 N, H1 root 1365 MPa at Ts 3442.8 N); Tensioner TENS-ROOT2 (wing (b) 322 MPa at
1708 N, wing C 440 MPa at 1830 N); CableKnob AS-SIZE-FE (115 MPa per kN of cable + 33 per kN of M6 preload at 5 kN);
LimbClamp 7075 wall 3.0 AS-SIZE-FE (347 MPa at 1985 N axle load); axle pin AS-SIZE (329 MPa at 2146 N, allowable 1300).
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SY = 503.0
COEF = {  # part: (load key, MPa per N, allowable MPa, offset MPa)
    "Cam post root R0.2 (FE-CAM full cam)": ("Tp", 989.0 / 1756.7, SY, 0.0),
    "Cam H1 boss root R0.2 (FE-CAM full cam)": ("Ts", 1365.0 / 3442.8, SY, 0.0),
    "Tensioner 7075 wing, knob (b) (TENS-ROOT2)": ("Ts", 322.0 / 1708.0, SY, 0.0),
    "Tensioner 7075 wing, knob at C (TENS-ROOT2)": ("Ts", 440.0 / 1830.0, SY, 0.0),
    "CableKnob 7075 lip + 5 kN M6 preload (AS-SIZE-FE)": ("Ts", 0.115, SY, 165.0),
    "LimbClamp 7075 wall 3.0 (AS-SIZE-FE)": ("pin", 347.0 / 1985.0, SY, 0.0),
    "Axle pin 6x25 hardened (AS-SIZE)": ("pin", 329.0 / 2146.0, 1300.0, 0.0),
}


def margin(part, load):
    k, c, allow, off = COEF[part]
    return allow / (c * load + off)


def main():
    a = json.loads((HERE / "dry_loads.json").read_text(encoding="utf-8"))
    out = {"loads": [], "margins": [], "shots": []}
    md = ["| case | EA kN | crossing Tp / Ts (twin) | true peak Tp / Ts (solved) | ratio Ts | axle | tip-on-limb (clamp) | when after crossing ms | bow past brace beta_min mm |",
          "|---|---|---|---|---|---|---|---|---|"]
    for cn, c in a["cases"].items():
        for ea, r in c["runs"].items():
            tw, so = r["dry twin"], r["dry solved"]
            dt = so["stop_t_ms"]["Ts"] - so["at_crossing"]["t_ms"]
            row = {"case": cn, "EA_kN": float(ea), "cross_Tp": tw["at_crossing"]["Tp"], "cross_Ts": tw["at_crossing"]["Ts"],
                   "cross_pin": tw["at_crossing"]["pin"], "peak_Tp": so["stop"]["Tp"], "peak_Ts": so["stop"]["Ts"],
                   "peak_pin": so["stop"]["pin"], "peak_clamp": so["stop"]["clamp"], "dt_ms": round(dt, 3),
                   "beta_min": so["beta_min_mm"], "solved_cross_Ts": so["at_crossing"]["Ts"]}
            out["loads"].append(row)
            md.append(f"| {cn} | {ea} | {row['cross_Tp']:.0f} / {row['cross_Ts']:.0f} | **{row['peak_Tp']:.0f} / {row['peak_Ts']:.0f}** | "
                      f"{row['peak_Ts'] / row['cross_Ts']:.2f} | {row['cross_pin']:.0f} -> {row['peak_pin']:.0f} | {tw['at_crossing']['clamp']:.0f} -> {row['peak_clamp']:.0f} | "
                      f"{dt:.2f} | {row['beta_min']:.2f} |")
            for gr in ("154", "250", "400"):
                t, s = r[f"{gr} twin"], r[f"{gr} solved"]
                out["shots"].append({"case": cn, "EA_kN": float(ea), "bolt_gr": int(gr), "twin_cross_Ts": t["at_crossing"]["Ts"],
                                     "twin_stroke_Ts": t["stroke"]["Ts"], "twin_peak_Ts": t["whole"]["Ts"], "twin_peak_t_ms": t["whole_t_ms"]["Ts"],
                                     "twin_cross_t_ms": t["at_crossing"]["t_ms"], "solved_peak_Ts": s["whole"]["Ts"],
                                     "twin_peak_Tp": t["whole"]["Tp"], "solved_peak_Tp": s["whole"]["Tp"],
                                     "beta_min_twin": t["beta_min_mm"], "beta_min_solved": s["beta_min_mm"], "v_bolt": s.get("v_bolt_mps")})
    print("\n".join(md))
    print()
    md = ["| case | EA | bolt gr | Ts at crossing | Ts before crossing (stroke) | **Ts twin peak** (t after crossing) | Ts on solved past-brace | Tp twin / solved | bow past brace mm |", "|---|---|---|---|---|---|---|---|---|"]
    for s in out["shots"]:
        if s["EA_kN"] in (222.5, 158.9, 270.2):
            md.append(f"| {s['case']} | {s['EA_kN']:g} | {s['bolt_gr']} | {s['twin_cross_Ts']:.0f} | {s['twin_stroke_Ts']:.0f} | **{s['twin_peak_Ts']:.0f}** (+{s['twin_peak_t_ms'] - s['twin_cross_t_ms']:.2f} ms) | "
                      f"{s['solved_peak_Ts']:.0f} ({100 * (s['solved_peak_Ts'] / s['twin_peak_Ts'] - 1):+.1f} %) | {s['twin_peak_Tp']:.0f} / {s['solved_peak_Tp']:.0f} | {s['beta_min_solved']:.2f} |")
    print("\n".join(md))
    print()
    # margins at today's EA 222.5 and the band, true peak vs the crossing load
    md = ["| part | case | EA | margin on crossing load | **margin on true peak (scaled)** |", "|---|---|---|---|---|"]
    for row in out["loads"]:
        if row["case"] not in ("b E35", "b E40", "C E35", "C E40"):
            continue
        for part, (k, *_r) in COEF.items():
            if ("knob (b)" in part and row["case"].startswith("C")) or ("knob at C" in part and row["case"].startswith("b")):
                continue
            lc = {"Tp": row["cross_Tp"], "Ts": row["cross_Ts"], "pin": row["cross_pin"]}[k]
            lp = {"Tp": row["peak_Tp"], "Ts": row["peak_Ts"], "pin": row["peak_pin"]}[k]
            m0, m1 = margin(part, lc), margin(part, lp)
            out["margins"].append({"part": part, "case": row["case"], "EA_kN": row["EA_kN"], "load_key": k, "cross_load": lc, "peak_load": lp,
                                   "margin_cross": round(m0, 3), "margin_peak_scaled": round(m1, 3)})
            if row["EA_kN"] == 222.5 or (row["case"] == "b E35"):
                md.append(f"| {part} | {row['case']} | {row['EA_kN']:g} | {m0:.2f} ({lc:.0f} N) | **{m1:.2f}** ({lp:.0f} N) |")
    print("\n".join(md))
    sp = HERE / "stop_study.json"
    if sp.exists():
        s = json.loads(sp.read_text(encoding="utf-8"))
        out["stop"] = s
        print()
        print("places", json.dumps(s["places"]))
        md = ["| place | pad k N/mm | gap beta mm (at P mm) | EA | dry Tp / Ts | dry pad N/side | dry beta_min | 154 gr Ts | 154 gr pad N/side | 154 gr v m/s |", "|---|---|---|---|---|---|---|---|---|---|"]
        for r in s["runs"]:
            d, b = r["dry"], r.get("154gr", {})
            md.append(f"| {r['place']} | {r['k_pad_N_per_mm']:g} | {r['gap_beta_mm']:g} ({r['gap_at_P_mm']:.2f}) | {r['EA_kN']:g} | {d['Tp']:.0f} / {d['Ts']:.0f} | {d['pad_peak_N_per_side']:.0f} | {d['beta_min']:.2f} | "
                      f"{b.get('Ts', 0):.0f} | {b.get('pad_peak_N_per_side', 0):.0f} | {b.get('v_exit_mps') or 0:.2f} |")
        print("\n".join(md))
    (HERE / "tables.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
