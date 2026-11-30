"""Before / after: today's NutV2 / Sear / Trigger (preset frozen_cad_nut_z16, CAD outlines) against trigger v3, at
the same point of the cycle: latched, then the trigger pull synced on the fraction of each design's own creep, then
the release. Both from runs saved by scratch/rv/fine_runs.py (same schema as the Gate 3 runs).

    python docs/trigger_v2/viz/before_after.py audit_out/review_runs/fine/z16_nominal_mu0.15.json.gz audit_out/review_runs/fine/v3_nominal_mu0.15.json.gz audit_out/viz/before_after
"""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scene as S  # noqa: E402
import style as St  # noqa: E402
from load import load_run, place  # noqa: E402

FPS = 30


def corner_dists(r, i):
    from px2_twin.sims.latch_contact.sim import contact_corner_distances
    f = {k: (None if (isinstance(v, np.ndarray) and v.ndim == 1 and np.isnan(v).all()) else (v.tolist() if isinstance(v, np.ndarray) else v))
         for k, v in ((k, r.frames[k][i]) for k in ("contact_ns_B", "contact_st_B"))}
    fr = SimpleNamespace(nut_deg=float(r.frames["nut_deg"][i]), sear_deg=float(r.frames["sear_deg"][i]),
                         trigger_deg=float(r.frames["trigger_deg"][i]), **f)
    geom = {"nut_pivot_B": r.pivots["nut"], "nut_poly": r.rel("nut").tolist(), "sear_pivot_B": r.pivots["sear"],
            "sear_poly": r.rel("sear").tolist(), "trigger_pivot_B": r.pivots["trigger"], "trigger_poly": r.rel("trigger").tolist(),
            "sear_vs_nut": [(q - r.pivots["sear"]).tolist() for q in r.rest_sear_vs_nut] or None}
    d = contact_corner_distances(fr, geom)
    return {k: min(v.values()) for k, v in d.items()}


def frame_at(r, ph, u):
    f = r.frames
    if ph == "hold":
        return r.latched_index()
    if ph == "pull":
        tp = np.flatnonzero(f["phase"] == "trigger_pull")
        return int(tp[min(len(tp) - 1, int(round(u * (len(tp) - 1))))])
    fi = np.flatnonzero(f["phase"] == "fire")
    return int(fi[min(len(fi) - 1, int(round(u * (len(fi) - 1))))])


def draw_panel(ax, r, i, view, layers=None):
    ax.clear(); ax.set_xlim(*view[0]); ax.set_ylim(*view[1]); ax.set_aspect("equal"); ax.axis("off")
    ang = {p: float(r.frames[f"{p}_deg"][i]) for p in ("nut", "sear", "trigger")}
    if layers is None:      # today's parts: CAD outlines, one material
        for p in ("nut", "sear", "trigger"):
            St.fill_rings(ax, [place(r, p, ang[p])], St.ACCENT[p], St.ACCENT[p], lw=1.0, alpha=0.5, z=4)
    else:
        for k, rings in S.place_layers(layers, r.pivots, ang).items():
            part = S.PART_OF[k]
            if k in S.STEEL_KEYS:
                St.fill_rings(ax, rings, St.ACCENT["steel"], "#ffffff", lw=0.5, z=6)
            elif k == "sear_cheek":
                St.fill_rings(ax, rings, St.ACCENT[part], St.ACCENT[part], lw=0.8, alpha=0.2, z=3)
            else:
                St.fill_rings(ax, rings, St.ACCENT[part], St.ACCENT[part], lw=1.0, alpha=0.55, z=4)
    for p in ("nut", "sear", "trigger"):
        ax.add_patch(St.plt.Circle(r.pivots[p], 1.5, fc=St.BG, ec=St.FG, lw=0.7, zorder=7))
    ax.add_patch(St.plt.Circle(r.frames["string_B"][i], S.string_r(), fc=St.ACCENT["string"], ec="none", zorder=8))
    for key in ("ns", "st"):
        c = r.frames[f"contact_{key}_B"][i]
        if not np.isnan(c[0]):
            ax.add_patch(St.plt.Circle(c, 0.9, fc="none", ec="#ffd166", lw=1.4, zorder=12))


def stats(r):
    s = r.summary
    i = r.latched_index()
    cd = corner_dists(r, i) if i is not None else {}
    return (f"break {s['break_deg']:.2f}°   pull {s['pull_N']:.1f} N   hold {s['neutral_deg']:+.1f}°\n"
            f"contact→edge  nut–sear {cd.get('ns', float('nan')):.2f} mm   sear–trigger {cd.get('st', float('nan')):.2f} mm\n"
            f"closer vs nut  {s['max_interf_mm']:.2f} mm interference" if s['max_interf_mm'] > 1e-6 else
            f"break {s['break_deg']:.2f}°   pull {s['pull_N']:.1f} N   hold {s['neutral_deg']:+.1f}°\n"
            f"contact→edge  nut–sear {cd.get('ns', float('nan')):.2f} mm   sear–trigger {cd.get('st', float('nan')):.2f} mm\n"
            f"closer vs nut  no interference")


def render(old_path, new_path, out_dir):
    old, new = load_run(old_path), load_run(new_path)
    lay = S.v3_layers()
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    made = []
    for (w, h) in ((1080, 1350), (1080, 1080)):
        fig = St.figure(w, h)
        top, bot = 0.125, 0.03
        ph_h = (1 - top - bot) / 2
        if h > w:
            axes = [fig.add_axes([0, bot + ph_h, 1, ph_h - 0.01]), fig.add_axes([0, bot, 1, ph_h - 0.01])]
            span_x = 66.0
            spans = [(span_x, span_x * h * (ph_h - 0.01) / w)] * 2
        else:
            axes = [fig.add_axes([0.0, bot + 0.07, 0.5, 1 - top - bot - 0.07]), fig.add_axes([0.5, bot + 0.07, 0.5, 1 - top - bot - 0.07])]
            span_x = 50.0
            spans = [(span_x, span_x * h * (1 - top - bot - 0.07) / (0.5 * w))] * 2
        cx, cz = (-204.0, 11.5) if h > w else (-200.5, 12.5)
        views = [((cx - sx / 2, cx + sx / 2), (cz - sz / 2, cz + sz / 2)) for sx, sz in spans]
        fig.text(0.05, 0.968, "Same cycle point, before and after", fontsize=23, weight="bold", va="top")
        fig.text(0.05, 0.968 - 0.036 * 1350 / h, "today's NutV2 / Sear / Trigger vs trigger v3 · μ 0.15 · ○ = contact points",
                 fontsize=13, color=St.DIM, va="top")
        lab = []
        for k, (ax, nm, r) in enumerate(zip(axes, ("today", "v3"), (old, new))):
            pos = ax.get_position()
            lab.append(fig.text(pos.x0 + 0.04, pos.y1 - 0.015, nm, fontsize=20, weight="bold",
                                color=St.ACCENT["old"] if nm == "today" else St.ACCENT["pass"], va="top"))
            fig.text(pos.x0 + 0.04, pos.y0 + 0.018, stats(r), fontsize=11.5 if h > w else 10, family="DejaVu Mono" if False else "DejaVu Sans Mono",
                     color=St.FG, va="bottom", linespacing=1.4, zorder=30,
                     bbox=dict(boxstyle="round,pad=0.45", fc=St.BG, ec="#2b3440", alpha=0.88))
        tcap = fig.text(0.95, 0.968 - 0.036 * 1350 / h, "", fontsize=13, color=St.FG, ha="right", va="top")
        wr = St.Mp4Writer(out / f"before_after_{w}x{h}.mp4", w, h, FPS)
        for ph, dur in (("hold", 1.2), ("pull", 3.5), ("fire", 1.3), ("rest", 0.8)):
            n = int(dur * FPS)
            for k in range(n):
                u = k / max(1, n - 1)
                for ax, r, view, ly in zip(axes, (old, new), views, (None, lay)):
                    i = frame_at(r, ph if ph != "rest" else "fire", 1.0 if ph == "rest" else u)
                    draw_panel(ax, r, i, view, ly)
                    St.scale_bar(ax, view[0][1] - 8.0, view[1][1] - 5.0, 5)
                tcap.set_text({"hold": "latched", "pull": f"pull: {u * 100:3.0f} % of each design's creep",
                               "fire": "release", "rest": "released"}[ph])
                wr.write(St.rgb_frame(fig))
                if ph == "hold" and k == 0:
                    fig.savefig(out / f"before_after_latched_{w}x{h}.png", dpi=100)
        wr.close()
        made += [out / f"before_after_{w}x{h}.mp4", out / f"before_after_latched_{w}x{h}.png"]
        St.plt.close(fig)
    return made


if __name__ == "__main__":
    for p in render(*sys.argv[1:4]):
        print(p, Path(p).stat().st_size // 1024, "kB")
