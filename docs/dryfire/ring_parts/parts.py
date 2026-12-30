"""PARTS-RING: cam, limb clamp, front and rear limb holder, each held where it rests: lowest natural frequencies from its own STEP; for the cam also the stress at its two cord posts over time.

    python <folder>/parts.py [keepcam]      from the repository's root -> parts.json

Cam: bore held still (its axle's give and its own bounce on it are already in the bow model, so only its bending is asked here); string's and cable's own histories (hist.py) pulled together at the
two posts, the cords' press along the grooves left out. Its first 9 ms (the first pull) apart from the whole 60 ms: later string spikes are as short as the bow model's own cord pieces.
Holders: seat face held still, contacts glued, so a little too quick. Per side, N, mm, MPa. Simulated on assumed inputs."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(Path.cwd())]
import hist as H  # noqa: E402
import modal as Mo  # noqa: E402

AL = (71700.0, 0.33, 2.81e-9)
CAD = "docs/cad/"
POST, H1 = np.array([12.5805, 8.5594]), np.array([-8.1149, 21.3320])       # docs/fe/cam/cam_geom.py, part frame
U_P, U_S = np.array([11.7643, -3.4129]) - POST, np.array([-10.8933, 1.5283]) - H1


def mesh(step, h, refine=()):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    try:
        gmsh.model.occ.importShapes(CAD + step)
        gmsh.model.occ.synchronize()
        return Mo.grab(gmsh, h, refine)
    finally:
        gmsh.finalize()


def dofs(nodes, axes=(0, 1, 2)):
    return (np.asarray(nodes)[:, None] * 3 + np.array(axes)).ravel()


def cam():
    X, T, B = mesh("CAD-RESYNC-BOW/steps/LeftCam.step", 2.2, [([*POST, 1.5], 5.0, 0.6), ([*H1, -1.5], 9.0, 0.9)])
    r = np.hypot(X[:, 0], X[:, 1])
    bore = np.flatnonzero(r < 5.05)
    p = Mo.Part(X, T, B, [AL], np.r_[dofs(bore, (0, 1)), dofs(bore[abs(X[bore, 2]) < 1.2], (2,))])

    def pull(c, u, z0, z1, R):
        u = u / np.linalg.norm(u)
        d = X[:, :2] - c
        g = np.flatnonzero((np.hypot(*d.T) < R + 0.05) & (np.hypot(*d.T) > R - 1.6) & (X[:, 2] > z0) & (X[:, 2] < z1) & (d @ u < -0.5 * np.hypot(*d.T)))
        f = np.zeros(3 * p.n)
        f[3 * g], f[3 * g + 1] = u[0] / len(g), u[1] / len(g)
        return f, len(g)
    (fp, a), (fs, b) = pull(POST, U_P, 0.62, 3.58, 4.0), pull(H1, U_S, -3.58, -0.62, 8.0)
    u = np.c_[p.solve(fp), p.solve(fs)]
    fr, phi = p.modes(24)
    gen = phi.T @ np.c_[fp, fs]
    out = dict(grams=round(p.grams[0], 2), nodes=p.n, loaded_nodes=[a, b], Hz=[round(float(x)) for x in fr[:10]], share_of_give={k: [round(float((gen[n, j] / (2 * np.pi * fr[n]))**2 / g), 3) for n in range(10)] for j, (k, g) in enumerate((("string post", u[:, 0] @ fp), ("cable post", u[:, 1] @ fs)))}, spots={})
    print(json.dumps(out), flush=True)
    dP, dH = np.hypot(*(X[:, :2] - POST).T), np.hypot(*(X[:, :2] - H1).T)
    zones = {"string post, all round it": (dP < 6.5) & (X[:, 2] > -1.0), "cable post, all round it": (dH < 9.5) & (dH > 4.3) & (X[:, 2] < 0.5), "cable post, wall of its hole": dH < 3.9, "rest of the cam": (dP > 6.5) & (dH > 9.5) & (r > 7.5)}
    _, s = p.stress(np.c_[u, phi], (0, 0, 0), 99.0)
    full = np.full((p.n, 6, s.shape[2]), np.nan)
    full[np.unique(T)] = s
    w2 = (2 * np.pi * fr)**2
    res = {z: {f"{q:g}": [] for q in H.ZETA} for z in zones}
    for h_ in H.runs().values():
        P = h_[:, [H.COL["string"], H.COL["cable"]]].T
        for q in H.ZETA:
            lag = np.array([sum(gen[n, j] * (H.sdof(P[j], fr[n], q) - P[j]) for j in (0, 1)) / w2[n] for n in range(len(fr))])
            big = np.abs(lag).max(1)
            for z, m in zones.items():
                i = np.flatnonzero(m & ~np.isnan(full[:, 0, 0]))
                st = np.maximum(Mo.mises(full[i, :, 0]) * P[0].max(), Mo.mises(full[i, :, 1]) * P[1].max())
                extra = (Mo.mises(np.moveaxis(full[i, :, 2:], 1, 2)) * big).sum(1)
                k = i[np.unique(np.r_[np.argsort(-st)[:40], np.argsort(-(st + extra))[:40]])]
                t = np.arange(0, P.shape[1], 4)
                S0 = np.einsum("nsj,jt->nts", full[k][:, :, :2], P[:, t])
                v0, v1 = Mo.mises(S0).max(0), Mo.mises(S0 + np.einsum("nsk,kt->nts", full[k][:, :, 2:], lag[:, t])).max(0)
                c = t < 9000
                res[z][f"{q:g}"].append((v0[c].max(), v1[c].max(), v0.max(), v1.max()))
    for z in zones:
        out["spots"][z] = {}
        for q, v in res[z].items():
            v = np.percentile(np.array(v), 90, axis=0)
            out["spots"][z][q] = dict(at_once_MPa=round(float(v[2])), first_pull=round(float(v[1] / v[0]), 3), all_60_ms=round(float(v[3] / v[2]), 3))
        print(z, out["spots"][z], flush=True)
    return out


def clamp(both):
    """One limb clamp on its limb end, half the axle's 9.8 g riding in its hole; the axle's load history on the hole, straight into the limb and along it. The slow rocking on the axle is in clamp.py."""
    X, T, B = mesh("CAD-RESYNC-BOW/steps/LimbClamp.step", 1.6, [((18.0, -3.3, 0.0), 3.0, 0.8), ((10.0, -7.85, -9.0), 4.0, 0.6)])
    slot = (X[:, 0] > 2.99) & (X[:, 0] < 18.51) & (abs(X[:, 2]) < 12.6)
    hold = np.flatnonzero(slot & ((abs(X[:, 1] + 2.55) < 1e-3) | (both & (abs(X[:, 1] - 2.55) < 1e-3))))
    d = X[:, :2] - np.array([10.0, -7.85])
    hole = np.flatnonzero((abs(np.hypot(*d.T) - 3.03) < 0.05) & (X[:, 2] < -9.0))
    p = Mo.Part(X, T, B, [AL], dofs(hold), riders=[((10.0, -7.85, -12.5), 4.9e-6, 200)])
    fr, phi = p.modes(12)
    q = {}
    P = [h_[:, H.COL["axle"]] for h_ in H.runs().values()]
    for n, k, u in (("into the limb", 1, 1.0), ("along the limb", 0, 1.0)):
        f = np.zeros(3 * p.n)
        g = hole[(d[hole, 1 if k else 0] * (1 if k else 1)) > 0]
        f[3 * g + k] = u / len(g)
        U = p.solve(f)
        gen = phi.T @ f
        o = q[n] = dict(share_of_give=[round(float((gen[j] / (2 * np.pi * fr[j]))**2 / (U @ f)), 3) for j in range(6)])
        for z, at, r in (("hole's floor and mouth", (10.0, -7.85, -9.0), 3.6), ("slot's walls at the mouth", (18.0, 0.0, 0.0), 14.0)):
            i, ss = p.stress(U, at, r)
            m = (np.hypot(*(X[i][:, :2] - [10.0, -7.85]).T) < 3.6) if "hole" in z else (X[i][:, 0] > 14.0) & (abs(X[i][:, 1]) > 2.6)
            i, ss, sn = i[m], ss[m], p.stress(phi, at, r)[1][m]
            top = np.argsort(-Mo.mises(ss[:, :, 0]))[:25]
            o[z] = {}
            for c in H.ZETA:
                v = np.array([Mo.respond(fr, gen, ss[top, :, 0], sn[top], y, c, drop=2e5)[:2] for y in P])
                a = np.percentile(v, 90, axis=0)
                o[z][f"{c:g}"] = round(float(a[1] / a[0]), 3)
    return dict(held="both slot faces" if both else "the pressed slot face only", nodes=p.n, Hz=[round(float(x)) for x in fr[:6]], **q)


def alone(step, h, seat, k=6):
    X, T, B = mesh(step, h)
    fixed = dofs(np.flatnonzero(seat(X))) if seat else ()
    p = Mo.Part(X, T, B, [AL], fixed)
    fr, _ = p.modes(k + (0 if seat else 6), 0.0 if seat else (2 * np.pi * 3000)**2)
    fr = fr if seat else fr[6:]
    return dict(grams=round(p.grams[0], 2), nodes=p.n, held=0 if not seat else len(fixed) // 3, Hz=[round(float(x)) for x in fr])


def main():
    old = json.loads((HERE / "parts.json").read_text(encoding="utf-8")) if (HERE / "parts.json").exists() else {}
    out = dict(label="simulated on assumed inputs", cam=old["cam"] if "keepcam" in sys.argv else cam())
    for b in (True, False):
        out[f"limb clamp on its limb, {'both faces' if b else 'one face'} held"] = clamp(b)
    out["limb clamp, floating"] = alone("CAD-RESYNC-BOW/steps/LimbClamp.step", 1.6, None)
    out["front limb holder, bottom face held"] = alone("POSTS-SCREWS-CAD/step/FrontLimbHolder.step", 1.5, lambda X: X[:, 2] < 1e-4)
    out["rear limb holder, floating"] = alone("HOLDER-PINHOLE/RearLimbHolder_new.step", 2.5, None)
    for k in list(out)[2:]:
        print(k, out[k], flush=True)
    (HERE / "parts.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
