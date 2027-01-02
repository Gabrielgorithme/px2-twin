"""STOP-98A-CAP: reads the solves of squash.py -> squash.json. See squash.py for the model.

Energy the block has taken at each lug angle = integral of the lug's torque; the shot's energy (SEAR-CAD's, 246.7 mJ at 408 N, 428.1 mJ at
600 N) gives the angle it stops at. E_c = the bench coupon's own reading, from the coupon solved in the same rubber. Squash = how much
shorter the block's depth gets on the mid plane, at the worst radius. Stretch = largest tensile nominal strain.
    python -m docs.fe.stop_block.post"""
import json
import math
import re

import numpy as np
from scipy.optimize import brentq

from docs.fe.stop_block.squash import CASES, HERE, SHOT, WORK, rot, s

EC = (40.3, 42.3, 111.0, 200.0)
CAD_T = (2.8477, 5.5069)                            # the block's depth at r 6.0 and 9.75
G = 0.1381966011250105 + (0.5854101966249685 - 0.1381966011250105) * np.eye(4)


def read(name):
    d = WORK / name
    z = np.load(d / "mesh.npz")
    X = z["X"]
    steps, cur, kind = [], None, None
    for ln in open(d / f"{name}.dat"):
        if "for set" in ln:
            kind = ln.split("for set")[1].split()[0] + ln.split()[0][0]
            if kind == "LUGf":
                cur = {}
                steps.append(cur)
            cur[kind] = []
        elif ln.strip() and kind and ln.split()[0].isdigit():
            cur[kind].append([float(v) for v in ln.split()])
    steps = [q for q in steps if q.get("TPUd")]
    return z, X, [{k: np.array(v) for k, v in q.items()} for q in steps]


def grads(z, X, U):
    """Largest principal stretch and the smallest, at the four integration points of every element, with their volumes."""
    t = z["tets"]
    dN = np.zeros((4, 10, 4))
    e = [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)]
    for g, L in enumerate(G):
        for i in range(4):
            dN[g, i, i] = 4 * L[i] - 1
        for k, (i, j) in enumerate(e):
            dN[g, 4 + k, i], dN[g, 4 + k, j] = 4 * L[j], 4 * L[i]
    d3 = dN[:, :, 1:] - dN[:, :, :1]
    J = np.einsum("eni,gnj->egij", X[t], d3)
    F = np.eye(3) + np.einsum("eni,gnj->egij", U[t], d3) @ np.linalg.inv(J)
    sv = np.linalg.svd(F, compute_uv=False)
    return sv[..., 0].ravel(), sv[..., 2].ravel(), np.abs(np.linalg.det(J)).ravel() / 24


def coupon(name):
    _, X, st = read(name)
    F = [4 * abs(q["LUGf"][:, 3].sum()) for q in st]
    d = [0.2, 0.4, 0.6, 0.8][:len(F)]
    assert len(F) == 4, name
    return {"E_c_at_20pct": F[3] / 100 / 0.2, "E_c_at_5_10_15pct": [round(f / 100 / (a / 4), 1) for f, a in zip(F[:3], d)]}


def block(name):
    c = CASES[name]
    z, X, st = read(name)
    k = 1 if c.get("full") else 2
    th, T, rows = [0.0], [0.0], []
    sec = np.nonzero(abs(X[:, 0] - 4.05) < (0.25 if c.get("full") else 1e-5))[0]
    sec = np.intersect1d(sec, z["tpu"])
    fr = sec[abs(X[sec, 2]) < 0.06]
    tt = lambda y: CAD_T[0] + (CAD_T[1] - CAD_T[0]) * (y - 6.0) / 3.75
    bk = sec[(abs(X[sec, 2] - tt(X[sec, 1])) < 0.06) & (X[sec, 1] <= 9.751)]
    y0 = s.off(s.F, -c.get("bar", 4.0), 0)[1 - 1]          # where the bar starts, along the block
    for a, q in zip(z["path"], st):
        i = q["LUGf"][:, 0].astype(int) - 1
        P = rot(X[i], math.radians(a))
        f = q["LUGf"][:, 1:]
        th.append(a)
        T.append(k * abs((P[:, 1] * f[:, 2] - P[:, 2] * f[:, 1]).sum()))
        U = np.zeros_like(X)
        U[q["TPUd"][:, 0].astype(int) - 1] = q["TPUd"][:, 1:]
        ys = np.linspace(6.05, 9.7, 74)
        on = lambda n, v: np.interp(ys, X[n[o := np.argsort(X[n, 1])], 1], v[n[o]])
        sq = (on(fr, U[:, 2]) - on(bk, U[:, 2])) / tt(ys)
        l1, l3, w = grads(z, X, U)
        o = np.argsort(-l1)
        cut = l1[o][np.searchsorted(np.cumsum(w[o]), 0.005 * w.sum())]
        tp = z["tpu"]
        rows.append(dict(squash=float(sq[ys >= y0].max()), squash_all=float(sq.max()), at_r=float(ys[sq.argmax()]), back_sag=float(on(bk, U[:, 2]).max()),
                         stretch=float(cut - 1), stretch_peak=float(l1.max() - 1), crush_peak=float(1 - l3.min()),
                         bulge_in=float(6.0 - (X + U)[tp][X[tp, 2] < 4, 1].min()), bulge_side=float(-(X + U)[tp, 0].min())))
    return np.array(th), np.array(T), None, rows, len(z["tpu"])


def law(E, U, strip=0.2):
    """Session 18's law (force = E x strain, back rigid everywhere) on the block as saved."""
    r = np.linspace(6 + strip, 9.75 - strip, 2001)
    t = CAD_T[0] + (CAD_T[1] - CAD_T[0]) * (r - 6) / 3.75
    sn = math.sqrt(2 * U / (E * 8.1 * np.trapezoid(r * r / t, r)))
    return {"strain": round(float((r * sn / t).max()), 3), "stop_deg": round(-33.4 - math.degrees(math.asin(sn)), 2)}


def main():
    """Everything the handoff quotes, from the bricks; the tetrahedra (with hook and spacer) are the check of torque against angle."""
    from docs.fe.stop_block import brick as K
    cp = {n: coupon(n) for n in CASES if n.startswith("coupon") and (WORK / n / f"{n}.dat").exists()}
    ref = cp["coupon_printed"]["E_c_at_20pct"]
    out = {"_label": "simulated; rubber laws, friction and nu assumed. E_c = what the dry bench coupon (item 7) would read at 20 %",
           "shots_mJ": {k: round(v, 1) for k, v in SHOT.items()}, "room_deg": K.ROOM,
           "coupon": {k: {a: (round(b, 1) if isinstance(b, float) else b) for a, b in v.items()} for k, v in cp.items()},
           "E_c_of_listed_softest_42.3": round(42.3 * ref / cp["coupon_printed_mu05"]["E_c_at_20pct"], 1),
           "law_on_saved_block": {str(E): {k: law(E, U) for k, U in SHOT.items()} for E in EC}, "brick": {}, "tet_torque": {}}
    soft = out["E_c_of_listed_softest_42.3"]
    for n in K.CASES:
        try:
            c = K.load(n)
        except FileNotFoundError:
            continue
        if c[0][-1] < 13:
            out["brick"][n] = {"stopped_at_deg": float(c[0][-1]), "torque": [round(float(v)) for v in c[1]]}
            continue
        r = cp["coupon_" + n]["E_c_at_20pct"] if n in ("neo", "sheet") else ref
        g = lambda E: min(v["holds_ratio"] for v in K.stop(n, E / r, c).values())
        d = {"last_deg": float(c[0][-1]), "torque": [round(float(v)) for v in c[1]], "E_c_for_ratio_1.25": round(1.25 * 65.0 / g(65.0), 1),
             "shots": {str(E): K.stop(n, E / r, c) for E in (40.3, soft, 65.0, 111.0, 200.0)}}
        sq = lambda E: K.stop(n, E / r, c)["408"].get("squash", 1.0) - 0.85 * 0.25
        d["E_c_for_squash_0.2125_at_408"] = round(brentq(sq, 60, 250), 1) if sq(250) < 0 else None
        out["brick"][n] = d
        print(n, "1.25 at E_c", d["E_c_for_ratio_1.25"], "0.2125 at", d["E_c_for_squash_0.2125_at_408"], {E: [(k, float(v["holds_ratio"]), v.get("squash"), v.get("squash_mean"), v.get("stop_deg")) for k, v in s_.items()] for E, s_ in d["shots"].items()})
    for n in CASES:
        if not n.startswith("coupon") and (WORK / n / f"{n}.dat").exists():
            b = block(n)
            out["tet_torque"][n] = {"deg": [float(v) for v in b[0]], "torque": [round(float(v)) for v in b[1]], "slid_out_mm": [round(q["bulge_side"], 2) for q in b[3]]}
            print(n, out["tet_torque"][n])
    (HERE / "squash.json").write_text(re.sub(r"\[[^\[\]{}]*\]", lambda m: " ".join(m[0].split()), json.dumps(out, indent=1, default=float)) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
