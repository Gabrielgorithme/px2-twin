"""'300 as-built crossbows': every Monte Carlo instance at one friction value drawn as a faint ghost (its own as-built
outlines on its own pivots, from its run file), from the latched pose through the trigger pull and the release, with
the nominal design crisp on top. All instances share one trigger angle: each holds until its own break angle is
reached, then plays its own fire frames, so the tolerance spread shows as the fan of release points. An inset
magnifies the sear-trigger contact x8.

    python docs/trigger_v2/viz/ghosts.py audit_out/review_runs/mc777 0.15 audit_out/review_runs/fine/v3_nominal_mu0.15.json.gz audit_out/viz/ghosts
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from matplotlib.collections import LineCollection

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scene as S  # noqa: E402
import style as St  # noqa: E402
from load import load_run, place  # noqa: E402

FPS = 30
PHASES = (("hold", 1.0), ("pull", 4.5), ("rest", 1.2))
A_MAX = 5.0          # deg of trigger shown
FIRE_DEG = 0.03      # trigger degrees per fire frame after the break (pacing of the release on screen)


def clock(r, u_phase, u):
    """Frame index of run r at a shared trigger angle a = u * A_MAX (phase 'pull')."""
    ph = r.frames["phase"]
    fi = np.flatnonzero(ph == "fire")
    if u_phase == "hold":
        return r.latched_index()
    if u_phase == "rest":
        return int(fi[-1])
    a = u * A_MAX
    tp = np.flatnonzero(ph == "trigger_pull")
    brk = r.summary["break_deg"]
    if brk is None or a < brk:
        ok = [i for i in tp if r.frames["trigger_deg"][i] <= a + 1e-9]
        return int(ok[-1] if ok else tp[0])
    k = int((a - brk) / FIRE_DEG)
    return int(fi[min(len(fi) - 1, k)])


def segs(poly):
    p = np.vstack([poly, poly[:1]])
    return p


def render(runs_dir, mu, nominal, out_dir, sizes=((1080, 1350), (1080, 1080))):
    files = sorted(Path(runs_dir).glob(f"*_mu{float(mu):.2f}.json.gz"))
    runs = [load_run(f) for f in files]
    cap = sum(r.summary["captured"] for r in runs); rel = sum(bool(r.summary["released"]) for r in runs)
    nom = load_run(nominal)
    lay = S.v3_layers()
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    made = []
    for (w, h) in sizes:
        fig = St.figure(w, h)
        hdr, ftr = (0.13, 0.07) if h > w else (0.12, 0.07)
        ax = fig.add_axes([0, ftr, 1, 1 - hdr - ftr])
        span_x = 52.0; span_y = span_x * h * (1 - hdr - ftr) / w
        cx, cz = -199.0, 6.0
        view = ((cx - span_x / 2, cx + span_x / 2), (cz - span_y / 2, cz + span_y / 2))
        fig.text(0.05, 0.968, f"{len(runs)} as-built crossbows, one trigger", fontsize=23, weight="bold", va="top")
        fig.text(0.05, 0.968 - 0.036 * 1350 / h, f"every Monte Carlo instance at μ {float(mu):g}, own tolerances, own pivots · nominal drawn solid",
                 fontsize=13, color=St.DIM, va="top")
        t_cap = fig.text(0.05, 0.035, "", fontsize=14, va="center")
        fig.text(0.95, 0.035, "twin sim · Frame B, to scale", fontsize=11, color=St.DIM, va="center", ha="right")
        ins = fig.add_axes([0.04, 1 - hdr - 0.01 - 0.36 * w / h, 0.36, 0.36 * w / h])
        zc = (-198.9, -0.1); zw = 5.0
        wr = St.Mp4Writer(out / f"ghosts_mu{float(mu):.2f}_{w}x{h}.mp4", w, h, FPS)
        for ph_name, dur in PHASES:
            n = int(dur * FPS)
            for k in range(n):
                u = k / max(1, n - 1)
                ax.clear(); ax.set_xlim(*view[0]); ax.set_ylim(*view[1]); ax.set_aspect("equal"); ax.axis("off")
                ins.clear(); ins.set_xlim(zc[0] - zw / 2, zc[0] + zw / 2); ins.set_ylim(zc[1] - zw / 2, zc[1] + zw / 2)
                ins.set_aspect("equal"); ins.set_xticks([]); ins.set_yticks([])
                for sp in ins.spines.values():
                    sp.set_color("#3a4553")
                for part in ("nut", "sear", "trigger"):
                    lines = []
                    for r in runs:
                        i = clock(r, ph_name, u)
                        lines.append(segs(place(r, part, r.frames[f"{part}_deg"][i])))
                    for a_ in (ax, ins):
                        a_.add_collection(LineCollection(lines, colors=St.ACCENT[part], linewidths=0.6, alpha=0.16, zorder=2))
                i = clock(nom, ph_name, u)
                ang = {p: nom.frames[f"{p}_deg"][i] for p in ("nut", "sear", "trigger")}
                for kk, rings in S.place_layers(lay, nom.pivots, ang).items():
                    part = S.PART_OF[kk]
                    for a_, lw in ((ax, 1.2), (ins, 1.6)):
                        if kk in S.STEEL_KEYS and a_ is ins:
                            St.line_rings(a_, rings, St.ACCENT["steel"], lw=1.4, z=6)
                        elif kk in S.STEEL_KEYS:
                            St.fill_rings(a_, rings, St.ACCENT["steel"], "#ffffff", lw=0.5, z=6, alpha=0.9)
                        else:
                            St.line_rings(a_, rings, St.ACCENT[part], lw=lw if kk != "sear_cheek" else 0.8, z=5,
                                          alpha=1.0 if kk != "sear_cheek" else 0.6)
                ax.add_patch(St.plt.Rectangle((zc[0] - zw / 2, zc[1] - zw / 2), zw, zw, fc="none", ec="#7d8796", lw=0.8, zorder=9))
                St.scale_bar(ins, zc[0] - zw / 2 + 0.3, zc[1] - zw / 2 + 0.3, 1.0, label="1 mm", fs=10)
                ins.text(zc[0] + zw / 2 - 0.2, zc[1] - zw / 2 + 0.3, "sear–trigger contact ×8", fontsize=10, color=St.DIM,
                         ha="right", va="bottom")
                ax.add_patch(St.plt.Circle(nom.frames["string_B"][i], S.string_r(), fc=St.ACCENT["string"], ec="none", zorder=8))
                St.scale_bar(ax, view[0][0] + 3, view[1][0] + 2.5, 5)
                ax.text(-176.5, 23.5, "nut", color=St.ACCENT["nut"], fontsize=14, zorder=10)
                ax.text(-206.0, 2.0, "sear", color=St.ACCENT["sear"], fontsize=14, zorder=10)
                ax.text(-222.5, -4.5, "trigger", color=St.ACCENT["trigger"], fontsize=14, zorder=10)
                a_now = {"hold": 0.0, "pull": u * A_MAX, "rest": A_MAX}[ph_name]
                n_fired = sum(1 for r in runs if r.summary["break_deg"] is not None and r.summary["break_deg"] <= a_now + 1e-9)
                t_cap.set_text(f"trigger {a_now:4.2f}°   fired {n_fired:3d}/{len(runs)}   captured {cap}/{len(runs)}   released {rel}/{len(runs)}")
                wr.write(St.rgb_frame(fig))
                if ph_name == "hold" and k == 0:
                    fig.savefig(out / f"ghosts_mu{float(mu):.2f}_latched_{w}x{h}.png", dpi=100)
        wr.close()
        made += [out / f"ghosts_mu{float(mu):.2f}_{w}x{h}.mp4", out / f"ghosts_mu{float(mu):.2f}_latched_{w}x{h}.png"]
        St.plt.close(fig)
    return made


if __name__ == "__main__":
    for p in render(*sys.argv[1:5]):
        print(p, Path(p).stat().st_size // 1024, "kB")
