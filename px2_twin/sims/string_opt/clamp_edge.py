"""STR-08: the limb root at the CylLimbRetainer crown and the limb tip at the LimbClamp exit edges.

    python -m px2_twin.sims.string_opt.clamp_edge run [--out docs/strings/clamp_edge_results.json] [--workers 4]
    python -m px2_twin.sims.string_opt.clamp_edge tables docs/strings/clamp_edge_results.json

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
        "R40": dict(geometry=dict(crown_R=40.0), label="crown R 40 on the same face (apex s 15.34, blends R 1.0)"),
        "R40_blendR2": dict(geometry=dict(crown_R=40.0, blend_R=2.0), label="crown R 40, blends R 2.0"),
        "R60_apex13.34": dict(geometry=dict(crown_R=60.0, crown_apex_s=APEX_S - 2.0),
                              label="crown R 60, apex 2.0 rear of the post axis (s 13.34), blends R 1.0"),
        "R40_tangent": dict(geometry=dict(crown_R=40.0, crown_shift_n=-0.35), label="crown R 40, lowered 0.35 (tangent)"),
    }


def cases() -> list[dict]:
    c = []
    for g in geometries():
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


def tip_edge_table(tl: dict, nl: int = 2) -> list[dict]:
    """Hand statics (assumed): limb in a rigid slot of grip length L, exit-edge force V + M/L on one wall, M/L at
    the inner end on the other; the edge force on the limb flat (15 mm) as a line load; Hertz cylinder-on-flat
    with the edge radius. Wall: 2.0 mm 6061 plate spanning the slot across w, clamped-clamped over 22 mm,
    the edge force as a line load over an effective strip of 10..20 mm along a."""
    m, v = tl["M_Nmm"] / nl, tl["V_N"] / nl
    e_s = estar(E2_LIMB, NU_LIMB, E_AL, NU_AL)
    rows = []
    for lab, grip, r_edge, liner in (("as drawn: sharp edge (R 0.05 as machined, assumed)", 20.0, 0.05, None),
                                     ("edge R 0.5", 20.0, 0.5, None), ("edge R 1.0", 20.0, 1.0, None),
                                     ("edge R 2.0", 20.0, 2.0, None), ("edge R 1.0 + UHMW-PE 0.25 liner", 20.0, 1.0, "uhmw0.25"),
                                     ("edge R 1.0 + polyimide tape 0.08", 20.0, 1.0, "pi0.08"),
                                     ("grip 30 mm, edge R 1.0", 30.0, 1.0, None)):
        f_far = m / grip
        f_exit = v + m / grip
        q = f_exit / FLAT_W
        h = hertz_line(q, r_edge, e_s)
        p = h["p0"]
        if liner:
            # same line-contact solver as the root: cylinder of the edge radius with the liner's compliance
            L = LINERS[liner]
            lc = L["t"] / oedometric(L["E"], L["nu"])
            p = solve_adaptive(lambda x: x**2 / (2.0 * r_edge), 0.0, q, e_s, lc, n=240, window=min(2.5, 0.9 * r_edge))["p_max"]
        span = 22.0
        wall = []
        for bw in (10.0, 20.0):
            mw = f_exit * span / 12.0  # clamped-clamped beam, load spread over the span (fixed-end moment)
            wall.append(mw / (bw * 2.0**2 / 6.0))
        rows.append(dict(case=lab, grip_mm=grip, edge_R_mm=r_edge, F_exit_N_per_limb=f_exit, F_far_N_per_limb=f_far,
                         q_exit_N_per_mm=q, p_edge_MPa=p, hertz_b_mm=h["b"], wall_sigma_MPa=wall))
    return rows


# ---------------------------------------------------------------------------------------------------- runs
def run_case(case: dict) -> dict:
    try:
        return _run_case(case)
    except Exception as exc:
        return dict(case=case, error=f"{type(exc).__name__}: {exc}")


CACHE = Path("C:/PX2work/run/STR.scratch/s08/raw")  # solved states (root profiles), outside git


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
    design = with_overrides(load_preset(PRESET), E_GPa=case["E"])
    cad = load_snapshot()
    gkw = dict(geo["geometry"])
    root = RootOption(geometry=RootGeometry(**gkw), record_profile=True, **dict(case.get("root", {})))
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
        states={"brace": (ex["brace"], None), "full": (ex["points"][-1], pts[-1].model_dump())},
        track=[dict(draw_mm=p.draw_mm, hook_N=p.hook_N, rot=e["root_rotation_deg"], crown_s=e["crown_s"],
                    on_blend=e["crown_on_blend"], s_peak=e["peak_strain_s"], strain=p.strain_pct)
               for p, e in zip(list(pts) + list(ov), list(ex["points"]) + list(ex["overtravel"]))],
        runtime_s=time.time() - t0,
    )
    if ov:
        raw["states"]["rear_stop"] = (ex["overtravel"][-1], ov[-1].model_dump())
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / f"{case['id']}.pkl").write_bytes(pickle.dumps(raw))
    return dict(case=case, runtime_s=raw["runtime_s"])


def post(raw: dict) -> dict:
    """Contact, face strains, screw gap and tip loads from the raw states (cheap; rerun freely)."""
    from types import SimpleNamespace

    from px2_twin.sims.draw_force.root import RootGeometry

    case = raw["case"]
    geo = geometries()[case["geo"]]
    gkw = dict(geo["geometry"])
    t, nl = raw["t"], raw["nl"]
    e_s = estar(E2_LIMB, NU_LIMB, E_AL, NU_AL)
    peak_eps = raw["peak_strain_pct"]
    st_out = {}
    for key, (e, pd) in raw["states"].items():
        prof = e["profile"]
        fs = face_strains(prof, t)
        q_c = e["crown_R_N_per_limb"] / FLAT_W
        q_r = e["rear_R_N_per_limb"] / FLAT_W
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
            d.update(hook_N=p.hook_N, strain_pct=p.strain_pct, strain_total_pct=p.strain_total_pct)
            d["tip"] = tip_loads(p)
            d["tip_table"] = tip_edge_table(d["tip"], nl)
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


def _post_file(cid: str) -> dict:
    import pickle

    return post(pickle.loads((CACHE / f"{cid}.pkl").read_bytes()))


def main_run(a):
    import os
    import pickle

    # one BLAS thread per worker: with the default, 4 workers x N threads thrash (a 480 x 480 solve took seconds)
    for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[k] = "1"

    cs = cases()
    if a.only:
        pre = a.only.split(",")
        cs = [c for c in cs if any(c["id"].startswith(p) for p in pre)]
    todo = [c for c in cs if a.force or not (CACHE / f"{c['id']}.pkl").exists()]
    if todo:
        with ProcessPoolExecutor(max_workers=max(1, min(4, a.workers))) as ex:
            for r in ex.map(run_case, todo):
                if "error" in r:
                    print(f"{r['case']['id']:28s} FAILED {r['error']}", flush=True)
                else:
                    print(f"{r['case']['id']:28s} solved in {r['runtime_s']:.0f}s", flush=True)
    ids = [c["id"] for c in cases() if (CACHE / f"{c['id']}.pkl").exists()]
    with ProcessPoolExecutor(max_workers=max(1, min(4, a.workers))) as ex:
        res = dict(zip(ids, ex.map(_post_file, ids)))
    doc = dict(task="STR-08", preset=PRESET, snapshot="2026-11-29_baseline",
               provenance="simulated (root beam, contact solver); assumed (tip hand statics)",
               assumed=dict(E_GPa="35 (30 and 40 by exact E scaling of forces without the cushion; E 40 runs as checks)",
                            E2_limb_MPa=E2_LIMB, E2_range_MPa=(8000.0, 16000.0), nu_limb=NU_LIMB, E_6061_MPa=E_AL,
                            liners=LINERS, flat_width_mm=FLAT_W),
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
    r.add_argument("--out", default="docs/strings/clamp_edge_results.json")
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--only", default=None)
    r.add_argument("--force", action="store_true", help="re-solve cached cases")
    tb = sp.add_parser("tables")
    tb.add_argument("path")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        main_run(a)
    else:
        from px2_twin.sims.string_opt.clamp_edge_tables import print_tables

        print_tables(a.path)


if __name__ == "__main__":
    main()
