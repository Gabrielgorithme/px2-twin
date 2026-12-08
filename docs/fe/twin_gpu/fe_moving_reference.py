"""Moving-load FE fields ("influence lines") for the twin: reference encoder and decoder.

Written and run by the coordinator on 2026-12-06 for Gabriel's request: on parts like the slotted plates the stress
colours must follow the carriage pin as it slides along the groove, not only scale with the force.

The idea
    The plate is linear. For a unit force at position p on the pin's path, FE gives a stress tensor at every vertex.
    Seen from one vertex, that is a curve along p: the vertex's INFLUENCE LINE (the classic bridge-engineering
    notion). The live stress is  sum over pins of  force(t) * influence_line(vertex, position(t)).
    The graphics card holds every vertex's influence line; per time step it gets two numbers per pin.

What a prototype showed (2D slotted plate, 8,662 nodes, pin path 168 mm, load patch 3 mm, numbers in u at the
family's peak = 1; script and figures: run2/specs/GPU-MOVE.md)
    blending whole solutions between stations: 0.02 error at 1 mm spacing (the floor: the truth was solved every
        0.5 mm), 0.08 at 2 mm, 0.24 at 4 mm, 0.36 at 8 mm  -> stations must be about a third of the load patch;
    global shape modes (SVD): 0.32 error with 8 modes, 0.05 with 64                 -> useless, the load moves;
    two levels (this file): every vertex keeps a COARSE line (every 8th station), vertices near the path keep a
        FINE window of the residual around the place where their line is sharp: 22 + 0.4 x 27 = 32 tensor pairs
        per vertex instead of 169, error at the floor. Residual dropped below eps costs at most 2 x eps in u.

Files written by pack() are the textures themselves (RGBA half floats, little endian), so the page uploads them
without touching a value, and the backend reads the same bytes:
    <case>.mv.coarse.rgba16f   per vertex 2*nc texels: nc x (xx, yy, zz, 0) then nc x (xy, yz, zx, 0)   [MPa per N]
    <case>.mv.fine.rgba16f     per row    2*W  texels: W  x (xx, yy, zz, a) then W  x (xy, yz, zx, 0);
                               a of the row's first texel = j0, the fine station where the window starts
    <case>.mv.row.f32          per vertex: 1 + its row in the fine file, 0 = no fine window
Both per-vertex files are in vertex order and the rows are in rising vertex order, so the first n_lite vertices are
a prefix of each file (FE-DMESH's `lite` level).

Run:  python fe_moving_reference.py <family.npz> <out folder>
"""

from __future__ import annotations

import json
import sys
import time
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


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    fam = np.load(sys.argv[1])
    out_dir = Path(sys.argv[2])
    S3 = fam["S"].astype(np.float64)                                     # (V, 3, nf): xx, yy, xy of the 2D prototype
    V, _, nf0 = S3.shape
    ratio = 8
    nf = (nf0 - 1) // ratio * ratio + 1
    S = np.zeros((V, 6, nf))
    S[:, 0], S[:, 1], S[:, 3] = S3[:, 0, :nf], S3[:, 1, :nf], S3[:, 2, :nf]
    S *= 300.0                                                           # MPa at the family's peak: u = 1 at 300 MPa
    inv_allow = 1 / 300.0
    t0 = time.perf_counter()
    enc = encode_two_level(S, ratio, eps=0.005 * 300.0)
    t_enc = time.perf_counter() - t0
    m = enc["meta"]
    truth = vm6(S.transpose(0, 2, 1)) * inv_allow                        # (V, nf)
    err = max(float(np.abs(live_u(enc, [(float(j), 1.0)], inv_allow) - truth[:, j]).max()) for j in range(nf))
    rng = np.random.default_rng(3)
    cases = [[(40.25, 1.0)], [(100.5, 0.8), (120.5, 0.25)], [(0.0, 0.5), (float(nf - 1), 0.7)], [(63.99, 1.3), (64.0, -0.4)]]
    t0 = time.perf_counter()
    for _ in range(79):
        live_u(enc, [(float(rng.uniform(0, nf - 1)), 1.0), (float(rng.uniform(0, nf - 1)), 0.3)], inv_allow)
    t_peaks = time.perf_counter() - t0
    names = pack(enc, out_dir, "mv_test")
    expect = np.stack([live_u(enc, c, inv_allow) for c in cases]).astype("<f4")
    (out_dir / "mv_test.expect.f32").write_bytes(expect.tobytes())
    n_lite = V // 4
    lite_ok = bool(np.array_equal(live_u(enc, cases[1], inv_allow, n_lite), live_u(enc, cases[1], inv_allow)[:n_lite]))
    (out_dir / "mv_test.json").write_text(json.dumps({**m, "files": names, "inv_allow": inv_allow, "cases": cases,
                                                      "n_rows_lite": int((enc["row"][:n_lite] > 0).sum())}), encoding="utf-8")
    # several paths on one axis: two halves of the travel and a load that does not move
    pa, pb, pc = S[:, :, :81], S[:, :, 88:169], np.repeat(S[:, :, 40:41], ratio + 1, axis=2)
    S_all, starts = concat_paths([pa, pb, pc], ratio)
    enc3 = encode_two_level(S_all, ratio, eps=0.005 * 300.0)
    e3 = 0.0
    for P, o in zip((pa, pb, pc), starts):
        for jj in (0, 3, 40, P.shape[2] - 1):
            jj = min(jj, P.shape[2] - 1)
            e3 = max(e3, float(np.abs(live_u(enc3, [(float(o + jj), 1.0)], inv_allow) - vm6(P[:, :, jj]) * inv_allow).max()))
    two = live_u(enc3, [(starts[0] + 20.5, 0.6), (starts[2] + 2.0, 0.4)], inv_allow)       # a moving and a fixed load together
    ref = vm6(0.6 * 0.5 * (pa[:, :, 20] + pa[:, :, 21]) + 0.4 * pc[:, :, 0]) * inv_allow
    full = V * nf * 6 * 2
    size = sum(enc[k].nbytes for k in ("coarse", "fine", "row"))
    print(json.dumps({"vertices": V, "fine_stations": nf, "coarse_stations": m["n_coarse"], "window": m["window"],
                      "vertices_with_window_pct": round(100 * m["n_rows"] / V, 1),
                      "bytes_all_stations_f16": full, "bytes_two_level": size, "ratio": round(full / size, 1),
                      "bytes_per_vertex": round(size / V), "max_err_u_at_stations": round(err, 4),
                      "encode_s": round(t_enc, 2), "peaks_79_samples_2_pins_ms": round(t_peaks * 1e3),
                      "lite_prefix_identical": lite_ok,
                      "three_paths": {"starts": starts, "stations": int(S_all.shape[2]), "max_err_u": round(e3, 4),
                                      "moving_plus_fixed_load_err_u": round(float(np.abs(two - ref).max()), 4)}, "expect_max_u": [round(float(e.max()), 4) for e in expect]}, indent=1))
