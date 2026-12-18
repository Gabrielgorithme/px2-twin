# TOY-SHOT: Play fires the shot, replayed from the shot sim's own run; ring-down; rest; dry fire honest

## In plain words

In Play you can now take a whole shot. Cock the bow with the lever (or press "Cocked"), push the lever to the stow
stop, choose a bolt weight on the small slider in the strip and press "Load bolt" (or press "Ready": cocked with the
bolt on). Pull the trigger through the break and the shot fires: the bolt leaves, the string, cams and limbs swing,
ring and come to rest. Nothing is computed for that in the browser: it plays back the shot sim's own run for exactly
that bolt (BAL-03, then the twin's ring-down sim), the same run the timeline shows.

- It plays in slow motion. The launch runs at 1/400 by default (about 3 s on the screen); after the string has
  stopped the bow, the slow motion eases to 1/20 so the 140 ms of ringing takes a few seconds, not a minute. The chip
  "launch time" always shows the factor; click it to change it (1/100 to 1/2000).
- The read-outs on the right (the shot HUD) show the shot's numbers while it plays: bolt speed now and at exit,
  energy, efficiency, time since release, string and cable tensions, axle and tip loads now and at their peak. Each
  says it is simulated and "shot_dynamics, replayed". A small "≈" next to the efficiency explains on click that the
  number is an upper estimate and that the latch's opening costs about 0.010 more (assumed).
- At the end the drawing blends to the rest pose (marked: that blend is not a sim). The bow is then at rest and
  uncocked, the lever stowed. You can cock it again with the lever straight away; no Reset needed.
- No bolt loaded: the trigger fires a dry fire, with the red "DRY FIRE" chip. The sim's run is valid only to 7.0 ms;
  after that the drawing settles to rest and a "!" marker says, on click, that the bow's real motion after that point
  is not modelled.
- Lever not at the stow stop when the trigger breaks: the carriage is still in the string's path; no sim covers that,
  so the shot does not start and the marker says so.
- "Load bolt" works only where the timeline itself puts a bolt on the rail: the string held by the nut and the
  carriage's plate at least 2.5 mm (the bolt shaft's radius) clear of the string at that lever position. Otherwise it
  is greyed out and a quiet "?" explains why on click.
- Bolt weights on the server's baked grid (every 10 gr from 100 to 600, plus 154) start at once. Any other whole-grain
  weight shows "computing…" once while the server runs the sim for it (about 10-50 s), then it is kept.

Without `?play=1` nothing changed: the default page loads none of the new files.

## Status: done

All four targeted test files pass (see Tests run). The stall that stopped the last session was not a leak in the page:
measured 12-18 in the browser, every shot frame draws the same scene (273 draw calls, 267k triangles, 68.8k line
segments, the same 24 buffer updates of 122 KB, no new shader program or texture; GPU geometries flat at 514 over
whole shots). Yet on the headless software renderer, with this PC at 100 % CPU, single draws of that unchanged scene
blocked 1 s, 49 s and 144 s on different frames (in a 154 gr shot as well as the dry fire, even with `gl.finish()`
after every frame). The test's scripted frames now queue the draw (decision 11); the page's own frame loop is unchanged.

## Agreement table (p2_sized, EA 222.5 kN; every reference computed in the test; all values simulated)

**T-port: the page's `replay` / `bowAt` against `toy_shot_pack.replay` / `bow_at` on the same pack (bound 1e-9 relative)**

| bolt | times | worst relative, series (21 columns) | worst relative, bow table | pack |
|---|---|---|---|---|
| 154 | 200 | 0.00e+00 | 0.00e+00 | bolt, 154.0 |
| 250 | 200 | 0.00e+00 | 0.00e+00 | bolt, 250.0 |
| 400 | 200 | 0.00e+00 | 0.00e+00 | bolt, 400.0 |
| dry | 200 | 0.00e+00 | 0.00e+00 | dry_fire, None |
| 203 (baked on request) | 200 | 0.00e+00 | 0.00e+00 | bolt, 203.0 |

**Play against the server's timeline, 154 gr (POST /api/twin/timeline through the page's own loadTwinTimeline)**

| per-shot value | timeline point result | Play's HUD |
|---|---|---|
| v_bolt_mps | 48.42451293722832 | equal (==) |
| Tp_peak_N | 692.9610346412758 | equal (==) |
| Ts_peak_N | 1521.6394892534413 | equal (==) |
| axle_peak_N | 1950.1039012832564 | equal (==) |
| clamp_peak_N | 1646.6948050029944 | equal (==) |
| t_exit_ms | 7.953499999997628 | equal (==) |

At 10 shot times (the timeline's own samples after the slack interval), Play's sample at the same time:

| quantity | worst difference | T-state bound |
|---|---|---|
| Tp_N | 0.467 | 0.686 |
| Ts_N | 1 | 1.51 |
| beta_mm | 0.000722 | 0.0776 |
| cam_phi_deg | 0.00154 | 0.102 |
| limb_tip_deg | 0.000409 | 0.02 |
| v_nock_mps | 0.00498 | 0.0565 |
| v_bolt_mps | 7.93e-05 | 0.0484 |
| bolt_x_B | 0.00169 | 0.139 |
| nock_x | 0.00169 | 0.139 |
| cam_x | 0.000176 | 0.02 |
| cam_y | 0.000662 | 0.0441 |

Times (ms): 0.662, 8.000, 20.393, 38.193, 52.593, 63.393, 78.594, 93.194, 112.802, 140.334

**Release seam** (draw_force's latched state against the shot's start, blended over 0-0.266 ms, marked): string point 0.272 mm, cam 0.361°, limb tip 0.064°, axle 0.167 mm.

**Slow motion**: launch at 0.0025 (1/400), ring-down at 0.05 (1/20); the whole 154 gr run (to 140.3 ms) plus the settle took 554 frames at 60 Hz (9.2 s on the screen).

**Load bolt along the returning lever** (R = 2.5 mm, cycle_smooth.BOLT_SHAFT_R_MM; clearance from stow_kinematics' samples, computed in the test):

| lever (deg) | rear pin x (mm) | clearance, test (mm) | page (mm) | rule | control enabled |
|---|---|---|---|---|---|
| 31.50 | -39.230 | 0.497 | 0.497 | False | False |
| 28.83 | -35.926 | 2.419 | 2.419 | False | False |
| 26.17 | -32.873 | 5.023 | 5.023 | True | True |
| 23.50 | -30.082 | 8.438 | 8.438 | True | True |
| 20.83 | -27.562 | 12.484 | 12.484 | True | True |
| 18.17 | -25.325 | 16.961 | 16.961 | True | True |
| 15.50 | -23.377 | 21.320 | 21.320 | True | True |
| 12.83 | -21.726 | 23.522 | 23.522 | True | True |
| 10.17 | -20.379 | 24.524 | 24.524 | True | True |
| 7.50 | -19.340 | 25.307 | 25.307 | True | True |

**Dry fire**: run to 7.010 ms (the run's last stored record; the model's `end` event is at 7.0195 ms, 9.5 us later, less than one 10 us record step: nothing is extrapolated past the sim's records), then `display-only settle to rest 0.000: the bow's motion after the run's valid end (7.01 ms) is not modelled`; after it rest, uncocked; cocked again with the lever and fired again without a reset.

**Blocked** (lever at 20°, bolt loaded): `carriage in the string path, no model`, chip "break (blocked: carriage in the string path) · no shot: no model".

**Packs**: grid bolts ['154gr@222.5'] fetched with `computing` false, server cache hit; 203 gr: chip "bolt: 203 gr · computing…" once, one fetch (hit), kept; its own run: v_bolt 43.7754 m/s against {'200': 44.024315835673896, '210': 43.20946229425981} for 200 / 210 gr.

## What was built

| File | What |
|---|---|
| `px2_twin/web/3d/toy/replay.js` (new) | Line-by-line port of `toy_shot_pack.replay(pack, t)` and `bow_at(pack, beta)`. No DOM. |
| `px2_twin/web/3d/toy/shot_play.js` (new) | The shot controller: pack cache per (bolt, EA), `computing` rule, the clock (chosen factor, eased to 1/20 after BAL-03's end over 20 ms of toy time), the seam blend (release to `taut`), the settle blend to rest, the HUD rows. No DOM. |
| `px2_twin/web/3d/toy/shot_live.js` (new) | The replayed state into the live contract sample, the way `cycle_adapters._shot_state` / `_bolt_state` write the timeline's shot samples (cams, tips, limbs, string legs, cables, scalars). |
| `px2_twin/toy/toy_bolt_rail.py` (new) | Toy pack part `bolt_rail`: stow_kinematics' own clearance samples on rear-pin x and `cycle_smooth.BOLT_SHAFT_R_MM`, its look-up measured against the timeline's stow track (0 by construction). |
| `px2_twin/web/3d/toy/mode.js` | The strip's bolt controls (Load bolt + marker, grain slider, EA chip, launch-time chip, DRY FIRE chip, seam and end markers, Ready), the break starting the shot (or not: blocked), the shot drawn every frame, the HUD at the 10 Hz tick, the end of a run (`rest, uncocked`), test API (`shot`, `shotAt`, `loadRule`, `loadBolt`, `selectBolt`, `setEa`, `shotWait`, `note`, `queueDraw`). |
| `px2_twin/web/3d/toy/trigger.js` | One line: a `load` event with `rearm` clears `broken` (the latch caught the string again after a shot). |
| `px2_twin/web/3d/shot.js` | `boltDesign(gr)`, `buildBolt(gr)` take an optional weight (default: the payload's, as before); `placeBolt(o, pose)` split out of `updateBolt` (same arithmetic). Play draws its bolt with them. |
| `px2_twin/api/server.py` | Registers `part=bolt_rail` (one import line). |
| `px2_twin/web/3d/test_toy_shot.py` (new) | The acceptance tests. Report in `audit_out/toy_shot_report.json`. |
| `px2_twin/web/3d/test_toy_trigger.py` | The break section's three lines that asserted the shot was *not* there (see Decisions). |

## Assumed in this task

- The easing of the clock: 20 ms of toy time after BAL-03's end, log-linear with a smoothstep (a display choice; the
  data never changes). The settle blend to rest: 0.8 s of wall time (display).
- The dry fire's settle to rest and the bolt shot's end-of-ring-down blend: display blends, not sims (marked).
- After a shot the nut and sear are drawn where TRIG-STOPS' release replay leaves them (nut on its stop, sear open)
  until the lever is next grabbed; from then on the latch model places them (its rest: no sim covers the sear's
  return after a shot, so there is a jump at that grab).
- The bolt mesh is the nearest designed bolt (B154 / B250 / B400) as on the timeline; its weight in the shot is the
  chosen one (the pack's run).

## Decisions

1. **"Cocked" for the Load-bolt rule means the string held by the nut (holder `nut`), not only the stow stop.** The
   acceptance asks to step the *returning* lever through 10 positions and compare with the rule; the latch model's
   `cocked` flag is set only at the stow stop, which would make every returning position fail by definition. The
   timeline's own rule is the clearance with the string latched (its stow segment). Alternative: `cocked` flag only
   (the test would be empty).
2. **The clearance and the bolt radius come from a new pack part `bolt_rail`**, not from the cocking pack: the cocking
   pack's stow table does not carry the clearance, and changing it would re-bake an audited pack (TOY-TRIG decision 2,
   same pattern). The table is the sim's own samples on rear-pin x; between two samples the timeline's track (linear in
   progress) is linear in x too, so the page's look-up equals the timeline's everywhere (measured 0 at every
   interval's midpoint). Outside the table (straight slots) no bolt can be loaded.
3. **The break with the lever not stowed stays TOY-TRIG's `blocked`** (the latch model's `cocked`, i.e. the stow stop):
   a bolt can be loaded where the clearance allows, but if the lever is not at the stow stop when the trigger breaks,
   no shot starts and the marker says no model exists (D5's default; no coordinator note says otherwise).
4. **The dry fire's pack is fetched once the string is latched** (not at Play's entry): a break without a bolt never
   fetches at the break, and tests or sessions that never cock do not start the server's background bolt grid.
5. **`computing`** is decided from the server's own grid list (the pack manifest's `grid.bolts` at the build's EA): a
   weight on the grid shows "loading" while its cached pack arrives (no wait for a sim), another shows "computing…"
   until the server has baked it; every pack is kept for the page's life, so it is asked once.
6. **The release replay of the nut and sear (TRIG-STOPS) runs on the shot's clock** while the shot runs (both start at
   the break), so changing the slow motion keeps them together. Before (waiting for a pack, blocked) it keeps TOY-TRIG's
   1/400 clock.
7. **The loads are scalars and HUD rows, not arrows.** The pack carries the loads' magnitudes and components but not the
   application points the timeline's arrows use; drawing arrows would need invented points. The HUD shows them.
8. **The release seam is an offset blend on the drawn geometry only** (string point, bolt, cam, axle, tip, limb polyline,
   tangent points), from draw_force's latched state (what Play holds while cocked, the timeline's stow sample) to the
   replay, with a smoothstep over the sim's own slack interval (release to `taut`, 0.266 ms); every number shown is the
   replay's. Measured here: string point 0.272 mm, cam 0.361°, limb tip 0.064°, axle 0.167 mm. The spec quoted 0.268 mm and 0.89° (measured
   elsewhere, an older build or another pair of states); the marker shows the value computed from the two states the
   page actually draws.
9. **test_toy_trigger.py, three lines changed.** TOY-TRIG's break test asserted the behaviour this task replaces: the
   string stays on the nut with its force, holder `nut`, and the strip says "shot: not in this build yet". With the shot
   built, those three assertions now check the new state (the string free, no nut force, "shot: dry fire, replayed").
   Every other assertion of that test is unchanged (break record, release replay, frozen lever and latch, trigger live,
   reset restoring the latched state field by field, blocked). The acceptance lines do not name this edit; it is the
   only way the targeted test can pass with the feature the acceptance asks for. The new chip is called "launch time"
   (not "shot time") so that test's "no 'shot' in the strip after a reset" check keeps its meaning unchanged.
10. **The HUD is the timeline's HUD element and layout** (`hud.js` `renderHud`), filled from the pack while a shot
    plays (rows `draw_force` and `hand_force` say "not a quantity of the shot"; `stored_energy` is the bow's potential
    above brace, `bow_PE_J`). Leaving Play redraws it from the timeline as before.

11. **The test's scripted frames queue the GPU draw** (`PX2V.toy.queueDraw(true)`, set once by test_toy_shot.py next to
    `pause(true)`): the frame computes the sample, HUD, state and scene placement exactly as before and asks for the
    page's ordinary coalesced draw instead of rendering in place, so a call of hundreds of scripted frames renders once.
    Why: see Status (software-GL draws of an unchanged scene blocking up to 144 s; no growing allocation to fix).
    Alternatives: yield between frames (does not prevent a blocked draw: one blocked with `gl.finish()` every frame),
    `?outlines=0` (the stall moved to another frame). No assertion of the test reads pixels; the default page and
    Play's own rAF loop never set the flag; test_perf.py measures the real draw path unchanged.
12. **The dry fire's run ends at its last stored record** (7.010 ms), not at the `end` event (7.0195 ms): ringdown.py
    stops between two 10 us records and replay does not extrapolate past the sim's records. The test asserted the two
    were equal (true for 154 gr, where they coincide); it now asserts the last record lies within one record step
    (10 us, `toy_shot_pack.REC_US`) before `end`, and still that Play's run ends exactly at that record.

## Tests run (this session)

- `tests/test_line_endings.py`: see the closing run.
- `px2_twin/web/3d/test_toy_shot.py`: 4 passed (test_play_shot alone after the fixes, then the file in the closing run).
- `px2_twin/web/3d/test_toy_trigger.py`: 3 passed.
- `px2_twin/web/3d/test_perf.py`: see the closing run.
