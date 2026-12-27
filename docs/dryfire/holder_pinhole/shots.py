"""HOLDER-PINHOLE: 25 000 shots on the solved shots (results.json), holder and riser, and the riser's metal between the pin hole and the rear thread.

    python -m docs.dryfire.holder_pinhole.shots      -> shots.json
Each shot swings between "after" (2 % of the load left) and "fire"; the screws' pull is the steady part. Per node: amplitude = half the von Mises stress of the difference of the two tensors,
mean = von Mises of their half sum (counted as pulling everywhere: safe side). Goodman line through the tensile strength and the 0 -> max allowable at 25 000 cycles:
holder 264 MPa in 6061 (HOLDER-SHARE, assumed), holder in 7075 and riser 338 MPa (rule 24). Loads simulated; friction, preload, allowables assumed."""
import json
from pathlib import Path

import numpy as np

from docs.dryfire.clamp_bore.cycle import steps
from docs.dryfire.holder import model as M
from docs.dryfire.holder_pinhole.run import SHIFT
from tools.fe import ccx
from tools.fe.case import settings

HERE = Path(__file__).resolve().parent
LIM = {"holder": (0, 264.0, 310.0), "holder 7075": (0, 338.0, 529.0), "riser": (1, 338.0, 529.0)}         # body, 0 -> max allowable, tensile strength (the end of the model's yield curves)


def main():
    res, out = json.loads((HERE / "results.json").read_text(encoding="utf-8")), {}
    for a, r in res.items():
        d = settings()["cache"] / r["folder"]
        z = np.load(d / "mesh.npz")
        X, T, B = z["nodes"], z["tets"], z["body"]
        fr = [s["STRESS"] for s in steps(next(d.glob("*.frd")), len(X))]
        pin = -43.0 - SHIFT[a.split(":")[2]]
        row = {}
        ris = np.unique(T[B == 1])
        web = ris[(X[ris, 0] < pin - 5.2) & (X[ris, 0] > -52.0) & (X[ris, 1] < 3.4) & (X[ris, 1] > -1.5) & (X[ris, 2] < 2.0)]
        row["metal between pin hole and rear thread, worst MPa"] = float(ccx.von_mises(fr[1])[web].max())
        if a.startswith("shot"):
            amp, mean = ccx.von_mises(fr[1] - fr[2]) / 2, ccx.von_mises(0.5 * (fr[1] + fr[2]))
            for n, (b, s0, su) in LIM.items():
                if b == 0 and (n == "holder 7075") != a.endswith(":7075"):
                    continue
                sar = (s0 / 2) / (1 - s0 / 2 / su)                     # fully reversed strength that gives s0 at 0 -> max
                i = np.unique(T[B == b])
                if n == "riser":                                        # the glued thread edge is HOLDER-THREAD's, with real threads
                    i = i[~np.any([(np.hypot(X[i, 0] - x, X[i, 2]) < 2.6) for x in M.SCREWS.values() if x != M.SCREWS.get("middle")], axis=0)]
                u = amp[i] / sar + mean[i] / su
                k = i[np.argmax(u)]
                row[n] = dict(u=float(u.max()), at=X[k].round(2).tolist(), amplitude=float(amp[k]), mean=float(mean[k]), max_over_0_to_max=float(ccx.von_mises(fr[1])[i].max() / s0))
        out[a] = row
        print(a, json.dumps(row, default=float)[:700])
    (HERE / "shots.json").write_text(json.dumps(out, indent=1, default=lambda v: float(f"{float(v):.5g}")) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
