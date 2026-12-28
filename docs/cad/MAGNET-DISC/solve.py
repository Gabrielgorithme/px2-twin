"""MAGNET-DISC: the middle plate with the block's pocket under LEVER-MAGNET's and LEVER-LAND's loads, beside the plate as it is now (strip's pocket).

    python docs/cad/MAGNET-DISC/solve.py     -> fe.json     (tools/fe on Winder, cached; simulated, 7075-T6)

landing  1000 N up on one plate at the lever's touch, "front" and "rear" bounds: docs/cad/LEVER-MAGNET/landing.py, its cases with this pocket
body     60 N on the middle and 40 N on the outer plate, whole front of the body: docs/fe/lever_land/solid.py, the solve LEVER-LAND's verdict rests on
dry      100 N still on the guide's strip (dry fire), front and middle: docs/dryfire/mid_web/web.py's cases"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(HERE), str(REPO / "docs/cad/LEVER-MAGNET"), str(REPO / "docs/fe/lever_land")]
import block_shape as D  # noqa: E402
from tools import fe  # noqa: E402

(X0, X1), (Z0, Z1), DEP = D.POCKET["x"], D.POCKET["z"], D.POCKET["depth"]
FINE = "{a}+0.25*Max(0,Sqrt(Max(0,Abs(x-(%g))-%g)^2+Max(0,Abs(z-%g)-%g)^2+Max(0,y-%g)^2)-0.3)" % ((X0 + X1) / 2, (X1 - X0) / 2, (Z0 + Z1) / 2, (Z1 - Z0) / 2, 3.5 + DEP)
TAG = "md_4p8x2p2x1p7_b"


def body(gmsh, **a):
    """LEVER-LAND's four bodies, this pocket instead of the strip's"""
    import shape as LM
    import solid
    was, LM.pocket = LM.pocket, D.pocket
    try:
        solid.geo(gmsh, **a)
    finally:
        LM.pocket = was


def zone(X, body=None):
    """near the pocket: 0.5 round it, the slots' own edges left to their zones"""
    m = (X[:, 0] > X0 - 0.5) & (X[:, 0] < X1 + 0.5) & (X[:, 2] > -0.1) & (X[:, 2] < Z1 + 0.5) & (X[:, 1] < 7.6)
    return m & (np.hypot(X[:, 0] + 6.4, X[:, 2] - 6.7) > 2.3) & (X[:, 0] > -13.4)


def top(X, v, m):
    i = np.flatnonzero(m)
    j = i[v[i].argmax()]
    return [round(float(v[j]), 2), X[j].round(2).tolist()]


def main(only=("landing", "body", "dry")):
    """``only``: some of the three, so that their solves wait in the queue side by side; each adds its rows to the file"""
    import landing as L
    import solid as B
    out = dict(label="simulated", pocket=D.POCKET, landing={}, body={}, dry={})

    def keep():
        p = HERE / "fe.json"
        old = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
        out.update({q: {**old.get(q, {}), **out[q]} for q in ("landing", "body", "dry")})
        p.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    touch = lambda X: (np.abs(X[:, 2]) < 0.02) & (X[:, 0] > -7.75) & (X[:, 0] < -6.25)  # noqa: E731  the load's own patch
    was = json.loads((HERE.parent / "LEVER-MAGNET/landing.json").read_text())["runs"]
    for k in (1.0, 0.65) if "landing" in only else ():
        for load in ("rear", "front"):
            c = L.case(False, k, load)
            c.update(name=f"mdb_{load}_{k:g}".replace(".", "p"), geometry={"py": "block_shape:plate", "args": {"kind": "block"}, "cache_tag": TAG}, fields=c["fields"] + [FINE.format(a=0.13 * k)])
            r = fe.solve(c, quiet=True, timeout_s=5400)
            f = r.fields()
            X, v = np.asarray(f["nodes"]), np.asarray(f["vm"])
            zs = {n: top(X, v, z(X)) for n, z in L.ZONES.items() if n != "pocket"}
            zs["round the block's pocket"] = top(X, v, zone(X) & ~touch(X))
            zs["inside the block's pocket"] = top(X, v, zone(X) & (X[:, 1] < 3.5 + DEP + 0.02) & (X[:, 2] > Z0 - 0.02) & (X[:, 2] < Z1 + 0.02) & (X[:, 0] > X0 - .02) & (X[:, 0] < X1 + .02))
            now = next(q for n, q in was.items() if n.startswith(f"new, {load}") and n.endswith(f"mesh {k:g}"))
            out["landing"][f"{load}, mesh {k:g}"] = dict(MPa_per="1000 N on one plate", key=r["key"], nodes=r["n_nodes"], block=zs, strip={n: q[0] for n, q in now["zones"].items()}, strip_key=now["key"])
            keep()
            print(load, k, out["landing"][f"{load}, mesh {k:g}"], flush=True)
    now = json.loads((REPO / "docs/fe/lever_land/solid.json").read_text())
    for k in (1.0, 0.7) if "body" in only else ():
        c = B.case(k)
        c.update(name=f"mdb_body_{k:g}".replace(".", "p"), geometry={"py": "solve:body", "args": c["geometry"]["args"], "cache_tag": TAG}, fields=c["fields"] + [FINE.format(a={1.0: 0.2, 0.7: 0.16}[k]).replace("0.25*Max", "0.35*Max")] if k < 1 else c["fields"] + [FINE.format(a=0.2)])
        r = fe.solve(c, quiet=True, timeout_s=5400)
        f = r.fields()
        X, v, b = (np.asarray(f[q]) for q in ("nodes", "vm", "body"))
        n = np.zeros(len(X), bool)
        n[np.unique(np.asarray(f["tets"])[b == 0])] = True
        o = now[f"today, mesh {k:g}"]
        z = B.zones(r)
        z["mid: round the block's pocket"] = top(X, v, n & zone(X) & ~touch(X))
        g = fe.load(o["key"]).fields()                              # the strip's pocket in LEVER-LAND's own solve, read the same way
        Y, w, a = (np.asarray(g[q]) for q in ("nodes", "vm", "body"))
        m = np.zeros(len(Y), bool)
        m[np.unique(np.asarray(g["tets"])[a == 0])] = True
        o["zones"]["mid: round the block's pocket"] = top(Y, w, m & zone(Y) & ~touch(Y))
        out["body"][f"mesh {k:g}"] = dict(MPa_per="100 N on one side", key=r["key"], nodes=r["n_nodes"], block=z, strip={a: q[0] if isinstance(q, list) else q for a, q in o["zones"].items()}, strip_key=o["key"])
        keep()
        print(k, out["body"][f"mesh {k:g}"], flush=True)
    from docs.dryfire.mid_web import web as W
    for n, key in (("front", "f26964e6a639ccca"), ("middle", "bda6af5f20d75787")) if "dry" in only else ():
        c = dict(W.cases("new", 1.0)[n])
        c.update(name=f"mdb_dry_{n}", geometry={"py": "block_shape:plate", "args": {"kind": "block", "patches": []}, "cache_tag": TAG}, fields=c["fields"] + [FINE.format(a=0.2)])
        r = fe.solve(c, quiet=True, timeout_s=5400)
        f = r.fields()
        X, v = np.asarray(f["nodes"]), np.asarray(f["vm"])
        web = (X[:, 0] > -16) & (X[:, 0] < 7) & (X[:, 2] > 8) & (X[:, 2] < 23.6)
        out["dry"][n] = dict(MPa_per="100 N", key=r["key"], nodes=r["n_nodes"], block=dict(web=top(X, v, web), pocket=top(X, v, zone(X))),
                             strip=dict(web={"front": 489.3, "middle": 426.6}[n], pocket=0.02), strip_key=key)
        keep()
        print(n, out["dry"][n], flush=True)


if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or ("landing", "body", "dry"))
