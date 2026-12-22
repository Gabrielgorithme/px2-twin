"""CAM-STRONGER: are the cords' loads put on with the right out-of-plane moment? Reads the *CLOAD cards of solved decks
(tools/fe cache), splits them by groove, and gives each groove's force and its moment about the point where the cord's
centre plane says it should act (string z +2.1, cable z -2.1): that moment must be ~0 in x and y. Part frame, N, N mm.
  python docs/cam_stronger/load_check.py name=key ...
"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from docs.fe.cam.cam_geom import B_to_part, R_PART_TO_B  # noqa: E402

H1, POST = np.array([-8.1149, 21.3320]), np.array([12.5805, 8.5594])


def cload(key):
    return read(glob.glob(f"C:/PX2work/fe_cache/{key}/*.inp")[0])


def read(p):
    N, F, mode = {}, {}, None
    for ln in open(p, encoding="utf-8"):
        if ln[0] == "*":
            u = ln.upper()
            mode = "n" if u.startswith("*NODE") and "PRINT" not in u and "FILE" not in u else "c" if u.startswith("*CLOAD") else None
        elif mode == "n":
            a = ln.split(",")
            N[int(a[0])] = [float(v) for v in a[1:4]]
        elif mode == "c":
            a = ln.split(",")
            F.setdefault(int(a[0]), [0.0] * 3)[int(a[1]) - 1] += float(a[2])
    i = list(F)
    return B_to_part(np.array([N[j] for j in i])), np.array([F[j] for j in i]) @ R_PART_TO_B.T


def groups(X, f):
    d1, dp, da = np.hypot(*(X[:, :2] - H1).T), np.hypot(*(X[:, :2] - POST).T), np.hypot(X[:, 0], X[:, 1])
    low = X[:, 2] < 0
    g = {"hook cable": low & (d1 < 8.3), "hub cable": low & (da < 11.3) & (d1 >= 8.3), "post string": ~low & (dp < 4.3)}
    g["string track"] = ~low & ~g["post string"]
    out = {}
    for k, m in g.items():
        z0 = -2.1 if "cable" in k else 2.1
        P = np.zeros(3) + [0, 0, z0]
        M = np.cross(X[m] - P, f[m]).sum(0)
        out[k] = dict(n=int(m.sum()), F_N=f[m].sum(0).round(1).tolist(), Mxy_error_Nmm=M[:2].round(0).tolist(),
                      z_force_abs_sum_N=round(float(np.abs(f[m][:, 2]).sum()), 1))
    out["total"] = dict(F_N=f.sum(0).round(1).tolist(), Mxy_error_Nmm=np.sum([v["Mxy_error_Nmm"] for v in out.values()], axis=0).tolist())
    return out


if __name__ == "__main__":
    p = Path(__file__).with_name("load_check.json")
    res = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    for a in sys.argv[1:]:
        n, k = a.split("=")
        res[n] = dict(key=k, **groups(*cload(k)))
        print(n, {q: v["Mxy_error_Nmm"] for q, v in res[n].items() if q != "key"}, "|Fz| hook", res[n]["hook cable"]["z_force_abs_sum_N"])
    p.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
