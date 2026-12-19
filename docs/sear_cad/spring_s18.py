"""SEAR-CAD session 18: the stiffer stock spring from the moved coil. Stock d 1.4 x OD 7 x 3 turns, 180 deg legs
(Amazon.fr listing B0CZYLVJ4M: '10pcs, fil 1,4 mm, diamètre extérieur 7-20 mm, 180/120/90/60 degrés, 3 tours';
variant 1.4 x 7 x 3 x 180 assumed from the title, not read on the page: Amazon refused automated reads 12-19).
Wire model: sear_session4 (track the S1 leg on the sear from the coil axis; coil seated on the Ø3 pin, axis
(Di - 3)/2 off it along the legs' push, 258.4 deg). Acceptance as today: latch closing inside today's band
(the kitchen-scale band 0.71-0.80 kg at 7.0 mm on today's spring = latch closing 39.16-43.1 N mm, TRIG-REVIEW-CHK),
cocking balance >= 1.5 (TRIG-HW 4.2), wire <= 0.58 Rm, the shortest leg reaching past the room end (-48.5 deg).
Checked over rate x0.9 / x1.1 (stock tolerance, assumed) and leg L +- 0.1.
Also: the OD 7 coil and the new Ø3 hole against the trigger and nut sweeps, pin C, the Tensioner (>= 0.2, Run 1's coil
rule) and the plate wall round the hole (>= 1.0 to the outline; the outline only: the footprints carry no small holes).
    python docs/sear_cad/spring_s18.py  -> docs/sear_cad/spring_s18.json
Labels: spring data assumed (E 206 GPa, Rm 2100 MPa for 1.4 mm 65Mn / DH, rate from the coil formula); geometry simulated
(2D: Run 1 environment, plates read back 12-19).
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in ("docs/sear_cad", "docs/trig_stops", "docs/trigger_hw", "docs/sear_chk", "docs/trig_stops2"):
    sys.path.insert(0, str(ROOT / p))
from shapely.geometry import Point, Polygon  # noqa: E402
import pind_s15 as P  # noqa: E402
import sear_session4 as S4  # noqa: E402

SP = {"d": 1.4, "D": 5.6, "n": 3.0, "Rm": 2100.0}
U = (math.cos(math.radians(258.4)), math.sin(math.radians(258.4)))
LATCH_BAND = (39.16, 43.1)
PIN_DIA = 3.0          # pin D: ISO 8734 3 m6 today; 4.0 (ISO 8734 4 m6) centres the OD 7 coil (Di 4.2)


def axis(pin, sp=SP):
    off = (sp["D"] - sp["d"] - PIN_DIA) / 2
    return (pin[0] + off * U[0], pin[1] + off * U[1])


def check(pin, L, E, inner):
    pd = axis(pin)
    coil = Point(pd).buffer((SP["D"] + SP["d"]) / 2, 64)
    r = {"pin_dia": PIN_DIA, "pin_D": list(pin), "move_mm": round(math.hypot(pin[0] - P.PIN_D0[0], pin[1] - P.PIN_D0[1]), 2),
         "coil_axis": [round(v, 3) for v in pd], "L": L,
         "coil_clear": {k: round(coil.distance(E[k]), 3) for k in ("trigger_sweep", "pin_C", "tensioner", "nut_sweep", "sear_sweep")},
         "hole_wall_to_outline": round(inner.exterior.distance(Point(pin)) - PIN_DIA / 2, 2), "cases": {}}
    worst = None
    for dL in (-0.1, 0.0, 0.1):
        rows = S4.track(L + dL, pd)
        s0 = next(x for x in rows if x["sear_deg"] == 0.0)
        for kr in (0.9, 1.0, 1.1):
            sp = dict(SP, d=SP["d"] * kr ** 0.25)          # rate x kr through the wire (stress follows)
            for Tl in LATCH_BAND:
                f, _ = S4.tune(sp, rows, Tl / s0["ratio"])
                key = "L%+.1f_rate%.1f_latch%.1f" % (dL, kr, Tl)
                c = {"balance": f["cocking_worst"][1], "sigma_over_Rm": f["sigma_over_Rm"], "reach_deg": f["reach_deg"],
                     "rate": f["rate_Nmm_per_deg"], "T0": f["T0_Nmm"], "free_included_deg": f["free_included_deg"],
                     "installed_included_deg": f["installed_included_deg"]}
                r["cases"][key] = c
                if worst is None or c["balance"] < worst[1]["balance"]:
                    worst = (key, c)
    r["nominal"] = r["cases"]["L+0.0_rate1.0_latch39.2"]
    r["worst_balance"] = {"case": worst[0], **worst[1]}
    r["max_sigma_over_Rm"] = max(c["sigma_over_Rm"] for c in r["cases"].values())
    r["shortest_reach_deg"] = max(c["reach_deg"] for c in r["cases"].values())
    return r


def main(picks, tag=""):
    E, SC = P.env()
    inner = None
    for g in P.plates().values():
        sh = Polygon(g.exterior.coords)
        inner = sh if inner is None else inner.intersection(sh)
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "spring": SP, "picks": []}
    for pin, L in picks:
        r = check(pin, L, E, inner)
        out["picks"].append(r)
        print(json.dumps({k: r[k] for k in ("pin_D", "move_mm", "L", "coil_clear", "hole_wall_to_outline", "nominal",
                                            "worst_balance", "max_sigma_over_Rm", "shortest_reach_deg")}), flush=True)
    (HERE / f"spring_s18{tag}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__" and sys.argv[1:2] == ["d4"]:
    PIN_DIA = 4.0
    main([((-211.0, 11.75), 9.8), ((-211.0, 12.0), 9.9), ((-210.75, 11.75), 9.6), ((-211.25, 12.0), 10.0),
          ((-211.25, 11.75), 10.0), ((-210.75, 12.0), 9.7)], tag="_d4")
elif __name__ == "__main__":
    main([((-210.5, 12.25), 9.4), ((-210.5, 12.5), 9.5), ((-210.75, 12.5), 9.7), ((-210.25, 12.25), 9.3),
          ((-210.25, 12.5), 9.4), ((-210.5, 12.0), 9.3)])
