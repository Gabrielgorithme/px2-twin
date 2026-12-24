"""DRYFIRE-SETTLE: why the older two models differ. The same dry fire (EA 313, damping 0.05, rigid supports) with the cam
forced to turn with the limb, and with the cam free. Reads the traces study.py leaves in scratch/settle; writes why.png.

    python -m docs.dryfire.settle.why"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
SCR = HERE.parents[2] / "scratch" / "settle"


def tied_cable(h: np.ndarray) -> np.ndarray:
    """The cable's pull with the cam tied, from the cam's moment balance (study.one's own sum, 0.12 ms mean)."""
    from docs.dryfire.settle.model import Bow, Opt
    from docs.dryfire.settle.study import OLD, case, path

    c = case("E37")
    b = Bow(c["ft"], Opt(split=OLD["split"]))
    y, f = path(c, b.describe(b.solve(b.guess(), b.held_nut())))
    return np.convolve(h[:, 7] - OLD["tie_phi"] * (h[:, 15] - np.interp(h[:, 14], y, f[0])) / 0.010621, np.ones(120) / 120, "same")


def main() -> None:
    fig, ax = plt.subplots(2, 2, figsize=(11, 6.4), sharex=True, sharey="row", height_ratios=(2, 1))
    for j, (f, title) in enumerate((("h_older_model's_ties", "Cam forced to turn with the limb (older model's assumption)"), ("h_base", "Cam free (this model)"))):
        h = np.load(SCR / f"{f}.npz")["h"]
        t = h[:, 0] * 1e3
        m = (t > 5.5) & (t < 7.6)
        ts = tied_cable(h) if j == 0 else h[:, 7]
        i = 4000 + ts[4000:-200].argmax()
        ax[0, j].plot(t[m], ts[m], color="#c2410c", label="cable at the knob")
        ax[0, j].plot(t[m], h[m, 9], color="#1d4ed8", label="string at the nock")
        ax[0, j].set_title(title, fontsize=10)
        ax[1, j].plot(t[m], np.degrees(h[m, 15]), color="#333333")
        ax[1, j].axhline(274.0, color="#999999", lw=0.8, ls="--")
        ax[1, j].set_xlabel("time after release, ms")
        print(title, "| cable peak %.0f N at %.2f ms, string there %.0f N" % (ts[i], t[i], h[i, 9]),
              "| cam angle max %.1f, least after it %.1f deg" % (np.degrees(h[m, 15]).max(), np.degrees(h[m, 15])[np.degrees(h[m, 15]).argmax():].min()))
    ax[0, 0].set_ylabel("force, N")
    ax[1, 0].set_ylabel("cam angle, deg\n(dashed: at rest)")
    ax[0, 0].legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(HERE / "why.png", dpi=110)


if __name__ == "__main__":
    main()
