"""STR-REPOSE item 3: does Gabriel's 12-13 cam edit (FE-1212 trial 9 post-root fillets, mesh px2_2026-12-14) touch the
cable's wrapped arc? Compares the cable layer of the CAD cam outlines 12-12 (before) and 12-14 (after) along the part
of p2_sized's cable track the cable actually wraps, brace to full draw (track start -> tangent point; the arc lengths
come from solve.py's crown+TPU case at today's take-up, or the rigid case if that is missing).

Outline files: px2_twin/web/3d/twin/cam_outline_px2_<mesh>.json (from CAD, mesh section, cam frame). Geometry only.
    python docs/str_repose/cable_wrap.py  -> docs/str_repose/cable_wrap.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))

def _seg_dist(P, L):
    A = np.asarray(L, float)
    B = np.roll(A, -1, axis=0)
    AB = B - A
    den = np.maximum((AB * AB).sum(1), 1e-12)
    out = []
    for p in P:
        t = np.clip(((p - A) * AB).sum(1) / den, 0.0, 1.0)
        q = A + AB * t[:, None]
        out.append(float(np.min(np.hypot(*(p - q).T))))
    return np.asarray(out)

def _ray_r(L, ang_deg):
    """Largest radius where the ray at ang_deg crosses loop L (the outline's outer edge on that ray)."""
    L = np.asarray(L, float)
    d = np.array([np.cos(np.radians(ang_deg)), np.sin(np.radians(ang_deg))])
    best = np.nan
    for p, q in zip(L, np.roll(L, -1, axis=0)):
        M = np.array([[d[0], -(q - p)[0]], [d[1], -(q - p)[1]]])
        if abs(np.linalg.det(M)) < 1e-12:
            continue
        r, t = np.linalg.solve(M, p)
        if 0.0 <= t <= 1.0 and r > 0 and not (r <= best):
            best = r
    return float(best)

def _min_over(P, loops):
    return np.min([_seg_dist(P, L) for L in loops], axis=0)

def main():
    from px2_twin.twin import build as B
    defn = B.load_definition("p2_sized")
    design = B.build_design(defn)
    _, (p2, s2, tau2) = B.cam_polylines(defn, design)
    p2 = np.asarray(p2, float)
    s2 = np.asarray(s2, float)
    src = None
    wrap = {}
    for name in ("sized_crowntpu_E37_t0.71", "sized_rigid_E37_t0.71"):
        f = REPO / "scratch" / "str_repose" / f"{name}.json"
        if f.exists():
            r = json.loads(f.read_text(encoding="utf-8"))
            wrap = {k: r[f"paths_{k}"]["cable_wrap_len"] for k in ("brace", "full")}
            src = name
            break
    s_max = max(wrap.values()) if wrap else float(s2[-1])
    k = s2 <= s_max + 1.0  # the wrapped arc at full draw, +1 mm
    P = p2[k]
    res = dict(source_cases=src, wrap_len_mm=wrap, track_points=int(k.sum()), track_total_len_mm=float(s2[-1]),
               track_radius_mm=dict(min=float(np.hypot(*P.T).min()), max=float(np.hypot(*P.T).max())))
    outl = {}
    for m in ("2026-12-12", "2026-12-14"):
        d = json.loads((REPO / "px2_twin" / "web" / "3d" / "twin" / f"cam_outline_px2_{m}.json").read_text(encoding="utf-8"))
        outl[m] = d["layers"]["cable"]
    # radius of the CAD outline on the ray through each wrapped-arc track point (cam frame, origin on the axle).
    # The cut planes: groove bottom z_B 21.28 in both meshes (the groove's mid plane); the "rim" cut is the layer's
    # largest section, z_B 23.18 (12-12) vs 23.38 (12-14): a different height, so the rims are not compared.
    ang = np.degrees(np.arctan2(P[:, 1], P[:, 0]))
    s_w = s2[k]
    prof = {}
    for m, L in outl.items():
        prof[m] = np.array([_ray_r(L["groove_bottom"][0], a_) for a_ in ang])
        res[m] = dict(groove_cut_z_B=L["groove_cut_z_B"], rim_cut_z_B=L["rim_cut_z_B"])
    g0, g1 = prof["2026-12-12"], prof["2026-12-14"]
    r_tr = float(np.hypot(*P.T).mean())
    in_groove_12 = g0 < 10.0
    res["groove_floor_under_wrapped_arc"] = dict(
        track_radius_mm=r_tr,
        r_12_14=dict(min=float(g1.min()), max=float(g1.max())),
        r_12_12_where_grooved=dict(min=float(g0[in_groove_12].min()), max=float(g0[in_groove_12].max()),
                                   s_from_mm=float(s_w[in_groove_12].min())),
        r_12_12_before_groove=dict(s_range_mm=[float(s_w[~in_groove_12].min()), float(s_w[~in_groove_12].max())]
                                   if (~in_groove_12).any() else None,
                                   r_min=float(g0[~in_groove_12].min()) if (~in_groove_12).any() else None,
                                   angle_deg=[float(ang[~in_groove_12].max()), float(ang[~in_groove_12].min())]
                                   if (~in_groove_12).any() else None),
        max_change_where_both_grooved_mm=float(np.abs(g1[in_groove_12] - g0[in_groove_12]).max()),
    )
    seg = ~in_groove_12
    if seg.any():
        dth = float(np.radians(abs(ang[seg].max() - ang[seg].min())))

        res["bound_12_12_vs_12_14_cable_mm"] = dict(
            arc_rad=dth, rim_above_track_mm=float(g0[seg].mean() - r_tr),
            length_if_cord_rode_the_12_12_rim_mm=float((g0[seg].mean() - r_tr) * dth),
            note="upper bound: the 12-12 CAD had the plain rim R10.99 over this arc (no groove at z 21.28); a cord riding "
                 "it would sit (R10.99 - track R) further out over this angle. The twin's track never had it.")
    (HERE / "cable_wrap.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
