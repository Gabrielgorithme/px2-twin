"""Gate 2 render: the trigger_v3 candidate as it would be built (layers shown), latched pose.
Run from DigitalTwin/: python docs/trigger_v2/gate2_render.py"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
from px2_twin.core.cad_import import load_snapshot
from px2_twin.sims.latch_contact import trigger_v3 as G

HERE = Path(__file__).resolve().parent
spec = json.loads((HERE.parents[1] / "data/cad_snapshots/trigger_v3_candidate.json").read_text())
p = {**G.DEFAULTS, **spec["parameters"]}
L = G.derive(p); lc = load_snapshot().latch
nut, _ = G._nut(p, L, lc.nut_poly_rel); sear, rings, _ = G._sear(p, L); trig, _ = G._trigger(p, L, lc.trigger_poly_rel, L["_sear_no_tail_dowel"])
fig, axs = plt.subplots(1, 2, figsize=(17, 8.5), gridspec_kw={"width_ratios": [1.25, 1]})
def poly(ax, g, **kw):
    for q in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
        ax.add_patch(MP(np.asarray(q.exterior.coords), closed=True, **kw))
for ax, (xl, zl) in zip(axs, (((-232, -176), (-14, 31)), ((-206, -186), (-4, 18)))):
    # today's parts (dashed) for reference
    for piv, rel in ((L["N"], lc.nut_poly_rel), (np.array([-195.093, 14.313]), lc.sear_poly_rel), (L["T"], lc.trigger_poly_rel)):
        ax.add_patch(MP(np.asarray(rel) + piv, closed=True, fill=False, ec="0.55", ls="--", lw=0.7))
    poly(ax, trig, fc="#8ab", ec="k", lw=0.7, alpha=0.85)
    poly(ax, nut, fc="#9c6", ec="k", lw=0.7, alpha=0.85)
    poly(ax, L["_sear_cheek"], fc="none", ec="#c62", hatch="///", lw=1.0)
    poly(ax, L["_sear_centre"], fc="#e96", ec="k", lw=0.7, alpha=0.9)
    for dw in L["_dowels"]:
        poly(ax, dw, fc="0.25", ec="k")
    for bl in (L["_nut_blade"], L["_trig_blade"]):
        poly(ax, bl, fc="0.1", ec="k")
    for k, nm in (("N", "nut pivot"), ("S", "sear pivot (moved)"), ("T", "trigger pivot")):
        ax.add_patch(Circle(L[k], 1.5, fc="w", ec="k")); ax.annotate(nm, L[k] + np.array([0.6, -2.6]), fontsize=8)
    for k in ("C_ns", "C_st"):
        ax.plot(*L[k], "rx", ms=9, mew=2)
    ax.axvline(-189.5, c="m", ls="-.", lw=0.7); ax.axhline(0.0, c="0.3", ls=":", lw=0.7)
    ax.set_xlim(*xl); ax.set_ylim(*zl); ax.set_aspect("equal"); ax.grid(alpha=0.3)
    ax.set_xlabel("x_B (mm)"); ax.set_ylabel("z_B (mm)")
axs[0].set_title("trigger_v3 candidate, latched (B frame). Dashed grey = today's parts.\nGreen nut | orange centre plate (7.0) | hatched cheeks (2 x 1.75, straddle the nut) | dark = Ø3 dowels / blades | blue trigger", fontsize=9)
axs[1].set_title("zoom. Magenta: MidPlate step x −189.5. Dotted: plate bottom edge z 0 in this zone", fontsize=9)
fig.tight_layout(); fig.savefig(HERE / "02_profiles_latched.png", dpi=120)
print("ok")
