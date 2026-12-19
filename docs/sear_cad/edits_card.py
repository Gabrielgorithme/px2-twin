"""SEAR-CAD: the edits card for Gabriel (docs/cards/SEAR-CAD_edits.png): the trigger-half hook and close-stop pad on
today's TriggerLeft outline, the sear's three plates -> two halves, and the pad thickness against its two limits.

Inputs: docs/cad/CAD-D3/trigger_d3_entities.json (TriggerLeft outline, model mm), docs/sear_cad/partb_geom.json
(hook, pocket, pad point), docs/sear_cad/close_cad.json (pad sweep). Labels on the card: simulated (2D sweeps) and
the 0.156 mm bore-datum stack (assumed bands).
Run: python docs/sear_cad/edits_card.py
"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Polygon as MPoly, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TD = json.loads((ROOT / "docs" / "cad" / "CAD-D3" / "trigger_d3_entities.json").read_text(encoding="utf-8"))
G = json.loads((HERE / "partb_geom.json").read_text(encoding="utf-8"))
CL = json.loads((HERE / "close_cad.json").read_text(encoding="utf-8"))
SLOPE = 5.8      # deg of stop per mm of gap (close_cad sweeps, simulated)
STACK = 0.156    # bore-datum stack, mm (Gabriel 12-18, bands assumed)


def pts(ents, n=40):
    out = []
    for e in ents:
        if e["t"] == "line":
            out.append(e["p0"])
            continue
        c, R = e["c"], e["R"]
        if "a0_deg" in e:
            a0, a1 = e["a0_deg"], e["a1_deg"]
        else:   # three-point arc (p0, m, p1)
            ang = [math.degrees(math.atan2(p[1] - c[1], p[0] - c[0])) for p in (e["p0"], e["m"], e["p1"])]
            a0, am, a1 = ang
            # go from a0 to a1 through am
            def norm(a):
                return (a - a0) % 360.0
            a1 = a0 + norm(a1) if norm(am) < norm(a1) else a0 - (360.0 - norm(a1))
        for a in np.linspace(a0, a1, n)[:-1]:
            out.append([c[0] + R * math.cos(math.radians(a)), c[1] + R * math.sin(math.radians(a))])
    return np.array(out)


def trigger_outline():
    """TriggerLeft's split face (part z -5.25) as read back after CAD-D3 (trigL_faces_after.json, model mm)."""
    F = json.loads((ROOT / "docs" / "cad" / "CAD-D3" / "trigL_faces_after.json").read_text(encoding="utf-8"))
    loops = [l for f in F["-5.25"] for l in (f if isinstance(f, list) else [f]) if l["outer"]]
    E = [np.array(e) for e in max(loops, key=lambda l: len(l["edges"]))["edges"]]
    chain = [E.pop(0)]
    while E:   # chain the edges end to end (CAD-D3's face_poly)
        end = chain[-1][-1]
        i = min(range(len(E)), key=lambda k: min(np.linalg.norm(E[k][0] - end), np.linalg.norm(E[k][-1] - end)))
        e = E.pop(i)
        chain.append(e[::-1] if np.linalg.norm(e[-1] - end) < np.linalg.norm(e[0] - end) else e)
    return np.vstack(chain)


def main():
    fig = plt.figure(figsize=(12, 7.2), dpi=100)
    fig.patch.set_facecolor("white")
    fig.suptitle("SEAR-CAD: the edits waiting for your OK (drawn on a working copy; your files are untouched)",
                 fontsize=13, weight="bold", x=0.01, ha="left")
    # --- A: trigger half ---
    ax = fig.add_axes([0.02, 0.06, 0.50, 0.84])
    trig = trigger_outline()
    ax.add_patch(MPoly(trig, closed=True, fc="#e6e6e6", ec="#555", lw=1, label="trigger half today"))
    ax.add_patch(MPoly(pts(G["centre"]), closed=True, fc="#9ec5ff", ec="#1f5fbf", lw=1.2, alpha=0.85,
                       label="new: hook (7075, 9 mm backing)"))
    ax.add_patch(MPoly(pts(G["pocket"]), closed=True, fc="#ffb766", ec="#c06000", lw=1.2,
                       label="new: pocket for the 4 mm TPU liner"))
    a = math.radians(G["cheek_cut_model_deg"])
    ax.plot([24 * math.cos(a), 40 * math.cos(a)], [24 * math.sin(a), 40 * math.sin(a)], "--", c="#7a3fbf", lw=1.5,
            label="outer 1.75 mm of each half stops here")
    pc = G["pad"]["contact_model"]
    ax.annotate("close-stop pad 0.74 mm\n(you approved 0.25: see right)", xy=pc, xytext=(pc[0] - 16, pc[1] + 13),
                arrowprops=dict(arrowstyle="->", color="#c00000", lw=2), color="#c00000", fontsize=10, weight="bold")
    ax.plot(*pc, "o", c="#c00000", ms=6)
    ax.plot(0, 0, "+", c="k", ms=10)
    ax.text(0.8, -1.8, "trigger pivot", fontsize=8)
    ax.set_aspect("equal")
    ax.set_xlim(-12, 42)
    ax.set_ylim(48, -8)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("1. Both trigger halves: add the hook, cut the liner pocket, add the pad", fontsize=11, loc="left")
    ax.legend(loc="lower left", fontsize=8.5, frameon=True)
    # --- B: sear halves ---
    bx = fig.add_axes([0.55, 0.56, 0.43, 0.32])
    bx.set_title("2. Sear: three plates become two halves (all 7075-T6)", fontsize=11, loc="left")
    for x0, label in ((0.0, "today"), (6.5, "new")):
        if label == "today":
            parts = [(0, 1.75, "#d0d0d0", "cheek"), (1.75, 7.0, "#bbbbbb", "centre plate"), (8.75, 1.75, "#d0d0d0", "cheek")]
        else:
            parts = [(0, 5.25, "#9ec5ff", "half"), (5.25, 5.25, "#7fb0f5", "half")]
        for z, w, c, t in parts:
            bx.add_patch(Rectangle((x0, z), 4.5, w, fc=c, ec="#333"))
            bx.text(x0 + 2.25, z + w / 2, t, ha="center", va="center", fontsize=8)
        bx.text(x0 + 2.25, 11.4, label, ha="center", fontsize=10, weight="bold")
    bx.add_patch(Rectangle((6.5 + 1.0, -0.18), 2.5, 0.18, fc="#1f5fbf"))
    bx.add_patch(Rectangle((6.5 + 1.0, 10.5), 2.5, 0.18, fc="#1f5fbf"))
    bx.text(11.3, 0.2, "Ø6 boss 0.18 each side,\nfaced to the slot at assembly", fontsize=8, va="center")
    bx.text(11.3, 5.25, "split at the mid plane;\nlock pin Ø1.5 through both;\npivot bore reamed Ø3 H7\nthrough both, pinned", fontsize=8,
            va="center")
    bx.text(11.3, 10.0, "axle hole, lug, lobe: unchanged\nbare and greased, no anodising", fontsize=8, va="center")
    bx.set_xlim(-0.5, 20)
    bx.set_ylim(12.3, -0.8)
    bx.axis("off")
    # --- C: pad chart ---
    cx = fig.add_axes([0.60, 0.17, 0.33, 0.30])
    pads = sorted((float(k), v) for k, v in CL["pads"].items())
    t = np.array([p for p, _ in pads])
    gap = np.array([v["clear_minus_0.156_bore_datum_mm"]["S1"] for _, v in pads])
    stop = np.array([v["close_minus_latch_deg"] + STACK * SLOPE for _, v in pads])
    cx.plot(t, stop, c="#c00000", lw=2, label="sear swing past the latch, worst build (°)")
    cx.axhline(3.4, c="#c00000", ls=":", lw=1.2)
    cx.text(0.16, 3.55, "limit 3.4° (nut cocking check)", color="#c00000", fontsize=8)
    cx2 = cx.twinx()
    cx2.plot(t, gap, c="#1f5fbf", lw=2, label="gap pad to sear, worst build (mm)")
    cx2.axhline(0.2, c="#1f5fbf", ls=":", lw=1.2)
    cx2.text(0.16, 0.13, "limit 0.20 mm", color="#1f5fbf", fontsize=8)
    for p, txt, ha in ((0.25, " 0.25: 6.1° (fails)\n gap 0.70", "left"), (0.74, "0.74: 3.3° \ngap 0.215 ", "right")):
        cx.axvline(p, c="#444", lw=0.8)
        cx.text(p, 6.6, txt, fontsize=8, va="top", ha=ha)
    cx.set_xlabel("pad thickness drawn (mm)")
    cx.set_ylabel("swing past latch (°)", color="#c00000")
    cx2.set_ylabel("worst gap (mm)", color="#1f5fbf")
    cx.set_ylim(1.5, 6.8)
    cx2.set_ylim(0.0, 0.9)
    cx.set_title("3. Why the pad is 0.74, not 0.25", fontsize=11, loc="left")
    fig.text(0.55, 0.015, "Your 0.25 mm was worked out when the sear latched at 5.5°. It now latches at 2.8°\n"
             "(your CAD's own axle, kept), so it rests 2.7° further open and the pad must be\n"
             "0.49 mm thicker for the same stop. Same rule as you approved: pad cut with the bore, no filing.",
             fontsize=8.3, ha="left")
    out = ROOT / "docs" / "cards" / "SEAR-CAD_edits.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=100, facecolor="white")
    print(out, {"pad_0.25": [round(float(np.interp(0.25, t, stop)), 2), round(float(np.interp(0.25, t, gap)), 3)],
                "pad_0.74": [round(float(np.interp(0.74, t, stop)), 2), round(float(np.interp(0.74, t, gap)), 3)]})


if __name__ == "__main__":
    main()
