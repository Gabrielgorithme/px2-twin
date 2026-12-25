"""HOLDER-SLIP: every spot of the holder above u 0.80, so none is missed: the whole holder's nodes, grouped in 1.2 mm balls, worst first.
"free" = off every face that touches a screw or the riser; "contact" = within 0.02 mm of one (hole walls, floors under the heads, joint face).

    python -m docs.dryfire.holder.scan <case> ...     cases as in results.json -> scan.json"""
import json
import sys

import numpy as np

from docs.dryfire.clamp_bore.cycle import steps as frd_steps
from docs.dryfire.holder import model as M
from docs.dryfire.holder import variants as V
from tools.fe import ccx

OUT = M.HERE / "scan.json"


def main():
    R = json.loads((M.HERE / "results.json").read_text(encoding="utf-8"))
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for k in sys.argv[1:]:
        q = k.split(":")
        M.SCREWS["rear"] = V.REAR
        M.SEATS.update({n: M.SEAT for n in M.SEATS})
        if len(q) > 4:
            V.VARIANTS[q[4]].get("prepare", lambda: None)()
        sy = 460.0 if q[-1] == "m7" else 276.0
        d, inp, mesh = M.saved(R[k]["folder"], "HS_" + k.replace(":", "_").replace(".", ""))
        s = frd_steps(inp.with_suffix(".frd"), len(mesh.nodes))[1]                # after the preload step: full load
        X, vm, pe = mesh.nodes, ccx.von_mises(s["STRESS"]), s["PE" if "PE" in s else "PEEQ"][:, 0]
        h = np.unique(mesh.tets[mesh.body == 0])
        touch = np.abs(X[:, 1] - M.JOINT) < 0.02
        for n, x in M.SCREWS.items():
            r = np.hypot(X[:, 0] - x, X[:, 2])
            touch |= (np.abs(r - M.R_HOLE) < 0.02) | ((np.abs(X[:, 1] - M.SEATS[n]) < 0.02) & (r < M.R_HEAD + 0.02))
        left, rows = h[np.argsort(-vm[h])], []
        while len(left) and vm[left[0]] > 0.80 * sy:
            i, near = left[0], np.linalg.norm(X[h] - X[left[0]], axis=1) < 1.2
            j = h[near][np.argmax(pe[h[near]])]
            rows.append(dict(at=X[i].round(2).tolist(), MPa=round(float(vm[i])), u=round(float(vm[i]) / sy, 2), strain_pct=round(100 * float(max(pe[j], 0)), 3),
                             face="contact" if touch[i] else "free", stress=s["STRESS"][i].round(0).tolist()))
            left = left[np.linalg.norm(X[left] - X[i], axis=1) >= 1.2]
        out[k] = rows
        print(k, *rows, sep="\n   ")
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
