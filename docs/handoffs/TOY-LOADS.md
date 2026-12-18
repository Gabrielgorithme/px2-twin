# TOY-LOADS: Play mode, the effort colours follow what you hold

## In plain words

In Play, the stress colours now follow the bow as you play with it. Pull the lever and the limbs, cams, midarm,
slider and lever plate change colour with the draw; let go and the colours follow the snap-back; cock it and the nut,
sear and trigger parts light up with the latch's loads; pull the trigger and they follow the creep; fire and the cams,
limbs and axles follow the shot as it is replayed. The Effort list, the part tree's "u 0.80" tags and the part panel's
rows follow too, with the two modes "now (live)" and "peak since reset" (Reset, Half draw, Cocked or Ready start a new
peak).

Nothing new is invented in the page: it takes the very rows the server already sends (each part's factor, exponent and
limit) and applies them to the loads Play holds, u = k × |load|^n / limit. Fed the loads of the timeline, the page's
arithmetic gives the server's numbers at every sample of p2_sized, p2_pick_strbal and p2_sized's dry fire (to 1e-9;
the measured differences are in the table below).

Where a model does not give a load, the part is grey ("no value here"), never zero. When you let the lever go, the
lever model is a one-number model: it does not compute the force in the midarm, the slots or on the lever plate, so
those parts go grey during the snap-back. The bow's loads during the snap-back are the sims' static values at that
draw (the reduced model keeps the bow's shape slaved to the draw): they are shown, with a small ≈ that explains this
when clicked. While your hand holds the lever, the midarm and slot forces are the sims' statics at that draw (≈ too);
your hand force itself is live.

Timeline mode is untouched.

## What was built

- `px2_twin/web/3d/toy/loads.js` (new, no DOM): the port of the server's row formula and effort block
  (`effort/model.py` `row_value`, `effort_timeline.py` `sample_loads` / `_evaluate` / `_row_values`); the contact-state
  gating (`ROW_GROUPS`, `applies`, `stateOfSample`, `playState`); Play's load rules (`PLAY_LOADS`, `LoadVector`,
  `putBowRow`); the peak since reset (`LivePeaks`, with the shot's run maxima as the server's point result).
- `px2_twin/web/3d/effort.js`: `setLive(block)`, one entry point that takes a block in the server block's own shape; the
  colours, legend, tree tags and panel are the same code. With no live block (timeline mode) every path is as before.
  The ≈ marker (`markHtml`, click to open its reason) appears only on a live value fed by a stand-in.
- `px2_twin/web/3d/viewer.js`: `liveEffort(block)` handed to Play (not on `PX2V`), the live serial in the legend and
  panel signatures, the ≈ click.
- `px2_twin/web/3d/toy/mode.js`: `liveLoads()` in the drawn frame (only while the effort colours are on): builds the
  loads, the contact state, evaluates, keeps the peak; the block is drawn at the read-out tick (10 Hz, no DOM write
  between ticks). `toy.effort()` for the tests. Reset clears the peak; leaving Play hands the timeline's block back.
- `px2_twin/web/3d/test_toy_loads.py` (new).

## Acceptance 1: the page's evaluation equals the server's effort block at every sample

RESULTS_1

## Acceptance 2: which rows apply, from the contact state

Each row's validity, as the server placed it (`rows[i].phases`, from `PHASE_MAP`), is one of five contact conditions
(`loads.js ROW_GROUPS`; a new placement with no condition throws, as `PHASE_MAP` does):

| Row group (server phases) | Rows | Applies when (contact state) |
|---|---|---|
| always (all nine phases) | 35: Tp, Ts, axle, clamp, limb strain | every state |
| cocking (draw, latch) | 20: hook, hand, midarm, slot front, slot rear | `holder` is hooks or hooks+nut, or `inWindow`; never with holder `free` |
| latched (latch, stow, trigger_pull, release) | 11: N_ns, nut_string | not `shot`, and (`inWindow` or `nutHolds`) |
| trigger (trigger_pull, release) | 4: N_st | not `shot`, `nutHolds` and `pulled` |
| never (none) | 5: cases rows, slider_beam and rear_pin point rows | no state (named design cases and point results only) |

The contact state, read the same way from a timeline sample (`stateOfSample`) and from Play's models (`playState`):

| Field | Timeline sample | Play |
|---|---|---|
| `holder` brace / hooks / hooks+nut / nut / free | `string_holder` (carriage -> hooks; with `string_handover_phase` carriage+nut -> hooks+nut) | latch model's holder; `free` from the break on (not when blocked) |
| `inWindow`: the carriage inside latch_contact's travel window | `latch_t_mm < W` | latch travel `t < W` (never after the break) |
| `nutHolds`: the nut holds the string or has just let it go | holder nut or free | holder nut with the sear in, or after the break |
| `pulled`: the trigger off its rest | trigger pose (latch angle = - contract angle) > 0, or a finger force | trigger held, or its angle > 0 |
| `shot`: the shot sim's clock runs | `time_s` present | the shot replay in run or settle |
| `dry` | shot without `bolt_gr` | the run is the dry fire's |

`W` is latch_contact's travel window, read from the latched sample Play already holds (the build's last stow sample:
its `latch_t_mm`, W = WINDOW_MM mm on both builds). The server places its latch rows on latch_contact's frames, and
those frames run from W to the rear stop and back. The latch's parts themselves move only in the last 8 mm (toy_latch
`NEAR_MM`): between 8 mm and W the rows this selects have no load, so they read "no value here" (why "load").

States met on the timelines (every sample's state against its phase; the gating test found no difference):

STATE_TABLE

## Acceptance 3 and 4: Play, what is fed to the rows, regime by regime

own = the model's own output; ≈ = a quasi-static stand-in, marked (click: the reason); none = the model gives no such
load, so the row has no value ("no value here", grey, never zero). Generated from `loads.js PLAY_LOADS`.

PLAY_TABLE

Checked in Play on p2_sized (test_toy_loads.py), at rest, lever held at half draw, lever in free flight (snap-back),
cocked, trigger held at 2°, shot running (250 gr) and after the run, in both modes: every part's colour, tree tag and
legend value equals the live block; parts with no value are the no-value grey, parts with no row "no model"; the live
rows equal `px2_twin.effort.row_value` on the loads the page holds (1e-9); the loads fed are exactly those of the
table above.

PLAY_RESULTS

## Decisions

1. **Gating by contact groups, not by phase.** The rows' own placements (their `phases`) are mapped once to five
   contact conditions, and a state picks rows by condition. Alternative: map Play's state to a phase name and reuse
   `phases` directly; rejected by the acceptance line and because Play has states the timeline never visits
   (hand-over held midway, trigger held while cocking).
2. **The latch window W is latch_contact's travel window (40 mm here), not the 8 mm where the latch parts move.** It is
   what the server's rows are placed on, so the selection matches the server's at every sample; the price is that a
   row of the latch or cocking groups between 8 mm and W reads "no value here (load)" instead of "(phase)". Same
   colour either way.
3. **Lever in free flight: midarm, slots and the lever plate (hand force) get no value.** The 1-DOF lever model gives
   no internal midarm or slot force, and with the hand off the lever plate's bending is no longer the hand's (feeding
   hand = 0 would claim an unloaded plate). Alternative: the statics values, marked; rejected because during a 30 ms
   snap-back with the lever chain's inertia the statics value is not a bound in either direction.
4. **Bow loads in free flight are the statics at the draw, marked ≈.** The reduced lever model slaves the bow to the
   draw (TOY-LEVER-REF), so the limb strain is that shape's and Tp, Ts, axle, clamp and hook are the static values at
   that draw; the bow's inertia is lumped at the hooks, so the dynamic tensions are not computed. Shown with the
   marker rather than grey so the bow does not go blank during every snap-back; the marker says why.
5. **Lever held: hand force live, midarm and slot forces statics marked ≈**, in the friction sense of the motion (pull
   when drawing, return when going back; when still, the sense whose static hand force is nearer the live one).
6. **Trigger: N_ns and N_st are the trigger model's own** (its nut and sear are massless, so these contact loads are
   the statics at the angle in the motion's friction sense); when the trigger is still off its rest, the pull-sense
   bound is shown and marked ≈ (static friction is anywhere in its band); at rest on its stop, the latched sample's
   own latch_contact values (the timeline's, unmarked).
7. **Shot: Tp, Ts, axle (pin_N), clamp and limb strain from the replay; the run maxima folded into the peak once the
   replay passes them** (the server's point result, so the peak since reset is the sim's own peak and not a 1/60 s
   frame's). During a dry fire's display settle nothing is fed (the model ends there).
8. **Everything at the read-out tick (10 Hz).** Loads are evaluated and the peak kept on every drawn frame; colours,
   tags, list and panel are written at the 10 Hz tick, so TOY-PERF's "no DOM mutation outside the tick" holds. With
   the effort colours off nothing is evaluated (and no peak is kept).
9. **No new always-visible text.** The ≈ is a small marker; its reason opens on click (Gabriel 12-13).
