"""Moving-load FE fields ("influence lines") for the twin: reference encoder, decoder, and cached loader.

Copied from docs/fe/twin_gpu/fe_moving_reference.py (FE-MOVE).
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np


def vm6(s: np.ndarray) -> np.ndarray:
    """von Mises of (..., 6) tensors ordered xx, yy, zz, xy, yz, zx."""
    d = s[..., :3] - s[..., [1, 2, 0]]
    return np.sqrt(0.5 * (d * d).sum(-1) + 3.0 * (s[..., 3:] ** 2).sum(-1))


def encode_two_level(S: np.ndarray, ratio: int, eps: float, w_cap: int = 64) -> dict:
    """S: (V, 6, nf) unit-load tensors at nf fine stations, (nf - 1) divisible by `ratio`.

    eps: the largest residual component (same unit as S) that may be dropped. Choose it as
    eps_u * allowable / largest_live_force with eps_u = 0.005.
    Returns the three arrays of the file layout above plus the numbers for the .mv.json."""
    V, C, nf = S.shape
    assert C == 6 and (nf - 1) % ratio == 0, "6 components, and the last fine station must be a coarse one"
    nc = (nf - 1) // ratio + 1
    coarse = S[:, :, ::ratio]                                            # (V, 6, nc), exact at coarse stations
    j = np.arange(nf)
    a = np.minimum(j // ratio, nc - 2)
    f = (j - a * ratio) / ratio
    R = S - ((1 - f) * coarse[:, :, a] + f * coarse[:, :, a + 1])        # what the coarse line misses
    need = np.abs(R).max(axis=1) > eps                                   # (V, nf)
    has = need.any(axis=1)
    first = need.argmax(axis=1)
    last = nf - 1 - need[:, ::-1].argmax(axis=1)
    span = np.where(has, last - first + 3, 0)                            # one station of padding on each side
    W = int(min(max(int(span.max()), 2), nf))
    if W > w_cap:
        raise ValueError(f"fine window would be {W} stations (cap {w_cap}): use a smaller ratio or a larger eps")
    rows = np.flatnonzero(has)                                           # rising vertex order
    j0 = np.clip(first[rows] - 1, 0, nf - W)
    win = j0[:, None] + np.arange(W)[None, :]                            # (rows, W)
    fine = np.take_along_axis(R[rows], win[:, None, :].repeat(6, axis=1), axis=2)   # (rows, 6, W): the real residual
    c4 = np.zeros((V, 2 * nc, 4), "<f2")
    c4[:, :nc, :3] = coarse[:, :3].transpose(0, 2, 1)
    c4[:, nc:, :3] = coarse[:, 3:].transpose(0, 2, 1)
    f4 = np.zeros((len(rows), 2 * W, 4), "<f2")
    f4[:, :W, :3] = fine[:, :3].transpose(0, 2, 1)
    f4[:, W:, :3] = fine[:, 3:].transpose(0, 2, 1)
    f4[:, 0, 3] = j0                                                     # exact in a half float up to 2048
    assert nf <= 2048, "j0 is stored in a half float"
    row = np.zeros(V, "<f4")
    row[rows] = np.arange(len(rows)) + 1
    return {"coarse": c4, "fine": f4, "row": row,
            "meta": {"n_vertices": int(V), "n_fine": int(nf), "ratio": int(ratio), "n_coarse": int(nc), "window": W,
                     "n_rows": int(len(rows)), "eps": float(eps)}}


def concat_paths(paths: list[np.ndarray], ratio: int) -> tuple[np.ndarray, list[int]]:
    """Several paths on one station axis, end to end. paths[k]: (V, 6, n_k), (n_k - 1) divisible by `ratio`.

    Use it for the front and the rear pin, for the two slot walls (the force changes sign), and for a load that
    does not move (the same tensors ratio + 1 times). Returns (S, first station of each path). Every path starts
    on a coarse station; the ratio - 1 stations between two paths are filled with the straight blend, so nothing
    is stored for them, and no load is ever placed there (the backend keeps each q inside its own path)."""
    parts: list[np.ndarray] = []
    starts: list[int] = []
    o = 0
    for k, P in enumerate(paths):
        assert P.shape[2] >= ratio + 1 and (P.shape[2] - 1) % ratio == 0, "each path ends on a coarse station"
        if k:
            f = np.arange(1, ratio) / ratio
            parts.append((1 - f) * parts[-1][:, :, -1:] + f * P[:, :, :1])
            o += ratio - 1
        starts.append(o)
        parts.append(P)
        o += P.shape[2]
    return np.concatenate(parts, axis=2), starts


def decode(enc: dict, q: float, n: int | None = None) -> np.ndarray:
    """Unit-load tensors (n, 6) at fine station coordinate q (a float). The shader does exactly this."""
    m, row = enc["meta"], enc["row"]
    if "c32" not in enc:                                                 # half floats convert slowly: do it once
        enc["c32"], enc["f32"] = enc["coarse"].astype(np.float32), enc["fine"].astype(np.float32)
    c4, f4 = enc["c32"], enc["f32"]
    n = m["n_vertices"] if n is None else n
    nc, W, nf = m["n_coarse"], m["window"], m["n_fine"]
    q = float(min(max(q, 0.0), nf - 1))
    qc = q / m["ratio"]
    a = min(int(qc), nc - 2)
    f = np.float32(qc - a)
    c = c4[:n]
    out = np.concatenate([(1 - f) * c[:, a, :3] + f * c[:, a + 1, :3], (1 - f) * c[:, nc + a, :3] + f * c[:, nc + a + 1, :3]], axis=1)
    r = row[:n].astype(np.int64) - 1
    v = np.flatnonzero(r >= 0)
    if len(v):
        rv = r[v]
        ql = q - f4[rv, 0, 3]                                            # position inside each row's window
        ok = (ql >= 0) & (ql <= W - 1)
        v, rv, ql = v[ok], rv[ok], ql[ok]
        b = np.clip(ql.astype(np.int64), 0, W - 2)
        g = (ql - b).astype(np.float32)[:, None]
        out[v, :3] += (1 - g) * f4[rv, b, :3] + g * f4[rv, b + 1, :3]
        out[v, 3:] += (1 - g) * f4[rv, W + b, :3] + g * f4[rv, W + b + 1, :3]
    return out


def live_u(enc: dict, pins: list[tuple[float, float]], inv_allow: float, n: int | None = None) -> np.ndarray:
    """u at every vertex for pins = [(q, force), ...]: the number the page shows, and (its max) the live peak."""
    s = sum(w * decode(enc, q, n) for q, w in pins)
    return vm6(s) * inv_allow


def pack(enc: dict, folder: Path, stem: str) -> dict:
    folder.mkdir(parents=True, exist_ok=True)
    names = {"coarse": f"{stem}.mv.coarse.rgba16f", "fine": f"{stem}.mv.fine.rgba16f", "row": f"{stem}.mv.row.f32"}
    for k, nme in names.items():
        (folder / nme).write_bytes(np.ascontiguousarray(enc[k]).tobytes())
    return names


def moving_content_key(enc: dict) -> str:
    """12-char SHA-256 content key of the packed coarse, fine, and row byte buffers."""
    h = hashlib.sha256()
    for k in ("coarse", "fine", "row"):
        h.update(np.ascontiguousarray(enc[k]).tobytes())
    return h.hexdigest()[:12]


_ENC_CACHE: dict[tuple, dict] = {}


def load_moving_encoded(coarse_path: Path, fine_path: Path, row_path: Path, axis: dict) -> dict:
    """Load packed moving-load arrays into a decode()-compatible dict, cached by file path, size, and mtime_ns."""
    cp = Path(coarse_path).resolve()
    fp = Path(fine_path).resolve()
    rp = Path(row_path).resolve()
    cs, fs, rs = cp.stat(), fp.stat(), rp.stat()
    n_coarse = int(axis["n_coarse"])
    window = int(axis["window"])
    n_rows = int(axis["n_rows"])
    ratio = int(axis["ratio"])
    n_fine = int(axis["n_fine"])
    key = (
        str(cp), cs.st_size, cs.st_mtime_ns,
        str(fp), fs.st_size, fs.st_mtime_ns,
        str(rp), rs.st_size, rs.st_mtime_ns,
        ratio, n_fine, n_coarse, window, n_rows,
    )
    cached = _ENC_CACHE.get(key)
    if cached is not None:
        return cached

    row = np.fromfile(rp, dtype="<f4")
    n_verts = int(len(row))
    coarse = np.fromfile(cp, dtype="<f2").reshape((n_verts, 2 * n_coarse, 4))
    fine = np.fromfile(fp, dtype="<f2").reshape((n_rows, 2 * window, 4))
    enc = {
        "coarse": coarse,
        "fine": fine,
        "row": row,
        "c32": coarse.astype(np.float32),
        "f32": fine.astype(np.float32),
        "meta": {
            "n_vertices": n_verts,
            "n_fine": n_fine,
            "ratio": ratio,
            "n_coarse": n_coarse,
            "window": window,
            "n_rows": n_rows,
        },
    }
    if len(_ENC_CACHE) > 8:
        _ENC_CACHE.clear()
    _ENC_CACHE[key] = enc
    return enc
