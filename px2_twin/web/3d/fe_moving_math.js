// GPU-MOVE: mvLines / mvU, the JavaScript copy of decode() for a few vertices, moved out of fe_moving.js unchanged so a
// worker can import them (no three.js here; fe_moving.js re-exports both). Play's first-contact freeze (Gabriel 12-21):
// toy/fe_cand_worker.js builds the live-peak candidates of a moving record with these, off the main thread.

const f16 = (h) => {
  const s = h & 0x8000 ? -1 : 1, e = (h & 0x7c00) >> 10, f = h & 0x03ff;
  if (e === 0) return s * 6.103515625e-5 * (f / 1024);
  if (e === 31) return f ? NaN : s * Infinity;
  return s * 2 ** (e - 15) * (1 + f / 1024);
};

// The decoded lines of a few vertices: per vertex its coarse line (nc x 6) and its fine chunks ({ j0, f: W x 6 }).
export function mvLines(meta, coarseBuf, fineBuf, rowArr, verts) {
  const nc = meta.n_coarse, W = meta.window, c16 = new Uint16Array(coarseBuf), f16a = new Uint16Array(fineBuf);
  const nRowsHave = Math.floor(f16a.length / (8 * W));
  return verts.map((v) => {
    const c = new Float32Array(nc * 6);
    for (let j = 0; j < nc; j++) for (let k = 0; k < 3; k++) {
      c[6 * j + k] = f16(c16[4 * (v * 2 * nc + j) + k]);
      c[6 * j + 3 + k] = f16(c16[4 * (v * 2 * nc + nc + j) + k]);
    }
    const chunks = [], r0 = Math.round(rowArr[v]) - 1;
    if (r0 >= 0 && r0 < nRowsHave) {
      const nWin = Math.max(1, Math.round(f16(f16a[4 * (r0 * 2 * W + 1) + 3])));
      for (let k = 0; k < nWin && r0 + k < nRowsHave; k++) {
        const rb = (r0 + k) * 2 * W, f = new Float32Array(W * 6);
        for (let b = 0; b < W; b++) for (let i = 0; i < 3; i++) {
          f[6 * b + i] = f16(f16a[4 * (rb + b) + i]);
          f[6 * b + 3 + i] = f16(f16a[4 * (rb + W + b) + i]);
        }
        chunks.push({ j0: f16(f16a[4 * rb + 3]), f });
      }
    }
    return { v, c, chunks };
  });
}

// u at the vertices of mvLines for pins = [[q, force], ...]: the same arithmetic as the shader and decode().
// Used for the outline contrast and by the self-check, never shown as a number.
export function mvU(meta, lines, pins, invAllow) {
  const nc = meta.n_coarse, W = meta.window, last = meta.n_fine - 1, out = new Float32Array(lines.length), t = new Float64Array(6);
  lines.forEach((L, i) => {
    t.fill(0);
    for (const [q0, w] of pins) {
      const q = Math.min(Math.max(q0, 0), last), qc = q / meta.ratio, a = Math.min(Math.floor(qc), nc - 2), f = qc - a;
      for (let k = 0; k < 6; k++) t[k] += w * ((1 - f) * L.c[6 * a + k] + f * L.c[6 * (a + 1) + k]);
      for (const ch of L.chunks) {
        const ql = q - ch.j0;
        if (ql < 0 || ql > W - 1) continue;
        const b = Math.min(Math.floor(ql), W - 2), g = ql - b;
        for (let k = 0; k < 6; k++) t[k] += w * ((1 - g) * ch.f[6 * b + k] + g * ch.f[6 * (b + 1) + k]);
        break;
      }
    }
    const d0 = t[0] - t[1], d1 = t[1] - t[2], d2 = t[2] - t[0];
    out[i] = (0.5 * (d0 * d0 + d1 * d1 + d2 * d2) + 3 * (t[3] * t[3] + t[4] * t[4] + t[5] * t[5])) ** 0.5 * invAllow;
  });
  return out;
}
