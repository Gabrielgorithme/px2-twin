"""STR-02 map analysis: feasibility, frontier, limiting constraint, plots.

Reads the sweep CSVs written by sweep.py (audit_out/str02/*.csv), writes
docs/strings/map_sweep.csv (all cases, committed), docs/strings/map_summary.json and docs/strings/map_*.png.

Feasibility of a geometry for thickness t (all simulated, E assumed):
- status ok: brace Tp > 0 and Ts > 0 (not slack), cam rotation <= 120 deg (assumed), solved, energy conserved;
- the primary string is on track geometry the CAD shows (audit STR-02.2 F1): either the row was solved on the mesh
  track (mesh_track.py), or it was solved on the twin's track and leaves the cam inside the R6 groove at brace and
  at full draw, where the two tracks are the same curve;
- the cable post is outside the cam: post centre to cam axle >= KEEP_OUT at every draw position (audit F2);
- the brace is at or behind the frozen catch seat, brace x <= CATCH_SEAT_X (audit F5);
- width needed for 517 N at the nut at E 35 (scaled_25mm section) <= 30 mm (stock). The CAD limb stack takes
  25 mm; every pick is also given at <= 25 mm (audit F3);
- peak strain <= cap, where strain = bending (t/2 * kappa) + an upper bound of the membrane term
  (full axle load as axial force on 2 limbs). The larger of the two definitions is used (audit STR-01.1 O1).
At 517 N the stored energy is 517 * fill * stroke. Picks are ranked by that energy (decision 2026-12-01 02:37);
the best fill is reported next to it because the task asks for it.

Usage: python -m px2_twin.sims.string_opt.map_report [--src audit_out/str02] [--out docs/strings]
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

from px2_twin.sims.string_opt.sweep import (
    CATCH_SEAT_X, FIELDS, OWN_SIDE_Y_MIN, PEAK_NOMINAL_N, PLATE_OUTER_FACE_Y, POST0, PRI_R6_MESH_END_DEG, REF_E, REF_T,
    REF_W, SEC_R28_END_DEG, STACK_WIDTH_MM, TARGET_STORED_J, I_single, keep_out_mm, membrane_strain_pct, read_rows,
    width_for_peak, z_gaps,
)

OWN_SIDE_Y_CAD10 = 23.5  # CAD-10 r2 (request STR-1796099652, unaudited): post y >= 23.5 along the front slot

WMAX = 30.0
KEEP_OUT = keep_out_mm()  # mm, cam swept radius + CableKnob with its cable loop
# Rows of the first sweep did not record the axle path. For those the post-to-axle distance is estimated as
# the distance to this segment, which spans the axle positions of the rows that did record it (checked in
# main(): summary key axle_envelope_check). Rows whose anchor is within 60 mm of it were re-solved (stage axle).
AXLE_ENVELOPE = ((-70.0, 132.0), (-69.3, 47.3))
EXTRA_FIELDS = ["stage", "post_axle_src", "cam_clear_mm", "catch_ok", "pri_in_mesh_groove", "pri_ends_in_groove",
                "track_ok", "own_side", "width517_t5_mm", "strain_t5_pct", "stored517_J", "valid_1.0_w30", "valid_1.0_w25",
                "reject_1.0_w30"]


def ref_axle_path():
    return AXLE_ENVELOPE


def dist_to_path(p, path=AXLE_ENVELOPE) -> float:
    a, b, q = np.array(path[0], float), np.array(path[1], float), np.array(p, float)
    d = b - a
    t = float(np.clip(np.dot(q - a, d) / np.dot(d, d), 0.0, 1.0))
    return float(np.linalg.norm(q - (a + t * d)))
CAPS = (0.77, 1.0, 1.2)  # 0.77: STR-05 draft (unaudited), 1.0: North Star default, 1.2: what-if
L_FREE = 182.0
STATUS_ORDER = ["ok", "slack", "cam_rotation", "nosolve", "no_reference", "suspect"]
C = dict(blue="#257de0", orange="#f47230", aqua="#00b894", yellow="#f2a600", magenta="#ee7fac",
         green="#008a17", violet="#6a4ce2", red="#ec4647", grey="#9c9c9c", text="#191919", text2="#666666")


def load(src: Path) -> list[dict]:
    """All sweep rows, one per geometry. hand.csv re-solves rows to add the hand force; it is merged in."""
    rows, seen = [], {}
    hand, axle = {}, {}
    for f in sorted(src.glob("*.csv")):
        for r in read_rows(f):
            key = (r["dLp_mm"], r["dLs_rel_mm"], r["post_x"], r["post_y"])
            if f.stem == "hand":
                hand[key] = r
                continue
            if f.stem == "axle":
                axle[key] = r
                continue
            r["track"] = r.get("track") or "twin"  # rows solved before the second rework carry no track column
            if r["status"] == "no_tangent":  # name used by the first two issues; see sweep.solve_case
                r["status"] = "no_reference"
            if r["track"] != "twin" or r.get("Ls_abs_req_mm") is not None:
                key = (r["dLp_mm"], r["Ls_abs_req_mm"], r["post_x"], r["post_y"], r["track"])
            if key in seen:
                continue
            seen[key] = r
            r["stage"] = f.stem
            rows.append(r)
    for key, h in hand.items():
        r = seen.get(key)
        if r is not None and r.get("hand_N") is None:
            for k in ("peak_N", "fill", "strain_pct"):  # same geometry, same solution
                if h.get(k) is not None and r.get(k) is not None and abs(h[k] - r[k]) > 1e-6 * max(1.0, abs(r[k])):
                    raise RuntimeError(f"hand pass does not reproduce {key} {k}: {h[k]} vs {r[k]}")
            r["hand_N"], r["hand_at_draw_mm"] = h["hand_N"], h["hand_at_draw_mm"]
    for key, h in axle.items():  # same re-solve pattern: adds the post-to-axle distance to first-sweep rows
        r = seen.get(key)
        if r is not None and r.get("pri_leave_brace_deg") is None and h.get("pri_leave_brace_deg") is not None:
            for k in ("peak_N", "fill", "strain_pct"):
                if h.get(k) is not None and r.get(k) is not None and abs(h[k] - r[k]) > 1e-6 * max(1.0, abs(r[k])):
                    raise RuntimeError(f"axle pass does not reproduce {key} {k}: {h[k]} vs {r[k]}")
            for k in ("post_axle_min_mm", "post_axle_at_draw_mm", "cable_span_min_mm", "axle_bx", "axle_by",
                      "axle_fx", "axle_fy", "pri_leave_brace_deg", "pri_leave_full_deg", "pri_leave_min_deg"):
                r[k] = h[k]
            if r.get("hand_N") is None:
                r["hand_N"], r["hand_at_draw_mm"] = h.get("hand_N"), h.get("hand_at_draw_mm")
    for r in rows:
        if r.get("post_axle_min_mm") is not None:
            r["post_axle_src"] = "solved"
        else:
            r["post_axle_min_mm"] = dist_to_path((r["post_x"], r["post_y"]))
            r["post_axle_src"] = "envelope"
        r["cam_clear_mm"] = r["post_axle_min_mm"] - KEEP_OUT
        r["catch_ok"] = (r["brace_x"] <= CATCH_SEAT_X) if r.get("brace_x") is not None else None
        lv = r.get("pri_leave_min_deg")
        r["pri_in_mesh_groove"] = None if lv is None else bool(lv >= PRI_R6_MESH_END_DEG)
        b, fu = r.get("pri_leave_brace_deg"), r.get("pri_leave_full_deg")
        # energy, peak, strain and fill depend on the brace and full-draw poses only
        r["pri_ends_in_groove"] = None if b is None else bool(b >= PRI_R6_MESH_END_DEG and fu >= PRI_R6_MESH_END_DEG)
        r["track_ok"] = track_ok(r)
        r["own_side"] = bool(r["post_y"] >= OWN_SIDE_Y_MIN)
    return rows


def track_ok(r: dict) -> bool:
    """The primary string is on track geometry the CAD shows: solved on the mesh track, or solved on the twin's
    track with the brace and full-draw poses both leaving the cam inside the R6 groove (same curve on both).
    A row without the leaving angles is not confirmed."""
    if r.get("track") == "mesh":
        return True
    b, fu = r.get("pri_leave_brace_deg"), r.get("pri_leave_full_deg")
    return bool(b is not None and fu is not None and b >= PRI_R6_MESH_END_DEG and fu >= PRI_R6_MESH_END_DEG)


def derive(r: dict, t: float) -> dict:
    """Section-dependent quantities for thickness t, width sized to 517 N at E 35."""
    w = width_for_peak(r["peak_N"], t)
    eps_b = r["strain_pct"] * t / REF_T
    eps_m = membrane_strain_pct(r, w, t)
    kappa = r["strain_pct"] / 100.0 / (REF_T / 2.0)  # 1/mm, geometry only
    ei_ref = 2.0 * REF_E * 1000.0 * I_single(REF_W, REF_T)
    eta = r["stored_J"] * 1000.0 / (ei_ref * kappa**2 * L_FREE)  # dU / (EI kappa_max^2 L), both sides
    hand = r.get("hand_N")
    return dict(width=w, eps_bend=eps_b, eps=eps_b + eps_m, eps_membrane=eps_m, eta=eta,
                stored517=PEAK_NOMINAL_N * r["fill"] * r["stroke_mm"] / 1000.0,
                hand517=(hand * PEAK_NOMINAL_N / r["peak_N"]) if hand is not None and hand == hand else None)


HAND_TODAY_N = 100.93  # today's build, carriage_statics, simulated (North Star default "about 100 N")


def reject(r: dict, t: float, cap: float, wmax: float = WMAX) -> str:
    """Why a geometry is not valid ('' if it is). First reason in the order of the feasibility list."""
    if r["status"] != "ok":
        return r["status"]
    if not track_ok(r):
        return "primary_track"
    if r["cam_clear_mm"] < 0.0:
        return "cam_keep_out"
    if not r["catch_ok"]:
        return "brace_forward_of_catch"
    d = derive(r, t)
    if d["width"] > wmax:
        return "width"
    if d["eps"] > cap:
        return "strain"
    return ""


def feasible(r: dict, t: float, cap: float, wmax: float = WMAX, hand_cap: float | None = None) -> bool:
    if r["status"] != "ok" or not track_ok(r) or r["cam_clear_mm"] < 0.0 or not r["catch_ok"]:
        return False
    d = derive(r, t)
    if hand_cap is not None and (d["hand517"] is None or d["hand517"] > hand_cap):
        return False
    return d["eps"] <= cap and d["width"] <= wmax


ANCHOR_SETS = {
    # all anchors searched (most need a CAD check: see map.md)
    "any": lambda r: True,
    # on its own side of the body with the CAD knob: post centre y >= 21.5 = plate outer face 12.5 + knob with its
    # cable 9.0 (audit STR-02.2 F3)
    "own": lambda r: r["post_y"] >= OWN_SIDE_Y_MIN,
    # the same with the margin CAD-10 r2 asks along the front slot (unaudited)
    "own235": lambda r: r["post_y"] >= OWN_SIDE_Y_CAD10,
    # strings only: the CAD CableKnob post
    "cadpost": lambda r: abs(r["post_x"] - POST0[0]) < 1e-6 and abs(r["post_y"] - POST0[1]) < 1e-6,
    # the knob moved along x only, at the CAD y
    "cady": lambda r: abs(r["post_y"] - POST0[1]) < 1e-6,
}
# "pri" variants: the primary leaves the cam inside the R6 groove at brace and at full draw, so the result does
# not use the flat read from the mesh (it is the same on the twin's track and on the mesh track)
for _k in ("any", "own", "cady", "cadpost"):
    ANCHOR_SETS[_k + "_pri"] = (lambda f: lambda r: f(r) and r.get("pri_ends_in_groove") is True)(ANCHOR_SETS[_k])


def best(rows, t, cap, wmax=WMAX, anchors="any", key="fill", hand_cap=None):
    c = [r for r in rows if feasible(r, t, cap, wmax, hand_cap) and ANCHOR_SETS[anchors](r)]
    if key == "energy":
        return max(c, key=lambda r: r["fill"] * r["stroke_mm"]) if c else None
    return max(c, key=lambda r: r["fill"]) if c else None


def best_width_capped(rows, t, cap, wmax=WMAX, anchors="any") -> dict | None:
    """Best stored energy when the limb is at most wmax wide and the peak may be below 517 N (audit STR-02.2 O4).
    A geometry that needs more than wmax for 517 N is built with wmax limbs: peak and energy scale by wmax/width.
    Every other test is kept."""
    best = None
    for r in rows:
        if (r["status"] != "ok" or r.get("fill") is None or not track_ok(r) or r["cam_clear_mm"] < 0.0
                or not r["catch_ok"] or not ANCHOR_SETS[anchors](r)):
            continue
        d = derive(r, t)
        if d["eps"] > cap:
            continue
        k = min(1.0, wmax / d["width"])
        if best is None or d["stored517"] * k > best["energy_J"]:
            best = dict(energy_J=d["stored517"] * k, peak_N=PEAK_NOMINAL_N * k, width_mm=min(d["width"], wmax),
                        fill=r["fill"], stroke_mm=r["stroke_mm"], brace_x_B=r["brace_x"], post_B=[r["post_x"], r["post_y"]],
                        dLp_mm=r["dLp_mm"], Ls_mm=r["Ls_mm"], track=r["track"], strain_pct=d["eps"],
                        brace_Tp_N=r["brace_Tp_N"] * PEAK_NOMINAL_N * k / r["peak_N"],
                        brace_Ts_N=r["brace_Ts_N"] * PEAK_NOMINAL_N * k / r["peak_N"],
                        hand_N=(d["hand517"] * k) if d["hand517"] is not None else None)
    return best


def limiting(rows, r_best, t, cap, wmax=WMAX) -> dict:
    """Which constraint stops the curve: best fill and best energy (J at 517 N) with each constraint dropped."""
    def top(c):
        c = list(c)
        if not c:
            return None
        return dict(fill=max(r["fill"] for r in c), energy_J=max(derive(r, t)["stored517"] for r in c), n=len(c))

    def sel(status="ok", cam=True, catch=True, width=True, strain=True, track=True, own=False, flat=True):
        for r in rows:
            if r["status"] != status or r.get("fill") is None:
                continue
            if track is True and not r["track_ok"]:
                continue
            if track == "twin_only" and r["track"] != "twin":  # the first two issues: the twin's arc, valid or not
                continue
            if own and not r["own_side"]:
                continue
            if not flat and r.get("pri_ends_in_groove") is not True:
                continue
            d = derive(r, t)
            if ((not cam or r["cam_clear_mm"] >= 0.0) and (not catch or r["catch_ok"])
                    and (not width or d["width"] <= wmax) and (not strain or d["eps"] <= cap)):
                yield r

    return dict(all_constraints=top(sel()), anchor_on_its_own_side=top(sel(own=True)),
                primary_not_on_the_flat=top(sel(flat=False)),
                own_side_and_primary_not_on_the_flat=top(sel(own=True, flat=False)),
                without_strain_cap=top(sel(strain=False)),
                without_width_cap=top(sel(width=False)), without_cam_keep_out=top(sel(cam=False)),
                without_catch=top(sel(catch=False)), over_120deg_rotation=top(sel(status="cam_rotation")),
                discarded_suspect=top(sel(status="suspect")),
                twin_arc_the_cam_does_not_have=top(sel(track="twin_only")))


def summarise(r: dict, t: float) -> dict:
    d = derive(r, t)
    k35 = PEAK_NOMINAL_N / r["peak_N"]  # force scale from the reference section to the sized section
    return dict(
        dLp_mm=r["dLp_mm"], dLs_rel_mm=r["dLs_rel_mm"], post_B=[r["post_x"], r["post_y"]],
        Lp_half_mm=r["Lp_mm"], Ls_mm=r["Ls_mm"], thickness_mm=t, width_mm_scaled25=round(d["width"], 2),
        width_mm_rectangular=round(width_for_peak(r["peak_N"], t, mode="rectangular"), 2),
        fill=r["fill"], stroke_mm=r["stroke_mm"], brace_x_B=r["brace_x"],
        stored_J={"E30": d["stored517"] * 30 / 35, "E35": d["stored517"], "E40": d["stored517"] * 40 / 35},
        peak_N={"E30": PEAK_NOMINAL_N * 30 / 35, "E35": PEAK_NOMINAL_N, "E40": PEAK_NOMINAL_N * 40 / 35},
        strain_bending_pct=d["eps_bend"], strain_with_membrane_bound_pct=d["eps"],
        cam_rotation_deg=r["cam_rot_deg"], brace_Tp_N_E35=r["brace_Tp_N"] * k35, brace_Ts_N_E35=r["brace_Ts_N"] * k35,
        full_Tp_N_E40=r["full_Tp_N"] * k35 * 40 / 35, full_Ts_N_E40=r["full_Ts_N"] * k35 * 40 / 35,
        axle_full_N_E35=r["axle_full_N"] * k35, column_angle_deg=r["column_angle_deg"],
        F_mid_over_peak=r["F_mid_over_peak"], energy_capacity_use_eta=d["eta"],
        hand_max_N_E35=d["hand517"], hand_max_N_E40=(d["hand517"] * 40 / 35) if d["hand517"] else None,
        hand_at_draw_mm=r.get("hand_at_draw_mm"),
        post_axle_min_mm=r["post_axle_min_mm"], post_axle_src=r["post_axle_src"], cam_clear_mm=r["cam_clear_mm"],
        cable_span_min_mm=r.get("cable_span_min_mm"), catch_margin_mm=CATCH_SEAT_X - r["brace_x"],
        fits_25mm_stack=bool(d["width"] <= STACK_WIDTH_MM), stage=r.get("stage"), z_gaps=z_gaps(d["width"]),
        pri_leave_brace_deg=r.get("pri_leave_brace_deg"), pri_leave_min_deg=r.get("pri_leave_min_deg"),
        pri_leave_full_deg=r.get("pri_leave_full_deg"),
        pri_in_mesh_groove=r.get("pri_in_mesh_groove"), pri_ends_in_groove=r.get("pri_ends_in_groove"),
        track=r["track"], sec_leave_max_deg=r.get("sec_leave_max_deg"), own_side=r["own_side"],
        min_Ts_N_E35=(r["min_Ts_N"] * k35) if r.get("min_Ts_N") is not None else None,
        min_Tp_N_E35=(r["min_Tp_N"] * k35) if r.get("min_Tp_N") is not None else None,
        anchor_moved=not (abs(r["post_x"] - POST0[0]) < 1e-6 and abs(r["post_y"] - POST0[1]) < 1e-6),
        provenance="simulated (E assumed 35, 30-40 GPa; section scaled_25mm assumed)",
    )


# ------------------------------------------------------------------------------------------------ plots

def _ax_style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(True, color="#e6e6e6", lw=0.6)
    ax.tick_params(colors=C["text2"], labelsize=8)


def plot_all(rows, out: Path, picks: dict, details: dict | None):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ok = [r for r in rows if r["status"] == "ok" and r["track_ok"] and r["cam_clear_mm"] >= 0.0 and r["catch_ok"]]

    def cls(r):
        if r["status"] not in ("ok", "cam_rotation"):
            return r["status"]
        if not r["track_ok"]:
            return "track"
        if r["status"] != "ok":
            return r["status"]
        return "cam" if r["cam_clear_mm"] < 0.0 else ("ok" if r["catch_ok"] else "catch")

    # 1. fill vs strain, every solved geometry, t = 5
    fig, ax = plt.subplots(figsize=(10.2, 4.8))
    cols = {"ok": C["blue"], "slack": C["grey"], "cam_rotation": C["orange"], "suspect": C["red"],
            "cam": C["magenta"], "catch": C["yellow"], "track": "#c9b8f2"}
    lab = {"ok": "valid", "slack": "slack at brace (invalid)", "cam_rotation": "cam rotation > 120° (invalid)",
           "suspect": "energy not conserved (discarded)", "cam": "cable post inside the cam (invalid)",
           "catch": "brace forward of the catch (invalid)",
           "track": "solved on the twin's R6 arc past 131.8°, which the cam does not have (invalid)"}
    for st in ("track", "slack", "cam_rotation", "suspect", "cam", "catch", "ok"):
        rr = [r for r in rows if cls(r) == st and r.get("fill") is not None]
        if not rr:
            continue
        x = [derive(r, 5.0)["eps"] for r in rr]
        y = [r["fill"] for r in rr]
        wide = [derive(r, 5.0)["width"] > WMAX for r in rr]
        ax.scatter([a for a, b in zip(x, wide) if not b], [a for a, b in zip(y, wide) if not b], s=9,
                   color=cols[st], label=lab[st], alpha=0.75, lw=0)
        ax.scatter([a for a, b in zip(x, wide) if b], [a for a, b in zip(y, wide) if b], s=9, facecolors="none",
                   edgecolors=cols[st], lw=0.6, alpha=0.6)
    ax.scatter([], [], s=9, facecolors="none", edgecolors=C["blue"], label="needs > 30 mm width at 517 N")
    for cap in CAPS:
        ax.axvline(cap, color=C["text2"], lw=0.8, ls="--")
        ax.text(cap, 0.565, f" {cap:.2f} %", fontsize=7, color=C["text2"], va="top")
    ax.axhline(0.545, color=C["red"], lw=0.8)
    ax.text(0.42, 0.548, "fill needed for 41 J at 517 N", fontsize=7, color=C["text"])
    ax.axhline(0.5, color=C["text2"], lw=0.6, ls=":")
    ax.text(0.42, 0.503, "linear spring", fontsize=7, color=C["text2"])
    fr = sorted(ok, key=lambda r: derive(r, 5.0)["eps"])
    fx, fy, m = [], [], -1
    for r in fr:
        if derive(r, 5.0)["width"] <= WMAX and r["fill"] > m:
            m = r["fill"]
            fx.append(derive(r, 5.0)["eps"])
            fy.append(m)
    ax.step(fx, fy, where="post", color=C["text"], lw=1.2, label="frontier (valid, width ≤ 30)")
    b = picks.get("t5_cap1.0_own")
    if b:
        ax.scatter([b["strain_with_membrane_bound_pct"]], [b["fill"]], s=60, marker="*", color=C["green"], zorder=5,
                   label=f"max fill at 1.0 %, anchor on its own side: {b['fill']:.3f} ({b['stored_J']['E35']:.1f} J)")
    be = picks.get("t5_cap1.0")
    if be:
        ax.scatter([be["strain_with_membrane_bound_pct"]], [be["fill"]], s=60, marker="P", color=C["violet"], zorder=5,
                   label=f"max fill at 1.0 %, any anchor: {be['fill']:.3f} ({be['stored_J']['E35']:.1f} J)")
    ax.scatter([1.0096], [0.2625], s=40, marker="D", color=C["text"], zorder=5, label="today's build 0.2625")
    ax.set_xlim(0.4, 2.2)
    ax.set_ylim(0.1, 0.58)
    ax.set_xlabel("peak limb strain at full draw, t = 5 mm (bending + membrane bound), %", fontsize=8)
    ax.set_ylabel("fill factor = mean / peak hook force", fontsize=8)
    ax.set_title("Every solved geometry: fill factor against strain (simulated, E-free)", fontsize=9, loc="left")
    ax.legend(fontsize=7, loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False)
    _ax_style(ax)
    fig.tight_layout()
    fig.savefig(out / "map_fill_vs_strain.png", dpi=130)
    plt.close(fig)

    # 2. anchor map in B: best valid energy and best valid fill per anchor (t 5, 1.0 %, <= 30 mm)
    anchors = sorted({(r["post_x"], r["post_y"]) for r in rows})
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.6))
    for ax, (key, title, vmin, vmax, fmt) in zip(axs, (
            ("stored517", "best valid stored energy at 517 N, J (E 35)", 16.0, 25.0, "{:.1f}"),
            ("fill", "best valid fill factor", 0.22, 0.36, "{:.2f}"))):
        px, py, pv, nx, ny, kx, ky, ex, ey = [], [], [], [], [], [], [], [], []
        for (x, y) in anchors:
            rr = [r for r in rows if r["post_x"] == x and r["post_y"] == y]
            fe = [r for r in rr if feasible(r, 5.0, 1.0)]
            if fe:
                px.append(x), py.append(y)
                pv.append(max((derive(r, 5.0)["stored517"] if key == "stored517" else r["fill"]) for r in fe))
            elif all(r["status"] == "no_reference" for r in rr):
                nx.append(x), ny.append(y)
            elif any(r["status"] == "ok" and r["cam_clear_mm"] < 0.0 for r in rr):
                kx.append(x), ky.append(y)
            else:
                ex.append(x), ey.append(y)
        ax.axhspan(-OWN_SIDE_Y_MIN, OWN_SIDE_Y_MIN, color="#f0f0f0", zorder=0)
        ax.axhspan(-PLATE_OUTER_FACE_Y, PLATE_OUTER_FACE_Y, color="#dcdcdc", zorder=0)
        ax.axhline(0, color=C["text2"], lw=0.6, ls=":")
        ax.add_patch(plt.Rectangle((-250.69, -35.2), 70.0, 70.4, fill=False, ec=C["text2"], lw=0.8, ls="--"))
        ax.text(-249, 30.5, "Tensioner (CAD)", fontsize=6, color=C["text2"])
        sc = ax.scatter(px, py, c=pv, cmap="Blues", vmin=vmin, vmax=vmax, s=46, edgecolors=C["text"], lw=0.4, zorder=3)
        if nx:
            ax.scatter(nx, ny, marker="x", s=22, color=C["grey"], lw=0.9, label="not solved (no reference length)")
        ax.scatter(kx, ky, marker="s", s=22, color=C["magenta"], lw=0, label="cable post inside the cam")
        ax.scatter(ex, ey, marker="o", s=16, facecolors="none", edgecolors=C["grey"], lw=0.7,
                   label="searched, nothing valid")
        top = sorted(zip(pv, px, py), reverse=True)[:1]  # the best anchor only: its neighbours are within the colour step
        top_own = sorted([q for q in zip(pv, px, py) if q[2] >= OWN_SIDE_Y_MIN], reverse=True)[:1]
        for (v, x, y), name, off in [(q, "best", (45, 22)) for q in top] + [(q, "best, own side", (-150, 95)) for q in top_own]:
            ax.annotate(f"{name} {fmt.format(v)} at B({x:.1f}, {y:.1f})", (x, y), fontsize=7, color=C["text"],
                        xytext=off, textcoords="offset points",
                        arrowprops=dict(arrowstyle="-", lw=0.5, color=C["text2"]))
        ax.scatter([POST0[0]], [POST0[1]], marker="D", s=44, color=C["orange"], zorder=4, label="CAD CableKnob")
        sol = [r for r in rows if r.get("axle_fx") is not None]
        if sol:
            ax.scatter([r["axle_fx"] for r in sol] + [r["axle_bx"] for r in sol],
                       [r["axle_fy"] for r in sol] + [r["axle_by"] for r in sol], s=3, color=C["red"], alpha=0.25,
                       lw=0)
            ax.scatter([], [], s=14, color=C["red"], lw=0, label="cam axle at brace (top) and full draw")
        ax.set_xlim(-255, -55)
        ax.set_ylim(-90, 135)
        ax.set_aspect("equal")
        ax.set_xlabel("cable anchor x in B, mm", fontsize=8)
        ax.set_ylabel("cable anchor y in B, mm (+Y cam)", fontsize=8)
        ax.text(-252, -11.0, "body plates |y| < 12.5", fontsize=6, color=C["text2"])
        ax.text(-252, 15.0, "CAD knob does not fit: |y| < 21.5", fontsize=6, color=C["text2"])
        ax.set_title(f"Per anchor: {title}\nt 5, strain ≤ 1.0 %, width ≤ 30 mm (simulated)", fontsize=8.5, loc="left")
        ax.legend(fontsize=6.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
        fig.colorbar(sc, ax=ax, shrink=0.75).ax.tick_params(labelsize=7)
        _ax_style(ax)
    fig.tight_layout()
    fig.subplots_adjust(bottom=0.2)
    fig.savefig(out / "map_anchor_best_fill.png", dpi=130)
    plt.close(fig)

    # 3. string-length planes at the CAD anchor and at the max-energy anchor
    posts = [("CAD anchor", (POST0[0], POST0[1]))]
    # second panel: the moved anchor with the densest grid next to the energy optimum (the optimum's own anchor
    # comes from the refine stage and has no grid around it); the star is the best valid point at that anchor
    dense = (-165.0, -15.0)
    cand = [r for r in rows if (r["post_x"], r["post_y"]) == dense and feasible(r, 5.0, 1.0)]
    be = summarise(max(cand, key=lambda r: derive(r, 5.0)["stored517"]), 5.0) if cand else None
    if be:
        posts.append(("moved anchor", dense))
    fig, axs = plt.subplots(1, len(posts), figsize=(5.6 * len(posts), 5.4), squeeze=False)
    mk = {"slack": "x", "cam_rotation": "^", "nosolve": "s", "no_reference": "s", "suspect": "D"}
    for ax, (name, p) in zip(axs[0], posts):
        rr = [r for r in rows if abs(r["post_x"] - p[0]) < 1e-6 and abs(r["post_y"] - p[1]) < 1e-6]
        grid_rr = [r for r in rr if r["stage"] in ("coarse", "fine", "edge")]
        cont = sorted([r for r in rr if r["stage"].startswith(("contour", "refine", "polish")) and r["status"] == "ok"
                       and 0.997 <= derive(r, 5.0)["eps"] <= 1.0], key=lambda r: r["dLs_rel_mm"])
        cont = list({r["dLs_rel_mm"]: r for r in cont}.values())  # one point per cable length
        ok = [r for r in grid_rr if r["status"] == "ok"]
        fe = [r for r in ok if feasible(r, 5.0, 1.0)]
        nf = [r for r in ok if not feasible(r, 5.0, 1.0)]
        sc = ax.scatter([r["dLs_rel_mm"] for r in fe], [r["dLp_mm"] for r in fe], c=[r["fill"] for r in fe],
                        cmap="Blues", vmin=0.15, vmax=0.4, s=80, edgecolors=C["text"], lw=0.6,
                        label="valid at 1.0 %, width ≤ 30 mm (t 5)")
        tk = [r for r in nf if not r["track_ok"]]
        ax.scatter([r["dLs_rel_mm"] for r in tk], [r["dLp_mm"] for r in tk], marker="_", s=120, color=C["violet"],
                   lw=1.2, zorder=5, label="twin-track point past the R6 groove (re-solved on the mesh track)")
        ax.scatter([r["dLs_rel_mm"] for r in nf], [r["dLp_mm"] for r in nf], c=[r["fill"] for r in nf],
                   cmap="Blues", vmin=0.15, vmax=0.4, s=80, edgecolors=C["red"], lw=1.4,
                   label="solved, but track, strain, width, catch or cam keep-out fails")
        for r in ok:  # the grids interleave: label the coarse grid, and the fine grid only above it (primary >= 60)
            up = r["stage"] != "coarse"
            if up and r["dLp_mm"] < 60:
                continue
            ax.annotate(f"{r['fill']:.2f} / {derive(r, 5.0)['eps']:.2f}", (r["dLs_rel_mm"], r["dLp_mm"]),
                        fontsize=5, ha="center", va="bottom" if up else "top", xytext=(0, 6 if up else -6),
                        textcoords="offset points", color=C["text2"])
        for st in ("slack", "cam_rotation", "nosolve", "no_reference", "suspect"):
            q = [r for r in grid_rr if r["status"] == st]
            if q:
                ax.scatter([r["dLs_rel_mm"] for r in q], [r["dLp_mm"] for r in q], marker=mk[st], s=32,
                           color=C["orange"] if st == "cam_rotation" else C["grey"],
                           label={"slack": "slack at brace", "cam_rotation": "cam rotation > 120°",
                                  "nosolve": "not solved", "no_reference": "no reference length",
                                  "suspect": "energy not conserved"}[st])
        if cont:
            ax.plot([r["dLs_rel_mm"] for r in cont], [r["dLp_mm"] for r in cont], color=C["text"], lw=1.2,
                    label="1.0 % strain line (t 5, root-found)")
        if be and name != "CAD anchor":
            ax.scatter([be["dLs_rel_mm"]], [be["dLp_mm"]], marker="*", s=160, color=C["green"], zorder=6,
                       label=f"best valid at this anchor: {be['stored_J']['E35']:.1f} J")
        ax.scatter([0.0] if name == "CAD anchor" else [], [20.0] if name == "CAD anchor" else [], marker="D", s=50,
                   color=C["text"], zorder=6, label="today's build" if name == "CAD anchor" else None)
        ax.set_xlabel("cable length from its reference, mm", fontsize=8)
        ax.set_ylabel("primary half from the Load string, mm", fontsize=8)
        ax.set_title(f"{name} B({p[0]:.1f}, {p[1]:.1f}). Label: fill / strain % (t 5)", fontsize=8, loc="left")
        ax.legend(fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, frameon=False)
        _ax_style(ax)
    fig.tight_layout()
    fig.savefig(out / "map_string_plane.png", dpi=130)
    plt.close(fig)

    # 5. stored energy against lever hand force, valid at 1.0 % / 30 mm, t 5
    fe = [r for r in rows if feasible(r, 5.0, 1.0) and derive(r, 5.0)["hand517"] is not None]
    if fe:
        fig, ax = plt.subplots(figsize=(7.0, 4.4))
        cad = [r for r in fe if ANCHOR_SETS["cadpost"](r)]
        mv = [r for r in fe if not ANCHOR_SETS["cadpost"](r)]
        ax.scatter([derive(r, 5.0)["hand517"] for r in mv], [derive(r, 5.0)["stored517"] for r in mv], s=10,
                   color=C["blue"], alpha=0.7, lw=0, label="anchor moved")
        ax.scatter([derive(r, 5.0)["hand517"] for r in cad], [derive(r, 5.0)["stored517"] for r in cad], s=16,
                   color=C["orange"], lw=0, label="CAD anchor, strings only")
        ax.scatter([HAND_TODAY_N], [19.76], marker="D", s=50, color=C["text"], zorder=5, label="today's build")
        ax.axvline(HAND_TODAY_N, color=C["text2"], lw=0.8, ls="--")
        ax.axhline(TARGET_STORED_J, color=C["red"], lw=0.8)
        ax.text(ax.get_xlim()[0] + 1, TARGET_STORED_J - 1.2, "41 J aim", fontsize=7, color=C["text"])
        ax.set_xlabel("max lever hand force over the stroke at 517 N peak, N (carriage_statics, E 35)", fontsize=8)
        ax.set_ylabel("stored energy at 517 N peak, J (E 35)", fontsize=8)
        ax.set_title("Valid geometries at strain ≤ 1.0 %, width ≤ 30 mm, t 5: energy costs hand force",
                     fontsize=9, loc="left")
        ax.legend(fontsize=7, frameon=False, loc="lower right")
        _ax_style(ax)
        fig.tight_layout()
        fig.savefig(out / "map_energy_vs_hand.png", dpi=130)
        plt.close(fig)

    # 4. draw curves of the detail runs
    if details:
        fig, ax = plt.subplots(figsize=(7.0, 4.2))
        shown, seen = [], set()
        for name, d in details.items():
            if name.startswith(("main pick", "conv |", "flat |", "twin |")) or "curve" not in d:
                continue
            key = json.dumps(d["inputs"], sort_keys=True)
            if key in seen:
                continue
            seen.add(key)
            shown.append((name, d))
        order = [C["text"], C["blue"], C["orange"], C["aqua"], C["violet"], C["magenta"], C["yellow"], C["green"],
                 C["red"], C["grey"], "#7a5230", "#1b3a6b"]
        for (name, d), col in zip(shown, order):
            cv = d["curve"]
            ax.plot(cv["draw"], cv["hook"], color=col, lw=2, label=f"{name}: fill {d['metrics']['fill_factor']:.3f}, "
                    f"{d['metrics']['stored_energy_J']:.1f} J")
        ax.set_xlabel("draw from brace, mm", fontsize=8)
        ax.set_ylabel("hook force at the nut, N (E 35 assumed)", fontsize=8)
        ax.set_title("Draw curves, sections sized to 517 N at E 35 (simulated)", fontsize=9, loc="left")
        ax.legend(fontsize=7, frameon=False, loc="upper left")
        _ax_style(ax)
        fig.tight_layout()
        fig.savefig(out / "map_draw_curves.png", dpi=130)
        plt.close(fig)


def _valid_stats(rows) -> dict:
    """Counts and the energy-against-hand-force fit over the rows valid at t 5, 1.0 %, <= 30 mm."""
    v = [r for r in rows if feasible(r, 5.0, 1.0)]
    h = [(derive(r, 5.0)["hand517"], derive(r, 5.0)["stored517"]) for r in v if derive(r, 5.0)["hand517"] is not None]
    slope, icpt = np.polyfit([a for a, _ in h], [b for _, b in h], 1) if len(h) > 2 else (None, None)
    pri = [r for r in v if r.get("pri_in_mesh_groove") is not None]
    return dict(n=len(v), n_anchors=len({(r["post_x"], r["post_y"]) for r in v}), n_with_hand=len(h),
                energy_per_hand_J_per_N=slope, hand_per_energy_N_per_J=(1.0 / slope) if slope else None,
                n_with_primary_angle=len(pri), n_primary_inside_mesh_groove=sum(1 for r in pri if r["pri_in_mesh_groove"]),
                n_own_side=sum(1 for r in v if r["own_side"]),
                n_mesh_track=sum(1 for r in v if r["track"] == "mesh"),
                n_ends_in_groove=sum(1 for r in v if r.get("pri_ends_in_groove") is True),
                sec_leave_max_deg_over_solved=max((r["sec_leave_max_deg"] for r in rows
                                                   if r.get("sec_leave_max_deg") is not None), default=None),
                sec_leave_max_deg_over_valid=max((r["sec_leave_max_deg"] for r in v
                                                  if r.get("sec_leave_max_deg") is not None), default=None),
                n_rows_with_cable_angle=sum(1 for r in rows if r.get("sec_leave_max_deg") is not None),
                cable_track_end_deg=SEC_R28_END_DEG,
                min_Ts_minus_brace_Ts_N=min((r["min_Ts_N"] - r["brace_Ts_N"] for r in v
                                             if r.get("min_Ts_N") is not None), default=None),
                n_fits_25mm=sum(1 for r in v if derive(r, 5.0)["width"] <= STACK_WIDTH_MM),
                brace_x_min=min(r["brace_x"] for r in v), brace_x_max=max(r["brace_x"] for r in v),
                n_anchors_searched=len({(r["post_x"], r["post_y"]) for r in rows}),
                n_anchors_no_reference=len({(r["post_x"], r["post_y"]) for r in rows if r["status"] == "no_reference"}),
                n_anchors_no_reference_with_a_solution=len(
                    {(r["post_x"], r["post_y"]) for r in rows if r["status"] == "no_reference"}
                    & {(r["post_x"], r["post_y"]) for r in rows if r["status"] in ("ok", "cam_rotation", "slack")}),
                n_anchors_no_reference_with_a_valid_point=len(
                    {(r["post_x"], r["post_y"]) for r in rows if r["status"] == "no_reference"}
                    & {(r["post_x"], r["post_y"]) for r in v}),
                stages={st: sum(1 for r in rows if r.get("stage") == st) for st in sorted({r.get("stage") for r in rows})})


TABLE_PICKS = [  # (row label, pick key)
    ("strings only (CAD anchor)", "t5_cap1.0_cadpost_maxenergy"),
    ("max energy, own side (y ≥ 21.5), ≤ 30", "t5_cap1.0_own_maxenergy"),
    ("max energy, own side, y ≥ 23.5 (CAD-10 r2), ≤ 30", "t5_cap1.0_own235_maxenergy"),
    ("max energy, knob moved in x only, ≤ 30", "t5_cap1.0_cady_maxenergy"),
    ("max energy, own side, primary not on the flat, ≤ 30", "t5_cap1.0_own_pri_maxenergy"),
    ("max energy, own side, ≤ 25 (CAD stack)", "t5_cap1.0_own_w25_maxenergy"),
    ("max energy, own side, primary not on the flat, ≤ 25", "t5_cap1.0_own_pri_w25_maxenergy"),
    ("max fill, own side, ≤ 30", "t5_cap1.0_own"),
    ("max fill, own side, primary not on the flat, ≤ 30", "t5_cap1.0_own_pri"),
    ("max fill, own side, ≤ 25", "t5_cap1.0_own_w25"),
    ("max energy, any anchor (through the body), ≤ 30", "t5_cap1.0_maxenergy"),
    ("max energy, any anchor, ≤ 25", "t5_cap1.0_w25_maxenergy"),
    ("max fill, any anchor, ≤ 30", "t5_cap1.0"),
    ("max fill, any anchor, primary not on the flat, ≤ 30", "t5_cap1.0_pri"),
    ("max energy, own side, hand ≤ today, ≤ 30", "t5_cap1.0_own_hand"),
    ("max energy, t 6, 1.0 %, own side, ≤ 30", "t6_cap1.0_own_maxenergy"),
    ("max energy, 1.2 % what-if, own side, ≤ 30", "t5_cap1.2_own_maxenergy"),
    ("max energy, 0.77 % (STR-05 draft), own side, ≤ 30", "t5_cap0.77_own_maxenergy"),
    ("max energy, t 6, 1.0 %, ≤ 30", "t6_cap1.0_maxenergy"),
    ("max energy, t 6, 1.0 %, ≤ 25", "t6_cap1.0_w25_maxenergy"),
    ("max energy, 1.2 % what-if, ≤ 30", "t5_cap1.2_maxenergy"),
    ("max energy, 1.2 % what-if, ≤ 25", "t5_cap1.2_w25_maxenergy"),
    ("max energy, 0.77 % (STR-05 draft), ≤ 30", "t5_cap0.77_maxenergy"),
    ("max energy, 0.77 %, ≤ 25", "t5_cap0.77_w25_maxenergy"),
]


def flat_radius_table(details: dict) -> dict:
    """The flat of the mesh track is solved with a large radius R (mesh_track.FLAT_RADIUS_MM, 400). For the picks
    re-solved at other radii: the values per radius and the straight-flat limit. The error goes as 1/R, so the limit
    is taken from the two largest radii R1 < R2 as v(R2) + (v(R2) - v(R1)) * R1 / (R2 - R1)."""
    out = {}
    for name, d in details.items():
        if not name.startswith("flat |") or "metrics" not in d:
            continue
        label = name.split("|")[1].strip()
        base = details.get(label)
        if base is None or "metrics" not in base:
            continue
        e = out.setdefault(label, {"runs": {float(base["inputs"].get("flat_radius") or 400.0): base["metrics"]}})
        e["runs"][float(d["inputs"]["flat_radius"])] = d["metrics"]
    keys = ("fill_factor", "stored_energy_J", "stroke_mm", "brace_x_B", "peak_hook_N", "cam_rotation_deg")
    for label, e in out.items():
        rr = sorted(e["runs"])
        r1, r2 = rr[-2], rr[-1]
        e["limit"] = {k: e["runs"][r2][k] + (e["runs"][r2][k] - e["runs"][r1][k]) * r1 / (r2 - r1) for k in keys}
        e["runs"] = {f"{r:.0f}": {k: e["runs"][r][k] for k in keys} for r in rr}
        tw = details.get(f"twin | {label} | twin track (arc the cam does not have)")
        if tw and "metrics" in tw:
            e["twin_track"] = {k: tw["metrics"][k] for k in keys}
    return out


def write_tables(summary: dict, out: Path):
    """docs/strings/map_tables.md: the tables of map.md, generated, so the text cannot drift from the data."""
    def f(v, n=1):
        return "n/a" if v is None else f"{v:.{n}f}"

    def sgn(v):
        return "n/a" if v is None else f"{v:+.2f}"

    L = ["# STR-02 map tables (generated by map_report.py from map_summary.json; do not edit)", "",
         "All values `simulated`; E 35 GPa `assumed`; width sized to 517 N at E 35 (scaled_25mm section, `assumed`).",
         "Energies at E 30 and E 40 are 30/35 and 40/35 of the E 35 value; so are all forces.", "",
         "## Picks", "",
         "| Pick | Anchor B | Primary Δ / half Lp | Cable Δref / Ls | Width (rect.) | Fill | Stored J E30 / 35 / 40 | Stroke | "
         "Strain % bend / +membr. | Cam rot. ° | Brace x (behind catch) | Post–axle min (clear of cam) | "
         "Track; primary leaves at brace / full ° (< 131.8 = on the flat) | Cable leaves R28 at, max ° (arc ends 56.5) | "
         "Limb–cam z gap lower / upper | Brace Tp / Ts N | "
         "Ts full E40 | Hand N E35 / E40 | Column ° | η |", "|" + "---|" * 20]
    for label, key in TABLE_PICKS:
        p = summary["picks"].get(key)
        if not p:
            L.append(f"| {label} | none valid |" + " |" * 18)
            continue
        z = p["z_gaps"]
        e = p["stored_J"]
        L.append(
            f"| {label} | {p['post_B'][0]:.1f}, {p['post_B'][1]:.1f} | {p['dLp_mm']:+.2f} / {p['Lp_half_mm']:.2f} | "
            f"{sgn(p['dLs_rel_mm'])} / {p['Ls_mm']:.2f} | {p['width_mm_scaled25']:.2f} ({p['width_mm_rectangular']:.2f}) | "
            f"{p['fill']:.4f} | {e['E30']:.2f} / **{e['E35']:.2f}** / {e['E40']:.2f} | {p['stroke_mm']:.1f} | "
            f"{p['strain_bending_pct']:.4f} / {p['strain_with_membrane_bound_pct']:.4f} | {p['cam_rotation_deg']:.1f} | "
            f"{p['brace_x_B']:.2f} ({p['catch_margin_mm']:.2f}) | {p['post_axle_min_mm']:.1f} ({p['cam_clear_mm']:.1f}"
            f"{'' if p['post_axle_src'] == 'solved' else ', est.'}) | {p['track']}; {f(p['pri_leave_brace_deg'])} / "
            f"{f(p['pri_leave_full_deg'])} | {f(p['sec_leave_max_deg'])} | "
            f"{z['limb_to_cam_lower_mm']:.2f} / {z['limb_to_cam_upper_mm']:.2f} | "
            f"{p['brace_Tp_N_E35']:.1f} / {p['brace_Ts_N_E35']:.1f} | {p['full_Ts_N_E40']:.0f} | "
            f"{f(p['hand_max_N_E35'])} / {f(p['hand_max_N_E40'])} | {p['column_angle_deg']:.1f} | "
            f"{p['energy_capacity_use_eta']:.3f} |")
    L += ["", "## What each constraint costs (t 5, 1.0 %)", "",
          "| Constraint set | ≤ 30 mm: best fill | ≤ 30 mm: best J | ≤ 25 mm: best fill | ≤ 25 mm: best J |", "|---|---|---|---|---|"]
    a, b = summary["limiting"]["t5_cap1.0"], summary["limiting"]["t5_cap1.0_w25"]
    for k in a:
        x, y = a[k] or {}, b[k] or {}
        L.append(f"| {k.replace('_', ' ')} | {f(x.get('fill'), 4)} | {f(x.get('energy_J'), 2)} | {f(y.get('fill'), 4)} | "
                 f"{f(y.get('energy_J'), 2)} |")
    L += ["", "## Frontier against the strain cap", "",
          "| Cap % | t 5 ≤ 30: fill | J | t 5 ≤ 25: fill | J | t 6 ≤ 30: fill | J | t 6 ≤ 25: fill | J |", "|" + "---|" * 9]
    fr = summary["frontier"]
    for i, row in enumerate(fr["t5"]):
        cells = []
        for k in ("t5", "t5_w25", "t6", "t6_w25"):
            cells += [f(fr[k][i]["fill"], 4), f(fr[k][i]["energy_J"], 2)]
        L.append(f"| {row['cap']:.1f} | " + " | ".join(cells) + " |")
    L += ["", "## Limbs at the width cap, peak allowed below 517 N", "",
          "The picks size the width to 517 N. Here a geometry that would need more than the cap is built with limbs at "
          "the cap; its peak and energy scale down together. All other tests kept.", "",
          "| Cap %, thickness | Anchors | Width cap | Stored J E35 | Peak N E35 | Width | Fill | Stroke | Anchor B | "
          "Primary Δ | Cable Ls | Track | Brace Tp / Ts N | Hand N |", "|" + "---|" * 14]
    for key, c in summary["width_capped"].items():
        tt, cap, aset = key.split("_")[:3]
        lab = f"| {cap[3:]}, t {tt[1:]} | {'own side' if aset == 'own' else 'any'} | {'25' if key.endswith('_w25') else '30'} |"
        if not c:
            L.append(lab + " none |" + " |" * 10)
            continue
        L.append(lab + f" **{c['energy_J']:.2f}** | {c['peak_N']:.0f} | {c['width_mm']:.2f} | {c['fill']:.4f} | "
                 f"{c['stroke_mm']:.1f} | {c['post_B'][0]:.1f}, {c['post_B'][1]:.1f} | {c['dLp_mm']:+.2f} | {c['Ls_mm']:.2f} | "
                 f"{c['track']} | {c['brace_Tp_N']:.1f} / {c['brace_Ts_N']:.1f} | {f(c['hand_N'])} |")
    L += ["", "## Counts", "", "Status of every solve: " + ", ".join(f"{k} {v}" for k, v in summary["status_counts"].items()),
          "", "First reason a row is not valid at t 5, 1.0 %, ≤ 30 mm: "
          + ", ".join(f"{k} {v}" for k, v in sorted(summary["reject_counts_t5_cap1p0_w30"].items())), ""]
    if summary.get("details"):
        L += ["## Direct solves of the picks (stage details)", "",
              "| Run | Peak N | ΔU J | Fill | Strain % (bending) | Cam rot. ° | Brace x | Hand N | W − ΔU mJ | Monotonic |",
              "|" + "---|" * 10]
        for k, v in summary["details"].items():
            if k.startswith(("flat |", "twin |")):
                continue
            m = v["metrics"]
            L.append(f"| {k} | {m['peak_hook_N']:.3f} | {m['stored_energy_J']:.4f} | {m['fill_factor']:.5f} | "
                     f"{m['peak_strain_pct']:.4f} | {m['cam_rotation_deg']:.3f} | {m['brace_x_B']:.3f} | "
                     f"{v['hand_max_N']:.2f} | {m['work_energy_diff_J'] * 1000:.2f} | {m['monotonic']} |")
    if summary.get("flat_radius"):
        L += ["", "## Radius given to the flat of the mesh track", "",
              "Same build, same width; only the radius that stands for the straight flat changes (400 in every sweep row). "
              "The limit is the straight flat, extrapolated in 1/R from the two largest radii.", "",
              "| Pick | Flat radius mm | Fill | ΔU J | Stroke | Brace x | Peak N | Cam rot. ° |", "|" + "---|" * 8]
        for label, e in summary["flat_radius"].items():
            lines = [(f"{r}", m) for r, m in e["runs"].items()] + [("**straight flat (limit)**", e["limit"])]
            if e.get("twin_track"):
                lines.append(("twin's R6 arc (not on the part)", e["twin_track"]))
            for r, m in lines:
                L.append(f"| {label} | {r} | {m['fill_factor']:.5f} | {m['stored_energy_J']:.4f} | {m['stroke_mm']:.2f} | "
                         f"{m['brace_x_B']:.2f} | {m['peak_hook_N']:.2f} | {m['cam_rotation_deg']:.2f} |")
    (out / "map_tables.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, default=Path("audit_out/str02"))
    ap.add_argument("--out", type=Path, default=Path("docs/strings"))
    ap.add_argument("--details", type=Path, default=None, help="json written by the detail stage")
    a = ap.parse_args(argv)
    rows = load(a.src)
    a.out.mkdir(parents=True, exist_ok=True)
    for r in rows:
        if r.get("fill") is not None and r.get("peak_N"):
            d = derive(r, 5.0)
            r["width517_t5_mm"], r["strain_t5_pct"], r["stored517_J"] = d["width"], d["eps"], d["stored517"]
        r["valid_1.0_w30"] = feasible(r, 5.0, 1.0, WMAX)
        r["valid_1.0_w25"] = feasible(r, 5.0, 1.0, STACK_WIDTH_MM)
        r["reject_1.0_w30"] = reject(r, 5.0, 1.0, WMAX)
    with open(a.out / "map_sweep.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS + EXTRA_FIELDS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in sorted(rows, key=lambda r: (r["post_x"], r["post_y"], r["dLp_mm"], r.get("Ls_mm") or 0.0,
                                             r["dLs_rel_mm"] if r["dLs_rel_mm"] is not None else 0.0, r["track"])):
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})

    counts = {s: sum(1 for r in rows if r["status"] == s) for s in STATUS_ORDER}
    rejects = {}
    for r in rows:
        k = r["reject_1.0_w30"] or "valid"
        rejects[k] = rejects.get(k, 0) + 1
    picks, lims = {}, {}
    for t in (5.0, 6.0):
        for cap in CAPS:
            key = f"t{t:.0f}_cap{cap}"
            lims[key] = limiting(rows, None, t, cap)
            lims[key + "_w25"] = limiting(rows, None, t, cap, STACK_WIDTH_MM)
            for wtag, wmax in (("", WMAX), ("_w25", STACK_WIDTH_MM)):
                for anchors in ("any", "own", "own235", "cady", "cadpost", "any_pri", "own_pri"):
                    atag = {"any": "", "any_pri": "_pri"}.get(anchors, f"_{anchors}")
                    b = best(rows, t, cap, wmax, anchors, key="fill")
                    picks[f"{key}{atag}{wtag}"] = summarise(b, t) if b else None
                    b = best(rows, t, cap, wmax, anchors, key="energy")
                    picks[f"{key}{atag}{wtag}_maxenergy"] = summarise(b, t) if b else None
                    b = best(rows, t, cap, wmax, anchors, key="energy", hand_cap=HAND_TODAY_N)
                    picks[f"{key}{atag}{wtag}_hand"] = summarise(b, t) if b else None
    # frontier of fill and energy against the strain cap
    frontier = {}
    for t in (5.0, 6.0):
        for wtag, wmax in (("", WMAX), ("_w25", STACK_WIDTH_MM)):
            fr = []
            for c in np.round(np.arange(0.6, 2.01, 0.1), 2).tolist():
                bf, be = best(rows, t, c, wmax), best(rows, t, c, wmax, key="energy")
                fr.append(dict(cap=c, fill=bf["fill"] if bf else None,
                               energy_J=derive(be, t)["stored517"] if be else None))
            frontier[f"t{t:.0f}{wtag}"] = fr
    capped = {}
    for t in (5.0, 6.0):
        for cap in CAPS:
            for wtag, wmax in (("", WMAX), ("_w25", STACK_WIDTH_MM)):
                for aset in ("any", "own"):
                    capped[f"t{t:.0f}_cap{cap}_{aset}{wtag}"] = best_width_capped(rows, t, cap, wmax, aset)
    # energy-capacity utilisation over all solved, non-slack geometries within the rotation limit
    ok = [r for r in rows if r["status"] == "ok" and r["track_ok"]]
    etas = [derive(r, 5.0)["eta"] for r in ok]
    eta_max = max(etas)
    r_eta = max(ok, key=lambda r: derive(r, 5.0)["eta"])
    corr_eta_fill = float(np.corrcoef(etas, [r["fill"] for r in ok])[0, 1])
    sus = [r for r in rows if r["status"] == "suspect" and r.get("fill") is not None]
    solved = [r for r in rows if r["post_axle_src"] == "solved" and r.get("axle_fx") is not None]
    env_dev = max([max(dist_to_path((r["axle_bx"], r["axle_by"])), dist_to_path((r["axle_fx"], r["axle_fy"])))
                   for r in solved], default=None)
    est = [r for r in rows if r["post_axle_src"] == "envelope" and r["status"] in ("ok", "cam_rotation")]
    # material bound: dU <= eta * E*I*(2 eps/t)^2 * L, for 4 limbs of the widest stock
    bound = {}
    for t in (5.0, 6.0):
        for cap in CAPS:
            for wtag, wmax in (("", WMAX), ("_w25", STACK_WIDTH_MM)):
                ei = 2.0 * REF_E * 1000.0 * I_single(wmax, t)
                kap = 2.0 * cap / 100.0 / t
                bound[f"t{t:.0f}_cap{cap}{wtag}"] = dict(
                    full_curvature_J=ei * kap**2 * L_FREE / 1000.0,
                    at_eta_max_J=eta_max * ei * kap**2 * L_FREE / 1000.0,
                    eta_needed_for_41J=TARGET_STORED_J * 1000.0 / (ei * kap**2 * L_FREE))
    summary = dict(
        provenance="simulated; E assumed 35 GPa (30-40); section scaled_25mm assumed; cam rotation limit 120 deg assumed",
        n_cases=len(rows), status_counts=counts, reject_counts_t5_cap1p0_w30=rejects,
        keep_out_mm=KEEP_OUT, catch_seat_x_B=CATCH_SEAT_X, stack_width_mm=STACK_WIDTH_MM,
        own_side_y_min=OWN_SIDE_Y_MIN, primary_r6_end_deg=PRI_R6_MESH_END_DEG,
        track_counts={k: sum(1 for r in rows if r["track"] == k) for k in ("twin", "mesh")},
        n_twin_rows_past_groove=sum(1 for r in rows if r["track"] == "twin" and r["status"] in ("ok", "cam_rotation")
                                    and not r["track_ok"]),
        picks=picks, limiting=lims, frontier=frontier, width_capped=capped,
        eta_max=eta_max, eta_max_at=dict(post_B=[r_eta["post_x"], r_eta["post_y"]], dLp_mm=r_eta["dLp_mm"],
                                         dLs_rel_mm=r_eta["dLs_rel_mm"], note="sampled maximum, not a proof"),
        corr_eta_fill_status_ok=corr_eta_fill, n_status_ok=len(ok),
        suspect=dict(n=len(sus), fill_max=max((r["fill"] for r in sus), default=None),
                     n_fill_over_0_30=sum(1 for r in sus if r["fill"] > 0.30)),
        axle_envelope_check=dict(
            segment_B=AXLE_ENVELOPE, n_rows_with_solved_axle=len(solved), max_axle_distance_from_segment_mm=env_dev,
            n_rows_estimated=len(est),
            min_estimated_post_axle_mm=min((r["post_axle_min_mm"] for r in est), default=None),
            note="estimated rows are clear of the cam if min_estimated - max_distance >= keep_out"),
        eta_today=derive(min(ok, key=lambda r: abs(r["post_x"] - POST0[0]) + abs(r["post_y"] - POST0[1])
                                               + abs(r["dLp_mm"] - 20) + abs(r["Ls_mm"] - 165.02)), 5.0)["eta"],
        energy_bound=bound,
        valid_t5_cap1p0_w30=_valid_stats(rows),
        fill_needed_41J=TARGET_STORED_J * 1000.0 / (PEAK_NOMINAL_N * 145.6),
    )
    details = json.loads(a.details.read_text()) if a.details and a.details.exists() else None
    if details:
        summary["details_errors"] = {k: v.get("error") for k, v in details.items() if "metrics" not in v}
        summary["details"] = {k: {kk: v[kk] for kk in ("inputs", "status", "hand_max_N", "hand_max_at_draw_mm",
                                                       "post_axle")}
                              | {"metrics": {m: v["metrics"][m] for m in (
                                  "peak_hook_N", "stored_energy_J", "fill_factor", "stroke_mm", "peak_strain_pct",
                                  "cam_rotation_deg", "brace_Tp_N", "brace_Ts_N", "full_Tp_N", "full_Ts_N",
                                  "work_energy_diff_J", "monotonic", "brace_x_B")}}
                              for k, v in details.items() if "metrics" in v}
    if details:
        summary["flat_radius"] = flat_radius_table(details)
    (a.out / "map_summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
    write_tables(summary, a.out)
    plot_all(rows, a.out, picks, details)
    print(json.dumps(dict(counts=counts, picks={k: (v and (round(v["fill"], 4), round(v["stored_J"]["E35"], 2),
                                                           round(v["strain_with_membrane_bound_pct"], 3),
                                                           v["post_B"], v["dLp_mm"], v["dLs_rel_mm"],
                                                           v["width_mm_scaled25"])) for k, v in picks.items()},
                          rejects=rejects, limiting={k: lims[k] for k in ("t5_cap1.0", "t5_cap1.0_w25")},
                          eta_max=eta_max, corr=corr_eta_fill, suspect=summary["suspect"],
                          axle=summary["axle_envelope_check"]), indent=1, default=float))


if __name__ == "__main__":
    main()
