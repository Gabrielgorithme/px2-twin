"""TOY-FE (Play mode, Gabriel 12-14): the FE stress colours follow the loads Play holds (toy/fe_live.js), drawn by the
same FEStressView.paint. Model against model, every reference computed here (no number pinned):

1. the port of the server's load-to-uniform maths (fe_fields.py evaluate_field_scale and compute_fe_scales' moving and
   superposition branches, plate_loads.py's lever-pivot load) fed each timeline sample and its loads reproduces the
   server's scales entry (the answer's fe_scales block) for EVERY FE field at EVERY sample of p2_sized and its dry fire:
   scale, weights, pins (station and force), status, reason, no-data flag and loads (1e-6 on numbers). The multi-load
   fields' live peak is fed from the server's value here (it is not part of the load-to-uniform maths; part 3 measures
   the page's own estimate);
2. the field group (latched / shot / dry fire, the limb state, the rear-stop state) is chosen from the contact state
   (loads.js stateOfSample + fe_live.js feSample): FEStressView's phase rules on that one-sample payload pick the same
   field, the same limb scale and the same LIMB-ROOT state as on the timeline sample, for every FE part at every sample;
3. the page's live peak u of the superposed and moving fields (256 probes) against the server's exact peak at every
   timeline sample with a live load: the bound is measured and reported (docs/handoffs/TOY-FE.md);
4. in Play (p2_sized, ?fe=1): the colours follow the lever, the latch, the trigger and the replayed shot through the
   live scales (the material uniforms equal the live entries), the lever-chain parts carry the quiet approximate
   marker, and a scripted Play session adds no FE shader program, compiles nothing and uploads no texture after its
   warm-up; the default view (no ?play) requests no fe_live.js and shows no such marker;
5. Weak point in Play (Gabriel 12-22, "the riser colors don't animate during ringing"): during the ring-down of a shot
   and of a dry fire the risers' drawn peak, as a share of the part's cycle maximum, moves with clamp_N and the limb
   strain as the timeline's does at the same instants (WEAK_RING_JS).
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
from pathlib import Path

import pytest

V3D = Path(__file__).resolve().parent
REPO = V3D.parents[2]
TOY = V3D / "toy"
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(V3D / "checks"))
from browser_flags import gpu_flags  # noqa: E402
from browser_life import Headless  # noqa: E402
from headless_dump import wait_build  # noqa: E402
from render_checks import BROWSERS, QUIET_FLAGS  # noqa: E402
from test_limb_root_twin import static_page  # noqa: E402, F401  (the viewer's files and an empty page, no app server)

BROWSER = os.environ.get("PX2_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
GPU = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-proxy-server"]
if os.environ.get("PX2_BROWSER_NO_SANDBOX") == "1":
    GPU.append("--no-sandbox")
BUILD = "p2_sized"
PAGE = f"/web/3d/ws_v/a/index.html?build={BUILD}&nodense=1&shadows=0&fe=1"
READY = "document.body && document.body.dataset.vaReady === '1' && window.PX2V && PX2V.ready"
PLAY_READY = READY + " && PX2V.toy && PX2V.toy.on"
TOL = 1e-6
LEVER_CHAIN_PARTS = {"PlateArm", "PlateArm__M", "PlateMidarmV2", "PlateMidarmV2_M", "PlateSliderV3", "PlateSliderV3_M", "ArmSpacer"}


# ---------------------------------------------------------------------------------------------- static
def _code(path: Path) -> str:
    code = "\n".join(re.sub(r"//.*", "", ln) for ln in path.read_text(encoding="utf-8").splitlines())
    return re.sub(r"`[^`]*`|\"[^\"\n]*\"", '""', code)


def test_fe_live_file_is_pure():
    code = _code(TOY / "fe_live.js")
    assert not re.findall(r"^\s*import\b|\bimport\(", code, re.M)
    for word in ("document", "window", "THREE", "requestAnimationFrame", "performance", "Date", "Math.random", "fetch"):
        assert not re.search(rf"\b{re.escape(word)}\b", code), f"fe_live.js uses {word}"


def test_default_page_requests_no_fe_live_file():
    """Only Play's mode.js imports fe_live.js; the default page's files do not."""
    for f in (V3D / "viewer.js", V3D / "ws_v" / "a" / "index.html", V3D / "fe_stress.js", V3D / "fe_accuracy.js"):
        code = "\n".join(re.sub(r"//.*", "", ln) for ln in f.read_text(encoding="utf-8").splitlines())
        assert not re.search(r"(from\s+|import\(\s*|src=)[\"'][^\"']*fe_live\.js", code), f
    assert re.search(r"from \"\./fe_live\.js\"", (TOY / "mode.js").read_text(encoding="utf-8"))


def test_lever_chain_list_is_the_catalogues():
    """The marked parts are the lever-chain fields solved at one pose (linear on midarm / hand / hook)."""
    from px2_twin.twin.fe_fields import discover_fe_fields

    src = (TOY / "fe_live.js").read_text(encoding="utf-8")
    js = set(json.loads(src.split("export const LEVER_CHAIN = ", 1)[1].split(";", 1)[0]))
    assert js == LEVER_CHAIN_PARTS
    cat = discover_fe_fields(build=BUILD)
    dirs = {f["part_dir"]: f for f in cat["fields"]}
    for d in LEVER_CHAIN_PARTS:
        f = dirs[d]
        assert (f["scaling"] or {}).get("mode") == "linear" and f["scaling"]["channel"] in ("midarm_N", "hand_N", "hook_N"), d


def test_beam_fields_carry_their_kind():
    """The port's isBeamField (fe_fields._approx_follow keeps the limbs' beam fields at their rule) reads the catalogue's
    fe_case "beam:" prefix: it marks exactly the fields whose meta has field_kind "beam"."""
    from px2_twin.twin.fe_fields import FE_FIELDS_DIR, discover_fe_fields

    src = (TOY / "fe_live.js").read_text(encoding="utf-8")
    assert 'String(sum.fe_case || "").startsWith("beam:")' in src and "isBeamField(sum)" in src
    cat = discover_fe_fields(build=BUILD)
    n_beam = 0
    for f in cat["fields"]:
        meta = json.loads((FE_FIELDS_DIR / f["urls"]["meta"].split("?", 1)[0].split("/api/fe_fields/", 1)[1])
                          .read_text(encoding="utf-8"))
        is_beam = str(f.get("fe_case") or "").startswith("beam:")
        assert is_beam == (meta.get("field_kind") == "beam"), f["id"]
        n_beam += is_beam
        assert not is_beam or "Limb" in f["part"], f["id"]
    assert n_beam > 0


# ---------------------------------------------------------------------------------------------- page scripts
TIMELINE_JS = r"""(async (req) => {
  const C = await import('/web/3d/cycle.js');
  const L = await import('/web/3d/toy/loads.js');
  const F = await import('/web/3d/toy/fe_live.js');
  const FS = await import('/web/3d/fe_stress.js');
  const LL = await import('/web/3d/limb_load.js');
  const MV = await import('/web/3d/fe_moving.js');
  const p = await C.loadTwinTimeline(req);
  const cat = await (await fetch('/api/fe_fields?build=' + encodeURIComponent(req.build))).json();
  const sc = FS.expandScales(p.fe_scales);
  const dry = p.shot?.mode === 'dry_fire';
  const W = L.latchWindow(p.samples.filter((s) => s.phase === 'stow').at(-1));
  const rel = (a, b) => (a === b ? 0 : (typeof a !== 'number' || typeof b !== 'number') ? Infinity : Math.abs(a - b) / Math.max(1, Math.abs(b)));
  const KEYS = ['scale', 'live_load_N', 'ref_load_N', 'u_peak_live'];
  const SKEYS = ['status', 'reason'];
  const bad = [];
  let worst = 0, nCmp = 0;
  const modes = {};
  // 1. the port against the server's entry, every field, every sample
  for (let i = 0; i < p.samples.length; i++) {
    const s = p.samples[i];
    const loads = F.feSampleLoads(s, L.sampleLoads);
    for (const f of cat.fields) {
      const ref = sc.fields[f.id]?.samples?.[i];
      if (!ref) { bad.push([i, f.id, 'no server entry']); continue; }
      const srv = () => (typeof ref.u_peak_live === 'number' ? ref.u_peak_live : null);
      const e = F.fieldEntry(f, s, loads, { dry, peakSup: srv, peakMv: srv });
      nCmp++;
      const m = f.scaling?.mode || 'none';
      modes[m] = (modes[m] || 0) + 1;
      for (const k of KEYS) { const r = rel(e[k] ?? null, ref[k] ?? null); if (r > worst) worst = r; if (r > 1e-6) bad.push([i, f.id, k, e[k] ?? null, ref[k] ?? null]); }
      for (const k of SKEYS) if ((e[k] ?? null) !== (ref[k] ?? null)) bad.push([i, f.id, k, e[k] ?? null, ref[k] ?? null]);
      if (!!e.no_data !== !!ref.no_data) bad.push([i, f.id, 'no_data', !!e.no_data, !!ref.no_data]);
      for (const k of ['weights', 'pins']) {
        const a = JSON.stringify(e[k] ?? null), b = JSON.stringify(ref[k] ?? null);
        if (a === b) continue;
        const fa = (e[k] ?? []).flat(), fb = (ref[k] ?? []).flat();
        if (fa.length !== fb.length || fa.some((x, j) => rel(x, fb[j]) > 1e-6)) bad.push([i, f.id, k, e[k] ?? null, ref[k] ?? null]);
        else fa.forEach((x, j) => { const r = rel(x, fb[j]); if (r > worst) worst = r; });
      }
    }
  }
  // 2. the field group from the contact state: FEStressView's rules on the one-sample payload pick what they pick on the
  // timeline sample
  const V1 = new FS.FEStressView(); V1.setCatalog(cat); V1.scales = sc;
  const V2 = new FS.FEStressView(); V2.setCatalog(cat);
  const nodes = Object.keys(V1.byPart);
  const pickBad = [], groups = {};
  let nPick = 0;
  for (let i = 0; i < p.samples.length; i++) {
    const s = p.samples[i];
    const st = L.stateOfSample(s, W);
    const rear = F.rearStopOfSample(s);
    const lp = F.feSample(st, { limbStrain: LL.limbStrainAt(p, i), rearStop: rear, dry, holder: s.string_holder ?? null });
    const loads = F.feSampleLoads(s, L.sampleLoads);
    const peak = (sum) => { const r = sc.fields[sum.id]?.samples?.[i]; return r && typeof r.u_peak_live === 'number' ? r.u_peak_live : null; };
    V2.setLive({ payload: lp, scales: F.liveScales(cat, s, loads, { dry, peakSup: peak, peakMv: peak }) });
    const g = [s.phase, st.holder, st.shot, dry, rear, V1.targetGroup(p, i), V2.targetGroup(lp, 0), LL.atRearStop(p, i), LL.atRearStop(lp, 0)].join('|');
    groups[g] = (groups[g] || 0) + 1;
    if (V1.targetGroup(p, i) !== V2.targetGroup(lp, 0)) pickBad.push([i, 'group', V1.targetGroup(p, i), V2.targetGroup(lp, 0)]);
    if (LL.atRearStop(p, i) !== LL.atRearStop(lp, 0)) pickBad.push([i, 'rear_stop', LL.atRearStop(p, i), LL.atRearStop(lp, 0)]);
    for (const n of nodes) {
      nPick++;
      const a = V1.pickSummary(n, p, i)?.id ?? null, b = V2.pickSummary(n, lp, 0)?.id ?? null;
      if (a !== b) pickBad.push([i, n, 'field', a, b]);
      const la = LL.limbFieldAt(V1.byPart[n], p, i), lb = LL.limbFieldAt(V2.byPart[n], lp, 0);
      if ((la?.field?.id ?? null) !== (lb?.field?.id ?? null) || rel(la?.scale ?? null, lb?.scale ?? null) > 1e-12) pickBad.push([i, n, 'limb', la?.field?.id, lb?.field?.id, la?.scale, lb?.scale]);
      for (const base of ['full', 'full_E40', 'brace', 'shot']) {
        const ra = LL.limbRootStateAt(p, i, base), rb = LL.limbRootStateAt(lp, 0, base);
        if ((ra?.name ?? null) !== (rb?.name ?? null) || rel(ra?.scale ?? null, rb?.scale ?? null) > 1e-12) pickBad.push([i, n, 'root', base, ra?.name, rb?.name]);
      }
    }
  }
  return { n: p.samples.length, nFields: cat.fields.length, nCmp, modes, worst, nBad: bad.length, bad: bad.slice(0, 40),
           nPick, nPickBad: pickBad.length, pickBad: pickBad.slice(0, 40), groups, dry, build: req.build };
})(%REQ%)"""

# 3. the page's own live peak (probes) of the superposed and moving fields against the server's, every timeline sample
# with a live load (the fields loaded at the page's detail level, as Play shows them)
PEAK_JS = r"""(async (req) => {
  const C = await import('/web/3d/cycle.js');
  const F = await import('/web/3d/toy/fe_live.js');
  const FS = await import('/web/3d/fe_stress.js');
  const MV = await import('/web/3d/fe_moving.js');
  const fe = PX2V.S.feStress;
  const p = await C.loadTwinTimeline(req);
  const sc = FS.expandScales(p.fe_scales);
  const multi = fe.catalog.fields.filter((f) => !f.stale && (f.scaling?.mode === 'superposition' || f.scaling?.mode === 'moving'));
  const out = {};
  for (const f of multi) {
    let fd = null;
    for (let k = 0; k < 600 && !(fd && (f.scaling.mode === 'moving' ? fd.moving : fd.basis)); k++) {
      fe.ensureFieldData(f, { priority: true });
      await new Promise((r) => setTimeout(r, 100));
      fd = fe.shownData(f);
    }
    if (!fd) { out[f.id] = { missing: true }; continue; }
    let worstAbs = 0, worstRel = 0, n = 0, above = 0, at = null;
    const t0 = performance.now();
    for (let i = 0; i < p.samples.length; i++) {
      const e = sc.fields[f.id]?.samples?.[i];
      if (!e || typeof e.u_peak_live !== 'number' || !(e.status === 'scaled' || e.status === 'past_yield')) continue;
      const u = f.scaling.mode === 'moving' ? (e.pins?.length ? F.mvPeak(fd.moving, fd.flags, f.scaling, e.pins, MV.mvLines, MV.mvU) : null)
        : F.supPeak(fd.basis, fd.flags, e.weights);
      if (u === null) continue;
      n++;
      const d = u - e.u_peak_live;
      if (d > 1e-4) above++; // the server rounds its peak to 4 decimals
      if (Math.abs(d) > worstAbs) { worstAbs = Math.abs(d); at = [i, u, e.u_peak_live]; }
      const r = e.u_peak_live > 0.02 ? Math.abs(d) / e.u_peak_live : 0;
      if (r > worstRel) worstRel = r;
    }
    // diagnostic only: the peak over EVERY vertex the page holds at the worst sample (candidates' gap vs the mesh's own)
    let allLite = null;
    if (f.scaling.mode === 'moving' && at) {
      const mv = fd.moving, meta = mv.meta, pins = sc.fields[f.id].samples[at[0]].pins;
      const cB = mv.tex.coarse.tex.image.data.buffer, fB = mv.tex.fine.tex.image.data.buffer, row = mv.attrRow.array;
      allLite = 0;
      for (let a = 0; a < meta.n_vertices; a += 2048) {
        const vs = [];
        for (let v = a; v < Math.min(meta.n_vertices, a + 2048); v++) if (!fd.flags || fd.flags[v] !== 1) vs.push(v);
        const uu = MV.mvU(meta, MV.mvLines(meta, cB, fB, row, vs), pins, mv.invAllow);
        for (const x of uu) if (x > allLite) allLite = x;
      }
    }
    out[f.id] = { mode: f.scaling.mode, level: fd.level || null, n, worstAbs, worstRel, above, at, allLite, cand: fd.moving?._cand?.n ?? null, nv: fd.u.length, ms: performance.now() - t0 };
  }
  return out;
})(%REQ%)"""

# Play: what the FE view shows against Play's live entry. For each part painted from a field: the entry it used is the
# live one, its scale uniform is the entry's scale x display factor (mode 1), its weights the entry's (mode 2), its pins
# the entry's (mode 3).
READ_JS = r"""(() => {
  const S = PX2V.S, fe = S.feStress, live = fe.live, t = PX2V.toy;
  const out = { live: !!live, parts: {}, marks: [], fe: t.fe() };
  if (!live) return out;
  for (const [node, st] of Object.entries(fe.state)) {
    if (st.kind !== 'fe' && !st.noData) continue;
    const e = live.scales.fields[st.summary.id]?.samples?.[0];
    const m = PX2V.S.parts.find((q) => q.node === node)?.mesh?.material;
    const U = m?.userData?.fe;
    out.parts[node] = { kind: st.kind, id: st.summary.id, part_dir: st.summary.part_dir, mode: st.feMode ?? null,
      entry: e ? { scale: e.scale, status: e.status, weights: e.weights ?? null, pins: e.pins ?? null, u: e.u_peak_live, no_data: !!e.no_data } : null,
      info: st.scaleInfo ? { scale: st.scaleInfo.scale, status: st.scaleInfo.status } : null,
      uScale: U ? U.uFeScale.value : null, uW: U && U.uFeW ? Array.from(U.uFeW.value).slice(0, (e?.weights || []).length) : null,
      disp: st.displayFactor ?? 1, uLive: st.uLive ?? null, acc: !!st.liveAccuracy };
  }
  document.querySelectorAll('#tree li').forEach((li) => { if (li.querySelector('.pname > .acc-mark')) out.marks.push(li.dataset.node); });
  return out;
})()"""

COUNT_JS = r"""(async () => {
  const V = PX2V, S = V.S, toy = V.toy, R = S.looks.renderer, gl = R.getContext();
  const { perf } = await import('/web/3d/perf.js');
  const { scriptFrame, PERIOD_S } = await import('/web/3d/toy/perf_play.js');
  perf.on = true;
  toy.pause(true);
  toy.reset('rest');
  const DT = 1 / 20;
  const feProgs = () => R.info.programs.filter((q) => /px2-fe/.test(q.cacheKey || '')).length;
  let t = 0;
  for (; t < PERIOD_S - 1e-9; t += DT) { scriptFrame(toy, t, DT); V.toy.renderNow(); }
  // second period, counted
  toy.reset('rest');
  V.toy.renderNow();
  const prog0 = R.info.programs.length, fe0 = feProgs(), tex0 = R.info.memory.textures;
  perf.spyGl(gl);
  perf.reset();
  const scales = new Set();
  let paints = 0, n = 0;
  for (t = 0; t < PERIOD_S - 1e-9; t += DT) {
    scriptFrame(toy, t, DT);
    V.toy.renderNow();
    n++;
    const st = S.feStress.state['PlateArm#1'];
    if (st?.kind === 'fe') scales.add(st.scale);
    paints += S.feStress.live ? 1 : 0;
  }
  const c = perf.report().counts;
  perf.unspyGl();
  toy.pause(false);
  return { n, paints, compiles: c['gl:compileShader'] || 0, tex: (c['gl:texImage2D'] || 0) + (c['gl:texSubImage2D'] || 0) + (c['gl:texStorage2D'] || 0),
           programs: R.info.programs.length - prog0, fePrograms: feProgs(), fePrograms0: fe0, textures: R.info.memory.textures - tex0,
           plateArmScales: scales.size, feMs: (perf.report().stages || {})['toy.fe'] || null };
})()"""

# 5. Weak point during the ring-down: what Play draws on the risers (the peak's place on the colour scale, from the
# material's own uniforms) beside the timeline's, at the timeline's own samples after the bolt has left / the string's
# first stop. gr null: the dry fire.
WEAK_RING_JS = r"""(async (build, gr, ea) => {
  const C = await import('/web/3d/cycle.js'), FS = await import('/web/3d/fe_stress.js');
  const t = PX2V.toy, fe = PX2V.S.feStress, N = ['RiserLeft#1', 'RiserRight#1'];
  const p = await C.loadTwinTimeline({ build, bolt_gr: gr, dry_fire: gr === null, ea_kN: ea, ringdown: C.TWIN_RINGDOWN });
  const T = new FS.FEStressView(); T.setCatalog(fe.catalog); T.scales = FS.expandScales(p.fe_scales);
  t.reset('cocked'); t.frame(0);
  if (gr !== null) { t.selectBolt(gr); t.loadBolt(); }
  const w = t.shotWait(gr === null ? 'dry@' + ea : t.shot().loaded.key); if (w) await w;
  t.frame(1 / 60); t.grab('trigger');
  for (let k = 1; k <= 40 && !t.fired(); k++) t.frame(1 / 60, null, 4.2 * k / 40);
  t.release('trigger');
  const t0 = p.shot.ringdown.audited_end_ms / 1e3;
  const ring = p.samples.map((s, i) => [i, s.scalars?.time_s?.value]).filter((q) => typeof q[1] === 'number' && q[1] >= t0);
  const pick = Array.from({ length: 24 }, (_, k) => ring[Math.round((ring.length - 1) * k / 23)]);
  t.shotAt(pick[0][1]);
  for (let k = 0; k < 600 && N.some((n) => fe.state[n]?.kind !== 'fe'); k++) { await new Promise((r) => setTimeout(r, 100)); t.shotAt(pick[0][1] + k * 1e-9); }
  t.shotAt(pick[0][1]);
  PX2V.setFeColourMode('weak'); // as the More menu does, Play standing still: the first picture is right too
  const still = fe.state[N[0]].weak?.max_u ?? null;
  const rows = [];
  for (const [i, ts] of pick) {
    t.shotAt(ts);
    const { r, b } = t.shotCtl.last;
    const row = { t_ms: ts * 1e3, clamp_N: r.clamp_N, strain: b.limb_strain_pct, parts: {} };
    for (const n of N) {
      const st = fe.state[n], U = PX2V.S.parts.find((q) => q.node === n)?.mesh?.material?.userData?.fe;
      const sum = T.pickSummary(n, p, i), e = T.scaleFor(sum, i), u = T.liveU(n, sum, p, i), max = T.weakMax(n, p).u;
      const basis = fe.shownData(st.summary)?.basis;
      const k = st.feMode === 2 ? U.uFeInvAllow.value / basis.invAllow : U.uFeScale.value / (st.scale * st.displayFactor);
      row.parts[n] = { kind: st.kind, id: st.summary.id, weights: st.weights, scale: st.scale, drawn: st.uLive * k, max_u: st.weak?.max_u ?? null,
        tl: { id: sum.id, weights: e.weights ?? null, scale: e.scale, drawn: u / max, max_u: max } };
    }
    rows.push(row);
  }
  const panel = fe.panelHtml(N[0]);
  PX2V.setFeColourMode('margin');
  t.reset('rest'); t.frame(0);
  return { rows, panel, still };
})(%BUILD%, %GR%, %EA%)"""

# Play replays the shot sim's run, the timeline holds it at its samples: its samples pass beside the run's highest load
# (measured 12-22: riser maximum u 0.2427 on the timeline, 0.2469 in the run, 1.7 %)
WEAK_TOL = 0.03


def _rel(a, b) -> float:
    if a is None or b is None:
        return 0.0 if a is None and b is None else math.inf
    return abs(a - b) / max(1.0, abs(b))


# PLAY-EDGES (TOY-FE-SHOT's auditor, 12-22): READ_JS leaves out a part still loading, so a part that stays grey through the
# shot was not seen. After settle() the four parts the shot loads through several cases are there, each drawn from one solve of
# the whole event: mode 1. The rear holders since 12-27, their joint can slip (HOLDER-PINHOLE, CAD-RESYNC-MOUNT); the risers
# since 12-29, before from two solves added up, mode 2: four pushes act on them that don't grow together (CAD-RESYNC-BOW)
SHOT_PARTS = {"RiserLeft#1": 1, "RiserRight#1": 1, "RearLimbHolder#1": 1, "RearLimbHolder#2": 1}


def two_load_parts() -> list[str]:
    """The parts the manifest has a live two-load (superposition) field of: none since the risers' of 12-29 (CAD-RESYNC-BOW)."""
    from tools.fe import twin

    return sorted(e["part"] for e in twin.manifest_entries() if (e.get("scaling") or {}).get("mode") == "superposition")


def _shot_parts_missing(parts: dict) -> dict:
    return {n: parts[n]["mode"] if n in parts else "not painted" for n, mode in SHOT_PARTS.items() if n not in parts or parts[n]["mode"] != mode}


def _play_check(name: str, rd: dict) -> list[str]:
    errs = []
    if not rd["live"]:
        return [f"{name}: the FE view has no live entry"]
    for node, p in rd["parts"].items():
        e, info = p["entry"], p["info"]
        if e is None:
            errs.append(f"{name}: {node} painted without a live entry")
            continue
        if p["kind"] != "fe":
            if not e["no_data"]:
                errs.append(f"{name}: {node} refused but its entry has data {e}")
            continue
        if info["status"] != e["status"] and info["status"] not in ("follows_limb_strain",):
            errs.append(f"{name}: {node} status {info['status']} != live {e['status']}")
        if p["mode"] == 1 and info["status"] != "follows_limb_strain" and isinstance(e["scale"], (int, float)):
            if _rel(p["uScale"], e["scale"] * p["disp"]) > 1e-6:
                errs.append(f"{name}: {node} uFeScale {p['uScale']} != {e['scale']} x {p['disp']}")
        if p["mode"] == 2 and any(_rel(a, b) > 1e-6 for a, b in zip(p["uW"] or [], e["weights"] or [])):
            errs.append(f"{name}: {node} weights {p['uW']} != {e['weights']}")
        if p["mode"] == 3 and not e["pins"]:
            errs.append(f"{name}: {node} mode 3 without pins")
        if p["mode"] in (2, 3) and _rel(p["uLive"], e["u"]) > 1e-9:
            errs.append(f"{name}: {node} panel u {p['uLive']} != live entry u {e['u']}")
        if (p["part_dir"] in LEVER_CHAIN_PARTS) != p["acc"]:
            errs.append(f"{name}: {node} lever-chain marker {p['acc']}")
    return errs


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_toy_fe(twin_server):
    import urllib.request

    base = twin_server
    info = json.loads(urllib.request.urlopen(f"{base}/api/twin/run_info?build={BUILD}", timeout=600).read())
    ea = float(info["ea_kN"]["default"])
    for part in ("cocking", "lever", "latch", "bolt_rail", "trigger", "trigger_loads"):
        urllib.request.urlopen(f"{base}/api/twin/toy_pack?build={BUILD}&part={part}", timeout=3600).read()
    # the 250 gr shot pack is asked only just before the shot step: its first request starts the server's background
    # bolt grid (toy_shot_pack.start_grid, 51 bakes in a server thread), which on a cold cache (a merge tree) slowed
    # the page's own loading past READY's 600 s (12-19, handoff Decision 14)
    report: dict = {}
    hb = Headless(BROWSER, 1600, 1000, GPU, QUIET_FLAGS, tag="px2toyfe_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        # ---------------------------------------------------- default view: Play is off, no marker, no shot pack
        # (the page's idle warm-up, Gabriel 12-20 ~21:00, may have imported Play's code by now: on a busy PC it had, 12-23;
        # same rule as test_toy_shell.py)
        c.goto(f"{base}{PAGE}")
        c.wait(READY, 600)
        c.wait("PX2V.S.feStress && PX2V.S.feStress.hasFields() && PX2V.S.feStressOn", 300)
        report["default"] = c.js("""(() => ({
          toy: performance.getEntriesByType('resource').map((r) => r.name).filter((n) => /toy_pack/.test(n) && /part=shot/.test(n)), on: !!PX2V.toy?.on,
          live: PX2V.S.feStress.live, marks: [...document.querySelectorAll('#tree li')].filter((li) => li.querySelector('.pname > .acc-mark')).map((li) => li.dataset.node),
          accParts: Object.entries(PX2V.S.feStress.state).filter(([n, s]) => s.liveAccuracy).map(([n]) => n) }))()""")
        # ---------------------------------------------------- 1 + 2 + 3: every timeline sample
        for req in ({"build": BUILD, "ringdown": True}, {"build": BUILD, "dry_fire": True, "ringdown": True}):
            key = req["build"] + ("_dry" if req.get("dry_fire") else "")
            report[key] = c.js(TIMELINE_JS.replace("%REQ%", json.dumps(req)))
        report["peaks"] = c.js(PEAK_JS.replace("%REQ%", json.dumps({"build": BUILD, "ringdown": True})))
        # ---------------------------------------------------- 4: Play
        c.goto(f"{base}{PAGE}&play=1")
        c.wait(PLAY_READY, 900)
        c.wait("PX2V.S.feStress && PX2V.S.feStress.hasFields() && PX2V.S.feStressOn", 300)
        c.js("PX2V.toy.pause(true); PX2V.toy.queueDraw(true); document.body.classList.add('open-left', 'open-right')")
        play: dict = {}
        errs: list[str] = []

        def settle():
            # fields asked for on first show land asynchronously: frames until every painted part is loaded
            for _ in range(200):
                c.js("PX2V.toy.frame(0.05)")
                if c.js("Object.values(PX2V.S.feStress.state).every((s) => s.kind !== 'loading')"):
                    break
                c.js("new Promise((r) => setTimeout(r, 100))")

        def read(name, frames=(0.1,)):
            for dt in frames:
                c.js(f"PX2V.toy.frame({dt})")
            c.js("PX2V.toy.frame(0.1)")  # a read-out tick: legend, panel and tree marks
            rd = c.js(READ_JS)
            errs.extend(_play_check(name, rd))
            play[name] = {"state": rd["fe"]["state"] if rd["fe"] else None, "marks": rd["marks"],
                          "parts": {n: {k: p[k] for k in ("id", "mode", "entry", "acc")} for n, p in rd["parts"].items()}}
            return rd

        c.js("PX2V.toy.reset('rest')")
        settle()
        read("rest")
        c.js("PX2V.toy.reset('half_draw')")
        settle()
        read("half_draw_held", frames=(1 / 60,) * 6)
        c.js("PX2V.toy.release('lever')")
        read("lever_free_flight", frames=(1 / 60,) * 4)
        c.js("PX2V.toy.reset('cocked')")
        settle()
        read("cocked")
        c.js("PX2V.toy.grab('trigger')")
        for _ in range(30):
            c.js("PX2V.toy.frame(1/60, null, 2.0)")
        read("trigger_held_2deg")
        urllib.request.urlopen(f"{base}/api/twin/toy_pack?build={BUILD}&part=shot&bolt_gr=250&ea_kN={ea}", timeout=3600).read()
        c.js("""(async () => { const t = PX2V.toy; t.release('trigger'); t.reset('cocked'); t.frame(0); t.selectBolt(250); t.loadBolt();
                 const k = t.shot().loaded.key; const w = t.shotWait(k); if (w) await w; t.frame(1/60); t.grab('trigger');
                 for (let j = 1; j <= 40 && !t.fired(); j++) t.frame(1/60, null, 4.2 * j / 40); t.release('trigger'); return t.fired() !== null; })()""")
        read("shot_running", frames=(1 / 60,) * 8)
        settle()
        read("shot_running_2", frames=(1 / 600,) * 2)
        # ---------------------------------------------------- 5: Weak point during the ring-down
        report["weak_ring"] = {k: c.js(WEAK_RING_JS.replace("%BUILD%", json.dumps(BUILD)).replace("%GR%", json.dumps(g))
                                       .replace("%EA%", json.dumps(ea))) for k, g in (("250gr", 250), ("dry", None))}
        report["play"] = play
        report["play_errors"] = errs[:40]
        c.js("PX2V.toy.queueDraw(false)")
        report["counts"] = c.js(COUNT_JS)
        report["console"] = c.js("(window.PX2V && PX2V.consoleErrors) ? PX2V.consoleErrors.slice(0, 10) : []")
    finally:
        hb.close()
    out = REPO / "audit_out" / "toy_fe_report.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=1, default=str), encoding="utf-8", newline="\n")

    # default view untouched
    d = report["default"]
    assert d["toy"] == [] and d["on"] is False and d["live"] is None and d["marks"] == [] and d["accParts"] == [], d
    # 1. the port equals the server's entries, 2. the contact state picks the same fields
    for key in (BUILD, f"{BUILD}_dry"):
        r = report[key]
        assert r["n"] > 200 and r["nFields"] > 50 and r["nCmp"] == r["n"] * r["nFields"], key
        assert set(r["modes"]) == {"linear", "moving", "none"} | ({"superposition"} if two_load_parts() else set()), r["modes"]
        assert r["nBad"] == 0, (key, r["bad"])
        assert r["worst"] <= TOL, (key, r["worst"])
        assert r["nPickBad"] == 0, (key, r["pickBad"])
    # 3. the page's live peaks: never above the server's exact peak (beyond its 4-decimal rounding), within the bound
    # stated in the handoff
    for fid, p in report["peaks"].items():
        assert not p.get("missing") and p["n"] > 0, (fid, p)
        assert p["above"] == 0, (fid, p)
        assert p["worstRel"] <= PEAK_BOUND[p["mode"]], (fid, p)
        if p["mode"] == "moving":  # the candidate set loses nothing: at the worst sample it gives the peak over every
            assert abs(p["allLite"] - p["at"][1]) <= 1e-6, (fid, p)  # vertex the page holds (the gap is the mesh's)
    # 4. Play: the displays follow the live entries
    assert report["play_errors"] == [], report["play_errors"]
    P = report["play"]
    ha = P["half_draw_held"]["parts"]
    pa = ha["PlateArm#1"]["entry"]
    assert pa["status"] in ("scaled", "exact", "ratio_drift") and pa["scale"] > 0 and ha["PlateArm#1"]["acc"], ha.get("PlateArm#1")
    assert any(p["mode"] == 3 for p in ha.values()), "no moving-load plate drawn with live pins at half draw"
    assert "PlateArm#1" in P["half_draw_held"]["marks"]
    fl = P["lever_free_flight"]["parts"]
    assert fl["PlateArm#1"]["entry"]["no_data"], fl.get("PlateArm#1")
    co = P["cocked"]["parts"]
    assert co["Sear#1"]["entry"]["status"] in ("scaled", "exact"), co.get("Sear#1")
    th = P["trigger_held_2deg"]["parts"]
    assert _shot_parts_missing(P["shot_running_2"]["parts"]) == {}, _shot_parts_missing(P["shot_running_2"]["parts"])
    assert th["Sear#1"]["entry"]["scale"] != co["Sear#1"]["entry"]["scale"], (th["Sear#1"], co["Sear#1"])
    sr = P["shot_running_2"]["parts"]
    # one solve of the shot, following clamp_N: the page says "approximate" (two solves and "scaled" until 12-29, SHOT_PARTS)
    assert sr["RiserLeft#1"]["mode"] == 1 and sr["RiserLeft#1"]["entry"]["status"] == "approximate", sr.get("RiserLeft#1")
    assert sr["Sear#1"]["entry"]["status"] == "unloaded", sr.get("Sear#1")
    # 5. Weak point during the ring-down: the risers' drawn state is the timeline's at the same instant and swings with it
    for run, q in report["weak_ring"].items():
        for n in ("RiserLeft#1", "RiserRight#1"):
            drawn, ref = [], []
            for r in q["rows"]:
                p, tl = r["parts"][n], r["parts"][n]["tl"]
                at = (run, n, r)
                assert p["kind"] == "fe" and p["id"] == tl["id"], at
                live, want = (p["weights"], tl["weights"]) if tl["weights"] else ([p["scale"]], [tl["scale"]])
                assert max(abs(a - b) for a, b in zip(live, want, strict=True)) <= 0.01, at  # clamp_N and the limb strain
                assert abs(p["drawn"] - tl["drawn"]) <= WEAK_TOL, at
                drawn.append(p["drawn"])
                ref.append(tl["drawn"])
            assert max(ref) - min(ref) > 5 * WEAK_TOL, (run, n, ref)  # the reference itself moves
            assert abs((max(drawn) - min(drawn)) - (max(ref) - min(ref))) <= WEAK_TOL, (run, n, drawn, ref)
        assert q["still"] == q["rows"][1]["parts"]["RiserLeft#1"]["max_u"], (run, q["still"])  # switched on with Play still
        assert "after the release" in q["panel"], (run, q["panel"])  # the panel says when the maximum is
    # the counters: no FE program added, no compile, no texture upload per frame
    k = report["counts"]
    assert k["paints"] == k["n"] and k["compiles"] == 0 and k["tex"] == 0 and k["programs"] == 0 and k["textures"] == 0, k
    assert k["fePrograms"] <= 4 and k["plateArmScales"] > 3, k
    assert report["console"] == [], report["console"]


# the bound of the page's live peak against the server's exact peak, relative, as measured on the lite display meshes
# (docs/handoffs/TOY-FE.md, acceptance 3): superposed exact over the same vertices (worst 0.0014, the server's 4-decimal
# rounding at u 0.05); moving over a candidate set of the lite mesh: the candidates give the lite mesh's own peak (checked
# above), the gap is the lite mesh not holding the server's peak vertex. Worst 0.118 on the 12-12 MidPlateV2 field; 0.199
# on its 12-17 re-solve (LIMB-TWIN; sample 56, u 0.089 vs 0.111, a low-u sample: largest absolute gap 0.027, OutPlateV2).
# Restated 12-19 with that measurement (handoff Decision 12)
PEAK_BOUND = {"superposition": 0.002, "moving": 0.25}


# PLAY-PROGRAMS (12-23): the page's own FEStressView on a made-up closed box, a few seconds, no app server. ORDER "check":
# the mesh is known to be closed before its field is first drawn; "draw": the field is drawn first (the check held back).
ORDER_JS = r"""(async (order) => {
  const THREE = await import("three"), { slices } = await import("/web/3d/slices.js");
  const { FEStressView, feClosed } = await import("/web/3d/fe_stress.js");
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), run = slices.run.bind(slices), held = [];
  if (order === "draw") slices.run = (steps, rank = 0) => (rank === 2 ? new Promise((ok) => held.push(() => ok(run(steps, rank)))) : run(steps, rank));
  const renderer = new THREE.WebGLRenderer({ preserveDrawingBuffer: true }), scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 50);
  renderer.setSize(120, 120, false);
  camera.position.set(3, 4, 9);
  camera.lookAt(0, 0, 0);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x333333, 1), new THREE.DirectionalLight(0xffffff, 2));
  window.PX2V = { camera, S: { looks: { renderer, scene } } };
  // three parts: baked (mode 1), two loads (mode 2, its tensors land last) and a display mesh (flat shaded, mode 1)
  const box = new THREE.BoxGeometry(1.4, 1.4, 1.4), n = box.attributes.position.count, nT = box.index.count / 3;
  const half = (a) => Uint16Array.from(a, (x) => THREE.DataUtils.toHalfFloat(x)).buffer;
  const files = { "/fe/meta": "{}", "/fe/u": half(Array.from({ length: n }, (_, v) => v / n)), "/fe/pos": box.attributes.position.array.slice().buffer,
    "/fe/idx": Uint16Array.from(box.index.array).buffer, "/fe/b0": half(Array.from({ length: 6 * n }, (_, k) => k % 7)), "/fe/b1": half(new Array(6 * n).fill(2)) };
  let basis = null;
  const late = new Promise((r) => { basis = r; });
  window.fetch = async (url) => { if (/\/b\d$/.test(url)) await late; return new Response(files[url]); };
  const urls = { meta: "/fe/meta", u: "/fe/u" }, idx = { n_full: n, n_lite: n, n_tri_full: nT, n_tri_lite: nT, index_dtype_full: "u16", index_dtype_lite: "u16" };
  const fields = [
    { id: "a", part: "A#1", urls, scaling: { mode: "linear" } },
    { id: "b", part: "B#1", urls: { ...urls, basis: ["/fe/b0", "/fe/b1"] }, scaling: { mode: "superposition", basis: [0, 1] }, superposition_inv_allow: 0.1 },
    { id: "c", part: "C#1", urls, scaling: { mode: "linear" }, display_mesh: { key: "k", ...idx, urls: { pos: "/fe/pos", full: "/fe/idx", lite: "/fe/idx", u: "/fe/u" } } },
  ];
  const parts = fields.map((f, k) => {
    const mesh = new THREE.Mesh(box.clone(), new THREE.MeshStandardMaterial());
    mesh.position.x = 2 * (k - 1);
    scene.add(mesh);
    return { node: f.part, mesh };
  });
  const view = new FEStressView();
  view.setCatalog({ fields });
  view.scales = { fields: { b: { samples: [{ scale: 1, weights: [1, 0.5], status: "scaled", u_peak_live: 0.5 }] } } };
  const sides = new Map(), draw0 = renderer.renderBufferDirect;
  let both = 0; // draws with the back faces too
  renderer.renderBufferDirect = function (cam, sc, geom, m, ...rest) { if (m.userData.feStress) { sides.set(m, m.side); both += m.side === THREE.DoubleSide ? 1 : 0; } return draw0.call(this, cam, sc, geom, m, ...rest); };
  const paint = () => view.paint(parts, "realistic", null, 0, { samples: [{}] });
  const frame = async () => { paint(); renderer.render(scene, camera); await wait(10); };
  const keys = () => renderer.info.programs.map((p) => p.cacheKey).filter((k) => /px2-fe-/.test(k)).sort();
  const until = async (ok) => { for (let k = 0; k < 1000 && !ok(); k++) { paint(); await wait(10); } if (!ok()) throw new Error("no: " + ok); };
  const closed = () => parts.every((p) => feClosed(p.mesh.geometry));
  const landed = (nodes) => nodes.every((k) => view.state[k]?.kind === "fe");
  if (order === "check") { // nothing drawn until every mesh is known to be closed
    await until(() => landed(["A#1", "B#1", "C#1"]) && closed());
    basis();
    await until(() => view.state["B#1"].feMode === 2);
  } else {
    basis();
    await until(() => landed(["A#1", "B#1", "C#1"]) && view.state["B#1"].feMode === 2);
    for (let k = 0; k < 3; k++) await frame();
    held.forEach((f) => f());
    await until(closed);
    both = 0;
  }
  for (let k = 0; k < 4; k++) await frame();
  const out = { modes: parts.map((p) => view.state[p.node].feMode), keys: keys(), culled: parts.map((p) => sides.get(p.mesh.material) === THREE.FrontSide) };
  const gl = renderer.getContext(), px = new Uint8Array(4 * 120 * 120);
  gl.readPixels(0, 0, 120, 120, gl.RGBA, gl.UNSIGNED_BYTE, px);
  out.picture = Array.from(px);
  for (const set of ["setLegendTrue", "setEdgeAA"]) { // More menu: on, drawn, off, drawn
    view[set](true);
    for (let k = 0; k < 3; k++) await frame();
    out[set] = keys();
    view[set](false);
    for (let k = 0; k < 3; k++) await frame();
  }
  out.after = keys();
  out.both = both;
  renderer.dispose();
  return out;
})(%ORDER%)"""


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_fe_programs_do_not_depend_on_the_load_order(static_page):
    """A part's field builds one shader program per drawing mode, whether its mesh is known to be closed before the field
    is first drawn or after: a program more is a stop in Play. Same picture both ways, back faces skipped both ways."""
    hb = Headless(BROWSER, 400, 300, GPU, QUIET_FLAGS, tag="px2toyfeprog_")
    got = {}
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        for order in ("draw", "check"):
            c.goto(f"{static_page}?order={order}")
            c.wait("document.readyState === 'complete'", 30)
            got[order] = c.js(ORDER_JS.replace("%ORDER%", json.dumps(order)))
    finally:
        hb.close()
    built = {f"{order} {k}": [re.search(r"px2-fe-\d+m?", q.rsplit(",", 1)[1])[0] for q in r[k]]
             for order, r in got.items() for k in ("keys", "setLegendTrue", "setEdgeAA", "after")}
    assert {k: v for k, v in built.items() if v != ["px2-fe-1", "px2-fe-1m", "px2-fe-2"]} == {}
    for order, r in got.items():
        assert r["modes"] == [1, 2, 1] and r["culled"] == [True] * 3, (order, r["modes"], r["culled"])
        assert r["after"] == r["keys"], order
        assert r["both"] == 0, (order, r["both"])  # nor in the first picture after a build or a switch: its rim pixels differ
    assert got["draw"]["keys"] == got["check"]["keys"]
    assert len(set(got["draw"]["picture"])) > 10 and got["draw"]["picture"] == got["check"]["picture"]


# PLAY-SMALL-FAULTS (12-23): one part with a one-load field (shown while latched, no bolt) and a two-load one (shown in the
# shot). The second is loaded ahead while the first is shown: its program must be there before it is first drawn.
AHEAD_JS = r"""(async () => {
  const THREE = await import("three"), { FEStressView } = await import("/web/3d/fe_stress.js");
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const renderer = new THREE.WebGLRenderer(), scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 1, 0.1, 50);
  camera.position.set(3, 4, 9);
  camera.lookAt(0, 0, 0);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x333333, 1), new THREE.DirectionalLight(0xffffff, 2));
  window.PX2V = { camera, S: { looks: { renderer, scene } } };
  const box = new THREE.BoxGeometry(2, 2, 2), n = box.attributes.position.count;
  const half = (m) => Uint16Array.from({ length: m }, (_, k) => THREE.DataUtils.toHalfFloat((k % 7) / 7)).buffer;
  window.fetch = async (url) => new Response(url === "/fe/meta" ? "{}" : half(url === "/fe/u" ? n : 6 * n));
  const urls = { meta: "/fe/meta", u: "/fe/u" };
  const view = new FEStressView();
  view.setCatalog({ fields: [
    { id: "one", part: "A#1", case_group: "latched", urls, scaling: { mode: "linear" } },
    { id: "two", part: "A#1", case_group: "shot_peak", urls: { ...urls, basis: ["/fe/b0", "/fe/b1"] }, scaling: { mode: "superposition", basis: [0, 1] }, superposition_inv_allow: 0.1 },
  ] });
  view.scales = { fields: { two: { samples: [{ scale: 1, weights: [1, 0.5], status: "scaled", u_peak_live: 0.5 }] } } };
  const mesh = new THREE.Mesh(box, new THREE.MeshStandardMaterial()), parts = [{ node: "A#1", mesh }];
  scene.add(mesh);
  const latched = { shot: { mode: "dry_fire" }, samples: [{ phase: "latch" }] }, shot = { samples: [{ phase: "launch" }] };
  const draw = (payload) => { view.paint(parts, "realistic", null, 0, payload); renderer.render(scene, camera); };
  const progs = () => renderer.info.programs.filter((p) => /px2-fe-/.test(p.cacheKey)).map((p) => `${p.id} ${/px2-fe-\w+/.exec(p.cacheKey)[0]}`).sort();
  const ahead = () => view.data.get("two")?.basis && view.state["A#1"]?.kind === "fe";
  for (let k = 0; k < 500 && !ahead(); k++) { draw(latched); await wait(10); }
  const out = { ahead: !!ahead(), mode0: view.state["A#1"].feMode, before: progs() };
  draw(shot); // the shot's first picture
  Object.assign(out, { mode1: view.state["A#1"].feMode, after: progs() });
  renderer.dispose();
  return out;
})()"""


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_fe_program_of_a_field_loaded_ahead_is_built_before_it_is_drawn(static_page):
    hb = Headless(BROWSER, 400, 300, GPU, QUIET_FLAGS, tag="px2toyfeahead_")
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        c.goto(static_page)
        c.wait("document.readyState === 'complete'", 30)
        r = c.js(AHEAD_JS)
    finally:
        hb.close()
    assert r["ahead"] and (r["mode0"], r["mode1"]) == (1, 2), r
    assert [p.split()[1] for p in r["before"]] == ["px2-fe-1", "px2-fe-2"] and r["after"] == r["before"], r


# PLAY-SMALL-FAULTS (12-23): a shot in Play with the page's real fields. The hard case: cocked with no bolt, the risers show
# their one-load latched field and their two-load shot field (px2-fe-2) is loaded ahead without being shown; then a bolt is
# loaded and shot before a picture is drawn. Every program three.js holds has its own id, so a freed and rebuilt one counts.
SHOT_PROGRAMS_JS = r"""(async (gr) => {
  const t = PX2V.toy, fe = PX2V.S.feStress, R = PX2V.S.looks.renderer, wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const T0 = performance.now(), ms = {}, mark = (k) => { ms[k] = Math.round(performance.now() - T0); window.__shotAt = [k, ms]; };
  const progs = () => new Map(R.info.programs.filter((p) => /px2-fe-/.test(p.cacheKey || "")).map((p) => [p.id, /px2-fe-\w+/.exec(p.cacheKey)[0]]));
  const modes = () => Object.values(fe.state).filter((s) => s.kind === "fe").map((s) => s.feMode);
  const twoLoad = Object.values(fe.byId).filter((f) => f.scaling?.mode === "superposition");
  t.pause(true); t.queueDraw(true); t.reset("cocked");
  const ahead = () => twoLoad.every((f) => fe.shownData(f)?.basis) && Object.values(fe.state).every((s) => s.kind !== "loading");
  for (let k = 0; k < 1200 && !ahead(); k++) { t.frame(0.02); t.renderNow(); await wait(50); }
  mark("ahead");
  const out = { two_load: twoLoad.length, ahead: ahead(), modes_cocked: [...new Set(modes())].sort(), cocked: [...progs().values()].sort() };
  if (gr !== null) { t.selectBolt(gr); t.loadBolt(); const w = t.shotWait(t.shot().loaded.key); if (w) await w; }
  t.grab("trigger");
  for (let j = 1; j <= 60 && !t.fired(); j++) t.frame(1 / 60, null, 4.2 * j / 40);
  mark("break");
  const before = progs(), after = new Map();
  out.fired = t.fired() !== null;
  out.modes_shot = new Set();
  t.release("trigger");
  for (let k = 0; k < 90; k++) { // launch and ring-down in slow motion, then a jump to the rest
    t.frame(k < 60 ? 1 / 30 : 0.5);
    t.renderNow();
    for (const [id, key] of progs()) if (!before.has(id)) after.set(id, key);
    for (const m of modes()) out.modes_shot.add(m);
    if (k % 10 === 0) await wait(0);
  }
  out.modes_shot = [...out.modes_shot].sort();
  out.built_after_break = [...after.values()];
  out.end = [...progs().values()].sort();
  t.queueDraw(false);
  mark("end");
  out.ms = ms;
  return out;
})(%GR%)"""


@pytest.mark.skipif(BROWSER is None, reason="no Edge/Chrome for the headless test")
def test_no_fe_program_is_first_built_during_a_shot(twin_server):
    import urllib.request

    base = twin_server
    ea = float(json.loads(urllib.request.urlopen(f"{base}/api/twin/run_info?build={BUILD}", timeout=600).read())["ea_kN"]["default"])
    for gr in ("250", "dry"):
        urllib.request.urlopen(f"{base}/api/twin/toy_pack?build={BUILD}&part=shot&bolt_gr={gr}&ea_kN={ea}", timeout=3600).read()
    got = {}
    hb = Headless(BROWSER, 900, 600, gpu_flags("--no-proxy-server"), QUIET_FLAGS, tag="px2toyfeshot_")  # counts only, no picture
    try:
        c = hb.page()
        c.call("Page.enable")
        c.call("Runtime.enable")
        c.keep_visible()
        for gr in (250, None):  # a fresh page each: programs are kept for a page's life
            c.goto(f"{base}{PAGE}&play=1")
            c.wait(PLAY_READY, 900)
            c.wait("PX2V.S.feStress && PX2V.S.feStress.hasFields() && PX2V.S.feStressOn", 300)
            got[str(gr)] = c.js(SHOT_PROGRAMS_JS.replace("%GR%", json.dumps(gr)))
    finally:
        hb.close()
    print(json.dumps(got))
    # the two-load fields are the ones the manifest has live: none. The rear holders' two went on 12-27 (their joint can slip,
    # HOLDER-PINHOLE), the risers' two on 12-29 (one solve per event, CAD-RESYNC-BOW). Should one come back, its program
    # (px2-fe-2) must be built before the bolt is loaded and be drawn in the shot, as before
    two_load = two_load_parts()
    assert two_load == []
    want = ["px2-fe-1", "px2-fe-1m"] + (["px2-fe-2"] if two_load else [])
    for gr, r in got.items():
        assert r["two_load"] == len(two_load) and r["ahead"] and r["fired"], (gr, r)
        assert 2 not in r["modes_cocked"], (gr, r)  # the two-load field was not drawn before the shot
        assert r["cocked"] == want, (gr, r)  # built before the bolt is loaded
        assert r["built_after_break"] == [], (gr, r)
        assert len(r["end"]) <= 4, (gr, r)
    assert (2 in got["250"]["modes_shot"]) == bool(two_load), got["250"]  # and the shot does draw it
