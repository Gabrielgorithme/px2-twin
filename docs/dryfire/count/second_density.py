"""DRYFIRE-COUNT: the cam's life on the finer mesh. The swing (what the fatigue feels) comes from the fine linear solves; what stays after the first
fire is the mid mesh's (cam_cycle mid:cyc:2) at the nearest node, because the fine elastic-plastic cycle was not solved. Same spots, same curves.

    python -m docs.dryfire.count.second_density      -> second_density.json"""
from __future__ import annotations

import json

import numpy as np

from docs.dryfire.count import cam_cycle as K
from docs.dryfire.count.life import HERE, LINEAR, damage, history, load, summary, vm


def main() -> None:
    ring, inp = load("ring.json"), load("life_in.json")["spots"]
    out = {"label": "swing: simulated, two densities; residual stress: one density"}
    M = {}
    for m, keys in LINEAR.items():
        c, s = (np.load(f"C:/PX2work/fe_cache/{k}/fields.npz") for k in keys)
        A = np.linalg.inv(np.array([[150.0, 5050.0], [2500.0, 2000.0]]))
        M[m] = (K.R.B_to_part(c["nodes"]), *(A[i, 0] * c["stress"] + A[i, 1] * s["stress"] for i in (0, 1)))
    stay = np.load("C:/PX2work/fe_cache/dryfire_count_mid_cyc_2/steps.npz")["stress"][-1]
    h = history(ring["dry fire, likely"])
    for name, (tp, ts) in {"string post neck": (3130, 130), "highest tension, string peak": (3130, 130), "hub foot, by the cable groove": (150, 5050), "cable post foot": (150, 5050)}.items():
        p = np.array(inp[name]["at_part"])
        row = {}
        for m, (X, a, b) in M.items():
            j = np.nonzero(np.linalg.norm(X - p, axis=1) < 0.6)[0]
            j = j[vm(a[j] * tp + b[j] * ts).argmax()]
            r0 = stay[np.linalg.norm(M["mid"][0] - X[j], axis=1).argmin()]
            S = r0 + h[:, 2:3] * a[j] + h[:, 1:2] * b[j]
            row[m] = dict(at_part=X[j].round(2).tolist(), elastic_vm_MPa=round(float(vm(a[j] * tp + b[j] * ts)), 1), **{k: {q: v for q, v in summary(damage(S, k)).items() if q != "by_curve"} for k in ("signed", "plane")})
        out[name] = row
        print(name, json.dumps(row))
    (HERE / "second_density.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
