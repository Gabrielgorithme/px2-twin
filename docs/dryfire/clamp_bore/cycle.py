"""CLAMP-BORE: load, unload to 2 %, load again: what stays after one dry fire and what a second one adds.

tools/fe writes one load step; this takes the deck of a finished bore.py solve (same mesh, contacts, material), adds two steps and sends it
through tools/fe's own runner. 2 % of the load stays on so that the contact keeps the clamp in place.

    python -m docs.dryfire.clamp_bore.cycle <shape>:<mesh>[:r<end round>]     -> cycle.json
"""
from __future__ import annotations

import json
import sys

import numpy as np

from docs.dryfire.clamp_bore import bore as B
from docs.dryfire.clamp_bore import post as P
from docs.fe.crosscheck import bow_geom as BG
from tools import fe
from tools.fe import ccx
from tools.fe.case import settings
from tools.fe.memgate import wait_for_memory

OUT = B.HERE / "cycle.json"
LOW = 0.02


def deck(text):
    head, step = text.split("*STEP", 1)
    step = "*STEP" + step
    i = step.index("*CLOAD\n") + 7
    j = step.index("*", i)
    rows = [x.split(",") for x in step[i:j].strip().splitlines()]
    one = lambda k: step[:i] + "".join(f"{n},{d},{float(v) * k:.9g}\n" for n, d, v in rows) + step[j:]  # noqa: E731
    out = head
    for j_, k in enumerate((1.0, LOW, 1.0)):
        s = (one(k) if j_ == 0 else one(k).replace("\n0.1,1.0\n", "\n0.5,1.0\n")).replace("*NODE FILE\n", "*NODE FILE, FREQUENCY=1000\n").replace("*EL FILE\n", "*EL FILE, FREQUENCY=1000\n").replace("*CONTACT FILE\n", "*CONTACT FILE, FREQUENCY=1000\n")
        out += s
    return out


def steps(frd, n):
    """read_frd on each step's part of the result file (one output per step)."""
    raw = frd.read_bytes()
    cut, at = [], 0
    while True:
        k = raw.find(b" -4  DISP", at)
        if k < 0:
            break
        cut.append(k)
        at = k + 9
    out = []
    for a, b in zip(cut, cut[1:] + [len(raw)]):
        t = frd.with_name("part.frd")
        t.write_bytes(raw[a:b])
        out.append(ccx.read_frd(t, n))
        t.unlink()
    return out


def main():
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for a in sys.argv[1:]:
        q = a.split(":")
        r_end = next((float(x[1:]) for x in q[2:] if x[0] == "r"), 0.5)
        c = B.case(q[0], q[1], r_end)
        r = fe.load(fe.case_key(c, where=B.WHERE))
        w = settings()["cache"] / (r["key"] + "_cycle")
        w.mkdir(exist_ok=True)
        inp = w / (c["name"] + "_cyc.inp")
        src = settings()["cache"] / r["key"] / (c["name"] + ".inp")
        if not inp.with_suffix(".frd").exists():
            inp.write_text(deck(src.read_text(encoding="ascii")), encoding="ascii", newline="\n")
            wait_for_memory(B.PEAK_GB)
            print(ccx.run_ccx(inp, B.WHERE, 7000, hint={"n_nodes": r["n_nodes"], "nonlinear": True}), flush=True)
        f = r.fields()
        L = (f["nodes"] - BG.T_CLAMP) @ BG.R_CLAMP.T
        S = steps(inp.with_suffix(".frd"), len(L))
        assert len(S) == 3, len(S)
        rr = np.hypot(L[:, 0] - B.PX, L[:, 1] - B.PY)
        n = np.unique(f["tets"][f["body"] == 0])
        surf = n[(rr[n] < B.RB + 0.003) & (L[n, 2] < -8.49) & (L[n, 1] > -7.51)]
        row = dict(key=r["key"], label="simulated, one density", low_load=LOW)
        for nm, s in zip(("fire 1", "after 1", "fire 2"), S):
            g = dict(f, peeq=s["PE" if "PE" in s else "PEEQ"][:, :1].ravel(), stress=s["STRESS"], disp=s["DISP"])
            z = P.zone(g, L, 0, surf, P.CLAMP)
            m = P.move(g, L)
            row[nm] = dict(peeq_pct=max(x["peeq_pct"] for x in z["by_depth"]), **{k: v for k, v in z.items() if k != "by_depth"},
                           clamp_move=dict(mm=m[:3].round(4).tolist(), mrad=(1e3 * m[3:]).round(2).tolist()))
        d[a] = row
        OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print(a, json.dumps(row, default=float), flush=True)


if __name__ == "__main__":
    main()
