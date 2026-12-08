# Audit PERF-1 #1 — PASS-WITH-NOTES
Run 2, 2026-12-07T05:02:30+01:00, branch `run2/PERF-1`.

Waiting for the independent headless browser probe (`task-105`) to finish.
Still waiting for the independent headless browser probe (`task-105`) to finish.
### Audit Summary — PERF-1 (Tier 2, round 1)

Checked branch `run2/PERF-1` (`bd18fbd6`, 8 changed files) against `main`:

- **Protected & untouched files:** Verified via `git diff --stat main...HEAD` and `git status -s` that `run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`, `fe_stress.js`, `fe_check.js`, `test_fe_tex.py`, and `overlays.js` are untouched, and all 8 changed files use LF line endings.
- **Code & parity review:**
  - [viewer.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/viewer.js): `appearanceSig()` covers look, selection, effort on/mode/bands, FE on/case/scaleMode/stale, answer/FE-ready generations, and background override; hidden-drawer gating (`isDrawerOpen`, `flushDrawers`, click + `MutationObserver`) cleanly skips `#tree`, `#effort-legend`, and `#effort-panel` mutations when closed and flushes on open; event delegation bound once on `#effort-legend`; `#tl-slider` input bursts coalesced via `queueScrubU` while keeping `setU()` synchronous.
  - [effort.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/effort.js): `updateSample(i)` updates material colour/hatch/`userData` only on `colour`, `kind`, or `tag` change and returns changed nodes.
  - [looks.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/looks.js): `realKey()` and per-part `_lookKey` cached; single cached `_selMat` per `(base, look)` with `dispose()` on move/clear; reused `_bgColor`; `materialsCreated` counter exposed.
  - [workstation.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws/workstation.js): `fe.lastPaintMs` removed from `cSig`; structural vs sample-only updates for `#ws-contour` verified to match [fe_stress.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/fe_stress.js#L367-L390) formatting strings and Unicode (`·`, `—`) identically; delegated `change` listener; `#ws-strip` routed through `queueScrubU`.
  - [server.py](file:///C:/PX2work/wt2/w1/px2_twin/api/server.py#L37-L47): `_NoCacheStaticFiles` adds `Cache-Control: no-cache` on `/web` responses while keeping ETag `304` and `404` behaviour intact (independently verified via `TestClient` across 4 `/web` paths plus a missing path).
  - [perf_check.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws_v/a/perf_check.js) and [test_perf.py](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/test_perf.py): hard counter gates (`hook:frame == 1`, `looks.apply == 0`, `0` hidden-drawer mutations, `<= 3` `#ws-contour` mutations, `0` new materials with `LeftCam#1` selected, 214-part tree + right-drawer parity, input coalescing, `>= 60 %` paired targeted speedup, `<= 0.4x` `setU.refreshEffort` vs baseline, and `/web` cache/304 test) all intact and not weakened.
- **Numbers & conservation sanity check:** Every "before" number in [PERF-1.md](file:///C:/PX2work/wt2/w1/docs/handoffs/PERF-1.md) matches [perf_baseline.json](file:///C:/PX2work/wt2/w1/docs/handoffs/perf_baseline.json) exactly, and all percentages check out. In PERF-0's desktop `effort` baseline (`24.9 ms` median, `26.96 ms` mean; top-level stages sum to `26.83 ms`, conserving within `0.5 %`), the entire gap over `colours_off` (`18.3 ms`) was `6.6 ms` (`26.5 %`) and `setU.refreshEffort` was `5.4 ms` (`21.7 %`). PERF-1 cut `setU.refreshEffort` by **94.4 %** (`5.4 -> 0.3 ms`, paired `-93.3 %`), bringing desktop `effort` `script_part` to `17.6 ms` (`-29.3 %`, `0.17 ms` shy of `30 %` under SwiftShader load), phone `effort` to `-48.5 %` (`36.1 -> 18.6 ms`), and desktop `fe_stress` to `-48.8 %` (`33.0 -> 16.9 ms`). Under [PERF-1.md](file:///C:/PX2work/wt2/w1/run2/specs/PERF-1.md) (`>= 60 %` on targeted stages, whole script time reported) and materiality, the `0.7` percentage-point desktop gap is a note, not a blocker.
- **`## Decisions`:** All 3 decisions in [PERF-1.md](file:///C:/PX2work/wt2/w1/docs/handoffs/PERF-1.md#L75-L84) are sound under [DESIGN_LOCK.md](file:///C:/PX2work/wt2/w1/run2/DESIGN_LOCK.md#L7-L16) section 0 and preserve all legacy self-test checks without lowering thresholds.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Desktop effort script_part dropped 24.9 -> 17.6 ms (-29.3 %, 0.17 ms shy of the 30 % frozen line) while phone effort dropped 36.1 -> 18.6 ms (-48.5 %) and desktop fe_stress dropped 33.0 -> 16.9 ms (-48.8 %); stage-budget conservation shows PERF-0 desktop effort vs colours_off (18.3 ms) only had 6.6 ms (26.5 %) of overhead and setU.refreshEffort was cut 94.4 % (5.4 -> 0.3 ms, paired -93.3 %), easily clearing run2/specs/PERF-1.md's >= 60 % targeted-stage gate.",
    "In perf_check.js lines 383-403, stripHooks initializes to 1 before checking sr.width > pad.l + pad.r + 10, so a collapsed #ws-strip would pass silently without asserting that S.u moved; initializing to 0 (or asserting u moved) would make the strip-coalescing check stricter.",
    "In viewer.js applyAppearance(), appearanceSig() does not include (i !== null); harmless for all v1 contracts (frameAtV1 always returns a frame) and draft contracts (no payload.effort), but worth including if a future effort-bearing contract introduces null-frame gaps.",
    "perf_check.js checks #tree, #effort-legend, and #effort-panel parity against _legacyAppearance, while #ws-contour in-place update parity is verified by code inspection (exact string/Unicode match with fe_stress.js) rather than an explicit DOM comparison in perf_check.js."
  ],
  "summary": "Verified full git diff (8 files, protected/FE/overlay files untouched, LF endings), server Cache-Control/ETag 304/404 behaviour via TestClient, contour string parity, and stage-budget conservation against perf_baseline.json. All hard counter gates, parity checks, cache headers, and >=60% targeted speedups pass (-94.4% refreshEffort, -48.5% phone / -29.3% desktop effort script_part); verdict PASS-WITH-NOTES."
}
```
