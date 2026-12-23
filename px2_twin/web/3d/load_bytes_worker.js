// PLAY-FIRST-PULL-SMOOTH: downloads for load_bytes.js. One job is { id, parts: [{ url, headers }], size, fit }: the bodies
// one after the other in one buffer of `size` bytes, at most `fit` of them kept and the rest zero; with size null the one
// file as it is. Answers { id, buffer, bytes }: the bytes received, 0 when a request failed.
self.onmessage = async (ev) => {
  const { id, parts, size, fit } = ev.data;
  let buffer = null, bytes = 0;
  try {
    const rs = await Promise.all(parts.map((p) => fetch(p.url, p.headers ? { headers: p.headers } : undefined)));
    if (rs.every((r) => r.ok)) {
      if (size === null) {
        buffer = await rs[0].arrayBuffer();
        bytes = buffer.byteLength;
      } else {
        const out = new Uint8Array(size);
        for (const r of rs) {
          const b = new Uint8Array(await r.arrayBuffer());
          if (bytes < fit) out.set(bytes + b.length > fit ? b.subarray(0, fit - bytes) : b, bytes);
          bytes += b.length;
        }
        buffer = out.buffer;
      }
    }
  } catch (_) {
    buffer = null;
    bytes = 0;
  }
  self.postMessage({ id, buffer, bytes }, buffer ? [buffer] : []);
};
