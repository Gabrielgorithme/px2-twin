"""The lever arm as drawn in his CAD (hub R5.7, hinge hole closed from outside), one cocking solve and the snap-back beside it. Loads, supports, contact and reading: docs/cad/BODY-PINS/pivot_cases.py.
    python docs/cad/BOW-EDITS-CAD/arm_fe.py stop:0.3 kick:0.3   -> arm_fe.json       mesh:0.3 only meshes        (load : element at the hole's mouth)
Simulated, one density. stop: 644 N on the crank (rear stop, both arms). kick: 2708 N, the upper bound of an empty snap-back."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parent / "BODY-PINS"), str(HERE)]
import pivot_cases as C  # noqa: E402
import pivot_geo as G  # noqa: E402
from tools import fe  # noqa: E402

STEP, OUT = HERE / "PlateArm_cad.step", HERE / "arm_fe.json"
END = 15.7                                                     # |y| of the 3 x 31.4 pivot's end


def build(gmsh, push=0.):
    o = gmsh.model.occ
    v = [d for d in o.importShapes(str(STEP)) if d[0] == 3]
    assert len(v) == 1
    o.translate(v, 111.5, 0, 0)
    o.rotate(v, 0, 0, 0, 0, 0, 1, G.TURN)
    g1, g2, over = G.R_ARM - G.R_PIN, G.R_PLATE - G.R_PIN, .0005
    ux, uy = math.cos(push), math.sin(push)
    o.translate(v, (g1 + g2 + 2 * over) * ux, (g1 + g2 + 2 * over) * uy, 0)
    pin = o.addCylinder(0, 0, 6.5 - END, 0, 0, END, G.R_PIN)
    o.translate([(3, pin)], (g2 + over) * ux, (g2 + over) * uy, 0)
    a, b = o.addCylinder(0, 0, -6.0, 0, 0, 9.0, 9.0), o.addCylinder(0, 0, -7, 0, 0, 11, G.R_PLATE)
    o.cut([(3, a)], [(3, b)])
    o.synchronize()
    keep = o.getEntities(3)
    used = {abs(t) for d in keep for _, t in gmsh.model.getBoundary([d], oriented=False)}
    o.remove([d for d in o.getEntities(2) if d[1] not in used], True)
    o.synchronize()
    assert len(keep) == 3, keep


def case(load, hm):
    c = C.case("closed", load, .3, hm)                         # the mouth is drawn with its 0.3 round
    c["name"] = f"BEC_arm_{load}_{str(hm).replace('.', 'p')}"
    c["geometry"] = {"py": "arm_fe:build", "cache_tag": "cad1", "args": {"push": c["geometry"]["args"]["push"]}}
    return c


if __name__ == "__main__":
    for a in sys.argv[1:]:
        load, hm = a.split(":")
        if load == "mesh":
            from tools.fe.case import normalise
            from tools.fe.mesh import build_mesh, faces_or_fail
            c = normalise(case("stop", float(hm)))
            k, _ = build_mesh(c, c["h"], c["refine"])
            print("nodes", len(k.nodes), [(k.nodes[np.unique(k.tets[k.body == i])].min(0).round(2).tolist(), k.nodes[np.unique(k.tets[k.body == i])].max(0).round(2).tolist()) for i in range(3)])
            print("areas", [round(float(k.bf_area[faces_or_fail(k, q[w], w)].sum()), 2) for q in c["contacts"] for w in ("slave", "master")])
            continue
        r = fe.solve(case(load, float(hm)), quiet=True)
        f = r.fields()
        X, body, te, vm = f["nodes"], f["body"], f["tets"], f["vm"]
        n = np.unique(te[body == 0])
        n = n[np.hypot(X[n, 0], X[n, 1]) > 6]                  # the rest of the arm, crank and hand bar holes left out
        for p in [(86.4, 0), *G.BAR]:
            q = G.rot(p)
            n = n[np.hypot(X[n, 0] - q[0], X[n, 1] - q[1]) > 2.6]
        j = n[vm[n].argmax()]
        row = {"key": r["key"], **C.read(r, .3), "arm away from its holes": [round(float(vm[j])), X[j].round(2).tolist()]}
        d = json.loads(OUT.read_text()) if OUT.exists() else {"label": "simulated, one density", "solid": "PlateArm_cad.step, exported from the edited CAD, 15589.46 mm3"}
        d[a] = row
        OUT.write_text(json.dumps(d, indent=1) + "\n", newline="\n")
        print("DONE", a, json.dumps(row), flush=True)
