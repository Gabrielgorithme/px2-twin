"""TENSIONER-RESOLVE: the three rows (190 gr shot on fatigue 338 MPa; dry fire EA 222.5 and 272 kN on no yield
460 MPa) at the wing and root spots of his CAD's Tensioner, old vs new, from the cached tools/fe solves (per kN of
cable at each knob (b), linear) and loads.json.

    python docs/tens_resolve/report.py   -> docs/tens_resolve/results.json (and prints the table)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
KEYS = {"wing": "9c1bdc7be72dd91d", "root": "fc6aa3d256578806"}
# "root" is his CAD as drawn: its last pass found the concave edge where the rear block's side face (y 10.5) meets
# the plate underside (z 17.9) sharp, so the peak there is singular (+16.2 % on the last halving): not a number.
# "root R2 corner" is the spot of passes 1-2, 0.6 mm from that edge on the R2 plan corner (125.0 -> 125.6 MPa/kN,
# +0.5 %, on a locally refined pass): the low end of the band. The edge rounded by a cove (geom.build_cove,
# key 2ff59a81b521a843, r 0.5) is NOT a result: the coincident-face fuse left a slit on the edge line (743 MPa/kN,
# +46 %); the r 0.2 run was stopped.
SY, SF = 460.0, 338.0  # 7075-T6 static minimum; fatigue at 25 000 cycles (369.8 x 460 / 503), material_7075.md
# old rows (per kN at (b) brace): TENS-ROOT2 series WLf L2 (docs/tens_root/report2.json; the shape MARGIN-SWEEP
# calls stale) and DRY-FIX T5 L1 (+2.5 mm wing, no R10.45 leg end; HANDLES' table, docs/handoffs/HANDLES.md)
OLD = {"wing": {"TENS-ROOT2 WLf L2": 188.5, "DRY-FIX T5 L1": 114.2},
       "root": {"TENS-ROOT2 WLf L2": 136.4, "DRY-FIX T5 L1": 144.0}}
OLD["root R2 corner"] = OLD["root"]
OLD_AT = {"wing": [-188.63, 34.38, 18.0], "root": [-218.27, 11.2, 18.26]}


def sig3(x):
    return float(f"{x:.3g}")


def main():
    from tools import fe
    L = json.loads((HERE / "loads.json").read_text(encoding="utf-8"))
    loads = {"shot 190 gr, E37, EA 222.5 (fatigue, 25 000 cycles)": (L["runs"]["shot 190 gr EA 222.5"]["Ts_N"], SF, "fatigue 338"),
             "dry fire EA 222.5, twin (crossing)": (L["runs"]["dry EA 222.5"]["Ts_N"], SY, "no yield 460"),
             "dry fire EA 272, twin (crossing)": (L["runs"]["dry EA 272 (interp.)"]["Ts_N"], SY, "no yield 460"),
             "dry fire EA 222.5, true peak (DRY-LOADS ratio)": (L["true_peak_Ts_N"]["222.5"], SY, "no yield 460"),
             "dry fire EA 272, true peak (DRY-LOADS ratio)": (L["true_peak_Ts_N"]["272"], SY, "no yield 460")}
    out = {"label": "simulated (CalculiX, two meshes); loads simulated (twin) on assumed inputs; supports and knob "
                    "load model assumed", "per_kN": {}, "rows": []}
    for spot, key in KEYS.items():
        r = fe.load(key)
        up = r.get("unmasked_peak") or {}
        out["per_kN"][spot] = {"key": key, "MPa_per_kN": round(r["peak_vm"], 2), "at_B": [round(v, 2) for v in r["peak_at"]],
                               "converged": r["converged"], "change_pct": None if r["change_pct"] is None else round(r["change_pct"], 2),
                               "peaks_by_pass": r.get("peaks_by_pass"), "h_at_peak": r.get("h_at_peak"),
                               "n_nodes": r["n_nodes"], "reaction_audit_ok": (r.get("reaction_audit") or {}).get("equilibrium_ok"),
                               "warnings": r.get("warnings"),
                               "part_max_outside_peak_in": {"MPa_per_kN": round(up.get("vm", 0.0), 1), "at_B": up.get("at"),
                                                            "dist_to_clamp_mm": up.get("dist_to_clamp_mm")} if up else None}
    pb = fe.load(KEYS["root"])["peaks_by_pass"]
    out["per_kN"]["root R2 corner"] = {"key": KEYS["root"], "MPa_per_kN": round(pb[1]["vm"], 2),
                                       "at_B": [round(v, 2) for v in pb[1]["at"]], "converged": True,
                                       "change_pct": round(100 * (pb[1]["vm"] - pb[0]["vm"]) / pb[1]["vm"], 2),
                                       "note": "passes 1 -> 2 at the same spot (pass 2 refined there); 0.6 mm from the "
                                               "singular edge, so the band's low end, not a converged peak of the part"}
    for case, (ts, allow, rule) in loads.items():
        for spot in ("wing", "root R2 corner", "root"):
            k = out["per_kN"][spot]["MPa_per_kN"]
            s = k * ts / 1000.0
            old = {n: {"MPa": sig3(v * ts / 1000.0), "u": sig3(v * ts / 1000.0 / allow)} for n, v in OLD[spot].items()}
            out["rows"].append(dict(case=case, spot=spot, Ts_N=ts, MPa=sig3(s), allowable=allow, rule=rule, u=sig3(s / allow),
                                    margin=sig3(allow / s), converged=out["per_kN"][spot]["converged"], old=old))
    (HERE / "results.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    for sp, v in out["per_kN"].items():
        print(sp, v["MPa_per_kN"], v["at_B"], "conv", v["converged"], v["change_pct"], "pmax", v.get("part_max_outside_peak_in"))
    for row in out["rows"]:
        print(f"{row['case']:50s} {row['spot']:5s} Ts {row['Ts_N']:7.1f}  {row['MPa']:6.1f} MPa  u {row['u']:.3g}  old "
              + "; ".join(f"{n} {o['MPa']} ({o['u']})" for n, o in row["old"].items()))


if __name__ == "__main__":
    main()
