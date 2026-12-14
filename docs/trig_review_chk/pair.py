"""TRIG-REVIEW-CHK finding 2: cocking balance of the two springs as bought (S1 trigger spring band, S2 stock sear spring).

TRIG-HW sec. 4.2 rule: while cocking, the sear spring's closing torque must be >= 1.5 x the opening push the trigger
spring puts on the sear through the trigger-sear contact, from sear -31 to -19 deg. TRIG-HW checked the designed pair
(27-coil De 3.8 spring, 3-coil Di 3.0 sear spring): worst 1.52. This reruns trig_hw.approach_balance and
trig_hw.sear_spring_curve (same outlines, same contact search, frictionless as TRIG-HW) with:
  S1 (HW-BUY): d 0.7 x De 4.0 cut to L0 31.5, n active counted, accepted 17.5-25.9: rate 68.1/n N/mm, F(L 24.66) = 465.6/n
  S2 (HW-BUY): stock 1.2 mm 3-coil 180 deg, Di 3.6 (D 4.8): rate x 4.2/4.8 = -12.5 %, latch torque T0 set by the leg bend
and finds the S2 latch torque T0 that keeps 1.5 over the S1 band, with the wire stress at that T0.
    python docs/trig_review_chk/pair.py -> docs/trig_review_chk/pair.json
Labels: contact geometry from the design outlines (TRIG-HW, frictionless); spring rates assumed (hand formulas);
nothing measured.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "trigger_hw"))
import hw_geom as H  # noqa: E402
import trig_hw as TH  # noqa: E402

OUT = HERE / "pair.json"
RULE = 1.5


def trigger_with_tower(bg):
    """trig_hw.main's trigger outline: TriggerLeft + bolt ring + spring tower (copied, unchanged)."""
    T = H.trigger_B()
    sp = TH.TRIG_SPRING
    tang = np.array([-(bg["C0"] - TH.PT)[1], (bg["C0"] - TH.PT)[0]]) / bg["rb"]
    p0 = bg["C0"] + tang * (TH.BOLT["d"] / 2)
    p1 = p0 + tang * (sp["plunger_len"] + sp["channel_len"] + 0.5)
    pm_ = p0 + tang * (sp["plunger_len"] + 0.5)
    WALL_T = 1.2
    tower = unary_union([LineString([tuple(p0), tuple(pm_)]).buffer(sp["plunger_d"] / 2 + 0.05 + WALL_T, cap_style=2),
                         LineString([tuple(pm_), tuple(p1)]).buffer(sp["De"] / 2 + 0.05 + WALL_T, cap_style=2)])
    return unary_union([T, bg["ring"], tower]).buffer(0)


def main():
    bg = TH.bolt_geometry()
    rb = bg["rb"]
    trig = trigger_with_tower(bg)
    Snb = H.sear_vs_nut_B()
    curve = [r for r in TH.sear_spring_curve(Snb) if r.get("leg_deg") is not None]
    s0 = [r for r in curve if r["sear_deg"] == 0.0][0]

    def closing(rate, T0):
        return {r["sear_deg"]: (T0 + rate * (s0["leg_deg"] - r["leg_deg"])) * r["sear_closing_Nmm_per_spring_Nmm"]
                for r in curve}, {r["sear_deg"]: T0 + rate * (s0["leg_deg"] - r["leg_deg"]) for r in curve}

    rate_design = TH.torsion(TH.SEAR_SPRING)["rate_Nmm_per_deg"]
    S2 = dict(TH.SEAR_SPRING, D=4.8)
    t2 = TH.torsion(S2)
    rate_S2 = t2["rate_Nmm_per_deg"]

    # opening push per unit trigger-spring torque is not linear in t (contact moves), so run the balance per spring
    def opening_rows(Frest, k):
        return TH.approach_balance(trig, Snb, lambda t: (Frest + k * rb * math.radians(t)) * rb)

    springs = {"designed_27coil_De3.8": (TH.TRIG_SPRING["F_rest"], 3.04)}
    for n in (25.9, 22.4, 20.0, 19.0, 17.5):
        springs[f"S1_n{n}"] = (465.6 / n, 68.1 / n)
    opening = {k: opening_rows(*v) for k, v in springs.items()}

    def worst(rows, close):
        w = None
        for r in rows:
            c = close.get(r["sear_deg"])
            o = r.get("sear_opening_Nmm")
            if c is None or o is None or o <= 1e-6 or not (-31.0 <= r["sear_deg"] <= -19.0):
                continue
            q = c / o
            if w is None or q < w["ratio"]:
                w = {"ratio": round(q, 3), "sear_deg": r["sear_deg"], "trigger_deg": r["trigger_deg"],
                     "closing_Nmm": round(c, 2), "opening_Nmm": round(o, 2)}
        return w

    sear_springs = {"designed_Di3.0_T0_34.6": (rate_design, 34.6)}
    for T0 in (34.6, 40.0, 45.0, 50.0):
        sear_springs[f"S2_T0_{T0}"] = (rate_S2, T0)
    table = []
    for sk, (rate, T0) in sear_springs.items():
        cl, tq = closing(rate, T0)
        Tmax = max(tq.values())
        sig = TH.sigma_b(Tmax, 1.2, TH.torsion(dict(TH.SEAR_SPRING, D=4.8 if sk.startswith("S2") else 4.2))["Ki"])
        for tk, rows in opening.items():
            w = worst(rows, cl)
            table.append({"sear_spring": sk, "rate_Nmm_per_deg": rate, "T0_latch_Nmm": T0,
                          "closing_at_latch_on_sear_Nmm": round(cl[0.0], 2), "T_max_Nmm": round(Tmax, 1),
                          "sigma_max_MPa": round(sig, 0), "sigma_over_Rm": round(sig / TH.RM[1.2], 3),
                          "trigger_spring": tk, "F_rest_N": round(springs[tk][0], 2),
                          "T_rest_Nmm": round(springs[tk][0] * rb, 1), **(w or {}), "pass_1.5": bool(w and w["ratio"] >= RULE)})
    # S2 latch torque needed for 1.5 at the stiff end of the accepted S1 band (n 17.5), by bisection
    need = {}
    for tk in ("S1_n17.5", "S1_n20.0", "S1_n22.4"):
        lo, hi = 20.0, 80.0
        for _ in range(30):
            mid = (lo + hi) / 2
            if worst(opening[tk], closing(rate_S2, mid)[0])["ratio"] >= RULE:
                hi = mid
            else:
                lo = mid
        need[tk] = round(hi, 2)
    out = {"provenance": "geometry: TRIG-HW design outlines, frictionless contact (trig_hw.approach_balance); spring "
                         "rates assumed (hand formulas); nothing measured",
           "rule": "sear closing >= 1.5 x trigger opening push, sear -31..-19 deg (TRIG-HW sec. 4.2)",
           "bolt_radius_mm": round(rb, 4), "rate_design_Nmm_per_deg": rate_design, "rate_S2_Nmm_per_deg": rate_S2,
           "S2_T0_needed_for_1.5": need, "rows": table}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for r in table:
        print(r["sear_spring"], r["trigger_spring"], r.get("ratio"), r.get("sear_deg"), r.get("closing_Nmm"),
              r.get("opening_Nmm"), r["sigma_max_MPa"], r["sigma_over_Rm"])
    print("need", need)


if __name__ == "__main__":
    main()
