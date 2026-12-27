"""HANDLE-GRIP: the folded lock was solved on the bones just before the R0.75 at the pocket's floor was added; the session that asked for it had moved on, so the
finished CalculiX files are read here straight from the cache -> fe.json. Any contact case whose client was gone can be read this way.
Run: python lock_read.py [key case name-in-fe.json]      (default: e80136d397bed1dd lock_folded lock_folded_free_to_turn_before_the_R0.75)"""
import json
import sys
from pathlib import Path

import numpy as np

import fe as G
from tools.fe import ccx

KEY, CASE, AS = sys.argv[1:4] if len(sys.argv) > 3 else ("e80136d397bed1dd", "lock_folded", "lock_folded_free_to_turn_before_the_R0.75")
D, NAME = Path("C:/PX2work/fe_cache") / KEY, f"gripa_{CASE}"


class Got(dict):
    def fields(self):
        return self


def main():
    X, T, B, on = [], [], [], None
    for ln in (D / f"{NAME}.inp").read_text().split("\n"):
        if ln.startswith("*"):
            on = "n" if ln.startswith("*NODE,") else int(ln.rsplit("=B", 1)[1]) if ln.startswith("*ELEMENT") else None
        elif on == "n":
            X.append(ln.split(",")[1:4])
        elif on is not None and ln:
            T.append(ln.split(",")[1:11])
            B.append(on)
    X, T = np.array(X, float), np.array(T, int) - 1
    f = ccx.read_frd(D / f"{NAME}.frd", len(X))
    q = Got(nodes=X, tets=T, body=np.array(B), vm=ccx.von_mises(f["STRESS"]))
    j = G.HERE / "fe.json"
    o = json.loads(j.read_text(encoding="utf-8"))
    o[AS] = {"key": D.name, "nodes": len(X), "max_disp_mm": round(float(np.linalg.norm(f["DISP"], axis=1).max()), 3), "parts": G.F.peaks(q, G.PART[CASE.split("_")[0]])}
    j.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(o[AS]))


if __name__ == "__main__":
    main()
