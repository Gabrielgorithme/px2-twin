"""STR-REPOSE: brace (Preload) and full-draw (Load) poses of p2_sized re-solved with the crown f_R300e + the
pre-squeezed TPU cushion in draw_force's two-support root (STR-10 RootOption), and the Tensioner take-up cases.

One case per call (cases run in separate processes, at most 4 at once):
    python docs/str_repose/solve.py <case> [<case> ...]     -> scratch/str_repose/<case>.json
    python docs/str_repose/solve.py --list

Root models
-----------
* rigid: the twin's own clamp (what the twin and CAD-A2 used).
* crown: RootOption on LIMB-CROWN2's f_R300e (docs/fe/limb_crown/twin_compare.ProfileGeometry), CAD tip grip, no
  cushion (the coordinator's 12-16 string audit ran this one, with the root segment ending at s 22: the audit_* cases).
  Here the root segment runs to s 28, past the crown's end (s 27.49), so the full-draw contact can sit where it falls.
* crown_tpu: the same plus the LimbCushion as a preloaded Winkler foundation: flat at n +2.000 (CAD, LIMB-ROOT read;
  the limb's tension face sits at n +2.85 over the crown apex, so 0.85 mm squeeze at rest), 7.5 mm thick, 5.0 mm
  wide, E 30 MPa (TPU 95A, assumed), exactly LIMB-CROWN section 4's model (141 N per limb at full draw there).

Take-up t (mm of cable taken up at the Tensioner from the CAD cable 157.58 / 165.58 mm): the twin's cable change
dLs = -3.30 mm is t = 0.715 (TWIN-FIX4 item 3); dLs(t) = -3.30 - (t - 0.715).

Shot cases (rigid twin build, as-built tip 73.08 g per side, E37-SWITCH's assumption): shot_energy + shot_dynamics at
E35 (energy, the 11 J floor is judged at nominal) and E37 (loads, the design case).
Labels: everything simulated; TPU modulus, limb material, tip mass assumed.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "docs" / "fe" / "limb_root"))
sys.path.insert(0, str(REPO / "docs" / "fe" / "limb_crown"))
OUT = REPO / "scratch" / "str_repose"

import numpy as np  # noqa: E402

TIP_AS_BUILT_G = 73.08  # BOW-CAD / E37-SWITCH (A. Cam with HK0608 72.89 g + 0.19 g POM spacers), assumed
T_TODAY = 0.715
# root segment end: past f_R300e's crown end s 27.49 (RootOption's default 22.0 was set for the R 100 crown, which
# ended at 20.91); the free elastica starts here and runs to the CAD tip grip (free length 212 from s 0)
S_JUNCTION = 28.0
DLS_TODAY = -3.30


def dls(t):
    return DLS_TODAY - (t - T_TODAY)


# name -> (build, root, E, take-up, extra)
CASES = {
    "pick_rigid_E37": ("p2_pick", "rigid", 37.0, None, {}),
    "sized_rigid_E37_t0.71": ("p2_sized", "rigid", 37.0, 0.715, {}),
    "sized_rigid_E37_t1.2": ("p2_sized", "rigid", 37.0, 1.2, {}),
    "sized_rigid_E37_t1.64": ("p2_sized", "rigid", 37.0, 1.64, {}),
    # the coordinator's 12-16 audit model (root segment ends at s 22: f_R300e reaches s 27.49, so the full-draw contact
    # is pinned at the junction there; kept only as the reproduction of the audit's row)
    "audit_crown_sj22_E37_t0.71": ("p2_sized", "crown", 37.0, 0.715, {"sj": 22.0}),
    "audit_crowntpu_sj22_E37_t0.71": ("p2_sized", "crown_tpu", 37.0, 0.715, {"sj": 22.0}),
    # this task's model: junction past the crown's end (s 27.49)
    "sized_crown_E37_t0.71": ("p2_sized", "crown", 37.0, 0.715, {}),
    "sized_crowntpu_E37_t0.71": ("p2_sized", "crown_tpu", 37.0, 0.715, {}),
    "sized_crowntpu_E37_t1.2": ("p2_sized", "crown_tpu", 37.0, 1.2, {}),
    "sized_crowntpu_E37_t1.64": ("p2_sized", "crown_tpu", 37.0, 1.64, {}),
    # sensitivity (rule 2), today's take-up
    "sens_crowntpu_E35_t0.71": ("p2_sized", "crown_tpu", 35.0, 0.715, {}),
    "sens_crowntpu60_E37_t0.71": ("p2_sized", "crown_tpu", 37.0, 0.715, {"tpu_E": 60.0}),
    "sens_crowntpu_sq110_E37_t0.71": ("p2_sized", "crown_tpu", 37.0, 0.715, {"cushion_n": 1.75}),
    "sens_crowntpu_refine2_E37_t0.71": ("p2_sized", "crown_tpu", 37.0, 0.715, {"refine": 2}),
    "sens_crowntpu_sj32_E37_t0.71": ("p2_sized", "crown_tpu", 37.0, 0.715, {"sj": 32.0}),
    "probe_sj24": ("p2_sized", "crown_tpu", 37.0, 0.715, {"sj": 24.0}),
    "probe_sj25": ("p2_sized", "crown_tpu", 37.0, 0.715, {"sj": 25.0}),
    "probe_sj26": ("p2_sized", "crown_tpu", 37.0, 0.715, {"sj": 26.0}),
    "probe_sj27": ("p2_sized", "crown_tpu", 37.0, 0.715, {"sj": 27.0}),
    # shots (rigid twin build, as-built tip)
    "shot_E35_t0.71": ("p2_sized", "shot", 35.0, 0.715, {}),
    "shot_E35_t1.2": ("p2_sized", "shot", 35.0, 1.2, {}),
    "shot_E35_t1.64": ("p2_sized", "shot", 35.0, 1.64, {}),
    "shot_E37_t0.71": ("p2_sized", "shot", 37.0, 0.715, {}),
    "shot_E37_t1.2": ("p2_sized", "shot", 37.0, 1.2, {}),
    "shot_E37_t1.64": ("p2_sized", "shot", 37.0, 1.64, {}),
}


def _dump(o):
    return o if isinstance(o, dict) else o.model_dump(mode="json")


def _setup(build, E, t):
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.twin import build as B
    defn = B.load_definition(build)
    if t is not None:
        defn["cable_post_B"]["cable_length_change_mm"]["value"] = dls(t)
    design = B.build_design(defn)
    design.limbs_strings.E_GPa = E
    cad = load_snapshot(B._v(defn, "cad_snapshot"))
    return B, defn, design, cad


def _paths(defn, design, cad, out, B, st, pin_x=None, pin_y=None, pin_r=None):
    """String and cable centreline paths (frame B) at one solved state: wrapped track (cam track start -> tangent),
    then the free span (primary: to the nut / kink arc and down to y 0; cable: to the cable post)."""
    from px2_twin.sims.draw_force import sim as S
    (p1, s1, tau1), (p2, s2, tau2) = B.cam_polylines(defn, design)
    axle = np.array(st["axle"], float)
    phi = float(st["phi"])
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))

    def to_b(P):
        P = np.asarray(P, float)
        return np.c_[axle[0] + P[:, 0] * c - P[:, 1] * s, axle[1] + P[:, 0] * s + P[:, 1] * c]

    post = np.array(design.limbs_strings.secondary_post_B, float)
    sc = S._secondary_wrap(p2, s2, tau2, post, axle, phi)
    if pin_x is None:
        pr = S._primary_wrap(p1, s1, tau1, 0.0, 0.0, axle, phi, None)
    else:
        pr = S._primary_wrap(p1, s1, tau1, pin_y, pin_r, axle, phi, pin_x)

    def wrapped(P, sc_, t_end):
        i = int(np.argmin(np.hypot(*(to_b(P) - t_end).T)))
        W = to_b(P[: i + 1])
        return np.vstack([W, t_end[None, :]])

    prim = wrapped(p1, s1, pr["t"])
    cab = wrapped(p2, s2, sc["t"])
    if pin_x is None:
        prim_free = np.array([pr["t"], [pr["t"][0], 0.0]])
    else:
        u = pr["u"]
        # kink arc centre (pin_x, pin_y) radius pin_r: string leaves the arc toward the cam along -u
        beta = math.acos(float(np.clip(-u[1], -1.0, 1.0)))
        a = np.linspace(0.0, beta, 12)
        arc = np.c_[pin_x - pin_r * np.cos(a), pin_y + pin_r * np.sin(a)][::-1]
        prim_free = np.vstack([pr["t"][None, :], arc, [[pin_x - pin_r, 0.0]]])
    r3 = lambda A: [[round(float(x), 4), round(float(y), 4)] for x, y in np.asarray(A)]  # noqa: E731
    wrap_arc = lambda P, sw: float(sw)  # noqa: E731
    return dict(
        primary_wrapped=r3(prim), primary_free=r3(prim_free), primary_length_check=round(float(pr["L"]), 4),
        cable_wrapped=r3(cab), cable_free=r3(np.array([sc["t"], post])), cable_length_check=round(float(sc["L"]), 4),
        cable_tangent=r3([sc["t"]])[0], cable_span=round(float(sc["span"]), 4),
        cable_wrap_len=round(float(sc["L"] - sc["span"]), 4), primary_tangent=r3([pr["t"]])[0],
    )


def run_pose(name, build, root_kind, E, t, extra):
    B, defn, design, cad = _setup(build, E, t)
    from px2_twin.sims.draw_force.root import RootOption, TipGrip
    from px2_twin.sims.draw_force.sim import SIM
    root = tip = None
    if root_kind in ("crown", "crown_tpu"):
        import twin_compare as tc
        p = tc._profile("f_R300e")
        gkw = dict(prof="f_R300e", crown_edge_s=tuple(p.crown_edge_s))
        if "cushion_n" in extra:
            gkw["cushion_flat_n"] = extra["cushion_n"]
        okw = dict(geometry=tc.ProfileGeometry(**gkw), record_profile=True, refine=extra.get("refine", 1),
                   s_junction=extra.get("sj", S_JUNCTION))
        if root_kind == "crown_tpu":
            okw["tpu_E_MPa"] = extra.get("tpu_E", 30.0)
        root = RootOption(**okw)
        tip = TipGrip()
    seats = B.string_seats(defn)
    seat_kw = {"points_seat": seats["nut"].kink, "hook_seat": seats["sliders"].kink} if seats else {}
    x_lat = float(B._v(defn, "latched_x_B"))
    out, checks, probes, ex = SIM._solve(design, cad, probe_string_xs=[x_lat],
                                         length_kink_y=float(B._v(defn, "length_kink_y")), root=root, tip=tip,
                                         cam_polylines=B.cam_polylines(defn, design), **seat_kw)
    d = _dump(out)
    b = d["brace"]
    f = d["points"][-1]
    ot = d.get("overtravel_points") or []
    pr = _dump(probes[0]) if probes and probes[0] is not None else None
    pin_r = d.get("kink_r_mm")
    res = dict(case=name, build=build, root=root_kind, E=E, take_up=t, dLs=dls(t) if t is not None else None,
               extra=extra, Lp=d["Lp_mm"], Ls=d["Ls_mm"], Lp0=d["Lp0_mm"], Ls0=d["Ls0_mm"],
               U=d["stored_energy_J"], peak_hook=d["peak_hook_N"], peak_strain=d["peak_strain_pct"],
               stroke=d["stroke_mm"], cam_rot=d["cam_rotation_deg"], kink_y=d.get("kink_y_B"), kink_r=pin_r,
               brace=b, full=f, latched=pr,
               rear_stop=(max(ot, key=lambda q: q["draw_mm"]) if ot else None),
               rear_stop_peak_hook=max((q["hook_N"] for q in ot), default=None),
               rear_stop_peak_strain=max((q["strain_pct"] for q in ot), default=None),
               checks=[_dump(c) for c in checks])
    if ex is not None:
        res["root_brace"] = ex["brace"]
        res["root_full"] = ex["points"][-1]
        res["root_latched"] = ex["probes"][0] if ex["probes"] else None
        res["root_rear_stop"] = ex["overtravel"][-1] if ex["overtravel"] else None
    st_b = dict(axle=b["axle_xy"], phi=b["phi_deg"])
    st_f = dict(axle=f["axle_xy"], phi=f["phi_deg"])
    res["paths_brace"] = _paths(defn, design, cad, out, B, st_b)
    pin_x_full = f["string_x_B"] + (f.get("kink_r_mm") or pin_r)
    res["paths_full"] = _paths(defn, design, cad, out, B, st_f, pin_x=pin_x_full, pin_y=f["kink_y_B"],
                               pin_r=f.get("kink_r_mm") or pin_r)
    res["cable_post_B"] = list(design.limbs_strings.secondary_post_B)
    res["limb_clamp_B"] = list(cad.limb.clamp_B)
    res["limb_clamp_angle_deg"] = cad.limb.clamp_angle_deg
    res["cad_poses"] = dict(load=_dump(cad.load_pose), brace=_dump(cad.brace_pose) if getattr(cad, "brace_pose", None) else None)
    return res


def run_shot(name, build, E, t):
    B, defn, design, cad = _setup(build, E, t)
    from px2_twin.core.engine import TwinEngine
    eng = TwinEngine()
    polys = B.cam_polylines(defn, design)
    lky = float(B._v(defn, "length_kink_y"))
    x_lat = float(B._v(defn, "latched_x_B"))
    seats = B.string_seats(defn)
    seat_kw = {"points_seat": seats["nut"].kink, "hook_seat": seats["sliders"].kink}
    df = eng.sims["draw_force"]
    out_df, _, probes, _ = df._solve(design, cad, probe_string_xs=[x_lat], length_kink_y=lky, cam_polylines=polys,
                                     **seat_kw)
    latched = B._probe_dict(x_lat, probes[0] if probes else None, out_df)
    cs_out, _ = eng.sims["carriage_statics"].run(design, cad, {"draw_force": out_df})
    cam_ov = dict(B.cam_mass_overrides(defn, design, cad) or {})
    cam_ov["tip_assembly_total"] = {"value": TIP_AS_BUILT_G, "provenance": "assumed",
                                    "source": "BOW-CAD as-built tip (E37-SWITCH)"}
    shim = B._latched_shim(x_lat, None)
    se_out, _ = eng.sims["shot_energy"].run(design, cad, {"draw_force": out_df, "latch_contact": shim})
    nut_kw = {"nut_kink": seats["nut"].kink_y_B, "nut_kink_r": seats["nut"].kink_r_mm}
    nky, nkr = B.nock_kink(defn)
    if nkr is not None:
        nut_kw["nock_kink_r"] = nkr
    sd_out, _ = eng.sims["shot_dynamics"].run(
        design, cad, {"draw_force": out_df, "latch_contact": shim, "shot_energy": se_out}, nock_kink_y=nky,
        length_kink_y=lky, bolts_gr=tuple(float(g) for g in B._v(defn, "bolts_gr")),
        ea_n=float(B._v(defn, "ea_kN")) * 1e3, cam_polylines=polys, calibration=cam_ov, **nut_kw)
    d_df = _dump(out_df)
    d_cs = _dump(cs_out)
    d_sd = _dump(sd_out)
    return dict(case=name, E=E, take_up=t, dLs=dls(t), tip_g=TIP_AS_BUILT_G, latched=latched,
                U=d_df["stored_energy_J"], peak_strain=d_df["peak_strain_pct"], peak_hook=d_df["peak_hook_N"],
                rear_stop_hook=max((p["hook_N"] for p in d_df["overtravel_points"]), default=None),
                rear_stop_strain=max((p["strain_pct"] for p in d_df["overtravel_points"]), default=None),
                cs={k: v for k, v in d_cs.items() if not isinstance(v, list)},
                se={k: v for k, v in _dump(se_out).items() if not isinstance(v, list)},
                sd={k: v for k, v in d_sd.items() if k != "timeline"})


def main(argv):
    if not argv or argv[0] == "--list":
        print("\n".join(CASES))
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name in argv:
        build, root_kind, E, t, extra = CASES[name]
        t0 = time.time()
        if root_kind == "shot":
            r = run_shot(name, build, E, t)
        else:
            r = run_pose(name, build, root_kind, E, t, extra)
        r["secs"] = round(time.time() - t0, 1)
        (OUT / f"{name}.json").write_text(json.dumps(r, indent=0, default=str), encoding="utf-8", newline="\n")
        msg = {k: r.get(k) for k in ("U", "peak_strain", "peak_hook", "secs")}
        if "brace" in r:
            msg.update(brace_axle=r["brace"]["axle_xy"], brace_phi=r["brace"]["phi_deg"],
                       full_axle=r["full"]["axle_xy"], full_phi=r["full"]["phi_deg"])
        print(name, json.dumps(msg, default=str), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
