"""The middle plate at the handle, before against after the trim: FE-HANDLE's two cases on the CAD's own shape -> strength.json.

Held at the two M4 bolts that are really there, (-272.6, 4.4) and (-279.3, 13.0) in frame B x-z: FE-HANDLE held four, two of them empty since the new
handle. Each plate carries its whole side of the load (share 0.5, assumed, an upper bound). One density (lock, "Precision": u < 0.6).
    python docs/cad/PLATE-TRIM-CAD/strength.py"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2])]
from docs.fe.handle import fe_handle as H  # noqa: E402
from px2_twin.core.allowables import FATIGUE_7075_25K_MPA as ALLOW  # noqa: E402
from tools import fe  # noqa: E402

BOLTS = [(-279.296, 13.0), (-272.627, 4.401)]
KEY_ALLOW = 369.8      # superseded value, only part of the cached solves' key: no stress depends on it and no u is judged with it (ALLOW does that)
M = [0, 1, 0, -235.887, 0, 0, -1, 10.5, -1, 0, 0, 0]          # part -> frame B, read in PX2.SLDASM


def plate(gmsh, step=""):
    occ = gmsh.model.occ
    occ.affineTransform(occ.importShapes(str(HERE / step)), M)
    occ.synchronize()


def case(kind, step, tag):
    H.BOLTS = BOLTS
    c = H.midplate2_case(kind, H.latch_pin_forces("600_mu030"), H.hand_force(), step=True)
    c.update(name=f"platetrim_{kind}_{tag}", geometry={"py": "docs.cad.PLATE-TRIM-CAD.strength:plate", "cache_tag": "s1", "args": {"step": step}},
             material="7075-T6", allowable=KEY_ALLOW, converge=False, h=1.5)
    c.pop("h_peak", None)
    return c


def post(r):
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    at = lambda m: {"MPa": round(float(vm[m].max()), 1), "u": round(float(vm[m].max()) / ALLOW, 3), "at_B": X[m][vm[m].argmax()].round(2).tolist()}  # noqa: E731
    near = lambda c, d: np.hypot(X[:, 0] - c[0], X[:, 2] - c[1]) <= d  # noqa: E731
    b = near(BOLTS[0], 2.8) | near(BOLTS[1], 2.8)
    return {"fe_key": r.key, "whole plate": at(X[:, 0] > -400), "bolt holes (held)": at(b), "handle end, x < -262, outside the bolt holes": at((X[:, 0] < -262) & ~b),
            "new lower edge": at((X[:, 0] < -264) & (X[:, 2] < -1.5)), "nodes": len(X), "equilibrium_ok": bool(r.reaction_audit.get("equilibrium_ok")), "warnings": list(r.warnings or [])}


if __name__ == "__main__":
    J = [(k, t, s) for k in ("latched", "cocking") for t, s in (("before", "SliderBody_MidPlate2_before.step"), ("after", "SliderBody_MidPlate2.step"))]
    if len(sys.argv) > 1:                                     # one case in a process of its own: gmsh is not thread safe
        k, t, s = J[int(sys.argv[1])]
        r = fe.solve(case(k, s, t), quiet=True)
        print(json.dumps(post(r)))
        sys.exit()
    out = {"_allowable": f"7075-T6 fatigue at 25 000 cycles, {ALLOW:g} MPa, assumed (px2_twin/core/allowables.py)",
           "_label": "simulated, one density; share 0.5 per plate assumed; latched = 600 N at the nut, mu 0.30; cocking = lever pivot at the rear stop"}
    ps = [subprocess.Popen([sys.executable, __file__, str(i)], stdout=subprocess.PIPE, text=True, cwd=HERE.parents[2]) for i in range(len(J))]
    for (k, t, _), p in zip(J, ps):
        o = p.communicate()[0]
        assert p.returncode == 0, (k, t)
        out[f"{k} {t}"] = json.loads(o.strip().splitlines()[-1])
        print(k, t, json.dumps(out[f"{k} {t}"]), flush=True)
    (HERE / "strength.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
