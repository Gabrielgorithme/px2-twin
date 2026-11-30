"""Hero loop: the nominal v3 latch through one whole cycle, side view, Frame B to scale.

Cocking (carriage arrives, closer shuts the nut, sear drops behind the catch) -> latch (string handed to the nut)
-> slow trigger pull -> release -> back to the start pose for a seamless loop.
Frames come from one saved run (default: the fine-step nominal at mu 0.15). Between the last fire frame and the first
approach frame the part angles and the rear-pin x are tweened linearly to close the loop; that is the only motion
not taken from a sim frame.

    python docs/trigger_v2/viz/hero.py audit_out/review_runs/fine/v3_fine_mu0.15.json.gz audit_out/viz/hero
      -> hero_1080x1350.mp4, hero_1080x1080.mp4, hero.gif
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scene as S  # noqa: E402
import style as St  # noqa: E402
from load import load_run  # noqa: E402

FPS = 30
N_SCALE = 1.0 / 50.0             # force arrows: 1 mm per 50 N
CAPTIONS = {"approach": "Cocking: carriage arrives, closer shuts the nut, sear drops in behind the catch",
            "rear_stop": "Rear stop: nut closed past its latch angle",
            "pull_away": "Latch: string handed to the nut, sear holds it",
            "hold": "Latched",
            "trigger_pull": "Slow trigger pull: tail dowel creeps along the blade",
            "fire": "Release: sear lets go, nut swings open",
            "loop": "Reset"}


def timeline(r):
    """List of (kind, payload): ('f', frame index) or ('tween', (i_from, i_to, w)) or ('hold', i)."""
    ph = r.frames["phase"]
    seq = []
    ap = np.flatnonzero(ph == "approach")
    seq += [("f", int(i)) for i in ap[np.linspace(0, len(ap) - 1, int(3.4 * FPS)).round().astype(int)]]
    rs = int(np.flatnonzero(ph == "rear_stop")[0])
    seq += [("f", rs)] * int(0.35 * FPS)
    pa = np.flatnonzero(ph == "pull_away")
    seq += [("f", int(i)) for i in pa[np.linspace(0, len(pa) - 1, int(2.0 * FPS)).round().astype(int)]]
    tp = np.flatnonzero(ph == "trigger_pull")
    seq += [("tween", (int(pa[-1]), int(tp[0]), w, "hold")) for w in np.linspace(0, 1, int(0.8 * FPS))]
    seq += [("f", int(i)) for i in tp[np.linspace(0, len(tp) - 1, int(3.0 * FPS)).round().astype(int)]]
    fi = np.flatnonzero(ph == "fire")
    seq += [("f", int(i)) for i in fi[np.linspace(0, len(fi) - 1, int(1.3 * FPS)).round().astype(int)]]
    seq += [("f", int(fi[-1]))] * int(0.4 * FPS)
    seq += [("tween", (int(fi[-1]), int(ap[0]), w, "loop")) for w in np.linspace(0, 1, int(0.9 * FPS) + 1)[:-1]]
    return seq


def state(r, item):
    f = r.frames
    if item[0] == "f":
        i = item[1]
        return {"ang": {"nut": f["nut_deg"][i], "sear": f["sear_deg"][i], "trigger": f["trigger_deg"][i]},
                "rp": f["rear_pin_B"][i], "string": f["string_B"][i], "phase": f["phase"][i], "i": i}
    a, b, w, kind = item[1]
    w = 0.5 - 0.5 * np.cos(np.pi * w)
    ang = {k: (1 - w) * f[f"{k}_deg"][a] + w * f[f"{k}_deg"][b] for k in ("nut", "sear", "trigger")}
    if kind == "hold":       # latched hold: parts don't move; carriage goes from end of pull-away to its parked x
        return {"ang": {k: f[f"{k}_deg"][a] for k in ("nut", "sear", "trigger")}, "rp": (1 - w) * f["rear_pin_B"][a] + w * f["rear_pin_B"][b],
                "string": f["string_B"][a], "phase": "hold", "i": a}
    return {"ang": ang, "rp": (1 - w) * f["rear_pin_B"][a] + w * f["rear_pin_B"][b],
            "string": (1 - w) * f["string_B"][a] + w * f["string_B"][b], "phase": "loop", "i": None}


def draw(ax, r, lay, stt, view, show_forces=True):
    f = r.frames
    ax.clear()
    ax.set_xlim(*view[0]); ax.set_ylim(*view[1]); ax.set_aspect("equal"); ax.axis("off")
    st = S.statics()
    from matplotlib.collections import LineCollection
    for nm, rings in st.items():
        ax.add_collection(LineCollection([[a, b] for a, b in S.real_edges(rings)], colors="#46525f", linewidths=0.8, zorder=0))
    for m in S.midarm(float(stt["rp"][0])):
        St.fill_rings(ax, m["rings"], St.ACCENT["midarm"], "#5f8fbf", lw=0.6, alpha=0.18, z=1)
    car = S.carriage(stt["rp"])
    St.fill_rings(ax, [car["slider"]], St.ACCENT["carriage"], "#8593a6", lw=0.6, alpha=0.35, z=1)
    St.fill_rings(ax, [car["closer_bushing"], car["rear_bushing"]], "#3b4555", "#aab6c6", lw=0.8, alpha=0.9, z=3)
    placed = S.place_layers(lay, r.pivots, stt["ang"])
    for k, rings in placed.items():
        part = S.PART_OF[k]
        if k in S.STEEL_KEYS:
            St.fill_rings(ax, rings, St.ACCENT["steel"], "#f6f8fb", lw=0.5, z=6)
        elif k == "sear_cheek":
            St.fill_rings(ax, rings, St.ACCENT[part], St.ACCENT[part], lw=0.8, alpha=0.22, z=4)
        else:
            St.fill_rings(ax, rings, St.ACCENT[part], St.ACCENT[part], lw=0.9, alpha=0.62 if part != "trigger" else 0.55, z=5)
    for part in ("nut", "sear", "trigger"):
        ax.add_patch(__import__("matplotlib").patches.Circle(r.pivots[part], 1.5, fc=St.BG, ec=St.FG, lw=0.7, zorder=7))
    ax.add_patch(__import__("matplotlib").patches.Circle(stt["string"], S.string_r(), fc=St.ACCENT["string"], ec="none", zorder=8))
    i = stt["i"]
    out = {}
    if show_forces and i is not None:
        for key, nk, part in (("ns", "N_ns_N", "nut"), ("st", "N_st_N", "sear")):
            c, n, N = f[f"contact_{key}_B"][i], f[f"fn_{key}_B"][i], f[nk][i]
            if np.isnan(c[0]) or not N:
                continue
            tip = c + n * N * N_SCALE
            ax.annotate("", xy=tip, xytext=c, arrowprops=dict(arrowstyle="-|>", color=St.FG, lw=1.4, mutation_scale=11), zorder=12)
            ax.plot(*c, "o", ms=4.2, mfc=St.FG, mec=St.BG, mew=0.8, zorder=13)
            out[key] = (c, tip, N)
    return out


LABELS = {"nut": ((-176.0, 31.0), "nut"), "sear": ((-207.0, 17.5), "sear"), "trigger": ((-236.5, -12.0), "trigger")}


def moving_labels(ax, stt, view):
    """Labels that ride on the carriage / midarm, drawn only while the part is in view."""
    rp = np.asarray(stt["rp"], float)
    cl = rp + np.array([7.5, 16.5])
    if view[0][0] < cl[0] < view[0][1] - 3:
        ax.text(*cl, "closer", fontsize=12, color="#aab6c6", ha="left", zorder=15)
    if rp[0] < -165:
        ax.text(-200.0, -40.0, "midarm", fontsize=13, color="#6fa3d6", ha="center", zorder=15)


def render(run_path, out_dir, sizes=((1080, 1350), (1080, 1080)), gif=True, limit=None):
    r = load_run(run_path)
    lay = S.v3_layers()
    seq = timeline(r)[:limit] if limit else timeline(r)
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    made = []
    for (w, h) in sizes:
        fig = St.figure(w, h)
        hdr = 0.115 if h > w else 0.10
        ftr = 0.085
        ax = fig.add_axes([0.0, ftr, 1.0, 1.0 - hdr - ftr])
        span_x = 86.0
        span_y = span_x * (h * (1 - hdr - ftr)) / w
        cx, cz = -198.0, -6.5 if h > w else -4.0
        view = ((cx - span_x / 2, cx + span_x / 2), (cz - span_y / 2, cz + span_y / 2))
        t1 = fig.text(0.045, 1 - 0.032, "PX2 crossbow · trigger & latch v3", fontsize=21, weight="bold", va="top")
        t2 = fig.text(0.045, 1 - 0.032 - 0.032 * (1350 / h), "", fontsize=14, color=St.DIM, va="top")
        cap = fig.text(0.045, 0.035, "", fontsize=13.5, va="center", family="DejaVu Sans Mono")
        fig.text(0.955, 1 - 0.036, "twin sim · Frame B side view, to scale", fontsize=11, color=St.DIM, va="top", ha="right")
        path = out_dir / f"hero_{w}x{h}.mp4"
        wr = St.Mp4Writer(path, w, h, FPS)
        for item in seq:
            stt = state(r, item)
            forces = draw(ax, r, lay, stt, view)
            ph = stt["phase"]
            t2.set_text(CAPTIONS.get(ph, ""))
            i = stt["i"]
            for k, ((x, z), s) in LABELS.items():
                ax.text(x, z, s, fontsize=13, color=St.ACCENT[k], ha="center", zorder=15)
            moving_labels(ax, stt, view)
            for key, (c, tip, N) in forces.items():
                off = np.array([0.8, 0.6]) if key == "ns" else np.array([0.9, -2.6])
                ax.text(*(tip + off), f"{N:.0f} N", fontsize=12, color=St.FG, zorder=15, weight="bold")
            mu = r.mu
            if i is not None:
                pull = r.frames["F_trigger_N"][i]
                ns = r.frames["N_ns_N"][i]; stv = r.frames["N_st_N"][i]
                cap.set_text(f"μ {mu:.2f}  nut–sear {ns:4.0f} N  sear–trigger {stv:4.0f} N  pull {pull:4.1f} N  trigger {stt['ang']['trigger']:5.2f}°")
            St.scale_bar(ax, view[0][0] + 4, view[1][0] + 3.5, 10)
            ax.text(view[0][1] - 3, view[1][0] + 3.5, "steel  ", fontsize=11, color=St.ACCENT["steel"], ha="right", va="bottom", zorder=20)
            ax.text(view[0][1] - 3, view[1][0] + 6.2, "7075-T6", fontsize=11, color=St.DIM, ha="right", va="bottom", zorder=20)
            wr.write(St.rgb_frame(fig))
        wr.close()
        made.append(path)
        St.plt.close(fig)
    if gif:
        St.mp4_to_gif(made[0], out_dir / "hero.gif", width=432, fps=15, colors=80)
        made.append(out_dir / "hero.gif")
    return made


if __name__ == "__main__":
    for p in render(sys.argv[1], sys.argv[2]):
        print(p, Path(p).stat().st_size // 1024, "kB")
