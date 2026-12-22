"""CAM-FLOOR: fatigue and dry-fire factors from fe_results.json, today's cam against the ramped floor end.

Basis (simulated): the FE runs at FE-1212's 154 gr basis (Ts 1404.0 N). The 190 gr design case is taken from today's twin
(MARGIN-SWEEP, p2_sized at 190 gr: Ts 1348.7 N), i.e. the FE stress x 0.9606 (today's cable ratio, MARGIN-SWEEP decision
3). The other basis on main, BOLT-190's Ts 1404.3 N (CAM-H1-OVAL's), is x 1404.3 / 1404.0 = 1.0002: its u is given in one
column too. Fatigue allowed 338 MPa at 25 000 cycles (ALLOWABLE-7075, was 358.9; 0 -> max, von Mises as smax, the F1 rule); u = scaled
peak / 338. Dry fire: the FE stress against Sy 460 MPa (u = vm / 460; above 1 means a linear peak above yield, i.e. a
small local yield, not by how much). Values from the finest pass run (pass 2 if present, else pass 1).

  python docs/cam_floor/factors.py   -> docs/cam_floor/factors.json, factors.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from px2_twin.core.allowables import FATIGUE_7075_25K_MPA as S_ALLOW, SY_7075_MPA as SY  # noqa: E402

K_TWIN = 0.9606
K_BOLT190 = 1404.3 / 1403.9984819227923
CLEAR = {"today": 1.032, "ramp_cad": 1.074, "ramp_full_R02": 1.032, "limit": 1.0}
SPOTS = [("floor_end", "floor end (today: R0.2 step foot; new: ramp + R0.5 foot)"),
         ("window_edge", "window outline top edge before the floor end"),
         ("r45_top_edge", "R4.5 window corner, top edge"),
         ("floor_lobe_R05", "floor/lobe R0.5 round before the floor end"),
         ("under_fill", "ledge fill under the window (cable side)"),
         ("zone_any", "anything in the floor-end box"),
         ("part_max", "cam part max")]


def last(case: dict) -> tuple[dict, dict, str]:
    if "spots_p2" in case:
        return case["spots_p2"], case.get("convergence_12", {}), "p2"
    return case["spots_p1"], case.get("convergence", {}), "p1"


def main() -> None:
    res = json.loads((HERE / "fe_results.json").read_text(encoding="utf-8"))
    p2 = HERE / "fe_results_ramp_p2.json"   # the ramp's third density (balls r 0.12 h 0.018), run separately
    if p2.exists():
        extra = json.loads(p2.read_text(encoding="utf-8")).get("ramp_shot")
        if extra and "spots_p2" in extra:
            res["ramp_shot"] = extra
    h35 = HERE / "fe_results_ramp_h035.json"  # the ramp's convergence pair: balls h 0.035 against pass 1's h 0.025
    pair = None
    if h35.exists() and "ramp_shot" in res:
        a = json.loads(h35.read_text(encoding="utf-8"))["ramp_shot"]
        pair = {k: dict(vm_h035=a["spots_p1"][k]["vm_MPa"], vm_h025=res["ramp_shot"]["spots_p1"][k]["vm_MPa"],
                        change_pct=round(100.0 * (res["ramp_shot"]["spots_p1"][k]["vm_MPa"] / a["spots_p1"][k]["vm_MPa"] - 1.0), 3))
                for k in a["spots_p1"] if k in res["ramp_shot"]["spots_p1"]}
        res["ramp_shot"]["convergence_pair_h035_h025"] = pair
        res["ramp_shot"]["key_h035"] = a["keys"][1]
    out = dict(label="simulated (linear FE) x assumed S-N; clearance simulated geometry", basis=dict(
        fe="FE-1212 154 gr basis Ts 1404.0 N (shot), DRY-LOADS b E35 Ts 2749.17 N (dry)",
        design="190 gr, today's twin (MARGIN-SWEEP): x 0.9606", other="BOLT-190 Ts 1404.3 N: x 1.0002",
        allow_MPa=S_ALLOW, sy_MPa=SY), rows=[])
    lines = ["| spot | shape | shot FE MPa (passes) | change last 2 passes | 190 gr smax (twin) | u fatigue (twin) | u (BOLT-190 basis) | dry fire MPa | u on Sy 460 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for k, lab in SPOTS:
        for shape in ("today", "ramp"):
            sh, dr = res.get(f"{shape}_shot"), res.get(f"{shape}_dry")
            if not sh:
                continue
            s_last, conv, p = last(sh)
            if shape == "ramp" and pair:
                conv = {k: dict(change_pct=v["change_pct"], converged=abs(v["change_pct"]) <= 5.0) for k, v in pair.items()}
            if k not in s_last:
                continue
            passes = [sh["spots_p0"][k]["vm_MPa"], sh["spots_p1"][k]["vm_MPa"]] + ([sh["spots_p2"][k]["vm_MPa"]] if "spots_p2" in sh else [])
            if shape == "ramp" and pair and k in pair:   # p0 (box h 0.06), balls h 0.035, balls h 0.025
                passes = [sh["spots_p0"][k]["vm_MPa"], pair[k]["vm_h035"], sh["spots_p1"][k]["vm_MPa"]]
            vm = s_last[k]["vm_MPa"]
            smax = vm * K_TWIN
            row = dict(spot=k, label=lab, shape=shape, pass_used=p, shot_vm_passes=passes, shot_at_part=s_last[k]["at_part"],
                       shot_t_s=s_last[k].get("t_s_mm"), s1_MPa=s_last[k]["s1_MPa"], s3_MPa=s_last[k]["s3_MPa"],
                       change_pct=(conv.get(k) or {}).get("change_pct"), converged=(conv.get(k) or {}).get("converged"),
                       smax_190_MPa=round(smax, 1), u_fatigue=round(smax / S_ALLOW, 3),
                       u_fatigue_bolt190=round(vm * K_BOLT190 / S_ALLOW, 3))
            if dr:
                d_last, dconv, dp = last(dr)
                if k in d_last:
                    row.update(dry_vm_MPa=d_last[k]["vm_MPa"], dry_at_part=d_last[k]["at_part"], u_dry=round(d_last[k]["vm_MPa"] / SY, 3),
                               dry_change_pct=(dconv.get(k) or {}).get("change_pct"))
            out["rows"].append(row)
            lines.append(f"| {lab} | {shape} | {' -> '.join(f'{v:.1f}' for v in passes)} | {row['change_pct']} % | "
                         f"{row['smax_190_MPa']} | **{row['u_fatigue']}** | {row['u_fatigue_bolt190']} | "
                         f"{row.get('dry_vm_MPa', '-')} | {row.get('u_dry', '-')} |")
    get = {(r["spot"], r["shape"]): r for r in out["rows"]}

    def u(k, s):
        return get[(k, s)]["u_fatigue"] if (k, s) in get else float("nan")

    out["ramp_convergence_pair"] = pair
    out["clearance_mm"] = CLEAR
    out["card_title"] = "190 gr shot, simulated: fatigue share (allowed 338 MPa) and string gap (min 1.0 mm)"
    out["card_rows"] = [
        dict(label="floor end, fatigue", old=u("floor_end", "today"), new=u("floor_end", "ramp")),
        dict(label="R4.5 corner top edge, fatigue", old=u("r45_top_edge", "today"), new=u("r45_top_edge", "ramp")),
        dict(label="whole cam max, fatigue", old=u("part_max", "today"), new=u("part_max", "ramp")),
        dict(label="string gap (1.0 / gap)", old=round(CLEAR["limit"] / CLEAR["today"], 3), new=round(CLEAR["limit"] / CLEAR["ramp_full_R02"], 3)),
    ]
    (HERE / "factors.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    (HERE / "factors.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
