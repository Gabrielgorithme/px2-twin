# MAINRED-WS2D: main red on px2_twin/web/3d/test_ws2d.py

**Cause.** TWIN-CLEAN-UI (a248a299) added the view cube, a 96 px 2D canvas that the PERF-W2D check compares along with every
other 2D canvas. Its first draw at boot is rasterised on Chromium's GPU canvas path. The check then forces every canvas into CPU
readback and redraws the 2D figures, but not the cube. So in the legacy sweep's 12 "top" captures the cube still showed its
GPU-drawn pixels. In the new sweep it had been redrawn on the CPU (dark theme, then light). The camera quaternion and the
theme were the same in both sweeps (cube signature `0.52231,0.18784,0.28149,0.78273|va ws tab-sec build-mode on`), but
1532 px differed because the edges were anti-aliased differently. The 2D redraw code (sec2d, hatchPath) was not involved.

**Fix (page, not test).** `px2_twin/web/3d/viewcube.js`: the cube's context is created with
`getContext("2d", { willReadFrequently: true })`, so it is CPU-backed from its first draw and the same view always gives the same
pixels. No test or check file changed. The cube is still compared with zero tolerance, like every other 2D canvas.

**Evidence.** Before: `pixels.zero_diff = false`, 12 mismatches (sample_top_*), all `plot:viewcube#1`, 1532 px each; hook runs,
draw counts and hook reduction (59.6 % pins, 69.4 % top) were all within limits. After: `tests/test_line_endings.py
px2_twin/web/3d/test_ws2d.py` 6 passed. test_viewer3d.py 15 passed, ws_v/a/test_va_boot.py 3 passed (run one file at a time).

## Decisions
- **Fixed the page instead of adapting the test.** The cube is a control that TWIN-CLEAN-UI added, not one Gabriel asked to remove.
  The acceptance therefore does not allow any test edit. Alternatives: exclude `#viewcube` from `collect2dCanvases` in
  `ws_v/a/w2d_check.js`, or redraw it in `settleReadback`. Both edit the check, and the first would also narrow what it covers.
  `willReadFrequently` gives the cube consistent pixels at no visible cost (a 96 px canvas redrawn only when the camera turns).

## Merge failure on attempt 1 (not the code)
`tests/test_twin_ui.py::test_audits_parse_the_established_first_lines` failed at merge because the task was Tier 1 and its result
listed "established" lines. The merge then wrote `docs/established/MAINRED-WS2D.md` with "audit round 0", which the test correctly
rejects. The coordinator has since made the task Tier 2, so it gets an audit. No test or docs/established edit. Re-run 12-14:
`tests/test_line_endings.py px2_twin/web/3d/test_ws2d.py tests/test_twin_ui.py` 11 passed.
