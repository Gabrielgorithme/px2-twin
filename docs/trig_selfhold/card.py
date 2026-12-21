"""TRIG-SELFHOLD picture: old against new release block, and the self-hold old against new with the part tolerances.
    python docs/trig_selfhold/card.py -> docs/cards/TRIG-SELFHOLD_block.png"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import selfhold as H  # noqa: E402

D = json.loads((H.HERE / "selfhold.json").read_text(encoding="utf-8"))
OLD, NEW = "#8a94a3", "#1f6fb2"
fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 6.6), dpi=100, gridspec_kw={"width_ratios": [1, 1.15]})
for sh, c, lb in (("today", OLD, "today (R6 face)"), (H.PICK, NEW, "new (R4 face, leaned)")):
    o = H.cadcase("x", 331.0, 0.30, -0.80, **({} if sh == "today" else {"block": sh, "v": 2}))
    o.pop("nose"), o.pop("axle")
    s = json.loads(open(H.make_spec(o), encoding="utf-8").read())
    T = s["pivots_B"]["trigger"]
    P = np.array(s["profiles_rel_B"]["trigger"] + s["profiles_rel_B"]["trigger"][:1]) + T
    a.plot(P[:, 0], P[:, 1], color=c, lw=2.2, label=lb, zorder=3 if sh != "today" else 2)
    if sh == "today":
        a.fill(P[:, 0], P[:, 1], color="#e9ecf0", zorder=0)
    S, d = s["pivots_B"]["sear"], s["cad_contact"]["sear_trigger"]["dowel"]
r = H.rot(d["c_rel_sear_B"], -H.cad_sear_ref()["cad_to_sim0_deg"])
a.add_patch(plt.Circle((S[0] + r[0], S[1] + r[1]), 3.5, fc="#f3e3c3", ec="#a9803a", lw=1.5, zorder=1))
a.text(-201.55, 0.6, "sear roller", color="#7a5a22", fontsize=11, ha="center")
a.annotate("only this face changes:\nabout 0.2 mm comes off\nits low end", (-199.03, -1.2), (-201.9, -2.35), fontsize=10.5,
           arrowprops={"arrowstyle": "->", "color": "#333"})
a.set_xlim(-202.6, -195.8), a.set_ylim(-2.6, 3.0), a.set_aspect("equal")
a.set_xlabel("x (mm)"), a.set_ylabel("z (mm)")
a.set_title("Release block in the trigger, side view", fontsize=12)
a.legend(loc="upper right", fontsize=10, frameon=False)
rests = ("-0.90", "-0.80", "-0.70")
for sh, c, lb in (("today", OLD, "today"), (H.PICK, NEW, "new")):
    y = [D["grid"][sh][f"331_mu030_rest{q}"]["R6_deg"] for q in rests]
    x = [float(q) for q in rests]
    t = D["tolerances_331N_mu030"][sh]["worst_shift_deg"]
    b.fill_between(x, np.array(y) - t, np.array(y) + t, color=c, alpha=0.20, lw=0)
    b.plot(x, y, "o-", color=c, lw=2.2)
    b.text(-0.905, y[0], f"{lb}\nperfect parts", color=c if sh != "today" else "#5b6470", fontsize=10.5, va="center", ha="right")
    b.text(-0.80, y[1] - 0.05, f"{y[1]:.2f}", ha="center", va="top", fontsize=11)
b.axhline(0, color="#b3261e", lw=2)
b.axhspan(0, 0.3, color="#f6d5d2", zorder=0)
b.text(-0.985, 0.13, "above 0: a half-pulled trigger is no longer pushed back", color="#7d1a14", fontsize=10.5, va="center")
tg = D["target"]["least_hold_target_deg"]
b.plot([-0.93, -0.67], [tg, tg], color="#333", ls="--", lw=1.3)
b.text(-0.672, tg - 0.02, f"target {tg:.1f}", ha="right", va="top", fontsize=10.5)
b.set_xlim(-0.99, -0.67), b.set_ylim(-1.95, 0.3)
b.set_xticks([-0.9, -0.8, -0.7])
b.set_xlabel("trigger rest set on the bench (deg)"), b.set_ylabel("string's push on a half-pulled trigger (deg, lower = firmer)")
b.set_title("331 N, dry latch (worst case). Bands: worst of 16 tolerance draws", fontsize=12)
for q in (a, b):
    q.spines[["top", "right"]].set_visible(False)
fig.text(0.5, 0.012, "Simulated, on outlines matched to the CAD. Lightest pull 11.1 N today, 13.6 N new; finger travel to the shot 4.0 deg both. "
         "Not in the CAD yet.", ha="center", fontsize=10.5)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(H.ROOT / "docs/cards/TRIG-SELFHOLD_block.png", facecolor="white")
