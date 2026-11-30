"""Rule-margin dashboard: R3 / R4 / R7 / trigger pull over the Monte Carlo instances at each friction value,
against their limits. One dot per as-built instance. Static PNG + a short animated build (MP4).

Data: the gate3 summary rows (jsonl), e.g. audit_out/review_runs/mc.jsonl. No simulation.

    python docs/trigger_v2/viz/dashboard.py audit_out/review_runs/mc.jsonl audit_out/viz/dashboard
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style as St  # noqa: E402

MU_C = {0.05: "#58a6ff", 0.15: "#3fd0a0", 0.30: "#f2a541"}
PANELS = [
    ("R3", "R3  sear–trigger engagement", "mm", lambda r: (r.get("at_latch") or {}).get("st", {}).get("trigger"),
     {"band": (0.8, 1.0)}, (0.70, 1.10)),
    ("R4", "R4  contact to nearest corner (≤ 50 % of break)", "mm",
     lambda r: (r["checks"].get("latch_corner_contact") or {}).get("value") if isinstance((r["checks"].get("latch_corner_contact") or {}).get("value"), (int, float)) else None,
     {"min": 0.3}, (0.20, 0.75)),
    ("R7", "R7  trigger travel to break (creep)", "deg", lambda r: r["break_deg"], {"band": (2.0, 4.0), "min": 1.5}, (1.3, 4.6)),
    ("R8", "R8  pull at 38 mm", "N", lambda r: r["pull_N"], {"max": 45.0, "band015": (15.0, 30.0), "min005": 10.0}, (5.0, 50.0)),
]


def load(paths):
    rows = []
    for p in paths:
        rows += [json.loads(l) for l in open(p)]
    return [r for r in rows if r.get("case", "").startswith("mc")]


def fails(key, v, mu, spec):
    if v is None:
        return True
    if "band" in spec and not (spec["band"][0] <= v <= spec["band"][1]):
        return True
    if "min" in spec and v < spec["min"]:
        return True
    if "max" in spec and v > spec["max"]:
        return True
    if key == "R8" and abs(mu - 0.15) < 1e-6 and not (15.0 <= v <= 30.0):
        return True
    if key == "R8" and abs(mu - 0.05) < 1e-6 and v < 10.0:
        return True
    return False


def draw(fig, rows, upto=None, title_n=None):
    fig.clf()
    mus = sorted({round(r["mu"], 2) for r in rows})
    n_inst = len({r["case"] for r in rows})
    fig.text(0.06, 0.965, f"{n_inst} as-built latches, every rule", fontsize=24, weight="bold", va="top")
    fig.text(0.06, 0.928, f"Gate 3 tolerance bands · {title_n or n_inst} instances × μ {', '.join(f'{m:g}' for m in mus)} · string 517 N · twin sim",
             fontsize=13, color=St.DIM, va="top")
    rng = np.random.default_rng(3)
    top, bot = 0.88, 0.07
    h = (top - bot) / len(PANELS)
    for k, (key, label, unit, get, spec, lim) in enumerate(PANELS):
        ax = fig.add_axes([0.10, top - (k + 1) * h + 0.035, 0.78, h - 0.075])
        ax.set_xlim(*lim); ax.set_ylim(-0.6, len(mus) - 0.4)
        ax.set_yticks(range(len(mus))); ax.set_yticklabels([f"μ {m:g}" for m in mus], fontsize=12)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", labelsize=11)
        ax.set_title(label, loc="left", fontsize=14, color=St.FG, pad=6)
        ax.set_xlabel(unit, fontsize=11, loc="right")
        if "band" in spec:
            ax.axvspan(*spec["band"], color="#1f2a22", zorder=0)
            for x in spec["band"]:
                ax.axvline(x, color=St.ACCENT["pass"], lw=0.9, ls="--", zorder=1)
        if "min" in spec:
            ax.axvline(spec["min"], color=St.ACCENT["fail"], lw=1.0, zorder=1)
        if "max" in spec:
            ax.axvline(spec["max"], color=St.ACCENT["fail"], lw=1.0, zorder=1)
        if key == "R8":
            j = mus.index(0.15) if 0.15 in mus else None
            if j is not None:
                ax.fill_betweenx([j - 0.4, j + 0.4], 15, 30, color="#1f2a22", zorder=0)
        for j, mu in enumerate(mus):
            rr = [r for r in rows if abs(r["mu"] - mu) < 1e-6]
            rr = rr[:upto] if upto is not None else rr
            vals = [get(r) for r in rr]
            ok = [v for v in vals if v is not None and not fails(key, v, mu, spec)]
            bad = [v if v is not None else lim[0] for v in vals if v is None or fails(key, v, mu, spec)]
            y_ok = j + rng.uniform(-0.28, 0.28, len(ok)); y_bad = j + rng.uniform(-0.28, 0.28, len(bad))
            ax.scatter(ok, y_ok, s=9, c=MU_C.get(mu, St.FG), alpha=0.75, lw=0, zorder=3)
            ax.scatter(np.clip(bad, *lim), y_bad, s=22, c=St.ACCENT["fail"], marker="x", lw=1.1, zorder=4)
            n = len(vals)
            ax.text(lim[1], j, f"  {n - len(bad)}/{n}", fontsize=11.5, va="center", ha="left",
                    color=St.ACCENT["fail"] if bad else St.DIM, clip_on=False)
    fig.text(0.06, 0.03, "dots: one as-built instance each · ✕ outside the rule · shaded/dashed: target band · red line: hard limit",
             fontsize=11, color=St.DIM)


def main(mc_jsonl, out_dir):
    rows = load([mc_jsonl])
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    made = []
    for (w, h) in ((1080, 1350), (1080, 1080)):
        fig = St.figure(w, h)
        draw(fig, rows)
        p = out / f"dashboard_{w}x{h}.png"
        fig.savefig(p, dpi=100); made.append(p)
        n = max(len([r for r in rows if abs(r["mu"] - m) < 1e-6]) for m in {round(r["mu"], 2) for r in rows})
        wr = St.Mp4Writer(out / f"dashboard_build_{w}x{h}.mp4", w, h, 30)
        steps = list(np.unique(np.round(np.geomspace(1, n, 150)).astype(int))) + [n] * 75
        for u in steps:
            draw(fig, rows, upto=int(u), title_n=f"{int(u):d} / {n}")
            wr.write(St.rgb_frame(fig))
        wr.close(); made.append(out / f"dashboard_build_{w}x{h}.mp4")
        St.plt.close(fig)
    return made


if __name__ == "__main__":
    for p in main(sys.argv[1], sys.argv[2]):
        print(p, Path(p).stat().st_size // 1024, "kB")
