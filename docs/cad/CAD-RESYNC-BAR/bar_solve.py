"""CAD-RESYNC-BAR: the new bar as saved in his CAD (steps/Tensioner.step), two kinds of solve. Simulated on assumed loads, one density.

  alone     the bar by itself, linear, under the dry fire's, the design shot's and the latched cable: the twin's stress pictures (a linear solve is the only kind the page can scale with the cable).
            CAD-RESYNC-KNOB/bar_solve.py's recipe, hold and loads; the mesh finer at the new bar's hot places (docs/tens_topo/judge.py HOT).
  contact   bar, knob and screw in contact at 1, 1520 and 5050 N, judge.py's coarse case: TENS-TOPO solved its contact cases at 5050 N only, and a shot needs the screw's steady squeeze.

    python docs/cad/CAD-RESYNC-BAR/bar_solve.py alone | contact <clamp|shot|dry>      -> bar_alone.json, bar_contact_<name>.json     (cached)"""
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

STEP = HERE / "steps/Tensioner.step"
SHA = hashlib.sha256(STEP.read_bytes()).hexdigest()
H_ALONE = 1.05                                                    # at 1.6 the straight elements left the curved arm by up to 0.6 mm, over the twin picture's 0.5 mm check; its peaks are kept in bar_alone_h1p6.json
TS = {"dry": 5050.0, "shot": 1520.0, "latched": 579.64, "clamp": 1.0}


def half(gmsh):
    from docs.tens_topo import judge as J
    J.SHAPES["saved"] = STEP.relative_to(REPO).as_posix()
    return J.half(gmsh, "saved")


def arm_build(gmsh, sha=""):
    half(gmsh)
    gmsh.model.occ.synchronize()


def joint_build(gmsh, sha="", **g):
    from docs.dryfire.knob_b import model as K
    old, K.M.bar = K.M.bar, half
    try:
        K.knob(gmsh, **g)
    finally:
        K.M.bar = old


def land(S):
    """Points of the flat the knob's foot sits on (z 19, facing up), from the saved shape itself."""
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        arm_build(gmsh)
        gmsh.option.setNumber("Mesh.MeshSizeMax", 1.0)
        gmsh.model.mesh.generate(2)
        tag, X, _ = gmsh.model.mesh.getNodes()
        X = X.reshape(-1, 3)
        at = np.full(int(tag.max()) + 1, -1)
        at[tag.astype(int)] = range(len(tag))
        T = np.vstack([at[n.astype(int)].reshape(-1, 3) for t, _, ns in [gmsh.model.mesh.getElements(2, f[1]) for f in gmsh.model.getEntities(2)] for n in ns])
    finally:
        gmsh.finalize()
    t = X[T]
    t = t[(abs(t[:, :, 2] - 19.0) < 1e-3).all(1)]
    c = t.mean(1)
    a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
    near = np.linalg.norm(c[:, :2] - S, axis=1) < 13
    return c[near][:, :2], a[near]


def alone():
    from docs.tens_topo import judge as J
    from tools import fe
    K = importlib.import_module("docs.cad.CAD-RESYNC-KNOB.bar_solve")
    S, PULL = K.S, K.PULL
    c_land, a_land = land(S)
    out = {"label": "simulated; bar alone, linear, one density", "step": STEP.relative_to(REPO).as_posix(), "step_sha256": SHA}
    for n in PULL:
        d = np.array(PULL[n]) / np.hypot(*PULL[n])
        at, balls = {}, {}
        for s in (1, -1):                                          # the foot's face in front of and behind the hole, along the pull
            q = S + s * 8.0 * d
            m = (np.linalg.norm(c_land - q, axis=1) < 4)
            at[s], balls[s] = float(((c_land[m] - S) @ d * a_land[m]).sum() / a_land[m].sum()), q
        push = TS[n] * (21.0 - 19.0) / (at[1] - at[-1])
        loads = [fe.force(fe.plane("z", 19.0, body=0, ball=[float(q[0]), float(q[1]), 19.0, 4.0], centroid=True), [*(TS[n] / 2 * d), -s * push]) for s, q in balls.items()]
        base = K.T.case("x", **K.DR.CASES["drawn"])
        hot = [dict(at=list(a), r=r, h=h) for a, r, h, _ in J.HOT["tipb"]] + [dict(at=[-216.4, 14.4, 23.0], r=2.5, h=0.5), dict(at=[-201.8, 7.0, 18.9], r=2.0, h=0.4), dict(at=[-204.0, 38.0, 19.0], r=3.0, h=0.6), dict(at=[-191.5, 24.9, 19.0], r=3.0, h=0.6)]
        r = fe.solve(dict(name=f"CRB_bar_{n}", material=base["material"][0], fix=json.loads(json.dumps(base["fix"])), loads=loads, h=H_ALONE, curvature=0, converge=False, second_order_linear=1, high_order_optimize=0,
                          refine=[dict(at=[*map(float, S), z], r=10.0, h=0.9) for z in (11.0, 16.0)] + hot, peak_in={"box": [[-229, 0, 8], [-197, 25, 25]]},
                          geometry={"py": f"docs.cad.{HERE.name}.bar_solve:arm_build", "cache_tag": "b1", "args": {"sha": SHA[:16]}}), where="local", timeout_s=1800, quiet=True)
        f = fe.load(r["key"]).fields()
        X, v = f["nodes"], f["vm"]
        out[n] = {"key": r["key"], "Ts_N": TS[n], "pull": PULL[n], "n_nodes": len(X), "reactions": r["reactions"], "warnings": r["warnings"], "couple_arm_mm": at[1] - at[-1],
                  "places": {k: J.peaks(X, v, m & ~((abs(X[:, 1] - 10.5) < 0.6) & (X[:, 0] < -224)), 2) for k, m in J.places(X).items()}}
        print(n, json.dumps(out[n], default=float), flush=True)
    (HERE / "bar_alone.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def contact(n):
    from docs.dryfire.knob_b import model as K
    from docs.tens_topo import judge as J
    from tools import fe
    name = {"dry": "P", "clamp": "P_clamp", "shot": "K_shot_coarse"}[n]
    K.CASES.setdefault("K_shot_coarse", dict(K.C0, geo={}, Ts=TS["shot"]))
    c = K.case(name)
    c["name"], c["geometry"] = f"CRB_joint_{n}", {"py": f"docs.cad.{HERE.name}.bar_solve:joint_build", "cache_tag": "b1", "args": dict(c["geometry"]["args"], sha=SHA[:16])}
    c["refine"] = c["refine"] + J.spots("tipb", False)
    r = fe.solve(c, where="winder", timeout_s=5400, quiet=True)
    t, q = K.T.sc.increments(r)[-1]
    X, v = q["nodes"], q["vm"]
    on = [np.isin(np.arange(len(X)), np.unique(q["tets"][q["body"] == b])) for b in range(3)]
    ok = on[0] & ~((abs(X[:, 1] - 10.5) < 0.6) & (X[:, 0] < -224)) & (X[:, 0] > -228)
    row = dict(label="simulated on assumed loads; joint in contact, one density", step_sha256=SHA, key=r["key"], Ts_N=TS[n], load_fraction=t, nodes=len(X), equilibrium_error_pct=r["reaction_audit"].get("equilibrium_error_pct"), warnings=r["warnings"],
               solve_s=r.get("solve_s"), places={k: J.peaks(X, v, ok & m, 3) for k, m in J.places(X).items()}, element_mean_round_the_knob=K.edge(q, 0, 460),
               knob=J.peaks(X, v, on[1], 3, 1.0), screw=J.peaks(X, v, on[2] & ~on[1], 3, 1.0), screw_all=J.peaks(X, v, on[2], 3, 1.0))
    (HERE / f"bar_contact_{n}.json").write_text(json.dumps(row, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(n, json.dumps(row, default=float), flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
