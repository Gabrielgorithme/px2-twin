# TOY-ACC: Play's accuracy, shown behind a click, and the proof that Play agrees with the timeline

## In plain words

Play is close to the full sims wherever it holds the same thing as the timeline. The test walks Play through the
whole cycle and stops at every timeline sample it can reach: 265 samples (all but the 2 release samples, 3 at the rear stop and the ring-down after 20 ms), 17 284 values side by side.
Most values agree within T-state (0.1 % of the quantity's range). Where they don't, the table below says how much and
why. The numbers that matter:

- **String, limb and hand forces while you cock: none beyond T-state.** Since TIMELINE-GAPS (2026-12-23) the timeline
  cocks on Play's own hooks table (before: 18.6 N on the string and 3.1 N on the hand near the rear stop).
- **Finger force on the trigger: at most 0.548 N.** Play uses the trigger's flat statics model. The timeline uses the
  largest-pull model. (0.339 N before CAD-RESYNC-NEXT's trigger model.)
- **Nut, sear and trigger after the break: the same release model on both sides;** only the trigger differs, until the nut starts to turn (E7).

After the break, Play replays the shot sim's own records and agrees within T-state except where the nock speed
changes fastest: near the stop peak at about 8.4 ms (2.5 N on the string, 0.10 m/s on the nock speed) and at one
ring-down sample at about 18.8 ms (0.18 m/s). The cause is the resolution of the shot pack (records every 10 µs; the
timeline's records are every 0.5 µs, 5 µs in the ring-down).

The three cushions follow the carriage within T-state (PLAY-CUSHIONS, TOY-ACC-PER-QUANTITY). The instant of the break has
no time in it and is not compared.

In Play, a small **accuracy** chip in the state strip opens a card. The card lists, for the current state:
- each model in use (table, reduced model, replay or assumption);
- its source sim and version;
- its tested bounds;
- the physics time per frame on this device;
- whether the state is inside the model's valid range;
- the integrator step;
- the live energy ledger.

Each assumption in force shows as one quiet marker at its place; click it for the explanation.

## Exception table

Every difference beyond T-state in the agreement walk (`test_toy_accuracy.py::test_play_accuracy`, helper
`px2_twin/web/3d/toy/agree_walk.js`). Each size belongs to one quantity in one segment: it is the largest difference
the walk measured there (simulated), rounded up to 3 figures, and signed as Play minus timeline: `+` where Play is above,
`-` where it is below, both where both occur. The test fails on any difference not listed or larger
than its own size, and on a size no difference uses any more. It also checks that the walk can fail: 5 N on the hand
force or 0.3° on a cushion, in any one segment, fails it (TOY-ACC-PER-QUANTITY, 12-22; before, a size covered every
quantity of its unit in the row, so the string's 21.5 N also covered the hand force).

T-state is 0.1 % of the quantity's scale over the timeline:
- for loads, the scale is the largest |value|;
- for poses, it is the excursion (largest minus smallest value);
- floors are 0.02 mm, 0.02° and 0.1 N.

| # | cause |
|---|---|
| E1 | The string's load on the hooks at the rear stop: Play reads its hooks table, the timeline's channel the hand-over table's first pose. Two solves of the same state, 0.17 % apart. (Until TIMELINE-GAPS, 2026-12-23, this row was the hooks curve against the timeline's nut-seat curve, up to 5 %: the timeline now cocks on Play's hooks table.) |
| E2 | The sear and trigger between latch_contact's frames while the sear lifts over the nut: the timeline interpolates between its frames, Play evaluates the latch table at its own travel. |
| E3 | Display convention: the timeline clamps the latch travel at its 40 mm window; Play reports the travel itself (up to 143 mm). The same quantity, not clamped in Play. |
| E4 | The timeline's return loop sweeps the trigger from its last pose after the shot (resting on the open sear's roller, by the outlines) back to its start over the rest samples; Play's rest state shows latch_contact's open pose. |
| E6 | Different trigger pull models: the timeline shows the largest-pull model, Play's finger uses the trigger pack's statics_flat model (play_model). |
| E7 | The shot samples before the string moves the nut (t = 0 and 0.09 ms): Play's trigger is live, and the finger has pulled it a little further by the end of the frame in which it breaks. Nut and sear agree there (the same table, driven by the shot's string). |
| E9 | Where the nock speed changes fastest, the replay sits between the shot pack's records (10 µs apart); the timeline draws the sims' finer records (shot sim 0.5 µs, ring-down 5 µs): around the stop peak at 8.4 to 8.5 ms, once late in the power stroke (6.57 ms, string load rising 1.7 N per record), and in the ring-down at about 18.76 ms, where the nock speed falls 2.3 m/s per 10 µs record. The pack itself replays its own 10 µs records within 0.0100 m/s (its manifest's replay_error, bound 0.01). |

| # | quantity | largest difference (Play minus timeline), segment by segment |
|---|---|---|
| E1 | `scalar.string_on_carriage_N` | `latch/ease_off` -0.702 N |
| E2 | `pose.sear.angle_deg` | `latch/close` -0.0626/+0.0937 deg |
| E2 | `pose.trigger.angle_deg` | `latch/close` +2.39 deg |
| E3 | `scalar.latch_t_mm` | `draw/draw` +104 mm; `stow/return_cocked` +103 mm |
| E4 | `pose.trigger.angle_deg` | `return/rest` -0.0813 deg |
| E6 | `force.trigger_finger` | `trigger_pull/trigger_pull` -0.548 N |
| E7 | `pose.trigger.angle_deg` | `launch/launch` -0.0581 deg |
| E9 | `scalar.Tp_N` | `after_shot/after_shot` +1.18 N |
| E9 | `scalar.Ts_N` | `launch/launch` +1.73 N; `after_shot/after_shot` +2.54 N |
| E9 | `scalar.v_nock_mps` | `after_shot/after_shot` +0.102 m/s; `after_shot/ring_down` +0.184 m/s |

These samples are not compared:
- the 2 release samples: the instant of the break, before the shot's clock runs;
- 3 samples of `latch/ease_off`: the lever still on the rear stop, slot friction part-way round. Play's hand is parked at
  the two edges of the friction band, which are the samples on either side;
- the shot samples after 20 ms of ring-down: outside the window the acceptance names.

The walk compares the shot at the timeline's own bolt (250 gr) and EA, read from the page's timeline.

## Sizes re-measured with the release fix (12-23)

After a shot both sides drew the sear 2.6° and the nut 1.8° short of their open stops: the release replay counted from
the latched pose of before CAD-RESYNC-NEXT (`toy_trigger.release_poses`, `release_from_latched`). Fixed at the source, on
both sides; the replay ends at the open rest. Sizes simulated, from the walk; the others did not move.

| # | old | new | why |
|---|---|---|---|
| E4 | nut -1.79°, sear +2.56° | gone | the last pose after the shot is now the open rest |
| E4 | trigger +0.701° | -0.0813° | the same; what is left is the outlines' roller contact against latch_contact's pose |
| E7 | nut -0.126°, sear +0.242°, trigger -1.19° | nut and sear gone, trigger -0.0581° | not Play: the walk's `shotAt(0)` left the replay where the break's frame had put it, 0.042 ms in at 1/400 and 0.167 ms at the 1/100 the test itself selects (there 1.38°, 2.24° and 6.57°); it now draws the replay at the time asked for, and the walk gives the same sizes at both speeds |

Later the same day each shot got its own release, driven by its own string (TIMELINE-GAPS.md, Decisions). No size moved:
E4 -0.0813°, E6 -0.548 N, E7 -0.0581° as before. E7 now shows at two samples instead of one, because the nut stands still
until the string is taut at about 0.28 ms. The timeline has 4 more shot samples (nut and sear move faster), so 265 are compared.

## Marker table

One quiet marker per assumption active in the current state, at its place. Each opens its explanation on click. The
test enumerates the states below and checks the marker set: exactly these markers are shown, and the set equals
`PX2V.toy.assumptions()`. With Play off, the page has no marker, no chip and no card.

| assumption | key | where the marker sits | active when | states in the test |
|---|---|---|---|---|
| virtual hand | `hand` | next to the lever chip (next to the trigger chip when only the trigger is held) | the lever or the trigger is held | half draw held, latch closing held, trigger held, FE on |
| stop not modelled | `stop` | the stop marker in the strip | the lever reached a stop (clamped, energy shown) | let go, on the stow stop |
| unloaded lever | `unloaded` | after the bow chip | not fired and the string held by the brace or the nut (no load on the lever) | rest, on the stow stop, cocked, trigger held/let go, dry fire over |
| latch kinematic rule | `latch_rule` | on the latch chip | not fired and the latch closing (or its reversal marks shown) | latch closing held |
| friction-held band | `friction_band` | after the trigger chip | not fired and the trigger let go inside the band where friction holds it | trigger let go in the band |
| release replay not coupled | `release_replay` | the shot marker | fired (and not blocked) | dry fire running |
| dry-fire settle | `dry_settle` | the end marker | a dry-fire run ended | dry fire over |
| lever-chain stress not direction-true | `lever_chain` | after the bow chip | FE stress on, not fired, the string on the hooks | FE on, half draw held |
| BAL-03 upper estimate | `bal03` | the efficiency row of the HUD | the HUD shows the shot's efficiency | wherever the HUD row is shown (checked against the row's presence) |

## Readouts

`PX2V.toy.readouts()` lists every number Play shows, with its value, unit, provenance, basis and source. It covers the
strip, the lever's gauge, the trigger's gauge, the HUD, the effort legend and the FE legend.

The test reads the DOM of each region in four states (rest, half draw, cocked, trigger pulled) and checks:
- every number on screen has an entry, and each entry's value matches its text;
- every entry has a provenance;
- nothing is labelled measured;
- the word "validated" appears nowhere.

The notes and the card are explanations, not readouts. They are left out of the DOM check.

## Decisions

- **Exception sizes (rework, 12-20).** The first table rounded four sizes below the walk's measured values (5.42 MPa
  for 5.441, 0.0155 % for 0.01555, 1.32 mm for 1.322, 0.362° / 0.164 mm for 0.3636° / 0.1645 mm) and had no row for one
  ring-down sample (0.184 m/s at about 18.8 ms). The walk gives the same 8 values on this branch alone and merged with
  main, bit for bit, so they are not from main's changes. The sizes are now rounded up, and E9 covers the ring-down
  sample: the same cause, checked against the shot pack (the nock speed falls 2.3 m/s per 10 µs record there; the pack
  replays its own records within 0.0100 m/s). No tolerance or check changed.
- **T-port.** No toy pack records a T-port value. The card shows "not recorded in the pack" and names the test that
  checks it (test_toy_lever.py, test_toy_shot.py). It does not type a number into the page.
- **The trigger's invariance.** The trigger pack has no `invariance` key. Its invariance is derived from
  `return_times_ms` (the same outcome for each start angle at 0.8×, 1× and 1.2× inertia, and the band of return
  times). The lever's is read from `invariance`. Both are put in words: held values come from the sims' statics; the
  assumed inertias only change the speed of the motion.
- **Provenance of non-bow numbers.**
  - The physics time per frame: "device timing". It is measured on this device, but it is not one of the build's
    measured inputs, so it is never labelled measured.
  - Limits (hand limit, pull floor and cap): "assumed", with the basis "a requirement, not a bow quantity".
  - Display settings (time factors, bolt, EA): "assumed".
- **Audit badges.** The card says "audited" or "not audited". The word for a physical test is never used in Play.
- **Two live-sample bugs fixed** (found by the walk), in `toy/live_sample.js`:
  - After a cocking and a Reset, the latched bow's Tp (572 N) and draw (140 mm) stayed in the brace sample. `setBow(null)`
    now restores the rest sample's bow scalars.
  - At the rear stop, string_on_carriage read 0 N while the timeline reads 404.5 N. `setLatch` now carries the string
    force onto the carriage while the carriage holds the string.
- **FE or effort switched on with the lever still.** Play redraws only when its state changes, so switching FE stress
  on while the lever stood still left the lever-chain marker hidden (and the live loads unevaluated) until the lever
  moved. The marker test found it. The frame signature in `mode.js` now includes the two switches.
- **The shot replay clock.** `toy.shotAt(t)` now advances the release replay's clock with the shot time, so a shot
  drawn at a time shows the release at that time.
- **The cushions (E5) were left unfixed** here as display work outside this task's scope; PLAY-CUSHIONS (12-21) fixed
  them. Nothing in Play's loads reads them.
- **The hand marker** sits next to the part that is held.
- **`agree_walk.js` lives under `toy/`** as a test-only module. Only the test imports it; it is never loaded by Play
  or the default page.

### Rework 12-20 (Gabriel ~17:10 and ~17:20, through the coordinator)

Checked in a real browser at 1920×1080 with mouse events (a scratch probe, not kept):
- **Shooting.** A plain mouse drag on the trigger fires (break at 3.77° of trigger). The "trigger time 1/2×
  (slowed: frame cap)" seen during clicks is the frame cap on the heavy break frame (the clock slowed for that frame,
  said on the chip), not the setting changing. No change.
- **The lever after a shot.** It was never locked for good: it stayed frozen until the replay ended, and at 1/400
  with slow frames (each counted at most 0.1 s) a 250 gr run took 37 to 50 s of wall time here. Chosen: the lever can be
  grabbed again once the bolt has left (past BAL-03's end, the `end_bal03` event, about 8.6 ms of shot time). The grab
  ends the replay at rest, uncocked (the same `finishShot` as the natural end) and cocks from rest. Alternatives: a
  faster ring-down (changes the replay's time scale, which the shot test pins) or allowing the grab at any time (a
  click to orbit near the lever would cut the shot itself short). Before BAL-03's end the lever stays frozen, as
  TOY-TRIG decided.
- **The sear did not move, in the timeline too.** The 12-17 and 12-20 part maps leave it `animated: false` (the
  contract outline's worst vertex is 0.729 mm off the mesh's Sear+SearRoller, rms 0.26 mm, limit 0.5 mm). Chosen: the
  same "sim angle" display driver the trigger has used since TWIN-UI4-C (`viewer.js` `useDisplayDrivers`): the
  payload's `poses.sear` about the pivot, with the CAD body drawn as exported at the part map's own fitted angle
  (0.2183°). The pose is simulated, the outline is the CAD's, and the tree says so. The proper fix (sear outline
  against the mesh) is for the CAD resync or mesh export, not this task. Measured after the fix: drawn sear angle
  follows the pose (−0.1° during the creep, 36.9° just after the break, 31° at rest).
- **Real time.** A **real time** chip beside the launch time: one click sets the lever, the trigger and the shot to
  1×, a second click restores the factors you had. At 1× a whole 250 gr run (shot, ring-down to 137.9 ms, settle)
  ended about 1 s after the break. Chosen over adding 1× to the launch-time chip's cycle: one click instead of six,
  and `test_toy_shot.py` pins that cycle's length. The launch chip no longer says "slow motion" at 1×.

## Findings for later

- The cushions do not follow the carriage in Play (E5). Fixed by PLAY-CUSHIONS (12-21): Play places them by the timeline's law; E5 removed from the table. Its rounding tie (E10) went with the continuous tangent of TOY-ACC-PER-QUANTITY (12-22).
- After a Reset, the HUD keeps the last shot's rows until the next shot (stale until redrawn). It is not wrong for the
  shot it names, but it outlives that shot.
- Packs record no T-port value. Recording one in each pack's manifest would let the card show it.
