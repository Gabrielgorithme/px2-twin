"""LEVER-MAGNET: the middle plate when the lever lands on its lower edge, today and with the strip's pocket. Load 1000 N up on one plate, 7075-T6.

    python docs/cad/LEVER-MAGNET/landing.py solve   -> landing.json    (tools/fe on Winder, cached; simulated)

Two bounds for where the force goes, as in the work done ahead (run.py there):
  front  the plate is held at its own screw and pin holes, front ones included: most of the force passes the front curved slot
  rear   held only in a band 11 mm behind the pocket: all of it passes the pocket
The pocket's floor corner has R0.1 (a flat 2 mm cutter's worn corner, assumed); the edges at its mouth are sharp."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
from tools import fe  # noqa: E402

import shape as S  # noqa: E402

ZONES = {
    "pocket": lambda X: (X[:, 0] > -13.4) & (X[:, 0] < -7.6) & (X[:, 2] > 2.0) & (X[:, 2] < 4.52) & (X[:, 1] < 4.9) & (np.hypot(X[:, 0] + 6.4, X[:, 2] - 6.7) > 2.3),
    "curved slot, edge above the pocket": lambda X: (np.hypot(X[:, 0] + 6.4, X[:, 2] - 6.7) < 2.3) & (X[:, 2] < 6.5) & (X[:, 2] > 4.0),
    "curved slot, bottom end": lambda X: (X[:, 2] < -3) & (X[:, 0] > -1.4) & (X[:, 0] < 8),
    "rear slot, front end": lambda X: (X[:, 0] < -13.5) & (X[:, 0] > -18) & (X[:, 2] > 2.8) & (X[:, 2] < 9.2),
}


def case(new, k, load):
    (x0, x1), (z0, z1), d = S.POCKET["x"], S.POCKET["z"], S.POCKET["depth"]
    f = [f"{0.55 * k}+0.22*Max(0,Sqrt((x+9.5)^2+(z-2.5)^2)-5.0)", f"{1.0 * k}+0.3*Max(0,Sqrt((x-10)^2+(z-9)^2)-11)", f"{0.3 * k}+0.25*Max(0,Sqrt((x-2.6)^2+(z+6.8)^2)-1.5)",
         f"{0.3 * k}+0.25*Max(0,Sqrt((x+14.8)^2+(z-8.4)^2)-1.5)", f"{0.3 * k}+0.25*Max(0,Sqrt((x+7.5)^2+(z-4.9)^2)-1.5)"]
    if new:
        f.append(f"{0.11 * k}+0.25*Max(0,Sqrt(Max(0,Abs(x-({(x0 + x1) / 2}))-{(x1 - x0) / 2})^2+Max(0,Abs(z-({(z0 + z1) / 2}))-{(z1 - z0) / 2})^2+Max(0,y-{3.5 + d})^2)-0.3)")
    if load == "front":
        hold = [fe.fix([{"cyl": [[x, 0.0, z], [0.0, 1.0, 0.0], 1.513], "tol": 0.12, "centroid": True} for x, z in ((-229.9, 6.0), (-215.9, 6.0), (-195.4, 9.6), (-186.0, 16.0))]),
                fe.fix([{"cyl": [[x, 0.0, z], [0.0, 1.0, 0.0], 1.58], "tol": 0.15, "centroid": True} for x, z in ((10.29, 18.0), (9.5, 0.99))])]
    else:
        hold = [fe.fix(fe.box([-28, 3, -1], [-22, 8, 24]))]
    touch = {"box": [[-7.71, 4.49, -0.01], [-6.29, 7.51, 0.01]], "normal": [0, 0, -1.0], "tol": 0.02, "centroid": True}
    return dict(name=f"lm_{'new' if new else 'old'}_{load}_{k:g}".replace(".", "p"), geometry={"py": "shape:plate", "args": {"with_pocket": new}, "cache_tag": "lm_obround_1"},
                material="7075-T6", fix=hold, loads=[fe.force(touch, [0, 0, 1000.0])], h=4.0, fields=f, converge=False, mesh_threads=2, second_order_linear=1, high_order_optimize=0,
                peak_in={"box": [[-16, 3, -1], [-4, 8, 9]]})


def read(r):
    f = r.fields()
    X, v = np.asarray(f["nodes"]), np.asarray(f["vm"])
    out = {}
    for n, z in ZONES.items():
        i = np.flatnonzero(z(X))
        j = i[v[i].argmax()]
        out[n] = [round(float(v[j]), 1), X[j].round(2).tolist()]
    return out


def main():
    o = dict(label="simulated, MPa per 1000 N on one plate", runs={})
    for k in (1.0, 0.65):
        for load in ("rear", "front"):
            for new in (True, False):
                r = fe.solve(case(new, k, load), quiet=True, timeout_s=5400)
                o["runs"][f"{'new' if new else 'today'}, {load}, mesh {k:g}"] = dict(key=r["key"], nodes=r["n_nodes"], balance_pct=r["reaction_audit"]["equilibrium_error_pct"], zones=read(r))
                print(new, k, load, o["runs"][f"{'new' if new else 'today'}, {load}, mesh {k:g}"], flush=True)
                (HERE / "landing.json").write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
