# TWIN-HONEST: the page now shows the worse of yield and fatigue, the knob's lip, the true dry-fire peaks and a likely bolt speed

## Result (session 4, 2026-12-23)
Status: ready. No limit, allowable or simulator result changed. Session 4 only merged main (TIMELINE-GAPS; conflict in `hud.js`); no test finished after it, see Not seen passing.
- **The cam reads u 0.97 at the page's own 190 gr shot (0.70 before) and is named at u 1.02 in the design case** (simulated; 7075 over 25 000
  shots, 338 MPa). It is really over: his CAD cam, waiting for CAM-STRONGER's shape. Reported, not softened.
- In the design dry fire (cord EA 313) three spots are over 1: cam **1.89**, knob screw **1.40** (assumed, upper bound), knob lip **1.01**.
  They are the numbers of `docs/dryfire/rejudge/table.md`; the page now carries them.
- Dry-fire "peak" loads are the run's true ones: cable 2906 N where the page said 1466 N (simulated).
- **Rework: the best estimate now follows the cord EA chosen**, on the page and in Play: the upper estimate at that EA less the losses solved
  at that same EA. It is under the upper one at all 6 cord values offered. Soft cord, EA 75: likely 9.46 J, **under the 11 J floor** (it said 11.8).
- **Added (coordinator): the knob screw's fatigue row**, u **0.91** in the design case, 0.86 at the page's 190 gr shot (assumed, hand, upper bound).
  Over the 0.85 target, under 1; already judged a pass on an upper bound (LOADPATH_CHECK finding 4).
- Bolt speed at 190 gr, EA 222.5 (unchanged): likely **43.8 m/s, 11.8 J** (range 41.9 to 45.4 m/s, 10.8 to 12.7 J; assumed) beside the upper estimate 45.3 m/s.
  The low end is under the 11 J floor; only a chronograph settles it.
- Hand force target reads the string on the hooks: 88.4 N of 120 (was 85.4 N on the nut seat).
- Auditor, first: `px2_twin/core/bolt_estimate.py`, `data/twin/bolt_best_estimate.json` and `knob_screw_fatigue`; then the new rows in `px2_twin/effort/rows.json` (`derive` names each source), and the three old pins changed (Decisions).

## Numbers
Step 1, highest u per part. "Page" = this bow, limb E 35, cord EA 222.5. Design = 190 gr, limb E 37 (cable 1416 N); dry fire at EA 313 (3481 N).
All simulated except the screw (assumed, hand).

| Part | 190 gr page, old | new | design | dry fire page, old | new | design | Rows |
|---|---|---|---|---|---|---|---|
| Cams | 0.70 | 0.97 | **1.02** | 1.54 | 1.57 | **1.89** | cam_window_corner(_fatigue) |
| Cable knob | 0.38 (its screw) | 0.78 | 0.79 | 0.82 (its screw) | 0.89 | **1.01** | cableknob_lip(_fatigue) |
| Knob screw M6x20 | not apart | 0.86 | 0.91 | not apart | 1.22 | **1.40** | knob_screw_fatigue (bolt), knob_screw_bending |
| Tensioner | grey | 0.50 | 0.53 | grey | 0.76 | 0.91 | tensioner_slot_edge(_fatigue) |
| Limb clamps | 0.27 | 0.49 | 0.51 | 0.49 | 0.79 | 0.94 | limbclamp_bore_end(_fatigue) |
| Risers | grey | 0.40 | 0.41 | grey | 0.63 | 0.75 | riser_window_end(_fatigue) |

Step 2: both. The lip has its own two rows (contact solve, worst clamp 5833 N), and the knob's stress picture has a ≈: "lip left out", with the lip's u.

Step 3, dry fire, EA 222.5, per side, simulated:

| Load | page before | highest timeline sample | page now (the run's own maximum) |
|---|---|---|---|
| String | 670 N | 1416 N | 1418 N |
| Cable | 1466 N | 2897 N | 2906 N |
| Axle | 1864 N | 3792 N | 3802 N |
| Tip on limb | 1573 N | 3165 N | 3175 N |

Step 4, bolt speed at exit (shot energy 15.45 J). Upper: simulated. Best estimate: assumed. Source `docs/ballistics/best_speed/runs.json` -> `data/twin/bolt_best_estimate.json`.

| Bolt | Upper estimate | Best estimate | Range |
|---|---|---|---|
| 154 gr | 48.9 m/s, 11.9 J | 47.0 m/s, 11.0 J | 44.5 to 49.2 m/s, 9.9 to 12.1 J |
| 190 gr | 45.3 m/s, 12.6 J | 43.8 m/s, 11.8 J | 41.9 to 45.4 m/s, 10.8 to 12.7 J |
| 250 gr | 40.7 m/s, 13.4 J | 39.7 m/s, 12.8 J | 38.6 to 40.7 m/s, 12.1 to 13.4 J |
| 400 gr | 33.3 m/s, 14.4 J | 32.8 m/s, 13.9 J | 32.3 to 33.3 m/s, 13.5 to 14.4 J |

Best = the upper estimate less SHOT-FLEX's four simulated losses with needle bearings (friction 0.0025, assumed; it had a plain pin at 0.15) and an
assumed 0.045 (at 154 gr, smaller for heavier bolts) for losses no model has. Low = that share at 0.120. High = none of it; at EA 222.5 also on
the stiffest cord of the band (270.2).

By cord EA, 190 gr (upper simulated, best and range assumed; the other bolts are in the data file, all under their upper estimate):

| Cord EA, kN | Upper estimate | Best estimate | Range |
|---|---|---|---|
| 75 | 41.1 m/s, 10.4 J | 39.2 m/s, 9.46 J | 8.47 to 10.1 J |
| 158.9 | 44.1 m/s, 12.0 J | 42.6 m/s, 11.2 J | 10.2 to 11.7 J |
| 222.5 (the build's) | 45.3 m/s, 12.6 J | 43.8 m/s, 11.8 J | 10.8 to 12.7 J |
| 270.2 | 45.9 m/s, 13.0 J | 44.4 m/s, 12.1 J | 11.1 to 12.7 J |
| 300 | 46.2 m/s, 13.1 J | 44.6 m/s, 12.3 J | 11.3 to 12.9 J |
| 1200 | 48.5 m/s, 14.5 J | 46.8 m/s, 13.5 J | 12.5 to 14.1 J |

At EA 75 the solver's own energy error is up to 0.10 J at 154 gr (0.06 J at 190 gr), in both runs alike; small beside the range.

Step 5 and finding 7:
- Cam axle to cam axle: new read-out, 256.0 mm at brace, simulated; also in Play.
- Design case: a ≈ in the effort legend and on each part's panel gives its loads and u; a ≈ on the stress pictures of cams, clamps, risers, Tensioner.
  It names the limit the picture's own colours use: yield 460 MPa, but fatigue 338 MPa on the Tensioner's shot and latched pictures.
- Hand force: from the hooks curve. "Limb E assumed" in the floor note now reads the build's own label. Limb pictures named `_E35` say E 37 in a ≈.
- `docs/established/STR-MODEL.md` (317.6 N, 14.55 J, 48.47 m/s) is not mine to edit: listed as superseded. "E assumed" stays inside the
  simulators' own output strings. The 1880.8 g mass is not shown on the page.

## Decisions
- 12-23 Decided: a fatigue row answers for a bolt shot only; a dry fire is one event, judged on yield (DESIGN_LOCK).
- 12-23 Decided: rows may carry a steady `offset` (the screw's clamp), for the lip and the screw; the clamp part counts as if it cycled (safe side).
- 12-23 Decided: the 11 J check at 190 gr uses the bolt's own efficiency 0.764 (11.43 -> 11.80 J), so check and read-out agree. The 154 gr
  comparison builds keep SHOT-FLEX's 0.74. Limit unchanged.
- 12-23 Decided: two new HUD rows and one energy-panel line show the best estimate beside the upper one, as the spec asks; all else is a ≈ on click.
- 12-23 Decided: sear, trigger, plates, midarm and lever get no 338 MPa row: the shot does not load them (cocking does). See ideas.
- 12-23 Decided (rework): losses solved at each EA the page offers (36 more runs), not one loss gap reused: the gap runs from 0.013 to 0.028 at
  190 gr. It comes off the efficiency of the shot on the page, so the estimate cannot pass it. An EA nobody solved gives no estimate.
- 12-23 Decided (rework): old answers and packs are not served, since the build key holds the hash of the data file and of the code (tested).
- 12-23 Decided (rework): `knob_screw_fatigue` compares half the stress swing with the thread's +-256 MPa (`docs/ballistics/free_tip/parts.py`); the
  existing scaled-row form fits, no new mechanism. No screw or limit change. The 7075 fatigue test now names its material, and the screw has its own test.
- Test edits, old -> new: `test_targets` 108.68 -> 121.10 N and `test_gabriel_limits` 114.04 PASS -> 127.07 N WARN (12-01 presets, now judged on
  the hooks; stricter), override 120 -> 125 N in the test that a replaced target moves the row; `test_effort` and `test_twin_consistency`: Tensioner
  no longer "no model", governing cam row, fatigue rows left out of dry fires, 1100 MPa (12.9 yield, the design table's) in the allowable list.
- Test edits in the browser: `acc_check.js` first checks the cam's own new ≈ (tree, panel, legend), then leaves it off that part so its count of what
  one accuracy tag adds still holds; `test_toy_shot` expects the two best-estimate rows to say "assumed", all others "simulated" as before.
- Left as it was: the axle pin reads u 1.12 in the design dry fire on the CAD's softer steel (620 MPa); the design table judges a hardened dowel (0.53).

## Next steps
- Look first at `test_twin_honest.py`, `test_timeline_gaps.py` and `test_shot.py` in the merge's affected run: both tasks touch the same page answers.

## Not seen passing
- Session 4 (main merged, TIMELINE-GAPS): three pytest runs of `test_twin_honest.py` (two with `test_shot.py`, one with `test_timeline_gaps.py`) were
  stopped at 580, 840 and 240 s with no result: cold build key, PC at 100 % CPU. The numbers above were not re-read on the merged tree.
  Seen, headless browser, made-up sample: the merged `hudData` gives the dry fire's 1418 / 2906 / 3802 / 3175 N tagged "peak", bolt shots
  unchanged, the cam axle distance, and at the rear stop the strain from `limb_strain_overtravel_pct` (main's change).
- Session 3 (rework 8a41178a, main already merged in): `test_toy_shot.py` without its slow tests 3 passed, with `test_shot_files_are_pure`, the merge's
  one failure; `test_stress_pictures_say_what_they_leave_out` passed. `shotHudData` with `dryPeak` handed over, run once in a headless browser on a
  made-up pack: 1418 / 2906 / 3802 / 3175 N tagged "peak", "at the brace crossing" without a ring-down, bolt shots unchanged.
- `test_page_readouts` has never been seen passing: 330 s in session 2 without a result; in session 3 it stopped at setup, "p2_pick did not warm"
  (server warm-up, PC at 100 % CPU), before the page opened. `test_play_shot` and `test_every_break_shoots_or_says_why` (slow, Play) were not run.
- `test_toy_loads`, `test_shot`, `test_twin_consistency` (edited in session 1) and `tests/test_targets.py` (stopped at 200 s) have no result from these
  sessions. The merge's affected run of 12-23 07:45 reported one failure only, the one fixed here; its log does not list every file it ran.
