"""FE-LIMB: strain and fibre stress along the four 30 x 5 glass/epoxy limbs at brace, latched, shot peak and dry fire.

Frame B, mm, N, MPa. Build p2_pick (twin), E 35 GPa (assumed), stadium 30 x 5 section, two limbs per cam.

Every limb state comes from the existing sims, never re-derived:
- brace: draw_force brace (twin build p2_pick, run_build).
- latched: draw_force probe at the latched string x on the nut seat (the twin's own call, build.py _run_uncached).
- shot peak 154 gr: the shot_dynamics stop peak (beta of the clamp peak); the limb shape is the static past-brace
  pose at that beta (DRY-PAST solved poses, docs/twin/DRY-PAST/dry_past.json case a), the sim's own shape model.
- dry fire: DRY-PAST case (a) peak (twin build knob) at its beta, same solved poses.

For each state the free limb (draw_force's elastica: rigid clamp at clamp_B, 15 deg, free length 182, tip grip with
the axle at (40, 7.76) local) is re-shot with draw_force's own shooter (past_brace._shooter) to find the end force
f and clamp moment m0 that put the axle and the tip angle where the sim has them; then M(s), N(s) give the surface
strain eps(s) = +-M c / EI + N / EA per limb. The re-shot f is compared with the sim's (Fx, Fy) where it has them.

CalculiX check (one case, latched): a straight 30 x 5 bar (E scaled so that EI equals the stadium's), root clamped,
the end load applied as two parallel forces on the tip grip whose resultant passes through the axle, NLGEOM. Its
free-end position/angle and surface strain are compared with the beam within 3 %.

Run: python docs/fe/limb/fe_limb.py states      (seconds, writes fe_limb_results.json 'states')
     python docs/fe/limb/fe_limb.py ccx         (Winder, cached by input hash)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
OUT = REPO / "docs" / "fe" / "limb" / "fe_limb_results.json"
LIFE_STRAIN_PCT = 0.77


def _setup():
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.shot_dynamics.past_brace import _shooter
    from px2_twin.twin.build import _v, build_design, cam_polylines, load_definition, string_seats

    defn = load_definition("p2_pick")
    design = build_design(defn)
    cad = load_snapshot(_v(defn, "cad_snapshot"))
    shoot, lim = _shooter(design, cad)
    return defn, design, cad, shoot, lim


def _rot(th):
    c, s = math.cos(th), math.sin(th)
    return np.array([[c, -s], [s, c]])


def solve_state(shoot, lim, axle, tip_deg, f_guess):
    """(m0, fx, fy) such that draw_force's free limb puts the axle at `axle` with end angle tip_deg (both limbs)."""
    from scipy.optimize import fsolve

    axle = np.asarray(axle, float)

    def res(x):
        m0, fx, fy = x
        a, m_res, traj = shoot(m0 * 1e3, np.array([fx, fy]), record=True)
        return [a[0] - axle[0], a[1] - axle[1], (math.degrees(traj[-1, 2]) - tip_deg) * 10.0]

    # m_res = 0 at a sim state (free axle, no moment): use it to seed m0
    def res_m0(m0):
        a, m_res, _ = shoot(float(np.ravel(m0)[0]) * 1e3, np.asarray(f_guess, float))
        return m_res / 1e3

    m0g = float(fsolve(res_m0, [0.0])[0])
    x, info, ier, msg = fsolve(res, [m0g, f_guess[0], f_guess[1]], full_output=True, xtol=1e-12)
    m0, fx, fy = x
    a, m_res, traj = shoot(m0 * 1e3, np.array([fx, fy]), record=True)
    return dict(m0_Nmm=m0 * 1e3, f=[float(fx), float(fy)], traj=traj, axle_err_mm=float(np.linalg.norm(a - axle)),
                m_res_Nmm=float(m_res), ok=bool(ier == 1))


def strain_profile(st, lim, design):
    """Per limb: s, centreline, M, N, top/bottom surface strain (%) along the free length."""
    from px2_twin.sims.draw_force.sim import _compute_A, _compute_I

    ls = design.limbs_strings
    i1 = _compute_I(ls.limb_width_mm, ls.limb_thickness_mm, ls.section_mode)
    a1 = _compute_A(ls.limb_width_mm, ls.limb_thickness_mm, ls.section_mode)
    e = ls.E_GPa * 1000.0
    nl = lim["nl"]
    tr = st["traj"]
    s = np.linspace(0.0, lim["lfree"], len(tr))
    fx, fy = st["f"]
    m = tr[:, 3] / nl  # per limb, N mm (positive: curvature +)
    n_ax = -(fx * np.cos(tr[:, 2]) + fy * np.sin(tr[:, 2])) / nl  # compression +, per limb
    c = ls.limb_thickness_mm / 2.0
    eb = m * c / (e * i1)
    em = -n_ax / (e * a1)
    top = (eb + em) * 100.0  # +n side (curvature +: tension on -n side? sign kept, magnitude used for checks)
    bot = (-eb + em) * 100.0
    return dict(s=s, x=tr[:, 0], y=tr[:, 1], th=tr[:, 2], M=m, N=n_ax, top=top, bot=bot, E=e, I1=i1, A1=a1, c=c)


def _interp_pose(poses, beta):
    b = np.array([p["beta_mm"] for p in poses])
    o = np.argsort(b)
    b = b[o]

    def g(key, i=None):
        v = np.array([p[key] if i is None else p[key][i] for p in poses])[o]
        return float(np.interp(beta, b, v))

    return dict(axle=[g("axle_xy", 0), g("axle_xy", 1)], tip_deg=g("tip_deg"), Tp_N=g("Tp_N"), Ts_N=g("Ts_N"),
                beta_mm=beta, bracket=[float(b[0]), float(b[-1])])


def states():
    from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
    from px2_twin.twin.build import _v, cam_polylines, run_build, string_seats

    defn, design, cad, shoot, lim = _setup()
    tw = run_build("p2_pick").model_dump(mode="json")
    df = tw["sims"]["draw_force"]
    sd = tw["sims"]["shot_dynamics"]
    polys = cam_polylines(defn, design)
    lky = float(_v(defn, "length_kink_y"))
    x_lat = float(_v(defn, "latched_x_B"))
    seats = string_seats(defn)
    seat_kw = {"points_seat": seats["nut"].kink, "hook_seat": seats["sliders"].kink} if seats else {}
    _, _, probes, _ = DRAW_SIM._solve(design, cad, probe_string_xs=[x_lat], length_kink_y=lky, cam_polylines=polys,
                                      **seat_kw)
    lat = probes[0].model_dump() if hasattr(probes[0], "model_dump") else dict(probes[0])
    dp = json.loads((REPO / "docs/twin/DRY-PAST/dry_past.json").read_text(encoding="utf-8"))
    poses = dp["cases"]["a"]["poses"]
    row154 = [r for r in sd["rows"] if abs(r["bolt_gr"] - 154.0) < 1e-6][0]
    beta_shot = float(row154["stop_peaks_draw_mm"]["clamp"])  # nock draw at the clamp peak, + rearward
    dry_a = dp["cases"]["a"]
    # DRY-PAST case (a) peak: bow at beta -5.66 (handoff table); read it from the json when present
    beta_dry = -5.66
    for k in ("peak", "place", "places"):
        if isinstance(dry_a.get(k), dict) and "beta_mm" in dry_a[k]:
            beta_dry = float(dry_a[k]["beta_mm"])
    b = df["brace"]
    cases = {
        "brace": dict(src="draw_force brace (twin p2_pick, run_build)", axle=b["axle_xy"], tip_deg=b["tip_deg"],
                      f_sim=[b["Fx_N"], b["Fy_N"]], strain_total_sim=b["strain_total_pct"], case_group="latched"),
        "latched": dict(src=f"draw_force probe at the latched string x {x_lat} on the nut seat (twin build.py call)",
                        axle=lat["axle_xy"], tip_deg=lat["tip_deg"], f_sim=[lat["Fx_N"], lat["Fy_N"]],
                        strain_total_sim=lat["strain_total_pct"], hook_N=lat["hook_N"], case_group="latched"),
    }
    # beta (bow coordinate) of the shot peak: the shot's timeline holds beta, the rows hold the nock draw; at the
    # stop the twin's dry_fire/rows quote the nock draw. Use the 154 gr clamp-peak nock draw as beta's proxy
    # (bow and nock both just past brace; DRY-PAST: beta -5.66 at nock 14.7 mm past). Sensitivity: brace pose.
    for name, beta, src in (("shot_peak_154gr", beta_shot, f"shot_dynamics 154 gr clamp stop peak, nock draw {beta_shot:.2f} mm "
                             "used as beta on DRY-PAST's solved past-brace poses (case a)"),
                            ("dry_fire", beta_dry, f"DRY-PAST case (a) dry-fire peak, bow at beta {beta_dry} mm, "
                             "solved past-brace pose")):
        p = _interp_pose(poses, min(0.0, beta))
        cases[name] = dict(src=src, axle=p["axle"], tip_deg=p["tip_deg"], f_sim=None, strain_total_sim=None,
                           beta_mm=p["beta_mm"], Tp_static_N=p["Tp_N"], Ts_static_N=p["Ts_N"],
                           case_group="shot_peak" if name.startswith("shot") else "dry_fire")
    cases["shot_peak_154gr"]["clamp_peak_dynamic_N"] = row154["clamp_peak_N"]
    cases["shot_peak_154gr"]["limb_end_peak_dynamic_N"] = row154["limb_end_peak_N"]
    cases["dry_fire"]["clamp_peak_dynamic_N_twin"] = sd["dry_fire"]["clamp_peak_N"]

    out = {}
    f_seed = [b["Fx_N"], b["Fy_N"]]
    for name, c in cases.items():
        st = solve_state(shoot, lim, c["axle"], c["tip_deg"], c["f_sim"] or f_seed)
        pr = strain_profile(st, lim, design)
        mag = np.maximum(np.abs(pr["top"]), np.abs(pr["bot"]))
        k = int(np.argmax(mag))
        tip = [float(pr["x"][-1]), float(pr["y"][-1])]
        rec = dict(c)
        rec.update(
            f_beam_N=st["f"], m0_Nmm=st["m0_Nmm"], axle_err_mm=st["axle_err_mm"], converged=st["ok"],
            tip_free_end_B=tip, peak_strain_pct=float(mag[k]), peak_s_mm=float(pr["s"][k]),
            peak_at_B=[float(pr["x"][k]), float(pr["y"][k])],
            peak_bending_pct=float(abs(pr["M"][k]) * pr["c"] / (pr["E"] * pr["I1"]) * 100.0),
            membrane_pct_at_peak=float(-pr["N"][k] / (pr["E"] * pr["A1"]) * 100.0),
            fibre_stress_MPa=float(mag[k] / 100.0 * pr["E"]),
            u_life=float(mag[k] / LIFE_STRAIN_PCT), margin_life=float(LIFE_STRAIN_PCT / mag[k]),
            profile=dict(s=[round(float(v), 3) for v in pr["s"][::4]], top_pct=[round(float(v), 5) for v in pr["top"][::4]],
                         bot_pct=[round(float(v), 5) for v in pr["bot"][::4]],
                         x=[round(float(v), 3) for v in pr["x"][::4]], y=[round(float(v), 3) for v in pr["y"][::4]]),
        )
        if c["f_sim"]:
            rec["f_vs_sim_pct"] = float(np.linalg.norm(np.array(st["f"]) - np.array(c["f_sim"])) / np.linalg.norm(c["f_sim"]) * 100)
        out[name] = rec
        print(f"{name:16s} peak {mag[k]:.4f} % at s {pr['s'][k]:.1f} (u {mag[k]/LIFE_STRAIN_PCT:.3f}) f {np.round(st['f'],1)} "
              f"sim f {c['f_sim']} sim eps {c['strain_total_sim']} axle err {st['axle_err_mm']:.1e}")
    # E40: geometry-only strain (draw_force check note): same shapes, forces and stresses x 40/35
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res["states"] = out
    res["model"] = dict(E_MPa=design.limbs_strings.E_GPa * 1e3, section="stadium 30 x 5", limbs_per_cam=lim["nl"],
                        clamp_B=list(map(float, lim["clamp"])), clamp_angle_deg=math.degrees(lim["th0"]),
                        free_length_mm=lim["lfree"], axle_offset_local=list(map(float, lim["ax_off"])),
                        EI_two_limbs_Nmm2=lim["ei"], EA_two_limbs_N=lim["ea"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    return res


# ---------------------------------------------------------------- CalculiX check (straight bar, NLGEOM)
ROOT_LEN, TIP_LEN = 20.0, 40.0


def ccx_case(name="latched", h=2.0, res=None):
    from tools import fe

    res = res or json.loads(OUT.read_text(encoding="utf-8"))
    st, mdl = res["states"][name], res["model"]
    i_stad = mdl["EI_two_limbs_Nmm2"] / mdl["limbs_per_cam"] / mdl["E_MPa"]
    i_rect = 30.0 * 5.0**3 / 12.0
    e_fe = mdl["E_MPa"] * i_stad / i_rect
    th0 = math.radians(mdl["clamp_angle_deg"])
    rinv = _rot(-th0)
    f_loc = rinv @ (np.array(st["f_beam_N"]) / mdl["limbs_per_cam"])
    # deformed tip frame from the beam: intersect the axle's force line with the tip-grip axis (rigid grip)
    lf = mdl["free_length_mm"]
    tip = np.array(st["tip_free_end_B"])
    th_t = math.radians(st["tip_deg"])
    t = np.array([math.cos(th_t), math.sin(th_t)])
    fhat = np.array(st["f_beam_N"]) / np.linalg.norm(st["f_beam_N"])
    a = np.array(st["axle"])
    lam, mu = np.linalg.solve(np.column_stack([t, -fhat]), a - tip)
    s_c = lf + lam
    s_a, s_b = lf + 8.0, lf + 32.0
    alpha = (s_b - s_c) / (s_b - s_a)
    band = 2.0
    f1, f2 = alpha * f_loc, (1.0 - alpha) * f_loc
    case = dict(
        name=f"fe_limb_{name}_h{str(h).replace('.', 'p')}",
        geometry={"box": [-ROOT_LEN, -2.5, 0.0, ROOT_LEN + lf + TIP_LEN, 5.0, 30.0]},  # occ.addBox x, y, z, dx, dy, dz
        material={"E": e_fe, "nu": 0.28, "Sy": 1e4},
        h=h, nlgeom=True, converge=False,
        fix=[fe.fix(fe.box([-ROOT_LEN - 0.1, -2.6, -0.1], [0.0 + 1e-6, 2.6, 30.1]))],
        loads=[fe.force(fe.box([s_a - band, -2.6, -0.1], [s_a + band, 2.6, 30.1]), [f1[0], f1[1], 0.0]),
               fe.force(fe.box([s_b - band, -2.6, -0.1], [s_b + band, 2.6, 30.1]), [f2[0], f2[1], 0.0])],
        peak_in={"box": [[15.0, -3, -1], [lf - 10.0, 3, 31]]},
    )
    meta = dict(e_fe=e_fe, i_stadium=i_stad, f_loc=f_loc.tolist(), s_c=s_c, alpha=alpha, s_a=s_a, s_b=s_b, th0=th0)
    return case, meta


def ccx(where="winder", hs=(2.5, 1.5)):
    from tools import fe

    res = json.loads(OUT.read_text(encoding="utf-8"))
    st, mdl = res["states"]["latched"], res["model"]
    th0 = math.radians(mdl["clamp_angle_deg"])
    rinv = _rot(-th0)
    clamp = np.array(mdl["clamp_B"])
    lf = mdl["free_length_mm"]
    tip_loc = rinv @ (np.array(st["tip_free_end_B"]) - clamp)
    prof = st["profile"]
    s_p = np.array(prof["s"])
    top_p, bot_p = np.array(prof["top_pct"]), np.array(prof["bot_pct"])
    checks = []
    for h in hs:
        case, meta = ccx_case("latched", h, res)
        r = fe.solve(case, where=where)
        f = r.fields()
        X, U, vm = f["nodes"], f["disp"], f["vm"]
        # free end: mean over the section at s = lf
        sel = np.abs(X[:, 0] - lf) < 0.6 * h
        pe = (X[sel] + U[sel])[:, :2].mean(0)
        top = sel & (X[:, 1] > 2.49)
        bot = sel & (X[:, 1] < -2.49)
        d_top = (X[top] + U[top])[:, :2].mean(0)
        d_bot = (X[bot] + U[bot])[:, :2].mean(0)
        nvec = d_top - d_bot
        ang = math.degrees(math.atan2(-nvec[0], nvec[1])) + math.degrees(th0)
        defl_beam = tip_loc - np.array([lf, 0.0])
        defl_fe = pe - np.array([lf, 0.0])
        err_defl = float(np.linalg.norm(defl_fe - defl_beam) / np.linalg.norm(defl_beam) * 100.0)
        # surface strain: vm / E_fe on the top/bottom faces (uniaxial bending), at stations away from clamp & grip
        st_rows = []
        for s0 in (20.0, 40.0, 60.0, 90.0, 120.0, 150.0):
            for side, ysel, pb in (("top", 2.49, top_p), ("bot", -2.49, bot_p)):
                m = (np.abs(X[:, 0] - s0) < 0.6 * h) & ((X[:, 1] > 2.49) if ysel > 0 else (X[:, 1] < -2.49)) \
                    & (X[:, 2] > 5) & (X[:, 2] < 25)
                if not m.any():
                    continue
                eps_fe = float(np.mean(vm[m]) / meta["e_fe"] * 100.0)
                eps_b = float(abs(np.interp(s0, s_p, pb)))
                st_rows.append(dict(s=s0, side=side, eps_fe_pct=eps_fe, eps_beam_pct=eps_b,
                                    diff_pct=(eps_fe - eps_b) / eps_b * 100.0))
        ra = r.reaction_audit
        rec = dict(h=h, fe_key=r.key if hasattr(r, "key") else r["key"], peak_vm=r.peak_vm, peak_at=list(map(float, r.peak_at)),
                   tip_beam_loc=tip_loc.tolist(), tip_fe_loc=pe.tolist(), deflection_beam=defl_beam.tolist(),
                   deflection_fe=defl_fe.tolist(), deflection_err_pct=err_defl,
                   tip_angle_fe_deg=ang, tip_angle_beam_deg=st["tip_deg"], stations=st_rows,
                   reaction_audit=ra if isinstance(ra, (dict, list)) else str(ra), meta=meta)
        print(json.dumps({k: rec[k] for k in ("h", "fe_key", "deflection_err_pct", "tip_angle_fe_deg", "tip_angle_beam_deg")}))
        for row in st_rows:
            print("  ", row)
        checks.append(rec)
    res["ccx_check"] = checks
    OUT.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "states"
    if cmd == "states":
        states()
    elif cmd == "ccx":
        ccx(where=sys.argv[2] if len(sys.argv) > 2 else "winder")
