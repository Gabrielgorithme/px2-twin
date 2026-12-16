# Audit TOY-PERF #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T13:21:16+01:00, branch `run2/TOY-PERF`.

I'm passing this with notes. Nothing I found would give a wrong number or a wrong picture, and no protected path was touched: nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and `test_perf.py` is unchanged. I didn't re-run the targeted tests; I read the report the orchestrator's test run left at 12:38 on HEAD.

**What holds up:**
- **Picture unchanged:** I compared `fast_normals.js` line by line with three.js r170's own normal and bounds code. The formula, the order of operations, the 32-bit storage and the scaling are the same, so the result matching to the last bit is plausible. The 12:38 report shows a difference of 0 in positions and 0 in normals at all 5 lever angles, with no mismatches.
- **Numbers match the files:** every figure in the handoff table is in the two JSON files, including the GPU string and CPU load. The single 60.7 ms frame out of 1304 is the 0.08 % over 20 ms.
- **My own sanity check:** the display runs at about 165 Hz, so one frame lasts 6.06 ms. 6.1, 12.1 and 18.2 ms are exactly 1, 2 and 3 frames, so the measured intervals are self-consistent. Drawing frames have a median of 12.1 ms and a p95 of 12.2 ms, inside the 16.7 / 20 ms target.
- **Phone draw calls:** 265, labelled simulated, matching the report (pixel ratio 2 under the cap, FE detail at lite).
- **Fast path safety:** it is opt-in, used only by Play. The timeline path is untouched. Any forced redraw falls back to the full update, and only the Animator moves rigid parts, so skipping an unchanged part can't leave one in the wrong place.
- **Browser cleanup:** the measurement script stops only the browser it started, by its own process and profile.

**Notes (none blocking):**
1. The PC was never quiet (CPU at 94–100 %), against the acceptance's "quiet PC". The handoff says so, and a busy PC only makes frames slower, so the target being met still stands.
2. The handoff says 20 buffer uploads per drawing frame. One frame in the report has 24, presumably the catch crossing. All 24 are limb or string buffers, so the test still holds; only the wording is off.
3. Decision 7: lite turns itself on after 2 s of frames over 20 ms and never turns itself back off. On a slow phone that means a lower pixel ratio and lite FE detail without anyone asking. It wasn't used to reach the target, but Gabriel may want to know about it.
4. Strings drawn below the catch are only redrawn when the bow changes. If the string look finishes loading while the lever sits below the catch, the strings could show the old look until the next pull past the catch. It would be cosmetic and short-lived.
5. `test_toy_shell.py` wasn't run although `mode.js` changed (the strip's chips now update up to 100 ms later). The merge suite will cover it.
6. In `test_toy_perf.py`, the check after switching lite off accepts either `full` or `lite`, so it can't catch lite failing to switch off.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Measured on a busy PC (CPU 94-100 %), not the quiet PC the acceptance names; disclosed in the handoff, and load can only slow frames, so the target being met stands.",
    "Handoff says 20 buffer uploads per drawing frame; the test report has one frame with 24 (presumably the catch crossing). All are limb/string buffers and the assertion holds; only the wording is off.",
    "Decision 7: lite turns itself on after 2 s of frames over 20 ms and never back off, so a slow phone gets a lower pixel ratio and lite FE detail unasked. Not used to reach the target; worth Gabriel knowing.",
    "Shapes below the catch are redrawn only when bowSerial changes: a string look that finishes loading while the lever is below the catch would show the old look until the next pull past the catch (cosmetic, transient).",
    "test_toy_shell.py not run although mode.js changed (chips now update at the 10 Hz tick); the merge suite covers it.",
    "test_toy_perf.py: the check after lite is switched off accepts 'full' or 'lite', so it cannot catch lite failing to switch off."
  ],
  "summary": "Read the full diff; checked fast_normals.js against three r170's computeVertexNormals/bounds arithmetic, every handoff number against both perf_real JSON files and the 12:38 test report on HEAD (picture diff 0/0 at 5 angles, 265 phone draws), and the frame intervals against 165 Hz refresh multiples (6.06/12.1/18.2 ms). No protected paths touched, test_perf.py untouched; target met with the picture unchanged, so PASS-WITH-NOTES."
}
```
