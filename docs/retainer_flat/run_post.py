"""Solve named cases of post.py on Winder and write what the handoff quotes to post_results.json.
python -m docs.retainer_flat.run_post kind:F:s:clamp[:root][:key=value,...] ..."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from docs.retainer_flat import post
from tools import fe
from tools.fe import ccx

OUT = Path(__file__).with_name("post_results.json")
_run = ccx.run_ccx


def run_ccx(inp, where="winder", timeout_s=3600.0, hint=None):      # these contact solves are short: tell the queue
    n = (hint or {}).get("n_nodes") or 1e5
    return _run(inp, where, timeout_s, {**(hint or {}), "expect_s": min(290.0, 200 * n / 6e4) if n < 9e4 else 700.0, "peak_gb": 3.5 * n / 1e5})


ccx.run_ccx = run_ccx


def read(r, kind):
    """Peak von Mises per place (MPa) and where, plus the force each pin takes and the web's peak."""
    f = r.fields()
    X, T, B, S = f["nodes"], f["tets"], f["body"], f["stress"]
    vm = ccx.von_mises(S)
    ids = [np.unique(T[B == b]) for b in range(int(B.max()) + 1)]
    p, w = ids[0], ids[1]
    rad = np.hypot(X[:, 0], X[:, 1])
    zone = {"root back": p[(X[p, 2] > 6.55) & (X[p, 2] < 12) & (X[p, 1] < 0)], "root front": p[(X[p, 2] > 6.55) & (X[p, 2] < 12) & (X[p, 1] >= 0) & (X[p, 1] < 9)],
            "post above": p[(X[p, 2] > 12) & (X[p, 2] < 30.5)], "seat": p[X[p, 2] >= 30.5], "flange below": p[(X[p, 2] <= 6.55) & (rad[p] > 2.6)], "web": w[rad[w] < 14]}
    if kind != "today":
        for i, (x, y) in enumerate(post.PINS):
            zone[f"flange pin hole {i}"] = p[(np.hypot(X[p, 0] - x, X[p, 1] - y) < 1.6) & (X[p, 2] < 6.45)]
            zone[f"web pin hole {i}"] = w[np.hypot(X[w, 0] - x, X[w, 1] - y) < 1.6]
            zone[f"pin {i}"] = ids[2 + i]
    return {k: [round(float(vm[i].max()), 1), X[i[vm[i].argmax()]].round(1).tolist(), round(float(S[i[vm[i].argmax()], 2]), 0)] for k, i in zone.items() if len(i)}


def one(spec):
    a = spec.split(":")
    kind, F, sc, clamp = a[0], float(a[1]), float(a[2]), float(a[3])
    root = float(a[4]) if len(a) > 4 and a[4] else 0.6
    geo = {}
    if len(a) > 5 and a[5]:
        for kv in a[5].split(","):
            k, v = kv.split("=")
            geo[k] = v == "1" if k == "flat" else float(v)
    c = post.case(kind, F, sc, clamp, root=root, h=1.0 if root > 0.5 else 0.8, **geo)
    r = fe.solve(c, quiet=True, timeout_s=2400)
    row = dict(key=r.key, zones=read(r, kind), nodes=int(r.fields()["nodes"].shape[0]), equilibrium=r.reaction_audit.get("equilibrium_ok"), warnings=r.warnings[:3])
    D = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    D[spec] = row
    OUT.write_text(json.dumps(D, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(spec, r.key, row["nodes"], json.dumps(row["zones"]), row["equilibrium"], row["warnings"], flush=True)


if __name__ == "__main__":
    for s in sys.argv[1:]:
        try:
            one(s)
        except Exception as e:  # noqa: BLE001
            print(s, "FAILED", type(e).__name__, str(e)[:400], flush=True)
