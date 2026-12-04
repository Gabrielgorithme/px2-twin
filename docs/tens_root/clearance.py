"""TENS-ROOT: clearance of the added root material (option O2 / O3 / O3w) to every other part of the CAD export pack,
in its two exported poses (Load, Preload). The option's new surface is sampled (points of its surface more than 0.02 mm
from the surface of the new-wing half model it is added to), mirrored to -Y as well (the -Y wing is the mirror about
y -0.05); distances are exact point-to-triangle distances to every part near it. A part that cuts into the new
material shows as a distance near 0.

    python docs/tens_root/clearance.py   -> docs/tens_root/clearance.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "data" / "cad_exports" / "tools" / "cad10"))


def pt_tri_dist(P, T):
    """Exact distance from points P (n, 3) to the nearest of triangles T (m, 3, 3), chunked numpy (Ericson)."""
    best = np.full(len(P), np.inf)
    for k in range(0, len(T), 256):
        A, B, C = (T[k:k + 256, i][None] for i in range(3))
        p = P[:, None, :]
        ab, ac, ap = B - A, C - A, p - A
        d1, d2 = (ab * ap).sum(-1), (ac * ap).sum(-1)
        bp = p - B
        d3, d4 = (ab * bp).sum(-1), (ac * bp).sum(-1)
        cp = p - C
        d5, d6 = (ab * cp).sum(-1), (ac * cp).sum(-1)
        va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
        den = np.where(np.abs(va + vb + vc) < 1e-30, 1e-30, va + vb + vc)
        v, w = vb / den, vc / den
        q = A + v[..., None] * ab + w[..., None] * ac  # interior
        # edges and vertices
        def seg(P0, P1):
            e = P1 - P0
            t = np.clip(((p - P0) * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-30), 0, 1)
            return P0 + t[..., None] * e
        cand = [seg(A, B), seg(B, C), seg(C, A)]
        inside = (va >= 0) & (vb >= 0) & (vc >= 0)
        dist = np.min(np.stack([np.linalg.norm(p - c, axis=-1) for c in cand]), axis=0)
        dist = np.where(inside, np.linalg.norm(p - q, axis=-1), dist)
        best = np.minimum(best, dist.min(1))
    return best


def main():
    import geom as G
    from load import world, T
    base = G.new_wing_half()
    out = {}
    bt = G._tm(base)
    btri = bt.vertices[bt.faces]
    btri = btri[((btri.min(1) < [-190, 26, 24]).all(1)) & ((btri.max(1) > [-226, 6, 12]).all(1))]
    for opt in ("O2", "O3", "O3w"):
        t = G._tm(G.build(G.SPECS[opt]))
        pts = t.sample(120000)
        pts = pts[(pts[:, 0] > -224) & (pts[:, 0] < -192) & (pts[:, 1] > 7) & (pts[:, 1] < 25)]
        db = np.concatenate([pt_tri_dist(pts[i:i + 2000], btri) for i in range(0, len(pts), 2000)])
        pts = pts[db > 0.02]  # the option's new surface only
        mir = pts * np.array([1, -1, 1]) + np.array([0, 2 * G.Y_SYM, 0])
        allp = np.vstack([pts, mir])
        lo, hi = allp.min(0) - 3, allp.max(0) + 3
        res = {}
        for cfg in ("Load", "Preload"):
            for n, c in T["components"].items():
                if c["kind"] != "part" or n.endswith("Tensioner-1") or c[cfg].get("suppressed") or c[cfg].get("hidden"):
                    continue
                tri = world(n, cfg)
                v = tri.reshape(-1, 3)
                if (v.min(0) > hi).any() or (v.max(0) < lo).any():
                    continue
                near = allp[(allp > v.min(0) - 3).all(1) & (allp < v.max(0) + 3).all(1)]
                if not len(near):
                    continue
                tc = tri[((tri.min(1) < near.max(0) + 3).all(1)) & ((tri.max(1) > near.min(0) - 3).all(1))]
                if not len(tc):
                    continue
                d = np.concatenate([pt_tri_dist(near[i:i + 2000], tc) for i in range(0, len(near), 2000)])
                dmin = float(d.min())
                k = n.split("/")[-1]
                res[k] = min(res.get(k, 99.0), round(dmin, 3))
        out[opt] = dict(sorted(res.items(), key=lambda kv: kv[1]))
        print(opt, list(out[opt].items())[:8], flush=True)
    (HERE / "clearance.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
