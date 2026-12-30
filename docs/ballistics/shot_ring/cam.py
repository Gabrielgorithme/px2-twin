"""SHOT-RING: the cam's two cord posts and the limb clamp, swinging in ordinary shots, every swing counted.

    python -m docs.ballistics.shot_ring.cam        -> cam.json

Cam: PARTS-RING's solver and hold (docs/dryfire/ring_parts/parts.py: bore held still, coarse mesh); only ratios are read from it: one shot's counted pull (count.py) over the highest pull taken at once.
`first 9 ms`: up to the end of the first pull. Later string spikes are as short as the bow model's own cord pieces, so the string post's whole-shot factor is not known better than between the two.
Clamp and axle: the axle already is solved in time (docs/axle_bend/dyn.py); the same solution with the load stretched 8 times is what follows at once, for the 190 gr shot (ring_parts/clamp.py's way).
Per side. Simulated on assumed inputs."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

from docs.ballistics.shot_ring import count as C

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(C.REPO / "docs/dryfire/ring_parts"))
import hist as H  # noqa: E402
import modal as Mo  # noqa: E402
import parts as Pa  # noqa: E402


def cam() -> dict:
    X, T, B = Pa.mesh("CAD-RESYNC-BOW/steps/LeftCam.step", 2.2, [([*Pa.POST, 1.5], 5.0, 0.6), ([*Pa.H1, -1.5], 9.0, 0.9)])
    r = np.hypot(X[:, 0], X[:, 1])
    bore = np.flatnonzero(r < 5.05)
    p = Mo.Part(X, T, B, [Pa.AL], np.r_[Pa.dofs(bore, (0, 1)), Pa.dofs(bore[abs(X[bore, 2]) < 1.2], (2,))])

    def pull(c, u, z0, z1, R):      # as parts.py `cam`
        u = u / np.linalg.norm(u)
        d = X[:, :2] - c
        g = np.flatnonzero((np.hypot(*d.T) < R + 0.05) & (np.hypot(*d.T) > R - 1.6) & (X[:, 2] > z0) & (X[:, 2] < z1) & (d @ u < -0.5 * np.hypot(*d.T)))
        f = np.zeros(3 * p.n)
        f[3 * g], f[3 * g + 1] = u[0] / len(g), u[1] / len(g)
        return f
    fp, fs = pull(Pa.POST, Pa.U_P, 0.62, 3.58, 4.0), pull(Pa.H1, Pa.U_S, -3.58, -0.62, 8.0)
    u = np.c_[p.solve(fp), p.solve(fs)]
    fr, phi = p.modes(24)
    gen = phi.T @ np.c_[fp, fs] / ((2 * math.pi * fr) ** 2)[:, None]
    _, s = p.stress(np.c_[u, phi], (0, 0, 0), 99.0)
    full = np.full((p.n, 6, s.shape[2]), np.nan)
    full[np.unique(T)] = s
    dP, dH = np.hypot(*(X[:, :2] - Pa.POST).T), np.hypot(*(X[:, :2] - Pa.H1).T)
    zones = {"string post, all round it": (dP < 6.5) & (X[:, 2] > -1.0), "cable post, all round it": (dH < 9.5) & (dH > 4.3) & (X[:, 2] < 0.5)}
    out = dict(nodes=p.n, Hz=[round(float(x)) for x in fr[:6]])
    for crowd in ("190stiff", "250"):
        R = C.runs("still", crowd)
        if not R:
            continue
        for z, m in zones.items():
            i = np.flatnonzero(m & ~np.isnan(full[:, 0, 0]))
            S0 = full[i][:, :, :2].transpose(2, 0, 1)
            top = Mo.mises(np.tensordot([800.0, 1300.0], S0, 1))
            i = i[np.argsort(-top)[:30]]
            S = np.concatenate([full[i][:, :, :2].transpose(2, 0, 1), np.einsum("nsk,kj->jkns", full[i][:, :, 2:], gen).reshape(-1, len(i), 6)])      # string, cable; every shape's lag under each
            for q in (0.02, 0.05):
                v = []
                for h in R.values():
                    P = np.vstack([h["string"], h["cable"]])
                    x = np.vstack([P, *[[H.sdof(y, f, q, 2e-6) - y for f in fr] for y in P]])
                    row = []
                    for e in (4500, x.shape[1]):
                        V0 = Mo.mises(np.tensordot(P[:, :e:2].T, S[:2], 1))
                        V = np.concatenate([Mo.mises(np.tensordot(x[:, a:min(a + 2000, e):2].T, S, 1)) for a in range(0, e, 2000)])
                        j, j0 = int(V.max(0).argmax()), int(V0.max(0).argmax())
                        k, k0 = 2 * int(V[:, j].argmax()), 2 * int(V0[:, j0].argmax())
                        row += [V0.max(), V.max(), C.one_pull(C.along_worst(S[:2, j0], P[:, :e], k0)[0]), C.one_pull(C.along_worst(S[:, j], x[:, :e], k)[0])]
                    v.append(row)
                a = np.percentile(np.array(v), 90, axis=0)
                out[f"{crowd}, {z}, {q:g}"] = {n: dict(peak_factor=round(float(a[o + 1] / a[o]), 3), counted_at_once=round(float(a[o + 2] / a[o]), 3), counted_swinging=round(float(a[o + 3] / a[o]), 3)) for n, o in (("first 9 ms", 0), ("whole shot", 4))}
                print(crowd, z, q, out[f"{crowd}, {z}, {q:g}"], flush=True)
    return out


def clamp() -> dict:
    from docs.axle_bend import dyn as D
    from docs.axle_bend import model as M
    from docs.axle_bend import study as S
    from docs.axle_play import study as P
    from docs.axle_play.joint import Pocket

    c, src = "190 gr shot", "axle_bend"
    t, win = P.trace(c, src, 1.0)

    def run(slow, damp=None):
        kw = dict(E_ax=P.E_AX, gap=-0.05, cam=None, play=Pocket("opened 0.10", 0.0, dirs="brace"), group=P.GROUP["one-piece"], slow=slow) | ({} if damp is None else dict(damp=damp))
        _, o = D.run(S.ST[S.CASES[c][0]], t, *win, **kw)
        couple = np.abs(o[:, 2] - o[:, 1] / 2 * (M.ZC - M.L_NEEDLE / 4))
        return dict(axle_MPa=float(o[:, 2].max()) / (math.pi * M.D_AX**3 / 32), couple_on_bore_Nmm=float(couple.max()), axle_N=float(o[:, 1].max()))
    a = run(8.0)
    out = {"follows at once": a}
    for z in (0.02, 0.05):
        b = run(1.0, z)
        out[f"in time, {z:g}"] = b
        out[f"factor, {z:g}"] = {k: round(b[k] / a[k], 3) for k in ("axle_MPa", "couple_on_bore_Nmm")}
    print(json.dumps(out), flush=True)
    return out


if __name__ == "__main__":
    db = dict(label="simulated on assumed inputs", clamp=clamp(), cam=cam())
    (HERE / "cam.json").write_text(json.dumps(db, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
