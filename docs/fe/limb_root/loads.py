"""LIMB-ROOT loads: the twin's own solved limb states on p2_sized, as section resultants at the root and at the tip.

Frame B, mm, N, N mm. Per limb (draw_force solves the two limbs of a cam as one beam, nl = 2).
States (all `simulated`, limb E 35 GPa `assumed` nominal; E 40 solved for full draw and rear stop):
- brace: draw_force brace of run_build("p2_sized");
- full: draw_force probe at the latched string x on the nut seat (FE-LIMB's "latched" call, the 0.77 % state);
- rear_stop: draw_force over-travel point with the largest hook force (the cocking peak, run_build's rear_stop_N);
- shot: shot_dynamics 154 gr clamp-stop peak, bow beta from the re-run of the p2_sized family, on DRY-PAST's
  solved past-brace poses (case a; those poses are p2_pick's, the string EA does not enter a static past-brace pose
  beyond the cam string lengths, stated as a limit).
Each state is re-shot with draw_force's elastica (rigid clamp at B(-286.43, 72.74), 15 deg), as FE-LIMB does, to get
M(s) and the end force. Root frame: s along the straight root axis (cos15, sin15) from the clamp point, n = (-sin15,
cos15) = the CAD's +n (tension face, cushion, rear holder side). Tip frame: the same, at the clamp exit s = 182.
Run: python -m docs.fe.limb_root.loads   (writes docs/fe/limb_root/loads.json; ~1 min)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).with_name("loads.json")
BUILD = "p2_sized"
S_CUT_ROOT = 45.0  # root model ends here; the free limb beyond is replaced by its section resultants
S_CUT_TIP = 182.0 - 25.0  # tip model starts here


def _fl():
    import importlib.util
    p = REPO / "docs/fe/limb/fe_limb.py"
    spec = importlib.util.spec_from_file_location("fe_limb", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
    from px2_twin.sims.shot_dynamics.past_brace import _shooter
    from px2_twin.twin.build import _v, build_design, cam_polylines, load_definition, run_build, string_seats

    fl = _fl()
    defn = load_definition(BUILD)
    design = build_design(defn)
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    shoot, lim = _shooter(design, cad)
    tw = run_build(BUILD).model_dump(mode="json")
    df = tw["sims"]["draw_force"]
    sd = tw["sims"]["shot_dynamics"]
    polys = cam_polylines(defn, design)
    lky = float(_v(defn, "length_kink_y"))
    x_lat = float(_v(defn, "latched_x_B"))
    seats = string_seats(defn)
    seat_kw = {"points_seat": seats["nut"].kink, "hook_seat": seats["sliders"].kink} if seats else {}

    d40 = design.model_copy(deep=True)
    d40.limbs_strings.E_GPa = 40.0
    shoot40, lim40 = _shooter(d40, cad)
    probes = {}
    for tag, de in (("E35", design), ("E40", d40)):
        _, _, pr, _ = DRAW_SIM._solve(de, cad, probe_string_xs=[x_lat], length_kink_y=lky, cam_polylines=polys, **seat_kw)
        probes[tag] = pr[0].model_dump() if hasattr(pr[0], "model_dump") else dict(pr[0])
    b = df["brace"]
    rs = max(df["overtravel_points"], key=lambda p: p["hook_N"])
    row154 = [r for r in sd["rows"] if abs(r["bolt_gr"] - 154.0) < 1e-6][0]
    shot154 = fl._shot154_beta(defn, design, cad, sd, row154)
    dp = json.loads((REPO / "docs/twin/DRY-PAST/dry_past.json").read_text(encoding="utf-8"))
    pshot = fl._interp_pose(dp["cases"]["a"]["poses"], min(0.0, shot154["beta_mm"]))

    cases = {
        "brace": dict(src=f"draw_force brace, run_build('{BUILD}')", axle=b["axle_xy"], tip_deg=b["tip_deg"],
                      f_sim=[b["Fx_N"], b["Fy_N"]], hook_N=0.0, strain_total_sim=b["strain_total_pct"]),
        "full": dict(src=f"draw_force probe, string on the nut seat at the latched x {x_lat} ({BUILD})",
                     axle=probes["E35"]["axle_xy"], tip_deg=probes["E35"]["tip_deg"],
                     f_sim=[probes["E35"]["Fx_N"], probes["E35"]["Fy_N"]], hook_N=probes["E35"]["hook_N"],
                     strain_total_sim=probes["E35"]["strain_total_pct"]),
        "rear_stop": dict(src=f"draw_force over-travel point with the largest hook force ({BUILD}), string x "
                              f"{rs['string_x_B']:.3f}", axle=rs["axle_xy"], tip_deg=rs["tip_deg"],
                          f_sim=[rs["Fx_N"], rs["Fy_N"]], hook_N=rs["hook_N"], strain_total_sim=rs["strain_total_pct"]),
        "shot": dict(src=f"shot_dynamics 154 gr clamp-stop peak ({BUILD} family), bow beta {shot154['beta_mm']:.3f} mm "
                         f"at t {shot154['t_ms']:.3f} ms, on DRY-PAST case (a) solved past-brace poses",
                     axle=pshot["axle"], tip_deg=pshot["tip_deg"], f_sim=None, hook_N=None, strain_total_sim=None,
                     beta_mm=pshot["beta_mm"], clamp_peak_dynamic_N=row154["clamp_peak_N"]),
        "full_E40": dict(src="as full, E 40 GPa", axle=probes["E40"]["axle_xy"], tip_deg=probes["E40"]["tip_deg"],
                         f_sim=[probes["E40"]["Fx_N"], probes["E40"]["Fy_N"]], hook_N=probes["E40"]["hook_N"],
                         strain_total_sim=probes["E40"]["strain_total_pct"], E_GPa=40.0),
    }
    # rear stop at E 40: the same over-travel string x, strain geometry-only, forces x 40/35 (draw_force note,
    # STR-08 table P7: exact for a rigid string, so it is stated as scaled, not solved)
    th0 = math.radians(15.0)
    es = np.array([math.cos(th0), math.sin(th0)])
    en = np.array([-math.sin(th0), math.cos(th0)])
    out = {}
    f_seed = [b["Fx_N"], b["Fy_N"]]
    for name, c in cases.items():
        e40 = c.get("E_GPa") == 40.0
        sh, li, de = (shoot40, lim40, d40) if e40 else (shoot, lim, design)
        st = fl.solve_state(sh, li, c["axle"], c["tip_deg"], c["f_sim"] or f_seed)
        pr = fl.strain_profile(st, li, de)
        nl = li["nl"]
        f1 = np.array(st["f"]) / nl  # force on the free end, per limb, frame B
        s = pr["s"]

        def sect(sc):
            i = int(np.argmin(np.abs(s - sc)))
            th = pr["th"][i]
            t = np.array([math.cos(th), math.sin(th)])
            nn = np.array([-math.sin(th), math.cos(th)])
            return dict(s=float(s[i]), M_Nmm=float(pr["M"][i]), th_deg=float(math.degrees(th)),
                        x_B=[float(pr["x"][i]), float(pr["y"][i])],
                        # force carried by the section from the tip side (= end force), in the root frame
                        F_root_sn=[float(f1 @ es), float(f1 @ en)],
                        F_local_tn=[float(f1 @ t), float(f1 @ nn)],
                        top_pct=float(pr["top"][i]), bot_pct=float(pr["bot"][i]))
        rec = dict(c)
        rec.update(f_two_limbs_B=[float(v) for v in st["f"]], m0_two_limbs_Nmm=float(st["m0_Nmm"]),
                   converged=bool(st["ok"]), axle_err_mm=float(st["axle_err_mm"]), E_MPa=float(pr["E"]),
                   clamp=sect(0.0), root_cut=sect(S_CUT_ROOT), tip_cut=sect(S_CUT_TIP), tip_exit=sect(182.0),
                   profile=dict(s=[round(float(v), 3) for v in s[::2]], M_Nmm=[round(float(v), 2) for v in pr["M"][::2]],
                                top_pct=[round(float(v), 5) for v in pr["top"][::2]],
                                bot_pct=[round(float(v), 5) for v in pr["bot"][::2]]))
        if c["f_sim"]:
            rec["f_vs_sim_pct"] = float(np.linalg.norm(np.array(st["f"]) - np.array(c["f_sim"])) / np.linalg.norm(c["f_sim"]) * 100)
        out[name] = rec
        print(f"{name:10s} M0/limb {pr['M'][0]:9.1f} Nmm  M(45) {rec['root_cut']['M_Nmm']:9.1f}  F_sn {np.round(rec['root_cut']['F_root_sn'],1)}"
              f"  Mexit {rec['tip_exit']['M_Nmm']:8.1f}  peak top/bot at clamp {rec['clamp']['top_pct']:.4f}/{rec['clamp']['bot_pct']:.4f} "
              f" sim eps {c['strain_total_sim']}")
    rsE40 = json.loads(json.dumps(out["rear_stop"]))
    for k in ("clamp", "root_cut", "tip_cut", "tip_exit"):
        rsE40[k]["M_Nmm"] *= 40 / 35
        rsE40[k]["F_root_sn"] = [v * 40 / 35 for v in rsE40[k]["F_root_sn"]]
        rsE40[k]["F_local_tn"] = [v * 40 / 35 for v in rsE40[k]["F_local_tn"]]
    rsE40.update(src="rear_stop x 40/35 (forces and moments; shape and strain unchanged, rigid string)", E_MPa=40000.0,
                 E_GPa=40.0)
    out["rear_stop_E40"] = rsE40
    res = dict(build=BUILD, s_cut_root=S_CUT_ROOT, s_cut_tip=S_CUT_TIP, free_length=182.0,
               frame="root: s along (cos15, sin15) from B(-286.43, 72.74), n = (-sin15, cos15) = CAD +n (tension face)",
               label="simulated (draw_force / shot_dynamics on the twin's p2_sized build); E assumed",
               states=out)
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    return res


if __name__ == "__main__":
    main()
