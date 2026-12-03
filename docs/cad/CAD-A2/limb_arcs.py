"""CAD-A2: the pick's limb centreline (twin elastica) as four tangent arcs for the CAD path sketches.

Solves STR-03's pick (preset str03_pick_camD_30x5 on cam D, as build_pick does), rebuilds the full-draw and brace
elastica of the twin's limb model (clamp B(-286.43, 72.74) at 15 deg, free length 182, axle offset (40, 7.76) from the
tip), fits four tangent arcs per pose (radii and arc lengths, tip angle exact), rounds them to the CAD dimensions
(R1..R3 to 0.1 mm, arc lengths to 0.01 mm summing to 182, tip turn to 0.001 deg, R4 driven) and reports the deviation
from the elastica and the axle the rounded chain gives. Shapes and axles are simulated (draw_force 1.4.0, E 35 assumed;
positions do not depend on E). Writes limb_arcs.json next to this file.

Run: python -m docs.cad.CAD-A2.limb_arcs is not importable (dash); run as
    python docs/cad/CAD-A2/limb_arcs.py      (from the repository root, PYTHONPATH=.)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares, minimize_scalar

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import _compute_I
from px2_twin.sims.string_opt import build_pick as bp
from px2_twin.sims.string_opt import cam_variants as cv

OUT = Path(__file__).with_name("limb_arcs.json")
N_ARCS = 4
# The set drawn in SolidWorks (Sketch1 of 25mm Limb / 25mm Limb Preload, from a first run of the same fit):
# R1..R3 (D2, D7, D9), arc lengths (D6, D8, D10, D11), tip turn (D4); R4 is driven.
DRAWN = {"full": dict(arc_lengths_mm=[42.43, 54.66, 51.11, 33.80], r123_mm=[340.1, 429.1, 656.0], tip_turn_deg=20.292),
         "brace": dict(arc_lengths_mm=[37.41, 54.38, 53.77, 36.44], r123_mm=[1350.4, 1795.9, 2815.4], tip_turn_deg=4.768)}


def solve_pick():
    cad = load_snapshot()
    d = load_preset("str03_pick_camD_30x5")
    ls = d.limbs_strings
    dd = cv._design(d, ls.limb_width_mm, ls.section_mode, ls.delta_Lp_mm, ls.delta_Ls_mm)
    polys = cv.polylines(cv.primary_segments(bp.CAM_D["s_p"]), cv.spec_cable(bp.CAM_D), d.solver.cam_polyline_step_mm)
    out, _ = cv.DRAW_SIM.solve_at_string_x(dd, cad, [cv.LATCHED_X], length_kink_y=cv.LENGTH_KINK_Y, cam_polylines=polys)
    l2 = dd.limbs_strings
    ei = l2.limbs_per_cam * l2.E_GPa * 1000 * _compute_I(l2.limb_width_mm, l2.limb_thickness_mm, l2.section_mode)
    return cad.limb, ei, {"brace": out.brace, "full": out.points[-1]}


def elastica(limb, ei, st, n=4001):
    """Dense centreline of the solved state: shoot from the clamp with the state's force, m0 found from its axle."""
    clamp = np.array(limb.clamp_B, float)
    th0 = math.radians(limb.clamp_angle_deg)
    lf = limb.free_length_mm
    ax = np.array(limb.axle_offset_local, float)
    fx, fy = st.Fx_N, st.Fy_N

    def shoot(m0, npts):
        def rhs(s, y):
            return [math.cos(y[2]), math.sin(y[2]), y[3] / ei, -(math.cos(y[2]) * fy - math.sin(y[2]) * fx)]
        s = np.linspace(0, lf, npts)
        sol = solve_ivp(rhs, (0, lf), [clamp[0], clamp[1], th0, m0], t_eval=s, rtol=1e-12, atol=1e-12, method="DOP853")
        x, y, th, _ = sol.y
        t = np.array([math.cos(th[-1]), math.sin(th[-1])])
        axle = np.array([x[-1], y[-1]]) + ax[0] * t + ax[1] * np.array([-t[1], t[0]])
        return s, x, y, th, axle

    a_tw = np.array(st.axle_xy)
    r0 = a_tw - clamp
    mg = r0[0] * fy - r0[1] * fx
    m0 = minimize_scalar(lambda m: np.linalg.norm(shoot(m, 401)[4] - a_tw), bracket=(0.5 * mg, 1.5 * mg)).x
    s, x, y, th, axle = shoot(m0, n)
    return dict(s=s, x=x, y=y, th=th, axle_recon=axle, axle=a_tw, phi=st.phi_deg, tip_deg=math.degrees(th[-1]))


def chain_b(limb, lens, radii, n=200):
    """Tangent arcs from the clamp in frame B (+y limb), turning right (curvature -1/R)."""
    x, y = limb.clamp_B
    th = math.radians(limb.clamp_angle_deg)
    pts = [(0.0, x, y, th)]
    s = 0.0
    for ln, r in zip(lens, radii):
        k = -1.0 / r
        for _ in range(n):
            h = ln / n
            th2 = th + k * h
            x += (math.sin(th2) - math.sin(th)) / k
            y += -(math.cos(th2) - math.cos(th)) / k
            th, s = th2, s + h
            pts.append((s, x, y, th))
    return np.array(pts)


def axle_of(limb, x, y, th):
    ax = limb.axle_offset_local
    t = np.array([math.cos(th), math.sin(th)])
    return np.array([x, y]) + ax[0] * t + ax[1] * np.array([-t[1], t[0]])


def fit(limb, e):
    lf = limb.free_length_mm
    s_e, x_e, y_e, th_e = e["s"], e["x"], e["y"], e["th"]

    def dev(lens, radii, npts=200):
        p = chain_b(limb, lens, radii, npts)
        return np.hypot(p[:, 1] - np.interp(p[:, 0], s_e, x_e), p[:, 2] - np.interp(p[:, 0], s_e, y_e))

    # 1. free fit: lengths and curvatures, tip angle and axle closed
    nodes = np.linspace(0, lf, N_ARCS + 1)
    th_n = np.interp(nodes, s_e, th_e)
    p0 = np.concatenate([np.diff(nodes), -np.diff(nodes) / np.diff(th_n)])

    def res_free(p):
        ln = np.abs(p[:N_ARCS])
        ln = ln / ln.sum() * lf
        pts = chain_b(limb, ln, p[N_ARCS:], 100)
        a = axle_of(limb, *pts[-1, 1:])
        return np.concatenate([dev(ln, p[N_ARCS:], 100)[::5], (a - e["axle"]) * 20, [(pts[-1, 3] - th_e[-1]) * 2e4]])

    p = least_squares(res_free, p0, xtol=1e-14, ftol=1e-14).x
    lens = np.round(np.abs(p[:N_ARCS]) / np.abs(p[:N_ARCS]).sum() * lf, 2)
    lens[-1] = round(lf - lens[:-1].sum(), 2)
    turn = round(limb.clamp_angle_deg - e["tip_deg"], 3)

    # 2. lengths rounded: refit R1..R3, R4 closes the tip angle; then round R1..R3
    def r4_of(r123):
        return lens[-1] / (math.radians(turn) - sum(ln / r for ln, r in zip(lens[:-1], r123)))

    r123 = least_squares(lambda r: dev(lens, list(r) + [r4_of(r)]), p[N_ARCS:2 * N_ARCS - 1]).x
    r123 = np.round(r123, 1)
    radii = list(r123) + [r4_of(r123)]
    pts = chain_b(limb, lens, radii, 400)
    ax_fit = axle_of(limb, *pts[-1, 1:])
    sd = np.linspace(0, lf, 4001)
    xd, yd = np.interp(sd, s_e, x_e), np.interp(sd, s_e, y_e)
    maxdev = max(float(np.min(np.hypot(xd - q[1], yd - q[2]))) for q in pts[::10])
    return dict(arc_lengths_mm=lens.tolist(), radii_mm=[float(r) for r in radii], tip_turn_deg=turn,
                tip_angle_B_deg=float(e["tip_deg"]), axle_twin_B=e["axle"].tolist(), phi_twin_deg=float(e["phi"]),
                axle_from_arcs_B=ax_fit.tolist(), axle_error_mm=float(np.linalg.norm(ax_fit - e["axle"])),
                max_centreline_deviation_mm=maxdev, elastica_axle_closure_mm=float(np.linalg.norm(e["axle_recon"] - e["axle"])),
                curvature_radius_range_mm=[float(1 / abs(np.gradient(th_e, s_e)).max()),
                                           float(1 / abs(np.gradient(th_e, s_e)).min())])


def evaluate(limb, e, lens, r123, turn):
    """Deviation and axle of a given arc set (the drawn one) against the elastica."""
    lens = np.array(lens, float)
    r4 = lens[-1] / (math.radians(turn) - sum(ln / r for ln, r in zip(lens[:-1], r123)))
    radii = list(r123) + [r4]
    pts = chain_b(limb, lens, radii, 400)
    ax_fit = axle_of(limb, *pts[-1, 1:])
    sd = np.linspace(0, limb.free_length_mm, 4001)
    xd, yd = np.interp(sd, e["s"], e["x"]), np.interp(sd, e["s"], e["y"])
    maxdev = max(float(np.min(np.hypot(xd - q[1], yd - q[2]))) for q in pts[::10])
    return dict(arc_lengths_mm=lens.tolist(), radii_mm=[float(r) for r in radii], tip_turn_deg=turn,
                axle_from_arcs_B=ax_fit.tolist(), axle_error_mm=float(np.linalg.norm(ax_fit - e["axle"])),
                max_centreline_deviation_mm=maxdev)


def main():
    limb, ei, states = solve_pick()
    out = {"note": __doc__.split("\n\n")[1].replace("\n", " "),
           "limb_model": dict(clamp_B=list(limb.clamp_B), clamp_angle_deg=limb.clamp_angle_deg,
                              free_length_mm=limb.free_length_mm, axle_offset_local=list(limb.axle_offset_local))}
    for name, st in states.items():
        e = elastica(limb, ei, st)
        out[name] = dict(refit=fit(limb, e),
                         drawn=evaluate(limb, e, DRAWN[name]["arc_lengths_mm"], DRAWN[name]["r123_mm"],
                                        DRAWN[name]["tip_turn_deg"]))
        for k in ("refit", "drawn"):
            print(name, k, {q: (round(v, 5) if isinstance(v, float) else v) for q, v in out[name][k].items()})
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
