"""Moving-load FE fields ("influence lines") for the twin: reference encoder, decoder, and cached loader.

Copied from docs/fe/twin_gpu/fe_moving_reference.py (FE-MOVE), extended with contiguous per-path fine windows
(path_ranges / w_chunk) so vertices excited by overlapping paths stay within w_cap and < 50 MB while preserving
single-window backward compatibility and the lite prefix property.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np


def vm6(s: np.ndarray) -> np.ndarray:
    """von Mises of (..., 6) tensors ordered xx, yy, zz, xy, yz, zx."""
    s0, s1, s2 = s[..., 0], s[..., 1], s[..., 2]
    s3, s4, s5 = s[..., 3], s[..., 4], s[..., 5]
    return np.sqrt(0.5 * ((s0 - s1) ** 2 + (s1 - s2) ** 2 + (s2 - s0) ** 2) + 3.0 * (s3 * s3 + s4 * s4 + s5 * s5))


def encode_two_level(
    S: np.ndarray,
    ratio: int,
    eps: float,
    w_cap: int = 64,
    path_ranges: list[tuple[int, int]] | None = None,
    w_chunk: int = 32,
    vm_check: bool = False,
) -> dict:
    """S: (V, 6, nf) unit-load tensors at nf fine stations, (nf - 1) divisible by `ratio`.

    eps: the largest residual component (same unit as S) that may be dropped. Choose it as
    eps_u * allowable / largest_live_force with eps_u = 0.005.
    When `path_ranges` is provided as [(start_0, len_0), ...], builds contiguous per-path fine windows
    per vertex (splitting spans > `w_chunk` into overlapping chunks) and stores `n_win` in f4[r0, 1, 3].
    When `vm_check` is True, uses a tighter drop threshold on both componentwise and von Mises residuals
    so both decoded component errors and decoded von Mises errors stay strictly <= 2 * eps.
    """
    V, C, nf = S.shape
    assert C == 6 and (nf - 1) % ratio == 0, "6 components, and the last fine station must be a coarse one"
    assert nf <= 2048, "j0 is stored in a half float"
    nc = (nf - 1) // ratio + 1
    work_dtype = np.float32 if S.dtype == np.float32 else np.float64
    coarse = S[:, :, ::ratio]                                            # (V, 6, nc), exact at coarse stations
    R = np.empty_like(S, dtype=work_dtype)
    need = np.zeros((V, nf), dtype=bool)
    thr = (0.75 * eps) if vm_check else eps
    for jj in range(nf):
        a = min(jj // ratio, nc - 2)
        f = work_dtype((jj - a * ratio) / ratio)
        diff = S[:, :, jj] - ((work_dtype(1.0) - f) * coarse[:, :, a] + f * coarse[:, :, a + 1])
        R[:, :, jj] = diff
        if vm_check:
            need[:, jj] = (np.abs(diff).max(axis=1) > thr) | (vm6(diff) > thr)
        else:
            need[:, jj] = np.abs(diff).max(axis=1) > thr

    if path_ranges is None:
        has = need.any(axis=1)
        first = need.argmax(axis=1)
        last = nf - 1 - need[:, ::-1].argmax(axis=1)
        span = np.where(has, last - first + 3, 0)                        # one station of padding on each side
        W = int(min(max(int(span.max()) if has.any() else 2, 2), nf))
        if W > w_cap:
            raise ValueError(f"fine window would be {W} stations (cap {w_cap}): use a smaller ratio or a larger eps")
        rows = np.flatnonzero(has)                                       # rising vertex order
        j0 = np.clip(first[rows] - 1, 0, nf - W)
        win = j0[:, None] + np.arange(W)[None, :]                        # (rows, W)
        fine = np.take_along_axis(R[rows], win[:, None, :].repeat(6, axis=1), axis=2)
        c4 = np.zeros((V, 2 * nc, 4), "<f2")
        c4[:, :nc, :3] = coarse[:, :3].transpose(0, 2, 1)
        c4[:, nc:, :3] = coarse[:, 3:].transpose(0, 2, 1)
        f4 = np.zeros((len(rows), 2 * W, 4), "<f2")
        if len(rows):
            f4[:, :W, :3] = fine[:, :3].transpose(0, 2, 1)
            f4[:, W:, :3] = fine[:, 3:].transpose(0, 2, 1)
            f4[:, 0, 3] = j0                                             # exact in a half float up to 2048
        row = np.zeros(V, "<f4")
        row[rows] = np.arange(len(rows)) + 1
        max_win = 1 if len(rows) else 0
        n_rows_total = int(len(rows))
    else:
        if w_chunk < 2 or w_chunk > w_cap:
            raise ValueError(f"w_chunk must be in [2, {w_cap}], got {w_chunk}")
        per_path_bounds: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []
        for o, n_k in path_ranges:
            if o < 0 or n_k < 2 or o + n_k > nf:
                raise ValueError(f"invalid path range ({o}, {n_k}) for nf={nf}")
            nk = need[:, o:o + n_k]
            hk = nk.any(axis=1)
            fk = o + nk.argmax(axis=1)
            lk = o + n_k - 1 - nk[:, ::-1].argmax(axis=1)
            lo_k = np.maximum(o, fk - 1)
            hi_k = np.minimum(o + n_k - 1, lk + 1)
            per_path_bounds.append((hk, lo_k, hi_k))

        row = np.zeros(V, "<f4")
        row_v: list[int] = []
        row_j0: list[int] = []
        first_row_idx: list[int] = []
        first_row_nwin: list[int] = []
        max_span = 2
        max_win = 0
        for v in range(V):
            chunks_v: list[tuple[int, int]] = []
            for hk, lo_k, hi_k in per_path_bounds:
                if not hk[v]:
                    continue
                lo, hi = int(lo_k[v]), int(hi_k[v])
                cur = lo
                while cur <= hi:
                    end = min(hi, cur + w_chunk - 1)
                    chunks_v.append((cur, end))
                    max_span = max(max_span, end - cur + 1)
                    if end == hi:
                        break
                    cur = end
            if chunks_v:
                r0 = len(row_v)
                nw = len(chunks_v)
                row[v] = float(r0 + 1)
                first_row_idx.append(r0)
                first_row_nwin.append(nw)
                max_win = max(max_win, nw)
                for cur, _end in chunks_v:
                    row_v.append(v)
                    row_j0.append(cur)

        W = int(min(max(max_span, 2), nf))
        if W > w_cap:
            raise ValueError(f"fine window would be {W} stations (cap {w_cap}): use a smaller ratio or a larger eps")

        c4 = np.zeros((V, 2 * nc, 4), "<f2")
        c4[:, :nc, :3] = coarse[:, :3].transpose(0, 2, 1)
        c4[:, nc:, :3] = coarse[:, 3:].transpose(0, 2, 1)
        n_rows_total = len(row_v)
        f4 = np.zeros((n_rows_total, 2 * W, 4), "<f2")
        if n_rows_total > 0:
            rv_arr = np.asarray(row_v, dtype=np.int64)
            j0_arr = np.clip(np.asarray(row_j0, dtype=np.int64), 0, nf - W)
            win = j0_arr[:, None] + np.arange(W)[None, :]
            fine = np.take_along_axis(R[rv_arr], win[:, None, :].repeat(6, axis=1), axis=2)
            f4[:, :W, :3] = fine[:, :3].transpose(0, 2, 1)
            f4[:, W:, :3] = fine[:, 3:].transpose(0, 2, 1)
            f4[:, 0, 3] = j0_arr
            f4[np.asarray(first_row_idx, dtype=np.int64), 1, 3] = np.asarray(first_row_nwin, dtype=np.float32)

    return {
        "coarse": c4,
        "fine": f4,
        "row": row,
        "meta": {
            "n_vertices": int(V),
            "n_fine": int(nf),
            "ratio": int(ratio),
            "n_coarse": int(nc),
            "window": W,
            "n_rows": n_rows_total,
            "max_windows": int(max_win),
            "eps": float(eps),
        },
    }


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


def count_rows_prefix(enc: dict, n_lite: int) -> int:
    """Count fine rows belonging to the first `n_lite` vertices (rows are emitted contiguously in rising vertex order)."""
    r = enc["row"][:n_lite]
    nz = np.flatnonzero(r > 0)
    if len(nz) == 0:
        return 0
    last_r0 = int(r[nz[-1]]) - 1
    n_win = max(1, int(round(float(enc["fine"][last_r0, 1, 3])))) if len(enc["fine"]) else 0
    return last_r0 + n_win


def _ensure_decode_cache(enc: dict) -> dict:
    """Build contiguous float32 coarse table and j0-sorted fine lookup once per loaded/encoded dict."""
    if "c_t" in enc and "j0_s" in enc and "row_v_s" in enc and "f6_s" in enc:
        return enc
    m = enc["meta"]
    nc = int(m["n_coarse"])
    V = int(m["n_vertices"])
    W = int(m["window"])
    c4_raw = enc["coarse"]
    c_t = np.empty((nc, V, 6), dtype=np.float32)
    c_t[:, :, :3] = c4_raw[:, :nc, :3].transpose(1, 0, 2)
    c_t[:, :, 3:] = c4_raw[:, nc:, :3].transpose(1, 0, 2)
    f32 = enc["fine"].astype(np.float32)
    if len(f32):
        r = enc["row"].astype(np.int64) - 1
        va = np.flatnonzero(r >= 0)
        r0 = r[va]
        nw = np.maximum(1, np.rint(f32[r0, 1, 3]).astype(np.int64))
        row_v = np.repeat(va, nw)
        j0_all = f32[:, 0, 3]
        ord_j = np.argsort(j0_all, kind="stable")
        j0_s = np.ascontiguousarray(j0_all[ord_j], dtype=np.float32)
        row_v_s = np.ascontiguousarray(row_v[ord_j], dtype=np.int64)
        f6_s = np.empty((len(ord_j), W, 6), dtype=np.float32)
        f6_s[:, :, :3] = f32[ord_j, :W, :3]
        f6_s[:, :, 3:] = f32[ord_j, W:, :3]
        has_overlap = bool((nw > 1).any()) if len(nw) else False
    else:
        j0_s = np.empty(0, dtype=np.float32)
        row_v_s = np.empty(0, dtype=np.int64)
        f6_s = np.empty((0, W, 6), dtype=np.float32)
        has_overlap = False
    enc["c_t"] = c_t
    enc["j0_s"] = j0_s
    enc["row_v_s"] = row_v_s
    enc["f6_s"] = f6_s
    enc["has_overlap"] = has_overlap
    return enc


def decode(enc: dict, q: float, n: int | None = None) -> np.ndarray:
    """Unit-load tensors (n, 6) at fine station coordinate q (a float). Matches the GPU shader."""
    _ensure_decode_cache(enc)
    m = enc["meta"]
    c_t, j0_s, row_v_s, f6_s = enc["c_t"], enc["j0_s"], enc["row_v_s"], enc["f6_s"]
    has_overlap = enc["has_overlap"]
    V = int(m["n_vertices"])
    n = V if n is None else n
    nc, W, nf = m["n_coarse"], m["window"], m["n_fine"]
    q = float(min(max(q, 0.0), nf - 1))
    qc = q / m["ratio"]
    a = min(int(qc), nc - 2)
    f = np.float32(qc - a)
    out = (np.float32(1.0) - f) * c_t[a, :n] + f * c_t[a + 1, :n]
    if len(j0_s):
        lo = int(np.searchsorted(j0_s, q - (W - 1), side="left"))
        hi = int(np.searchsorted(j0_s, q, side="right"))
        if hi > lo:
            idx = np.arange(lo, hi, dtype=np.int64)
            vk = row_v_s[lo:hi]
            if n < V:
                m_n = vk < n
                idx = idx[m_n]
                vk = vk[m_n]
            if has_overlap and len(vk) > 1:
                _, first = np.unique(vk, return_index=True)
                idx = idx[first]
                vk = vk[first]
            if len(vk):
                ql = q - j0_s[idx]
                b = np.clip(ql.astype(np.int64), 0, W - 2)
                g = (ql - b).astype(np.float32)[:, None]
                out[vk] += (np.float32(1.0) - g) * f6_s[idx, b] + g * f6_s[idx, b + 1]
    return out


def live_u(enc: dict, pins: list[tuple[float, float]], inv_allow: float, n: int | None = None) -> np.ndarray:
    """u at every vertex for pins = [(q, force), ...]: the number the page shows, and (its max) the live peak."""
    s = sum(w * decode(enc, q, n) for q, w in pins)
    return vm6(s) * inv_allow


def live_u_peaks(
    enc: dict,
    pins_list: list[list[tuple[float, float]]],
    inv_allow: float,
    valid_mask: np.ndarray | None = None,
) -> list[float]:
    """Compute peak unflagged live_u across a batch of pin lists using reusable scratch buffers."""
    _ensure_decode_cache(enc)
    m = enc["meta"]
    V = int(m["n_vertices"])
    if V == 0:
        return [0.0] * len(pins_list)
    nc = int(m["n_coarse"])
    W = int(m["window"])
    nf = int(m["n_fine"])
    ratio = float(m["ratio"])
    c_t, j0_s, row_v_s, f6_s = enc["c_t"], enc["j0_s"], enc["row_v_s"], enc["f6_s"]
    has_overlap = enc["has_overlap"]
    # float64 copy of j0_s, made once: searchsorted against a float q would otherwise upcast all rows per call.
    # float32 -> float64 is exact, so the indices are the same as before (checked bit-identical).
    j0_d = enc.get("j0_d")
    if j0_d is None or len(j0_d) != len(j0_s):
        j0_d = enc["j0_d"] = j0_s.astype(np.float64)
    inv_a = float(inv_allow)
    # Read-only overlapping view: pair_v[i, b] is window columns b and b + 1 of fine row i (12 adjacent floats).
    pair_v = (
        np.lib.stride_tricks.as_strided(
            f6_s, shape=(len(f6_s), W - 1, 12), strides=f6_s.strides, writeable=False
        )
        if len(f6_s) and W >= 2
        else None
    )

    buf = np.empty((V, 6), dtype=np.float32)
    tmp = np.empty((V, 6), dtype=np.float32)
    d0 = np.empty(V, dtype=np.float32)
    d1 = np.empty(V, dtype=np.float32)
    d2 = np.empty(V, dtype=np.float32)
    inv_mask = ~valid_mask if valid_mask is not None else None
    has_fine = len(j0_s) > 0

    out: list[float] = []
    for pins in pins_list:
        if not pins:
            out.append(0.0)
            continue
        first = True
        for q_raw, w in pins:
            q = float(min(max(q_raw, 0.0), nf - 1))
            qc = q / ratio
            a = min(int(qc), nc - 2)
            ff = np.float32(qc - a)
            wf = np.float32(w)
            if first:
                np.multiply(c_t[a], wf * (np.float32(1.0) - ff), out=buf)
                first = False
            else:
                np.multiply(c_t[a], wf * (np.float32(1.0) - ff), out=tmp)
                buf += tmp
            np.multiply(c_t[a + 1], wf * ff, out=tmp)
            buf += tmp
        if has_fine:
            for q_raw, w in pins:
                q = float(min(max(q_raw, 0.0), nf - 1))
                lo = int(np.searchsorted(j0_d, q - (W - 1), side="left"))
                hi = int(np.searchsorted(j0_d, q, side="right"))
                if hi <= lo:
                    continue
                wf = np.float32(w)
                if has_overlap and (hi - lo) > 1:
                    vk_slice = row_v_s[lo:hi]
                    _, first_i = np.unique(vk_slice, return_index=True)
                    idx = lo + first_i
                    vk = vk_slice[first_i]
                    ql = q - j0_s[idx]
                else:
                    idx = np.arange(lo, hi)
                    vk = row_v_s[lo:hi]
                    ql = q - j0_s[lo:hi]
                b = np.clip(ql.astype(np.int64), 0, W - 2)
                g = (ql - b).astype(np.float32)[:, None]
                # Gather only the two window columns used (b, b + 1), not all W, then the same float32
                # products and sum as wf * ((1 - g) * r0 + g * r1), in place on the gathered copy.
                pair = pair_v[idx, b]
                r0 = pair[:, :6]
                r1 = pair[:, 6:]
                np.multiply(r0, np.float32(1.0) - g, out=r0)
                np.multiply(r1, g, out=r1)
                np.add(r0, r1, out=r0)
                np.multiply(r0, wf, out=r0)
                buf[vk] += r0

        np.subtract(buf[:, 0], buf[:, 1], out=d0)
        np.multiply(d0, d0, out=d0)
        np.subtract(buf[:, 1], buf[:, 2], out=d1)
        np.multiply(d1, d1, out=d1)
        d0 += d1
        np.subtract(buf[:, 2], buf[:, 0], out=d1)
        np.multiply(d1, d1, out=d1)
        d0 += d1
        d0 *= np.float32(0.5)

        np.multiply(buf[:, 3], buf[:, 3], out=d1)
        np.multiply(buf[:, 4], buf[:, 4], out=d2)
        d1 += d2
        np.multiply(buf[:, 5], buf[:, 5], out=d2)
        d1 += d2
        d1 *= np.float32(3.0)
        d0 += d1

        if inv_mask is not None:
            d0[inv_mask] = np.float32(-1.0)
        bad = ~np.isfinite(d0)
        if bad.any():
            d0[bad] = np.float32(-1.0)
        m2 = float(d0.max())
        out.append(float(np.sqrt(m2) * inv_a) if m2 >= 0.0 else 0.0)
    return out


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


# DESIGN_LOCK: committed files stay under 50 MB. A fine texture over FINE_SPLIT_BYTES is written as two files on a row
# boundary: rows [0, K) in mv_<key>.fine.rgba16f (holds the lite prefix, read by HTTP Range) and rows [K, n_rows) in
# mv_<key>.fine2.rgba16f (names["fine2"]); K = ceil(n_rows / 2). Readers concatenate the two (fine_part_paths).
# LIMB-TWIN: the coarse texture (one row per vertex) is split the same way, on a vertex boundary: vertices [0, K) in
# mv_<key>.coarse.rgba16f (holds the lite vertex prefix, read by HTTP Range) and [K, n_vertices) in
# mv_<key>.coarse2.rgba16f (names["coarse2"]), with the same rule fine_split_rows.
FINE_SPLIT_BYTES = 45_000_000


def fine_split_rows(n_rows: int, row_bytes: int) -> int:
    """Rows in the first fine file: n_rows when the texture fits in one file, else ceil(n_rows / 2)."""
    if n_rows * row_bytes <= FINE_SPLIT_BYTES:
        return int(n_rows)
    return int((n_rows + 1) // 2)


def pack_content(enc: dict, folder: Path) -> tuple[str, dict[str, str]]:
    """Write content-addressed mv_<key>.{coarse.rgba16f,fine.rgba16f[,fine2.rgba16f],row.f32} idempotently;
    return (key, names). The key hashes the whole fine texture, split or not."""
    folder.mkdir(parents=True, exist_ok=True)
    key = moving_content_key(enc)
    fine = np.ascontiguousarray(enc["fine"])
    n_rows = int(fine.shape[0])
    row_bytes = int(fine[:1].nbytes) if n_rows else 0
    k_rows = fine_split_rows(n_rows, row_bytes) if n_rows else 0
    names = {
        "coarse": f"mv_{key}.coarse.rgba16f",
        "fine": f"mv_{key}.fine.rgba16f",
        "row": f"mv_{key}.row.f32",
    }
    coarse = np.ascontiguousarray(enc["coarse"])
    n_v = int(coarse.shape[0])
    k_v = fine_split_rows(n_v, int(coarse[:1].nbytes)) if n_v else 0
    blobs = {"coarse": coarse[:k_v] if n_v else coarse, "fine": fine[:k_rows] if n_rows else fine, "row": enc["row"]}
    if n_rows and k_rows < n_rows:
        names["fine2"] = f"mv_{key}.fine2.rgba16f"
        blobs["fine2"] = fine[k_rows:]
    if n_v and k_v < n_v:
        names["coarse2"] = f"mv_{key}.coarse2.rgba16f"
        blobs["coarse2"] = coarse[k_v:]
    for k, fname in names.items():
        p = folder / fname
        raw = np.ascontiguousarray(blobs[k]).tobytes()
        if not p.is_file() or p.stat().st_size != len(raw):
            p.write_bytes(raw)
    return key, names


def fine_part_paths(fine_path: Path) -> list[Path]:
    """The fine texture's files in row order: [fine] or [fine, fine2] when the sibling second part exists."""
    return _part_paths(fine_path, "fine")


def coarse_part_paths(coarse_path: Path) -> list[Path]:
    """The coarse texture's files in vertex order: [coarse] or [coarse, coarse2] when the sibling second part exists."""
    return _part_paths(coarse_path, "coarse")


def _part_paths(path: Path, level: str) -> list[Path]:
    fp = Path(path)
    name = fp.name
    if f".{level}." in name:
        p2 = fp.with_name(name.replace(f".{level}.", f".{level}2.", 1))
        if p2.is_file():
            return [fp, p2]
    return [fp]


_ENC_CACHE: dict[tuple, dict] = {}


def load_moving_encoded(coarse_path: Path, fine_path: Path, row_path: Path, axis: dict) -> dict:
    """Load packed moving-load arrays into a decode()-compatible dict, cached by file path, size, and mtime_ns."""
    cp = Path(coarse_path).resolve()
    fp = Path(fine_path).resolve()
    rp = Path(row_path).resolve()
    rs = rp.stat()
    cparts = [q.resolve() for q in coarse_part_paths(cp)]
    cstats = [q.stat() for q in cparts]
    fparts = [q.resolve() for q in fine_part_paths(fp)]
    fstats = [q.stat() for q in fparts]
    n_coarse = int(axis["n_coarse"])
    window = int(axis["window"])
    n_rows = int(axis["n_rows"])
    ratio = int(axis["ratio"])
    n_fine = int(axis["n_fine"])
    max_windows = int(axis.get("max_windows", 1 if n_rows > 0 else 0))
    key = (
        tuple((str(q), st.st_size, st.st_mtime_ns) for q, st in zip(cparts, cstats)),
        tuple((str(q), st.st_size, st.st_mtime_ns) for q, st in zip(fparts, fstats)),
        str(rp), rs.st_size, rs.st_mtime_ns,
        ratio, n_fine, n_coarse, window, n_rows, max_windows,
    )
    cached = _ENC_CACHE.get(key)
    if cached is not None:
        return cached

    row = np.fromfile(rp, dtype="<f4")
    n_verts = int(len(row))
    coarse = np.concatenate([np.fromfile(q, dtype="<f2") for q in cparts]).reshape((n_verts, 2 * n_coarse, 4))
    fine = (
        np.concatenate([np.fromfile(q, dtype="<f2") for q in fparts]).reshape((n_rows, 2 * window, 4))
        if n_rows > 0
        else np.zeros((0, 2 * window, 4), dtype="<f2")
    )
    enc = {
        "coarse": coarse,
        "fine": fine,
        "row": row,
        "meta": {
            "n_vertices": n_verts,
            "n_fine": n_fine,
            "ratio": ratio,
            "n_coarse": n_coarse,
            "window": window,
            "n_rows": n_rows,
            "max_windows": max_windows,
        },
    }
    _ensure_decode_cache(enc)
    if len(_ENC_CACHE) > 8:
        _ENC_CACHE.clear()
    _ENC_CACHE[key] = enc
    return enc
