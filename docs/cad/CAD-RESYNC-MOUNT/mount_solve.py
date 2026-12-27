"""CAD-RESYNC-MOUNT: the mount at the shot's and the latched cable load, for the twin's stress pictures. The model is MOUNT-TAKEUP's hole_small as it is
(the CAD's plain hole, knob of groove floor D15.0, 9.2 kN of clamp, friction 0.35 assumed); only the cable load differs. 5050 N is its own solve.

    python docs/cad/CAD-RESYNC-MOUNT/mount_solve.py shot|latched      -> mount_solve.json     (Winder, 10 to 30 min; cached)
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from docs.dryfire.parts import drawn as DR  # noqa: E402
from docs.dryfire.parts import geom as G  # noqa: E402
from docs.dryfire.parts import takeup as U  # noqa: E402
from docs.dryfire.parts import tens as T  # noqa: E402
from tools import fe  # noqa: E402

OUT = HERE / "mount_solve.json"
LOADS = {"shot": (1415.75, None), "latched": (579.64, (0.904, 0.427)), "dry": (5050.0, None)}      # cable N (SHOT-CORD's design shot; bow_old_new.json; settled dry fire), pull direction


def case(n):
    Ts, d = LOADS[n]
    c = U.case("hole_small")
    for ld in c["loads"]:
        ld["pressure"] = ld["pressure"] * (Ts / 5050.0)
        if d:                                                    # the eye turned round the knob to the latched pull
            with DR.at("hole"):
                K = G.F + T.GAP * T.D + (U.CASES["hole_small"]["bore"] - T.M8["RS"]) * T.D
            a = np.arctan2(d[1], d[0]) - np.arctan2(T.D[1], T.D[0])
            R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
            for s in ld["on"]:
                s["ball"][:2] = (K + R @ (np.array(s["ball"][:2]) - K)).tolist()
    return c if n == "dry" else dict(c, name="CRM_" + n)


def main(n):
    r = fe.solve(case(n), where="winder", timeout_s=7200, quiet=True)
    f = r.fields()
    out = {"key": r["key"], "Ts_N": LOADS[n][0], "reactions": r["reactions"], "warnings": r["warnings"], "solve_s": r["solve_s"], "max_vm_MPa": {}}
    for b, name in ((0, "arm"), (1, "knob"), (2, "screw")):
        i = np.unique(f["tets"][f["body"] == b])
        X, v = f["nodes"][i], f["vm"][i]
        if b == 0:
            for spot, at, rad in (("rear corner", (-219.5, 12.4, 23.0), 4.0), ("pocket corner", (-202.5, 3.25, 18.9), 3.0), ("knob hole", (-189.5, 38.5, 14.0), 12.0)):
                g = np.linalg.norm(X - at, axis=1) < rad
                out["max_vm_MPa"][spot] = round(float(v[g].max()), 1)
        k = np.argsort(-v)[:1]
        out["max_vm_MPa"][name] = [round(float(v[k[0]]), 1), X[k[0]].round(2).tolist()]
    j = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated, one density, clamp 9.2 kN and friction 0.35 assumed"}
    j[n] = out
    OUT.write_text(json.dumps(j, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("DONE", n, json.dumps(out, default=float), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
