"""KNOB-B-MESH: knob and screw round the thread, cut out of the finished contact solves and meshed finer at the first and last loaded thread. No contact inside the cut: linear, quick.

    python -m docs.dryfire.knob_mesh.thread <driver> <h> ...      -> thread.json
Cut: 5.5 mm round the screw's axis, z 13.25 to 20.5; cut faces take the whole solve's movement. Bodies 0 knob, 1 screw. Simulated on assumed loads."""
import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.knob_b import model as B

HERE = Path(__file__).resolve().parent
OUT = HERE / "thread.json"
S, CORE, RC, Z0, Z1 = B.S, B.M.CORE, 5.5, 13.25, 20.5
RINGS = {"first": 15.0, "last": 18.25}
DEPTH = {"dry": 0.41, "fatigue": 0.13, "half of it": 0.065}
BIG = dict(floor=19.0)
W = lambda n: json.loads((HERE / "whole.json").read_text(encoding="utf-8"))[n]["key"]  # noqa: E731
DRIVERS = {"small_dry": ("c56f16834d2d846d", {}), "small_dry_coarse": ("f72e4d72a1485efa", {}), "small_clamp": ("4a3df26ad78bcee0", {}), "small_clamp_coarse": ("5dc86af4e3d26ea6", {}), "small_shot": ("a706fba29d14d425", {}), "small_ring": ("M_ring", {}),
           "big_dry": ("ba80eb034be89147", BIG), "big_dry_coarse": ("b69f8a7784272f94", BIG), "big_clamp": ("M_big_clamp", BIG), "big_ring": ("M_big_ring", BIG)}


def build(gmsh, **g):
    B.knob(gmsh, **g)
    occ = gmsh.model.occ
    bb = lambda t: gmsh.model.getBoundingBox(3, t)  # noqa: E731
    v = [t for _, t in gmsh.model.getEntities(3)]
    bar = max(v, key=lambda t: bb(t)[3] - bb(t)[0])
    rest = [(3, t) for t in v if t != bar]
    occ.remove([(3, bar)], recursive=True)
    occ.intersect(rest, [(3, occ.addCylinder(*S, Z0, 0, 0, Z1 - Z0, RC))])
    occ.synchronize()
    v = sorted(t for _, t in gmsh.model.getEntities(3))
    if len(v) != 2 or not bb(v[0])[5] > 20 > bb(v[1])[5]:
        raise RuntimeError(f"bodies {[(t, bb(t)) for t in v]}")


def case(driver, h):
    from tools import fe
    key, geo = DRIVERS[driver]
    key = W(key) if key.startswith("M_") else key
    rr = f"Sqrt((x-({S[0]}))^2+(y-({S[1]}))^2)"
    ahead = f"((x-({S[0]}))*{B.M.D[0]:.5f}+(y-({S[1]}))*{B.M.D[1]:.5f})"              # the cable pulls this way: the worst thread lies there
    hot = S + CORE * np.asarray(B.M.D)
    arc = f"0.1*Max(0, -{ahead})" if h > 0.1 else f"0.2*Max(0, Sqrt((x-({hot[0]}))^2+(y-({hot[1]}))^2)-1.5)"
    f = [f"{h} + 0.25*Sqrt(({rr}-{CORE})^2+(z-{z})^2) + {arc}" for z in RINGS.values()]
    balls = [dict(at=[float(hot[0]), float(hot[1]), z], r=0.0, h=h) for z in RINGS.values()]      # tools/fe meshes no finer than h / 10 unless a ball asks for it
    al = {"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": 460.0}
    return dict(name=f"KBM_thread_{driver}_{int(h * 1000)}", h=1.0, curvature=0, converge=False, second_order_linear=1, high_order_optimize=0, fields=f, refine=balls,
                geometry={"py": "docs.dryfire.knob_mesh.thread:build", "cache_tag": "t1", "args": dict(B.PICK, **geo)},
                material=[al, {"name": "steel 10.9", "E": 210000.0, "nu": 0.30, "Sy": 940.0}], loads=[],
                fix=[fe.fix_field(fe.cyl([*S, 0], [0, 0, 1], RC, tol=0.02, body=0, box=[[-260, 0, Z0], [-170, 60, Z1]]), key, body=1), fe.fix_field(fe.plane("z", Z1, body=0), key, body=1), fe.fix_field(fe.plane("z", Z0, body=1), key, body=2)])


def field(key):
    return np.load(Path(__import__("tools.fe.case", fromlist=["settings"]).settings()["cache"]) / key / "fields.npz")


def round_ring(z0, d, n=72):
    """Points in the knob at distance d from the glued edge: n round the screw, every direction through the metal."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    t = np.radians(np.linspace(8, 82, 7) if z0 == 15.0 else np.linspace(-82, 82, 15))      # first: a square corner of metal; last: the hole's wall runs on past the screw's end
    r, z = CORE + d * np.cos(t), z0 + d * np.sin(t)
    return np.stack([S[0] + r[:, None] * np.cos(a), S[1] + r[:, None] * np.sin(a), np.repeat(z[:, None], n, 1)], -1).reshape(-1, 3)


def stress_at(f, X, body):
    from tools.fe.twin import interpolate
    v, off = interpolate(f["nodes"], f["tets"][f["body"] == body], f["stress"].astype(float), X)
    assert off.max() < 0.02, off.max()
    return v


def read(key):
    from tools.fe import ccx
    f = field(key)
    X, vm, o = f["nodes"], f["vm"], {}
    kn = np.zeros(len(X), bool)
    kn[np.unique(f["tets"][f["body"] == 0])] = True
    r = np.linalg.norm(X[:, :2] - S, axis=1)
    for n, z in RINGS.items():
        m = kn & (np.hypot(r - CORE, X[:, 2] - z) < 0.5)
        i = np.flatnonzero(m)[vm[m].argmax()]
        over = m & (vm > 460)
        o[n] = dict(peak=round(float(vm[i]), 1), at=X[i].round(2).tolist(), depth_over_460_mm=round(float(np.hypot(r - CORE, X[:, 2] - z)[over].max()), 3) if over.any() else 0.0,
                    **{f"at {d} mm": round(float(ccx.von_mises(stress_at(f, round_ring(z, d), 0)).max()), 1) for d in DEPTH.values()})
    return o


def main(driver, hs):
    from tools import fe
    for h in hs:
        r = fe.solve(case(driver, h), where="local", timeout_s=3000, quiet=True)
        o = dict(key=r["key"], n_nodes=r["n_nodes"], mem_GB=r.get("mem_GB"), solve_s=r["solve_s"], warnings=r["warnings"], **read(r["key"]))
        part = HERE.parents[2] / f"scratch/thread_{driver}_{int(h * 1000)}.json"
        part.write_text(json.dumps(o), encoding="utf-8")
        print("DONE", driver, h, o, flush=True)


def gather():
    d = {"label": "simulated on assumed loads; vM MPa in the knob at the glued thread's first and last edge"}
    for p in sorted((HERE.parents[2] / "scratch").glob("thread_*.json")):
        d[p.stem[7:]] = json.loads(p.read_text(encoding="utf-8"))
    OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1] == "gather":
        gather()
    else:
        main(sys.argv[1], [float(q) for q in sys.argv[2:]])
