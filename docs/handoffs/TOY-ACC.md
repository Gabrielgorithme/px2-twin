# TOY-ACC: Play's accuracy, shown behind a click, and the proof that Play agrees with the timeline

## In plain words

Play is close to the full sims wherever it holds the same thing as the timeline. The test walks Play through the
whole cycle and stops at every timeline sample it can reach: 247 samples (all but the 9 release samples and the ring-down after 20 ms), 15 714 values side by side.
Most values agree within T-state (0.1 % of the quantity's range). Where they don't, the table below says how much and
why. The numbers that matter:

- **String force while you draw: 5.6 N on 172 N (3.3 %) at mid draw, up to 18.6 N near the rear stop.** Play draws
  the bow on the hooks curve (the cocking table: where the string sits on the hooks). The timeline draws it on the
  nut-seat curve (where the nut will hold it). Both are simulated. The difference is a different geometry, not an
  error of either one.
- **Hand force on the lever: at most 3.1 N** (same cause).
- **Finger force on the trigger: at most 0.339 N.** Play uses the trigger's flat statics model. The timeline uses the
  largest-pull model.
- **The seam at the break: 0.398° on the cams at t = 0 of the shot.** Play's release replay hands over to the shot
  replay there.

After the break, Play replays the shot sim's own records and agrees within T-state except where the nock speed
changes fastest: near the stop peak at about 8.4 ms (2.5 N on the string, 0.10 m/s on the nock speed) and at one
ring-down sample at about 18.8 ms (0.18 m/s). The cause is the resolution of the shot pack (records every 10 µs; the
timeline's records are every 0.5 µs, 5 µs in the ring-down).

The three cushions follow the carriage within T-state (PLAY-CUSHIONS, TOY-ACC-PER-QUANTITY). The release frames are not compared: each side
uses a different model of the nut and sear opening.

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
| E1 | The draw phase's hooks curve (Play: the cocking pack's hooks table, the string on the hooks) against the timeline's nut-seat curve (the string at the nut seat). Two different simulated geometries, so the bow sits at a slightly different draw for the same lever angle. Near the rear stop the timeline's gap to the rear stop is included. draw_mm across the hooks+nut hand-over: Play draws at the hand-over's Tp; the timeline uses the TWIN-SNAP held drawing. |
| E2 | The sear and trigger between latch_contact's frames while the sear lifts over the nut: the timeline interpolates between its frames, Play evaluates the latch table at its own travel. |
| E3 | Display convention: the timeline clamps the latch travel at its 40 mm window; Play reports the travel itself (up to 143 mm). The same quantity, not clamped in Play. |
| E4 | The timeline's return loop sweeps the nut back to its start over the rest samples; Play's rest state shows it at rest. |
| E6 | Different trigger pull models: the timeline shows the largest-pull model, Play's finger uses the trigger pack's statics_flat model (play_model). |
| E7 | After the break the latch is drawn by different models: Play by TRIG-STOPS' release replay with the live trigger, the timeline by latch_contact's release frames. |
| E8 | The release seam at the shot's t = 0: Play hands its release replay over to the shot replay there; the timeline starts at the shot sim's first record. |
| E9 | Where the nock speed changes fastest, the replay sits between the shot pack's records (10 µs apart); the timeline draws the sims' finer records (shot sim 0.5 µs, ring-down 5 µs): around the stop peak at 8.4 to 8.5 ms, and in the ring-down at about 18.76 ms, where the nock speed falls 2.3 m/s per 10 µs record. The pack itself replays its own 10 µs records within 0.0100 m/s (its manifest's replay_error, bound 0.01). |

| # | quantity | largest difference (Play minus timeline), segment by segment |
|---|---|---|
| E1 | `force.hand_on_lever` | `draw/draw` -0.469/+2.65 N; `latch/close` +3.07 N |
| E1 | `pose.cam_left.angle_deg` | `draw/draw` -0.967 deg; `latch/close` -2.79 deg; `latch/pull_away` -2.79 deg |
| E1 | `pose.cam_left.origin_B.x` | `draw/draw` +0.0544 mm; `latch/close` +0.0960 mm |
| E1 | `pose.cam_left.origin_B.y` | `draw/draw` -0.416 mm; `latch/close` -1.26 mm; `latch/pull_away` -1.26 mm |
| E1 | `pose.cam_right.angle_deg` | `draw/draw` +0.967 deg; `latch/close` +2.79 deg; `latch/pull_away` +2.79 deg |
| E1 | `pose.cam_right.origin_B.x` | `draw/draw` +0.0544 mm; `latch/close` +0.0960 mm |
| E1 | `pose.cam_right.origin_B.y` | `draw/draw` +0.416 mm; `latch/close` +1.26 mm; `latch/pull_away` +1.26 mm |
| E1 | `pose.limb_tip_left.angle_deg` | `draw/draw` -0.160 deg; `latch/close` -0.503 deg; `latch/pull_away` -0.504 deg |
| E1 | `pose.limb_tip_left.origin_B.x` | `draw/draw` +0.0351 mm; `latch/close` -0.0440/+0.0522 mm; `latch/pull_away` -0.0440 mm |
| E1 | `pose.limb_tip_left.origin_B.y` | `draw/draw` -0.391 mm; `latch/close` -1.17 mm; `latch/pull_away` -1.17 mm |
| E1 | `pose.limb_tip_right.angle_deg` | `draw/draw` +0.160 deg; `latch/close` +0.503 deg; `latch/pull_away` +0.504 deg |
| E1 | `pose.limb_tip_right.origin_B.x` | `draw/draw` +0.0351 mm; `latch/close` -0.0440/+0.0522 mm; `latch/pull_away` -0.0440 mm |
| E1 | `pose.limb_tip_right.origin_B.y` | `draw/draw` +0.391 mm; `latch/close` +1.17 mm; `latch/pull_away` +1.17 mm |
| E1 | `scalar.Tp_N` | `draw/draw` +2.19 N; `latch/close` +7.90 N; `latch/pull_away` +7.93 N |
| E1 | `scalar.Ts_N` | `draw/draw` +6.04 N; `latch/close` +21.4 N; `latch/pull_away` +21.5 N |
| E1 | `scalar.cam_phi_deg` | `draw/draw` -0.967 deg; `latch/close` -2.79 deg; `latch/pull_away` -2.79 deg |
| E1 | `scalar.draw_mm` | `latch/close` +0.719 mm; `latch/pull_away` -1.30/+0.719 mm |
| E1 | `scalar.limb_energy_J` | `draw/draw` +0.159 J; `latch/close` +0.790 J; `latch/pull_away` +0.792 J |
| E1 | `scalar.limb_sigma_MPa` | `draw/draw` +1.89 MPa; `latch/close` +5.45 MPa; `latch/pull_away` +5.29 MPa |
| E1 | `scalar.limb_strain_pct` | `draw/draw` +0.00539 %; `latch/close` +0.0156 %; `latch/pull_away` +0.0151 % |
| E1 | `scalar.limb_tip_deg` | `draw/draw` -0.160 deg; `latch/close` -0.503 deg; `latch/pull_away` -0.504 deg |
| E1 | `scalar.string_force_N` | `draw/draw` +5.65 N; `latch/close` +18.5 N; `latch/pull_away` +18.6 N |
| E1 | `scalar.string_on_carriage_N` | `latch/pull_away` -0.702 N |
| E2 | `pose.sear.angle_deg` | `latch/close` -0.0626/+0.0937 deg |
| E2 | `pose.trigger.angle_deg` | `latch/close` -0.126/+0.0213 deg |
| E3 | `scalar.latch_t_mm` | `draw/draw` +104 mm; `stow/return_cocked` +103 mm |
| E4 | `pose.nut.angle_deg` | `return/rest` -12.8 deg |
| E6 | `force.trigger_finger` | `trigger_pull/trigger_pull` -0.339 N |
| E7 | `pose.nut.angle_deg` | `after_shot/after_shot` -18.5 deg; `after_shot/ring_down` -18.5 deg; `launch/launch` -18.5/+33.1 deg |
| E7 | `pose.sear.angle_deg` | `after_shot/after_shot` +0.556 deg; `after_shot/ring_down` +0.556 deg; `launch/launch` -30.7/+7.30 deg |
| E7 | `pose.trigger.angle_deg` | `after_shot/after_shot` +0.296 deg; `after_shot/ring_down` +0.296 deg; `launch/launch` -0.717/+13.7 deg |
| E8 | `pose.cam_left.angle_deg` | `launch/launch` +0.398 deg |
| E8 | `pose.cam_left.origin_B.y` | `launch/launch` +0.180 mm |
| E8 | `pose.cam_right.angle_deg` | `launch/launch` -0.398 deg |
| E8 | `pose.cam_right.origin_B.y` | `launch/launch` -0.180 mm |
| E8 | `pose.limb_tip_left.angle_deg` | `launch/launch` +0.0735 deg |
| E8 | `pose.limb_tip_left.origin_B.y` | `launch/launch` +0.164 mm |
| E8 | `pose.limb_tip_right.angle_deg` | `launch/launch` -0.0735 deg |
| E8 | `pose.limb_tip_right.origin_B.y` | `launch/launch` -0.164 mm |
| E9 | `scalar.Tp_N` | `after_shot/after_shot` +1.18 N |
| E9 | `scalar.Ts_N` | `after_shot/after_shot` +2.54 N |
| E9 | `scalar.v_nock_mps` | `after_shot/after_shot` +0.102 m/s; `after_shot/ring_down` +0.184 m/s |

These samples are not compared:
- the 9 release samples: a different model on each side, as in E7;
- the shot samples after 20 ms of ring-down: outside the window the acceptance names.

The walk compares the shot at the timeline's own bolt (250 gr) and EA, read from the page's timeline.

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
