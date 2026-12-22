// PLAY-CONTACT-FREEZE (Gabriel 12-21: "In play mode first contact between carriage and string results in a freeze, this
// used to be a bug that was solved"): who builds the live-peak candidates of the moving plate fields (fe_live.js
// mvCandidateSteps, 3 to 4 s of work per record), never the main thread in one go:
//   1. the module worker toy/fe_cand_worker.js, one record at a time; its copy of the record (up to about 50 MB, 50 to
//      170 ms in one postMessage, measured 12-22) is made and sent COPY_BYTES at a time (PLAY-FIRST-PULL-SMOOTH);
//   2. a worker that fails (its file, an error it answers) is started once more; one with no answer in WORKER_WAIT_MS is
//      given up;
//   3. where no worker works, the same steps run here in slices of SLICE_MS, SLICE_GAP_MS apart (as does the decoding of
//      the candidates a worker answers).
// Until a record's candidates are there Play shows its peak as being prepared (mode.js peakMv, liveFe). All three run the
// same code on the same data: the same candidates, bit for bit (test_toy_loads.py). No DOM, no three.js.
import { mvCandidateSteps, mvCandidatesSetSteps, mvSource } from "./fe_live.js";
import { slices } from "../slices.js";

export const WORKER_WAIT_MS = 60000; // a record takes 3 to 4 s in the worker on a quiet PC; 15 times that on a busy one
export const WORKER_TRIES = 2;
export const SLICE_MS = 4;
export const SLICE_GAP_MS = 12;
export const SLICE_CHUNK = 128; // vertices per step of a slice (the result does not depend on it)
export const COPY_BYTES = 1 << 20;

const newWorker = () => new Worker(new URL("./fe_cand_worker.js", import.meta.url), { type: "module" });

export class CandidateBuilder {
  // onReady(mv): a record's candidates were just stored (mv._cand)
  constructor({ mvLines, mvU, onReady = () => {}, waitMs = WORKER_WAIT_MS, sliceMs = SLICE_MS }) {
    Object.assign(this, { mvLines, mvU, onReady, waitMs, sliceMs });
    this.wanted = []; // [{ mv, flags, scaling }] in the order they are built
    this.job = null; // the record being built: { id, mv, flags, scaling, by, t0 }
    this.worker = null;
    this.fails = 0;
    this.nextId = 0;
    this.timer = 0;
    this.closed = false;
    this.built = { worker: 0, slices: 0 }; // for the tests
  }

  // the records to have ready now (mode.js asks once a second); the ones done or being built are skipped
  want(list) {
    if (this.closed) return;
    this.wanted = list;
    if (this.job?.by === "worker" && !this.job.answered && performance.now() - this.job.t0 > this.waitMs) {
      this.fails = WORKER_TRIES; // it hangs, or gets no processor time at all: no second wait
      this._retry();
    } else this._next();
  }

  _next() {
    if (this.closed || this.job) return;
    const w = this.wanted.find((x) => !x.mv._cand);
    if (!w) {
      this._endWorker(); // its memory goes with it
      return;
    }
    this._start(w);
  }

  _start({ mv, flags, scaling }) {
    const job = (this.job = { id: ++this.nextId, mv, flags, scaling, by: "worker", t0: performance.now() });
    if (this.fails < WORKER_TRIES) {
      try {
        this.worker ||= this._newWorker();
        slices.run(this._sendSteps(job, this.worker), 1).catch(() => { if (this.job === job) this._failed(); });
        return;
      } catch (_) {
        this._endWorker();
        this.fails = WORKER_TRIES; // no module workers here
      }
    }
    job.by = "slices";
    this._slices(job, mvCandidateSteps(mvSource(mv), flags, scaling, this.mvLines, this.mvU, { chunk: SLICE_CHUNK }), (r) => this._answer(r));
  }

  // the record to the worker, in pieces; the last message starts its work. Stops when another job took over.
  *_sendSteps(job, w) {
    const { cBuf, fBuf, ...src } = mvSource(job.mv), bufs = { cBuf, fBuf };
    w.postMessage({ id: job.id, begin: { cBuf: cBuf.byteLength, fBuf: fBuf.byteLength } });
    for (const k of Object.keys(bufs)) {
      for (let a = 0; a < bufs[k].byteLength; a += COPY_BYTES) {
        yield;
        if (this.closed || this.job !== job) return;
        const piece = bufs[k].slice(a, a + COPY_BYTES);
        w.postMessage({ id: job.id, k, a, piece }, [piece]);
      }
    }
    w.postMessage({ id: job.id, src, flags: job.flags || null, scaling: job.scaling });
  }

  // run a generator in slices while `job` is the one being built, then done(its value)
  _slices(job, steps, done) {
    const slice = () => {
      if (this.closed || this.job !== job) return;
      const end = performance.now() + this.sliceMs;
      let r;
      do r = steps.next(); while (!r.done && performance.now() < end);
      if (r.done) done(r.value);
      else this.timer = setTimeout(slice, SLICE_GAP_MS);
    };
    this.timer = setTimeout(slice, SLICE_GAP_MS);
  }

  _newWorker() {
    const w = newWorker();
    w.onmessage = (ev) => {
      if (w !== this.worker || ev.data.id !== this.job?.id || this.job.answered) return;
      if (ev.data.error) this._failed();
      else this._answer(ev.data);
    };
    w.onerror = w.onmessageerror = (ev) => {
      ev.preventDefault?.();
      if (w === this.worker && this.job && !this.job.answered) this._failed();
    };
    return w;
  }

  _failed() {
    this.fails++;
    this._retry();
  }

  _retry() {
    const job = this.job;
    this._endWorker();
    this.job = null;
    if (job) this._start(job);
  }

  // the candidate vertices are known: decode and store them, then the next record (its copy to the worker in a later task)
  _answer({ verts, probes }) {
    const job = this.job;
    job.answered = true;
    if (job.by === "worker") this.fails = 0;
    this._slices(job, mvCandidatesSetSteps(job.mv, verts, probes, this.mvLines), () => {
      this.job = null;
      this.built[job.by]++;
      this.onReady(job.mv);
      this.timer = setTimeout(() => this._next(), SLICE_GAP_MS);
    });
  }

  _endWorker() {
    this.worker?.terminate();
    this.worker = null;
  }

  close() {
    this.closed = true;
    clearTimeout(this.timer);
    this._endWorker();
    this.job = null;
    this.wanted = [];
  }
}
