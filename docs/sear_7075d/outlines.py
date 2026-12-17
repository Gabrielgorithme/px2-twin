"""SEAR-7075D outline picture: frame B, trigger rest frame. Today's trigger half (outer face, CAD-D3) and sear plates
(SEAR-CHK read-back) in grey; the new hook body (backing + belly + lips, 7075) and the TPU liner in colour; the bush at
first contact (-34 deg) and at the deepest stop (600 N, softest reel); SEAR-7075C's hook sketch dashed; the 2.94 mm neck
and the trigger pivot marked; the close stop (SEAR-7075C's bare dowel, red: it closes below the latch angle) and this
task's close stop: a 0.30 mm pad on each trigger half that the sear cheeks meet at latch + 2.22 deg (close_ear.json).
Continuation 1: the hook drawn as hook.json now holds it (9.0 mm backing, full-round channel ends), the sear latched at
the design latch angle (v -1.00: 5.49 deg, twin frame; plates as today, the axle move not drawn), trigger drawn at 0 deg.

    python docs/sear_7075d/outlines.py     -> docs/sear_7075d/outlines.png
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT, ROOT / "docs" / "trigger_hw", ROOT / "docs" / "trig_stops", ROOT / "docs" / "trig_stops2", HERE):
    sys.path.insert(0, str(p))
import hw_geom as H  # noqa: E402
import hook as HK  # noqa: E402


def draw(ax, g, **kw):
    fill = kw.pop("fill", None)
    for p in getattr(g, "geoms", [g]):
        x, y = p.exterior.xy
        if fill:
            ax.fill(x, y, color=fill, alpha=kw.pop("alpha", 0.35), lw=0)
        ax.plot(x, y, **kw)
        for i in p.interiors:
            x, y = i.xy
            ax.plot(x, y, **kw)


def main():
    hk = json.loads((HERE / "hook.json").read_text())
    old = json.loads((ROOT / "docs" / "sear_7075c" / "routes.json").read_text())["R3"]["hook_outline_trigger_rest_frame"]
    fig, ax = plt.subplots(figsize=(12, 10))
    ce = json.loads((HERE / "close_ear.json").read_text())
    latch = ce["latch_deg"]
    draw(ax, H.trigger_faces()["-5.25"], color="0.55", lw=1.0)
    P = HK.sear_plates()
    for k, g in P.items():
        draw(ax, affinity.rotate(g, -latch, origin=HK.PS), color="0.35", lw=0.8)
    pad = Polygon(ce["trigger_pad"]["pad_outline_trigger_rest_frame_B"])
    draw(ax, pad, color="tab:red", lw=1.2, fill="tab:red", alpha=0.8)
    cb = ce["trigger_pad"]["contact_B"]
    ax.annotate(f"close stop: {ce['trigger_pad']['pad_mm']:.2f} mm pad on each trigger half, "
                "sear cheek meets it at "
                f"latch + {ce['trigger_pad']['close_minus_latch_deg']:.2f} deg", cb, xytext=(-150, -40),
                textcoords="offset points", fontsize=8, color="tab:red", arrowprops=dict(arrowstyle="->", color="tab:red"))
    body = Polygon(hk["outline_body_B"])
    draw(ax, body, color="tab:blue", lw=1.6, fill="tab:blue")
    draw(ax, Polygon(hk["outline_liner_B"]), color="tab:orange", lw=1.2, fill="tab:orange")
    draw(ax, Polygon(old), color="tab:purple", lw=1.0, ls="--")
    bush = Point(HK.AXLE).buffer(3.5, 64)
    for a, c, lab in ((latch, "0.35", f"bush latched (+{latch:.2f})"), (-34.0, "tab:green", "bush first contact (-34)"),
                      (-43.3, "tab:red", "bush deepest (-43.3, 600 N soft reel)")):
        g = affinity.rotate(bush, -a, origin=HK.PS)
        x, y = g.exterior.xy
        ax.plot(x, y, color=c, lw=1.0, label=lab)
    ax.plot(*HK.PT, "k+", ms=12)
    ax.annotate("trigger pivot", HK.PT, xytext=(4, 4), textcoords="offset points", fontsize=8)
    ax.plot(*HK.NECK, "rx", ms=8)
    ax.annotate("2.94 mm neck (latch)", HK.NECK, xytext=(-110, 10), textcoords="offset points", fontsize=8)
    ax.plot(-202.0, 14.0, "o", color="0.5", mfc="none", ms=12)
    ax.annotate("SEAR-7075C close-stop dowel (rejected: closes below the latch)", (-202.0, 14.0), xytext=(-40, 18),
                textcoords="offset points", fontsize=8, color="0.4")
    pc = hk.get("psi_channel_deg", hk["psi_deg"])
    zc = hk.get("cheek_band_rule", {}).get("z_cheek_max_B")
    if zc is not None:
        ax.axhline(zc, color="tab:blue", lw=0.8, ls=":")
        ax.text(-176.0, zc + 0.3, f"cheek band (lips, |y| 3.5..5.25) ends below z {zc}", fontsize=7, color="tab:blue",
                ha="right")
    ax.text(-221.5, -19.5, f"hook (7075, both halves): liner TPU {hk['t_liner_mm']} mm, R{hk['R_s_mm']:.2f}..{hk['R_f_mm']:.2f}, "
            f"backing to R{hk['R_o_mm']:.2f}, lips R{hk['R_lip_mm']:.2f},\nchannel psi {pc[0]}..{pc[1]} deg about the trigger "
            f"pivot, full-round ends R{hk.get('r_channel_end_mm', 1.0)} (Ø4 end mill), belly bottom lowered "
            f"{hk.get('belly_drop_mm', 0.0)} mm at the outer corner", fontsize=8, color="tab:blue")
    ax.plot([], [], color="tab:purple", ls="--", label="SEAR-7075C hook sketch (floating, no join)")
    ax.legend(loc="upper right", fontsize=8)
    ax.set_aspect("equal")
    ax.set_xlim(-222, -175)
    ax.set_ylim(-20, 22)
    ax.grid(lw=0.3)
    ax.set_xlabel("x_B (mm)")
    ax.set_ylabel("z_B (mm)")
    ax.set_title("SEAR-7075D: R3 trigger hook with belly join, frame B, trigger at rest (sear latched), close stop on the trigger")
    fig.savefig(HERE / "outlines.png", dpi=100, bbox_inches="tight")


if __name__ == "__main__":
    main()
