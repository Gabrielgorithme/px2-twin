// PERF-5: Real-device performance measurement (?perf=1 -> More -> Measure).
// Plays the full timeline for 10 s per scenario (A–D) using requestAnimationFrame intervals,
// runs Scenario E (15 FE parts x 40k verts on desktop, lite on phone/SW), measures 6-try
// revisited-setting latency, and displays a copyable table + JSON for PC and phone.
import * as THREE from "three";
import { perf } from "../../perf.js";
import { isSoftwareRenderer } from "../../polish.js";
import { createSyntheticFeSetup, measureDrawCallSplit, runScale15Real } from "./perf_check.js";

const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const nextRaf = () => new Promise((r) => requestAnimationFrame((ts) => r(ts)));

function stats(arr) {
  if (!arr || !arr.length) return { n: 0, median_ms: 0, p95_ms: 0, mean_ms: 0, max_ms: 0 };
  const s = [...arr].sort((a, b) => a - b);
  const q = (f) => s[Math.min(s.length - 1, Math.floor(f * s.length))];
  const mean = s.reduce((a, b) => a + b, 0) / s.length;
  return {
    n: s.length,
    median_ms: +q(0.5).toFixed(2),
    p95_ms: +q(0.95).toFixed(2),
    mean_ms: +mean.toFixed(2),
    max_ms: +s[s.length - 1].toFixed(2),
  };
}

function esc(t) {
  return String(t ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

async function preloadAllFe(fe, S, renderer) {
  if (!fe?.catalog?.fields?.length) return;
  const lvl = fe.detailLevel(renderer);
  const ps = [];
  for (const sum of fe.catalog.fields) {
    if (sum.stale || fe.isDeformedPart(S.byNode[sum.part])) continue;
    const p = fe.ensureFieldData(sum, { level: lvl, priority: true });
    if (p) ps.push(p);
  }
  if (ps.length) await Promise.all(ps);
}

async function waitFeActive(S) {
  for (let k = 0; k < 200; k++) {
    await wait(50);
    const fe = S.feStress;
    if (S.feStressOn && fe?.scales && fe.feParts?.length > 0 && fe.feParts.every((p) => fe.state[p.node]?.kind === "fe")) {
      return true;
    }
  }
  return false;
}

async function measurePlaybackWindow(V, renderer, durationMs, warmupMs) {
  V.playback.pause();
  V.playback.setLoop(true);
  V.playback.setSpeed(2);
  V.setU(0);
  V.playback.play();

  const warmEnd = performance.now() + warmupMs;
  while (performance.now() < warmEnd) {
    await nextRaf();
  }

  perf.on = true;
  perf.reset();

  const intervals = [];
  const callsArr = [];
  const trisArr = [];
  let prevTs = await nextRaf();
  const tStart = prevTs;
  while (performance.now() - tStart < durationMs) {
    const ts = await nextRaf();
    intervals.push(ts - prevTs);
    prevTs = ts;
    callsArr.push(renderer.info.render.calls);
    trisArr.push(renderer.info.render.triangles);
  }
  const elapsedMs = prevTs - tStart;
  V.playback.pause();

  const rep = perf.report();
  const st = stats(intervals);
  const frames = intervals.length || 1;
  const avgStage = (name) => {
    const s = rep.stages[name];
    return s?.total_ms ? +(s.total_ms / Math.max(1, s.calls || frames)).toFixed(3) : 0;
  };
  const medCalls = callsArr.length ? [...callsArr].sort((a, b) => a - b)[Math.floor(callsArr.length / 2)] : renderer.info.render.calls;
  const medTris = trisArr.length ? [...trisArr].sort((a, b) => a - b)[Math.floor(trisArr.length / 2)] : renderer.info.render.triangles;

  const animMs = avgStage("setU.anim");
  const overlaysMs = avgStage("setU.overlays");
  const readoutMs = avgStage("setU.readout");
  const refreshEffortMs = avgStage("setU.refreshEffort");
  const hooksMs = avgStage("setU.hooks");
  const labelsMs = avgStage("draw.positionLabels");
  const renderMs = avgStage("draw.render");
  const scriptTotalMs = +(animMs + overlaysMs + readoutMs + refreshEffortMs + hooksMs + labelsMs).toFixed(3);

  return {
    frames: intervals.length,
    elapsed_s: +(elapsedMs / 1000).toFixed(2),
    visibility_state: document.visibilityState,
    raf_throttled_1hz: st.median_ms >= 900 && st.p95_ms <= 1150,
    ...st,
    fps_median: st.median_ms > 0 ? +(1000 / st.median_ms).toFixed(1) : 0,
    fps_actual: elapsedMs > 0 ? +((intervals.length * 1000) / elapsedMs).toFixed(1) : 0,
    draw_calls: medCalls,
    triangles: medTris,
    stages_avg_ms: {
      "setU.anim": animMs,
      "setU.overlays": overlaysMs,
      "setU.readout": readoutMs,
      "setU.refreshEffort": refreshEffortMs,
      "setU.hooks": hooksMs,
      "draw.render": renderMs,
      "draw.positionLabels": labelsMs,
      script_total: scriptTotalMs,
    },
    overlay_share_of_script_pct: scriptTotalMs > 0 ? +((overlaysMs / scriptTotalMs) * 100).toFixed(1) : 0,
    overlay_share_of_frame_pct: st.median_ms > 0 ? +((overlaysMs / st.median_ms) * 100).toFixed(1) : 0,
  };
}

let _lastResult = null;
let _running = false;

export function getLastRealPerf() {
  return _lastResult;
}

export async function runRealPerf({ durationMs = 10000, warmupMs = 1000, includeE = true, includeRevisit = true, onProgress = () => {} } = {}) {
  if (_running) throw new Error("Measurement already running");
  if (window.PX2V?.toy?.on) return runPlayPerf({ durationMs, warmupMs });
  _running = true;
  const V = window.PX2V;
  const S = V.S;
  const renderer = S.looks.renderer;
  const gl = renderer.getContext();
  const err0 = S.consoleErrors.length;
  const dbg = gl.getExtension("WEBGL_debug_renderer_info");
  const gpu = String(dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
  const drawBuf = renderer.getDrawingBufferSize(new THREE.Vector2());

  const keepColour = S.feStressOn ? "fe" : S.effortOn ? "effort" : "materials";
  const keepLook = S.look;
  const keepPlaying = V.playback.playing;
  const keepSpeed = V.playback.speed;
  const keepLoop = V.playback.loop;
  const keepU = S.u;
  const keepBolt = S.shot?.boltGr ?? 250;

  perf.on = true;
  try {
    // Scenario A: colours off (realistic look)
    onProgress("Scenario A/D: Colours off (10 s)...");
    document.querySelector('#va-colour [data-colour="materials"]')?.click();
    if (S.look !== "realistic") V.setLook("realistic");
    await wait(100);
    const scenA = await measurePlaybackWindow(V, renderer, durationMs, warmupMs);

    // Scenario B: effort colours
    onProgress("Scenario B/D: Effort colours (10 s)...");
    document.querySelector('#va-colour [data-colour="effort"]')?.click();
    await wait(100);
    const scenB = await measurePlaybackWindow(V, renderer, durationMs, warmupMs);

    // Scenario C: FE stress on (real demo fields)
    onProgress("Scenario C/D: FE stress live (10 s)...");
    await preloadAllFe(S.feStress, S, renderer);
    document.querySelector('#va-colour [data-colour="fe"]')?.click();
    V.refreshEffort();
    await waitFeActive(S);
    const detailLevel = S.feStress?.detailLevel?.(renderer) || "unknown";
    const scenC = await measurePlaybackWindow(V, renderer, durationMs, warmupMs);

    // Scenario D: synthetic 20-part / 100k+ vertex FE set
    onProgress("Scenario D/D: Synthetic 20-part FE (10 s)...");
    const synSetup = createSyntheticFeSetup(V);
    let scenD;
    try {
      synSetup.activate();
      await waitFeActive(S);
      scenD = await measurePlaybackWindow(V, renderer, durationMs, warmupMs);
      scenD.synthetic_meta = {
        n_parts: synSetup.syn.n_parts,
        total_verts: synSetup.syn.total_verts,
        label: synSetup.syn.items[0]?.summary.label,
      };
    } finally {
      synSetup.cleanup();
      await wait(60);
    }

    // Draw-call split on still sample
    document.querySelector('#va-colour [data-colour="effort"]')?.click();
    await wait(60);
    const drawCallSplit = measureDrawCallSplit(V, renderer);

    // Scenario E: scaleTest15 (real FE shaders, 12 single + 3 multi-load)
    let feScale15 = null;
    if (includeE) {
      onProgress("Scenario E: 15 FE parts x 3 cases...");
      const eOpts = isSoftwareRenderer(renderer)
        ? { width: 64, height: 64, samples: 0, seg: 49 }
        : V.small
          ? { width: drawBuf.x, height: drawBuf.y, samples: 0, seg: 99 }
          : { width: 1920, height: 1080, samples: 4, seg: 199 };
      feScale15 = await runScale15Real(THREE, renderer, eOpts);
      feScale15.fps_median = feScale15.steady_300_frames?.frame_ms_median > 0
        ? +(1000 / feScale15.steady_300_frames.frame_ms_median).toFixed(1)
        : 0;
    }

    // Revisited-setting time (6 tries, alternating 300 gr / 250 gr after warm-up)
    let revisitSetting = null;
    if (includeRevisit && V.shot?.setBolt) {
      onProgress("Revisited setting (6 tries)...");
      document.querySelector('#va-colour [data-colour="fe"]')?.click();
      await waitFeActive(S);
      await V.shot.setBolt(300);
      await nextRaf();
      await V.shot.setBolt(250);
      await nextRaf();

      const origFetch = window.fetch.bind(window);
      let scaleRequests = 0;
      window.fetch = async (input, init) => {
        const url = typeof input === "string" ? input : input?.url || "";
        if (url.includes("/api/fe_fields/scale")) scaleRequests++;
        return origFetch(input, init);
      };
      const applyTries = [];
      const drawnTries = [];
      try {
        for (let k = 0; k < 6; k++) {
          const target = k % 2 === 0 ? 300 : 250;
          const t0 = performance.now();
          await V.shot.setBolt(target);
          const tApply = performance.now();
          await nextRaf();
          const tDrawn = performance.now();
          applyTries.push(+(tApply - t0).toFixed(2));
          drawnTries.push(+(tDrawn - t0).toFixed(2));
        }
      } finally {
        window.fetch = origFetch;
      }
      revisitSetting = {
        tries: 6,
        before_coordinator_ms: 800,
        scale_requests: scaleRequests,
        apply_ms: stats(applyTries),
        to_drawn_ms: stats(drawnTries),
        apply_tries_ms: applyTries,
        to_drawn_tries_ms: drawnTries,
      };
    }

    const out = {
      date: new Date().toISOString(),
      build: S.run?.build?.build || "p2_pick",
      gpu,
      software_renderer: isSoftwareRenderer(renderer),
      detail_level: detailLevel,
      small: V.small,
      viewport: [innerWidth, innerHeight],
      drawing_buffer: [drawBuf.x, drawBuf.y],
      pixel_ratio: renderer.getPixelRatio(),
      msaa: gl.getContextAttributes()?.antialias ?? false,
      shadows_enabled: renderer.shadowMap.enabled,
      user_agent: navigator.userAgent,
      scenarios: {
        colours_off: scenA,
        effort: scenB,
        fe_stress: scenC,
        fe_synthetic: scenD,
      },
      fe_scale15: feScale15,
      draw_call_split: drawCallSplit,
      revisit_setting: revisitSetting,
      console_errors: S.consoleErrors.slice(err0),
    };
    _lastResult = out;
    onProgress("Done.");
    return out;
  } finally {
    V.playback.pause();
    V.playback.setSpeed(keepSpeed);
    V.playback.setLoop(keepLoop);
    if (V.shot?.setBolt && S.shot?.boltGr !== keepBolt) {
      try { await V.shot.setBolt(keepBolt); } catch (_) { /* best effort */ }
    }
    document.querySelector(`#va-colour [data-colour="${keepColour}"]`)?.click();
    if (S.look !== keepLook) V.setLook(keepLook);
    V.setU(keepU);
    if (keepPlaying) V.playback.play();
    _running = false;
  }
}

// TOY-PERF: in Play the Measure entry times a scripted Play session (toy/perf_play.js: pull, hold, release, snap-back)
// on the page's real animation frames instead of the timeline scenarios.
async function runPlayPerf({ durationMs = 10000, warmupMs = 1000 } = {}) {
  _running = true;
  try {
    const V = window.PX2V;
    const err0 = V.S.consoleErrors.length;
    const { measurePlaySession } = await import("../../toy/perf_play.js");
    const res = await measurePlaySession(V, { durationMs, warmupMs });
    res.date = new Date().toISOString();
    res.build = new URLSearchParams(location.search).get("build") || null;
    res.software_renderer = isSoftwareRenderer(V.S.looks.renderer);
    res.detail_level = V.S.feStress?.detailLevel ? V.S.feStress.detailLevel(V.S.looks.renderer) : null;
    res.user_agent = navigator.userAgent;
    res.console_errors = V.S.consoleErrors.slice(err0);
    _lastResult = res;
    return res;
  } finally {
    _running = false;
  }
}

function renderPlayTable(el, res) {
  const f = res.frame_interval, st = res.stages_median_ms_moving;
  el.querySelector("#va-perf-meta").innerHTML =
    `<div><b>GPU:</b> <span class="mono">${esc(res.gpu)}</span></div>` +
    `<div><b>Play session:</b> <span class="mono">${esc(res.script)}</span> · <b>Buffer:</b> <span class="mono">${res.drawing_buffer.join("×")}</span> (DPR ${res.pixel_ratio}, MSAA ${res.msaa ? "on" : "off"})</div>`;
  const row = (k, v) => `<tr><td>${esc(k)}</td><td class="mono">${v ?? "–"}</td></tr>`;
  el.querySelector("#va-perf-table").innerHTML =
    `<table class="va-perf-tbl"><thead><tr><th>Play, ${res.frames} frames</th><th>ms</th></tr></thead><tbody>` +
    row("frame interval, median", f.median_ms) + row("frame interval, 95th percentile", f.p95_ms) +
    row("share of frames over 20 ms", `${(100 * res.over_20ms_share).toFixed(1)} %`) +
    Object.entries(st).map(([k, v]) => row(`${k} (median, moving frames)`, v)).join("") +
    row("draw calls", res.draw_calls_median) + `</tbody></table>`;
  el.querySelector("#va-perf-json").value = JSON.stringify(res, null, 2);
  el.querySelector("#va-perf-copy").disabled = false;
  el.querySelector("#va-perf-raw").hidden = false;
}

function ensureModal() {
  let el = document.getElementById("va-perf-modal");
  if (el) return el;
  el = document.createElement("section");
  el.id = "va-perf-modal";
  el.className = "win va-p va-perf-modal";
  el.hidden = true;
  el.innerHTML = `
    <header class="wt">
      <span>Performance measure (?perf=1)</span>
      <button type="button" class="va-perf-close" aria-label="Close">Close</button>
    </header>
    <div class="va-perf-body">
      <div class="va-perf-meta" id="va-perf-meta"></div>
      <div class="va-perf-status" id="va-perf-status">Ready.</div>
      <div class="va-perf-table-wrap" id="va-perf-table"></div>
      <div class="va-perf-actions">
        <button type="button" id="va-perf-copy" disabled>Copy JSON</button>
        <button type="button" id="va-perf-rerun">Re-run</button>
      </div>
      <details class="va-perf-raw" id="va-perf-raw" hidden>
        <summary>Raw JSON</summary>
        <textarea id="va-perf-json" readonly rows="8"></textarea>
      </details>
    </div>`;
  document.body.appendChild(el);
  el.querySelector(".va-perf-close").addEventListener("click", () => { el.hidden = true; });
  el.querySelector("#va-perf-rerun").addEventListener("click", () => { openPerfMeasureModal(); });
  el.querySelector("#va-perf-copy").addEventListener("click", async () => {
    const btn = el.querySelector("#va-perf-copy");
    const text = el.querySelector("#va-perf-json").value;
    if (!text) return;
    let ok = false;
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(text);
        ok = true;
      }
    } catch (_) {
      ok = false;
    }
    if (!ok) {
      const ta = el.querySelector("#va-perf-json");
      const det = el.querySelector("#va-perf-raw");
      det.hidden = false;
      det.open = true;
      ta.focus();
      ta.select();
      try { ok = document.execCommand("copy"); } catch (_) { ok = false; }
    }
    btn.textContent = ok ? "Copied!" : "Select & copy below";
    setTimeout(() => { btn.textContent = "Copy JSON"; }, 2200);
  });
  return el;
}

function renderResultTable(el, res) {
  const metaEl = el.querySelector("#va-perf-meta");
  const tblEl = el.querySelector("#va-perf-table");
  const jsonEl = el.querySelector("#va-perf-json");
  const copyBtn = el.querySelector("#va-perf-copy");
  const rawDet = el.querySelector("#va-perf-raw");

  metaEl.innerHTML =
    `<div><b>GPU:</b> <span class="mono">${esc(res.gpu)}</span></div>` +
    `<div><b>Detail:</b> <span class="mono">${esc(res.detail_level)}</span> · ` +
    `<b>Buffer:</b> <span class="mono">${res.drawing_buffer.join("×")}</span> (DPR ${res.pixel_ratio}, MSAA ${res.msaa ? "on" : "off"}, shadows ${res.shadows_enabled ? "on" : "off"})</div>`;

  const rows = [
    ["A: Colours off", res.scenarios.colours_off],
    ["B: Effort colours", res.scenarios.effort],
    ["C: FE stress (live)", res.scenarios.fe_stress],
    [`D: FE synthetic (${res.scenarios.fe_synthetic.synthetic_meta?.n_parts || 20} parts)`, res.scenarios.fe_synthetic],
  ];
  let trs = rows.map(([name, sc]) =>
    `<tr><td>${esc(name)}</td><td class="mono">${sc.median_ms}</td><td class="mono">${sc.p95_ms}</td><td class="mono">${sc.fps_median}</td><td class="mono">${sc.draw_calls}</td><td class="mono">${sc.triangles.toLocaleString()}</td></tr>`
  ).join("");

  if (res.fe_scale15?.steady_300_frames) {
    const e = res.fe_scale15.steady_300_frames;
    trs += `<tr><td>E: 15 FE parts (3 cases)</td><td class="mono">${e.frame_ms_median}</td><td class="mono">${e.frame_ms_p95}</td><td class="mono">${res.fe_scale15.fps_median}</td><td class="mono">${e.draw_calls}</td><td class="mono">${e.triangles.toLocaleString()}</td></tr>`;
  }

  let extra = "";
  if (res.revisit_setting) {
    const r = res.revisit_setting;
    extra += `<div><b>Revisited setting (6 tries):</b> median <span class="mono">${r.to_drawn_ms.median_ms} ms</span> to draw (apply ${r.apply_ms.median_ms} ms; before ~${r.before_coordinator_ms} ms) · scale requests: <span class="mono">${r.scale_requests}</span></div>`;
  }
  const ov = res.scenarios.fe_stress;
  extra += `<div><b>Overlays stage (FE live):</b> <span class="mono">${ov.stages_avg_ms["setU.overlays"]} ms/frame</span> (${ov.overlay_share_of_frame_pct}% of frame, ${ov.overlay_share_of_script_pct}% of script)</div>`;
  extra += `<div><b>Draw-call split:</b> <span class="mono">${res.draw_call_split.meshes_calls}</span> meshes + <span class="mono">${res.draw_call_split.outlines_calls}</span> outlines + <span class="mono">${res.draw_call_split.shadow_pass_calls_if_enabled}</span> shadow pass</div>`;

  tblEl.innerHTML =
    `<table class="va-perf-tbl"><thead><tr><th>Scenario</th><th>Median ms</th><th>p95 ms</th><th>FPS</th><th>Calls</th><th>Tris</th></tr></thead><tbody>${trs}</tbody></table>` +
    `<div class="va-perf-notes">${extra}</div>`;

  jsonEl.value = JSON.stringify(res, null, 2);
  copyBtn.disabled = false;
  rawDet.hidden = false;
}

export async function openPerfMeasureModal(opts = {}) {
  const el = ensureModal();
  el.hidden = false;
  const statusEl = el.querySelector("#va-perf-status");
  const copyBtn = el.querySelector("#va-perf-copy");
  const rerunBtn = el.querySelector("#va-perf-rerun");
  copyBtn.disabled = true;
  rerunBtn.disabled = true;
  statusEl.textContent = "Starting measurement...";
  try {
    const res = await runRealPerf({
      ...opts,
      onProgress: (msg) => { statusEl.textContent = msg; },
    });
    statusEl.textContent = `Measured (${res.console_errors.length} console errors).`;
    if (res.kind === "play_session") renderPlayTable(el, res);
    else renderResultTable(el, res);
    return res;
  } catch (err) {
    statusEl.textContent = `Error: ${err && err.message ? err.message : err}`;
    throw err;
  } finally {
    rerunBtn.disabled = false;
  }
}
