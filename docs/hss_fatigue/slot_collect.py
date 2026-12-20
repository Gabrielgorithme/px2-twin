"""HSS-FATIGUE: collect a finished slot-edge pass whose client stopped before tools/fe wrote result.json (the .frd /
.inp / .dat are in the cache folder), with tools/fe's own readers, and post it with slot_fe.side_post. No solve.

    python docs/hss_fatigue/slot_collect.py s600_h080   -> slot_fe.json cases[slot] (collected=true)
Labels: simulated (CalculiX).
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import slot_fe as SF  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe import ccx  # noqa: E402

CACHE = Path("C:/PX2work/fe_cache")


def read_inp(path: Path):
    nodes, tets, tb = [], [], []
    mode, body = None, None
    with open(path, "r", encoding="ascii", errors="replace") as f:
        for ln in f:
            if ln.startswith("*"):
                up = ln.upper()
                if up.startswith("*NODE,") and "NSET=NALL" in up:
                    mode = "node"
                elif up.startswith("*ELEMENT"):
                    mode, body = "elem", int(up.split("ELSET=B")[1].strip())
                else:
                    mode = None
                continue
            if mode == "node":
                p = ln.split(",")
                nodes.append((float(p[1]), float(p[2]), float(p[3])))
            elif mode == "elem":
                p = [int(v) for v in ln.split(",")[1:] if v.strip()]
                tets.append(p)
                tb.append(body)
    return np.asarray(nodes), np.asarray(tets, dtype=np.int64) - 1, np.asarray(tb, dtype=np.int8)


class Raw(dict):
    def __init__(self, flds: dict, meta: dict):
        super().__init__(meta)
        self._f = flds

    def fields(self):
        return self._f


def collect(slot: str) -> dict:
    shot, h, *v = SF.CASES[slot]
    c = SF.case(shot, h, *v)
    key = fe.case_key(c)
    d = CACHE / key
    job = c["name"]
    X, tets, tb = read_inp(d / f"{job}.inp")
    frd = ccx.read_frd(d / f"{job}.frd", len(X))
    S = frd["STRESS"]
    flds = dict(nodes=X, tets=tets, body=tb, stress=S, vm=ccx.von_mises(S), cpress=frd["CONTACT"][:, 3])
    del frd
    gc.collect()
    reac = ccx.read_reactions(d / f"{job}.dat")
    res = Raw(flds, dict(reactions=reac, reaction_audit={}))
    sides = SF.side_post(res, shot)
    body = np.full(len(X), -1)
    body[tets.ravel()] = np.repeat(tb, tets.shape[1])
    i = np.nonzero((body == 0) & np.isfinite(flds["vm"]))[0]
    j = i[int(np.argmax(flds["vm"][i]))]
    F = SF.HF.F_N["secant200"][shot]
    out = dict(name=job, key=key, shot_N=int(shot), F_block_N=F, h_edge=h, n_nodes=int(len(X)), collected=True,
               note="client stopped before result.json; collected from the finished .frd/.inp/.dat (slot_collect.py)",
               bar_peak_vm_MPa=round(float(flds["vm"][j]), 1), bar_peak_at_B=np.round(X[j], 3).tolist(), sides=sides)
    J = json.loads(SF.OUT.read_text(encoding="utf-8")) if SF.OUT.exists() else {"cases": {}}
    J.setdefault("cases", {})[slot] = out
    SF.OUT.write_text(json.dumps(J, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, default=str))
    return out


if __name__ == "__main__":
    for s in sys.argv[1:]:
        collect(s)
