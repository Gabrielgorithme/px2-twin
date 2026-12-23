"""CAM-DRYPROOF step 2: every place over u 0.8 on today's cam in a dry fire (3481 N), ranked, with the lever it follows, and what the best
cam reads within 1.2 mm of it (read from the cached solves; one coarse density for today's cam).   python -m docs.cam_dryproof.spots  -> spots.md
"""
import json
from pathlib import Path

import numpy as np

from docs.cam_stronger import run_fe as R
from docs.fe.cam.cam_geom import B_to_part
from tools.fe.case import settings

HERE = Path(__file__).resolve().parent


def load(key):
    with np.load(settings()["cache"] / key / "fields.npz") as z:
        X, vm = B_to_part(z["nodes"]), z["vm"] / 460
    return X, np.where(R.strip(X), 0, vm)


def lever(p):
    x, y, z = p
    r = np.hypot(x - 12.5805, y - 8.5594)
    if r < 5.2 and z > 0.0:
        return "string post groove (frozen track): none on this shape" if r < 3.75 and z > 0.75 else "post foot: wider arm outline under it"
    if y < -13:
        return "rim beside a lightening window: smaller window"
    if y < -3:
        return "pocket under the hub: fill it (local pad)"
    if z < -0.55 and y < 13:
        return "hub step at the cable groove: rib with a larger round (local pad)"
    if y > 8 and x < 6:
        return "plate between hub and cable post: wider plate, full-height wall (plate thickness)"
    return "arm outline: wider arm"


if __name__ == "__main__":
    fe = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))
    X, vm = load(fe["today_dry_scr"]["key"])
    Xb, vb = load(fe["d12_own_mid"]["key"])
    L = ["# Today's cam in a dry fire (3481 N): every place over u 0.8 (simulated, linear, one coarse density)", "",
         "u = von Mises / 460 MPa; places at least 1.2 mm apart. Last column: best cam d12 at its own load, highest within 1.2 mm.", "",
         "| # | place, part frame (mm) | u today | follows | u on d12 |", "|---|---|---|---|---|"]
    n = 0
    while vm.max() > 0.8:
        n += 1
        j = int(vm.argmax())
        near = np.linalg.norm(Xb - X[j], axis=1) < 1.2
        L.append(f"| {n} | ({', '.join(f'{v:.1f}' for v in X[j])}) | {vm[j]:.2f} | {lever(X[j])} | {vb[near].max():.2f} |" if near.any() else f"| {n} | {X[j].round(1)} | {vm[j]:.2f} | {lever(X[j])} | - |")
        vm[np.linalg.norm(X - X[j], axis=1) < 1.2] = 0
    (HERE / "spots.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L))
