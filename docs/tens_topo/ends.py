"""TENS-TOPO: the not-round arm ends side by side, from above, with the knob on, and from below, for Gabriel to choose from.

    python -m docs.tens_topo.ends        -> docs/cards/TENS-TOPO_ends.png"""
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from docs.dryfire.knob_look import picture as Q  # noqa: E402
from docs.tens_topo import judge as J  # noqa: E402
from docs.tens_topo.picture import solid  # noqa: E402

COLS = (("tie", "Before: round"), ("drop", "A: drop"), ("facet", "B: cut corners"), ("horn", "C: swept forward"))


def main():
    at = (-205.0, 0.0, 16.0)
    top, flat, low = ((-120.0, 130.0, 300.0), (-204.9, 0.0, 400.0), (-120.0, 200.0, -260.0))
    knob = [(Q.step("CableKnob_B.step", [1, 0, 0, J.S[0], 0, 1, 0, s * J.S[1], 0, 0, 1, 19.0]), Q.ALU) for s in (1, -1)]
    knob += [q for s in (1, -1) for q in Q.cable(s, 16.6, 21.0, 23.5)[:1]]
    fig = plt.figure(figsize=(12, 9.4), facecolor=Q.BG)
    fig.text(0.5, 0.965, "Cable bar: arm ends that are not round", ha="center", va="center", fontsize=24, weight="bold", color=Q.INK)
    for i, (n, what) in enumerate(COLS):
        m = solid(n)
        fig.text((i + 0.5) / 4, 0.905, what, ha="center", fontsize=16, weight="bold", color=Q.INK)
        for k, (cam, up, more) in enumerate(((flat, (1, 0, 0), []), (top, (1, 0, 0), knob), (low, (1, 0, 0), []))):
            ax = fig.add_axes([i / 4 + 0.003, 0.61 - 0.285 * k, 0.244, 0.28])
            ax.imshow(Q.shot([(m, Q.BAR), *more], [cam, at, up], (760, 700), 56, flat=True))
            ax.axis("off")
    fig.text(0.5, 0.017, "From above, with the knob and cable on, from below. Shapes only: strength not solved yet.", ha="center", fontsize=12, color=Q.INK)
    out = J.REPO / "docs/cards/TENS-TOPO_ends.png"
    fig.savefig(out, dpi=100, facecolor=Q.BG)
    print(out)


if __name__ == "__main__":
    main()
