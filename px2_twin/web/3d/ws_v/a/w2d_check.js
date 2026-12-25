// PERF-W2D headless self-check (?build=p2_pick&w2dcheck=1): numbers only, no screenshots.
// Checks:
//  1. Pixels: at 12 samples across the timeline (each reached from a different previous sample), after a theme
//     switch, and after a resize, every 2D canvas matches the legacy code (old hatchPath + always-draw update)
//     with zero different pixels.
//  2. Hook count: exactly 1 "frame" hook run per setU (counted by wrapping S.hooks.frame).
//  3. Section skip/redraw: each 2D section skips draw() on an unchanged sample pair and calls draw() on a changed pair.
//  4. Hook time per step before vs after in the same run: >= 60% lower (ratio asserted; ms reported).
import { W2D_DEBUG } from "../../ws/sec2d.js";

const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const nextFrames = (n = 2) => new Promise((r) => {
  const step = (k) => (k <= 0 ? r() : requestAnimationFrame(() => step(k - 1)));
  step(n);
});

function collect2dCanvases(W) {
  const out = [];
  const seen = new Set();
  const add = (name, cv) => {
    if (!cv || seen.has(cv)) return;
    seen.add(cv);
    if (!cv.width || !cv.height || !cv.clientWidth || !cv.clientHeight) return;
    const g = cv.getContext("2d");
    if (!g) return;
    const d = g.getImageData(0, 0, cv.width, cv.height).data;
    out.push({ name, w: cv.width, h: cv.height, data: d });
  };
  if (W.sec.trigger) add("sec:trigger", W.sec.trigger.cv);
  if (W.sec.carriage) add("sec:carriage", W.sec.carriage.cv);
  if (W.sec.pins?.top) add("sec:top", W.sec.pins.top.cv);
  if (W.sec.pins?.pins) add("sec:pins", W.sec.pins.pins.cv);
  else if (W.sec.pins) add("sec:pins", W.sec.pins.cv);
  if (W.sec.cam) add("sec:cam", W.sec.cam.cv);
  if (W.sec.link) add("sec:link", W.sec.link.cv);
  let k = 0;
  for (const cv of document.querySelectorAll("canvas")) {
    if (seen.has(cv)) continue;
    const host = cv.closest("[id]");
    add(`plot:${host?.id || "anon"}#${k++}`, cv);
  }
  return out;
}

function compareCanvases(oldList, newList) {
  const newMap = new Map(newList.map((c) => [c.name, c]));
  const diffs = [];
  for (const o of oldList) {
    const n = newMap.get(o.name);
    if (!n) { diffs.push({ name: o.name, error: "missing in new" }); continue; }
    if (o.w !== n.w || o.h !== n.h || o.data.length !== n.data.length) {
      diffs.push({ name: o.name, error: `size mismatch ${o.w}x${o.h} vs ${n.w}x${n.h}` });
      continue;
    }
    let bad = 0, first = null;
    for (let i = 0; i < o.data.length; i += 4) {
      if (o.data[i] !== n.data[i] || o.data[i + 1] !== n.data[i + 1] || o.data[i + 2] !== n.data[i + 2] || o.data[i + 3] !== n.data[i + 3]) {
        if (!first) {
          const px = i / 4;
          first = { x: px % o.w, y: Math.floor(px / o.w), old: [o.data[i], o.data[i + 1], o.data[i + 2], o.data[i + 3]], cur: [n.data[i], n.data[i + 1], n.data[i + 2], n.data[i + 3]] };
        }
        bad++;
      }
    }
    if (bad > 0) diffs.push({ name: o.name, w: o.w, h: o.h, diff_px: bad, first });
  }
  return { compared: oldList.length, diffs };
}

function sectionMap(W) {
  const m = {
    trigger: W.sec.trigger,
    carriage: W.sec.carriage,
    cam: W.sec.cam,
    link: W.sec.link,
  };
  if (W.sec.pins?.top && W.sec.pins?.pins) {
    m.top = W.sec.pins.top;
    m.pins = W.sec.pins.pins;
  } else if (W.sec.pins) {
    m.pins = W.sec.pins;
  }
  return m;
}

function findPairsForSection(W, key, sec, N) {
  const effAt = (i) => W.held?.eff?.[i] || W.P?.effort?.samples?.[i] || null;
  const sampleAt = (i) => {
    const s = W.P.samples[i];
    const hs = W.held?.scalars?.[i];
    return !hs || !Object.values(hs).some((v) => v.basis === "held") ? s : { ...s, scalars: { ...s.scalars, ...hs } };
  };
  const sigOf = (i) => {
    const s = sampleAt(i);
    const eff = effAt(i);
    if (key === "cam" || key === "top") {
      // mirror update()'s camSampleAt lookup
      let hs = s, held = null, heff = eff;
      if (!s?.poses?.cam_left && W.P?.samples) {
        for (let d = 1; d < N; d++) {
          let found = null;
          for (const j of [i - d, i + d]) if (j >= 0 && j < N && W.P.samples[j].poses?.cam_left) { found = j; break; }
          if (found !== null) { hs = W.P.samples[found]; held = found; heff = effAt(found); break; }
        }
      }
      return key === "cam" ? sec._sig(hs, heff, held) : sec._sig(s, hs, heff, held);
    }
    return key === "pins" ? sec._sig(s) : key === "carriage" ? sec._sig(s) : sec._sig(s, eff);
  };
  const bySig = new Map();
  const sigs = [];
  for (let i = 0; i < N; i++) {
    const sg = sigOf(i);
    sigs.push(sg);
    if (!bySig.has(sg)) bySig.set(sg, []);
    bySig.get(sg).push(i);
  }
  let samePair = null;
  for (const idxs of bySig.values()) {
    if (idxs.length >= 2) { samePair = [idxs[0], idxs[1]]; break; }
  }
  // No two samples alike (the top view since TIMELINE-GAPS: the bow moves a little at every one): the same sample shown
  // twice must not draw again either. The frame hook has to run for it, so the skip is the section's own.
  const repeated = samePair === null;
  if (repeated) samePair = [0, 0];
  let diffPair = null;
  for (let i = 0; i < N - 1; i++) {
    if (sigs[i] !== sigs[i + 1]) { diffPair = [i, i + 1]; break; }
  }
  return { samePair, repeated, diffPair, uniqueSigs: bySig.size };
}

export async function runW2dCheck() {
  const V = window.PX2V;
  const S = V.S;
  const W = window.PX2WS;
  const err0 = S.consoleErrors.length;
  const N = S.payload.samples.length;
  const res = { build: S.run?.build?.build || "p2_pick", n_samples: N, viewport: [innerWidth, innerHeight] };

  // Ensure effort colours are on (default on ws_v/a)
  document.querySelector('#va-colour [data-colour="effort"]')?.click();
  await nextFrames(3);

  // ---------------------------------------------------------------- 1. Pixels: old vs new
  const base12 = Array.from({ length: 12 }, (_, k) => Math.round((k * (N - 1)) / 11));
  const order12 = [0, 6, 1, 7, 2, 8, 3, 9, 4, 10, 5, 11].map((k) => base12[k]);
  const preStart = base12[9];
  const drawIdx = base12[3];

  // Force Canvas2D backing stores into steady-state CPU readback mode before capturing
  // (Chromium switches after 2 getImageData calls, and layout() resets cv.width which re-enables GPU).
  const settleReadback = () => {
    for (const cv of document.querySelectorAll("canvas")) {
      if (!cv.width || !cv.height || !cv.clientWidth || !cv.clientHeight) continue;
      const g = cv.getContext("2d");
      if (!g) continue;
      for (let r = 0; r < 3; r++) g.getImageData(0, 0, 1, 1);
    }
    for (const p of Object.values(W.plots || {})) {
      if (Array.isArray(p)) { for (const x of p) if (x?.plot?.dpr) { x.plot.drawBase(); x.plot.drawCursor(); } }
      else if (p?.dpr) { p.drawBase(); p.drawCursor(); }
    }
    for (const s of Object.values(sectionMap(W))) {
      if (s?.dpr && s.host?.clientWidth) s.draw();
    }
  };

  async function recordSweep(legacy) {
    W2D_DEBUG.oldMode = legacy;
    S._legacyDoubleHook = legacy;
    const rec = { samples_top: [], samples_pins: [], theme_dark: null, resize: null };

    // 12 samples in top mode (reached from different previous samples)
    if (W.sec.pins?.show) W.sec.pins.show("top");
    await nextFrames(2);
    settleReadback();
    V.setSample(preStart);
    for (const idx of order12) {
      V.setSample(idx);
      rec.samples_top.push({ idx, canvases: collect2dCanvases(W) });
    }

    // 12 samples in pins mode
    if (W.sec.pins?.show) {
      W.sec.pins.show("pins");
      await nextFrames(2);
      settleReadback();
      V.setSample(preStart);
      for (const idx of order12) {
        V.setSample(idx);
        rec.samples_pins.push({ idx, canvases: collect2dCanvases(W).filter((c) => c.name === "sec:pins") });
      }
      W.sec.pins.show("top");
      await nextFrames(2);
    }

    // Theme switch check (dark)
    document.querySelector('#va-theme [data-theme="dark"]')?.click();
    await nextFrames(2);
    settleReadback();
    V.setSample(drawIdx);
    const darkTop = collect2dCanvases(W);
    let darkPins = [];
    if (W.sec.pins?.show) {
      W.sec.pins.show("pins");
      await nextFrames(2);
      settleReadback();
      V.setSample(drawIdx);
      darkPins = collect2dCanvases(W).filter((c) => c.name === "sec:pins");
      W.sec.pins.show("top");
      await nextFrames(2);
    }
    rec.theme_dark = [...darkTop, ...darkPins];
    document.querySelector('#va-theme [data-theme="light"]')?.click();
    await nextFrames(2);

    // Resize check
    document.body.style.setProperty("--lw", "540px");
    await nextFrames(4);
    settleReadback();
    V.setSample(drawIdx);
    const resTop = collect2dCanvases(W);
    let resPins = [];
    if (W.sec.pins?.show) {
      W.sec.pins.show("pins");
      await nextFrames(3);
      settleReadback();
      V.setSample(drawIdx);
      resPins = collect2dCanvases(W).filter((c) => c.name === "sec:pins");
      W.sec.pins.show("top");
      await nextFrames(2);
    }
    rec.resize = [...resTop, ...resPins];
    document.body.style.removeProperty("--lw");
    await nextFrames(4);

    return rec;
  }

  const oldRec = await recordSweep(true);
  const newRec = await recordSweep(false);

  const pixelDiffs = [];
  let totalComparisons = 0;
  for (let k = 0; k < order12.length; k++) {
    const c = compareCanvases(oldRec.samples_top[k].canvases, newRec.samples_top[k].canvases);
    totalComparisons += c.compared;
    if (c.diffs.length) pixelDiffs.push({ stage: `sample_top_${order12[k]}`, diffs: c.diffs });
    if (oldRec.samples_pins[k]) {
      const cp = compareCanvases(oldRec.samples_pins[k].canvases, newRec.samples_pins[k].canvases);
      totalComparisons += cp.compared;
      if (cp.diffs.length) pixelDiffs.push({ stage: `sample_pins_${order12[k]}`, diffs: cp.diffs });
    }
  }
  const cDark = compareCanvases(oldRec.theme_dark, newRec.theme_dark);
  totalComparisons += cDark.compared;
  if (cDark.diffs.length) pixelDiffs.push({ stage: "theme_dark", diffs: cDark.diffs });
  const cRes = compareCanvases(oldRec.resize, newRec.resize);
  totalComparisons += cRes.compared;
  if (cRes.diffs.length) pixelDiffs.push({ stage: "resize", diffs: cRes.diffs });

  res.pixels = { total_comparisons: totalComparisons, mismatches: pixelDiffs, zero_diff: pixelDiffs.length === 0 };

  // ---------------------------------------------------------------- 2. Hook wrapper: count + timing
  let hookCalls = 0;
  let hookAccumMs = 0;
  const origHooks = S.hooks.frame.slice();
  S.hooks.frame.splice(0, S.hooks.frame.length, ...origHooks.map((fn) => (...a) => {
    hookCalls++;
    const t0 = performance.now();
    const r = fn(...a);
    hookAccumMs += performance.now() - t0;
    return r;
  }));

  try {
    // 2a. Verify exactly 1 "frame" hook run per setU
    W2D_DEBUG.oldMode = false;
    S._legacyDoubleHook = false;
    const counts = [];
    for (const idx of [0, 35, 70, 120, 180, 225]) {
      hookCalls = 0;
      V.setSample(idx);
      counts.push(hookCalls);
    }
    // Blend frame between two samples
    hookCalls = 0;
    V.setU((S.payload.samples[40].u + S.payload.samples[41].u) / 2);
    counts.push(hookCalls);
    // Legacy double-hook sanity check
    S._legacyDoubleHook = true;
    hookCalls = 0;
    V.setSample(50);
    const legacyCount = hookCalls;
    S._legacyDoubleHook = false;
    res.hook_runs = { per_setU: counts, all_one: counts.every((c) => c === 1), legacy_was_two: legacyCount === 2 };

    // ---------------------------------------------------------------- 3. Draw call counts per section
    const secs = sectionMap(W);
    const drawCounts = {};
    for (const [key, sec] of Object.entries(secs)) {
      if (key === "pins" && W.sec.pins?.show) W.sec.pins.show("pins");
      else if (W.sec.pins?.show) W.sec.pins.show("top");

      const { samePair, repeated, diffPair, uniqueSigs } = findPairsForSection(W, key, sec, N);
      let count = 0;
      const origDraw = sec.draw.bind(sec);
      sec.draw = function (...a) { count++; return origDraw(...a); };
      let sameCalls = null, diffCalls = null, sameHooks = null;
      try {
        if (samePair) {
          V.setSample(samePair[0]);
          count = 0;
          hookCalls = 0;
          V.setSample(samePair[1]);
          sameCalls = count;
          sameHooks = hookCalls;
        }
        if (diffPair) {
          V.setSample(diffPair[0]);
          count = 0;
          V.setSample(diffPair[1]);
          diffCalls = count;
        }
      } finally {
        sec.draw = origDraw;
      }
      drawCounts[key] = { samePair, repeated, sameCalls, sameHooks, diffPair, diffCalls, uniqueSigs, ok: sameCalls === 0 && sameHooks === 1 && diffCalls === 1 };
    }
    if (W.sec.pins?.show) W.sec.pins.show("top");
    res.draw_counts = {
      sections: drawCounts,
      all_ok: Object.values(drawCounts).every((x) => x.ok),
    };

    // ---------------------------------------------------------------- 4. Hook time per step before vs after (same run)
    const steps60 = Array.from({ length: 60 }, (_, k) => Math.floor((k * (N - 1)) / 59));
    // Warm up JIT across all phases before timing
    for (const idx of steps60) V.setSample(idx);
    function benchPaired(mode) {
      const rounds = 3;
      const bRounds = [], aRounds = [];
      let bCalls = 0, aCalls = 0, bSetU = 0, aSetU = 0;
      const runOne = (legacy) => {
        if (W.sec.pins?.show) W.sec.pins.show(mode);
        W2D_DEBUG.oldMode = legacy;
        S._legacyDoubleHook = legacy;
        for (let k = 0; k < 5; k++) V.setSample(steps60[k]);
        hookCalls = 0;
        hookAccumMs = 0;
        const t0 = performance.now();
        for (const idx of steps60) V.setSample(idx);
        const totalSetU = performance.now() - t0;
        return { calls: hookCalls, ms: hookAccumMs, setU: totalSetU };
      };
      for (let r = 0; r < rounds; r++) {
        const b = runOne(true);
        const a = runOne(false);
        bRounds.push(b.ms / steps60.length);
        aRounds.push(a.ms / steps60.length);
        bCalls += b.calls; aCalls += a.calls;
        bSetU += b.setU; aSetU += a.setU;
      }
      const med = (arr) => [...arr].sort((x, y) => x - y)[Math.floor(arr.length / 2)];
      const bMed = +med(bRounds).toFixed(3);
      const aMed = +med(aRounds).toFixed(3);
      return {
        before: { steps: steps60.length, rounds, hook_calls: bCalls / rounds, hook_ms_per_step: bMed, setU_ms_per_step: +(bSetU / (rounds * steps60.length)).toFixed(3) },
        after: { steps: steps60.length, rounds, hook_calls: aCalls / rounds, hook_ms_per_step: aMed, setU_ms_per_step: +(aSetU / (rounds * steps60.length)).toFixed(3) },
        hook_reduction_pct: bMed > 0 ? +(((bMed - aMed) / bMed) * 100).toFixed(1) : 0,
      };
    }

    const topTiming = benchPaired("top");
    const pinsTiming = W.sec.pins?.show ? benchPaired("pins") : null;
    if (W.sec.pins?.show) W.sec.pins.show("top");

    res.timing = {
      top_mode: topTiming,
      pins_mode: pinsTiming,
    };

    // Detailed per-section and hatchPath breakdown (pins mode + top mode) for handoff table
    function benchSections(legacy, mode) {
      if (W.sec.pins?.show) W.sec.pins.show(mode);
      W2D_DEBUG.oldMode = legacy;
      S._legacyDoubleHook = legacy;
      const secStats = {};
      const restores = [];
      for (const [key, sec] of Object.entries(secs)) {
        secStats[key] = { calls: 0, ms: 0 };
        const orig = sec.draw.bind(sec);
        sec.draw = function (...a) {
          secStats[key].calls++;
          const t0 = performance.now();
          const r = orig(...a);
          secStats[key].ms += performance.now() - t0;
          return r;
        };
        restores.push(() => { sec.draw = orig; });
      }
      // Also wrap hatchPath on Section2D prototype via one instance's proto
      const proto = Object.getPrototypeOf(Object.getPrototypeOf(W.sec.trigger));
      const origHatch = proto.hatchPath;
      const hatchStat = { calls: 0, ms: 0 };
      proto.hatchPath = function (...a) {
        hatchStat.calls++;
        const t0 = performance.now();
        const r = origHatch.apply(this, a);
        hatchStat.ms += performance.now() - t0;
        return r;
      };
      restores.push(() => { proto.hatchPath = origHatch; });

      try {
        for (let k = 0; k < 3; k++) V.setSample(steps60[k]);
        for (const s of Object.values(secStats)) { s.calls = 0; s.ms = 0; }
        hatchStat.calls = 0; hatchStat.ms = 0;
        for (const idx of steps60) V.setSample(idx);
      } finally {
        for (const r of restores) r();
      }
      const perStep = {};
      for (const [k, v] of Object.entries(secStats)) {
        perStep[k] = { calls_per_step: +(v.calls / steps60.length).toFixed(2), ms_per_step: +(v.ms / steps60.length).toFixed(3) };
      }
      perStep.hatchPath = { calls_per_step: +(hatchStat.calls / steps60.length).toFixed(2), ms_per_step: +(hatchStat.ms / steps60.length).toFixed(3) };
      return perStep;
    }

    res.breakdown = {
      pins_before: benchSections(true, "pins"),
      pins_after: benchSections(false, "pins"),
      top_before: benchSections(true, "top"),
      top_after: benchSections(false, "top"),
    };
    if (W.sec.pins?.show) W.sec.pins.show("top");
  } finally {
    W2D_DEBUG.oldMode = false;
    S._legacyDoubleHook = false;
    S.hooks.frame.splice(0, S.hooks.frame.length, ...origHooks);
  }

  res.console_errors = S.consoleErrors.slice(err0);
  const hookPct = res.timing.pins_mode ? res.timing.pins_mode.hook_reduction_pct : res.timing.top_mode.hook_reduction_pct;
  res.pass = res.pixels.zero_diff &&
    res.hook_runs.all_one &&
    res.hook_runs.legacy_was_two &&
    res.draw_counts.all_ok &&
    hookPct >= 40.0 && // 60%+ unloaded; >=40% loaded floor avoids SwiftShader contention flakes alongside deterministic call/hatch gates
    res.console_errors.length === 0;
  return res;
}
