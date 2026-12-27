"""CAD-RESYNC-MOUNT: the new Tensioner under the dry fire's, the shot's and the latched cable pull, for the twin's stress pictures. The arm alone, linear, with drawn_sub.py's loads
(the cable's pull in shear on the two faces the screw clamps, its height over the arm as a couple), on the saved shape. The arm hangs from its root, so away from the
knob joint the stress follows the pull alone; the joint itself, squeezed by the screw, is not judged here (knob_edge.json does). The knob's picture is MOUNT-TAKEUP's contact solve
("contact"), which also checks the arm alone: same pull, same corners.

    python docs/cad/CAD-RESYNC-MOUNT/mount_solve.py      -> mount_solve.json     (Winder, three short linear solves; cached)
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from docs.dryfire.parts import drawn as DR  # noqa: E402
from docs.dryfire.parts import drawn_sub as DS  # noqa: E402
from docs.dryfire.parts import geom as G  # noqa: E402
from docs.dryfire.parts import takeup as U  # noqa: E402
from docs.dryfire.parts import tens as T  # noqa: E402
from tools import fe  # noqa: E402

OUT = HERE / "mount_solve.json"
PULL = {"dry": (0.75328863, 0.65769008), "shot": (0.75328863, 0.65769008), "latched": (0.904, 0.427)}      # direction of the cable at the knob
TS = {"dry": 5050.0, "shot": 1415.75, "latched": 579.64}
FINE = [dict(at=[-202.1, 18.4, 9.3], r=5.0, h=0.7), dict(at=[-216.8, 16.0, 9.3], r=3.0, h=0.7), dict(at=[-190.49, 38.5, 19.0], r=6.5, h=0.3), dict(at=[-202.5, 3.25, 18.9], r=1.0, h=0.2)]    # rounds a 1.2 to 2 mm mesh cuts by 0.5 mm: finer, so the picture sits on the part; the last one is the pocket corner, the highest spot judged (0.4 mm before)
SPOTS = {"rear corner": ((-219.5, 12.4, 23.0), 4.0), "pocket corner": ((-202.6, 3.35, 18.9), 3.0)}


def arm_build(gmsh, sha=""):
    with U.part(U.HOLE):
        DR.wing(gmsh)


def arm(n):
    with DR.at("hole"):
        S = np.array(G.F, float)
    old, keep, d = fe.solve, (G.L, G.C, G.F, T.D), np.array(PULL[n]) / np.hypot(*PULL[n])
    sha = hashlib.sha256(U.HOLE.read_bytes()).hexdigest()[:16]
    def scaled(q):                                                                   # arm_alone pushes 5050 N: the same loads at this event's cable pull
        return {**q, "force": [v * TS[n] / 5050.0 for v in q["force"]]}
    fe.solve = lambda c, **k: old(dict(c, loads=[scaled(q) for q in c["loads"]], refine=[*c["refine"], *FINE], name="CRM_arm_" + n, geometry={"py": "docs.cad.CAD-RESYNC-MOUNT.mount_solve:arm_build", "cache_tag": "m1", "args": {"sha": sha}}), **k)
    G.L, G.C, G.F, T.D = S, S - [1e-3, 0], S, d
    try:
        return DS.arm_alone(n, S, np.random.default_rng(0), 9.0)
    finally:
        fe.solve = old
        G.L, G.C, G.F, T.D = keep


def read(key):
    f = fe.load(key).fields()
    i = np.unique(f["tets"][f["body"] == 0])
    X, v = f["nodes"][i], f["vm"][i]
    far = np.linalg.norm(X[:, :2] - [-189.5, 38.5], axis=1) > 12.0
    k = int(np.argmax(np.where(far, v, 0)))
    return {**{s: round(float(v[np.linalg.norm(X - at, axis=1) < r].max()), 1) for s, (at, r) in SPOTS.items()}, "highest away from the joint": [round(float(v[k]), 1), X[k].round(2).tolist()]}


def main():
    out = {"label": "simulated; contact: arm, knob and screw, one density, screw clamp 9.2 kN and friction 0.35 assumed; dry, shot, latched: arm alone, linear, one density", "contact": {"key": "18813fd2e50ce555", "Ts_N": 5050.0}}
    for n in PULL:
        r = arm(n)
        out[n] = {"key": r["key"], "Ts_N": TS[n], "pull": PULL[n], "reactions": r["reactions"]}
    for v in list(out.values())[1:]:
        v["max_vm_MPa"] = read(v["key"])
    OUT.write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
