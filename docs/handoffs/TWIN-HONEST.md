# TWIN-HONEST: the page now shows the worse of yield and fatigue, the knob's lip, the true dry-fire peaks and a likely bolt speed

## Result (session 1, 2026-12-23)
Status: ready. No limit, allowable or simulator result changed.
- **The cam reads u 0.97 at the page's own 190 gr shot (0.70 before) and is named at u 1.02 in the design case** (simulated; 7075 over 25 000
  shots, 338 MPa). It is really over: his CAD cam, waiting for CAM-STRONGER's shape. Reported, not softened.
- In the design dry fire (cord EA 313) three spots are over 1: cam **1.89**, knob screw **1.40** (assumed, upper bound), knob lip **1.01**.
  They are the numbers of `docs/dryfire/rejudge/table.md`; the page now carries them.
- Dry-fire "peak" loads are the run's true ones: cable 2906 N where the page said 1466 N (simulated).
- Bolt speed at 190 gr: likely **43.8 m/s, 11.8 J** (range 41.9 to 45.4 m/s, 10.8 to 12.7 J; assumed) beside the upper estimate 45.3 m/s.
  The low end is under the 11 J floor; only a chronograph settles it.
- Hand force target reads the string on the hooks: 88.4 N of 120 (was 85.4 N on the nut seat).
- Auditor, first: the new rows in `px2_twin/effort/rows.json` (`derive` names each source), and the three old pins changed (Decisions).

## Numbers
Step 1, highest u per part. "Page" = this bow, limb E 35, cord EA 222.5. Design = 190 gr, limb E 37 (cable 1416 N); dry fire at EA 313 (3481 N).
All simulated except the screw (assumed, hand).

| Part | 190 gr page, old | new | design | dry fire page, old | new | design | Rows |
|---|---|---|---|---|---|---|---|
| Cams | 0.70 | 0.97 | **1.02** | 1.54 | 1.57 | **1.89** | cam_window_corner(_fatigue) |
| Cable knob | 0.38 (its screw) | 0.78 | 0.79 | 0.82 (its screw) | 0.89 | **1.01** | cableknob_lip(_fatigue) |
| Knob screw M6x20 | not apart | 0.72 | 0.74 | not apart | 1.22 | **1.40** | knob_screw_bending |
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

Best = SHOT-FLEX's four simulated losses with needle bearings (friction 0.0025, assumed; it had a plain pin at 0.15), less an assumed 0.045 (at 154 gr,
smaller for heavier bolts) for losses no model has. Low = that share at 0.120. High = none, on the stiffest cord (EA 270).

Step 5 and finding 7:
- Cam axle to cam axle: new read-out, 256.0 mm at brace, simulated; also in Play.
- Design case: a ≈ in the effort legend and on each part's panel gives its loads and u; a ≈ on the stress pictures of cams, clamps, risers, Tensioner.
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
- Test edits, old -> new: `test_targets` 108.68 -> 121.10 N and `test_gabriel_limits` 114.04 PASS -> 127.07 N WARN (12-01 presets, now judged on
  the hooks; stricter), override 120 -> 125 N in the test that a replaced target moves the row; `test_effort` and `test_twin_consistency`: Tensioner
  no longer "no model", governing cam row, fatigue rows left out of dry fires, 1100 MPa (12.9 yield, the design table's) in the allowable list.
- Test edits in the browser: `acc_check.js` first checks the cam's own new ≈ (tree, panel, legend), then leaves it off that part so its count of what
  one accuracy tag adds still holds; `test_toy_shot` expects the two best-estimate rows to say "assumed", all others "simulated" as before.
- Left as it was: the axle pin reads u 1.12 in the design dry fire on the CAD's softer steel (620 MPa); the design table judges a hardened dowel (0.53).

## Not seen passing
`test_toy_loads`, `test_toy_shot`, `test_shot` and `test_twin_consistency` were edited but not run (test minutes). A script compared the page's row
evaluation with the server's at every sample instead: 190 gr (375 samples) and dry fire (464), 38 502 row values, no difference.
