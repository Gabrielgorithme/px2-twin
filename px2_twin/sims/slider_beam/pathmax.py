"""TRIG-22: exact maximum over (path point, y) of |sum_k a_pk B_k(y)| or of a resultant of two such sums.

Every quantity slider_beam and the rear pin evaluate along a path is linear in a few per-point coefficients
(the beam models are linear; see path.py and rear_pin.py): M(p, y) = sum_k a[p, k] * B[k, y]. A dense evaluation is
n_points x n_y (600 x 2300 here) per quantity, too slow for the engine's per-sim budget. This finds the same maximum
exactly by bounding: y is cut in blocks, each block gets the upper bound sum_k |a_pk| max_block |B_k|, the best
block of every point is evaluated exactly, and only (point, block) pairs whose bound reaches the best value found
are evaluated. Nothing is skipped that could hold the maximum, so the result is the dense maximum (to rounding).
"""

from __future__ import annotations

import numpy as np

BLOCK = 32


class Basis:
    """Basis rows B (K, Y), optionally restricted to columns `cols`, with their block maxima (computed once)."""

    def __init__(self, B: np.ndarray, cols: np.ndarray | None = None, block: int = BLOCK):
        self.cols = None if cols is None else np.asarray(cols)
        self.B = B if cols is None else B[:, cols]
        K, n = self.B.shape
        self.n, self.block = n, block
        nb = -(-n // block)
        pad = np.concatenate([np.abs(self.B), np.zeros((K, nb * block - n))], axis=1)
        self.bmax = pad.reshape(K, nb, block).max(axis=2)  # (K, nblk)
        self.starts = np.arange(nb) * block

    def col(self, c: int) -> int:
        return int(c if self.cols is None else self.cols[c])


def path_max(groups: list[tuple[np.ndarray, Basis]]) -> tuple[float, int, int]:
    """max over p, y of sqrt(sum_g (A_g[p] @ B_g[:, y])^2). groups: [(A (P, K_g), Basis)], one group = |.|.
    All bases share the same columns. Returns (value, point index, column index into the full y)."""
    b0 = groups[0][1]
    n, block = b0.n, b0.block
    ub2 = sum((np.abs(A) @ b.bmax) ** 2 for A, b in groups)  # (P, nblk), squared upper bounds
    off = np.arange(block)

    def exact(ps: np.ndarray, js: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Exact squared value and column of the block maximum for every (point, block) pair given."""
        idx = np.minimum(b0.starts[js][:, None] + off[None, :], n - 1)  # (m, block); the last block pads by repeat
        v2 = sum(np.einsum("mk,kmb->mb", A[ps], b.B[:, idx]) ** 2 for A, b in groups)
        i = np.argmax(v2, axis=1)
        r = np.arange(len(ps))
        return v2[r, i], idx[r, i]

    ps = np.arange(ub2.shape[0])
    v2, c = exact(ps, np.argmax(ub2, axis=1))
    k = int(np.argmax(v2))
    best = (float(v2[k]), int(ps[k]), int(c[k]))
    ps, js = np.nonzero(ub2 >= best[0] * (1.0 - 1e-12))
    if len(ps):
        v2, c = exact(ps, js)
        k = int(np.argmax(v2))
        if v2[k] > best[0]:
            best = (float(v2[k]), int(ps[k]), int(c[k]))
    v2, p, c = best
    return float(np.sqrt(v2)), p, b0.col(c)


def row_max(groups: list[tuple[np.ndarray, np.ndarray]]) -> tuple[float, int]:
    """Dense max over y for ONE point: groups [(a (K_g,), B (K_g, Y))]. Returns (value, column)."""
    v2 = sum((a @ B) ** 2 for a, B in groups)
    i = int(np.argmax(v2))
    return float(np.sqrt(v2[i])), i
