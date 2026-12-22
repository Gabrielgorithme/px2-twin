// PLAY-FIRST-PULL-SMOOTH: big files for Play, downloaded by a worker and handed over whole. Read on the page, a 45 MB file
// is several hundred small tasks and the clean-up of its pieces: together 60 to 110 ms in one frame when the picture was
// held up (measured 12-22). Where the worker does not start, the page downloads them itself, as before.
let worker = null, broken = false, nextId = 0;
const waiting = new Map(); // id -> { ok, own }

function start() {
  worker = new Worker(new URL("./load_bytes_worker.js", import.meta.url), { type: "module" });
  worker.onmessage = ({ data: { id, buffer, bytes } }) => {
    const w = waiting.get(id);
    waiting.delete(id);
    w?.ok({ buffer, bytes });
  };
  worker.onerror = worker.onmessageerror = (ev) => { // its file, or its memory: every open job on the page
    ev.preventDefault?.();
    broken = true;
    worker.terminate();
    worker = null;
    const open = [...waiting.values()];
    waiting.clear();
    for (const w of open) w.own().then(w.ok, () => w.ok({ buffer: null, bytes: 0 }));
  };
}

// parts: [{ url, headers? }], put one after the other in a buffer of `size` bytes, at most `fit` of them kept (size null:
// one part, as it is); own: the page's way -> the same answer.
// -> { buffer, bytes } (bytes received, 0 when a request failed)
export function loadBytes(parts, size, fit, own) {
  if (!broken && !worker) {
    try { start(); } catch (_) { broken = true; }
  }
  if (broken) return own();
  return new Promise((ok) => {
    const id = ++nextId;
    waiting.set(id, { ok, own });
    worker.postMessage({ id, size, fit, parts: parts.map((p) => ({ url: new URL(p.url, location.href).href, headers: p.headers })) });
  });
}
