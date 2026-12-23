"""TWIN-HONEST: the best-estimate bolt speed of p2_sized for each bolt, with the cam's needle bearing.

SHOT-FLEX's loss model (BAL-11's four losses, docs/ballistics/shot_flex/flex.py setup) on today's build, once with its old
plain-pin axle friction (mu 0.15) and once with the HK0608 needle bearing (mu 0.0025 on the needles' 3 mm radius, the value of
shot_dynamics/free_tip.py, assumed). The terms no model has (SHOT-FLEX section 3, assumed, scaled by bolt mass) come off
afterwards. Simulated on assumed inputs; nothing measured.

    python -m docs.ballistics.best_speed.study      -> docs/ballistics/best_speed/runs.json and data/twin/bolt_best_estimate.json
    python -m docs.ballistics.best_speed.study --post     (from runs.json, no runs)

A run already in runs.json is kept, not solved again.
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
EAS = (75.0, 158.9, EA_NOM, EA_STIFF, 300.0, 1200.0)  # every cord stiffness the page offers for p2_sized (service.ea_allowed)
UPPER = "upper estimate (BAL-03, the page's shot)"
MU = {"needle": 0.0025, "plain_pin": 0.15}
# SHOT-FLEX section 3: losses nothing simulates (assumed), at 154 gr; x 0.6 at 250 gr, x 0.35 at 400 gr (assumed), linear between
MISSING_BEST, MISSING_WORST = 0.045, 0.120
SCALE = ((154.0, 1.0), (250.0, 0.6), (400.0, 0.35))


def missing_scale(gr: float) -> float:
    for (a, fa), (b, fb) in zip(SCALE, SCALE[1:]):
        if a <= gr <= b:
            return fa + (gr - a) / (b - a) * (fb - fa)
    raise ValueError(gr)


def run(rows: list[dict]) -> list[dict]:
    """The runs missing from ``rows``, added to them: per EA and bolt the needle-bearing losses and the page's own shot."""
    sys.path.insert(0, str(REPO / "docs" / "ballistics" / "shot_flex"))
    import flex
    import study as sf

    rows, have = list(rows), {(r["bolt_gr"], r["ea_kN"], r["axle"]) for r in rows}
    e = flex.context()["e_shot"]
    if any(abs(r["E_shot_J"] - e) > 1e-6 for r in rows):
        raise SystemExit("runs.json was solved at another shot energy: move it to _archive and solve everything again")
    for ea in EAS:
        for gr in BOLTS:
            for name, mu in (*MU.items(), (UPPER, 0.0)):
                if (gr, ea, name) in have or (name == "plain_pin" and ea != EA_NOM):
                    continue
                r = sf._run(dict(tag="bal03", gr=gr, ea=ea) if name == UPPER else
                            dict(tag="cfg", name="all", gr=gr, ea=ea, opts=dict(sf.CONFIGS["all"], axle_mu=mu)))
                rows.append({"bolt_gr": gr, "ea_kN": ea, "axle": name, "axle_mu": mu, "E_shot_J": e, "eta": r["eff"],
                             "KE_J": r["ke"], "v_mps": r["v"], "energy_residual_max_J": r["res"]})
                print(json.dumps({**rows[-1], "secs": round(r["secs"], 1)}), flush=True)
    return rows


def post(rows: list[dict]) -> dict:
    """Per cord EA and bolt, what comes off the page's own (upper) efficiency at that EA."""
    eta = {(r["bolt_gr"], r["ea_kN"], r["axle"]): r["eta"] for r in rows}
    by_ea: dict[str, dict] = {}
    for ea in EAS:
        for gr in BOLTS:
            s, need, up = missing_scale(gr), eta[gr, ea, "needle"], eta[gr, ea, UPPER]
            high = eta[gr, EA_STIFF, "needle"] if ea == EA_NOM else need
            by_ea.setdefault(f"{ea:g}", {})[f"{gr:g}"] = {
                "eta_upper": round(up, 5), "loss_simulated": round(up - need, 5), "loss_missing_assumed": round(MISSING_BEST * s, 5),
                "loss": round(up - need + MISSING_BEST * s, 5), "loss_low": round(up - need + MISSING_WORST * s, 5),
                "loss_high": round(up - high, 5)}
    return {
        "task": "TWIN-HONEST", "build": "p2_sized", "label": "assumed",
        "method": ("best = the upper estimate at this cord EA, less SHOT-FLEX's four simulated losses solved at the same EA (limb "
                   "modes, string mass, axle friction, hysteresis) and the losses no model has (0.045 at 154 gr, assumed, smaller "
                   "for heavier bolts); low = those at their worst (0.120); high = none of those; at the build's own EA 222.5 kN "
                   "the high end also takes the stiffest cord of its band (270.2 kN)"),
        "axle": "HK0608 needle bearing, friction 0.0025 (assumed, shot_dynamics/free_tip.py); SHOT-FLEX had a plain pin, 0.15",
        "source": "docs/ballistics/best_speed/runs.json; docs/handoffs/SHOT-FLEX.md section 3",
        "ea_kN": by_ea,
    }


def main() -> None:
    p = HERE / "runs.json"
    old = json.loads(p.read_text(encoding="utf-8"))["rows"] if p.exists() else []
    if "--post" not in sys.argv:
        p.write_text(json.dumps({"note": "simulated on assumed inputs; p2_sized, limb E 35", "rows": run(old)}, indent=1) + "\n",
                     encoding="utf-8", newline="\n")
    OUT.write_text(json.dumps(post(json.loads(p.read_text(encoding="utf-8"))["rows"]), indent=1) + "\n", encoding="utf-8", newline="\n")
    print(OUT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
