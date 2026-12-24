"""DRYFIRE-SETTLE: why the older two models differ. The same dry fire (EA 313, damping 0.05, rigid supports) four ways: the two
changes the older model makes (cam tied to the limb; the cable's stretch lent to the string), alone and together. At the
cable's peak the cam's moment balance is split into the string's share and the cam's own inertia. Reads the traces study.py
leaves in scratch/settle; writes why.png and why.json.

    python -m docs.dryfire.settle.why        (numba on PYTHONPATH, see README)"""

import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
SCR = HERE.parents[2] / "scratch" / "settle"
ARM, INERTIA = 0.010621, 6.57e-6  # cable's arm on the cam at rest, m; cam's inertia, kg m2
SHOWN = {"base": "Real cords, cam free\n(this model)", "soft string, cam free": "String softened only,\ncam free",
         "cam tied, real cords": "Cam tied to the limb only,\nreal cords", "cam tied, soft string": "Both\n(older model's assumptions)"}
STEPS = [f"cam free, {f} of the cable's stretch in the string" for f in ("50%", "80%", "95%")]


def mean(a: np.ndarray) -> np.ndarray:
    return np.convolve(a, np.ones(120) / 120, "same")  # 0.12 ms


def cable(name: str, h: np.ndarray) -> np.ndarray:
    """The cable's pull; with the cam tied, from the cam's moment balance (study.one's own sum)."""
    from docs.dryfire.settle.model import Bow, Opt
    from docs.dryfire.settle.study import SEPARATE, case, path

    kw = SEPARATE.get(name, {})
    if not kw.get("tie_phi"):
        return h[:, 7]
    c = case("E37")
    b = Bow(c["ft"], Opt(**{k: v for k, v in kw.items() if k == "split"}))
    y, f = path(c, b.describe(b.solve(b.guess(), b.held_nut())))
    return mean(h[:, 7] - kw["tie_phi"] * (h[:, 15] - np.interp(h[:, 14], y, f[0])) / ARM)


def main() -> None:
    fig, ax = plt.subplots(2, 4, figsize=(15, 6.4), sharex=True, sharey="row", height_ratios=(2, 1))
    out = {}
    for j, name in enumerate([*SHOWN, *STEPS]):
        h = np.load(SCR / ("h_" + re.sub(r"[^A-Za-z0-9.]+", "_", name) + ".npz"))["h"].astype(float)
        t, deg = h[:, 0] * 1e3, np.degrees(h[:, 15])
        ts = cable(name, h)
        i = 4000 + int(ts[4000:-200].argmax())
        dt = h[1, 0] - h[0, 0]
        alpha = mean(np.gradient(np.gradient(mean(h[:, 15]), dt), dt))
        near = (t > 6.0) & (t < 7.0)
        top = int(np.flatnonzero(near)[deg[near].argmax()])
        out[name] = dict(cable_N=round(float(ts[i])), t_ms=round(float(t[i]), 2), string_then_N=round(float(mean(h[:, 18])[i])),
                         cam_inertia_on_cable_N=round(float(INERTIA * alpha[i] / ARM)), cam_max_deg=round(float(deg[top]), 1),
                         cam_swings_back_deg=round(float(deg[top] - deg[top:i + 1].min()), 1) if i > top else 0.0)
        print(name, out[name])
        if j < 4:
            m = (t > 5.5) & (t < 7.6)
            ax[0, j].plot(t[m], ts[m], color="#c2410c", label="cable")
            ax[0, j].plot(t[m], h[m, 9], color="#1d4ed8", label="string at the nock")
            ax[0, j].set_title(f"{SHOWN[name]}\ncable {ts[i]:.0f} N", fontsize=10)
            ax[1, j].plot(t[m], deg[m], color="#333333")
            ax[1, j].axhline(274.0, color="#999999", lw=0.8, ls="--")
            ax[1, j].set_xlabel("time after release, ms")
    ax[0, 0].set_ylabel("force, N")
    ax[1, 0].set_ylabel("cam angle, deg\n(dashed: at rest)")
    ax[0, 0].legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(HERE / "why.png", dpi=90)
    (HERE / "why.json").write_text(json.dumps(dict(note=__doc__, runs=out), indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
