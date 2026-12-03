"""TRIG-03 rework 2: grid convergence of trig03_tip_root.py (audit standard D). The beam grid is halved twice
(1461 -> 2921 -> 5841 nodes over the insert) and the load sweep step halved (0.01 -> 0.005); root sagging moment,
largest unnotched bending and peel must hold in value. `assumed` model, `simulated` loads.

    python docs/trigger_v3/trig03_tip_root_convergence.py
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("tr", HERE / "trig03_tip_root.py")
tr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tr)


def resample(g, n):
    s = np.linspace(g["s"][0], g["s"][-1], n)
    return {**g, "s": s, "under": np.interp(s, g["s"], g["under"])}


def main():
    out = {}
    for f in ("trig03_optA4_params.json", "trig03_optA2_params.json"):
        g0 = tr.geometry(json.loads((HERE / f).read_text(encoding="utf-8")))
        Z = 6.6 * (g0["tb"] - g0["h"]) ** 2 / 6.0
        rows = []
        for n, step in ((1461, 0.01), (2921, 0.01), (5841, 0.01), (1461, 0.005)):
            g = resample(g0, n) if n != len(g0["s"]) else g0
            loads = np.arange(tr.SLIDE[0], tr.SLIDE[1] + 1e-9, step)
            for case, E_a, ln, fit in (("drawn", 3.0, 0.02, 0.0), ("no_wedge", 3.0, 0.02, 0.0), ("soft3", 2.0, 0.08, 0.02)):
                r = tr.solve(g, 956.0, loads, E_a, ln, fit, case)
                sig = r["M"] / (6.6 * r["t"][:, None] ** 2 / 6.0)
                rows.append({"n": n, "load_step": step, "case": case, "E_a": E_a, "line": ln, "fit": fit,
                             "root_sag_nom_MPa": round(float(r["M_root"].max()) / Z, 2),
                             "unnotched_max_MPa": round(float(max(sig.max(), -sig.min())), 1),
                             "peel_max_MPa": round(float(r["bond_tens"].max()), 2)})
                print(f, rows[-1])
        out[f] = rows
    (HERE / "trig03_tip_root_convergence.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8",
                                                           newline="\n")


if __name__ == "__main__":
    main()
