"""SEAR-BACKER: collect SEAR-MARGIN's 408 N backer solve (key 29c80034f662362b) without relaunching it.

The solve (docs/sear_margin/fe/hss_fe.py slot secant200_408, FE-PLATES-1219 backer.py @55704412 lineage) ran its three
mesh passes on Winder; the third (finest, 170 841 nodes) finished at 08:44 on 12-20 and its .frd/.inp/.dat came back
to C:/PX2work/fe_cache/29c80034f662362b, but the client had stopped, so tools/fe never wrote result.json. This reads that
finished pass with tools/fe's own readers (ccx.read_frd, ccx.von_mises, ccx.read_reactions): peak von Mises per body,
the bar's mid-span peak, the MidPlateV2 slot-edge peaks, and the reaction balance. The first two passes were tidied
away: their peaks are not available (the 600 N case of the same mesh recipe gives the convergence, key 82eac70acb655e4d).

    python docs/sear_backer/fe_collect_408.py  -> docs/sear_backer/fe_408.json
Labels: simulated (CalculiX, finest pass only).
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
from tools.fe import ccx  # noqa: E402

KEY = "29c80034f662362b"
JOB = "searmargin_hss2x4_secant200_408"
D = Path("C:/PX2work/fe_cache") / KEY
F_N, LOAD_DIR = 866.1, np.array([-0.766, 0.0, -0.643])
LIMIT_BAR, LIMIT_PLATE = 743.0, 369.8


def read_inp(path: Path):
    nodes, body_of_elem_nodes = [], {}
    mode, body = None, None
    with open(path, "r", encoding="ascii", errors="replace") as f:
        for ln in f:
            if ln.startswith("*"):
                up = ln.upper()
                if up.startswith("*NODE,") and "NSET=NALL" in up:
                    mode = "node"
                elif up.startswith("*ELEMENT"):
                    mode, body = "elem", int(up.split("ELSET=B")[1].strip())
                    body_of_elem_nodes.setdefault(body, [])
                else:
                    mode = None
                continue
            if mode == "node":
                p = ln.split(",")
                nodes.append((float(p[1]), float(p[2]), float(p[3])))
            elif mode == "elem":
                p = [int(v) for v in ln.split(",")[1:] if v.strip()]
                body_of_elem_nodes[body].extend(p)
    X = np.asarray(nodes)
    body = np.full(len(X), -1)
    for b, ids in body_of_elem_nodes.items():
        body[np.asarray(ids) - 1] = b
    return X, body


def main() -> dict:
    X, body = read_inp(D / f"{JOB}.inp")
    frd = ccx.read_frd(D / f"{JOB}.frd", len(X))
    vm = ccx.von_mises(frd["STRESS"])
    del frd
    gc.collect()
    out = {"_labels": __doc__.split("Labels: ")[1].strip(), "key": KEY, "job": JOB, "n_nodes": int(len(X)),
           "F_N": F_N, "limit_bar_MPa": LIMIT_BAR, "limit_plate_MPa": LIMIT_PLATE, "bodies": {}}
    for b, nm in ((0, "bar"), (1, "plate_plus"), (2, "plate_minus")):
        i = np.nonzero((body == b) & np.isfinite(vm))[0]
        j = i[int(np.argmax(vm[i]))]
        out["bodies"][nm] = dict(vm_MPa=round(float(vm[j]), 1), at_B=np.round(X[j], 3).tolist())
    i = np.nonzero((body == 0) & (np.abs(X[:, 1]) <= 4.5) & np.isfinite(vm))[0]
    j = i[int(np.argmax(vm[i]))]
    out["bar_midspan_abs_y_le_4.5"] = dict(vm_MPa=round(float(vm[j]), 1), at_B=np.round(X[j], 3).tolist())
    out["u_bar"] = round(out["bodies"]["bar"]["vm_MPa"] / LIMIT_BAR, 4)
    reac = ccx.read_reactions(D / f"{JOB}.dat")
    if "FIXALL" in reac:
        R = np.asarray(reac["FIXALL"], float)
        Fa = F_N * LOAD_DIR
        out["reaction_FIXALL_N"] = np.round(R, 2).tolist()
        out["applied_N"] = np.round(Fa, 2).tolist()
        out["balance_error_pct"] = round(float(np.linalg.norm(R + Fa) / np.linalg.norm(Fa) * 100), 3)
    (HERE / "fe_408.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
