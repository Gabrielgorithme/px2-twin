"""CAD-RESYNC-KNOB: the bar as saved in his CAD with the flush-screw knob's hole (steps/Tensioner.step), alone and linear, under the dry fire's, the design shot's and the latched cable, for its stress
pictures: a linear solve is the only kind the page can scale with the cable through the cycle. Hold and mesh sizes as CAD-RESYNC-RISER/tensioner_solve.py. The cable's pull goes in by the face the knob's foot
sits on, its height over that face as a couple; cable level, as in the judged solves. Round the hole the picture is not judged (the screw's squeeze is not in it): effort_rows.py does, on the contact solves.
Check: the same spots against KNOB-B-CHECK's contact solve of the whole joint at 5050 N.

    python docs/cad/CAD-RESYNC-KNOB/bar_solve.py      -> bar_solve.json     (this PC, three short linear solves; cached)"""
import hashlib
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
import numpy as np  # noqa: E402

from docs.dryfire.parts import chamfer as C  # noqa: E402
from tools import fe  # noqa: E402

R = importlib.import_module("docs.cad.CAD-RESYNC-RISER.tensioner_solve")
T, DR, S = C.T, C.DR, C.S
STEP = HERE / "steps/Tensioner.step"
PULL = R.M.PULL
TS = {"dry": 5050.0, "shot": 1520.0, "latched": 579.64}                                            # design shot: CAD-RESYNC-LAST's loads
SPOTS = {"low rear edge": ((-219.5, 12.0, 17.3), 2.0), "rear corner": ((-219.3, 12.7, 22.0), 3.0), "where the pocket was": ((-202.4, 4.7, 17.9), 3.0), "root, rear": ((-215.4, 21.3, 19.3), 2.0)}


def arm_build(gmsh, sha=""):
    with R.M.U.part(STEP):
        DR.wing(gmsh)


def case(n):
    d = np.array(PULL[n]) / np.hypot(*PULL[n])
    sha = hashlib.sha256(STEP.read_bytes()).hexdigest()
    rng, face, at, balls = np.random.default_rng(0), C.flat(2.0), {}, {}
    for s in (1, -1):                                                                              # the foot's face in front of and behind the hole, along the pull
        q = S + s * 8.0 * d
        p = q + rng.uniform(-4, 4, (200000, 2))
        p = p[(np.linalg.norm(p - q, axis=1) < 4) & (np.linalg.norm(p - S, axis=1) > 7.1) & face.contains_points(p)]
        at[s], balls[s] = (p.mean(0) - S) @ d, q
    push = TS[n] * (21.0 - 19.0) / (at[1] - at[-1])
    loads = [fe.force(fe.plane("z", 19.0, body=0, ball=[float(q[0]), float(q[1]), 19.0, 4.0], centroid=True), [*(TS[n] / 2 * d), -s * push]) for s, q in balls.items()]
    c = T.case("x", **DR.CASES["drawn"])
    fix = json.loads(json.dumps(c["fix"]))
    return dict(name=f"CRK_bar_{n}", material=c["material"][0], fix=fix, loads=loads, h=2.0, curvature=0, converge=False, second_order_linear=1, high_order_optimize=0,
                refine=[dict(at=[*map(float, S), z], r=10.0, h=0.9) for z in (11.0, 16.0)] + [dict(at=[-215.4, 21.3, 19.3], r=2.5, h=0.5), *(q for q in R.FINE if abs(q["at"][0] + 190.49) > 0.1)],
                peak_in={"box": [[-229, 0, 8], [-197, 25, 25]]}, geometry={"py": f"docs.cad.{HERE.name}.bar_solve:arm_build", "cache_tag": "k1", "args": {"sha": sha[:16]}}), sha


def main():
    judged = json.loads((REPO / "docs/dryfire/knob_b/results.json").read_text(encoding="utf-8"))["P_fine"]["spots_MPa"]
    out = {"label": "simulated; bar alone, linear, one density", "step": STEP.relative_to(REPO).as_posix()}
    for n in PULL:
        c, sha = case(n)
        out["step_sha256"] = sha
        r = fe.solve(c, where="local", timeout_s=1800, quiet=True)
        f = fe.load(r["key"]).fields()
        X, v = f["nodes"], f["vm"]
        away = (np.linalg.norm(X[:, :2] - S, axis=1) > 13) & ~((abs(X[:, 1] - 10.5) < 0.6) & (X[:, 0] < -224))
        k = int(np.argmax(np.where(away, v, 0)))
        out[n] = {"key": r["key"], "Ts_N": TS[n], "pull": PULL[n], "n_nodes": len(X), "reactions": r["reactions"],
                  "max_vm_MPa": {**{s: round(float(v[np.linalg.norm(X - q, axis=1) < w].max()), 1) for s, (q, w) in SPOTS.items()}, "highest away from the joint": [round(float(v[k]), 1), X[k].round(2).tolist()]}}
        print(n, json.dumps(out[n]), flush=True)
    out["contact_solve_5050N_MPa"] = {a: judged[b][0] for a, b in (("low rear edge", "low rear edge"), ("rear corner", "rear corner, top"), ("where the pocket was", "middle"), ("root, rear", "arm's root, rear"))}
    (HERE / "bar_solve.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(out["contact_solve_5050N_MPa"])


if __name__ == "__main__":
    main()
