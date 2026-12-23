"""TWIN-HONEST: the best-estimate bolt speed of p2_sized for each bolt, with the cam's needle bearing.

SHOT-FLEX's loss model (BAL-11's four losses, docs/ballistics/shot_flex/flex.py setup) on today's build, once with its old
plain-pin axle friction (mu 0.15) and once with the HK0608 needle bearing (mu 0.0025 on the needles' 3 mm radius, the value of
shot_dynamics/free_tip.py, assumed). The terms no model has (SHOT-FLEX section 3, assumed, scaled by bolt mass) come off
afterwards. Simulated on assumed inputs; nothing measured.

    python -m docs.ballistics.best_speed.study      -> docs/ballistics/best_speed/runs.json and data/twin/bolt_best_estimate.json
    python -m docs.ballistics.best_speed.study --post     (from runs.json, no runs)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = REPO / "data" / "twin" / "bolt_best_estimate.json"
BOLTS = (154.0, 190.0, 250.0, 400.0)
EA_NOM, EA_STIFF = 222.5, 270.2
MU = {"needle": 0.0025, "plain_pin": 0.15}
# SHOT-FLEX section 3: losses nothing simulates (assumed), at 154 gr; x 0.6 at 250 gr, x 0.35 at 400 gr (assumed), linear between
MISSING_BEST, MISSING_WORST = 0.045, 0.120
SCALE = ((154.0, 1.0), (250.0, 0.6), (400.0, 0.35))


def missing_scale(gr: float) -> float:
    for (a, fa), (b, fb) in zip(SCALE, SCALE[1:]):
        if a <= gr <= b:
            return fa + (gr - a) / (b - a) * (fb - fa)
    raise ValueError(gr)


def run() -> list[dict]:
    sys.path.insert(0, str(REPO / "docs" / "ballistics" / "shot_flex"))
    import flex
    import study as sf

    rows = []
    e = flex.context()["e_shot"]
    for ea in (EA_NOM, EA_STIFF):
        for gr in BOLTS:
            for name, mu in MU.items():
                if ea != EA_NOM and name != "needle":
                    continue
                r = sf._run(dict(tag="cfg", name="all", gr=gr, ea=ea, opts=dict(sf.CONFIGS["all"], axle_mu=mu)))
                rows.append({"bolt_gr": gr, "ea_kN": ea, "axle": name, "axle_mu": mu, "E_shot_J": e,
                             "eta": r["eff"], "KE_J": r["ke"], "v_mps": r["v"]})
                print(json.dumps(rows[-1]), flush=True)
            if ea == EA_NOM:
                r = sf._run(dict(tag="bal03", gr=gr, ea=ea))
                rows.append({"bolt_gr": gr, "ea_kN": ea, "axle": "upper estimate (BAL-03, the page's shot)", "axle_mu": 0.0,
                             "E_shot_J": e, "eta": r["eff"], "KE_J": r["ke"], "v_mps": r["v"]})
                print(json.dumps(rows[-1]), flush=True)
    return rows


def post(rows: list[dict]) -> dict:
    eta = {(r["bolt_gr"], r["ea_kN"], r["axle"]): r["eta"] for r in rows}
    bolts = {}
    for gr in BOLTS:
        s, nom = missing_scale(gr), eta[gr, EA_NOM, "needle"]
        bolts[f"{gr:g}"] = {"eta": round(nom - MISSING_BEST * s, 4), "eta_low": round(nom - MISSING_WORST * s, 4),
                            "eta_high": round(eta[gr, EA_STIFF, "needle"], 4), "eta_simulated_losses": round(nom, 4),
                            "eta_missing_assumed": round(MISSING_BEST * s, 4)}
    return {
        "task": "TWIN-HONEST", "build": "p2_sized", "label": "assumed",
        "method": ("best = the shot with SHOT-FLEX's four simulated losses (limb modes, string mass, axle friction, hysteresis) at "
                   "cord EA 222.5 kN, less the losses no model has (0.045 at 154 gr, assumed, smaller for heavier bolts); low = those "
                   "losses at their worst (0.120); high = none of them, on the stiffest cord (EA 270.2 kN)"),
        "axle": "HK0608 needle bearing, friction 0.0025 (assumed, shot_dynamics/free_tip.py); SHOT-FLEX had a plain pin, 0.15",
        "source": "docs/ballistics/best_speed/runs.json; docs/handoffs/SHOT-FLEX.md section 3",
        "bolts": bolts,
    }


def main() -> None:
    p = HERE / "runs.json"
    if "--post" not in sys.argv:
        p.write_text(json.dumps({"note": "simulated on assumed inputs; p2_sized, limb E 35", "rows": run()}, indent=1) + "\n",
                     encoding="utf-8", newline="\n")
    OUT.write_text(json.dumps(post(json.loads(p.read_text(encoding="utf-8"))["rows"]), indent=1) + "\n", encoding="utf-8", newline="\n")
    print(OUT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
