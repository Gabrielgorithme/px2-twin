"""KNOB-B-MESH: u of the knob's thread, the hole's edge and the screw's core by METHOD.md, from the finished cut-outs. No solve.

    python -m docs.dryfire.knob_mesh.judge      -> judge.json     (after thread.py, edge.py, realthread.py and their gather)
Fatigue pairs the screw's squeeze alone with the shot at 2070 N (1520 N times the ringing), both driven by whole solves on the same mesh. MPa."""
import json
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.knob_mesh import edge as E
from docs.dryfire.knob_mesh import thread as T
from tools.fe import ccx

SY, SA, SU = 460.0, 338.0, 529.0
SCR = T.HERE.parents[2] / "scratch"
OUT = Path(__file__).with_suffix(".json")
PAIRS = {"smallest": ("small_clamp_coarse", "small_ring"), "largest": ("big_clamp", "big_ring"), "smallest, 1520 N, no ringing": ("small_clamp", "small_shot")}


def goodman(a, e, k=1.0):
    amp, mean = k * ccx.von_mises(e - a) / 2, k * ccx.von_mises((a + e) / 2)
    u = amp / ((SA / 2) / (1 - SA / 2 / SU)) + mean / SU
    j = int(u.argmax())
    return dict(u=round(float(u[j]), 3), half_swing_MPa=round(float(amp[j]), 1), mean_MPa=round(float(mean[j]), 1))


def row(kind, tag):
    return json.loads((SCR / f"{kind}_{tag}.json").read_text(encoding="utf-8"))


def section(key, z0=14.2, z1=14.95):
    """Pull, shear and bending of the screw's round section just below its first thread."""
    f = T.field(key)
    P = f["nodes"][f["tets"][:, :4]]
    q, vol, sig = P.mean(1), np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 6, f["stress"][f["tets"][:, :4]].mean(1)
    m = (f["body"] == 1) & (q[:, 2] > z0) & (q[:, 2] < z1)
    w, A, d = vol[m] / vol[m].sum(), np.pi * T.CORE**2, q[m][:, :2] - T.S
    return np.array([w @ sig[m, 2] * A, *[(w * sig[m, 2]) @ d[:, i] * A for i in (0, 1)], w @ sig[m, 4] * A, w @ sig[m, 5] * A])


def screw(c, e, d):
    A, W = np.pi * T.CORE**2, np.pi * T.CORE**3 / 4
    nom = lambda s: abs(s[0]) / A + np.hypot(s[1], s[2]) / W  # noqa: E731
    a, b, y = section(c), section(e), section(d)
    twist = a[0] * (0.16 * 1.0 + 0.58 * 5.35 * 0.16) / (2 * W)                                    # thread's own torque at friction 0.16, over d^3 pi / 16
    shear = np.hypot(y[3], y[4]) / A
    return dict(pull_N=[round(float(q[0])) for q in (a, b, y)], bending_Nmm=[round(float(np.hypot(q[1], q[2]))) for q in (a, b, y)], nominal_half_swing_MPa=round(float(nom(b - a) / 2), 1), u_fatigue=round(float(nom(b - a) / 2 / 256), 3),
                dry_nominal_MPa=round(float(nom(y)), 1), twist_MPa=round(float(twist), 1), u_dry_with_twist=round(float(np.sqrt(nom(y)**2 + 3 * (twist + shear)**2) / 940), 3), order="squeeze alone, shot (2070 N, or 1520 N where said), dry fire")


def ringing():
    """Worst factor of each place over every damping, direction, frequency shift, mesh and knob size (ringfactor.json)."""
    d = json.loads((T.HERE / "ringfactor.json").read_text(encoding="utf-8"))
    return {p: max(q["swing"] for n, v in d.items() if n != "label" for q in v[p].values()) for p in ("first thread", "last thread", "hole's edge", "screw's seat")}


CORNER = "bore's corner, D6.4"


def real_over_glued(bevel):
    """{place: {depth: ratio}}: the real thread's stress over the glued stand-in's at the same depth (realthread.json), the highest of the real shapes and meshes, never under 1.
    bevel: with the screw's own bevelled end (the partly formed tooth shares the load); else the screw stops dead after its last full tooth. Last: the third thread and any beyond it."""
    d = json.loads((T.HERE / "realthread.json").read_text(encoding="utf-8"))
    g = d["glued"]["0.02 mm"]
    real = [m for n, w in d.items() if n not in ("label", "glued") and ("bevelled" in n) == bevel for m in w.values()]
    out = {"first": {}, "last": {}, CORNER: {}}
    for q in T.DEPTH.values():
        k = f"at {q} mm"
        out["first"][q] = max(m["thread 1"][k] for m in real) / g["first"][k]
        out["last"][q] = max(v[k] for m in real for n, v in m.items() if n in ("thread 3", "thread 4")) / g["last"][k]
        if k in g[CORNER]:
            out[CORNER][q] = max(m[CORNER][k] for m in real) / g[CORNER][k]
    return {p: {q: round(max(1.0, v), 3) for q, v in w.items()} for p, w in out.items()}


def round_corner(d, n=72):
    """Points round the free bore's square floor corner (r 3.2, z 15)."""
    a, t = np.linspace(0, 2 * np.pi, n, endpoint=False), np.radians(np.linspace(-80, 100, 13))
    r, z = 3.2 + d * np.cos(t), 15.0 + d * np.sin(t)
    return np.stack([T.S[0] + r[:, None] * np.cos(a), T.S[1] + r[:, None] * np.sin(a), np.repeat(z[:, None], n, 1)], -1).reshape(-1, 3)


def whole_hole():
    """Everything of the bar within 13 mm of the hole's axis, the screw's seat with it: fatigue from the whole solves (both meshes), swing raised by the worst ringing factor of the hole's places."""
    from docs.dryfire.parts import tens
    from tools import fe
    k = max(ringing()[p] for p in ("hole's edge", "screw's seat"))
    r = {"swing x": k}
    for m, a, b in (("coarse", "5dc86af4e3d26ea6", "9051017ac7d9464f"), ("fine", "4a3df26ad78bcee0", "a706fba29d14d425")):
        fa, fb = (tens.sc.increments(fe.load(q))[-1][1] for q in (a, b))
        X = fb["nodes"][np.unique(fb["tets"][fb["body"] == 0])]
        X = X[np.linalg.norm(X[:, :2] - E.S, axis=1) <= 13]
        from tools.fe.twin import interpolate
        p, q = (interpolate(f["nodes"], f["tets"][f["body"] == 0], f["stress"].astype(float), X)[0] for f in (fa, fb))
        c = p + (q - p) * k
        u = ccx.von_mises(c - p) / 2 / ((SA / 2) / (1 - SA / 2 / SU)) + ccx.von_mises((p + c) / 2) / SU
        r[m] = goodman(p, c) | {"at": X[u.argmax()].round(2).tolist(), "without ringing": goodman(p, q)["u"]}
    return r


def verdict(o, bevel):
    """One number per place and event: glued result times the real thread's ratio; the largest knob by its own cut-out in a dry fire, by the coarse pair's ratio to the smallest in a shot."""
    R, ring = real_over_glued(bevel), ringing()
    r = {"real thread over glued": R, "ringing": ring, "dry fire": {}, "shots with ringing": {}}
    F = {q: T.field(row("thread", f"{q}_37")["key"]) for q in ("small_clamp", "small_shot", "small_dry", "big_dry")}
    for n, at in {**{k: (lambda d, z=z: T.round_ring(z, d)) for k, z in T.RINGS.items()}, CORNER: round_corner}.items():
        for who in ("small", "big"):
            v = [float(ccx.von_mises(T.stress_at(T.field(row("thread", f"{who}_dry_{h}")["key"]), at(0.41), 0)).max()) for h in ("75", "37")]
            r["dry fire"][f"{n}, {'smallest' if who == 'small' else 'largest'}"] = dict(MPa=round(max(v) * R[n][0.41], 1), u=round(max(v) * R[n][0.41] / SY, 3), glued_two_meshes_MPa=[round(q, 1) for q in v])
        X = at(0.13)
        a, e, y = (T.stress_at(F[q], X, 0) for q in ("small_clamp", "small_shot", "small_dry"))
        size = max(1.0, o["thread"]["largest"][f"{n}, 0.13 mm"]["u"] / o["thread"]["smallest"][f"{n}, 0.13 mm"]["u"]) if n in T.RINGS else 1.055
        k = ring.get(n + " thread", ring["first thread"])
        g, every = (goodman(a, a + (q - a) * k, R[n][0.13]) for q in (e, y))
        r["shots with ringing"][n] = dict(g, u_if_every_shot_pulled_5050_N=round(every["u"] * size, 3), largest_over_smallest=round(size, 3), u_largest=round(g["u"] * size, 3))
    R2 = max(1.0, R["first"][0.065])
    X = T.round_ring(15.0, 0.065)
    a, e = T.stress_at(F["small_clamp"], X, 0), T.stress_at(F["small_shot"], X, 0)
    r["first thread in shots if the assumed length were half"] = round(goodman(a, a + (e - a) * ring["first thread"], R2)["u"] * r["shots with ringing"]["first"]["largest_over_smallest"], 3)
    return r


def main(h_thread="37", h_edge="300"):
    o = {"label": "simulated on assumed loads; u by METHOD.md", "thread": {}, "hole's edge": {}, "screw": {}}
    for who, (c, e) in PAIRS.items():
        fc, fe_ = (T.field(row("thread", f"{q}_{h_thread}")["key"]) for q in (c, e))
        r, ring = {}, ringing()
        for n, z in T.RINGS.items():
            for d in (0.13, 0.065):
                X = T.round_ring(z, d)
                r[f"{n}, {d} mm"] = goodman(T.stress_at(fc, X, 0), T.stress_at(fe_, X, 0))
                if "1520" in who:                                # the finer whole solves, their swing raised by this place's own ringing
                    a, e_ = T.stress_at(fc, X, 0), T.stress_at(fe_, X, 0)
                    r[f"{n}, {d} mm, swing x {ring[n + ' thread']}"] = goodman(a, a + (e_ - a) * ring[n + " thread"])
        o["thread"][who] = r
        if (SCR / f"edge_{c}_{h_edge}.json").exists():
            a, b = (E.last(row("edge", f"{q}_{h_edge}")["key"])[1] for q in (c, e))
            o["hole's edge"][who] = {f"{d} mm": goodman(T.stress_at(a, E.round_edge(d), 0), T.stress_at(b, E.round_edge(d), 0)) for d in (0.13, 0.065)}
            if "1520" in who:                                    # settled place: also every node of the edge, squeeze read at the same points
                k, X = ring["hole's edge"], a["nodes"][np.unique(a["tets"][a["body"] == 0])]
                X = X[np.hypot(np.linalg.norm(X[:, :2] - E.S, axis=1) - E.RH, X[:, 2] - E.ZE) < 0.5]
                p, q = T.stress_at(a, X, 0), T.stress_at(b, X, 0)
                o["hole's edge"][who] |= {"at the edge itself": goodman(p, q), f"at the edge itself, swing x {k}": goodman(p, p + (q - p) * k)}
    for who, q in (("smallest", ("small_clamp_coarse", "small_ring", "small_dry")), ("largest", ("big_clamp", "big_ring", "big_dry")), ("smallest, 1520 N, finer whole solves", ("small_clamp", "small_shot", "small_dry"))):
        o["screw"][who] = screw(*(row("thread", f"{k}_{h_thread}")["key"] for k in q))
    o["verdict"] = verdict(o, False)
    o["verdict, screw's end bevelled"] = verdict(o, True)
    o["verdict"]["bar's hole, shots with ringing"] = whole_hole()
    n = o["screw"]["smallest"]["nominal_half_swing_MPa"], o["screw"]["largest"]["nominal_half_swing_MPa"]
    o["verdict"]["screw, shots with ringing"] = dict(half_swing_MPa=max(n), Ts_N=1520.0, u=round(max(n) / 256, 3))
    OUT.write_text(json.dumps(o, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in o.items() if k.startswith("verdict")}, indent=0))


if __name__ == "__main__":
    main(*sys.argv[1:])
