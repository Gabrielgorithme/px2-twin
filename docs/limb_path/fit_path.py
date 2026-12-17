"""LIMB-PATH: fit the limb's simulated centreline (STR-REPOSE, crown f_R300e + TPU, E37) with a tangent chain of
lines and arcs in the limb part's Sketch1 frame (lines and arcs only, DESIGN_LOCK section 6), within 0.05 mm of the
simulated line, no radius tighter than the simulation's own.

Sketch1 frame (read from both limb parts and their placement in PX2, 12-17): sketch x = n (normal, + toward the TPU
pad / tension face), sketch y = s + 58 (s from the twin clamp point B(-286.43, 72.74) along 15.000 deg, left limbs).
B = T + y*u + x*nrm with T = (-342.458, 57.729), u = (cos15, sin15), nrm = (-sin15, cos15) (Limb-1 Transform2).
That is draw_force root.py's (s, n) frame, so the simulated (s, n) is drawn directly.

Method: fixed knots in arc length (the butt-to-rear-holder run and the 20 mm in the LimbClamp are single lines, the
rest arcs about 20 mm long); the chain's start point, start angle and arc curvatures are solved by least squares
against the simulated samples at the same arc length, curvature bounded by the simulation's tightest radius
(R_min = c / strain_max of the beam, c = 2.5 mm). The deviation reported is the true distance from every simulated
sample, and from a dense interpolation of them, to the drawn chain.

Writes data/limb_path/sketch1_fit.json. Run: python docs/limb_path/fit_path.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares

REPO = Path(__file__).resolve().parents[2]
POSES = REPO / "data" / "limb_path" / "str_repose_poses.json"
OUT = REPO / "data" / "limb_path" / "sketch1_fit.json"
T = np.array([-342.458, 57.729])
U = np.array([math.cos(math.radians(15.0)), math.sin(math.radians(15.0))])
N = np.array([-U[1], U[0]])
C_HALF = 2.5  # limb half-thickness, mm (Sketch3: 5 mm)
SEG = 20.0  # nominal arc length, mm (12-17: 15 segments, 0.010 mm; 30 mm gives 0.021 mm)
TOL = 0.05


def to_sketch(xy_b) -> np.ndarray:
    d = np.asarray(xy_b, float) - T
    return np.column_stack([d @ N, d @ U])


def chain_eval(params, lens, kinds, s_query):
    x0, y0, th0 = params[:3]
    ks = np.zeros(len(lens))
    ks[kinds == 1] = params[3:]
    out = np.zeros((len(s_query), 2))
    edges = np.r_[0.0, np.cumsum(lens)]
    p, th = np.array([x0, y0]), th0
    starts = []
    for i, L in enumerate(lens):
        starts.append((p.copy(), th))
        k = ks[i]
        if abs(k) < 1e-14:
            p = p + L * np.array([math.cos(th), math.sin(th)])
        else:
            p = p + np.array([(math.sin(th + k * L) - math.sin(th)) / k, (math.cos(th) - math.cos(th + k * L)) / k])
        th = th + k * L
    idx = np.clip(np.searchsorted(edges, s_query, side="right") - 1, 0, len(lens) - 1)
    for j, (sq, i) in enumerate(zip(s_query, idx)):
        (pp, t0), k, ds = starts[i], ks[i], sq - edges[i]
        if abs(k) < 1e-14:
            out[j] = pp + ds * np.array([math.cos(t0), math.sin(t0)])
        else:
            out[j] = pp + np.array([(math.sin(t0 + k * ds) - math.sin(t0)) / k, (math.cos(t0) - math.cos(t0 + k * ds)) / k])
    return out, ks, starts, p, th


def fit(pose: dict, strain_pct: float, rear_contact_s: float, seg=SEG):
    c = pose["limb_centreline"]
    s_sim = np.array(c["s_mm"], float)
    p = to_sketch(c["xy_B"])
    arc = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    keep = np.r_[True, np.diff(arc) > 1e-6]
    p, arc, s_sim = p[keep], arc[keep], s_sim[keep]
    Ltot = arc[-1]
    R_min = C_HALF / (strain_pct / 100.0)
    kmax = 1.0 / R_min
    # knots: line butt -> rear holder contact, arcs, line over the last 20 mm (held in the LimbClamp)
    a_rear = float(np.interp(rear_contact_s, s_sim, arc))
    a_clamp = Ltot - 20.0
    n_mid = max(1, int(round((a_clamp - a_rear) / seg)))
    knots = np.r_[0.0, np.linspace(a_rear, a_clamp, n_mid + 1), Ltot]
    lens = np.diff(knots)
    kinds = np.r_[0, np.ones(n_mid, int), 0]
    dense_s = np.linspace(0, Ltot, int(Ltot / 0.1) + 1)
    dense = PchipInterpolator(arc, p, axis=0)(dense_s)
    targ_s = np.r_[arc, dense_s]
    targ = np.vstack([p, dense])
    w = np.r_[np.full(len(arc), 3.0), np.ones(len(dense_s))]
    th0 = math.atan2(p[1, 1] - p[0, 1], p[1, 0] - p[0, 0])
    x0 = np.r_[p[0], th0, np.zeros(n_mid)]
    # initial curvatures from the turn of the simulated tangent over each arc
    tang = np.gradient(dense, dense_s, axis=0)
    ang = np.unwrap(np.arctan2(tang[:, 1], tang[:, 0]))
    for i in range(n_mid):
        a0, a1 = knots[1 + i], knots[2 + i]
        x0[3 + i] = (np.interp(a1, dense_s, ang) - np.interp(a0, dense_s, ang)) / (a1 - a0)
    x0[3:] = np.clip(x0[3:], -kmax * 0.999, kmax * 0.999)

    def res(q):
        xy = chain_eval(q, lens, kinds, targ_s)[0]
        return ((xy - targ) * w[:, None]).ravel()

    lb = np.r_[-np.inf, -np.inf, -np.inf, np.full(n_mid, -kmax)]
    ub = np.r_[np.inf, np.inf, np.inf, np.full(n_mid, kmax)]
    r = least_squares(res, x0, bounds=(lb, ub), x_scale="jac", xtol=1e-12, ftol=1e-12)
    q = r.x
    # true distances: every simulated sample and the dense interpolation vs the drawn chain (sampled at 0.02 mm)
    cs = np.linspace(0, Ltot, int(Ltot / 0.02) + 1)
    ch, ks, starts, pend, thend = chain_eval(q, lens, kinds, cs)

    def dmin(P):
        out = np.empty(len(P))
        for i0 in range(0, len(P), 200):
            blk = P[i0:i0 + 200]
            out[i0:i0 + 200] = np.min(np.linalg.norm(blk[:, None] - ch[None], axis=2), axis=1)
        return out

    d_s, d_d = dmin(p), dmin(dense)
    segs = []
    for i, L in enumerate(lens):
        (pp, t0), k = starts[i], ks[i]
        segs.append({"type": "arc" if kinds[i] else "line", "start": pp.tolist(), "angle_start_deg": math.degrees(t0),
                     "k_per_mm": float(k), "R_mm": (1.0 / abs(k)) if abs(k) > 1e-14 else None,
                     "turn": ("ccw, toward -x (the draw side)" if k > 0 else "cw, toward +x (the pad side)") if kinds[i] else None, "len_mm": float(L),
                     "turn_deg": math.degrees(k * L), "s_from_mm": float(np.interp(knots[i], arc, s_sim)),
                     "s_to_mm": float(np.interp(knots[i + 1], arc, s_sim))})
    return {"segments": segs, "n_segments": len(segs), "n_arcs": int(n_mid), "length_mm": float(Ltot),
            "max_dev_vs_sim_samples_mm": float(d_s.max()), "max_dev_vs_sim_interp_mm": float(d_d.max()),
            "dev_where_s_mm": float(s_sim[int(np.argmax(d_s))]),
            "strain_pct_sim": strain_pct, "R_min_sim_mm": R_min,
            "R_min_chain_mm": float(min(sg["R_mm"] for sg in segs if sg["R_mm"])),
            "start_xy": q[:2].tolist(), "start_angle_deg": math.degrees(q[2]),
            "end_xy": pend.tolist(), "end_angle_deg": math.degrees(thend),
            "sim_start_xy": p[0].tolist(), "sim_end_xy": p[-1].tolist(),
            "end_gap_mm": float(np.linalg.norm(pend - p[-1]))}


def main():
    P = json.loads(POSES.read_text(encoding="utf-8"))["poses"]
    out = {"task": "LIMB-PATH", "date": "2026-12-17",
           "provenance": "simulated centreline (STR-REPOSE data/limb_path/str_repose_poses.json, crown f_R300e + TPU, E37), "
                         "fitted with lines and tangent arcs",
           "frame": "limb part Sketch1: x = n (+ toward the TPU pad), y = s + 58; mm, angles from +x", "tol_mm": TOL,
           "T_B": T.tolist(), "u_B": U.tolist(), "n_B": N.tolist(), "fits": {}}
    for k in ("Load", "Preload"):
        rc = P[k]["root_contacts"]["rear_holder_contact_s_mm"]
        r = fit(P[k], P[k]["strain_pct"], rc)
        out["fits"][k] = r
        print(k, r["n_segments"], "segments, max dev", round(r["max_dev_vs_sim_samples_mm"], 4), "/",
              round(r["max_dev_vs_sim_interp_mm"], 4), "mm at s", round(r["dev_where_s_mm"], 1),
              "| R min sim", round(r["R_min_sim_mm"], 1), "chain", round(r["R_min_chain_mm"], 1),
              "| end gap", round(r["end_gap_mm"], 4), "start", np.round(r["start_xy"], 4), round(r["start_angle_deg"], 4))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
