// PLAY-FIRST-PULL-SMOOTH: loading work of the page, a few ms per frame. A job is a generator that yields between steps
// of well under SLICE_MS (one bigger step that cannot be cut runs in a frame of its own when the step before it yields
// ALONE). One slice runs per animation frame, all jobs together, the lowest `rank` first; a slice also ends when a job
// ends, because whoever waits for that job goes on right after it. The result is the generator run in one go, bit for
// bit (runSteps). A hidden page has no frames to keep smooth: there a job runs through. No DOM beyond the clock.
export const SLICE_MS = 4;
export const ALONE = "alone";
// a page frame that worked longer than FULL_MS gets no slice, HOLD frames in a row at most; one over VERY_FULL_MS none,
// HOLD_LONG frames in a row at most (a PC that never draws faster still loads)
export const FULL_MS = 24, HOLD = 2, VERY_FULL_MS = 34, HOLD_LONG = 30;

export const runSteps = (steps) => {
  let r;
  do r = steps.next(); while (!r.done);
  return r.value;
};

// go() once, after the next frame's own work; a page that draws no frames goes on by the timer: soon when it is hidden,
// later when it is visible (the picture held up for 0.2 to 0.5 s: slices then would all count to that one frame).
// go(true) after a frame, go(false) by the timer. ACC-TAG-BASE: `stalled` = the last wait already ended by the timer:
// a page that has drawn nothing for STALL_MS has no frame to keep smooth, so its steps follow each other until a frame
// comes (at one step per STALL_MS the FE fields of a page that hardly draws took minutes to show).
export const STALL_MS = 1000;
export function afterFrame(go, stalled = false) {
  let raf = 0, timer = 0;
  const run = (framed) => {
    clearTimeout(timer);
    if (raf) cancelAnimationFrame(raf);
    go(framed);
  };
  if (typeof requestAnimationFrame === "function") raf = requestAnimationFrame(() => { raf = 0; clearTimeout(timer); timer = setTimeout(run, 0, true); });
  timer = setTimeout(run, typeof document === "undefined" || document.hidden ? 100 : stalled ? 0 : STALL_MS, false);
}

export class SliceQueue {
  constructor({ sliceMs = SLICE_MS } = {}) {
    this.sliceMs = sliceMs;
    this.jobs = []; // sorted by rank, first come first served within one
    this.booked = false;
    this.frameMs = 0; // the page's own work in the frame just drawn (pageFrame)
    this.held = 0;
    this.stalled = false; // the last wait for a frame ended without one
    this.stats = { slices: 0, longest_ms: 0 }; // for the tests: the clock time of the longest slice
  }

  // -> a promise of the generator's return value
  run(steps, rank = 0) {
    return new Promise((ok, fail) => {
      let k = this.jobs.length;
      while (k > 0 && this.jobs[k - 1].rank > rank) k--;
      this.jobs.splice(k, 0, { steps, rank, ok, fail });
      this._book();
    });
  }

  // Play's loop says what its frame took: a slice on top of a full one would make that frame the stutter
  pageFrame(ms) {
    this.frameMs = ms;
  }

  // the caller's next step in a slice of its own: `await slices.turn()`
  turn(rank = 0) {
    return this.run([][Symbol.iterator](), rank);
  }

  _book() {
    if (this.booked || !this.jobs.length) return;
    this.booked = true;
    afterFrame((framed) => {
      this.booked = false;
      if (!framed) this._stall();
      const full = (this.frameMs > FULL_MS && this.held < HOLD) || (this.frameMs > VERY_FULL_MS && this.held < HOLD_LONG);
      this.frameMs = 0;
      this.held = full ? this.held + 1 : 0;
      if (!full) this._slice();
      this._book();
    }, this.stalled);
  }

  // no frame came: go on without waiting, until the next frame the page does draw (a callback of its own: the next
  // step's timer comes before any frame and would cancel that step's)
  _stall() {
    if (this.stalled || typeof requestAnimationFrame !== "function") return;
    this.stalled = true;
    requestAnimationFrame(() => { this.stalled = false; });
  }

  _slice() {
    const t0 = performance.now(), hidden = typeof document !== "undefined" && document.hidden;
    while (this.jobs.length) {
      const job = this.jobs[0];
      let r;
      try {
        r = job.steps.next();
      } catch (err) {
        this.jobs.splice(this.jobs.indexOf(job), 1);
        job.fail(err);
        break;
      }
      if (r.done) {
        this.jobs.splice(this.jobs.indexOf(job), 1);
        job.ok(r.value);
        break;
      }
      if (!hidden && (r.value === ALONE || performance.now() - t0 >= this.sliceMs)) break;
    }
    this.stats.slices++;
    this.stats.longest_ms = Math.max(this.stats.longest_ms, performance.now() - t0);
  }
}

export const slices = new SliceQueue(); // the page's one queue
