"""KNOB-ON-FLARE: the knob itself and the hole's edge read in the same solves, old flare against the longer one. Simulated on assumed loads; models and specs are topload.py's `tip`.

    python -m docs.tens_topo.knobflare read [<tip spec> ...]     the knob by places, out of a solved tip
    python -m docs.tens_topo.knobflare thread <mm> <tip spec> ...      first and last thread cut out of it, KNOB-B-MESH's method (thread.py): the settled figure is the one 0.41 mm deep
    python -m docs.tens_topo.knobflare head <mm> <radius> <tip spec> ...    corner under the screw's head cut out of it, sharp (0) or with the standard's least radius
    python -m docs.tens_topo.knobflare root <mm> <tip spec> ...        the same tip solved again with the front of the spigot's R0.4 root meshed at <mm> as well (kept in topload's rows as <spec>+root<mm>)
    python -m docs.tens_topo.knobflare ring <mm> <solved root spec>[/R0.6 | /R0.5T2] ...      the root alone, cut out of that solve inside the foot's contact: linear, seconds; for ranking rounds under one driver. A strength figure only if the driver has the same round (0 to 2 % off; else 5 to 9 %)
    python -m docs.tens_topo.knobflare shot <root spec, squeeze alone> <same, 2070 N>      fatigue at the spigot's root: 2070 N is the 1520 N shot with more ringing than any place shows
    python -m docs.tens_topo.knobflare knobs      STEP of the smallest and largest knob with the R0.6 root, on their own axis as knob_b/export.py's
-> scratch/knobflare/*.json; `gather` -> knobflare.json"""
from __future__ import annotations

import json
import sys

import numpy as np

from docs.tens_topo import topload as TL

S, REPO = TL.S, TL.REPO
OUT, TMP = TL.B.HERE / "knobflare.json", REPO / "scratch/knobflare"


def places(X, neck=15.0):
    """Places of the knob. The thread is glued: its two end edges are endless peaks of the model (KNOB-B-MESH), so the knob is also read away from them."""
    r, z = np.hypot(*(X[:, :2] - S).T), X[:, 2]
    first, last = np.hypot(r - 2.53, z - neck), np.hypot(r - 2.53, z - 18.25)
    core = (r < 3.1) & (z > neck - 0.05) & (z < 18.7)
    return {"first thread": first < 0.45, "last thread": last < 0.45, "thread between": core & (first >= 0.45) & (last >= 0.45), "bore corner": np.hypot(r - 3.2, z - neck) < 0.25,
            "spigot's wall": (r > 5.5) & (z < 18.55), "spigot's root and foot": (r > 5.5) & (z >= 18.55) & (z < 19.4), "groove": (z >= 19.4) & (r > 5.5)}


def knob_read(f, neck=15.0):
    X, v, t = f["nodes"], f["vm"], f["tets"]
    on = np.zeros(len(X), bool)
    on[np.unique(t[f["body"] == 1])] = True
    o = {}
    for k, m in places(X, neck).items():
        i = np.flatnonzero(on & m)
        if len(i):
            i = i[v[i].argmax()]
            o[k] = [round(float(v[i]), 1), *X[i].round(2).tolist()]
    mean = v[t].mean(1)
    o["highest element mean"] = round(float(mean[f["body"] == 1].max()), 1)
    return o


def load(key):
    from docs.dryfire.knob_b import model as K
    from tools import fe
    return K.T.sc.increments(fe.load(key))[-1][1]


def rows():
    d = json.loads(TL.OUT.read_text(encoding="utf-8"))["tip"]
    for p in TL.TMP.glob("tip_*.json"):
        q = json.loads(p.read_text(encoding="utf-8"))
        d[q["spec"]] = q["row"]
    return d


def put(kind, name, row):
    TMP.mkdir(parents=True, exist_ok=True)
    (TMP / f"{kind}_{TL.label(name).replace("/", "_")}.json").write_text(json.dumps({"kind": kind, "name": name, "row": row}, default=float), encoding="utf-8", newline="\n")
    print("DONE", kind, name, json.dumps(row, default=float), flush=True)


def thread(h, spec):
    from docs.dryfire.knob_mesh import thread as TH
    from tools import fe
    n = "kof_" + TL.J.hashlib.sha256(spec.encode()).hexdigest()[:10]
    TH.DRIVERS[n] = (rows()[spec]["key"], dict(floor=float(spec.split(",")[0])))
    r = fe.solve(TH.case(n, float(h)), where="local", timeout_s=1500, quiet=True)
    put("thread", f"{spec} cut-out {h}", dict(key=r["key"], driver=TH.DRIVERS[n][0], nodes=r["n_nodes"], warnings=r["warnings"], **TH.read(r["key"])))


ROOT = 314.0                                                     # deg from the pull: the middle of the root's high arc, both flares


def root(h, spec):
    """spec: a tip spec, with +R0.6 or +R0.5T2 behind it for another round at the spigot's root (knob_b/model.py: root, tall)."""
    from tools import fe
    spec0, _, R = spec.partition("+R")
    h, c = float(h), TL.tip_case(spec0)
    if R:
        R, _, tall = R.partition("T")
        c["geometry"]["args"] |= dict(root=float(R), **({"tall": float(tall)} if tall else {}))
        c["name"] += f"_R{R}T{tall}".replace(".", "p")
    D = np.asarray(TL.J.P.M.D)
    a = np.arctan2(D[1], D[0]) + np.radians(ROOT)
    p = S + 6.68 * np.array([np.cos(a), np.sin(a)])
    rr = f"Sqrt((x-({S[0]}))^2+(y-({S[1]}))^2)"
    c["name"] += f"_root{int(h * 1000)}"
    c["fields"] = c["fields"] + [f"{h} + 0.25*Max(0, Sqrt(({rr}-6.68)^2+(z-18.8)^2)-0.25) + 0.25*Max(0, Sqrt((x-({p[0]}))^2+(y-({p[1]}))^2)-1.5)"]
    c["refine"] = c["refine"] + [dict(at=[float(p[0]), float(p[1]), 18.8], r=0.0, h=h)]
    r = fe.solve(c, where=TL.WHERE, timeout_s=3600, quiet=True)
    t, f = TL.last(r)
    g = c["geometry"]["args"]
    TL.put("tip", f"{spec}+root{h}", dict(key=r["key"], driver=c["fix"][0]["field_key"], load_fraction=t, nodes=r["n_nodes"], equilibrium_error_pct=r["reaction_audit"].get("equilibrium_error_pct"), warnings=r["warnings"],
                                          **TL.read_hole(f, TL.LONG if g["shape"] == "flare" else 19.0 - g.get("flare", 19.0 - TL.ZF)), knob=knob_read(f), highest_knob_node=round(float(f["vm"][np.unique(f["tets"][f["body"] == 1])].max()), 1), screw_section=TL.screw_section(f)))


def ring_geometry(gmsh, root=0.4, tall=0.0):
    from docs.dryfire.knob_b import model as K
    occ = gmsh.model.occ
    old, K.M.bar = K.M.bar, lambda q: [(3, q.model.occ.addBox(*(S - 15), K.Z0, 30, 30, K.Z1 - K.Z0))]
    try:
        K.knob(gmsh, **dict(K.PICK, root=root, tall=tall))
    finally:
        K.M.bar = old
    v = [e for e in gmsh.model.getEntities(3)]
    knob = max(v, key=lambda e: gmsh.model.getBoundingBox(*e)[5])
    occ.remove([e for e in v if e != knob], recursive=True)
    q = occ.intersect([knob], occ.cut([(3, occ.addCylinder(*S, RZ0, 0, 0, RZ1 - RZ0, RO))], [(3, occ.addCylinder(*S, 10, 0, 0, 15, RI))])[0])[0]
    K.M.one(q, "ring")
    occ.synchronize()


RI, RO, RZ0, RZ1 = 5.0, 7.13, 16.9, 20.2                         # inside the mouth (7.145) and above the wall: nothing touches the ring


def ring(h, spec):
    from tools import fe
    from docs.dryfire.knob_mesh import edge as E
    h = float(h)
    q, _, R = spec.partition("/R")
    key = rows()[q]["key"]
    R, _, tall = (R or "0.4").partition("T")
    g = dict(root=float(R), tall=float(tall or 0))
    D = np.asarray(TL.J.P.M.D)
    a = np.arctan2(D[1], D[0]) + np.radians(ROOT)
    p = S + 6.6 * np.array([np.cos(a), np.sin(a)])
    rr = f"Sqrt((x-({S[0]}))^2+(y-({S[1]}))^2)"
    al = {"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": 460.0}
    cut = [fe.plane("z", RZ0, body=0), fe.plane("z", RZ1, body=0), fe.cyl([*S, 0], [0, 0, 1], RI, tol=0.02, body=0), fe.cyl([*S, 0], [0, 0, 1], RO, tol=0.005, body=0, box=[[-260, 0, 19.0], [-170, 60, RZ1]])]
    c = dict(name=f"KOF_ring_{TL.J.hashlib.sha256(spec.encode()).hexdigest()[:10]}_{int(h * 1000)}", h=0.6, curvature=0, converge=False, second_order_linear=1, high_order_optimize=0, loads=[], material=al,
             fields=[f"{h} + 0.25*Max(0, Sqrt(({rr}-6.65)^2+0.15*(z-18.7)^2)-0.3) + 0.15*Max(0, Sqrt((x-({p[0]}))^2+(y-({p[1]}))^2)-2)"], refine=[dict(at=[float(p[0]), float(p[1]), 18.8], r=0.0, h=h)],
             geometry={"py": "docs.tens_topo.knobflare:ring_geometry", "cache_tag": "r1", "args": g}, fix=[fe.fix_field(q, key, body=1) for q in cut])
    r = fe.solve(c, where="local", timeout_s=600, quiet=True)
    f = np.load(__import__("tools.fe.case", fromlist=["settings"]).settings()["cache"] / r["key"] / "fields.npz")
    X, v = f["nodes"], TL.P.vm(f["stress"])
    rad = np.hypot(*(X[:, :2] - S).T)
    m = np.flatnonzero((rad > 6.2) & (X[:, 2] > 17.4) & (X[:, 2] < 19.3) & (np.hypot(rad - RO, X[:, 2] - 19.0) > 0.2))   # not the corner the cut itself makes
    k = m[v[m].argmax()]
    put("ring", f"{spec} mesh {h}", dict(key=r["key"], driver=key, nodes=len(X), warnings=r["warnings"], peak=round(float(v[k]), 1), at=X[k].round(2).tolist(), radius=round(float(rad[k]), 2), deg_from_pull=E.angle(X[k])))


ZH0, ZH1 = 12.3, 14.6                                            # above the seat's contact, below the first thread


def head_geometry(gmsh, a, radius):
    """The screw alone between two flat cuts: cone r = a - z up to r 3.0, flat ring, core; `radius` in the corner."""
    occ, c = gmsh.model.occ, 2.53
    z = a - 3.0
    v = occ.fuse([(3, occ.addCone(*S, ZH0, 0, 0, z - ZH0, a - ZH0, 3.0))], [(3, occ.addCylinder(*S, ZH0, 0, 0, ZH1 - ZH0, c))])[0]
    if radius:
        ring = occ.cut([(3, occ.addCylinder(*S, z - 0.05, 0, 0, radius + 0.05, c + radius))], [(3, occ.addTorus(*S, z + radius, c + radius, radius)), (3, occ.addCylinder(*S, z - 1, 0, 0, 3, c - 0.2))])[0]
        v = occ.fuse(v, ring)[0]
    occ.synchronize()
    if len(gmsh.model.getEntities(3)) != 1:
        raise RuntimeError(f"bodies {gmsh.model.getEntities(3)}")


def head(h, radius, spec):
    """spec: a tip spec, or whole/<spec> for a whole solve (its cable N of 1: the squeeze alone). Fine on 1.2 mm of the arc, where the driver's own corner reads highest; coarser round the rest."""
    from tools import fe
    h, radius = float(h), float(radius)
    what, _, q = spec.rpartition("/")
    key = json.loads(TL.OUT.read_text(encoding="utf-8"))["whole"][q]["key"] if what else rows()[spec]["key"]
    a = 9.0 + 13.6 / 2 + float(q.split(",")[2]) / 1000
    g = load(key)
    on = np.unique(g["tets"][g["body"] == 2])
    on = on[(abs(g["nodes"][on, 2] - a + 3.0) < 0.1) & (np.hypot(*(g["nodes"][on, :2] - S).T) < 2.8)]
    d = g["nodes"][on[g["vm"][on].argmax()], :2] - S
    hot = S + 2.53 * d / np.hypot(*d)
    rr = f"Sqrt((x-({S[0]}))^2+(y-({S[1]}))^2)"
    c = dict(name=f"KOF_head_{TL.J.hashlib.sha256(spec.encode()).hexdigest()[:10]}_{int(h * 1000)}_{int(radius * 100)}", h=0.5, curvature=0, converge=False, second_order_linear=1, high_order_optimize=0, loads=[],
             refine=[dict(at=[float(hot[0]), float(hot[1]), a - 3.0], r=0.0, h=h)],
             fields=[f"{h} + 0.25*Max(0, Sqrt(({rr}-{2.53 + radius / 2})^2+(z-{a - 3.0 + radius / 2})^2)-{max(radius, 0.05)}) + 0.15*Max(0, Sqrt((x-({hot[0]}))^2+(y-({hot[1]}))^2)-0.6)"],
             geometry={"py": "docs.tens_topo.knobflare:head_geometry", "cache_tag": "h1", "args": dict(a=a, radius=radius)}, material={"name": "steel 10.9", "E": 210000.0, "nu": 0.30, "Sy": 940.0},
             fix=[fe.fix_field(fe.plane("z", ZH0), key, body=2), fe.fix_field(fe.plane("z", ZH1), key, body=2)])
    r = fe.solve(c, where="local", timeout_s=900, quiet=True)
    f = np.load(__import__("tools.fe.case", fromlist=["settings"]).settings()["cache"] / r["key"] / "fields.npz")
    X, v = f["nodes"], TL.P.vm(f["stress"])
    m = np.flatnonzero(abs(X[:, 2] - a + 3.0 - radius / 2) < 0.3)
    k = m[v[m].argmax()]
    # depth: along the 45 degree line from the fillet's middle (or the corner) into the metal, through the highest place
    u = (X[k, :2] - S) / np.hypot(*(X[k, :2] - S))
    r0, z0 = 2.53 + radius * (1 - np.sqrt(0.5)), a - 3.0 + radius * (1 - np.sqrt(0.5))
    dep = np.array([0.02, 0.05, 0.1, 0.2, 0.4])
    from tools.fe.twin import interpolate
    P = np.array([[*(S + u * (r0 - t * np.sqrt(0.5))), z0 - t * np.sqrt(0.5)] for t in dep])
    s, _ = interpolate(X, f["tets"], f["stress"].astype(float), P)
    # nominal: pull and bending of the core 0.5 to 1.2 mm above the corner
    t = f["tets"]
    q4 = X[t[:, :4]]
    vol, mid, sig = np.abs(np.linalg.det(q4[:, 1:] - q4[:, :1])) / 6, q4.mean(1), f["stress"][t[:, :4]].mean(1)
    w = (mid[:, 2] > a - 2.5) & (mid[:, 2] < a - 1.8)
    vw, A = vol[w] / vol[w].sum(), np.pi * 2.53**2
    pull = float(vw @ sig[w, 2] * A)
    M = float(np.hypot(*[(vw * sig[w, 2]) @ (mid[w][:, i] - S[i]) * A for i in (0, 1)]))
    put("head", f"{spec} mesh {h} radius {radius}", dict(key=r["key"], driver=key, nodes=len(X), warnings=r["warnings"], peak=round(float(v[k]), 1), at=X[k].round(2).tolist(), pull_N=round(pull), bending_Nmm=round(M),
                                                       nominal_MPa=round(pull / A + 4 * M / (np.pi * 2.53**3), 1), MPa_at_depth_mm={str(q): round(float(e), 1) for q, e in zip(dep, TL.P.vm(s))}))


def shot(a, b):
    from docs.dryfire.knob_mesh import judge as KJ
    from docs.dryfire.knob_mesh.thread import stress_at
    f, g = load(rows()[a]["key"]), load(rows()[b]["key"])
    X = g["nodes"][np.unique(g["tets"][g["body"] == 1])]
    o = {}
    for k in ("spigot's root and foot", "spigot's wall"):
        P = X[places(X)[k]]
        from tools.fe.twin import interpolate
        p, off = interpolate(f["nodes"], f["tets"][f["body"] == 1], f["stress"].astype(float), P)
        q, _ = interpolate(g["nodes"], g["tets"][g["body"] == 1], g["stress"].astype(float), P)
        o[k] = KJ.goodman(p, q) | {"farthest point moved onto the other mesh, mm": round(float(off.max()), 4)}
    put("shot", b, dict(squeeze=rows()[a]["key"], shot=rows()[b]["key"], **o))


def knobs():
    import gmsh
    from docs.dryfire.knob_b import export as X
    for name, floor in (("smallest_D16.6", 16.6), ("largest_D19.0", 19.0)):
        occ, ids = X.start(dict(floor=floor, root=0.6))
        try:
            occ.remove([(3, ids[0]), (3, ids[2])], recursive=True)
            occ.translate([(3, ids[1])], -S[0], -S[1], -X.B.Z1)
            occ.synchronize()
            p = X.B.HERE / f"CableKnob_{name}_root0.6.step"
            gmsh.write(str(p))
        finally:
            gmsh.finalize()
        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
        r, was = X.read(p), X.read(X.B.HERE / f"CableKnob_{name}.step")
        put("step", p.name, dict(bodies=r["bodies"], mm3=r["mm3"], mm3_with_R0p4=was["mm3"], box=r["box"], box_with_R0p4=was["box"]))


def gather():
    d = {"label": "simulated on assumed loads; MPa; specs as topload.json's tip"}
    for p in sorted(TMP.glob("*.json")):
        q = json.loads(p.read_text(encoding="utf-8"))
        d.setdefault(q["kind"], {})[q["name"]] = q["row"]
    d["knob"] = {k: dict(key=v["key"], hole=max(v["flank at 280 deg"][0], v["flank at 80 deg"][0]), **knob_read(load(v["key"]))) for k, v in rows().items() if (",5350" in k or "@flare" in k) and ",1@" not in k}
    OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def main():
    what, a = sys.argv[1], sys.argv[2:]
    if what in ("gather", "shot", "knobs"):
        return globals()[what](*a)
    if what != "read":
        n = {"thread": 1, "root": 1, "ring": 1, "head": 2}[what]
        for q in a[n:]:
            globals()[what](*a[:n], q)
        return None
    d = rows()
    for q in a or d:
        o = knob_read(load(d[q]["key"]))
        print(f"{q:45s} hole {max(d[q]['flank at 280 deg'][0], d[q]['flank at 80 deg'][0]):6.1f}", {k: (v[0] if isinstance(v, list) else v) for k, v in o.items()}, flush=True)


if __name__ == "__main__":
    main()
