"""HANDLE-KEY-STATE: the handle-down solve (docs/fe/handle_key_seat/seat.py, downK_left_5, saved parts) with the knock put on in steps -> steps.json. CalculiX on this PC. simulated; the 400 N knock is an assumption.
The deck is the solve's own (same bodies, holds, ties, contacts: 200 000 MPa/mm, no friction). Changed: the load in steps, and weak springs (key 2 x 10 N/mm up, grip 2 x 5 N/mm) so that neither flies off before the contacts close.
  odd, ok            the odd mesh (aff6aa75b02e8aba) and an accepted one (e992dd502780a959), node for node
  c                  a coarser mesh of the same solids, for the pushed cases
Options in the name, joined by _ :  g0 g10 right slot's error 0 / 0.10 mm (0.05 else)   p10 m5 both slots' play 0.10 more / 0.05 less (flanks moved)   t+17 t-17 the key starts turned, tenths of a degree   x+3 x-3 and along, tenths of a mm
  L+30 L-30  left half takes 30 % more / less of the knock (load line off the handle's middle)   push<N>  a couple tips the key towards the odd place while the load goes on, N newton x 8 mm, then it is let go
Run: python docs/fe/handle_key_state/steps.py odd c c_push300 ... [--mesh]"""
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools.fe import ccx  # noqa: E402
from tools.fe.case import normalise, settings  # noqa: E402
from docs.fe.handle_key_state.guard import check, turn  # noqa: E402

OLD = {"odd": "aff6aa75b02e8aba", "ok": "e992dd502780a959"}
WORK = ROOT / "scratch/key_state"
N_UP = np.array([0.2079, 0.0, 0.9781])                             # across the slot
MID = np.array([-301.5, 0.0, -30.0])
FIRST = 0.05                                                       # the first step's part of the knock: the key moves 1.5 mm before the contacts hold it, not 641
NAMES = ("left half", "left long link", "key", "right half", "right long link", "short link", "lip")


def old_case(k):
    return json.loads((settings()["cache"] / k / "log.txt").read_text(encoding="utf-8").splitlines()[1])


def base(mesh_name):
    """the deck's text and its nodes, elements, bodies"""
    if mesh_name in OLD:
        d = settings()["cache"] / OLD[mesh_name]
        text, z = next(d.glob("*.inp")).read_text(), np.load(d / "fields.npz")
        return text, z["nodes"], z["tets"], z["body"]
    f = WORK / f"{mesh_name}_base.inp"
    if not f.exists():
        from tools.fe import mesh
        c = old_case(OLD["ok"])
        c["geometry"] = {"brep": str(ROOT / "scratch/key_seat_keep_cad0101/downK_left_050.brep")}
        big = lambda q: q if q["h"] == 1.2 else q | {"h": q["h"] * (1.8 if q["h"] < 0.6 else 2.2)}
        held = [q for v in [x["on"] for x in c["fix"]] + [x[k] for x in c["ties"] for k in "ab"] for q in (v if isinstance(v, list) else [v]) if "plane" in q]
        keep = [{"at": np.mean(q["box"], 0).tolist(), "r": 2.5, "h": 1.9} for q in held]      # the small held patches, else no element face fits in them
        c = normalise(c | {"name": "key_state", "h": 4.5, "curvature": 3, "refine": [big(q) for q in c["refine"]] + keep})
        m, _ = mesh.build_mesh(c, c["h"], c["refine"])
        ccx.write_inp(f, m, c)
        np.savez(f.with_suffix(".npz"), nodes=m.nodes, tets=m.tets, body=m.body)
    z = np.load(f.with_suffix(".npz"))
    return f.read_text(), z["nodes"], z["tets"], z["body"]


def turned(X, deg, x):
    """points of the key turned about +y (as the tables) and moved along x"""
    a = np.radians(deg)
    R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    return (X - MID) @ R.T + MID + [x, 0, 0]


def deck(name):
    mesh_name, *opt = name.split("_")
    text, X, T, B = base(mesh_name)
    Y = X.copy()
    at = [np.unique(T[B == b]) for b in range(7)]
    left, push = 0.0, 0.0
    tilt = move = 0.0
    for o in opt:
        k, v = re.fullmatch(r"([a-zA-Z]+)([+-]?\d+)", o).groups()
        v = float(v)
        if k == "g":
            Y[at[3]] += (v / 100 - 0.05) * N_UP
        elif k in "pm":                                            # the slots' flanks near the key moved out (p) or in (m), half each
            s = v / 200 * (1 if k == "p" else -1)
            for b in (0, 3):
                i = at[b]
                u, t = (X[i] - MID) @ [0.9781, 0, -0.2079], (X[i] - MID) @ N_UP
                w = np.clip((8.5 - abs(u)) / 1.5, 0, 1) * np.clip((6.0 - abs(t)) / 3.0, 0, 1)
                Y[i] += (s * np.sign(t) * w * (abs(t) > 1.0))[:, None] * N_UP
        elif k == "t":
            tilt = v / 10
        elif k == "x":
            move = v / 10
        elif k == "L":
            left = v / 100
        elif k == "push":
            push = v
    Y[at[2]] = turned(Y[at[2]], tilt, move)
    L = text.split("\n")
    if (Y != X).any():
        i0 = next(i for i, q in enumerate(L) if q.startswith("*NODE, NSET=NALL")) + 1
        for i in np.flatnonzero((Y != X).any(1)):
            L[i0 + i] = "%d,%.9g,%.9g,%.9g" % (i + 1, *Y[i])
    s = next(i for i, q in enumerate(L) if q.startswith("*STEP"))
    e = next(i for i in range(s, len(L)) if L[i].startswith("*NODE FILE"))
    who = np.full(len(X), -1)
    for b in range(7):
        who[at[b]] = b
    load = []
    for q in L[s + 4:e]:                                           # the knock's nodes: none is in turned axes
        if q and q[0] != "*":
            n, d, f = q.split(",")
            load.append(f"{n},{d},{float(f) * (1 + left if who[int(n) - 1] == 0 else 1 - left):.9g}")
    corner = np.unique(T[:, :4])
    near = lambda b, p: int((c := corner[who[corner] == b])[np.argmin(np.linalg.norm(X[c] - p, axis=1))]) + 1
    spring = [(near(2, [-304.0, 0, -28.0]), 3, 10.0), (near(2, [-293.0, 0, -41.0]), 3, 10.0), (near(0, [-296.0, 8.0, -103.9]), 1, 5.0), (near(3, [-296.0, -8.0, -103.9]), 1, 5.0)]
    extra, eid = [], len(T)
    for j, (n, d, k) in enumerate(spring):
        extra += [f"*ELEMENT, TYPE=SPRING1, ELSET=SP{j}", f"{eid + j + 1},{n}", f"*SPRING, ELSET=SP{j}", str(d), f"{k:.1f}"]                            # CalculiX refuses "10" without its point
    for n, b in (("KEYN", 2), ("HALFN", 0), ("HALFR", 3)):         # a few nodes for the key's and the halves' turn after every step
        i = at[b][(abs(X[at[b]] - MID) < [9, 20, 9]).all(1)]
        i = np.random.default_rng(1).choice(np.intersect1d(i, corner), 60, replace=False) + 1
        extra += [f"*NSET, NSET={n}", *[",".join(map(str, i[j:j + 12])) for j in range(0, 60, 12)]]
    tail = [q.replace("*NODE FILE", "*NODE FILE, FREQUENCY=99").replace("*EL FILE", "*EL FILE, FREQUENCY=99").replace("*CONTACT FILE", "*CONTACT FILE, FREQUENCY=99") for q in L[e:] if not q.startswith("*END STEP")]
    tail = [q for q in tail if q] + [q for n in ("KEYN", "HALFN", "HALFR") for q in (f"*NODE PRINT, NSET={n}", "U")] + ["*END STEP"]
    times = lambda lines, k: [(lambda n, d, v: f"{n},{d},{float(v) * k:.9g}")(*q.split(",")) for q in lines]
    step = lambda lines, inc: ["*STEP, INC=300", "*STATIC, SOLVER=PARDISO", f"{inc},1.0,1e-6,{inc}", "*CLOAD, OP=NEW", *lines, *tail]
    if push:
        k = at[2][np.linalg.norm((X[at[2]] - MID)[:, [0, 2]], axis=1) < 6.5]
        u = (X[k] - MID) @ [0.9781, 0, -0.2079]
        a, b = k[u < -2.5], k[u > 2.5]
        arm = abs(X[a, 0].mean() - X[b, 0].mean())
        f = push * 8.0 / arm
        pair = [f"{n + 1},3,{-f / len(a):.9g}" for n in a] + [f"{n + 1},3,{f / len(b):.9g}" for n in b]      # front end down, rear end up: turns it the odd way, minus about +y
        body = step(times(load + pair, FIRST), 1.0) + step(load + pair, 0.25) + step(load, 0.34)
    else:
        body = step(times(load, FIRST), 1.0) + step(load, 0.2)      # 5 % of the knock, then five steps of 19 %
    return "\n".join(L[:s] + extra + body) + "\n", Y, T, B


def history(dat, X):
    """after every load step: the key's and the grip's turn about +y, degrees"""
    out, now, rows = {}, None, {}
    for q in dat.read_text(errors="replace").splitlines():
        m = re.search(r"displacements .* for set (\w+) and time\s+(\S+)", q)
        if m:
            now = (round(float(m[2]), 4), m[1])
            rows[now] = []
        elif "total force" in q:
            now = None
        elif now and len(q.split()) == 4:
            rows[now].append([float(v) for v in q.split()])
    for (t, n), r in rows.items():
        if r:
            a = np.array(r)
            out.setdefault(t, {})[n] = round(turn(X[a[:, 0].astype(int) - 1], a[:, 1:]), 3)
    return [[t, v.get("KEYN"), v.get("HALFN"), v.get("HALFR")] for t, v in sorted(out.items())]


def run(name):
    f = HERE / "steps.json"
    text, X, T, B = deck(name)
    d = WORK / name.replace("+", "P").replace("-", "M")
    d.mkdir(parents=True, exist_ok=True)
    inp = d / f"ks_{d.name}.inp"
    same = inp.exists() and inp.read_text() == text and inp.with_suffix(".done").exists()
    if "--mesh" in sys.argv:
        print(name, "nodes", len(X), flush=True)
        return
    if not same:
        inp.write_text(text, encoding="ascii", newline="\n")
        r = ccx.run_ccx(inp, where="local", timeout_s=5400, hint={"n_nodes": len(X), "nonlinear": True})
        inp.with_suffix(".done").write_text(json.dumps(r))
    r = json.loads(inp.with_suffix(".done").read_text())
    z = ccx.read_frd(inp.with_suffix(".frd"), len(X))
    U, vm, C = z["DISP"][:, :3], ccx.von_mises(z["STRESS"]), z["CONTACT"]
    np.savez_compressed(d / "end.npz", nodes=X, disp=U, vm=vm, copen=C[:, 0], cpress=C[:, 3])
    row = {"nodes": len(X), "solve_s": round(r["secs"]), **check(X, T, B, U, C[:, 0], C[:, 3]), "u": {}}
    for b, n in enumerate(NAMES):
        i = np.unique(T[B == b])
        i = i[X[i, 2] > -60]
        i = i[~((b == 6) & (X[i, 2] > -23.0))] if b == 6 else i     # away from the lip's held end
        j = i[np.argmax(vm[i])]
        row["u"][n] = [round(float(vm[j]) / 460, 3), X[j].round(1).tolist()]
    row["steps_time_key_left_right_deg"] = history(inp.with_suffix(".dat"), X)
    out = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    out[name] = row
    f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(name, json.dumps(row), flush=True)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        if not a.startswith("--"):
            run(a)
