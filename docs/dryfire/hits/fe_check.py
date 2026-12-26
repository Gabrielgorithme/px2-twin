"""DRYFIRE-HITS: solid FE (CalculiX, tools/fe) of OutPlateV2's top strip under one still load, to see what the slot's corner adds to the
beam's stress. Ratio = highest von Mises near the beam's worst place / beam bending stress there under the same load. -> fe_check.json

    python -m docs.dryfire.hits.fe_check

rail    OutPlateV2, 100 N down on the top edge at x -100, the plate held behind x -170 and ahead of x -4.
The bolt guide was tried too; its export's many small facets did not mesh in 8 minutes, so it stays on the beam.
Meshes px2_2026-12-25. Simulated, two densities (tools/fe refines at the peak)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from docs.dryfire.hits import behind, parts
from tools import fe

HERE = Path(__file__).resolve().parent


def beam_still(b: parts.Beam, x: float, F: float) -> tuple[np.ndarray, np.ndarray]:
    """Bending stress along the beam under a still push F down at x, MPa."""
    i = 2 * int(np.abs(b.x - x * 1e-3).argmin())
    K = np.diag(b.w2) + 5e7 * sum(np.outer(b.V[j], b.V[j]) for j in b.lug) if b.lug else np.diag(b.w2)
    q = np.linalg.solve(K, -F * b.V[i])
    return (b.x[1:] + b.x[:-1]) / 2 * 1e3, np.abs(b.B @ q) * 1e-6


def cases() -> dict:
    out = {}
    out["rail"] = dict(name="dfh_rail", geometry={"part": "SliderBody_OutPlateV2#1"}, material="7075-T6",
                                  fix=[fe.fix(fe.box([-260, 10, -12], [-171, 13, 26])), fe.fix(fe.box([-3, 10, -12], [15, 13, 26]))],
                                  loads=[fe.force({"box": [[-110, 10, 22.9], [-90, 13, 23.1]], "normal": [0, 0, 1], "centroid": True}, [0, 0, -100.0])],
                                  peak_in={"box": [[-168, 10, 18], [-158, 13, 23.5]]})
    return out


if __name__ == "__main__":
    sc = behind.scene()
    beams = {"rail": (parts.Beam(behind.part(sc, "SliderBody_OutPlateV2#1"), -182, 2, parts.AL7, hold=(-182, 2)), -100, (-168, -158))}
    out = {}
    for n, c in cases().items():
        r = fe.solve(c, where="local")  # 15 000 nodes; Winder had a queue
        b, x, zone = beams[n.split("_")[0]]
        xs, s = beam_still(b, x, 100.0)
        k = (xs > zone[0]) & (xs < zone[1])
        out[n] = dict(fe_key=getattr(r, "key", None), converged=bool(r.converged), peak_MPa=round(float(r.peak_vm), 1), at=[round(float(q), 2) for q in r.peak_at], beam_MPa=round(float(s[k].max()), 1), beam_highest_MPa=round(float(s.max()), 1), beam_highest_x=round(float(xs[s.argmax()]), 1))
        print(n, out[n], flush=True)
        (HERE / "fe_check.json").write_text(json.dumps(dict(label="simulated, still 100 N", cases=out), indent=1) + "\n", encoding="utf-8", newline="\n")
