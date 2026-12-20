"""MARGIN-SWEEP figures (summary chart, the two INVOLVED before/after pictures, the combined card).
Numbers are copied from docs/margin_sweep/REPORT.md (labels there). Run: python docs/margin_sweep/make_figs.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Wedge
from PIL import Image

OUT = "docs/margin_sweep/"
INK, MUTE, NOW, AFTER, LINE = "#1f2328", "#6e7781", "#8c959f", "#0969da", "#cf222e"

# (label, u now, u after or None, class)
ROWS = [
    ("Limbs: strain at full draw / latched (FE)", 0.992, None, "design point, no fix"),
    ("Limb root under the crown: compression", 0.903, None, "design point, no fix"),
    ("Cam: floor-end R0.2 step, fatigue", 0.945, 0.64, "INVOLVED (estimate)"),
    ("Cam: R4.5 corner top edge, fatigue", 0.903, None, "INVOLVED, same zone"),
    ("Cam: string clearance at floor end (>= 1.0 mm)", 0.969, None, "INVOLVED, same zone"),
    ("Cam bearing HK0608 (SKF bought): static C0", 0.999, 0.886, "INVOLVED: Koyo"),
    ("Sear stop: energy ratio at soft 98A", 0.954, None, "SEAR-MARGIN"),
    ("Sear spring: cocking balance (nominal)", 0.920, None, "SEAR-MARGIN"),
    ("Sear stop lug: gap to nut sweep (>= 0.3 mm)", 0.917, None, "SEAR-MARGIN"),
]

def summary():
    fig, ax = plt.subplots(figsize=(12, 5.6), dpi=100)
    fig.patch.set_facecolor("white")
    n = len(ROWS)
    for i, (lab, un, ua, cls) in enumerate(ROWS):
        y = n - 1 - i
        ax.plot([0.55, 1.05], [y, y], color="#eaeef2", lw=1, zorder=0)
        ax.scatter([un], [y], s=70, color=NOW, zorder=3, edgecolors="white", linewidths=1.5)
        if ua is not None:
            ax.annotate("", xy=(ua, y), xytext=(un, y), arrowprops=dict(arrowstyle="->", color=AFTER, lw=2))
            ax.scatter([ua], [y], s=70, color=AFTER, zorder=3, edgecolors="white", linewidths=1.5)
        ax.text(1.065, y, f"{un:.2f}" + (f" -> {ua:.2f}" if ua is not None else "") + f"   {cls}",
                va="center", fontsize=9, color=INK)
    ax.axvline(0.90, color=MUTE, ls="--", lw=1)
    ax.axvline(1.00, color=LINE, lw=1.2)
    ax.text(0.90, n - 0.35, "0.90 sweep line", ha="center", fontsize=8, color=MUTE)
    ax.text(1.00, n - 0.35, "1.00 limit", ha="center", fontsize=8, color=LINE)
    ax.set_yticks(range(n)); ax.set_yticklabels([r[0] for r in ROWS][::-1], fontsize=9, color=INK)
    ax.set_xlim(0.55, 1.05); ax.set_ylim(-0.6, n)
    ax.set_xlabel("u = demand / limit (190 gr design bolt)", color=INK)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTE)
    ax.scatter([], [], color=NOW, label="u now (simulated / CAD)")
    ax.scatter([], [], color=AFTER, label="u after the proposed fix (estimate)")
    ax.legend(loc="lower left", fontsize=8, frameon=False)
    ax.set_title("MARGIN-SWEEP: every check at u >= 0.90 (sear-stop rows are SEAR-MARGIN's; no CHEAP fix found)",
                 fontsize=11, color=INK, loc="left")
    fig.tight_layout(); fig.subplots_adjust(right=0.74)
    fig.savefig(OUT + "summary.png", facecolor="white"); plt.close(fig)

def cam():
    fig, axs = plt.subplots(1, 2, figsize=(12, 5), dpi=100)
    for ax, r, title, lines in [
        (axs[0], 0.2, "NOW: step foot R0.2 (Gabriel's 12-13 cam)",
         ["fatigue u 0.94 (339 MPa vs 359 MPa, simulated FE x twin load)",
          "string clearance 1.03 mm vs 1.0 mm min: u 0.97 (CAD)"]),
        (axs[1], 0.5, "AFTER (proposal): foot R0.5 + floor end re-shaped",
         ["fatigue u about 0.64 (estimate, R0.2->R0.5 ratio from FE-1212)",
          "R0.5 alone eats about 0.24 mm of string clearance (estimate):",
          "floor end must be re-shaped (FE-1212 option A ramp) to keep 1.0 mm"])]:
        ax.set_aspect("equal"); ax.axis("off")
        ax.add_patch(Rectangle((0, 0), 3.0, 0.6, color="#d0d7de"))            # floor plate
        ax.add_patch(Rectangle((2.0, 0.6), 1.0, 1.4, color="#d0d7de"))        # step wall
        ax.add_patch(Rectangle((2.0 - r, 0.6), r, r, color="#d0d7de"))        # fillet fill
        ax.add_patch(Circle((2.0 - r, 0.6 + r), r, color="white"))
        ax.add_patch(Wedge((2.0 - r, 0.6 + r), r, 270, 360, width=0.05, color=AFTER if r > 0.3 else LINE))
        ax.add_patch(Circle((0.9, 2.25), 0.5, fill=False, ec=INK, lw=1.5))
        ax.text(0.9, 2.25, "string", ha="center", va="center", fontsize=9, color=INK)
        ax.annotate(f"R{r}", xy=(2.0 - r * 0.3, 0.6 + r * 0.3), xytext=(1.2, 1.2), fontsize=11,
                    color=AFTER if r > 0.3 else LINE, arrowprops=dict(arrowstyle="->", color=MUTE))
        ax.set_xlim(-0.2, 3.2); ax.set_ylim(-1.6, 3.0)
        ax.set_title(title, fontsize=11, color=INK)
        for k, t in enumerate(lines):
            ax.text(0.0, -0.35 - 0.38 * k, t, fontsize=9, color=INK)
    fig.suptitle("Cam floor end, the most loaded corner of the cam (schematic section, not to scale)", fontsize=12, color=INK)
    fig.savefig(OUT + "fix_cam_floor_end.png", facecolor="white"); plt.close(fig)

def bearing():
    fig, ax = plt.subplots(figsize=(12, 5), dpi=100)
    load = 1728.6
    names = ["NOW: SKF HK0608 (bought)", "AFTER: Koyo HK0608 (already wanted, same size)"]
    c0 = [1730, 1950]
    for i, (nm, c) in enumerate(zip(names, c0)):
        ax.barh(i, c, color=[NOW, AFTER][i], height=0.45)
        ax.text(c + 20, i, f"C0 {c} N:  u {load / c:.2f}", va="center", fontsize=10, color=INK)
    ax.axvline(load, color=LINE, lw=1.5)
    ax.text(load, 1.45, f"axle peak at the 190 gr shot {load:.0f} N (simulated, twin 12-20)", ha="center", fontsize=9, color=LINE)
    ax.set_yticks([0, 1]); ax.set_yticklabels(names, fontsize=10)
    ax.set_xlim(0, 2600); ax.set_ylim(-0.6, 1.7); ax.set_xlabel("static load rating C0 (N, supplier data)")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.set_title("Cam needle bearing: static rating vs the shot's axle load (Schaeffler asks C0 >= 3 x load; neither meets it)",
                 fontsize=11, color=INK, loc="left")
    fig.tight_layout(); fig.savefig(OUT + "fix_cam_bearing.png", facecolor="white"); plt.close(fig)

def combine():
    ims = [Image.open(OUT + f) for f in ("fix_cam_floor_end.png", "fix_cam_bearing.png")]
    w = max(i.width for i in ims); h = sum(i.height for i in ims)
    out = Image.new("RGB", (w, h), "white"); y = 0
    for i in ims:
        out.paste(i, (0, y)); y += i.height
    out.save("docs/cards/MARGIN-SWEEP_involved.png")

summary(); cam(); bearing(); combine()
