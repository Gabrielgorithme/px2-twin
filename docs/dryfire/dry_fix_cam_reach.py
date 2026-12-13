"""DRY-FIX continuation 2: can the 7075 cam reach no yield in an unstopped dry fire within Gabriel's tools?

Per spot: the stress at the four judging corners (dry_fix_unstopped.json, p1 superposed, simulated), the factor it
needs (vm / 503), and the most generous factor the levers in reach can give (`assumed`, hand, each from a measured
FE lever of FE-1212 / FE-CAM / DRY-FIX, cited in BEST). The best cam margin is min over spots of margin x factor.
Ti-6Al-4V line: same stresses, Sy >= 828 MPa (FE-CAM `material_option_Ti64`, handbook, assumed).

    python docs/dryfire/dry_fix_cam_reach.py   -> docs/dryfire/dry_fix_cam_reach.json
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SY, SY_TI = 503.0, 828.0
# spot: (best factor, lever and basis)
BEST = {
    "floor_lobe_R02": (1.30, "floor z 0.5 -> 0.8 (top of the T-cutter's window floor, FE-1212 trial 4); FE-1212 measured "
                             "x1.13 per +0.1 mm at z 0.4-0.5; R0.3 is the largest round SolidWorks builds there, r 0.5 tool "
                             "does not fit"),
    "corner1_new": (1.30, "same floor lever (FE-1212: z 0.3 -> 0.5 gave x1.20 at this corner)"),
    "h1_root_R05": (1.15, "R0.5 -> R0.75 (Gabriel's largest corner-radius tool), Peterson-type r^0.3 on the peak"),
    "hub_step_R05": (1.05, "hub-step fillet capped at about R0.6 by the cable track (z -0.6) and the R2.2 corner "
                           "SolidWorks refuses to grow (FE-1212 session 6)"),
    "post_root_R05": (1.47, "post R4.0 -> R4.09 cutter limit (x1.07) x root R0.75 (x1.10) x 3.2 mm oval (hand x1.25, "
                            "FE screen inconclusive): generous, unproven"),
}


def main():
    u = json.loads((HERE / "dry_fix_unstopped.json").read_text(encoding="utf-8"))
    out = {"best_factor": {k: dict(factor=f, lever=t) for k, (f, t) in BEST.items()}, "corners": {}}
    for lab, c in u["cases"].items():
        row = {}
        for k in BEST:
            vm = c["spots"][k]["vm_MPa"]
            row[k] = dict(vm=vm, need=round(vm / SY, 3), margin_today=round(SY / vm, 3),
                          margin_best_7075=round(SY / vm * BEST[k][0], 3), margin_Ti64_today_geom=round(SY_TI / vm, 3))
        worst = min(row, key=lambda k: row[k]["margin_best_7075"])
        out["corners"][lab] = dict(spots=row, best_7075=dict(spot=worst, margin=row[worst]["margin_best_7075"]),
                                   Ti64_today_geom=min(r["margin_Ti64_today_geom"] for r in row.values()))
        print(lab, worst, row[worst]["margin_best_7075"], out["corners"][lab]["Ti64_today_geom"])
    (HERE / "dry_fix_cam_reach.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
