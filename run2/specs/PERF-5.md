# Spec for PERF-5: keep it fast (regression gate) and measure on the real devices

Added 2026-12-06 by the coordinator. Last task of the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, read sections 5 and
7). Needs PERF-3 and FE-DMESH merged. Trimmed 12-06 evening: PERF-2, GPU-2 and GPU-3 are parked (plan section 4);
nothing here waits for them, and their limits are not set here.

### Why
The earlier tasks each proved their own gain. This one makes the gains stay (one gate in the test suite) and gets the
only numbers that matter to Gabriel: frames per second on the PC's graphics card and on his phone. The headless test
browser draws in software on a busy PC, so its times cannot be a gate; counters can.

### Work
1. Join the synthetic set of `ws_v/a/fe_check.js` (GPU-1) to the harness as scenario D of `ws_v/a/perf_check.js`
   (import the generator, do not copy it). Scenario E is Gabriel's goal, "about 15 FE parts live":
   `scaleTest15` of `fe_check.js` (FE-DMESH) with the real FE materials, 15 parts of 40,000 vertices, 12
   single-load and 3 multi-load, three load cases each (plan section 9 has the coordinator's numbers for it).
2. `test_perf.py`, the gate. Hard limits, all counters, read from one headless run:
   - one "frame" hook run per `setU`;
   - zero GL uploads attributable to FE per sample (FE on against FE off, same sweep), scenarios C and D;
   - (allocations per `setU` in the overlays: record the number, set no limit; that limit belongs to the parked
     PERF-2);
   - zero mutation records in the hidden panels; at most three per step in the contour legend;
   - zero shadow-map renders while orbiting a still sample;
   - at most 4 FE shader programs; no program compiled after warm-up;
   - scenario E: zero uploads and zero compiles in the steady frames, load-case switches included;
   - zero requests to `/api/fe_fields/scale` when a setting changes (FE-LIVE);
   - draw calls per frame at most the value recorded now plus 5 %.
   Same-run ratios (median of 30 after warm-up): FE on at most 1.15 x FE off; scenario D at most 1.3 x scenario C.
   Absolute times are written to the report, never asserted.
   Limits live in `docs/handoffs/perf_baseline.json` under a `"limits"` key, with a one-line reason each, so a
   later task that changes one on purpose edits that file and says why.
3. Real-device numbers, not in the merge suite:
   - `px2_twin/web/3d/checks/perf_real.py` (run from PowerShell): opens a normal, visible browser window on the
     PC's graphics card, loads the workstation with `?perf=1`, plays the whole timeline for 10 s in each scenario
     (A to D) while the page records the time between animation frames, writes `perf_real_<date>.json` and closes
     the browser in a `finally`.
   - `?perf=1` in the page: a small "Measure" entry in the More menu runs the same four 10 s scenarios and shows a
     table on screen: median and 95th-percentile frame time, frames per second, draw calls, the graphics chip's
     name, the detail level in use. A "Copy" button puts the JSON on the clipboard. This is how the phone gets
     measured: Gabriel opens one link and taps one button.
4. Run `perf_real.py` once on the PC and put the table in the handoff, against the plan's targets (section 7):
   95th-percentile frame time at most 16.7 ms on the desktop graphics card in scenarios D and E. Report also the
   time from changing to a setting seen before until the new picture is drawn (six tries, median), next to the
   coordinator's "before" of about 800 ms.

### Do not
- Assert a time in milliseconds anywhere in the suite.
- Leave a browser open, or measure while other heavy workers run without saying so in the report.
- Show the "Measure" entry without the `perf=1` flag.

### Checks
- `test_perf.py` passes three times in a row on a loaded PC (run it while another worker is busy, say which).
- Deliberately breaking one counter at a time (for instance putting `fe.lastPaintMs` back into the contour
  signature, or calling `refreshEffort` with hooks from `setU`) makes the gate fail with a message naming the
  counter. Revert each. List the trials in the handoff.
- `perf_real.py` produces its JSON and leaves no browser process (process list before and after).

### Output
`docs/handoffs/PERF-5.md`: the limits table; the PC's real numbers against the targets; the link for the phone
measurement and where to paste its result; what is still unknown (integrated graphics chip, unless measured);
whether PERF-4 (merged outlines, see the plan) is worth queueing, with the draw-call numbers that decide it;
whether the parked PERF-2 (overlays) is worth releasing, with the overlay stage's measured share of a step.
`## Decisions`.
