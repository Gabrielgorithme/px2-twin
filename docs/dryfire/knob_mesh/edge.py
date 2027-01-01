"""KNOB-B-MESH: the upper edge of the bar's knob hole with the knob's spigot and foot on it, cut out of the finished contact solves and meshed finer. Contact stays inside the cut.

    python -m docs.dryfire.knob_mesh.edge <driver> <h> ...      -> edge.json
Cut: z 15.5 to 19.8, from 4.5 to 9.5 mm round the hole's axis; cut faces take the whole solve's movement. Bodies 0 bar, 1 knob. Same play, friction and contact stiffness. Simulated on assumed loads."""
import json
import sys

import numpy as np

from docs.dryfire.knob_b import model as B
from docs.dryfire.knob_mesh import thread as TH

S, D, RI, RO, Z0, Z1, ZE = B.S, B.M.D, 4.5, 9.5, 15.5, 19.8, 18.4
RH = B.PICK["spig"] + B.PICK["gap"]
OUT = TH.HERE / "edge.json"


def build(gmsh, **g):
    B.knob(gmsh, **g)
    occ = gmsh.model.occ
    bb = lambda t: gmsh.model.getBoundingBox(3, t)  # noqa: E731
    v = [t for _, t in gmsh.model.getEntities(3)]
    bar = max(v, key=lambda t: bb(t)[3] - bb(t)[0])
    knob = max((t for t in v if t != bar), key=lambda t: bb(t)[5])
    occ.remove([(3, t) for t in v if t not in (bar, knob)], recursive=True)
    out = []
    for t in (bar, knob):
        ring, _ = occ.cut([(3, occ.addCylinder(*S, Z0, 0, 0, Z1 - Z0, RO))], [(3, occ.addCylinder(*S, Z0 - 1, 0, 0, Z1 - Z0 + 2, RI))])
        q, _ = occ.intersect([(3, t)], ring)
        out += B.M.one(q, "cut")
    occ.synchronize()
    if [t for _, t in out] != sorted(t for _, t in out) or len(gmsh.model.getEntities(3)) != 2:
        raise RuntimeError(f"bodies {out}")


def case(driver, h, at=None):
    """at: angle from the cable's pull, degrees, of the arc that gets h; else the whole front and sides."""
    from tools import fe
    key, geo = TH.DRIVERS[driver]
    key = TH.W(key) if key.startswith("M_") else key
    rr = f"Sqrt((x-({S[0]}))^2+(y-({S[1]}))^2)"
    if at is None:
        far = f"0.06*Max(0, -5-((x-({S[0]}))*{D[0]:.5f}+(y-({S[1]}))*{D[1]:.5f}))"
    else:
        a = np.arctan2(D[1], D[0]) + np.radians(at)
        far = f"0.25*Max(0, Sqrt((x-({S[0] + RH * np.cos(a)}))^2+(y-({S[1] + RH * np.sin(a)}))^2)-0.6)"
    f = [f"{h} + 0.25*Max(0, Sqrt(({rr}-{RH})^2+(z-{ZE})^2)-{min(h, 0.1)}) + {far}"]
    b0 = np.arctan2(D[1], D[0]) + np.radians(at or 0.0)
    balls = [dict(at=[float(S[0] + RH * np.cos(b0)), float(S[1] + RH * np.sin(b0)), ZE], r=0.0, h=h)]      # tools/fe meshes no finer than h / 10 unless a ball asks for it
    al = {"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": 460.0}
    lo, hi, rf = [-260, 0], [-170, 60], geo.get("floor", 16.6) / 2 + 0.5
    cut = lambda b: [fe.fix_field(fe.plane("z", Z0, body=b), key, body=b)]  # noqa: E731
    c = dict(name=f"KBM_edge_{driver}_{int(h * 1000)}" + ("" if at is None else f"_a{int(at) % 360}"), h=0.9, curvature=0, converge=False, second_order_linear=1, high_order_optimize=0, fields=f, refine=balls, first_inc=0.25,
             geometry={"py": "docs.dryfire.knob_mesh.edge:build", "cache_tag": "e1", "args": dict(B.PICK, **geo)}, material=[al, dict(al)], loads=[],
             fix=cut(0) + [fe.fix_field(fe.cyl([*S, 0], [0, 0, 1], RO, tol=0.02, body=0), key, body=0)] + cut(1) + [fe.fix_field(fe.cyl([*S, 0], [0, 0, 1], RI, tol=0.02, body=1), key, body=1), fe.fix_field(fe.plane("z", Z1, body=1), key, body=1)],
             contacts=[fe.contact(fe.plane("z", 19.0, body=1), fe.plane("z", 19.0, body=0), mu=0.2, k=B.T.sc.KC),
                       fe.contact(fe.cyl([*S, 0], [0, 0, 1], B.PICK["spig"], body=1, tol=0.004, centroid=False, box=[[*lo, Z0 - 0.01], [*hi, 18.61]]),
                                  fe.cyl([*S, 0], [0, 0, 1], RH, body=0, tol=0.004, centroid=False, box=[[*lo, Z0 - 0.01], [*hi, ZE + 0.01]]), mu=0.2, k=B.T.sc.KC)])
    return c


def last(key):
    from tools import fe
    return B.T.sc.increments(fe.load(key))[-1]


def round_edge(d, n=120):
    """Points in the bar at distance d from the hole's edge: n round it, 9 directions through the metal (wall below, 45 degree chamfer above)."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    t = np.radians(np.linspace(-85, 40, 9))
    r, z = RH + d * np.cos(t), ZE + d * np.sin(t)
    return np.stack([S[0] + r[:, None] * np.cos(a), S[1] + r[:, None] * np.sin(a), np.repeat(z[:, None], n, 1)], -1).reshape(-1, 3)


def angle(p):
    return round(float(np.degrees(np.arctan2(p[1] - S[1], p[0] - S[0]) - np.arctan2(D[1], D[0]))) % 360, 1)


def read(key):
    from tools.fe import ccx
    t, f = last(key)
    X, vm = f["nodes"], f["vm"]
    bar = np.zeros(len(X), bool)
    bar[np.unique(f["tets"][f["body"] == 0])] = True
    q = np.hypot(np.linalg.norm(X[:, :2] - S, axis=1) - RH, X[:, 2] - ZE)
    m = bar & (q < 0.6)
    i = np.flatnonzero(m)[vm[m].argmax()]
    over = m & (vm > 460)
    o = dict(load_fraction=t, peak=round(float(vm[i]), 1), at=X[i].round(2).tolist(), deg_from_pull=angle(X[i]), depth_over_460_mm=round(float(q[over].max()), 3) if over.any() else 0.0)
    for d in TH.DEPTH.values():
        P = round_edge(d)
        v = ccx.von_mises(TH.stress_at(f, P, 0))
        o[f"at {d} mm"] = [round(float(v.max()), 1), angle(P[v.argmax()])]
    return o


def main(driver, hs, at=None):
    from tools import fe
    for h in hs:
        r = fe.solve(case(driver, h, at), where="local", timeout_s=3000, quiet=True)
        o = dict(key=r["key"], n_nodes=r["n_nodes"], mem_GB=r.get("mem_GB"), solve_s=r["solve_s"], warnings=r["warnings"], **read(r["key"]))
        tag = f"{driver}_{int(h * 1000)}" + ("" if at is None else f"_a{int(at) % 360}")
        (TH.HERE.parents[2] / f"scratch/edge_{tag}.json").write_text(json.dumps(o), encoding="utf-8")
        print("DONE", tag, o, flush=True)


def gather():
    d = {"label": "simulated on assumed loads; vM MPa in the bar at the upper edge of the knob's hole; [MPa, degrees from the cable's pull]"}
    for p in sorted((TH.HERE.parents[2] / "scratch").glob("edge_*.json")):
        d[p.stem[5:]] = json.loads(p.read_text(encoding="utf-8"))
    OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1] == "gather":
        gather()
    else:
        a = [q for q in sys.argv[2:] if not q.startswith("at=")]
        main(sys.argv[1], [float(q) for q in a], next((float(q[3:]) for q in sys.argv if q.startswith("at=")), None))
