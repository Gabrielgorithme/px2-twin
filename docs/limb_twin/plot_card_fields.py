"""LIMB-TWIN session 3: card picture. The twin on the 12-17 CAD mesh: the limb check passes, six FE studies no longer
sit on their parts (numbers from scratch/limb_twin/export_real.log and the part-map / mesh comparison, 12-17)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = [  # label, measured mm, tolerance mm
    ("Limb position (LIMB-TWIN's own check)", 2.61, 3.5),
    ("Limb clamp, shot field (FE-BOW): clamp moved ~1 mm, turned 0.48°, reshaped", 0.28, 0.20),
    ("Cam, 3 fields (FE-CAM): cam moved 0.86 mm, turned 0.29°", 0.46, 0.30),
    ("Nut, latched field (FE-TRIG): same nut, turned 1.73° (SEAR-BUSH)", 0.34, 0.10),
    ("Sear, latched field (FE-TRIG): sear reshaped (SEAR-BUSH)", 0.94, 0.60),
    ("Mid slider plate, cocking field (FE-MOVE): plate reshaped", 1.17, 0.10),
    ("Outer slider plate, cocking field (FE-MOVE3): plate reshaped", 1.36, 0.10),
]
fig, ax = plt.subplots(figsize=(12, 5.2), dpi=100)
fig.patch.set_facecolor("white")
for i, (lab, v, tol) in enumerate(rows):
    r = v / tol
    ax.barh(i, r, color="#2e7d32" if r <= 1 else "#c62828", height=0.6)
    ax.text(r + 0.05, i, f"{v:.2f} mm (allowed {tol:.2f} mm)", va="center", fontsize=10)
ax.axvline(1.0, color="black", lw=1.2, ls="--")
ax.text(1.1, 6.35, "limit", fontsize=9)
ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=10)
ax.invert_yaxis()
ax.set_xlim(0, 21)
ax.set_xlabel("measured offset / allowed offset")
fig.suptitle("Twin on the 12-17 CAD: the limbs now pass (green).\nSix stress studies of parts other tasks changed no longer fit their parts (red).",
             fontsize=12, x=0.02, ha="left")
fig.tight_layout()
fig.savefig("docs/cards/LIMB-TWIN_fields.png")
