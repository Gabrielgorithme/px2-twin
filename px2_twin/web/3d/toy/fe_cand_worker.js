// Play's first-contact freeze (Gabriel 12-21, "the very first time the carriage hits the string, the whole twin freezes
// for 10 sec"): the live peak of the moving plate fields (fe_live.js mvPeak) needs a candidate vertex set per moving
// record, about 5 s of work per record. mode.js asks this module worker for it while Play is up and the record is
// loaded, so the first contact finds it ready. The same code as the main thread's path (fe_live.js mvCandidateVerts,
// fe_moving_math.js mvLines / mvU) on copies of the same data: the same vertices. Nothing else runs here.
// One job is { id, begin: sizes }, then the two big buffers in pieces { id, k, a, piece } (fe_cand.js _sendSteps), then
// { id, src, flags, scaling }, which starts the work.
import { mvCandidateVerts } from "./fe_live.js";
import { mvLines, mvU } from "../fe_moving_math.js";

let bufs = null; // { id, cBuf, fBuf } of the job being received

self.onmessage = (ev) => {
  const { id, begin, piece, k, a, src, flags, scaling } = ev.data;
  try {
    if (begin) {
      bufs = { id, cBuf: new ArrayBuffer(begin.cBuf), fBuf: new ArrayBuffer(begin.fBuf) };
      return;
    }
    if (bufs?.id !== id) throw new Error("a piece of another record");
    if (piece) {
      new Uint8Array(bufs[k]).set(new Uint8Array(piece), a);
      return;
    }
    const { cBuf, fBuf } = bufs;
    bufs = null;
    const { verts, probes } = mvCandidateVerts({ ...src, cBuf, fBuf }, flags, scaling, mvLines, mvU);
    self.postMessage({ id, verts, probes });
  } catch (err) {
    self.postMessage({ id, error: String(err?.message || err) });
  }
};
