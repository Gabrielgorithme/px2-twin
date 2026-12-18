"""Close-stop pad: alternatives to filing at assembly, on the same stack model as close_stop_gap.py.

Inputs (read-only): docs/sear_7075d/close_ear.json (pad 0.30: S1/S2/S3 clearances, pad_scan), pad_clear_vs_d.json
(this folder: the coupled sweep of close_ear.trigger_pad re-run for pad 0.185/0.25/0.275/0.30; 0.30 reproduces the
repo exactly, and the clearance moves 1:1 with the pad).
Worst gap = min(S1, S2, S3) clearance (always S1) minus a linear stack. Labels: computed = arithmetic on simulated
clearances and the stated bands; estimate = a band or force that is assumed, not measured.

    python pad_options.py  -> pad_options.json, pad_options.png
"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
CE = json.loads(Path("C:/PX2work/main/docs/sear_7075d/close_ear.json").read_text())["trigger_pad"]
PD = json.loads((HERE / "pad_clear_vs_d.json").read_text())
RULE = 0.20
DEG_PER_MM = CE["deg_per_0.05mm"] / 0.05            # stop angle per mm of position error (pad_scan slope)
WIN = (1.9, 2.6)                                      # close stop past latch, study window (nominal target)

# --- the six-feature Wide stack (hand_rows.py:8-9, the judge's like-for-like 0.276)
WIDE = {"pad face (trigger outline)": 0.05, "sear cheek (sear outline)": 0.05,
        "trigger pivot hole in trigger": 0.04, "trigger pivot hole in frame": 0.04,
        "sear pivot hole in sear": 0.04, "sear pivot hole in frame": 0.04}
PLAY = 2 * 0.008
lin = lambda d: sum(d.values()) + PLAY
rss = lambda d: math.sqrt(sum(v * v for v in d.values()) + 2 * 0.008 ** 2)
S1 = lambda pad: min(PD[str(pad)]["clear_mm"].values())
past = lambda pad: PD[str(pad)]["close_minus_latch_deg"]

out = {"wide_stack_mm": round(lin(WIDE), 3), "wide_rss_mm": round(rss(WIDE), 3), "need_stack_le_mm_pad030": round(S1(0.3) - RULE, 3)}

# (a) tighten the k largest terms to +-t: the t that just meets 0.2 (pad 0.30)
order = sorted(WIDE, key=WIDE.get, reverse=True)
a_rows = {}
for k in (2, 3, 4, 6):
    rest = sum(WIDE[n] for n in order[k:]) + PLAY
    t = (S1(0.3) - RULE - rest) / k
    a_rows[k] = {"features": order[:k], "t_needed_mm": round(t, 4) if t > 0 else "impossible (even at 0)"}
out["a_tighten"] = a_rows
D12 = {k: 0.02 for k in WIDE}
out["a_all_six_pm002_gap"] = round(S1(0.3) - lin(D12), 3)

# (b) bore-datum booking: three relative dimensions instead of six absolute positions
DAT = {"trigger pivot bore -> pad face (one clamping)": 0.05, "sear pivot bore -> cheek face (one clamping)": 0.05,
       "frame: trigger hole -> sear hole (one setup)": 0.04}
out["b_stack_mm"] = round(lin(DAT), 3)
for pad in (0.30, 0.275, 0.25):
    g = S1(pad) - lin(DAT)
    sw = lin(DAT) * DEG_PER_MM
    out[f"b_pad{pad}"] = {"worst_gap": round(g, 3), "stop_past_latch_nominal": past(pad),
                          "stop_past_latch_worst": [round(past(pad) - sw, 2), round(past(pad) + sw, 2)]}
# thinner pad on Wide
out["thin_0.185"] = {"worst_gap": round(S1(0.185) - lin(WIDE), 3), "stop_past_latch": past(0.185)}
# (c) M2 flat-point set screw per half: impact 385-610 N total (close_ear handoff, assumed stiffness) over 2 tips dp 1.0
A = math.pi * 0.5 ** 2
out["c_setscrew_bearing_MPa_est"] = [round(385 / 2 / A), round(610 / 2 / A)]
out["c_pad_conforming_MPa_est"] = [110, 175]
out["rest_sensitivity_deg_per_0.1deg"] = round(abs(CE["trigger_rest_sensitivity_deg"]["-1.45"] - CE["trigger_rest_sensitivity_deg"]["-1.6500000000000001"]) / 2, 3)
(HERE / "pad_options.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))

# ------------------------------------------------------------------ picture
GOOD, MEAS, WARN, BAD = "#0aac23", "#257de0", "#fbb315", "#dc3c3d"
INK, INK2 = "#191919", "#666666"
b25 = out["b_pad0.25"]
rows = [  # title, worst gap, colour, verdict, cost, label
    ("Today: pad 0.30, six-part stack", S1(0.3) - lin(WIDE), BAD, "FAILS 0.2",
     "cost: none. Stop latch +2.2°", "computed"),
    ("Thinner pad 0.185, nothing else", out["thin_0.185"]["worst_gap"], WARN, "passes 0.2, stop too late",
     f"cost: none. Stop latch +{past(0.185):.1f}°, outside the 1.9-2.6° window", "computed"),
    ("(a) Hold all six features to ±0.02", out["a_all_six_pm002_gap"], WARN, "passes 0.2, can't be held",
     "cost: ±0.02 on 2 faces + 4 holes; 3 features alone need ±0.009", "computed; shop can't hold/check it"),
    ("(b) Dimension faces from the pivot bores,\n     pad 0.30", out["b_pad0.3"]["worst_gap"], WARN, "passes by 0.009",
     "cost: drawing callouts; bore + face in one clamping", "computed on an assumed ±0.05 bore-to-face"),
    ("(b) Same, pad drawn 0.25  (RECOMMENDED)", b25["worst_gap"], GOOD, "PASSES 0.2, no filing",
     f"cost: as above + 1 feeler check. Stop latch +{b25['stop_past_latch_nominal']:.1f}° (window OK)",
     "computed on an assumed ±0.05 bore-to-face"),
    ("(c) M2 set screw in each half as the stop", 0.35, MEAS, "measured, not calculated",
     "cost: 2 screws, side-tapped holes (2nd setup); steel tip dents bare 7075", "stress estimate"),
    ("Judge's plan: pad 0.40, filed at assembly", 0.35, MEAS, "measured 0.35-0.45",
     "cost: 10 min filing, feeler gauges, marking blue", "measured"),
    ("(d) Same parts, statistical (RSS) stack", S1(0.3) - rss(WIDE), WARN, "rule change, not a fix",
     "cost: none, but the 0.2 rule would be judged statistically", "computed"),
]
fig, ax = plt.subplots(figsize=(9.0, 13.0))
n = len(rows)
for i, (title, g, col, verdict, cost, lab) in enumerate(rows):
    y = (n - 1 - i) * 1.25
    ax.barh(y, g, height=0.34, color=col, edgecolor="white", linewidth=2)
    if col == MEAS:
        ax.barh(y, 0.10, left=0.35, height=0.34, color=col, alpha=0.35, edgecolor="white", linewidth=2)
    ax.text(0.0, y + 0.30, title, ha="left", va="bottom", fontsize=12.5, fontweight="bold", color=INK, zorder=5,
            bbox=dict(fc="white", ec="none", pad=0.5))
    end = g + (0.10 if col == MEAS else 0)
    ax.text(end + 0.01, y, f"{g:.3f} mm  {verdict}" if col != MEAS else f"≥ 0.35 mm  {verdict}",
            ha="left", va="center", fontsize=11.5, color=INK, fontweight="bold")
    ax.text(0.0, y - 0.24, f"{cost}   [{lab}]", ha="left", va="top", fontsize=10, color=INK2, zorder=5,
            bbox=dict(fc="white", ec="none", pad=0.5))
ax.axvline(RULE, color=INK, lw=1.6, ls="--", zorder=1)
ax.text(RULE + 0.004, (n - 1) * 1.25 + 0.75, "0.2 mm rule", ha="left", va="bottom", fontsize=11.5, color=INK)
ax.set_xlim(0, 0.80)
ax.set_ylim(-0.85, (n - 1) * 1.25 + 1.05)
ax.set_yticks([])
ax.set_xlabel("worst pad-to-sear gap, mm  (sear latched, every trigger position)", fontsize=11.5)
ax.tick_params(axis="x", labelsize=11)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.set_title("Close-stop pad: ways to keep ≥ 0.2 mm without filing\n"
             "green = passes by calculation, no filing · blue = set by measuring · yellow = conditional · red = fails",
             fontsize=12.5, loc="left", color=INK)
fig.text(0.01, 0.008, "Six-part stack: pad face 0.05 + cheek 0.05 + four pivot holes 0.04 + play 0.016 = 0.276 (judge's).\n"
         "Bore-datum stack: 0.05 + 0.05 + 0.04 + 0.016 = 0.156; its bands are an assumption about one-clamping accuracy, not measured.\n"
         "Clearances: 2D sweeps of close_ear.py re-run for each pad (pad_clear_vs_d.py).", fontsize=8.5, color=INK2)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(HERE / "pad_options.png", dpi=110)
print("saved")
