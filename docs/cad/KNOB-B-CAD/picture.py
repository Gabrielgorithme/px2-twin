"""KNOB-B-CAD: his CAD before and after, in the three views of docs/cards/KNOB-LOOK_shapes.png. Before: the twin's meshes of his CAD of 12-30, its drawn cables included.
After: STEP files exported from the saved parts (here), placed where PX2 puts them.

    python docs/cad/KNOB-B-CAD/picture.py [draft]    -> docs/cards/KNOB-B-CAD_before_after.png"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[2]
sys.path.insert(0, str(R))
import numpy as np  # noqa: E402

from docs.dryfire.knob_look import picture as P  # noqa: E402

plt, part_mesh = P.plt, P.part_mesh
OWN = tuple(x for x in P.OWN if x != "M6x20")                # that one is the handle's own screw, in both
AT = json.loads((HERE / "check_after.json").read_text(encoding="utf-8"))["Load/Down"]["places"]


def placed(name, inst):
    a = np.array(AT[inst])
    r, t = a[:9].reshape(3, 3).T, a[9:]                          # SolidWorks: point = p.R + T, rows
    return P.step(HERE / name, [v for i in range(3) for v in (*r[i], t[i])])


def main():
    parts = [q["node"] for q in json.loads((R / f"data/meshes/{P.NOW}/parts.json").read_text(encoding="utf-8"))["parts"]]
    base = [(part_mesh(n, P.NOW), P.tint(n)) for n in parts if not n.startswith(OWN)]
    was = [(part_mesh(n, P.NOW), P.BAR if n.startswith("Tens") else P.ALU if n.startswith("CableKnob") else P.CORD if "Cable" in n else P.BLACK if "x" in n else P.ZINC) for n in parts if n.startswith(OWN)]
    now = [(placed("Tensioner.step", "A. Handles-1/Tensioner-1"), P.BAR)]
    for i in "12":
        now += [(placed("CableKnob.step", f"A. Handles-1/CableKnob-{i}"), P.ALU), (placed("M6x10_Countersunk.step", f"A. Handles-1/M6x10 Countersunk-{i}"), P.BLACK)]
    now += [(placed(f"LoadCable{s}_ext.step", f"A. Strings-1/LoadCable{s}_ext-1"), P.CORD) for s in "MP"]
    for k, m in (("before", was), ("after", now)):
        for q, _ in m:
            print(k, np.round(q.bounds, 2).ravel())
    f = 0.5 if P.DRAFT else 1.0
    big, side = (int(1000 * f), int(860 * f)), (int(1000 * f), int(560 * f))
    c0 = np.array([-190.5, 38.5, 15.0])
    cams = [("From above", [(-95.0, 175.0, 260.0), (-196.0, 13.0, 14.0), (0, 0, 1)], big, 1.9, False),
            ("From the side\n(limbs left out)", [tuple(c0 + [0, 200, 0]), tuple(c0), (0, 0, 1)], side, 19.0, True),
            ("From below", [(-120.0, 190.0, -190.0), (-193.0, 20.0, 12.0), (0, 0, 1)], big, 1.9, False)]
    fig = plt.figure(figsize=(14, 19), facecolor=P.BG)
    fig.text(0.53, 0.975, "Your CAD: the cable knobs", ha="center", va="center", fontsize=34, weight="bold", color=P.INK)
    for i, (title, sub, own) in enumerate((("Before", "big screw heads, cable drawn 1 mm too low", was), ("Now", "one flush screw from below, cable in its groove", now))):
        x0 = 0.07 + i * 0.465
        fig.text(x0 + 0.227, 0.94, title, ha="center", va="center", fontsize=29, weight="bold", color=P.INK)
        fig.text(x0 + 0.227, 0.917, sub, ha="center", va="center", fontsize=17, color=P.INK)
        for (name, cam, sz, zoom, flat), t, h in zip(cams, (0.90, 0.60, 0.41), (0.288, 0.188, 0.288)):
            ax = fig.add_axes([x0, t - h, 0.455, h])
            rest = base if not flat else [q for q in base if q[0].bounds[1][1] < 30]
            ax.imshow(P.shot(rest + own, cam, sz, zoom, flat))
            ax.set_axis_off()
            if not i:
                fig.text(0.035, t - h / 2, name, rotation=90, ha="center", va="center", fontsize=20, weight="bold", color=P.INK)
        for j, q in enumerate((("Above the arm: 12 mm", "Below the arm: 10 mm"), ("Above the arm: 4.5 mm", "Below the arm: 0"))[i]):
            fig.text(x0 + 0.227, 0.09 - j * 0.026, q, ha="center", va="center", fontsize=20, color=P.INK)
    fig.text(0.53, 0.022, "Drawn from the saved CAD files. Strength is by calculation, nothing tested.", ha="center", va="center", fontsize=15, color=P.INK)
    out = R / ("scratch/knob_b_cad/draft.png" if P.DRAFT else "docs/cards/KNOB-B-CAD_before_after.png")
    fig.savefig(out, dpi=60 if P.DRAFT else 85, facecolor=P.BG)
    print(out)


if __name__ == "__main__":
    main()
