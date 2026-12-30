"""PARTS-RING: how fast is each part on its own, from the solves that already judged it (tools/fe cache, nothing solved here).

    python <folder>/rayleigh.py            from the repository's root -> rayleigh.json

Rayleigh's quotient: the part's shape under its own load, 2 x strain energy / (2 x kinetic energy at 1 rad/s) = omega^2. It reads the first natural frequency of that shape, a few per cent high.
Weights riding on it are added at the place they sit. mm, N, MPa, t (1e-9 t/mm3), so omega^2 is in 1/s2. Simulated."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.cwd()))
AL, ST = (71700.0, 0.33, 2.81e-9), (210000.0, 0.30, 7.85e-9)
A6 = (68900.0, 0.33, 2.70e-9)
# 4-point rule, exact for squares of linear fields; the 10-node shape functions there
_a, _b = 0.5854101966249685, 0.1381966011250105
BARY = np.array([[_a, _b, _b, _b], [_b, _a, _b, _b], [_b, _b, _a, _b], [_b, _b, _b, _a]])


def shape10(L: np.ndarray) -> np.ndarray:
    a, b, c, d = L.T
    return np.c_[a * (2 * a - 1), b * (2 * b - 1), c * (2 * c - 1), d * (2 * d - 1), 4 * a * b, 4 * b * c, 4 * a * c, 4 * a * d, 4 * b * d, 4 * c * d]


def read(folder: Path, mats: list, extra: list = (), bodies: list | None = None) -> dict:
    z = np.load(folder / "fields.npz")
    X, T, B, U, S = z["nodes"], z["tets"], z["body"], z["disp"], z["stress"]
    V = np.abs(np.einsum("ij,ij->i", np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), X[T[:, 3]] - X[T[:, 0]])) / 6
    N = shape10(BARY)
    out = dict(E2=0.0, M=0.0, g=[])
    for b in sorted(set(B.tolist())):
        if bodies is not None and b not in bodies:
            continue
        E, nu, rho = mats[min(b, len(mats) - 1)]
        t = T[B == b]
        s, u = np.einsum("pn,enk->epk", N, S[t]), np.einsum("pn,enk->epk", N, U[t])
        xx, yy, zz, a, c, d = np.moveaxis(s, -1, 0)
        w = ((xx * xx + yy * yy + zz * zz) - 2 * nu * (xx * yy + yy * zz + zz * xx) + 2 * (1 + nu) * (a * a + c * c + d * d)) / E      # sigma : epsilon
        q = V[B == b][:, None] / 4
        out["E2"] += float((w * q).sum())
        out["M"] += float(((u * u).sum(-1) * q).sum() * rho)
        out["g"].append(round(float(V[B == b].sum() * rho * 1e6), 2))
    for at, m in extra:      # a weight in t riding at a point: the mean move of the nodes near it
        near = np.argsort(np.linalg.norm(X - np.array(at), axis=1))[:40]
        out["M"] += m * float((U[near].mean(0)**2).sum())
    return dict(kHz=round(math.sqrt(out["E2"] / out["M"]) / 2 / math.pi / 1e3, 2), grams=out["g"], largest_move_mm=round(float(np.linalg.norm(U, axis=1).max()), 4), energy_Nmm=round(out["E2"], 2))


if __name__ == "__main__":
    from tools.fe.case import settings
    C = Path(settings()["cache"])
    out = dict(label="simulated; free of preload solves only: a preloaded or loose joint moves without storing energy and reads nonsense here")
    for n, k, m in [("riser, limb's push along", "90298c3fbddce392", [AL]), ("riser, post's push", "4f7d2389cce596c5", [AL]), ("riser, rear holder's lift", "6f7ddbf23d22e4df", [AL]), ("upper post, dry fire", "9a8aadcb4c089bed", [A6])]:
        out[n] = dict(key=k, **read(C / k, m))
        print(n, out[n])
    (HERE / "rayleigh.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
