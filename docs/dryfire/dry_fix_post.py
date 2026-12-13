"""DRY-FIX: read the equivalent plastic strain (CalculiX frd block "PE") of every elastic-plastic solve in
dry_fix_fe.json / dry_fix_clamp.json from the FE cache, by region, and write dry_fix_peeq.json.

(tools/fe read PEEQ only under the name "PEEQ"; CalculiX names the block "PE", so cached results carry no max_peeq.
tools/fe/api.py now accepts both; the solves done before that fix are read here.)

  python docs/dryfire/dry_fix_post.py
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from tools import fe  # noqa: E402
from tools.fe.ccx import read_frd  # noqa: E402
from docs.fe.crosscheck import fe_bow as FB  # noqa: E402
from docs.fe.crosscheck import bow_geom as BG  # noqa: E402

OUT = HERE / "dry_fix_peeq.json"


def frd_pe(key: str):
    r = fe.load(key)
    d = Path(r["dir"])
    frds = sorted(d.glob("*.frd"), key=lambda p: p.stat().st_mtime)
    if not frds:
        return r, None
    f = r.fields()
    n = len(f["nodes"])
    frd = read_frd(frds[-1], n)
    pe = frd.get("PE", frd.get("PEEQ"))
    return r, (f, None if pe is None else pe[:, 0])


def zone(X, pe, m, thr=0.002):
    j = int(np.argmax(np.where(m, pe, -1.0)))
    mz = m & (pe > thr)
    return dict(peeq_max=round(float(pe[j]), 5), at=[round(float(v), 2) for v in X[j]],
                n_nodes_gt_0p2pct=int(mz.sum()),
                extent_mm=round(float(np.max(np.linalg.norm(X[mz] - X[j], axis=1))) if mz.any() else 0.0, 2))


def main():
    out = {}
    tens = json.loads((HERE / "dry_fix_fe.json").read_text(encoding="utf-8")) if (HERE / "dry_fix_fe.json").exists() else {}
    for slot, e in tens.items():
        if e.get("status") != "ok":
            continue
        r, got = frd_pe(e["key"])
        if got is None or got[1] is None:
            out[slot] = dict(note="no PE block (linear solve)")
            continue
        f, pe = got
        X = f["nodes"]
        if slot.startswith("tens"):
            knob = FB.KB if "_b_" in slot else FB.KC
            rk = np.hypot(X[:, 0] - knob[0], X[:, 1] - knob[1])
            regs = {"root": (X[:, 0] > -220.5) & (X[:, 0] < -196.5) & (X[:, 1] > 10.65) & (X[:, 1] < 21.0) & (rk > 4.5),
                    "wing": (X[:, 1] >= 21.0) & (rk > 4.5), "bearing_zone": rk <= 4.5}
        else:
            regs = {"whole_cam": np.ones(len(X), bool)}
        out[slot] = {k: zone(X, pe, m) for k, m in regs.items() if m.any()}
        print(slot, json.dumps(out[slot]), flush=True)
        del f, pe
        gc.collect()
    clamp = json.loads((HERE / "dry_fix_clamp.json").read_text(encoding="utf-8")) if (HERE / "dry_fix_clamp.json").exists() else {}
    for slot, e in clamp.items():
        if e.get("status") != "ok":
            continue
        r, got = frd_pe(e["key"])
        if got is None or got[1] is None:
            continue
        f, pe = got
        X = f["nodes"]
        body = f["body"]
        m0 = np.zeros(len(X), bool)
        m0[np.unique(f["tets"][body == 0])] = True
        loc = (X - BG.T_CLAMP) @ BG.R_CLAMP.T
        regs = {"clamp_body": m0,
                "blind_corner_1p5mm": m0 & (np.linalg.norm(loc - np.array([12.1, -5.3, -9.0]), axis=1) < 1.5),
                "wall": m0 & (loc[:, 0] > 4.0) & (loc[:, 0] < 20.0) & (loc[:, 1] > -5.6) & (loc[:, 1] < -2.5)
                & (loc[:, 2] > -7.0) & (loc[:, 2] < 14.8)}
        out[slot] = {k: zone(loc, pe, m) for k, m in regs.items() if m.any()}
        print(slot, json.dumps(out[slot]), flush=True)
        del f, pe
        gc.collect()
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
