"""CAM-DRYPROOF: the study curve (curve.json, curve.png) and Gabriel's picture (docs/cards/CAM-DRYPROOF.png), from fe.json and price.json.

u = highest von Mises stress / yield in a dry fire at the candidate's own cable peak. Shapes solved at today's 3481 N are scaled to their
own peak by Ts (linear model). ti: today's shape in Ti-6Al-4V, stress scaled from today's solve, yield 828 MPa (handbook minimum, assumed).
  python -m docs.cam_dryproof.plots
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
FE, PR = (json.loads((HERE / f).read_text(encoding="utf-8")) for f in ("fe.json", "price.json"))
BLUE, INK, GREY, RED, GREEN = "#257de0", "#1f1f1f", "#6b6b6b", "#dc3c3d", "#0aac23"
CUT = 1.4                 # J: 12.6 upper to 11.2 best estimate at the cord's working stiffness (TWIN-HONEST, assumed), taken off every shape


def rows():
    out = []
    for tag, name, src, price in (("today", "today's cam", "today_dry_scr", "today"), ("c1", "wider arm*", "c1_dry_scr", "c1"),
                                  ("m1", "wider arm + wall + rib*", "m1_dry_scr", "m1"), ("d12", "all of it (best)", None, "d9"),
                                  ("ti", "today's shape in titanium", "today_dry_scr", "ti_today")):
        p = PR[price]
        if src is None:
            src = "d12_own_fine"
        f = FE[src]
        Ts = p["dry_fire_EA313"]["Ts"]
        u = f["peaks"][0]["u"] * Ts / f["Ts_N"] * (460 / 828 if tag == "ti" else 1)
        up = p["shot_190gr"]["E35"]["KE_bolt_J"]
        out.append(dict(tag=tag, name=name, u_own_load=round(u, 3), u_at_3481N=round(u * 3481.1 / Ts, 3), own_cable_peak_N=Ts, mass_g=p["mass_g"],
                        E_upper_J=up, E_best_estimate_J=round(up - CUT, 2), fe=src))
    return out


def curve(R):
    fig, ax = plt.subplots(figsize=(9, 5.6), dpi=130)
    ax.axhline(1, color=RED, lw=1.5)
    ax.axhline(0.85, color=GREY, lw=1, ls="--")
    ax.axvline(11, color=INK, lw=1.5)
    ax.text(12.86, 1.008, "yield", color=INK, ha="right", va="bottom")
    ax.text(12.86, 0.857, "design target 0.85", color=GREY, ha="right", va="bottom")
    ax.text(11.01, 1.55, "11 J floor", color=INK, va="top")
    for k, mk, lab in (("E_best_estimate_J", "o", "best estimate (assumed losses)"), ("E_upper_J", "s", "upper bound (simulated)")):
        ax.plot([r[k] for r in R[:4]], [r["u_own_load"] for r in R[:4]], "-", color=BLUE, lw=2, alpha=1 if mk == "o" else .45)
        ax.plot([r[k] for r in R], [r["u_own_load"] for r in R], mk, color=BLUE, ms=8, mec="white", alpha=1 if mk == "o" else .45, label=lab)
    for r in R:
        ax.annotate(f"{r['name']}, {r['mass_g']:.1f} g", (r["E_best_estimate_J"], r["u_own_load"]), (9, -12 if r["tag"] == "d12" else 4), textcoords="offset points", color=INK, fontsize=9)
    ax.set(xlim=(10.7, 12.9), ylim=(0.6, 1.6), xlabel="bolt energy, 190 gr (J)", ylabel="dry fire: highest stress / yield, own load")
    ax.text(11.3, 0.64, "* one coarse mesh, can read low. Titanium: scaled by hand from today's cam.", color=GREY, fontsize=9)
    ax.legend(frameon=False, loc="upper right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(HERE / "curve.png")


def card(R):
    r = {q["tag"]: q for q in R}
    fig = plt.figure(figsize=(12, 7), dpi=100, facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 12), ylim=(0, 7))
    ax.axis("off")
    ax.text(.5, 6.4, "A cam that a dry fire can barely mark costs almost no shot energy", fontsize=20, weight="bold", color=INK, va="center")
    x0, w = 4.0, 3.7                                                    # bar length of the "starts to bend" line
    ax.text(x0, 5.6, "Stress in a dry fire", fontsize=14, color=GREY, va="center")
    ax.text(10.6, 5.6, "Shot energy kept", fontsize=14, color=GREY, ha="center", va="center")
    for y, tag, name, sub in ((4.6, "today", "Today's cam", "bends a little, small mark stays"), (3.05, "m1", "Middle", "+1.1 g per cam, small mark likely*"),
                              (1.5, "d12", "Strongest", "+1.9 g per cam, right at the limit")):
        u = r[tag]["u_own_load"]
        ax.barh(y, w * u, .62, left=x0, color=GREEN if tag == "d12" else "#f4a3a3" if tag == "m1" else RED)
        ax.text(.5, y + .16, name, fontsize=18, weight="bold", color=INK, va="center")
        ax.text(.5, y - .24, sub, fontsize=12.5, color=GREY, va="center")
        k = r[tag]["E_best_estimate_J"] / r["today"]["E_best_estimate_J"]
        ax.text(10.6, y, f"{100 * k:.1f} %".replace("100.0", "100"), fontsize=26, weight="bold", color=INK, ha="center", va="center")
    ax.plot([x0 + w] * 2, [.95, 5.15], color=INK, lw=2)
    ax.text(x0 + w, .72, "metal starts to bend", fontsize=13, color=INK, ha="center", va="center")
    ax.text(.5, .3, "Simulated. The strongest cam ends right at the line, with nothing to spare. Nothing in your CAD changed.\n* One coarse calculation only: it can read too low.", fontsize=12, color=GREY, va="center")
    fig.savefig(HERE.parents[0] / "cards/CAM-DRYPROOF.png")


if __name__ == "__main__":
    R = rows()
    (HERE / "curve.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8", newline="\n")
    for q in R:
        print(q)
    curve(R)
    card(R)
