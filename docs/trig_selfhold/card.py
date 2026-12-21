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
import cad_shape as K  # noqa: E402

DIR = K.ROOT / "docs/cad/TRIG-SELFHOLD"
halves = K._cut(K.CC._mesh(K.CC._scene(K.CC.MESH_SET), "TriggerLeft#1"), 2.9)
for g in getattr(halves, "geoms", [halves]):
    a.fill(*np.asarray(g.exterior.coords).T, color="#e9ecf0", ec="#c3c9d2", lw=1, zorder=0)
for f, c, lb, z in (("before", OLD, "old (R6 face)", 2), ("saved", NEW, "new (R4 face, leaned)", 3)):
    m = K.mesh_B(DIR / f"TriggerReleaseBlock_{f}.step")
    P = K.CO.outline_of(K.CO._project_y(m.vertices, m.faces), 0.0)
    P = np.vstack([P, P[:1]])
    a.plot(P[:, 0], P[:, 1], color=c, lw=2.2, label=lb, zorder=z)
t = np.linspace(0, 2 * np.pi, 60)
a.plot(-197.982 + 0.55 * np.cos(t), -0.607 + 0.55 * np.sin(t), color="#5b6470", lw=1.2, zorder=2)
spec = json.loads((H.ROOT / "data/twin/builds/p2_pick_latch_spec.json").read_text(encoding="utf-8"))
ro = spec["cad_contact"]["readback"]["roller"]["c_B"]
a.add_patch(plt.Circle(ro, 3.5, fc="#f3e3c3", ec="#a9803a", lw=1.5, zorder=1))
a.text(-201.55, 0.6, "sear roller", color="#7a5a22", fontsize=11, ha="center")
a.annotate("only this face changes:\nabout 0.2 mm comes off\nits low end", (-199.06, -1.2), (-202.45, -1.05), fontsize=10.5,
           arrowprops={"arrowstyle": "->", "color": "#333"})
a.set_xlim(-202.6, -195.8), a.set_ylim(-2.6, 3.0), a.set_aspect("equal")
a.set_xlabel("x (mm)"), a.set_ylabel("z (mm)")
a.set_title("Release block in the trigger, side view", fontsize=12)
a.legend(loc="upper right", fontsize=10, frameon=False)
rests = ("-0.90", "-0.80", "-0.70")
for sh, c, lb in (("today", OLD, "old"), (H.PICK, NEW, "new")):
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
fig.text(0.5, 0.012, "Simulated, on outlines matched to the CAD. Lightest pull 11.1 N old, 13.6 N new; finger travel to the shot 4.0 deg both. "
         "Saved in the CAD 2026-12-21.", ha="center", fontsize=10.5)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(H.ROOT / "docs/cards/TRIG-SELFHOLD_block.png", facecolor="white")
