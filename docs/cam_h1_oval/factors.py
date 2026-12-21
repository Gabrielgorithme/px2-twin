"""CAM-H1-OVAL: H1 fatigue factors at 154 and 190 gr and dry-fire margins, round against oval, from fe_results.json.

Scaling as E37-SWITCH F1 / BOLT-190 (docs/bolt/bolt_190/rows.json cam_h1): the shot FE is at FE-1212's basis
(p2_sized E35 old tip, Ts 1404.0 N) and is scaled linearly on Ts to today's E37 + as-built tip shots: 154 gr Ts 1590.8 N,
190 gr Ts 1404.3 N (twin shot_dynamics, simulated). Allowed peak 338 MPa at 25 000 cycles (ALLOWABLE-7075, was
358.9; 0 -> max, assumed S-N). Factor = allowed / scaled peak (von Mises used as smax, as F1). Dry fire: linear elastic peak at
DRY-LOADS b E35 against Sy 460 (above yield a linear peak overstates the real stress; it says "yields", not by how much).

  python docs/cam_h1_oval/factors.py    -> docs/cam_h1_oval/factors.json, factors.md
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
from px2_twin.core.allowables import SY_7075_MPA as SY  # noqa: E402

R = json.loads((HERE / "fe_results.json").read_text(encoding="utf-8"))
if (HERE / "fe_results_oval.json").exists():
    R.update({k: v for k, v in json.loads((HERE / "fe_results_oval.json").read_text(encoding="utf-8")).items() if k.startswith("oval_")})
B = json.loads((REPO / "docs/bolt/bolt_190/rows.json").read_text(encoding="utf-8"))["cam_h1"]
ALLOW = B["allowed_MPa"]
TS_FE = R["round_shot"]["loads"]["Ts_N"]
TS = {g: B["by_bolt"][g]["Ts_N"] for g in ("154", "190")}
SPOTS = [("h1_root", "H1 root R0.5 (near side, the F1 spot)"), ("h1_far_top", "far side top corner (oval: new R0.5)"),
         ("h1_seat", "cable loop seat floor R1.49"), ("h1_boss_any", "anywhere in the boss + 1 mm"),
         ("hub_step_R05", "R11 hub step R0.5 (neighbour)")]


def main():
    out = {"allowed_MPa": ALLOW, "Ts_FE_N": TS_FE, "Ts_N": TS, "label": "simulated FE (linear), assumed S-N", "rows": []}
    lines = ["| spot | shape | shot FE MPa (p0 -> p1, change) | 154 gr smax / factor | 190 gr smax / factor | dry fire MPa (p1) / margin on 460 |",
             "|---|---|---|---|---|---|"]
    for k, lab in SPOTS:
        for shape in ("round", "oval"):
            s, d = R[f"{shape}_shot"], R[f"{shape}_dry"]
            if k not in s["spots_p1"]:
                continue
            v0, v1 = s["spots_p0"][k]["vm_MPa"], s["spots_p1"][k]["vm_MPa"]
            cs = s["convergence"].get(k, {})
            dv0, dv1 = d["spots_p0"][k]["vm_MPa"], d["spots_p1"][k]["vm_MPa"]
            row = dict(spot=k, shape=shape, shot_p0=v0, shot_p1=v1, shot_change_pct=cs.get("change_pct"),
                       shot_converged=cs.get("converged"), at_part=s["spots_p1"][k]["at_part"],
                       s1_MPa=s["spots_p1"][k].get("s1_MPa"), s3_MPa=s["spots_p1"][k].get("s3_MPa"),
                       dry_p0=dv0, dry_p1=dv1, dry_change_pct=d["convergence"].get(k, {}).get("change_pct"),
                       dry_converged=d["convergence"].get(k, {}).get("converged"), dry_margin=round(SY / dv1, 3))
            for g in ("154", "190"):
                sm = v1 * TS[g] / TS_FE
                row[f"smax_{g}"] = round(sm, 1)
                row[f"factor_{g}"] = round(ALLOW / sm, 3)
            out["rows"].append(row)
            lines.append(f"| {lab} | {shape} | {v0:.1f} -> {v1:.1f} ({cs.get('change_pct')} %) | {row['smax_154']} / **{row['factor_154']}** "
                         f"| {row['smax_190']} / **{row['factor_190']}** | {dv1:.1f} / {row['dry_margin']} |")
    (HERE / "factors.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    (HERE / "factors.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
