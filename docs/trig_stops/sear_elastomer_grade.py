"""TRIG-STOPS session 3: which elastomer stiffness the stepped-lobe sear sleeve needs (handoff Next steps 3).

The lead (sear_stepped_lobe.json, variant OD6.5_w7.7_wire7.0_d1.3: Ø3 dowel + OD 6.5 sleeve, 7.7 mm in two pieces,
first contact -33.975 deg on a 5.562 mm arm, leg reach -49.0 deg) is at strain 0.48 at 408 N in TPU 95A (E_c 60),
over the 0.40 long-life value. Here the same design energies (release model envelope x EA 160 kN factor, taken as
they are: a stiffer sleeve barely changes the sear's impact energy) go through stop_designs.solve_sleeve for a range of
nominal compressive moduli E_c, each with TPU 95A's relative band (40/60 .. 90/60 of nominal):
  - nominal strain (long life <= 0.40 at 408 N; never above 0.60 at 600 N on the soft end of the band);
  - pin bending at the stiff end of the band against the hardened dowel's 743 MPa (TRIG-STOPS §2, at 408 N);
  - deepest sear angle at the soft end against the leg's reach (>= 1 deg margin at 600 N).
And the limits: the E_c that brings 408 N to 0.40 strain, the nominal E_c where the stiff-end pin reaches 743 MPa
(window with TPU 95A's band) and the E_c where the pin itself reaches 743 MPa (window once the modulus is measured).
    python docs/trig_stops/sear_elastomer_grade.py   -> docs/trig_stops/sear_elastomer_grade.json   (seconds)
Labels: energies and geometry simulated; elastomer data (modulus, band, strain limits) assumed.
"""
import json
import math
import sys
from pathlib import Path

from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stop_designs as SD  # noqa: E402

VARIANT = "OD6.5_w7.7_wire7.0_d1.3"
BAND = (40.0 / 60.0, 90.0 / 60.0)          # TPU 95A's band relative to its nominal 60 MPa
PIN_LIMIT = 743.0                           # hardened Ø3 dowel, as used for the stops in this task
STRAIN_LONG, STRAIN_MAX, MARGIN_DEG = 0.40, 0.60, 1.0
E_LIST = (60.0, 75.0, 90.0, 95.0, 100.0, 110.0, 120.0, 150.0)


def load():
    v = json.loads((HERE / "sear_stepped_lobe.json").read_text(encoding="utf-8"))["variants"][VARIANT]
    sp = v["spec"]
    SD.STOPS["sear"] = {"a": sp["a"], "w": sp["w"], "R_part": sp["R_part"]}
    return v, {F: d["E_design_J"] for F, d in v["design"].items()}


def row(v, Ed, E_nom):
    sp = v["spec"]
    nom = SD.solve_sleeve(Ed, sp["d_pin"], sp["d_sleeve"], "TPU95A", "sear", E_c=E_nom)
    lo = SD.solve_sleeve(Ed, sp["d_pin"], sp["d_sleeve"], "TPU95A", "sear", E_c=E_nom * BAND[0])
    hi = SD.solve_sleeve(Ed, sp["d_pin"], sp["d_sleeve"], "TPU95A", "sear", E_c=E_nom * BAND[1])
    dmax = lo["delta_layer_mm"] + lo["F_N"] / SD.k_bend(sp["d_pin"], sp["a"], sp["w"])
    deep = -v["a_open_deg"] + math.degrees(dmax / v["contact_arm_mm"])
    return {"strain": round(nom["strain"], 3), "strain_band": [round(hi["strain"], 3), round(lo["strain"], 3)],
            "F_N": round(nom["F_N"], 1), "pin_MPa": round(nom["pin_bending_MPa"], 1),
            "pin_MPa_band_max": round(hi["pin_bending_MPa"], 1), "deepest_deg_soft_end": round(deep, 2),
            "margin_to_leg_reach_deg": round(-v["leg_reach_deg"] - deep, 2)}


def main():
    v, Ed = load()
    out = {"_labels": "energies and geometry simulated (sear_stepped_lobe.json); elastomer data assumed",
           "variant": VARIANT, "design_energy_J": Ed, "band_rel": BAND, "pin_limit_MPa": PIN_LIMIT,
           "leg_reach_deg": v["leg_reach_deg"], "sweep": {}}
    for E in E_LIST:
        out["sweep"][str(E)] = {F: row(v, e, E) for F, e in Ed.items()}
        r = out["sweep"][str(E)]
        print(E, {F: (x["strain"], x["pin_MPa"], x["pin_MPa_band_max"], x["deepest_deg_soft_end"]) for F, x in r.items()},
              flush=True)
    e408 = Ed["408.0"]
    sp = v["spec"]
    strain = lambda E, e: SD.solve_sleeve(e, sp["d_pin"], sp["d_sleeve"], "TPU95A", "sear", E_c=E)["strain"]
    pin = lambda E, e: SD.solve_sleeve(e, sp["d_pin"], sp["d_sleeve"], "TPU95A", "sear", E_c=E)["pin_bending_MPa"]
    E_long = brentq(lambda E: strain(E, e408) - STRAIN_LONG, 10.0, 2000.0)
    E_pin = brentq(lambda E: pin(E * BAND[1], e408) - PIN_LIMIT, 10.0, 2000.0)
    E_pin_meas = brentq(lambda E: pin(E, e408) - PIN_LIMIT, 10.0, 2000.0)   # modulus measured: no band
    out["E_c_for_long_life_at_408_MPa"] = round(E_long, 1)
    out["at_E_long"] = {F: row(v, e, E_long) for F, e in Ed.items()}
    out["E_c_where_stiff_end_pin_reaches_743_at_408_MPa"] = round(E_pin, 1)
    out["window_nominal_E_c_MPa"] = [round(E_long, 1), round(E_pin, 1)] if E_long <= E_pin else None
    out["window_measured_E_c_MPa"] = [round(E_long, 1), round(E_pin_meas, 1)] if E_long <= E_pin_meas else None
    # the 0.60 maximum at 600 N on the soft end of the band, for TPU 95A as assumed (E_c 60)
    out["TPU95A_600N_soft_end_strain"] = out["sweep"]["60.0"]["600.0"]["strain_band"][1]
    print("E for 0.40 at 408 N", round(E_long, 1), out["at_E_long"]["408.0"], "E where band-max pin hits 743",
          round(E_pin, 1), "measured", round(E_pin_meas, 1), "95A 600 N soft end", out["TPU95A_600N_soft_end_strain"],
          flush=True)
    (HERE / "sear_elastomer_grade.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
