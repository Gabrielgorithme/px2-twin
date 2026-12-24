"""SHOT-CORD: how much the knob's M6 screw really bends in a shot, read from TENSIONER-SLOT-CONTACT's stored contact solves.

    python -m docs.ballistics.cord.screw        writes screw.json (no new solve; reads the fe_cache)

The hand bound of docs/ballistics/free_tip/parts.py puts the whole cable pull on the screw at a 3.5 mm arm. In the contact model
(knob and nut clamped on the wing, friction 0.2 `assumed`) most of it goes through the clamped faces. Here: the bending moment
over 1 mm slices of the shank (volume means), as a vector, with the cable's pull minus the moment the tightening alone leaves. Half of that
change over the M6 thread's core section is the stress swing. Simulated, one density; the thread stands as a smooth 6.0 shank."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D3, LIM = 4.773, 256.0
W3 = np.pi * D3**3 / 32


def moments(f: dict, z: np.ndarray, k: np.ndarray) -> np.ndarray:
    """(tension N, Mx, My N mm) of the steel body in each slice of the shank."""
    X, T, body = f["nodes"], f["tets"], f["body"]
    P = X[T[:, :4]]
    vol = np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6
    q, sz = P.mean(1), f["stress"][T[:, :4]].mean(1)[:, 2]
    r = q[:, :2] - k
    m = (body == 2) & (np.hypot(*r.T) < 3.0)
    out = []
    for a, b in zip(z, z[1:]):
        i = m & (q[:, 2] > a) & (q[:, 2] < b)
        w = vol[i] / vol[i].sum() * np.pi * 9.0  # mean over the slice times the shank's section
        out.append([w @ sz[i], w @ (sz[i] * r[i, 1]), -(w @ (sz[i] * r[i, 0]))])
    return np.array(out)


def main() -> None:
    from docs.tens_resolve.slot_contact.cases import CASES, axis, case, increments
    from tools import fe

    z = np.arange(10.6, 18.7, 1.0)  # washer face 10.4 to the head's cone 18.7
    k = axis("seated")
    out: dict = {"note": __doc__, "z_mid_mm": (z[:-1] + 0.5).tolist(), "limit_MPa": LIM, "cases": {}}
    rec = json.loads((REPO / "docs/tens_resolve/slot_contact/results.json").read_text(encoding="utf-8"))
    M = {}
    for n in ("preload_low", "preload_high", "low_shot", "high_shot", "low_2700", "low_3005", "high_3005", "loose_h40"):
        c = case(f"TSLOT_{n}", **CASES[n])
        if fe.case_key(c) != rec[n]["key"]:
            raise SystemExit(f"{n}: the case no longer matches the stored solve")
        t, f = increments(fe.solve(c))[0 if n.startswith("loose") else -1]
        M[n] = moments(f, z, k)
    for n, base in (("low_shot", "preload_low"), ("high_shot", "preload_high"), ("low_2700", "preload_low"), ("low_3005", "preload_low"),
                    ("high_3005", "preload_high"), ("loose_h40", None)):
        ts = 1348.7 if n.startswith("loose") else CASES[n]["Ts"]
        d = M[n][:, 1:] - (M[base][:, 1:] if base else 0.0)
        dm = np.hypot(*d.T)
        i = int(dm.argmax())
        dt = float(M[n][i, 0] - (M[base][i, 0] if base else 0.0))
        s = 0.5 * (dm[i] / W3 + abs(dt) / (np.pi * D3**2 / 4))
        out["cases"][n] = dict(Ts_N=ts, change_of_moment_Nmm=dm.round(1).tolist(), worst_at_z_mm=float(z[i] + 0.5), swing_MPa=round(float(s), 1),
                               u=round(float(s / LIM), 3), hand_bound_MPa=round(0.5 * ts * 3.5 / W3, 1), clamp_N=round(float(M[n][:, 0].mean())))
        print(n, out["cases"][n])
    (HERE / "screw.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
