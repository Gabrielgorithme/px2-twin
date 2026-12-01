"""STR-02 map analysis: feasibility, frontier, limiting constraint, plots.

Reads the sweep CSVs written by sweep.py (audit_out/str02/*.csv), writes
docs/strings/map_sweep.csv (all cases, committed), docs/strings/map_summary.json and docs/strings/map_*.png.

Feasibility of a geometry for thickness t (all simulated, E assumed):
- status ok: brace Tp > 0 and Ts > 0 (not slack), cam rotation <= 120 deg (assumed), solved, energy conserved;
- width needed for 517 N at the nut at E 35 (scaled_25mm section) <= 30 mm (stock);
- peak strain <= cap, where strain = bending (t/2 * kappa) + an upper bound of the membrane term
  (full axle load as axial force on 2 limbs). The larger of the two definitions is used (audit STR-01.1 O1).
At 517 N the stored energy is 517 * fill * stroke, so at fixed peak, energy and fill rank the same.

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
    FIELDS, PEAK_NOMINAL_N, POST0, REF_E, REF_T, REF_W, TARGET_STORED_J, I_single, membrane_strain_pct,
    read_rows, width_for_peak,
)

WMAX = 30.0
CAPS = (0.77, 1.0, 1.2)  # 0.77: STR-05 draft (unaudited), 1.0: North Star default, 1.2: what-if
L_FREE = 182.0
STATUS_ORDER = ["ok", "slack", "cam_rotation", "nosolve", "no_tangent", "suspect"]
C = dict(blue="#257de0", orange="#f47230", aqua="#00b894", yellow="#f2a600", magenta="#ee7fac",
         green="#008a17", violet="#6a4ce2", red="#ec4647", grey="#9c9c9c", text="#191919", text2="#666666")


def load(src: Path) -> list[dict]:
    """All sweep rows, one per geometry. hand.csv re-solves rows to add the hand force; it is merged in."""
    rows, seen = [], {}
    hand = {}
    for f in sorted(src.glob("*.csv")):
        for r in read_rows(f):
            key = (r["dLp_mm"], r["dLs_rel_mm"], r["post_x"], r["post_y"])
            if f.stem == "hand":
                hand[key] = r
                continue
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
    return rows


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


def feasible(r: dict, t: float, cap: float, wmax: float = WMAX, hand_cap: float | None = None) -> bool:
    if r["status"] != "ok":
        return False
    d = derive(r, t)
    if hand_cap is not None and (d["hand517"] is None or d["hand517"] > hand_cap):
        return False
    return d["eps"] <= cap and d["width"] <= wmax


ANCHOR_SETS = {
    # all anchors searched (most need a CAD check: see map.md)
    "any": lambda r: True,
    # outside the body band |y| < 15 (sliders reach y 14.5) where the cable would cross the carriage path
    "y15": lambda r: r["post_y"] >= 15.0,
    # strings only: the CAD CableKnob post
    "cadpost": lambda r: abs(r["post_x"] - POST0[0]) < 1e-6 and abs(r["post_y"] - POST0[1]) < 1e-6,
}


def best(rows, t, cap, wmax=WMAX, anchors="any", key="fill", hand_cap=None):
    c = [r for r in rows if feasible(r, t, cap, wmax, hand_cap) and ANCHOR_SETS[anchors](r)]
    if key == "energy":
        return max(c, key=lambda r: r["fill"] * r["stroke_mm"]) if c else None
    return max(c, key=lambda r: r["fill"]) if c else None


def limiting(rows, r_best, t, cap) -> dict:
    """Which constraint stops the fill rising: best fill when each constraint is dropped in turn."""
    ok = [r for r in rows if r["status"] == "ok"]
    out = {}
    out["without_strain_cap"] = max((r["fill"] for r in ok if derive(r, t)["width"] <= WMAX), default=None)
    out["without_width_cap"] = max((r["fill"] for r in ok if derive(r, t)["eps"] <= cap), default=None)
    rot = [r for r in rows if r["status"] == "cam_rotation" and derive(r, t)["eps"] <= cap
           and derive(r, t)["width"] <= WMAX]
    out["cam_rotation_limited_fill_max"] = max((r["fill"] for r in rot), default=None)
    return out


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

    ok = [r for r in rows if r["status"] == "ok"]
    # 1. fill vs strain, every solved geometry, t = 5
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    cols = {"ok": C["blue"], "slack": C["grey"], "cam_rotation": C["orange"], "suspect": C["red"]}
    lab = {"ok": "valid", "slack": "slack at brace (invalid)", "cam_rotation": "cam rotation > 120° (invalid)",
           "suspect": "energy not conserved (discarded)"}
    for st in ("slack", "cam_rotation", "suspect", "ok"):
        rr = [r for r in rows if r["status"] == st and r.get("fill") is not None]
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
    b = picks.get("t5_cap1.0")
    if b:
        ax.scatter([b["strain_with_membrane_bound_pct"]], [b["fill"]], s=60, marker="*", color=C["green"], zorder=5,
                   label=f"max fill at 1.0 %: {b['fill']:.3f} ({b['stored_J']['E35']:.1f} J)")
    be = picks.get("t5_cap1.0_maxenergy")
    if be:
        ax.scatter([be["strain_with_membrane_bound_pct"]], [be["fill"]], s=60, marker="P", color=C["violet"], zorder=5,
                   label=f"max energy at 1.0 %: {be['stored_J']['E35']:.1f} J, fill {be['fill']:.3f}")
    ax.scatter([1.0096], [0.2625], s=40, marker="D", color=C["text"], zorder=5, label="today's build 0.2625")
    ax.set_xlim(0.4, 2.2)
    ax.set_ylim(0.1, 0.58)
    ax.set_xlabel("peak limb strain at full draw, t = 5 mm (bending + membrane bound), %", fontsize=8)
    ax.set_ylabel("fill factor = mean / peak hook force", fontsize=8)
    ax.set_title("Every solved geometry: fill factor against strain (simulated, E-free)", fontsize=9, loc="left")
    ax.legend(fontsize=7, loc="lower right", frameon=False)
    _ax_style(ax)
    fig.tight_layout()
    fig.savefig(out / "map_fill_vs_strain.png", dpi=130)
    plt.close(fig)

    # 2. best feasible fill per anchor position (t = 5, cap 1.0)
    xs = sorted({r["post_x"] for r in rows})
    ys = sorted({r["post_y"] for r in rows})
    grid = np.full((len(ys), len(xs)), np.nan)
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            c = [r["fill"] for r in rows if r["post_x"] == x and r["post_y"] == y and feasible(r, 5.0, 1.0)]
            if c:
                grid[i, j] = max(c)
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    im = ax.imshow(grid, origin="lower", cmap="Blues", vmin=0.2, vmax=0.4, aspect="auto")
    ax.set_xticks(range(len(xs)), [f"{x:.0f}" for x in xs])
    ax.set_yticks(range(len(ys)), [f"{y:.1f}" for y in ys])
    for i in range(len(ys)):
        for j in range(len(xs)):
            v = grid[i, j]
            searched = any(r["post_x"] == xs[j] and r["post_y"] == ys[i] for r in rows)
            ax.text(j, i, ("none" if searched else "·") if np.isnan(v) else f"{v:.3f}", ha="center", va="center",
                    fontsize=7,
                    color="white" if (not np.isnan(v) and v > 0.33) else C["text"])
    ax.set_xlabel("cable anchor x in B, mm (CAD post -188.2)", fontsize=8)
    ax.set_ylabel("cable anchor y in B, mm (CAD post 27.7)", fontsize=8)
    ax.set_title("Best valid fill per anchor, t 5, strain ≤ 1.0 %, width ≤ 30 mm  (none: searched, nothing valid; ·: not searched)",
                 fontsize=9, loc="left")
    fig.colorbar(im, ax=ax, shrink=0.8).ax.tick_params(labelsize=7)
    fig.tight_layout()
    fig.savefig(out / "map_anchor_best_fill.png", dpi=130)
    plt.close(fig)

    # 3. string-length planes at the CAD anchor and at the max-energy anchor
    posts = [("CAD anchor", (POST0[0], POST0[1]))]
    be = picks.get("t5_cap1.0_maxenergy")
    if be and be["anchor_moved"]:
        posts.append(("max-energy anchor", tuple(be["post_B"])))
    fig, axs = plt.subplots(1, len(posts), figsize=(5.6 * len(posts), 5.4), squeeze=False)
    mk = {"slack": "x", "cam_rotation": "^", "nosolve": "s", "no_tangent": "s", "suspect": "D"}
    for ax, (name, p) in zip(axs[0], posts):
        rr = [r for r in rows if abs(r["post_x"] - p[0]) < 1e-6 and abs(r["post_y"] - p[1]) < 1e-6]
        grid_rr = [r for r in rr if not r["stage"].startswith("contour")]
        cont = sorted([r for r in rr if r["stage"].startswith("contour") and r["status"] == "ok"
                       and abs(derive(r, 5.0)["eps"] - 1.0) < 0.01], key=lambda r: r["dLs_rel_mm"])
        ok = [r for r in grid_rr if r["status"] == "ok"]
        fe = [r for r in ok if feasible(r, 5.0, 1.0)]
        nf = [r for r in ok if not feasible(r, 5.0, 1.0)]
        sc = ax.scatter([r["dLs_rel_mm"] for r in fe], [r["dLp_mm"] for r in fe], c=[r["fill"] for r in fe],
                        cmap="Blues", vmin=0.15, vmax=0.4, s=80, edgecolors=C["text"], lw=0.6,
                        label="valid, strain ≤ 1.0 % and width ≤ 30 mm (t 5)")
        ax.scatter([r["dLs_rel_mm"] for r in nf], [r["dLp_mm"] for r in nf], c=[r["fill"] for r in nf],
                   cmap="Blues", vmin=0.15, vmax=0.4, s=80, edgecolors=C["red"], lw=1.4,
                   label="valid curve, but strain > 1.0 % or width > 30 mm")
        for r in ok:
            ax.annotate(f"{r['fill']:.2f} / {derive(r, 5.0)['eps']:.2f}", (r["dLs_rel_mm"], r["dLp_mm"]),
                        fontsize=5.5, ha="center", va="top", xytext=(0, -6), textcoords="offset points",
                        color=C["text2"])
        for st in ("slack", "cam_rotation", "nosolve", "no_tangent", "suspect"):
            q = [r for r in grid_rr if r["status"] == st]
            if q:
                ax.scatter([r["dLs_rel_mm"] for r in q], [r["dLp_mm"] for r in q], marker=mk[st], s=32,
                           color=C["orange"] if st == "cam_rotation" else C["grey"],
                           label={"slack": "slack at brace", "cam_rotation": "cam rotation > 120°",
                                  "nosolve": "not solved", "no_tangent": "no cable tangent",
                                  "suspect": "energy not conserved"}[st])
        if cont:
            ax.plot([r["dLs_rel_mm"] for r in cont], [r["dLp_mm"] for r in cont], color=C["text"], lw=1.2,
                    label="1.0 % strain line (t 5, root-found)")
        if be and name != "CAD anchor":
            ax.scatter([be["dLs_rel_mm"]], [be["dLp_mm"]], marker="*", s=160, color=C["green"], zorder=6,
                       label=f"max energy {be['stored_J']['E35']:.1f} J")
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
            if name.startswith("main pick") or "curve" not in d:
                continue
            key = json.dumps(d["inputs"], sort_keys=True)
            if key in seen:
                continue
            seen.add(key)
            shown.append((name, d))
        order = [C["text"], C["blue"], C["orange"], C["aqua"], C["violet"], C["magenta"], C["yellow"]]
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


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, default=Path("audit_out/str02"))
    ap.add_argument("--out", type=Path, default=Path("docs/strings"))
    ap.add_argument("--details", type=Path, default=None, help="json written by the detail stage")
    a = ap.parse_args(argv)
    rows = load(a.src)
    a.out.mkdir(parents=True, exist_ok=True)
    with open(a.out / "map_sweep.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS + ["stage"], extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in sorted(rows, key=lambda r: (r["post_x"], r["post_y"], r["dLp_mm"], r["dLs_rel_mm"])):
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})

    counts = {s: sum(1 for r in rows if r["status"] == s) for s in STATUS_ORDER}
    picks, lims = {}, {}
    for t in (5.0, 6.0):
        for cap in CAPS:
            b = best(rows, t, cap)
            key = f"t{t:.0f}_cap{cap}"
            picks[key] = summarise(b, t) if b else None
            lims[key] = limiting(rows, b, t, cap)
            for anchors in ("y15", "cadpost"):
                b = best(rows, t, cap, anchors=anchors)
                picks[f"{key}_{anchors}"] = summarise(b, t) if b else None
            b = best(rows, t, cap, key="energy")
            picks[f"{key}_maxenergy"] = summarise(b, t) if b else None
            for anchors in ("any", "y15", "cadpost"):
                b = best(rows, t, cap, anchors=anchors, hand_cap=HAND_TODAY_N)
                picks[f"{key}_{anchors}_hand"] = summarise(b, t) if b else None
    # frontier of fill against strain cap, t 5 and t 6
    frontier = {}
    for t in (5.0, 6.0):
        frontier[f"t{t:.0f}"] = [
            dict(cap=c, fill=(best(rows, t, c) or {}).get("fill"))
            for c in np.round(np.arange(0.6, 2.01, 0.1), 2).tolist()]
    # energy-capacity utilisation over all valid geometries
    ok = [r for r in rows if r["status"] == "ok"]
    etas = [derive(r, 5.0)["eta"] for r in ok]
    eta_max = max(etas)
    # material bound: dU <= eta * E*I*(2 eps/t)^2 * L, for 4 limbs of the widest stock
    bound = {}
    for t in (5.0, 6.0):
        for cap in CAPS:
            ei = 2.0 * REF_E * 1000.0 * I_single(WMAX, t)
            kap = 2.0 * cap / 100.0 / t
            bound[f"t{t:.0f}_cap{cap}"] = dict(
                full_curvature_J=ei * kap**2 * L_FREE / 1000.0,
                at_eta_max_J=eta_max * ei * kap**2 * L_FREE / 1000.0,
                eta_needed_for_41J=TARGET_STORED_J * 1000.0 / (ei * kap**2 * L_FREE))
    summary = dict(
        provenance="simulated; E assumed 35 GPa (30-40); section scaled_25mm assumed; cam rotation limit 120 deg assumed",
        n_cases=len(rows), status_counts=counts, picks=picks, limiting=lims, frontier=frontier,
        eta_max=eta_max, eta_today=derive(min(ok, key=lambda r: abs(r["post_x"] - POST0[0]) + abs(r["post_y"] - POST0[1])
                                               + abs(r["dLp_mm"] - 20) + abs(r["dLs_rel_mm"])), 5.0)["eta"],
        energy_bound=bound,
        fill_needed_41J=TARGET_STORED_J * 1000.0 / (PEAK_NOMINAL_N * 145.6),
    )
    details = json.loads(a.details.read_text()) if a.details and a.details.exists() else None
    if details:
        summary["details"] = {k: {kk: v[kk] for kk in ("inputs", "status", "hand_max_N", "hand_max_at_draw_mm")}
                              | {"metrics": {m: v["metrics"][m] for m in (
                                  "peak_hook_N", "stored_energy_J", "fill_factor", "stroke_mm", "peak_strain_pct",
                                  "cam_rotation_deg", "brace_Tp_N", "brace_Ts_N", "full_Tp_N", "full_Ts_N",
                                  "work_energy_diff_J", "monotonic")}} for k, v in details.items()}
    (a.out / "map_summary.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
    plot_all(rows, a.out, picks, details)
    print(json.dumps(dict(counts=counts, picks={k: (v and (round(v["fill"], 4), round(v["stored_J"]["E35"], 2),
                                                           round(v["strain_with_membrane_bound_pct"], 3),
                                                           v["post_B"], v["dLp_mm"], v["dLs_rel_mm"],
                                                           v["width_mm_scaled25"])) for k, v in picks.items()},
                          limiting=lims, eta_max=eta_max, eta_today=summary["eta_today"]), indent=1, default=float))


if __name__ == "__main__":
    main()
