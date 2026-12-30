"""STR-08: the limb root at the CylLimbRetainer crown and the limb tip at the LimbClamp exit edges.

    python -m px2_twin.sims.string_opt.clamp_edge run [--build frozen|pick] [--out ...] [--workers 4]
    python -m px2_twin.sims.string_opt.clamp_edge tables docs/strings/clamp_edge_results.json
    python -m px2_twin.sims.string_opt.clamp_edge tables docs/strings/clamp_edge_pick_results.json

--build pick (Run 2): STR-03's build, preset str03_pick_camD_30x5 with cam D as cam_polylines, 25 mm bearing flat,
crown sweep R 100..R 40, the cushion range, and the tip's axial load path (tip_axial: friction grip vs a positive
end stop; audit STR-08.1 F1). --build frozen (default) is Run 1's study, unchanged.

Every root case is a full draw_force run (whole mechanism solved at every draw position) with STR-10's
two-support root and the CAD tip grip, on preset frozen_2026_11_29, snapshot 2026-11-29_baseline. Only the
retainer geometry (and the cushion stiffness, for the elastically supported cases) changes. At brace, full
draw and the rear stop the solved root segment (w, w', M by statics) is post-processed:
- surface strain on both faces along the root, bending + membrane;
- the contact pressure on the limb at the retainer and at the rear holder: 2D line contact
  (contact_line.solve_adaptive) on the gap between the solved limb face and the part's CAD surface, three
  discretisations (n 120 / 240 / 480 strips) for convergence; optional thin liner on the retainer;
- where the limb leaves the metal and the strain there as a fraction of the limb's peak strain;
- the distance from the limb's tension face to the M3x8 tip (CAD-13: tip n 4.5 over s 10.43..13.43).
Tip grip: hand statics on the free elastica's exit loads (assumed rigid slot), Hertz on the exit edge.

Provenance: results simulated (beam model, contact solver) or assumed (hand statics at the tip); E, limb
transverse modulus, liner moduli and edge radius as machined are assumed; geometry is nominal CAD geometry
(CAD-09 2026-12-01_asbuilt_2.json limb_root / limb_tip_clamp, CAD-13 2026-12-01_CAD-13_limb_root_screw.json).
"""

from __future__ import annotations

import argparse
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from px2_twin.sims.string_opt.contact_line import estar, hertz_line, solve_adaptive

PRESET = "frozen_2026_11_29"
# Solved states, outside git: archived with run 1 on 2026-12-30 (FOLDER-CLEANUP); where that archive is absent, a new
# run writes them under this copy's scratch.
_RAW_ARCHIVE = Path("D:/PX2_archive/2026-12_cleanup/PX2work/run/STR.scratch/s08")
RAW = _RAW_ARCHIVE if _RAW_ARCHIVE.is_dir() else Path(__file__).resolve().parents[3] / "scratch" / "clamp_edge"
# Builds. "frozen": Run 1's study (frozen preset, snapshot cam, 20 mm stadium). "pick": STR-03's Prototype 2 build,
# cam D passed as cam_polylines, 30 x 5 stadium limbs, string length measured at the CAD Load kink 3.5236
# (STR-03 build_pick._root: the same call). The retainers and rear holders grow 5 mm outward to bear on the full
# 30 mm (STR-03 handoff L5), so the bearing width is the 25 mm flat (30 - 2 x R 2.5).
BUILDS = {
    "frozen": dict(preset="frozen_2026_11_29", flat_w=15.0, cam_d=False, length_kink_y=None,
                   cache=RAW / "raw", out="docs/strings/clamp_edge_results.json",
                   rigid=dict(N=517.012, U=19.762, eps=1.0004)),
    "pick": dict(preset="str03_pick_camD_30x5", flat_w=25.0, cam_d=True, length_kink_y=3.5236,
                 cache=RAW / "raw_pick", out="docs/strings/clamp_edge_pick_results.json",
                 rigid=dict(N=333.9, U=15.24, eps=0.7700)),
}
APEX_S = 15.3429  # retainer post axis s (CAD-09)
EDGES = (9.7733, 20.9126)  # retainer side faces (CAD-09)
FLAT_W = 15.0  # bearing width: the 20 mm stadium limb's flat (20 - 2 x R 2.5); the crown spans the full width
# assumed materials (not measured): limb transverse to the fibres, 6061-T6
E2_LIMB = 12000.0  # MPa, pultruded E-glass, transverse (assumed; range 8000..16000)
NU_LIMB = 0.30
E_AL, NU_AL = 68900.0, 0.33
# CAD-13 screw tip (M3x8 from the FrontLimbHolder outer face): n 4.5, axis s 11.9345, dia 3
SCREW_TIP_N = 4.5
SCREW_TIP_S = (11.9345 - 1.5, 11.9345 + 1.5)
# liners on the retainer crown (assumed properties; confined thin layer: oedometric modulus)
LINERS = {
    "uhmw0.25": dict(material="UHMW-PE tape", t=0.25, E=700.0, nu=0.45, E_range=(500.0, 1000.0)),
    "tpu1.0": dict(material="TPU 95A printed", t=1.0, E=50.0, nu=0.45, E_range=(25.0, 100.0)),
    "pi0.08": dict(material="polyimide tape, film + silicone adhesive", t=0.08, E=2500.0, nu=0.34, E_range=(1000.0, 3000.0)),
}


def oedometric(e: float, nu: float) -> float:
    return e * (1.0 - nu) / ((1.0 + nu) * (1.0 - 2.0 * nu))


# ------------------------------------------------------------------------------------------------- cases
def geometries() -> dict[str, dict]:
    """Retainer variants (RootGeometry kwargs) and the RootOption extras they need."""
    return {
        "asis": dict(geometry={}, label="retainer as drawn: crown R 100, apex s 15.34, blends R 1.0, squeeze 0.35"),
        "asis_tangent": dict(geometry=dict(crown_shift_n=-0.35), label="as drawn, crown lowered 0.35 (tangent to the straight limb)"),
        "blendR3": dict(geometry=dict(blend_R=3.0), label="crown R 100, end blends R 3.0"),
        "R80": dict(geometry=dict(crown_R=80.0), label="crown R 80 on the same face (apex s 15.34, blends R 1.0)"),
        "R60": dict(geometry=dict(crown_R=60.0), label="crown R 60 on the same face (apex s 15.34, blends R 1.0)"),
        "R50": dict(geometry=dict(crown_R=50.0), label="crown R 50 on the same face (apex s 15.34, blends R 1.0)"),
        "R40": dict(geometry=dict(crown_R=40.0), label="crown R 40 on the same face (apex s 15.34, blends R 1.0)"),
        "R40_blendR2": dict(geometry=dict(crown_R=40.0, blend_R=2.0), label="crown R 40, blends R 2.0"),
        "R60_apex13.34": dict(geometry=dict(crown_R=60.0, crown_apex_s=APEX_S - 2.0),
                              label="crown R 60, apex 2.0 rear of the post axis (s 13.34), blends R 1.0"),
        "R40_tangent": dict(geometry=dict(crown_R=40.0, crown_shift_n=-0.35), label="crown R 40, lowered 0.35 (tangent)"),
    }


FROZEN_GEO = ("asis", "asis_tangent", "blendR3", "R40", "R40_blendR2", "R60_apex13.34", "R40_tangent")


def cases(build: str = "frozen") -> list[dict]:
    if build == "pick":
        return cases_pick()
    c = []
    for g in FROZEN_GEO:  # Run 1 study (R80, R60, R50 are pick-only)
        c.append(dict(id=f"{g}_E35", geo=g, E=35.0))
    c.append(dict(id="R40_E40", geo="R40", E=40.0))  # E-scaling check
    c.append(dict(id="R40_refine2_E35", geo="R40", E=35.0, root=dict(refine=2)))  # beam discretisation
    c.append(dict(id="asis_sj24_E35", geo="asis", E=35.0, root=dict(s_junction=24.0)))  # junction position
    for etpu in (25.0, 50.0, 100.0):  # elastically supported root (cushion preload; SUP 00:45)
        c.append(dict(id=f"asis_tpu{etpu:.0f}w5_E35", geo="asis", E=35.0, root=dict(tpu_E_MPa=etpu, tpu_width_mm=5.0)))
    for e in (35.0, 40.0):
        c.append(dict(id=f"R40_tpu50w5_E{e:.0f}", geo="R40", E=e, root=dict(tpu_E_MPa=50.0, tpu_width_mm=5.0)))
    c.append(dict(id="asis_tpu50w5_E40", geo="asis", E=40.0, root=dict(tpu_E_MPa=50.0, tpu_width_mm=5.0)))
    return c


def cases_pick() -> list[dict]:
    """STR-03's build. Crown sweep R 100 (as drawn) .. R 40 at E 35; checks on the pick; the cushion range."""
    c = [dict(id=f"{g}_E35", geo=g, E=35.0, build="pick") for g in ("asis", "R80", "R60", "R50", "R40")]
    for g in ("asis", "R60", "R40"):
        c.append(dict(id=f"{g}_E40", geo=g, E=40.0, build="pick"))  # E-scaling check, worst E
    c.append(dict(id="R40_refine2_E35", geo="R40", E=35.0, build="pick", root=dict(refine=2)))
    c.append(dict(id="R40_sj24_E35", geo="R40", E=35.0, build="pick", root=dict(s_junction=24.0)))
    for g in ("asis", "R60", "R40"):
        for etpu in (25.0, 50.0, 100.0):
            c.append(dict(id=f"{g}_tpu{etpu:.0f}w5_E35", geo=g, E=35.0, build="pick",
                          root=dict(tpu_E_MPa=etpu, tpu_width_mm=5.0)))
        c.append(dict(id=f"{g}_tpu100w5_E40", geo=g, E=40.0, build="pick", root=dict(tpu_E_MPa=100.0, tpu_width_mm=5.0)))
    return c


# ------------------------------------------------------------------------------------------- post-processing
def _herm(prof: dict):
    s = np.asarray(prof["s"])
    w = np.asarray(prof["w"])
    th = np.asarray(prof["th"])

    def at(x):
        x = np.atleast_1d(np.asarray(x, float))
        e = np.clip(np.searchsorted(s, x, side="right") - 1, 0, len(s) - 2)
        h = s[e + 1] - s[e]
        xi = (x - s[e]) / h
        n0 = 1 - 3 * xi**2 + 2 * xi**3
        n1 = h * (xi - 2 * xi**2 + xi**3)
        n2 = 3 * xi**2 - 2 * xi**3
        n3 = h * (xi**3 - xi**2)
        d0 = (-6 * xi + 6 * xi**2) / h
        d1 = 1 - 4 * xi + 3 * xi**2
        d3 = -2 * xi + 3 * xi**2
        ww = n0 * w[e] + n1 * th[e] + n2 * w[e + 1] + n3 * th[e + 1]
        tt = d0 * w[e] + d1 * th[e] - d0 * w[e + 1] + d3 * th[e + 1]
        return ww, tt

    return at


def face_strains(prof: dict, t: float) -> dict:
    """Bending + membrane strain on both faces along the root segment, % (E-free without the cushion)."""
    s = np.asarray(prof["s_eval"])
    m = np.asarray(prof["m_stat"])
    eb = m * (t / 2.0) / prof["ei"]
    em = -prof["p_comp"] / prof["ea"]
    k = int(np.argmax(np.abs(eb)))
    sg = 1.0 if eb[k] > 0 else -1.0  # the +n (tension) face is in tension at the peak
    return dict(s=s, tension=(sg * eb + em) * 100.0, compression=(-sg * eb + em) * 100.0, bending=np.abs(eb) * 100.0)


def root_contacts(prof: dict, geo_kw: dict, t: float, q_crown: float, q_rear: float, e_star: float,
                  liner_c: float = 0.0, ns=(120, 240, 480)) -> dict:
    from px2_twin.sims.draw_force.root import RootGeometry

    g = RootGeometry(**geo_kw)
    at = _herm(prof)

    def gap_crown(x):
        ww, tt = at(x)
        face = ww - (t / 2.0) * np.sqrt(1.0 + tt**2)
        sn, _ = g.crown_n(np.asarray(x, float))
        return np.where(np.isfinite(sn), face - sn, np.inf)

    def gap_rear(x):
        ww, tt = at(x)
        face = ww + (t / 2.0) * np.sqrt(1.0 + tt**2)
        sn, _ = g.rear_n(np.asarray(x, float))
        return np.where(np.isfinite(sn), sn - face, np.inf)

    out = {}
    cont = prof["contacts"]
    for name, fn, q, lc in (("crown", gap_crown, q_crown, liner_c), ("rear", gap_rear, q_rear, 0.0)):
        pts = [c for c in cont if c[0] == name and c[2] > 0]
        if not pts or q <= 0:
            out[name] = None
            continue
        s_c = float(pts[0][1])
        e0, e1 = (g.crown_edge_s if name == "crown" else (-58.0, -29.0))
        res = []
        for n in ns:
            r = solve_adaptive(fn, s_c, q, e_star, lc, n=n, window=2.5, lo_lim=e0 + 1e-6, hi_lim=e1 - 1e-6)
            res.append(dict(n=n, p_max=r["p_max"], s_lo=r["x_lo"], s_hi=r["x_hi"], width=r["width"], s_pmax=r["x_pmax"],
                            dx=r["dx"], edge_hit=r["edge_hit"]))
        r = res[-1]
        lo_c, hi_c = g.crown_face_s() if name == "crown" else (-56.3, -43.0)
        out[name] = dict(s_point=s_c, q_N_per_mm=q, conv=res, p_max=r["p_max"], s_lo=r["s_lo"], s_hi=r["s_hi"],
                         width=r["width"], s_pmax=r["s_pmax"],
                         on=("blend" if (r["s_hi"] > hi_c or r["s_lo"] < lo_c) else ("crown" if name == "crown" else "flat")),
                         conv_rel=(abs(res[-1]["p_max"] - res[-2]["p_max"]) / res[-1]["p_max"]) if len(res) > 1 else None)
    return out


def screw_gap(prof: dict, t: float) -> float:
    at = _herm(prof)
    zs = np.linspace(*SCREW_TIP_S, 31)
    ww, tt = at(zs)
    return float(SCREW_TIP_N - (ww + (t / 2.0) * np.sqrt(1.0 + tt**2)).max())


def tip_loads(pt) -> dict:
    """Exit loads of the free limb at the LimbClamp (both limbs of a cam): M = r x F (axle - tip), shear and axial
    along the tip direction. pt: DrawPoint."""
    fx, fy = pt.Fx_N, pt.Fy_N
    tip = np.array(pt.limb_xy[-1])
    ax = np.array(pt.axle_xy)
    r = ax - tip
    m = r[0] * fy - r[1] * fx
    a = math.radians(pt.tip_deg)
    tv = np.array([math.cos(a), math.sin(a)])
    nv = np.array([-math.sin(a), math.cos(a)])
    f = np.array([fx, fy])
    return dict(M_Nmm=abs(float(m)), V_N=abs(float(f @ nv)), N_N=float(f @ tv), F_N=float(np.hypot(fx, fy)))


def tip_edge_table(tl: dict, nl: int = 2, flat_w: float = FLAT_W, edges=None) -> list[dict]:
    """Hand statics (assumed): limb in a rigid slot of grip length L, exit-edge force V + M/L on one wall, M/L at
    the inner end on the other; the edge force on the limb flat (15 mm) as a line load; Hertz cylinder-on-flat
    with the edge radius. Wall: 2.0 mm 6061 plate spanning the slot across w, clamped-clamped over 22 mm,
    the edge force as a line load over an effective strip of 10..20 mm along a."""
    m, v = tl["M_Nmm"] / nl, tl["V_N"] / nl
    e_s = estar(E2_LIMB, NU_LIMB, E_AL, NU_AL)
    rows = []
    if edges is None:
        edges = (("as drawn: sharp edge (R 0.05 as machined, assumed)", 20.0, 0.05, None),
                 ("edge R 0.5", 20.0, 0.5, None), ("edge R 1.0", 20.0, 1.0, None),
                 ("edge R 2.0", 20.0, 2.0, None), ("edge R 1.0 + UHMW-PE 0.25 liner", 20.0, 1.0, "uhmw0.25"),
                 ("edge R 1.0 + polyimide tape 0.08", 20.0, 1.0, "pi0.08"),
                 ("grip 30 mm, edge R 1.0", 30.0, 1.0, None))
    for lab, grip, r_edge, liner in edges:
        f_far = m / grip
        f_exit = v + m / grip
        q = f_exit / flat_w
        h = hertz_line(q, r_edge, e_s)
        p = h["p0"]
        if liner:
            # same line-contact solver as the root: cylinder of the edge radius with the liner's compliance
            L = LINERS[liner]
            lc = L["t"] / oedometric(L["E"], L["nu"])
            p = solve_adaptive(lambda x: x**2 / (2.0 * r_edge), 0.0, q, e_s, lc, n=240, window=min(2.5, 0.9 * r_edge))["p_max"]
        span = flat_w + 7.0  # wall span across w between the U base and the spacer (22.0 for the 15 mm flat)
        wall = []
        for bw in (10.0, 20.0):
            mw = f_exit * span / 12.0  # clamped-clamped beam, load spread over the span (fixed-end moment)
            wall.append(mw / (bw * 2.0**2 / 6.0))
        rows.append(dict(case=lab, grip_mm=grip, edge_R_mm=r_edge, F_exit_N_per_limb=f_exit, F_far_N_per_limb=f_far,
                         q_exit_N_per_mm=q, p_edge_MPa=p, hertz_b_mm=h["b"], wall_sigma_MPa=wall))
    return rows


# Tip edges on STR-03's build: the grip as drawn (20 mm) and with a blind slot (limb 3.0 shorter, end wall 3.0
# inside today's 20 mm LimbClamp block, so the grip is 17 mm and the exit and the axle do not move).
PICK_EDGES = (("as drawn: sharp edge (R 0.05 as machined, assumed)", 20.0, 0.05, None),
              ("edge R 1.0", 20.0, 1.0, None), ("edge R 1.5", 20.0, 1.5, None), ("edge R 2.0", 20.0, 2.0, None),
              ("blind slot, grip 17, edge R 1.0", 17.0, 1.0, None), ("blind slot, grip 17, edge R 1.5", 17.0, 1.5, None))
MU_GRIP = (0.15, 0.30)  # glass/epoxy on machined 6061, dry (assumed range; the low end governs)
END_WALL_T = 3.0  # blind-slot end wall along a
END_CHAMFER = 0.5  # limb end-face edge break each side (assumed), so the end face bears over t - 2 x 0.5
SIGMA_Y_6061 = 276.0  # MPa, 6061-T6 yield (assumed, handbook)


def tip_axial(tl: dict, nl: int, flat_w: float, t: float = 5.0, slot_clear: float = 0.10) -> dict:
    """The axial force at the LimbClamp (audit STR-08.1 F1), per limb, hand statics (assumed method).

    N_N < 0: the cam pushes the clamp toward the root along the limb, i.e. the limb's end face is pushed toward
    the clamp's a = 0 end. Today nothing bears there (CAD-09), so the force can only pass by friction on the two
    slot faces. Those faces are pressed on the limb only by the walls' own bending: the two M4 screws seat the
    walls on the 5.0 spacer, beside the limb. So the grip force is set by how much thicker the limb is than the
    spacer (interference d), through the stiffness of a 2.0 mm wall spanning the slot (clamped-clamped, 20 mm
    along a). A clearance fit (Gabriel 2026-12-01) gives d < 0 and no grip at all.
    The positive stop: a blind slot whose end wall (END_WALL_T, 6061) carries the end face in compression."""
    n_limb = abs(tl["N_N"]) / nl
    into_stop = tl["N_N"] < 0
    span = flat_w + 7.0
    i_wall = 20.0 * 2.0**3 / 12.0
    k_wall = 384.0 * E_AL * i_wall / span**3  # N per mm of mid-span deflection, uniform load (clamped-clamped)
    # interference needed for friction alone: 2 faces x mu x W, W = k_wall x (d / 2) per wall (both walls deflect)
    d_need = {f"mu {m:.2f}": 2.0 * n_limb / (2.0 * m * k_wall) for m in MU_GRIP}
    # wall bending stress at that interference (clamped-clamped, uniform load: M = W L / 12 at the ends)
    sig_need = {k: 6.0 * (k_wall * d / 2.0) * span / 12.0 / (20.0 * 2.0**2) for k, d in d_need.items()}
    a_end = flat_w * (t - 2 * END_CHAMFER)
    p_end = n_limb / a_end
    p_wall = n_limb / (flat_w * (t + slot_clear))  # end wall as a strip spanning the slot between the two walls
    l_strip = t + slot_clear
    sig_end_wall = p_wall * l_strip**2 / (2.0 * END_WALL_T**2)  # clamped-clamped strip, uniform load
    tau_root = n_limb / (2.0 * END_WALL_T * (flat_w + 5.0))  # end wall into the two side walls, shear
    return dict(N_per_limb=n_limb, into_stop=bool(into_stop), friction_grip_clearance_fit_N=0.0,
                wall_k_N_per_mm=k_wall, interference_needed_mm=d_need, wall_sigma_at_needed_MPa=sig_need, end_face_area_mm2=a_end,
                end_face_p_MPa=p_end, end_wall_sigma_MPa=sig_end_wall, end_wall_tau_MPa=tau_root,
                end_wall_margin=SIGMA_Y_6061 / max(sig_end_wall, 1e-9))


# ---------------------------------------------------------------------------------------------------- runs
def run_case(case: dict) -> dict:
    try:
        return _run_case(case)
    except Exception as exc:
        return dict(case=case, error=f"{type(exc).__name__}: {exc}")


CACHE = Path(BUILDS["frozen"]["cache"])  # solved states (root profiles), outside git


def _build(case_or_name) -> dict:
    name = case_or_name if isinstance(case_or_name, str) else case_or_name.get("build", "frozen")
    return BUILDS[name]


def _cache(case_or_name) -> Path:
    name = case_or_name if isinstance(case_or_name, str) else case_or_name.get("build", "frozen")
    return CACHE if name == "frozen" else Path(BUILDS[name]["cache"])


def _run_case(case: dict) -> dict:
    """The expensive part: one full draw_force run; returns and caches the raw states."""
    import pickle

    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.draw_force.root import RootGeometry, RootOption, TipGrip
    from px2_twin.sims.draw_force.sim import SIM
    from px2_twin.sims.string_opt.metrics import with_overrides

    t0 = time.time()
    geo = geometries()[case["geo"]]
    b = _build(case)
    design = with_overrides(load_preset(b["preset"]), E_GPa=case["E"])
    cad = load_snapshot()
    gkw = dict(geo["geometry"])
    root = RootOption(geometry=RootGeometry(**gkw), record_profile=True, **dict(case.get("root", {})))
    if b["cam_d"]:
        from px2_twin.sims.string_opt.build_pick import cam_polylines_d

        out, checks, _, ex = SIM._solve(design, cad, length_kink_y=b["length_kink_y"], root=root, tip=TipGrip(),
                                        cam_polylines=cam_polylines_d(design.solver.cam_polyline_step_mm))
    else:
        out, checks, _, ex = SIM.run_with(design, cad, root=root, tip=TipGrip())
    pts = out.points
    ov = out.overtravel_points
    raw = dict(
        case=case, t=design.limbs_strings.limb_thickness_mm, nl=design.limbs_strings.limbs_per_cam,
        peak_hook_N=out.peak_hook_N, stored_energy_J=out.stored_energy_J, work_hook_J=out.work_hook_J,
        stroke_mm=out.stroke_mm, peak_strain_pct=out.peak_strain_pct,
        peak_strain_total_pct=max(p.strain_total_pct for p in pts),
        starts=bool(pts[0].u_primary[0] > -0.02 or pts[0].string_x_B >= out.brace.x_B), n_points=len(pts),
        draw_first_mm=float(pts[0].draw_mm),
        states={"brace": (ex["brace"], out.brace.model_dump() if b["cam_d"] else None), "full": (ex["points"][-1], pts[-1].model_dump())},
        track=[dict(draw_mm=p.draw_mm, hook_N=p.hook_N, rot=e["root_rotation_deg"], crown_s=e["crown_s"],
                    on_blend=e["crown_on_blend"], s_peak=e["peak_strain_s"], strain=p.strain_pct)
               for p, e in zip(list(pts) + list(ov), list(ex["points"]) + list(ex["overtravel"]))],
        runtime_s=time.time() - t0,
    )
    if ov:
        raw["states"]["rear_stop"] = (ex["overtravel"][-1], ov[-1].model_dump())
    _cache(case).mkdir(parents=True, exist_ok=True)
    (_cache(case) / f"{case['id']}.pkl").write_bytes(pickle.dumps(raw))
    return dict(case=case, runtime_s=raw["runtime_s"])


def post(raw: dict) -> dict:
    """Contact, face strains, screw gap and tip loads from the raw states (cheap; rerun freely)."""
    from types import SimpleNamespace

    from px2_twin.sims.draw_force.root import RootGeometry

    case = raw["case"]
    geo = geometries()[case["geo"]]
    gkw = dict(geo["geometry"])
    t, nl = raw["t"], raw["nl"]
    flat_w = _build(case)["flat_w"]
    e_s = estar(E2_LIMB, NU_LIMB, E_AL, NU_AL)
    peak_eps = raw["peak_strain_pct"]
    st_out = {}
    for key, (e, pd) in raw["states"].items():
        prof = e["profile"]
        fs = face_strains(prof, t)
        q_c = e["crown_R_N_per_limb"] / flat_w
        q_r = e["rear_R_N_per_limb"] / flat_w
        contacts = {"metal": root_contacts(prof, gkw, t, q_c, q_r, e_s)}
        for ln, L in LINERS.items():
            for lab, em in (("", L["E"]), ("_Elo", L["E_range"][0]), ("_Ehi", L["E_range"][1])):
                lc = L["t"] / oedometric(em, L["nu"])
                contacts[ln + lab] = {"crown": root_contacts(prof, gkw, t, q_c, 0.0, e_s, liner_c=lc, ns=(240,))["crown"]}
        for lab, e2 in (("E2_8GPa", 8000.0), ("E2_16GPa", 16000.0)):
            es2 = estar(e2, NU_LIMB, E_AL, NU_AL)
            contacts[lab] = {"crown": root_contacts(prof, gkw, t, q_c, 0.0, es2, ns=(240,))["crown"]}
        cr = contacts["metal"]["crown"]
        s_ev = fs["s"]
        s_last = cr["s_hi"] if cr else float("nan")
        eps_last = float(np.interp(s_last, s_ev, fs["bending"])) if cr else float("nan")
        grid = np.arange(-56.0, 22.01, 2.0)
        d = dict(
            crown_R_N_per_limb=e["crown_R_N_per_limb"], rear_R_N_per_limb=e["rear_R_N_per_limb"],
            cushion_R_N_per_limb=e["cushion_R_N_per_limb"], root_rotation_deg=e["root_rotation_deg"],
            crown_s=e["crown_s"], crown_s_section=e["crown_s_section"], peak_strain_s=e["peak_strain_s"],
            peak_strain_where=e["peak_strain_where"], strain_root_pct=e["strain_root_pct"],
            strain_free_max_pct=e["strain_free_max_pct"], s_free_max=e["s_free_max"],
            contacts=contacts, s_last_metal=s_last, strain_at_last_metal_pct=eps_last,
            last_metal_fraction_of_peak=eps_last / peak_eps,
            gap_to_M3x8_tip_mm=screw_gap(prof, t), lift_off_screw_zone_mm=e["lift_off_screw_zone_mm"],
            face_grid_s=grid.tolist(), tension_face_pct=np.interp(grid, s_ev, fs["tension"]).tolist(),
            compression_face_pct=np.interp(grid, s_ev, fs["compression"]).tolist(),
            tension_face_max_pct=float(fs["tension"].max()), s_tension_face_max=float(s_ev[int(np.argmax(fs["tension"]))]),
            compression_face_min_pct=float(fs["compression"].min()),
        )
        if pd is not None:
            p = SimpleNamespace(**pd)
            if hasattr(p, "hook_N"):
                d.update(hook_N=p.hook_N, strain_pct=p.strain_pct, strain_total_pct=p.strain_total_pct)
            d["tip"] = tip_loads(p)
            if case.get("build", "frozen") == "frozen":
                d["tip_table"] = tip_edge_table(d["tip"], nl)
            else:
                d["tip_table"] = tip_edge_table(d["tip"], nl, flat_w, edges=PICK_EDGES)
                d["tip_axial"] = tip_axial(d["tip"], nl, flat_w)
        st_out[key] = d
    g = RootGeometry(**gkw)
    lo, hi = g.crown_face_s()
    ang = math.degrees(math.asin(min(1.0, (hi - g.crown_apex_s - g.crown_shift_s) / g.crown_R))) if g.crown_R else 0.0
    rs = raw["states"].get("rear_stop")
    return dict(
        case=case, label=geo["label"], geometry=gkw, crown_face_s=(lo, hi), crown_front_tangent_deg=ang,
        peak_hook_N=raw["peak_hook_N"], stored_energy_J=raw["stored_energy_J"],
        work_minus_dU_mJ=(raw["work_hook_J"] - raw["stored_energy_J"]) * 1000, stroke_mm=raw["stroke_mm"],
        peak_strain_bending_pct=peak_eps, peak_strain_total_pct=raw["peak_strain_total_pct"],
        fill_factor=raw["stored_energy_J"] * 1000.0 / (raw["peak_hook_N"] * raw["stroke_mm"]),
        valid=bool(raw["starts"] and abs(raw["work_hook_J"] - raw["stored_energy_J"]) <= 0.010),
        starts_at_brace=raw["starts"], n_points=raw["n_points"], draw_first_mm=raw["draw_first_mm"],
        rear_stop_hook_N=rs[1]["hook_N"] if rs else None, rear_stop_strain_pct=rs[1]["strain_pct"] if rs else None,
        track=raw["track"][::6] + raw["track"][-3:], states=st_out, runtime_s=raw["runtime_s"],
    )


def _post_file(arg) -> dict:
    import pickle

    cid, build = (arg, "frozen") if isinstance(arg, str) else arg
    return post(pickle.loads((_cache(build) / f"{cid}.pkl").read_bytes()))


def main_run(a):
    import os
    import pickle

    # one BLAS thread per worker: with the default, 4 workers x N threads thrash (a 480 x 480 solve took seconds)
    for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[k] = "1"

    cs = cases(a.build)
    bd = BUILDS[a.build]
    if a.out is None:
        a.out = bd["out"]
    if a.only:
        pre = a.only.split(",")
        cs = [c for c in cs if any(c["id"].startswith(p) for p in pre)]
    todo = [c for c in cs if a.force or not (_cache(a.build) / f"{c['id']}.pkl").exists()]
    if todo:
        with ProcessPoolExecutor(max_workers=max(1, min(4, a.workers))) as ex:
            for r in ex.map(run_case, todo):
                if "error" in r:
                    print(f"{r['case']['id']:28s} FAILED {r['error']}", flush=True)
                else:
                    print(f"{r['case']['id']:28s} solved in {r['runtime_s']:.0f}s", flush=True)
    ids = [c["id"] for c in cases(a.build) if (_cache(a.build) / f"{c['id']}.pkl").exists()]
    with ProcessPoolExecutor(max_workers=max(1, min(4, a.workers))) as ex:
        res = dict(zip(ids, ex.map(_post_file, [i if a.build == "frozen" else (i, a.build) for i in ids])))
    doc = dict(task="STR-08", preset=bd["preset"], snapshot="2026-11-29_baseline",
               build=a.build, cam="STR-14 cam D (cam_polylines)" if bd["cam_d"] else "snapshot cam",
               length_kink_y=bd["length_kink_y"],
               provenance="simulated (root beam, contact solver); assumed (tip hand statics)",
               assumed=dict(E_GPa="35 (30 and 40 by exact E scaling of forces without the cushion; E 40 runs as checks)",
                            E2_limb_MPa=E2_LIMB, E2_range_MPa=(8000.0, 16000.0), nu_limb=NU_LIMB, E_6061_MPa=E_AL,
                            liners=LINERS, flat_width_mm=bd["flat_w"]),
               geometry="CAD-09 2026-12-01_asbuilt_2.json limb_root, limb_tip_clamp; CAD-13 2026-12-01_CAD-13_limb_root_screw.json",
               results=res)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(doc, indent=1, default=float), encoding="utf-8", newline="\n")
    for k, r in res.items():
        f = r["states"]["full"]
        cr = f["contacts"]["metal"]["crown"]
        print(f"{k:28s} {r['peak_hook_N']:7.1f} N {r['stored_energy_J']:6.2f} J eps {r['peak_strain_bending_pct']:.4f} "
              f"pmax {cr['p_max']:7.1f} on {cr['on']:6s} s {cr['s_lo']:.2f}..{cr['s_hi']:.2f} "
              f"frac {f['last_metal_fraction_of_peak']:.3f} {'valid' if r['valid'] else 'INVALID'}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run")
    r.add_argument("--out", default=None, help="default: the build's results file")
    r.add_argument("--build", default="frozen", choices=sorted(BUILDS))
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--only", default=None)
    r.add_argument("--force", action="store_true", help="re-solve cached cases")
    tb = sp.add_parser("tables")
    tb.add_argument("path")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        main_run(a)
    else:
        from px2_twin.sims.string_opt.clamp_edge_tables import print_tables, print_tables_pick

        pick = json.loads(Path(a.path).read_text(encoding="utf-8")).get("build") == "pick"
        (print_tables_pick if pick else print_tables)(a.path)


if __name__ == "__main__":
    main()
