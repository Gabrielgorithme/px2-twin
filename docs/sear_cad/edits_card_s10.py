"""SEAR-CAD session 10: the one picture for Gabriel's approval card (docs/cards/SEAR-CAD_edits.png).
Left: the sear (his CAD outlines, part pose) with the stop sleeve he already has, the lock pin today and where it moves.
Right: how hard each part works against the TPU sleeve's measured stiffness (open_stop_zero_s10.json), limit = 1.
    python docs/sear_cad/edits_card_s10.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
P = json.loads((ROOT / "docs" / "sear_chk" / "cad_profiles.json").read_text())["plates"]
Z = json.loads((ROOT / "docs" / "sear_cad" / "open_stop_zero_s10.json").read_text())

fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5.6), gridspec_kw={"width_ratios": [1, 1.25]})
for k, col, lab in (("cheek_m", "#7a8fa6", "cheek layer of each half"), ("centre", "#c9a227", "centre layer of each half")):
    x, z = zip(*P[k]["exterior"])
    a.fill(x, z, color=col, alpha=0.35 if k == "cheek_m" else 0.55, label=lab)
    a.plot(x, z, color=col, lw=1)
a.add_patch(Circle((-202.50, 14.18), 3.25, color="#2e7d32", alpha=0.35))
a.add_patch(Circle((-202.50, 14.18), 1.5, color="#2e7d32"))
a.annotate("your TPU sleeve stop\n(already in your CAD, unchanged)", (-203.5, 16.5), (-212.5, 19.5), fontsize=9,
           arrowprops=dict(arrowstyle="->"))
a.add_patch(Circle((-199.4734, 11.0608), 0.75, fill=False, ec="#c62828", lw=2, ls="--"))
a.annotate("lock pin today: 0.12 mm wall\n(hole filled)", (-199.47, 11.06), (-213.0, 8.5), fontsize=9, color="#c62828",
           arrowprops=dict(arrowstyle="->", color="#c62828"))
a.add_patch(Circle((-197.9427, 6.6101), 0.75, color="#1565c0"))
a.annotate("lock pin moved here: 1.64 mm wall", (-197.94, 6.61), (-211.0, 3.0), fontsize=9, color="#1565c0",
           arrowprops=dict(arrowstyle="->", color="#1565c0"))
a.plot([-193.16], [18.45], "kx", ms=9)
a.annotate("busiest spot of the tooth", (-193.16, 18.45), (-195.0, 22.0), fontsize=9, arrowprops=dict(arrowstyle="->"))
a.set_aspect("equal")
a.set_xlim(-215, -186)
a.set_ylim(-3, 24)
a.set_title("Sear: the only part that changes\n(two 7075 halves, Ø6 bosses, lock pin moved; trigger NOT changed)", fontsize=10)
a.legend(loc="lower right", fontsize=8)
a.set_xticks([])
a.set_yticks([])

rows = Z["rows"]
E = [r["E_c_MPa"] for r in rows]
for key, lab, col in (("u_tooth_3D_cad", "sear tooth (7075)", "#c62828"), ("u_axle", "roller axle", "#1565c0"),
                      ("u_S12_stop_est", "sear pivot hole (estimate)", "#6a1b9a"), ("u_lug", "axle lugs", "#2e7d32")):
    b.plot(E, [max(r["408"][key], r["600"][key]) for r in rows], "o-", color=col, label=lab, ms=4)
b.axhline(1.0, color="k", lw=1.2)
b.text(140, 1.02, "limit", ha="right", fontsize=9)
b.axvspan(54.3, 65.0, color="#2e7d32", alpha=0.15)
b.text(59.6, 0.55, "sleeve must\nmeasure\n54-65 MPa", ha="center", fontsize=9, color="#1b5e20")
b.axvspan(65.0, 143.5, color="#9e9e9e", alpha=0.10)
b.text(104, 0.55, "accepted until now: 54-143 MPa\n(too stiff for a 7075 sear)", ha="center", fontsize=9, color="#424242")
b.set_xlabel("TPU sleeve stiffness measured in bench test 0b (MPa)")
b.set_ylabel("load / limit (worst of 408 N and 600 N)")
b.set_title("Your existing stop on the 7075 sear: works with a soft sleeve only\n"
            "(sear tooth: 657 MPa at 600 N on the stiffest sleeve, limit 460)", fontsize=10)
b.set_ylim(0.5, 1.5)
b.legend(fontsize=8, loc="upper left")
b.grid(alpha=0.3)
fig.tight_layout()
out = ROOT / "docs" / "cards" / "SEAR-CAD_edits.png"
fig.savefig(out, dpi=100)
print(out)
