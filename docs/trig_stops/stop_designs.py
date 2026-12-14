"""TRIG-STOPS: compare makeable open-stop designs for the release impact (energy method, checked against the
dynamic model's linear-stop sweep: peak force = sqrt(2 E k) to 1 %).

Each stop is a pin through both plate stacks (simply supported at the plates, half span a), loaded over the part's
width w (nut 6.625 at the nut stop, sear 10.5 at the sear stop: TRIG-HW §5 pin model). Force-deflection laws:
  hard pin      linear, pin bending (centred partial load) in series with steel line contact (Hertz)
  sleeve        Winkler layer: a soft wall t on the pin, pressed by the part: F = C delta^1.5,
                C = 4/3 E_c L sqrt(2 R_o) / t (contact width grows as 2 sqrt(2 R_o delta)), in series with pin bending
Energies: the release model's envelopes (docs/trig_stops/release_model.json), per stop and per load case.
    python docs/trig_stops/stop_designs.py   -> docs/trig_stops/stop_designs.json
Labels: energies simulated (release model), material data assumed (sources in MATERIALS), geometry simulated.
"""
import json
import math
from pathlib import Path

from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
RM = json.loads((HERE / "release_model.json").read_text(encoding="utf-8"))

E_STEEL, NU = 210000.0, 0.3
MATERIALS = {
    "dowel_hardened": {"Rm": 1300.0, "Se_1e6": 520.0, "_label": "assumed: ISO 8734 through-hardened, Rm ~1300 MPa (DESIGN_LOCK 4); Se 0.5 Rm x 0.8 size/surface"},
    "TPU95A": {"E_c": 60.0, "E_band": [40.0, 90.0], "strain_long_life": 0.40, "strain_max": 0.60, "restitution": 0.5,
               "_label": "assumed: printed TPU 95A, compressive modulus 40-90 MPa (60 nominal); long life at <= 40 % "
                         "local compressive strain, never above 60 %; restitution about 0.5 (high hysteresis)"},
    "TPU85A": {"E_c": 25.0, "E_band": [15.0, 35.0], "strain_long_life": 0.40, "strain_max": 0.60, "restitution": 0.4,
               "_label": "assumed: printed TPU 85A"},
    "POM": {"E_c": 2800.0, "E_band": [2500.0, 3100.0], "sigma_c_yield": 100.0, "restitution": 0.7,
            "_label": "assumed: POM-C, E 2.8 GPa, compressive yield ~100 MPa (datasheet order)"},
}
STOPS = {"nut": {"a": 4.0, "w": 6.625, "R_part": 5.0}, "sear": {"a": 6.0, "w": 10.5, "R_part": 6.0}}


def energies():
    """Design energy per stop and load (J): envelope of the bow-model cases (bolts 0/154/400 gr, contact zeta 0 and
    0.05) times the EA 160 kN factor from the sensitivity (string softer than the nominal 300 kN)."""
    out = {}
    sens = {(r["F0_N"], r["what"]): r for r in RM["sensitivity"]}
    for F0 in (331.0, 408.0, 600.0):
        cs = [c for c in RM["cases"] if c["F0_N"] == F0 and c["model"] == "bow"]
        Fs = 331.0 if F0 == 408.0 else F0
        f_nut = max(1.0, sens[(Fs, "k_str EA 160 kN")]["nut_E_J"] / sens[(Fs, "base")]["nut_E_J"])
        f_sear = max(1.0, sens[(Fs, "k_str EA 160 kN")]["sear_E_J"] / sens[(Fs, "base")]["sear_E_J"])
        n = max(c["nut_E_J"] or 0.0 for c in cs)
        s = max(c["sear_E_J"] or 0.0 for c in cs)
        rig = [c for c in RM["cases"] if c["F0_N"] == F0 and c["model"] == "rigid"][0]
        out[F0] = {"nut_env_J": n, "sear_env_J": s, "nut_design_J": n * f_nut, "sear_design_J": s * f_sear,
                   "EA160_factor": {"nut": f_nut, "sear": f_sear},
                   "rigid_bound_J": {"nut": rig["nut_E_J"], "sear": rig["sear_E_J"]}}
    return out


def k_bend(d, a, w):
    I = math.pi * d ** 4 / 64
    L = 2 * a
    return 384 * E_STEEL * I / (8 * L ** 3 - 4 * L * w ** 2 + w ** 3)      # N/mm, centred partial uniform load


def delta_contact(F, L, R1, R2):
    """Steel-steel line contact approach (Johnson, two cylinders), mm."""
    Es = E_STEEL / (2 * (1 - NU ** 2))
    Rr = 1 / (1 / R1 + 1 / R2)
    b = math.sqrt(4 * F / L * Rr / (math.pi * Es))
    return 2 * F / L * (1 - NU ** 2) / (math.pi * E_STEEL) * (2 * math.log(4 * R1 / b) + 2 * math.log(4 * R2 / b) - 2) / 2, b


def hertz_p(F, L, R1, R2):
    Es = E_STEEL / (2 * (1 - NU ** 2))
    Rr = 1 / (1 / R1 + 1 / R2)
    return math.sqrt(F / L * Es / (math.pi * Rr))


def solve_hard(E_J, d, stop):
    a, w, Rp = STOPS[stop]["a"], STOPS[stop]["w"], STOPS[stop]["R_part"]
    kb = k_bend(d, a, w)

    def energy(F):  # integrate the series law numerically (contact is mildly non-linear)
        n = 200
        e = 0.0
        prev = 0.0
        for i in range(1, n + 1):
            f = F * i / n
            dl = f / kb + delta_contact(f, w, d / 2, Rp)[0]
            e += 0.5 * (f + F * (i - 1) / n) * (dl - prev)
            prev = dl
        return e / 1000.0
    F = brentq(lambda f: energy(f) - E_J, 1.0, 2e5)
    M = F / 2 * (a - w / 4)
    sig = M / (math.pi * d ** 3 / 32)
    return {"F_N": F, "pin_bending_MPa": sig, "k_bend_N_per_m": kb * 1e3,
            "contact_p_MPa": hertz_p(F, w, d / 2, Rp), "delta_mm": F / kb + delta_contact(F, w, d / 2, Rp)[0]}


def solve_sleeve(E_J, d_pin, d_out, mat, stop, E_c=None):
    a, w = STOPS[stop]["a"], STOPS[stop]["w"]
    m = MATERIALS[mat]
    Ec = E_c or m["E_c"]
    t = (d_out - d_pin) / 2
    Ro = d_out / 2
    C = 4.0 / 3.0 * Ec * w * math.sqrt(2 * Ro) / t
    kb = k_bend(d_pin, a, w)
    # energy in the layer + pin bending (series): E = 2/5 C d^2.5 + F^2 / (2 kb), F = C d^1.5
    f = lambda dl: (0.4 * C * dl ** 2.5 + (C * dl ** 1.5) ** 2 / (2 * kb)) / 1000.0 - E_J
    dl = brentq(f, 1e-6, 50.0)
    F = C * dl ** 1.5
    bw = 2 * math.sqrt(2 * Ro * dl)
    M = F / 2 * (a - w / 4)
    return {"F_N": F, "delta_layer_mm": dl, "strain": dl / t, "contact_width_mm": bw, "mean_pressure_MPa": F / (bw * w),
            "pin_bending_MPa": M / (math.pi * d_pin ** 3 / 32), "C": C, "wall_mm": t,
            "rebound_J": E_J * m["restitution"] ** 2}


def main():
    En = energies()
    out = {"energies": {str(k): v for k, v in En.items()}, "materials": MATERIALS, "stops": STOPS, "designs": {}}
    designs = {
        "A_hard_d2_today": ("hard", 2.0),
        "B_hard_d4_moved": ("hard", 4.0),
        "C_TPU95A_on_d3_OD7": ("sleeve", 3.0, 7.0, "TPU95A"),
        "C2_TPU95A_on_d3_OD6": ("sleeve", 3.0, 6.0, "TPU95A"),
        "C3_TPU95A_on_d2_OD5": ("sleeve", 2.0, 5.0, "TPU95A"),
        "D_TPU85A_on_d3_OD7": ("sleeve", 3.0, 7.0, "TPU85A"),
        "E_POM_on_d3_OD7": ("sleeve", 3.0, 7.0, "POM"),
    }
    for name, spec in designs.items():
        rows = {}
        for F0, e in En.items():
            for stop in ("nut", "sear"):
                E_J = e[f"{stop}_design_J"]
                if spec[0] == "hard":
                    r = solve_hard(E_J, spec[1], stop)
                else:
                    r = solve_sleeve(E_J, spec[1], spec[2], spec[3], stop)
                    lo, hi = MATERIALS[spec[3]]["E_band"]
                    r["band_E_c"] = {"strain": [solve_sleeve(E_J, spec[1], spec[2], spec[3], stop, E_c=hi)["strain"],
                                                solve_sleeve(E_J, spec[1], spec[2], spec[3], stop, E_c=lo)["strain"]],
                                     "F_N": [solve_sleeve(E_J, spec[1], spec[2], spec[3], stop, E_c=lo)["F_N"],
                                             solve_sleeve(E_J, spec[1], spec[2], spec[3], stop, E_c=hi)["F_N"]]}
                    # sleeve worn through / left out: the bare pin takes the same energy
                    r["omitted"] = solve_hard(E_J, spec[1], stop)
                r["E_J"] = E_J
                rows[f"{int(F0)}_{stop}"] = r
        out["designs"][name] = {"spec": list(spec), "rows": rows}
    (HERE / "stop_designs.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    for F0, e in En.items():
        print(F0, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in e.items()})
    for name, d in out["designs"].items():
        for k, r in d["rows"].items():
            extra = ""
            if "strain" in r:
                extra = "strain %.2f (%.2f-%.2f) p %.0f MPa rebound %.3f J | omitted F %.0f N sig %.0f" % (
                    r["strain"], *r["band_E_c"]["strain"], r["mean_pressure_MPa"], r["rebound_J"], r["omitted"]["F_N"],
                    r["omitted"]["pin_bending_MPa"])
            else:
                extra = "contact p %.0f MPa" % r["contact_p_MPa"]
            print("%-22s %-9s E %.3f F %6.0f N sig %5.0f MPa  %s" % (name, k, r["E_J"], r["F_N"], r["pin_bending_MPa"], extra))


if __name__ == "__main__":
    main()
