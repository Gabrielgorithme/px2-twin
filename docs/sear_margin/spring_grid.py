"""SEAR-MARGIN: cocking balance (worst corner) vs pin D position and leg S1 length, SEAR-CAD spring_s18.check unchanged,
the leg tracked on the sear's +y cheek (as spring_leg.py). Kept only: shortest leg reaching the room end -48.5 deg, coil
to every neighbour >= 0.2 mm, pin D hole wall >= 1.0 mm.
    python docs/sear_margin/spring_grid.py  -> docs/sear_margin/spring_grid.json
Labels: spring data assumed, geometry simulated (2D), as SEAR-CAD.
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.argv = sys.argv[:1]
import spring_leg as SL  # noqa: E402  (sets the +y cheek outline for the leg)

rows = []
for dx in (-0.25, 0.0, 0.25):
    for dz in (-0.25, 0.0, 0.25):
        pin = (-210.5 + dx, 12.25 + dz)
        for L in (9.0, 9.2, 9.4, 9.6, 9.8):
            r = SL.S.check(pin, L, SL.E, SL.inner)
            row = {"pin": list(pin), "L": L, "nominal": r["nominal"]["balance"], "worst": r["worst_balance"]["balance"],
                   "reach": r["shortest_reach_deg"], "coil_min": min(r["coil_clear"].values()), "coil_clear": r["coil_clear"],
                   "wall": r["hole_wall_to_outline"], "sigma_over_Rm": r["max_sigma_over_Rm"]}
            row["ok"] = row["reach"] <= -48.5 and row["coil_min"] >= 0.2 and row["wall"] >= 1.0 and row["worst"] >= 1.5
            rows.append(row)
            print(pin, L, row["nominal"], row["worst"], row["reach"], round(row["coil_min"], 3), row["wall"], row["ok"], flush=True)
            (HERE / "spring_grid.json").write_text(json.dumps({"_labels": __doc__.split("Labels: ")[1].strip(), "rows": rows}, indent=1) + "\n",
                                       encoding="utf-8", newline="\n")
