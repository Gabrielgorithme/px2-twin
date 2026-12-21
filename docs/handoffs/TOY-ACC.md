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
- **Finger force on the trigger: at most 0.32 N.** Play uses the trigger's flat statics model. The timeline uses the
  largest-pull model.
- **The seam at the break: 0.36° on the cams at t = 0 of the shot.** Play's release replay hands over to the shot
  replay there.

After the break, Play replays the shot sim's own records and agrees within T-state except where the nock speed
changes fastest: near the stop peak at about 8.4 ms (2.5 N on the string, 0.10 m/s on the nock speed) and at one
ring-down sample at about 18.8 ms (0.18 m/s). The cause is the resolution of the shot pack (records every 10 µs; the
timeline's records are every 0.5 µs, 5 µs in the ring-down).

Play also leaves the cushions where they rest (a Play finding, below). The release frames are not compared: each side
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
`px2_twin/web/3d/toy/agree_walk.js`). The test fails on any difference not covered by a row: its segment, its
quantity, and at most the stated size in that quantity's unit. It also fails on a row no difference uses any more.

T-state is 0.1 % of the quantity's scale over the timeline:
- for loads, the scale is the largest |value|;
- for poses, it is the excursion (largest minus smallest value);
- floors are 0.02 mm, 0.02° and 0.1 N.

| # | segments | quantities | largest | cause |
|---|---|---|---|---|
| E1 | `draw/draw` `latch/close` `latch/pull_away` | `scalar.string_force_N` `scalar.Tp_N` `scalar.Ts_N` `force.hand_on_lever` `scalar.string_on_carriage_N` `scalar.limb_energy_J` `scalar.limb_sigma_MPa` `scalar.limb_strain_pct` `scalar.cam_phi_deg` `scalar.limb_tip_deg` `scalar.draw_mm` `pose.cam_*` `pose.limb_tip_*` | 21.5 N; 2.79 deg; 1.33 mm; 5.45 MPa; 0.0156 %; 0.792 J | The draw phase's hooks curve (Play: the cocking pack's hooks table, the string on the hooks) against the timeline's nut-seat curve (the string at the nut seat). Two different simulated geometries, so the bow sits at a slightly different draw for the same lever angle. String force: 5.6 N at mid draw (3.3 %), 18.6 N near the rear stop (the timeline's gap to the rear stop included). Ts: 21.5 N. Hand: 3.06 N. Cams: 2.79°, 1.26 mm. Limb tips: 0.50°. draw_mm 1.32 mm across the hooks+nut hand-over: Play draws at the hand-over's Tp; the timeline uses the TWIN-SNAP held drawing. |
| E2 | `latch/close` | `pose.sear.angle_deg` `pose.trigger.angle_deg` | 0.126 deg | The sear and trigger between latch_contact's frames while the sear lifts over the nut: the timeline interpolates between its frames, Play evaluates the latch table at its own travel. Size re-measured 12-21 (PLAY-CUSHIONS walk) after TRIG-INSERT rebuilt the trigger outline from CAD and re-ran the trigger and latch tables; was 0.0937 deg. |
| E3 | `draw/draw` `stow/return_cocked` | `scalar.latch_t_mm` | 104 mm | Display convention: the timeline clamps the latch travel at its 40 mm window; Play reports the travel itself (up to 143 mm). The same quantity, not clamped in Play. |
| E4 | `return/rest` | `pose.nut.angle_deg` `pose.trigger.angle_deg` | 12.8 deg | The timeline's return loop sweeps nut and trigger back to their start over the rest samples; Play's rest state shows them at rest. |
| E6 | `trigger_pull/trigger_pull` | `force.trigger_finger` | 0.339 N | Different trigger pull models: the timeline shows the largest-pull model, Play's finger uses the trigger pack's statics_flat model (play_model). Size re-measured 12-21 (PLAY-CUSHIONS walk) after TRIG-INSERT rebuilt the trigger outline from CAD and re-ran the trigger and latch tables; was 0.32 N. |
| E7 | `launch/launch` `after_shot/after_shot` `after_shot/ring_down` | `pose.nut.angle_deg` `pose.sear.angle_deg` `pose.trigger.angle_deg` | 33.2 deg | After the break the latch is drawn by different models: Play by TRIG-STOPS' release replay with the live trigger, the timeline by latch_contact's release frames. |
| E8 | `launch/launch` | `pose.cam_*` `pose.limb_tip_*` | 0.398 deg; 0.180 mm | The release seam at the shot's t = 0: Play hands its release replay over to the shot replay there; the timeline starts at the shot sim's first record. Size re-measured 12-21 (PLAY-CUSHIONS walk) after TRIG-INSERT rebuilt the trigger outline from CAD and re-ran the trigger and latch tables; was 0.364 deg; 0.165 mm. |
| E9 | `after_shot/after_shot` `after_shot/ring_down` | `scalar.Tp_N` `scalar.Ts_N` `scalar.v_nock_mps` | 2.54 N; 0.184 m/s | Where the nock speed changes fastest, the replay sits between the shot pack's records (10 µs apart); the timeline draws the sims' finer records (shot sim 0.5 µs, ring-down 5 µs). Around the stop peak at 8.4 to 8.5 ms: 2.54 N, 0.102 m/s. In the ring-down at about 18.76 ms, where the nock speed falls 2.3 m/s per 10 µs record: 0.184 m/s. The pack itself replays its own 10 µs records within 0.0100 m/s (its manifest's replay_error, bound 0.01). |
| E10 | `catch/unstow` `stow/tilt` | `pose.cushion_closer.angle_deg` | 0.249 deg | PLAY-CUSHIONS (12-21): not a Play-vs-timeline difference but a tie inside the timeline's own law. The timeline's stow samples put the closer rod on a vertex of stow_kinematics' closer-rod path (vertex 83, 3.6e-7 mm off), where `cycle_smooth.cushion_poses`' nearest segment is a tie between the two neighbouring segments; rounding noise picks one (the timeline itself gives -2.150 deg at sample 24 and -2.231 deg at the same pose at 168). Play's carriage, 2e-5 mm and 1.3e-4 deg from the timeline's, picks the other: 0.0810 deg seen. The size is the law's largest turn between neighbouring path segments, 0.249 deg (median 0.156). Removed when the law's tangent is made continuous at the vertices. |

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
- **The cushions (E5) are left unfixed** and listed as an exception. Moving them is display work outside this task's
  scope. Nothing in Play's loads reads them.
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

- The cushions do not follow the carriage in Play (E5). Fixed by PLAY-CUSHIONS (12-21): Play places them by the timeline's law; E5 removed from the table.
- After a Reset, the HUD keeps the last shot's rows until the next shot (stale until redrawn). It is not wrong for the
  shot it names, but it outlives that shot.
- Packs record no T-port value. Recording one in each pack's manifest would let the card show it.
