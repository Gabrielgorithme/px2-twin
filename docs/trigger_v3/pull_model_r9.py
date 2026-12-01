"""TRIG-12 rework (audit TRIG-12.1 F3): every R9 figure on file restated with the forces the twin now reports.

No solve: reads pull_model_cases.json (v3 candidate, latched pose, trigger 0). The R9 figures on file were computed
from the legacy evaluator's N_ns / N_st (string arm 8.5, nut-sear friction in the settling sense): the twin's
reported forces before TRIG-12. The forces now reported are the envelope of the held pose (sim.force_envelope): the
largest over the four friction senses and over the pull models while the simulated string seat is not the CAD's. Each
figure is scaled by envelope / legacy of the force that drives it, at its own load and friction (or the worst over
mu when the figure is a worst case): linear for forces, bearing and bond stresses and bending, square root for Hertz.
The figures themselves are hand calcs (`assumed` constants on `simulated` loads) owned by TRIG-02 / TRIG-03 / TRIG-09;
nothing is recomputed here but the load.

    python docs/trigger_v3/pull_model_r9.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (rule, item, value on file, unit, limit, kind ("max" | "min"), driving force, law, load N, mu or "worst", source)
FIGURES = [
    ("R9a", "nose dowel on nut blade, flat land, Hertz", 1879.0, "MPa", 3000.0, "max", "N_ns", "sqrt", 600.0, 0.30,
     "02_profiles.md R9a (designer), review agrees"),
    ("R9a", "nose dowel on nut blade, axis tilt 2-5.6 mrad (upper end)", 4000.0, "MPa", 3000.0, "max", "N_ns", "sqrt",
     600.0, "worst", "05_review.md R9a (handcalc_review.py misalignment)"),
    ("R9a", "tail dowel on trigger blade, flat land, Hertz", 1363.0, "MPa", 3000.0, "max", "N_st", "sqrt", 600.0, "worst",
     "D13 (00_constraints.md), review agrees"),
    ("R9a", "tail dowel on trigger blade, axis tilt (upper end)", 3440.0, "MPa", 3000.0, "max", "N_st", "sqrt", 600.0,
     "worst", "05_review.md R9a"),
    ("R9a", "tail dowel on the R0.1 blade spine, 517 N", 3725.0, "MPa", 3000.0, "max", "N_st", "sqrt", 517.0, 0.30,
     "05_review.md B2 (N_st on the spine at mu 0.30)"),
    ("R9a", "tail dowel on the R0.1 blade spine, 600 N", 4013.0, "MPa", 3000.0, "max", "N_st", "sqrt", 600.0, 0.30,
     "05_review.md B2"),
    ("R9b", "7075 under the nut blade, latched contact (TRIG-03 A2)", 69.0, "MPa", 250.0, "max", "N_ns", "lin", 600.0,
     0.30, "TRIG-03 report (branch task/TRIG-03, in audit)"),
    ("R9b", "7075 under the nut blade tip, end of the release slide (TRIG-03)", 181.3, "MPa", 250.0, "max", "N_ns",
     "lin", 600.0, 0.30, "TRIG-03 report"),
    ("R9b", "nut blade shoulder flat, all the drag, h 0.33 (TRIG-03 A2)", 188.9, "MPa", 250.0, "max", "N_ns", "lin",
     600.0, 0.30, "TRIG-03 report"),
    ("R9b", "7075 under the trigger blade", 37.0, "MPa", 250.0, "max", "N_st", "lin", 600.0, "worst", "02_profiles.md R9b"),
    ("R9b", "sear cheek holes (nose dowel)", 88.0, "MPa", 250.0, "max", "N_ns", "lin", 600.0, "worst", "02_profiles.md R9b"),
    ("R9b", "tail dowel seat", 15.0, "MPa", 250.0, "max", "N_st", "lin", 600.0, "worst", "02_profiles.md R9b"),
    ("R9c", "nut blade bond alone, 600 N (TRIG-03 A2)", 9.35, "MPa", 10.0, "max", "N_ns", "lin", 600.0, 0.30,
     "TRIG-03 report"),
    ("R9c", "nut blade bond alone, 517 N (TRIG-03 A2)", 8.06, "MPa", 10.0, "max", "N_ns", "lin", 517.0, 0.30,
     "TRIG-03 report"),
    ("R9c", "nut blade bond with the walls, gaps 0-0.05 (TRIG-03 A2)", 8.65, "MPa", 10.0, "max", "N_ns", "lin", 600.0,
     0.30, "TRIG-03 report"),
    ("R9c", "trigger blade bond", 4.5, "MPa", 10.0, "max", "N_st", "lin", 600.0, "worst", "05_review.md R9c"),
    ("R9d", "sear cheeks, root bending", 154.0, "MPa", 503.0 / 2.0, "max", "N_ns", "lin", 600.0, "worst",
     "02_profiles.md R9d (review: 149)"),
    ("R9d", "sear centre-plate tail, root bending", 72.0, "MPa", 503.0 / 2.0, "max", "N_st", "lin", 600.0, "worst",
     "02_profiles.md R9d (review: 65)"),
    ("R9d", "trigger hook, root bending", 44.0, "MPa", 503.0 / 2.0, "max", "N_st", "lin", 600.0, "worst",
     "02_profiles.md R9d"),
    ("R9d", "nut catch, root bending", 84.0, "MPa", 503.0 / 2.0, "max", "N_ns", "lin", 600.0, "worst", "02_profiles.md R9d"),
    ("R9d", "sear lock pin (hardened), shear", 215.0, "MPa", None, "max", "N_ns", "lin", 600.0, "worst",
     "05_review.md R9d (no limit in R9d: hardened pin)"),
    ("R9d", "nose cross-dowel bending (hardened)", 305.0, "MPa", None, "max", "N_ns", "lin", 600.0, "worst",
     "02_profiles.md R9d (no limit in R9d: hardened)"),
]


def main() -> None:
    runs = [r for r in json.loads((HERE / "pull_model_cases.json").read_text())["runs"]
            if r["preset"] == "trigger_v3_candidate" and r["string_mode"] == "contact"]
    forces = {}
    for r in runs:
        key = (r["F_string"], r["mu"])
        lm, env, sens = r["latched_models"], r["latched_envelope"], r["latched_senses"]
        forces[key] = {"legacy": {q: lm["legacy"][q] for q in ("N_ns", "N_st")},
                       "pull_contact": {q: lm["statics"][q] for q in ("N_ns", "N_st")},
                       "pull_cad_arm": {q: lm["statics_cad_seat"][q] for q in ("N_ns", "N_st")},
                       "rest_cad_arm": {q: sens["(-1,+1)"]["statics_cad_seat"][q] for q in ("N_ns", "N_st")},
                       "envelope": {q: env[q] for q in ("N_ns", "N_st")},
                       "envelope_from": {q: env[q + "_from"] for q in ("N_ns", "N_st")}}
    print("| load | mu | N_ns: legacy (on file) / pull, contact arm / pull, CAD arm / rest, CAD arm / **envelope** | "
          "N_st: legacy / pull contact / pull CAD / rest CAD / **envelope** | factor N_ns | factor N_st |\n|---|---|---|---|---|---|")
    for (f, mu), v in sorted(forces.items()):
        fn = v["envelope"]["N_ns"] / v["legacy"]["N_ns"]
        fs = v["envelope"]["N_st"] / v["legacy"]["N_st"]
        v["factor"] = {"N_ns": fn, "N_st": fs}
        a = " / ".join(f"{v[k]['N_ns']:.1f}" for k in ("legacy", "pull_contact", "pull_cad_arm", "rest_cad_arm"))
        b = " / ".join(f"{v[k]['N_st']:.1f}" for k in ("legacy", "pull_contact", "pull_cad_arm", "rest_cad_arm"))
        print(f"| {f:.0f} | {mu} | {a} / **{v['envelope']['N_ns']:.1f}** | {b} / **{v['envelope']['N_st']:.1f}** | "
              f"{fn:.4f} | {fs:.4f} |")
    worst = {}
    for f in (517.0, 600.0):
        for q in ("N_ns", "N_st"):
            leg = max(v["legacy"][q] for (ff, mu), v in forces.items() if ff == f)
            env = max(v["envelope"][q] for (ff, mu), v in forces.items() if ff == f)
            worst[(f, q)] = env / leg
    print("\nworst-over-mu factors:", {f"{k[0]:.0f} {k[1]}": round(v, 4) for k, v in worst.items()})

    rows = []
    print("\n| rule | item | on file | basis | factor on the force | restated | limit | verdict | source |\n|---|---|---|---|---|---|---|---|---|")
    for rule, item, val, unit, lim, kind, q, law, f, mu, src in FIGURES:
        k = worst[(f, q)] if mu == "worst" else forces[(f, mu)]["factor"][q]
        new = val * (math.sqrt(k) if law == "sqrt" else k)
        if lim is None:
            verdict = "no limit in R9"
        else:
            verdict = ("PASS" if new <= lim else "FAIL") + (" (was FAIL)" if val > lim else "")
        basis = f"{q} {f:.0f} N mu {mu}" + (" (sqrt)" if law == "sqrt" else "")
        rows.append({"rule": rule, "item": item, "on_file": val, "unit": unit, "basis": basis, "factor": round(k, 4),
                     "restated": round(new, 2), "limit": lim, "verdict": verdict, "source": src})
        print(f"| {rule} | {item} | {val:g} | {basis} | {k:.3f} | **{new:.4g}** | {'' if lim is None else f'{lim:g}'} | {verdict} | {src} |")
    out = {"provenance": "forces simulated (2D latch twin, v3 candidate, latched pose); figures on file are hand calcs "
                         "with assumed constants; restated = on file x force factor",
           "forces": {f"{f:.0f}_{mu}": v for (f, mu), v in forces.items()},
           "worst_over_mu_factor": {f"{k[0]:.0f}_{k[1]}": v for k, v in worst.items()}, "rows": rows}
    (HERE / "pull_model_r9.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
