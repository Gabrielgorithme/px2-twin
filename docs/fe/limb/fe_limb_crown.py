"""LIMB-TWIN: FE-LIMB's limb states re-solved on the crown f_R300e + pre-squeezed TPU root (STR-REPOSE's model).

Build p2_sized, E 37 GPa (design case), Tensioner take-up 0.715 mm (today's setting), root segment to s 22
(STR-REPOSE S_JUNCTION), CAD tip grip (free to s 212, axle 10 mm along the grip). Same draw_force call as
docs/str_repose/solve.py run_pose, so brace and full draw are STR-REPOSE's poses (data/limb_path/str_repose_poses.json).

Nothing is re-derived: draw_force's own root FE (Hermite beam with contacts, root.RootModel) and its own free elastica
are captured during the solve (draw_force.sim._root_diag wrapped, values only read). The field along the whole limb is
- root segment (butt s -58 .. s 22): M(s) by statics (root model's m_stat), N = the root's axial compression;
- free span (s 22 .. 212): the free elastica re-shot here with draw_force's RK4 from the captured junction state and
  end force (the axle must land on the sim's within 1e-6 mm, which checks the capture);
- s > 212: inside the LimbClamp (tip grip), masked.
Fibre strain eps(s, eta) = -kappa(s) eta + eps_m(s), kappa = M / EI (two limbs), eps_m = -N / EA.

States
- brace: draw_force brace (STR-REPOSE Preload).
- latched: draw_force full draw, string on the nut seat (STR-REPOSE Load; the latched string sits there, STR-SEAT).
- latched_E40: the same at E 40 GPa (the pre-12-14 upper E, kept as the conservative bound).
- shot_peak_154gr / dry_fire: past brace, "the brace of a longer primary string" (shot_dynamics.past_brace's
  definition) solved with the crown + TPU root, at the bow beta of FE-LIMB's shot re-run (-2.660 mm) and of DRY-PAST
  case (a) (-5.66 mm); beta = Lp - L(nock held at the brace x), the extra string length found by secant.
Two-density: root elements halved (RootOption refine 2) and RK4 steps doubled, same poses.

Run (scratch/limb_twin/<case>.json, one process per case, at most 4 at once):
    python docs/fe/limb/fe_limb_crown.py base | e40 | fine | past_shot | past_dry | past_shot_fine | past_dry_fine
    python docs/fe/limb/fe_limb_crown.py assemble      -> docs/fe/limb/fe_limb_results.json states + centreline
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "docs" / "fe" / "limb_crown"))
SCR = REPO / "scratch" / "limb_twin"
OUT = REPO / "docs" / "fe" / "limb" / "fe_limb_results.json"
LIFE_STRAIN_PCT = 0.77
T_TODAY = 0.715  # mm take-up (STR-REPOSE T_TODAY)
DLS_TODAY = -3.30
S_JUNCTION = 22.0
BETA_SHOT = -2.6600908886171135  # FE-LIMB's 154 gr shot re-run, bow beta at the clamp stop peak (fe_limb_results.json
# states.shot_peak_154gr.shot_rerun.beta_mm, 12-09)
BETA_DRY = -5.66  # DRY-PAST case (a) dry-fire peak
SEED = {"shot_peak_154gr": (2.6393, 2.63942)}  # LIMB-TWIN first run: beta -2.6600 at dLp 2.63933
DRAW_STEP_PAST = 8.0  # mm, draw walk of the past-brace solves (only their brace is used)

_CAP: list = []


def _patch():
    from px2_twin.sims.draw_force import sim as S
    orig = S._root_diag
    if getattr(orig, "_limb_twin", False):
        return

    def wrap(root_m, rs, s_arr, m_arr, ei, ea, e_mpa, t, nl, clamp, th0):
        out = orig(root_m, rs, s_arr, m_arr, ei, ea, e_mpa, t, nl, clamp, th0)
        out["_raw"] = dict(s_nodes=[float(v) for v in root_m.s], w=[float(v) for v in rs["w"]],
                           th=[float(v) for v in rs["th"]], s_eval=[float(v) for v in rs["s_eval"]],
                           m_stat=[float(v) for v in rs["m_stat"]], p_comp=float(rs["p_comp"]),
                           shorten=float(rs["shorten"]), s_free=[float(v) for v in s_arr],
                           m_free=[float(v) for v in m_arr], ei=float(ei), ea=float(ea), e_mpa=float(e_mpa),
                           t=float(t), nl=int(nl), clamp=[float(v) for v in clamp], th0=float(th0))
        return out

    wrap._limb_twin = True
    S._root_diag = wrap


def _setup(E, dlp=0.0, rk_mult=1, draw_step=None):
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.twin import build as B
    defn = B.load_definition("p2_sized")
    defn["cable_post_B"]["cable_length_change_mm"]["value"] = DLS_TODAY  # t 0.715 (STR-REPOSE dls(T_TODAY))
    design = B.build_design(defn)
    design.limbs_strings.E_GPa = E
    design.limbs_strings.delta_Lp_mm = float(design.limbs_strings.delta_Lp_mm) + dlp
    design.solver.elastica_rk4_steps = int(design.solver.elastica_rk4_steps) * rk_mult
    if draw_step is not None:  # past-brace poses use only the brace: a coarse draw walk (brace checked unchanged)
        design.solver.draw_step_mm = draw_step
    cad = load_snapshot(B._v(defn, "cad_snapshot"))
    return B, defn, design, cad


def solve(E=37.0, refine=1, rk_mult=1, dlp=0.0, draw_step=None):
    """draw_force with STR-REPOSE's crown + TPU root; returns (out dict, extras)."""
    _patch()
    import twin_compare as tc
    from px2_twin.sims.draw_force.root import RootOption, TipGrip
    from px2_twin.sims.draw_force.sim import SIM
    B, defn, design, cad = _setup(E, dlp, rk_mult, draw_step)
    p = tc._profile("f_R300e")
    root = RootOption(geometry=tc.ProfileGeometry(prof="f_R300e", crown_edge_s=tuple(p.crown_edge_s)),
                      record_profile=True, refine=refine, s_junction=S_JUNCTION, tpu_E_MPa=30.0)
    seats = B.string_seats(defn)
    seat_kw = {"points_seat": seats["nut"].kink, "hook_seat": seats["sliders"].kink} if seats else {}
    out, checks, probes, ex = SIM._solve(design, cad, probe_string_xs=[], length_kink_y=float(B._v(defn, "length_kink_y")),
                                         root=root, tip=TipGrip(), cam_polylines=B.cam_polylines(defn, design),
                                         **seat_kw)
    d = out.model_dump(mode="json")
    return d, ex, (B, defn, design, cad)


def beta_of(d, ctx, base_brace):
    """Bow beta of this brace pose (past_brace's coordinate, negative past brace): the primary length from the cam to
    the nock held at the base brace x, base pose minus this pose (so beta = 0 at the base brace exactly). Path: the
    string's length kink (length_kink_y) with the snapshot's hook arc radius."""
    from px2_twin.sims.draw_force.sim import _primary_wrap
    B, defn, design, cad = ctx
    (p1, s1, tau1), _ = B.cam_polylines(defn, design)
    ky, r = float(B._v(defn, "length_kink_y")), float(cad.hook_pin_r_mm)
    xb0 = float(base_brace["x_B"])

    def L(axle, phi):
        return float(_primary_wrap(p1, s1, tau1, ky, r, np.array(axle, float), float(phi), xb0 + r)["L"])

    b = d["brace"]
    return L(base_brace["axle_xy"], base_brace["phi_deg"]) - L(b["axle_xy"], b["phi_deg"])


def state_record(pt, raw, rk_n):
    """Field along the whole limb from the captured root state and the re-shot free elastica."""
    from px2_twin.sims.draw_force.root import TipGrip
    tip = TipGrip()
    ei, ea, t = raw["ei"], raw["ea"], raw["t"]
    clamp = np.array(raw["clamp"])
    th0 = raw["th0"]
    t0 = np.array([math.cos(th0), math.sin(th0)])
    n0 = np.array([-math.sin(th0), math.cos(th0)])
    fx, fy = float(pt["Fx_N"]), float(pt["Fy_N"])
    # free span, draw_force's RK4 (same arithmetic as sim.shoot_limb with the root option)
    s_n, w, th_r = np.array(raw["s_nodes"]), np.array(raw["w"]), np.array(raw["th"])
    lfree_r = tip.free_length_mm - S_JUNCTION
    h = lfree_r / rk_n
    p0 = clamp + t0 * (S_JUNCTION - raw["shorten"]) + n0 * float(w[-1])
    x, y, th, m = float(p0[0]), float(p0[1]), th0 + float(th_r[-1]), float(raw["m_free"][0])
    rec = [(x, y, th, m)]
    inv = 1.0 / ei
    for _ in range(rk_n):
        c1, s1 = math.cos(th), math.sin(th)
        k1 = (c1, s1, m * inv, -(c1 * fy - s1 * fx))
        th2, m2 = th + 0.5 * h * k1[2], m + 0.5 * h * k1[3]
        c2, s2 = math.cos(th2), math.sin(th2)
        k2 = (c2, s2, m2 * inv, -(c2 * fy - s2 * fx))
        th3, m3 = th + 0.5 * h * k2[2], m + 0.5 * h * k2[3]
        c3, s3 = math.cos(th3), math.sin(th3)
        k3 = (c3, s3, m3 * inv, -(c3 * fy - s3 * fx))
        th4, m4 = th + h * k3[2], m + h * k3[3]
        c4, s4 = math.cos(th4), math.sin(th4)
        k4 = (c4, s4, m4 * inv, -(c4 * fy - s4 * fx))
        x += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        y += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        th += h / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
        m += h / 6 * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])
        rec.append((x, y, th, m))
    tr = np.array(rec)
    tv, nv = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)])
    axle = np.array([x, y]) + tip.axle_offset_local[0] * tv + tip.axle_offset_local[1] * nv
    axle_err = float(np.linalg.norm(axle - np.array(pt["axle_xy"], float)))
    m_err = float(np.abs(tr[:, 3] - np.array(raw["m_free"])).max())
    s_f = S_JUNCTION + np.linspace(0.0, lfree_r, rk_n + 1)
    n_f = -(fx * np.cos(tr[:, 2]) + fy * np.sin(tr[:, 2]))  # compression +, two limbs
    # root segment: M by statics at the root model's evaluation points (both limbs), N its axial compression
    s_e = np.array(raw["s_eval"])
    m_e = np.array(raw["m_stat"])
    # sign: the root's statics moment and the elastica moment are the same quantity at the junction
    sgn = 1.0 if abs(m_e[-1] - tr[0, 3]) <= abs(m_e[-1] + tr[0, 3]) else -1.0
    m_e = sgn * m_e
    keep = s_e < S_JUNCTION - 1e-9
    s_all = np.r_[s_e[keep], s_f]
    m_all = np.r_[m_e[keep], tr[:, 3]]
    n_all = np.r_[np.full(int(keep.sum()), float(raw["p_comp"])), n_f]
    kappa = m_all / ei
    eps_m = -n_all / ea
    c = t / 2.0
    top = (-kappa * c + eps_m) * 100.0
    bot = (kappa * c + eps_m) * 100.0
    mag = np.maximum(np.abs(top), np.abs(bot))
    k = int(np.argmax(mag))
    # centreline: root (small-slope beam on the clamp line) then the free elastica
    s_rn = s_n[s_n < S_JUNCTION - 1e-9]
    xy_root = clamp[None, :] + s_rn[:, None] * t0[None, :] + np.interp(s_rn, s_n, w)[:, None] * n0[None, :]
    xy = np.vstack([xy_root, tr[:, :2]])
    s_xy = np.r_[s_rn, s_f]
    e_mpa = raw["e_mpa"]
    return dict(
        f_beam_N=[fx, fy], m0_Nmm=float(tr[0, 3]), axle_err_mm=axle_err, m_reshoot_err_Nmm=m_err,
        moment_sign_root=sgn, junction_moment_jump_Nmm=float(abs(m_e[-1] - tr[0, 3])),
        axle=pt["axle_xy"], tip_deg=pt["tip_deg"], tip_free_end_B=[float(x), float(y)],
        peak_strain_pct=float(mag[k]), peak_s_mm=float(s_all[k]),
        peak_bending_pct=float(abs(kappa[k]) * c * 100.0), membrane_pct_at_peak=float(eps_m[k] * 100.0),
        fibre_stress_MPa=float(mag[k] / 100.0 * e_mpa), u_life=float(mag[k] / LIFE_STRAIN_PCT),
        margin_life=float(LIFE_STRAIN_PCT / mag[k]),
        strain_total_sim=float(pt["strain_total_pct"]),
        root=dict(crown_N_per_limb=pt_root(pt, "crown_R_N_per_limb"), tpu_N_per_limb=pt_root(pt, "cushion_R_N_per_limb")),
        field=dict(s=[round(float(v), 4) for v in s_all], kappa_per_mm=[float(f"{v:.6e}") for v in kappa],
                   eps_m_pct=[float(f"{v * 100:.6e}") for v in eps_m], E_MPa=e_mpa, c_mm=c),
        centreline=dict(s=[round(float(v), 4) for v in s_xy], xy=[[round(float(a), 4), round(float(b), 4)] for a, b in xy]),
    )


def pt_root(pt, key):
    return pt.get("_root", {}).get(key)


def _pt(d, ex, which):
    if which == "brace":
        pt, r = dict(d["brace"]), ex["brace"]
    else:
        pt, r = dict(d["points"][-1]), ex["points"][-1]
    pt["_root"] = {k: v for k, v in r.items() if k != "_raw"}
    return pt, r["_raw"]


def run_case(case):
    t0 = time.time()
    res = {}
    if case in ("base", "e40", "fine"):
        E = 40.0 if case == "e40" else 37.0
        refine, mult = (2, 2) if case == "fine" else (1, 1)
        d, ex, ctx = solve(E, refine, mult)
        rk_n = max(20, int(ctx[2].solver.elastica_rk4_steps))
        for which in ("brace", "full"):
            pt, raw = _pt(d, ex, which)
            res[which] = state_record(pt, raw, rk_n)
            res[which]["root_diag"] = pt["_root"]
        b = d["brace"]
        res["base_brace"] = dict(x_B=b["x_B"], axle_xy=b["axle_xy"], phi_deg=b["phi_deg"])
        res["summary"] = dict(U=d["stored_energy_J"], peak_strain=d["peak_strain_pct"], brace_axle=b["axle_xy"],
                              full_axle=d["points"][-1]["axle_xy"], full_phi=d["points"][-1]["phi_deg"],
                              brace_phi=b["phi_deg"], rk_n=rk_n, refine=refine)
    elif case.startswith("past"):
        refine, mult = (2, 2) if case.endswith("_fine") else (1, 1)
        base = json.loads((SCR / "base.json").read_text(encoding="utf-8"))
        bb = base["base_brace"]
        cache = {}

        def beta_at(dlp):
            if dlp not in cache:
                d, ex, ctx = solve(37.0, refine, mult, dlp, draw_step=DRAW_STEP_PAST)
                cache[dlp] = (beta_of(d, ctx, bb), d, ex, ctx)
                print(f"  dLp {dlp:+.4f} beta {cache[dlp][0]:+.4f} ({time.time() - t0:.0f} s)", flush=True)
            return cache[dlp][0]

        which = "shot" if "shot" in case else "dry"
        for name, target in (("shot_peak_154gr", BETA_SHOT), ("dry_fire", BETA_DRY)):
            if not name.startswith(which):
                continue
            if case.endswith("_fine"):  # same extra string length as the base case: the same pose definition
                prev = json.loads((SCR / f"past_{which}.json").read_text(encoding="utf-8"))
                x1 = prev[name]["dLp_mm"]
            else:
                x0, x1 = SEED.get(name, (0.0, -target))  # beta ~ -dL to first order
                f0, f1 = beta_at(x0) - target, beta_at(x1) - target
                for _ in range(8):
                    if abs(f1) < 1e-10:
                        break
                    x0, x1, f0 = x1, x1 - f1 * (x1 - x0) / (f1 - f0), f1
                    f1 = beta_at(x1) - target
            beta_at(x1)
            beta, d, ex, ctx = cache[x1]
            rk_n = max(20, int(ctx[2].solver.elastica_rk4_steps))
            pt, raw = _pt(d, ex, "brace")
            r = state_record(pt, raw, rk_n)
            r.update(dLp_mm=x1, beta_mm=beta, beta_target_mm=target, root_diag=pt["_root"])
            res[name] = r
    res["secs"] = round(time.time() - t0, 1)
    SCR.mkdir(parents=True, exist_ok=True)
    (SCR / f"{case}.json").write_text(json.dumps(res, indent=0, default=str), encoding="utf-8", newline="\n")
    for k, v in res.items():
        if isinstance(v, dict) and "peak_strain_pct" in v:
            print(f"{case} {k}: peak {v['peak_strain_pct']:.4f} % at s {v['peak_s_mm']:.2f}, axle err {v['axle_err_mm']:.1e}"
                  f", m err {v['m_reshoot_err_Nmm']:.1e}, junction jump {v['junction_moment_jump_Nmm']:.2f} N mm"
                  f", sim strain_total {v['strain_total_sim']:.4f}", flush=True)
    print(f"{case} done in {res['secs']} s", flush=True)




# ------------------------------------------------------------------------------------------- assemble (no solve)
SRC = {
    "brace": ("base", "brace", "draw_force brace, crown f_R300e + TPU root (STR-REPOSE Preload), p2_sized E37 t 0.715",
              "latched"),
    "latched": ("base", "full", "draw_force full draw, string on the nut seat (STR-REPOSE Load), crown f_R300e + TPU "
                "root, p2_sized E37 t 0.715", "latched"),
    "latched_E40": ("e40", "full", "as latched at E 40 GPa (pre-12-14 upper E, conservative)", "latched"),
    "shot_peak_154gr": ("past_shot", "shot_peak_154gr", "past brace at the bow beta of the 154 gr clamp stop peak "
                        "(FE-LIMB shot re-run), brace of a longer primary string, crown f_R300e + TPU root, E37",
                        "shot_peak"),
    "dry_fire": ("past_dry", "dry_fire", "past brace at DRY-PAST case (a)'s dry-fire peak beta, brace of a longer "
                 "primary string, crown f_R300e + TPU root, E37", "dry_fire"),
}
FINE = {"base": "fine", "past_shot": "past_shot_fine", "past_dry": "past_dry_fine"}


def assemble():
    res = json.loads(OUT.read_text(encoding="utf-8"))
    old = res.get("rigid_12_09") or dict(states=res["states"], model=res["model"],
                                         twin_pose_centreline=res["twin_pose_centreline"],
                                         dynamic_membrane_bound=res["dynamic_membrane_bound"])
    runs = {}

    def run(name):
        if name not in runs:
            runs[name] = json.loads((SCR / f"{name}.json").read_text(encoding="utf-8"))
        return runs[name]

    states = {}
    for name, (case, key, src, grp) in SRC.items():
        r = dict(run(case)[key])
        cl = r.pop("centreline")
        # the twin field starts at the clamp point (s 0), as FE-LIMB's: behind it the limb is inside the holders and the
        # twin draws LIMB-ROOT's 2D crown field there (LIMB-ROOT-TWIN, s -58..30); the whole-limb profile, root segment
        # included, is kept in 'field_full' and the peak above is the whole limb's
        fs = np.array(r["field"]["s"])
        keep = fs >= -1e-9
        r["field_full"] = r["field"]
        r["field"] = dict(r["field"], s=[v for v, k in zip(r["field"]["s"], keep) if k],
                          kappa_per_mm=[v for v, k in zip(r["field"]["kappa_per_mm"], keep) if k],
                          eps_m_pct=[v for v, k in zip(r["field"]["eps_m_pct"], keep) if k])
        rec = dict(src=src, case_group=grp, converged=bool(r["axle_err_mm"] < 1e-6 and r["m_reshoot_err_Nmm"] < 1e-6),
                   **{k: v for k, v in r.items() if k not in ("root_diag",)})
        rec["root_contacts"] = {k: r["root_diag"].get(k) for k in ("crown_R_N_per_limb", "crown_s", "cushion_R_N_per_limb",
                                                                     "rear_R_N_per_limb", "rear_s", "root_rotation_deg",
                                                                     "peak_strain_where", "strain_total_root_pct",
                                                                     "strain_free_max_pct")}
        rec["f_sim"] = r["f_beam_N"]
        rec["f_vs_sim_pct"] = 0.0  # the end force is the sim's own (captured), the re-shot axle checks it
        if name == "latched_E40":
            rec["E_GPa"] = 40.0
        if name == "shot_peak_154gr":
            rec["shot_rerun"] = old["states"]["shot_peak_154gr"]["shot_rerun"]
            rec["clamp_peak_dynamic_N"] = old["states"]["shot_peak_154gr"].get("clamp_peak_dynamic_N")
            rec["limb_end_peak_dynamic_N"] = old["states"]["shot_peak_154gr"].get("limb_end_peak_dynamic_N")
        if name == "dry_fire":
            rec["clamp_peak_dynamic_N_twin"] = old["states"]["dry_fire"].get("clamp_peak_dynamic_N_twin")
        fn = FINE.get(case)
        if fn and (SCR / f"{fn}.json").exists():
            p2 = run(fn)[key]["peak_strain_pct"]
            rec["two_density"] = dict(root_refine=[1, 2], rk_steps=[60, 120], peak_pct=[r["peak_strain_pct"], p2],
                                      change_pct=(p2 - r["peak_strain_pct"]) / r["peak_strain_pct"] * 100.0)
        states[name] = rec
        if name == "latched":
            centre = cl
    # dynamic bound: the same loads as FE-LIMB (shot_dynamics clamp peaks, DRY-PAST tip loads) on EA at E37
    ea2 = states["latched"]["field"]["E_MPa"] * (old["model"]["EA_two_limbs_N"] / old["model"]["E_MPa"])
    dyn = []
    for b in old["dynamic_membrane_bound"]:
        add = b["load_N"] / ea2 * 100.0
        tot = states[b["state"]]["peak_strain_pct"] + add
        dyn.append(dict(state=b["state"], load_N=b["load_N"], source=b["source"], membrane_add_pct=add, bound_pct=tot,
                        u_life=tot / LIFE_STRAIN_PCT))
    s0 = centre["s"][0]
    out = dict(res)
    out["rigid_12_09"] = old
    out["states"] = states
    out["dynamic_membrane_bound"] = dyn
    out["twin_pose_centreline"] = dict(
        src="LIMB-TWIN: draw_force full draw (STR-REPOSE Load), crown f_R300e + TPU root, p2_sized E37 t 0.715: root "
            "model nodes from the butt, then the free elastica to s 212 (the LimbClamp mouth); s from the clamp point",
        s0_mm=s0, xy=centre["xy"])
    out["model"] = dict(E_MPa=states["latched"]["field"]["E_MPa"], section="stadium 30 x 5", limbs_per_cam=2,
                        clamp_B=old["model"]["clamp_B"], clamp_angle_deg=old["model"]["clamp_angle_deg"],
                        root="RootOption crown f_R300e (LIMB-CROWN2) + TPU pad E 30 MPa (assumed), s_junction 22",
                        free_span_start_mm=S_JUNCTION,
                        free_length_mm=212.0, axle_offset_local=[10.0, 7.76], field_s_range_mm=[0.0, 212.0], field_full_s_range_mm=[s0, 212.0],
                        EA_two_limbs_N=ea2, build="p2_sized", take_up_mm=T_TODAY)
    out["ccx_check_note"] = ("CalculiX NLGEOM check of FE-LIMB's elastica (12-09, rigid latched state in rigid_12_09): "
                             "it validates the free-span beam the crown + TPU solve shares (same RK4 elastica); the root "
                             "segment's FE check is LIMB-CROWN2's 2D FE with the TPU (-0.695 % compression face)")
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    for k, v in states.items():
        print(f"{k:16s} peak {v['peak_strain_pct']:.4f} % at s {v['peak_s_mm']:.2f} u {v['u_life']:.3f} "
              f"two-density {v.get('two_density', {}).get('change_pct')}")


if __name__ == "__main__":
    for c in sys.argv[1:]:
        assemble() if c == "assemble" else run_case(c)
