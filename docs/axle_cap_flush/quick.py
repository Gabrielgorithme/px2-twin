"""AXLE-CAP-FLUSH: a second solver for the same decks. It reads the CalculiX input file itself (nodes, 10-node tets, surfaces, contact stiffness,
friction, loads, holds, the shrunk screws, the yield curve) and solves it here, with penalty contact at 7 points per face, small sliding, Coulomb friction
by return mapping. Same mesh, same loads, other code: a check on CalculiX's answer, and an answer while Winder's queue is long. Under 3 GB.

    python -m docs.axle_cap_flush.quick <name>[=<deck.inp or fe_cache folder>] ...     name as model.py's cases: closed:dry:2.0, sunk:0.1:3200:4750:h2.3 ...
                                                                                     -> quick.json"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree

from docs.axle_cap_flush import model as A
from docs.dryfire.cap_screws import model as M
from docs.limb_press.press import Solver, assemble
from px2_twin.sims.carriage_statics import fe_tet10 as T
from tools.fe.case import settings
from tools.fe.mesh import finish

OUT = A.HERE / "quick.json"
FACE = {1: (0, 1, 2, 4, 5, 6), 2: (0, 3, 1, 7, 8, 4), 3: (1, 3, 2, 8, 9, 5), 4: (2, 3, 0, 9, 7, 6)}
_s = np.sqrt(15.0)
_a, _b = (6 - _s) / 21, (6 + _s) / 21
Q7 = np.array([[1 / 3, 1 / 3], [_a, _a], [1 - 2 * _a, _a], [_a, 1 - 2 * _a], [_b, _b], [1 - 2 * _b, _b], [_b, 1 - 2 * _b]])
W7 = np.array([9 / 40] + [(155 - _s) / 1200] * 3 + [(155 + _s) / 1200] * 3)


def parse(path):
    d = dict(E={}, mat={}, shrink={}, surf={}, pairs=[], nset={}, fix=[], trans={}, loads=[], plastic={})
    cur, sub, mode = None, None, None
    for ln in Path(path).read_text(encoding="ascii").splitlines():
        if ln.startswith("*"):
            key = ln[1:].split(",")[0].strip().upper()
            o = dict(re.findall(r"(\w+)=([^,\s]+)", ln))
            mode = key
            if key == "NODE" and "NSET" in o:
                nodes = []
            elif key == "ELEMENT":
                cur = int(o["ELSET"][1:])
                d["E"][cur] = []
            elif key == "MATERIAL":
                sub = o["NAME"]
            elif key == "SURFACE":
                cur = o["NAME"]
                d["surf"][cur] = []
            elif key == "SURFACE INTERACTION":
                si = dict(k=None, mu=0.0, kt=0.0)
            elif key == "NSET":
                cur = o["NSET"]
                d["nset"][cur] = []
            elif key == "TRANSFORM":
                cur = o["NSET"]
            elif key == "CLOAD":
                d["loads"].append([])
            elif key == "PLASTIC":
                d["plastic"][sub] = []
            continue
        v = [x for x in ln.split(",") if x.strip()]
        if mode == "NODE":
            nodes.append([float(x) for x in v[1:4]])
        elif mode == "ELEMENT":
            d["E"][cur].append([int(x) for x in v])
        elif mode == "ELASTIC":
            d["mat"][sub] = (float(v[0]), float(v[1]))
        elif mode == "PLASTIC":
            d["plastic"][sub].append((float(v[0]), float(v[1])))
        elif mode == "EXPANSION":
            d["shrink"][sub] = float(v[1])
        elif mode == "SURFACE":
            d["surf"][cur].append((int(v[0]), int(v[1].strip()[1:])))
        elif mode == "SURFACE BEHAVIOR":
            si["k"] = float(v[0])
        elif mode == "FRICTION":
            si["mu"], si["kt"] = float(v[0]), float(v[1])
        elif mode == "CONTACT PAIR":
            d["pairs"].append((v[0].strip(), v[1].strip(), si))
        elif mode == "NSET":
            d["nset"][cur] += [int(x) - 1 for x in v]
        elif mode == "TRANSFORM":
            d["trans"][cur] = [float(x) for x in v[:3]]
        elif mode == "BOUNDARY":
            d["fix"].append((v[0].strip(), int(v[1])))
        elif mode == "CLOAD":
            d["loads"][-1].append((int(v[0]) - 1, int(v[1]) - 1, float(v[2])))
    d["X"] = np.array(nodes)
    return d


def shp(r, s):
    t = 1 - r - s
    return np.stack([t * (2 * t - 1), r * (2 * r - 1), s * (2 * s - 1), 4 * t * r, 4 * r * s, 4 * s * t], -1)


def dshp(r, s):
    t = 1 - r - s
    z = 0 * r
    return (np.stack([1 - 4 * t, 4 * r - 1, z, 4 * (t - r), 4 * s, -4 * s], -1), np.stack([1 - 4 * t, z, 4 * s - 1, -4 * r, 4 * r, 4 * (t - s)], -1))


def pair(X, S, Mf, reach=0.35):
    """contact points of the slave faces: rows for the gap, normal, weight, and where each sits on the master (nearest point of its curved faces)"""
    N = shp(Q7[:, 0], Q7[:, 1])
    dr, ds = dshp(Q7[:, 0], Q7[:, 1])
    P = np.einsum("qn,fnk->fqk", N, X[S]).reshape(-1, 3)
    J = np.cross(np.einsum("qn,fnk->fqk", dr, X[S]), np.einsum("qn,fnk->fqk", ds, X[S]))
    w = (np.linalg.norm(J, axis=2) * 0.5 * W7).ravel()
    ns = (J / np.linalg.norm(J, axis=2)[..., None]).reshape(-1, 3)
    kd = cKDTree(X[Mf[:, :3]].mean(1))
    cand = kd.query(P, k=min(10, len(Mf)))[1]
    best = np.full(len(P), 1e9)
    keep = [np.zeros(len(P), int), np.zeros(len(P)), np.zeros(len(P))]
    for c in cand.T:
        F = X[Mf[c]]
        r = np.full(len(P), 1 / 3)
        s = r.copy()
        for _ in range(12):
            d1, d2 = dshp(r, s)
            e = P - np.einsum("pn,pnk->pk", shp(r, s), F)
            a, b = np.einsum("pn,pnk->pk", d1, F), np.einsum("pn,pnk->pk", d2, F)
            aa, bb, ab, ea, eb = (a * a).sum(1), (b * b).sum(1), (a * b).sum(1), (e * a).sum(1), (e * b).sum(1)
            D = aa * bb - ab * ab
            r = np.clip(r + (bb * ea - ab * eb) / D, -0.02, 1.02)
            s = np.clip(s + (aa * eb - ab * ea) / D, -0.02, 1.02)
            o = np.maximum(r + s - 1.02, 0) / 2
            r, s = r - o, s - o
        dist = np.linalg.norm(P - np.einsum("pn,pnk->pk", shp(r, s), F), axis=1)
        m = dist < best - 1e-9
        best[m] = dist[m]
        for k, v in zip(keep, (c, r, s)):
            k[m] = v[m]
    f, r, s = keep
    F = X[Mf[f]]
    d1, d2 = dshp(r, s)
    n = np.cross(np.einsum("pn,pnk->pk", d1, F), np.einsum("pn,pnk->pk", d2, F))
    n /= np.linalg.norm(n, axis=1)[:, None]
    g = ((P - np.einsum("pn,pnk->pk", shp(r, s), F)) * n).sum(1)
    off = np.linalg.norm(P - np.einsum("pn,pnk->pk", shp(r, s), F) - g[:, None] * n, axis=1)
    ok = (off < 0.05) & (abs(g) < reach) & ((ns * n).sum(1) < -0.5)
    p = np.repeat(np.arange(len(P)), 12)
    q = np.hstack([np.repeat(S, 7, 0), Mf[f]]).ravel()
    v = np.hstack([np.tile(N, (len(S), 1)), -shp(r, s)]).ravel()
    B = sp.csr_matrix((v, (p, q)), shape=(len(P), len(X)))
    return B[ok], n[ok], g[ok], w[ok]


M6 = np.diag([1, 1, 1, 0.5, 0.5, 0.5])
DEV = np.eye(6)
DEV[:3, :3] -= 1 / 3


class Metal:
    """von Mises metal with straight-line hardening, at the 4 points of each tet of one body (engineering shears), radial return"""

    def __init__(self, tet, gl, vol, E, nu, curve):
        self.B = [T._B_at(gl, L) for L in T._GP4]
        self.tet, self.vol, self.G = tet, vol, E / 2 / (1 + nu)
        self.D = T._iso_D(E, nu)
        self.sy, self.H = curve[0][0], (curve[1][0] - curve[0][0]) / (curve[1][1] - curve[0][1])
        self.ep, self.al = np.zeros((4, len(tet), 6)), np.zeros((4, len(tet)))
        self.dof = (3 * tet[:, :, None] + np.arange(3)).reshape(len(tet), 30)

    def __call__(self, u, tangent=True):
        n3, ue, f, ke = len(u), u[self.dof], np.zeros(len(u)), np.zeros((len(self.tet), 30, 30))
        self.sig, self.new = np.zeros_like(self.ep), (np.zeros_like(self.ep), np.zeros_like(self.al))
        for g, B in enumerate(self.B):
            e = np.einsum("eij,ej->ei", B, ue) - self.ep[g]
            s = e @ self.D
            dv = s @ DEV
            q = np.sqrt(1.5 * ((dv[:, :3] ** 2).sum(1) + 2 * (dv[:, 3:] ** 2).sum(1)))
            y = self.sy + self.H * self.al[g]
            dl = np.maximum(q - y, 0) / (3 * self.G + self.H)
            n = dv / np.maximum(q, 1e-9)[:, None]                              # s / q
            s = s - (3 * self.G * dl)[:, None] * n
            self.sig[g] = s
            self.new[0][g] = self.ep[g] + (1.5 * dl)[:, None] * n * [1, 1, 1, 2, 2, 2]
            self.new[1][g] = self.al[g] + dl
            np.add.at(f, self.dof.ravel(), (np.einsum("eij,ei->ej", B, s) * (self.vol / 4)[:, None]).ravel())
            if tangent:
                Dt = np.repeat(self.D[None], len(s), 0)
                m = dl > 0
                th = 3 * self.G * dl[m] / q[m]
                nn = np.einsum("ei,ej->eij", n[m], n[m])
                Dt[m] -= (2 * self.G * th)[:, None, None] * (DEV @ M6)
                Dt[m] -= (9 * self.G**2 * (1 / (3 * self.G + self.H) - dl[m] / q[m]))[:, None, None] * nn
                ke += np.matmul(np.transpose(B, (0, 2, 1)), np.matmul(Dt, B)) * (self.vol / 4)[:, None, None]
        K = sp.coo_matrix((ke.ravel(), (np.repeat(self.dof, 30, 1).ravel(), np.tile(self.dof, (1, 30)).ravel())), shape=(n3, n3)).tocsr() if tangent else None
        return f, K

    def commit(self):
        self.ep, self.al = self.new


def solve(path, say=print):
    t0 = time.time()
    d = parse(path)
    X = d["X"]
    n = len(X)
    ids = sorted(d["E"])
    el = np.vstack([np.array(d["E"][b]) for b in ids])
    body = np.concatenate([np.full(len(d["E"][b]), b) for b in ids])
    tet = el[:, 1:] - 1
    ix = np.zeros(el[:, 0].max() + 1, int)
    ix[el[:, 0]] = np.arange(len(el))
    Ds = np.array([T._iso_D(*d["mat"][f"M{b}"]) for b in ids])
    gl, vol = T._grad_bary(X[tet[:, :4]])
    soft = {b: Metal(tet[body == b], gl[body == b], vol[body == b], *d["mat"][f"M{b}"], d["plastic"][f"M{b}"]) for b in ids if d["plastic"].get(f"M{b}")}
    stiff = ~np.isin(body, list(soft))
    K = assemble(X, tet[stiff], Ds[np.searchsorted(ids, body[stiff])], "tet")
    f0 = np.zeros(3 * n)
    e0 = np.zeros((len(tet), 6))
    for b in ids:
        if f"M{b}" in d["shrink"]:
            m = np.where(body == b)[0]
            e0[m, 1] = -d["shrink"][f"M{b}"]
            s0 = Ds[ids.index(b)] @ e0[m[0]]
            for L in T._GP4:
                fe_ = np.einsum("eij,i->ej", T._B_at(gl[m], L), s0) * (vol[m] / 4)[:, None]
                np.add.at(f0, (3 * tet[m][:, :, None] + np.arange(3)).reshape(len(m), 30).ravel(), fe_.ravel())
    held, extra = [], sp.csr_matrix((3 * n, 3 * n))
    for s, k in d["fix"]:
        for a in d["nset"][s]:
            if s in d["trans"]:
                v = np.array(d["trans"][s]) / np.linalg.norm(d["trans"][s])
                assert k == 1
                i = 3 * a + np.arange(3)
                extra = extra + sp.csr_matrix((1e8 * np.outer(v, v).ravel(), (np.repeat(i, 3), np.tile(i, 3))), shape=(3 * n, 3 * n))
            else:
                held.append(3 * a + k - 1)
    K = (K + extra).tocsr()
    C = []
    for a, b, si in d["pairs"]:
        F = [np.array([tet[ix[e]][list(FACE[k])] for e, k in d["surf"][q]]) for q in (a, b)]
        for q in F:                                                       # outward faces
            c = np.cross(X[q[:, 1]] - X[q[:, 0]], X[q[:, 2]] - X[q[:, 0]])
            own = np.array([X[tet[ix[e]][:4]].mean(0) for e, _ in d["surf"][a if q is F[0] else b]])
            bad = ((X[q[:, :3]].mean(1) - own) * c).sum(1) < 0
            q[bad] = q[bad][:, [0, 2, 1, 5, 4, 3]]
        B, nv, g, w = pair(X, *F)
        t1 = np.cross(nv, np.where(abs(nv[:, :1]) < 0.8, [[1.0, 0, 0]], [[0, 1.0, 0]]))
        t1 /= np.linalg.norm(t1, axis=1)[:, None]
        rows = []
        for v in (nv, t1, np.cross(nv, t1)):
            c = B.tocoo()
            rows.append(sp.csr_matrix((np.concatenate([c.data * v[c.row, k] for k in range(3)]), (np.tile(c.row, 3), np.concatenate([3 * c.col + k for k in range(3)]))), shape=(B.shape[0], 3 * n)))
        C.append(dict(name=(a, b), N=rows[0], T=rows[1:], g=g, w=w, slip=np.zeros((len(g), 2)), **si))
        say("pair", a, b, len(g), "points, gap", g.min().round(4), g.max().round(4), "area", w.sum().round(1))
    # a free body needs something to push on before contact closes: a faint spring in the tangent only (not in the balance, so it carries nothing at convergence)
    eps = 2e-2 * sp.eye(3 * n, format="csr")
    u, out = np.zeros(3 * n), []

    def off(v, f):
        """what is out of balance at v, as one number: a full step that makes it worse is shortened"""
        R = f - K @ v
        for m in soft.values():
            R -= m(v)[0]
        for c in C:
            p = c["k"] * np.maximum(-(c["g"] + c["N"] @ v), 0)
            R += c["N"].T @ (c["w"] * p)
            if c["mu"]:
                tr = (np.column_stack([t @ v for t in c["T"]]) - c["slip"]) * c["kt"] * (p > 0)[:, None]
                tr *= np.minimum(1, c["mu"] * p / np.maximum(np.linalg.norm(tr, axis=1), 1e-12))[:, None]
                for j, t in enumerate(c["T"]):
                    R -= t.T @ (c["w"] * tr[:, j])
        R[held] = 0
        return float(R @ R)

    if soft and np.abs(f0).max():                                                                    # yielding on top of a preload: in two rises
        d["loads"] = (d["loads"][:1] if len(d["loads"]) > 1 else []) + [[(a, k, v * q) for a, k, v in d["loads"][-1]] for q in (0.55, 1.0)]
    for step, L in enumerate(d["loads"]):
        f = f0.copy()
        for a, k, v in L:
            f[3 * a + k] += v
        if step == 0 and np.abs(f0).max() == 0 and len(d["loads"]) > 1:
            continue
        for it in range(60):
            R, Kt, st = f - K @ u, K + eps, []
            for m in soft.values():
                fi, Ks = m(u)
                R, Kt = R - fi, Kt + Ks
            for c in C:
                gn = c["g"] + c["N"] @ u
                p = c["k"] * np.maximum(-gn, 0)
                on = gn < 0
                R += c["N"].T @ (c["w"] * p)
                Kt = Kt + c["N"].T @ sp.diags(c["w"] * c["k"] * on) @ c["N"]
                if c["mu"]:
                    tr = np.column_stack([t @ u for t in c["T"]]) - c["slip"]
                    tr *= c["kt"] * on[:, None]
                    s = np.linalg.norm(tr, axis=1)
                    r = np.minimum(1, c["mu"] * p / np.maximum(s, 1e-12))
                    q = tr * r[:, None]
                    for j, t in enumerate(c["T"]):
                        R -= t.T @ (c["w"] * q[:, j])
                        Kt = Kt + t.T @ sp.diags(c["w"] * c["kt"] * np.maximum(r, 0.02) * on) @ t
                    c["q"] = q
                st.append(on)
            R[held] = 0
            res = np.abs(R).max()
            say(f"  step {step} it {it} worst residual {res:.3g} N, touching {[int(o.sum()) for o in st]}, {time.time() - t0:.0f} s")
            if res < 0.02 and it:
                break
            S = Solver(Kt.tocsr(), np.array(held))
            du = S(R[:, None])[:, 0]
            S.close()
            q = min(1.0, 0.3 / max(np.abs(du).max(), 1e-9))
            if it > 3:
                e = {q * k: off(u + du * q * k, f) for k in (1.0, 0.5, 0.25, 0.1)} if off(u + du * q, f) > 0.8 * float(R @ R) else {q: 0.0}
                q = min(e, key=e.get)
            u = u + du * q
        for c in C:
            if c["mu"]:
                tr = np.column_stack([t @ u for t in c["T"]])
                on = c["g"] + c["N"] @ u < 0
                c["slip"] = np.where(on[:, None], tr - c["q"] / c["kt"], tr)
        for m in soft.values():
            m.commit()
        ue = u.reshape(-1, 3)[tet].reshape(len(tet), 30)
        acc, cnt = np.zeros((n, 6)), np.zeros(n)
        DE = Ds[np.searchsorted(ids, body)]
        for k, Lb in enumerate(T._NODE_L):
            e = np.einsum("eij,ej->ei", T._B_at(gl, Lb), ue) - e0
            sg = np.einsum("eij,ej->ei", DE, e)
            for b, m in soft.items():                                          # yielded metal: the element's mean stress
                j = np.where(body == b)[0]
                y = m.al.max(0) > 0
                sg[j[y]] = m.sig.mean(0)[y]
            np.add.at(acc, tet[:, k], sg)
            np.add.at(cnt, tet[:, k], 1)
        force = {}
        for c in C:
            p = c["w"] * c["k"] * np.maximum(-(c["g"] + c["N"] @ u), 0)
            v = c["N"].T @ p
            sl = np.unique(np.concatenate([tet[ix[e]] for e, _ in d["surf"][c["name"][0]]]))
            F3 = v.reshape(-1, 3)[sl].sum(0)
            force[c["name"][0]] = F3.round().tolist()
        out.append(dict(DISP=u.reshape(-1, 3).copy(), STRESS=acc / np.maximum(cnt, 1)[:, None], converged=bool(res < 0.02), residual_N=float(res), contact_on_slave_N=force,
                        plastic={b: (tet[body == b], vol[body == b], m.al.mean(0), m.sig.mean(0)) for b, m in soft.items()}))
    return finish(X, tet, body), out


def bore_marks(X, fr, b=0):
    """permanent strain by element mean, at the blind end (clamp side) and at the mouth (nose side), beside docs/limbclamp_one/joint.json's `bore`"""
    t, vol, al, sg = fr["plastic"][b]
    c = X[t[:, :4]].mean(1)
    r = np.hypot(c[:, 0] - A.B.PX, c[:, 1] - A.B.PY) - A.B.RB
    w = np.linalg.eigvalsh(np.stack([sg[:, [0, 3, 5]], sg[:, [3, 1, 4]], sg[:, [5, 4, 2]]], 1))
    near = (np.linalg.norm(c - np.array(A.B.HOLD), axis=1) < 2) | (np.linalg.norm(c - [19.5, -7.4, -17.0], axis=1) < 2) | (np.linalg.norm(c - A.ZHOLD, axis=1) < 2)   # the model's held spots
    al = np.where(near, 0, al)
    out = {}
    for n, m in (("blind end", (c[:, 1] > -7.5) & (c[:, 2] > -13.5)), ("mouth", (c[:, 1] < -7.5) & (c[:, 2] < -13.5)), ("anywhere else", ((c[:, 1] > -7.5) == (c[:, 2] <= -13.5)))):
        if not m.any():
            continue
        ten = m & ((w.sum(1) > 0) | (w[:, 2] > -w[:, 0]))
        i, j = np.argmax(np.where(m, al, -1)), np.argmax(np.where(ten, al, -1))
        out[n] = dict(highest_at=c[i].round(1).tolist(), tension_at=c[j].round(1).tolist(), volume_over_0p1pct_mm3=round(float(vol[m & (al > 1e-3)].sum()), 3), volume_over_1pct_mm3=round(float(vol[m & (al > 1e-2)].sum()), 3), highest_pct=round(100 * float(al[m].max()), 2),
                      deepest_over_0p1pct_mm=round(float(r[m & (al > 1e-3)].max(initial=0)), 2), deepest_over_1pct_mm=round(float(r[m & (al > 1e-2)].max(initial=0)), 2), highest_in_tension_pct=round(100 * float(al[ten].max(initial=0)), 2))
    return out


def seam(X, tet, body, S):
    """keyed: what each set screw's joint carries across the seam (N, x y z), in slices along the screw, from the stress of the elements cut by the seam plane"""
    c = X[tet[:, :4]].mean(1)
    sg = S[tet].mean(1)
    out, k = {}, A.KEY
    for n, a in (("x4", -1), ("x16", 1)):
        x0, L = 10 + a * k["w"], []
        near = (body == 0) & (abs(c[:, 0] - x0) < 0.35) & (abs(c[:, 1] - k["y"]) < 1.6)
        for z in np.arange(k["z0"], k["z0"] + 7.9, 1.0):
            m = near & (c[:, 2] > z) & (c[:, 2] < z + 1)
            v = np.linalg.det(X[tet[m][:, 1:4]] - X[tet[m][:, :1]])[:, None]
            L.append(((sg[m][:, [0, 3, 5]] * v).sum(0) / v.sum() * 2 * 1.77).round().tolist())
        out[n] = dict(N_per_mm=L, sum_N=np.sum(L, 0).tolist(), worst_N_per_mm=round(float(np.linalg.norm(L, axis=1).max())))
    return out


def respot():
    """read the clamp's spots again from the stresses kept in scratch, for the cases as drawn now"""
    o = json.loads(OUT.read_text(encoding="utf-8"))
    for k, r in o.items():
        f = A.HERE.parents[1] / "scratch/axle_cap_flush/decks" / (k.replace(":", "_") + ".npz")
        if k.startswith(("closed", "keyed")) and f.exists():
            d = np.load(f)
            r["clamp_spots"] = A.spots(d["X"], d["tets"], d["body"], d["S"])
    OUT.write_text(json.dumps(o, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def main():
    if sys.argv[1:] == ["respot"]:
        return respot()
    for a in sys.argv[1:]:
        name, src = a.split("=", 1) if "=" in a else (a, str(A.write_deck(a)))
        p = Path(src)
        p = next((p if p.is_dir() else settings()["cache"] / src).glob("*.inp")) if p.suffix != ".inp" else p
        t = time.time()
        mesh, fr = solve(p, say=lambda *x: print(*x, flush=True))
        r = dict(deck=p.name, nodes=len(mesh.nodes), secs=round(time.time() - t), converged=[f["converged"] for f in fr], contact_on_slave_N=fr[-1]["contact_on_slave_N"])
        if not name.startswith(("closed", "keyed")):
            q = name.split(":")
            M.frd_steps, M.contact_forces, keep = (lambda *_: [fr[0], fr[-1]]), (lambda *_: {}), (M.frd_steps, M.contact_forces)
            fake = type("P", (), {"with_suffix": lambda s, x: s, "read_text": lambda s, **k: ""})()
            r.update(M.read(None, fake, mesh, M.shape(q[0]), float(q[1]), float(q[2]), None))
            M.frd_steps, M.contact_forces = keep
        if fr[-1]["plastic"]:
            r["bore_marks"] = bore_marks(mesh.nodes, fr[-1])
            if 2 in fr[-1]["plastic"]:
                r["bore_marks_cap"] = bore_marks(mesh.nodes, fr[-1], 2)
        np.savez_compressed(p.with_suffix(".npz") if p.parent.name == "decks" else A.HERE.parents[1] / "scratch/axle_cap_flush" / (p.stem + ".npz"), X=mesh.nodes, tets=mesh.tets, body=mesh.body, S=fr[-1]["STRESS"])
        r["clamp_spots"] = A.spots(mesh.nodes, mesh.tets, mesh.body, fr[-1]["STRESS"])
        if name.startswith("keyed"):
            r["seam"] = seam(mesh.nodes, mesh.tets, mesh.body, fr[-1]["STRESS"])
        o = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"label": "simulated, own solver on CalculiX's decks; elastic unless the name ends in ep"}
        o[name] = r
        OUT.write_text(json.dumps(o, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print("DONE", name, json.dumps(r, default=float), flush=True)


if __name__ == "__main__":
    main()
