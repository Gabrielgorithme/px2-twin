# Audit GPU-MOVE #1 — PASS-WITH-NOTES
Run 2, 2026-12-09T16:29:31+01:00, branch `run2/GPU-MOVE`.

**Verdict: PASS-WITH-NOTES.** I found nothing that gives a wrong number, a wrong part or an unsafe mechanism.

**What I checked myself, apart from the builder's own runs:**
- **The shader's chunk loop is right (Decision 1).** I rewrote the mode-3 shader read in numpy, straight from the real `mv_9dc8ef79c64d.*` files. That includes the chunk count in the alpha of texel 1, the first chunk that holds q, and the coarse blend. Against FE-MOVE's `live_u` values in `_check/moving_5samples.f32`, the worst error at samples 29/50/82/92/107 is 1.9e-9 to 1.0e-7 for full and up to 8.9e-8 for lite. The peaks match the server's `u_peak_live` (0.0063, 0.1419, 0.5918, 0.6873, 0.5733).
- **The probe would catch a mistake.** With one window per vertex, as the reference shader read it, the error is 6e-5 to 1.9e-2. That is up to about 90 times the 2e-4 limit, so the 2e-4 check really tests the chunk loop.
- **The pins come from the server and are right.** I recomputed q from the axis metadata: (x − p0)/step + station0, using the 20 mm front-pin offset and the sign flip for the upper wall. All five samples match the pins in the check file.
- **The hot spot travels.** From the server values: the hot vertex sits at x −108.935, −128.142 and −160.902. That gives travels of −19.207 and −32.760 mm against the pin's −18.785 and −33.681 mm, so differences of 0.422 and 0.921 mm against one station (0.95 mm). These are exactly the handoff's numbers.
- **The download and texture sizes are right.** I rebuilt them by hand from the axis numbers:
  - full download 42,295,264 B, lite 10,558,928 B, so lite is 24.96 % of full;
  - coarse texture 2048 × 1981 × 8 = 32,456,704 B.
- **The diff stays in bounds.**
  - Only 8 files changed, none under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.
  - `viewer.js`, `looks.js`, `effort.js`, `workstation.js` and `overlays.js` are untouched.
  - `fe_check.js` and `test_fe_tex.py` only gained lines; no existing assertion was removed or loosened.
  - The new `/api/fe_check` route accepts two fixed file names and a regex-checked part folder, and the public route still refuses `_check`.

**Notes (none of them blocks):**
1. **Decision 2 reads "within 5 mm of the path" as within 5 mm of the pin's own point.** Over the whole path the highest u is the slot-end notch, which never moves. The reading is sound and recorded, but the second step passes with 0.921 mm against a 0.95 mm limit, one mesh spacing. A finer mesh or a centroid-weighted hot spot would give more room.
2. **Decision 4 checks "no compile" against the page's own baseline, not against zero.** The real run gave 0 / 0. But the assertion would also pass if both counts rose together. Asserting zero when the whole self-test runs would catch that.
3. **`mvU` takes a square root (von Mises) in page code, in `fe_moving.js`.** The GPU-1 guard only scans `fe_stress.js`, so the guard doesn't see it. It is declared, and it only drives the outline brightness and the self-check, never a number on screen. Extending the guard to `fe_moving.js`, with this one exception allowed, would keep it honest.
4. **The browser self-test log is missing pytest's closing summary line**, because the builder ran it in the background with `&`. The result block says `pass: true` and the orchestrator's targeted run on HEAD passed, so the pass itself is not in doubt.
5. **The frame and speed numbers are from SwiftShader (software rendering) only.** They are correctly labelled as measured there, not on a real graphics card.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Decision 2 reads 'within 5 mm of the path' as within 5 mm of the pin's own point (the whole-path max is the fixed slot-end notch); sound and recorded, but the 92->107 step passes with 0.921 mm against the 0.95 mm station: one mesh spacing of margin.",
    "Decision 4: 'no compile' is asserted against the page's own baseline (compiles <= baseline), not == 0; run B measured 0/0, but the assertion would also pass if both counts grew together. Consider asserting 0 in the whole-self-test run.",
    "mvU in fe_moving.js takes a square root (von Mises) in page code; outline brightness and self-check only, declared in Decision 5, but the GPU-1 guard regex scans only fe_stress.js. Extending the guard to fe_moving.js with this one exception would keep it honest.",
    "The browser self-test log lacks pytest's closing summary line (run started with a shell '&'); the result block says pass: true and the orchestrator's targeted run on HEAD passed.",
    "Frame-ratio and texture-upload numbers are SwiftShader only (correctly labelled measured there); real graphics card and phone not verified, as stated."
  ],
  "summary": "Independent numpy re-implementation of the mode-3 shader read (chunk loop, n_win in texel 1 alpha) from the real mv_9dc8ef79c64d files matches FE-MOVE live_u at the 5 check samples within 1.0e-7 (full and lite), a single-window mutant fails by up to 1.9e-2, and pins, hot-spot travel (0.422/0.921 mm vs 0.95 mm), byte counts (24.96 %) and texture sizes were recomputed by hand and match the handoff. Diff scope and the read-only paths are clean, no existing assertion was weakened; PASS-WITH-NOTES."
}
```
