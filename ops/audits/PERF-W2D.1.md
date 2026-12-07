# Audit PERF-W2D #1 — PASS-WITH-NOTES
Run 2, 2026-12-06T22:05:04+01:00, branch `run2/PERF-W2D`.

Waiting for the independent browser verification script to finish before finalizing the audit verdict.
Waiting for the independent browser check to finish.
Waiting for the independent browser check to finish.
Waiting for the independent payload signature verification to complete.
### Audit Summary — `PERF-W2D` (Tier 2, round 1)

Checked commit `46364134` on `run2/PERF-W2D` against `main` across all 8 changed files.

#### Verified
- **Scope & protected paths:** Only the 8 expected files changed ([sec2d.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws/sec2d.js), [section.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws/section.js), [mech.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws/mech.js), [viewer.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/viewer.js), [a.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws_v/a/a.js), [w2d_check.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws_v/a/w2d_check.js), [test_ws2d.py](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/test_ws2d.py), [PERF-W2D.md](file:///C:/PX2work/wt2/w1/docs/handoffs/PERF-W2D.md)). Nothing touched under `run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`, `fe_stress.js`, `fe_check.js`, `test_fe_tex.py`, `workstation.js`, or existing test files. All 8 files have LF line endings.
- **Single-stroke hatch & grid ([sec2d.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws/sec2d.js#L117-L189)):** `hatchPath` batches all 45° lines into one `beginPath()`/`stroke()` and filters `k = a - b` to `[a0 - b1 - pad, a1 - b0 + pad]` with `pad = 2 / sc`. Independent geometry check: for a 1 px stroke clipped to the polygon, any pixel intersecting `polygon ∩ stroke` with 1 px AA filter support satisfies `|(a - b) - k| <= (0.5 * sqrt(2) + 1) / sc = 1.707 / sc < 2 / sc`, so no visible hatch pixel can be culled. `grid()` batches opaque `K.grid` pixel-aligned lines into one stroke. Legacy loops remain behind `W2D_DEBUG.oldMode`.
- **Single `"frame"` hook per `setU` ([viewer.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/viewer.js#L679-L688), [viewer.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/viewer.js#L1140-L1144)):** `setU()` calls `refreshEffort({ hooks: !!S._legacyDoubleHook })`, running `applyAppearance()` synchronously before the single `runHooks("frame", S)` and `draw()`. All other callers (`onReady`, `setEffortMode`, `setFeCase`, `setFeScaleMode`, `queueMicrotask(refreshEffort)`, `PX2V.refreshEffort`) keep the default `hooks = true`.
- **Section input signatures ([section.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws/section.js#L81-L122), [mech.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws/mech.js#L78-L545)):** Line-by-line audit of all six `draw()` implementations (`TriggerSection`, `CarriageSection`, `PinSection`, `CamSection`, `LinkageSection`, `TopSection`) confirms every pose, scalar, force, contact, shape, effort entry, held state, theme bit, and canvas size read by `draw()` is captured in `_sig(...)` or invalidated via `layout()`/`invalidate()`. Units stay frame B (mm, N, MPa, deg).
- **Independent payload & conservation check:** Recomputed the section signatures directly in Python on the cached 372-sample `p2_pick` payload (`p2_pick_c4ecf4382f366fea4d6572f0f8d3585b.json` + `effort_block`), matching every handoff count to the digit: `carriage` (199 unique, `[0, 1]`/`[4, 5]`, 0.57 calls/step), `pins` (81, `[0, 1]`/`[28, 29]`, 0.25), `cam` (271, `[5, 6]`/`[0, 1]`, 0.80), `link` (184, `[0, 1]`/`[4, 5]`, 0.52), `top` (362, `[194, 195]`/`[0, 1]`, 0.98). Hand-estimated `hatchPath` call rates (~33 -> 3.76 in `pins_mode`, 2.63 in `top_mode`) match the handoff (`32.50 -> 3.78` and `2.65`), and total canvas comparison count matches `14 * (19 + 1) = 280`.
- **Decisions ([PERF-W2D.md](file:///C:/PX2work/wt2/w1/docs/handoffs/PERF-W2D.md#L59-L74)):** All 5 recorded decisions are sound under `DESIGN_LOCK.md` section 0, including using `Headless` CDP for real wall-clock `performance.now()` (with browser cleanup in `finally` and `alive(hb.prof) == []`) and asserting `>= 60%` in `pins_mode` (`62.9%`, matching the spec's `PinSection`/32-hatch baseline) while transparently reporting `top_mode` (`51.0%`).

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "w2d_check.js:149-163,197,217: settleReadback() calls s.draw() on visible sections right after the dark-theme click and resize to keep Chromium on CPU Skia readback, so the test verifies dark/resized draw() pixel parity rather than independently proving onTheme/ResizeObserver triggered the redraw without settleReadback (production code in sec2d.js:44-45,60-61,66 handles both properly).",
    "w2d_check.js:262-294: hook check counts frame hook runs (1 vs legacy 2) but does not explicitly assert S.effort.shownIdx === S.cur.frame.idx inside the hook to guard colour-before-hook ordering against future edits (verified by inspection of viewer.js:680,1140-1143).",
    "sec2d.js:48-62: Section2D.layout() returns early when !w || !h before calling this.invalidate(); harmless today because re-showing a hidden section invokes layout() with non-zero size, though invalidating before the early return would be slightly cleaner."
  ],
  "summary": "Audited the full diff, all 6 section signatures, hatchPath bounding-box math, hook ordering, and handoff numbers (independently reproduced on the 372-sample p2_pick payload).\nNo C1 defects found; all acceptance criteria and Decisions hold — PASS-WITH-NOTES."
}
```
Worktree `C:\PX2work\wt2\w1` confirmed clean (`git status -s` empty). Audit verdict stands unchanged:

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "w2d_check.js:149-163,197,217: settleReadback() calls s.draw() on visible sections right after the dark-theme click and resize to keep Chromium on CPU Skia readback, so the test verifies dark/resized draw() pixel parity rather than independently proving onTheme/ResizeObserver triggered the redraw without settleReadback (production code in sec2d.js:44-45,60-61,66 handles both properly).",
    "w2d_check.js:262-294: hook check counts frame hook runs (1 vs legacy 2) but does not explicitly assert S.effort.shownIdx === S.cur.frame.idx inside the hook to guard colour-before-hook ordering against future edits (verified by inspection of viewer.js:680,1140-1143).",
    "sec2d.js:48-62: Section2D.layout() returns early when !w || !h before calling this.invalidate(); harmless today because re-showing a hidden section invokes layout() with non-zero size, though invalidating before the early return would be slightly cleaner."
  ],
  "summary": "Audited the full diff, all 6 section signatures, hatchPath bounding-box math, hook ordering, and handoff numbers (independently reproduced on the 372-sample p2_pick payload).\nNo C1 defects found; all acceptance criteria and Decisions hold — PASS-WITH-NOTES."
}
```
