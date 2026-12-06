# TWIN-SMOOTH: no jumps between stages, the bolt on the rail before the shot and in flight after it

Frame B, mm, deg, ms. Twin build `p2_pick`, string EA 300 kN (assumed), the 3D view's request (n 241, shapes,
ring-down). Nothing here is physics: it decides what is **drawn** where two models meet, and marks it. No picture:
every check below is a number read from the answer the viewer plays.

## Plain summary (for Gabriel)

- The cycle now plays through without snaps at the stage changes. Before, the viewer only blended the drawing inside
  one stage, so every stage change was drawn as an instant snap (67 snaps or too-fast steps of more than 0.5 mm with a
  bolt); now 0.
- The big one was at the shot: the latch sim lets the string ride forward 14.3 mm as the nut opens (slowly, without
  time), then the shot sim starts the same stroke again from the latched position, so the string jumped back 14.6 mm
  and the cams 19.7 deg. Now the string, cams and limbs stay at the latched position while the sear breaks and the nut
  opens, and the shot starts from there. The last few tenths of a millimetre where the two models disagree are blended
  over the end of the release and marked.
- The ring-down was drawn from 10 samples 17 ms apart, which turned the string's bouncing into a slow, wrong slide (up
  to 47 mm away from the simulated nock). It now uses the simulation's own samples, within 1 mm of them.
- The bolt is on the rail, nocked, from the moment the carriage has tilted out of its way in the stow, through the
  trigger pull, and it keeps flying after it leaves, at the simulated speed, to 6.9 m in front of the crossbow at the
  end of the ring-down.
- Left as is (inside one stage, not a stage change): the string's hand-over to the nut (TWIN-SNAP's task) and the
  trigger snapping 8.3 deg between two frames of the latch sim when the sear breaks (a real fast event of that sim).

## 1. The checker: `tools/twin_motion_check.py`

How-to in its docstring. It reads the answer of `POST /api/twin/timeline` the viewer plays (computed in-process through
`px2_twin.twin.service`, or `--payload file.json`) and moves, per sample, exactly what the viewer moves:

- every rigid part of the part map (lever, midarm, carriage, nut, sear, trigger, cams, limb tips): the 8 corners of its
  CAD bounding box moved by `pose o cad_pose^-1` (animate.js `deltaMatrix`), held where the sample has no pose (the
  animator's hold);
- every shape (string halves, cables, the four limbs): the polyline resampled to 16 points by arc length;
- the bolt: its pose origin; where it appears and disappears is listed apart (not a jump).

The step of an item between two consecutive samples (the last one is the loop back to sample 0) is the largest point
displacement. Its drawn speed is step / display time: physical time x 400 (shot.js default slow motion) in the timed
shot, u step / 0.05 per s (playback.js) elsewhere; a step the viewer does not blend is a snap (display time 0).

**Threshold (stated):** a jump is a step of more than **0.5 mm** (about a pixel on the whole-crossbow view) that is a
snap, or is drawn more than **3x** faster than the fastest of the four steps of the same item around it (two before,
two after). Two neighbours on each side so that a bounce whose turning point falls between two samples (the ring-down:
fast straight runs, sharp reversals) is not called a jump. Jumps are counted at stage changes (two segments, or the
loop back) and inside a segment. About 10 lines are printed; the full table (every item, every step: step, neighbour
steps, display time, speed ratio, boundary, snap, blend window) goes to `audit_out/twin_motion/<build>_<shot>.json`.

Tests: `tests/test_twin_motion_check.py` (synthetic timelines with known motion: smooth = no jump, an injected step
found with its boundary, the loop back a snap, a bounce not a jump, bolt presence listed; the display layer's
polyline blend exact at both ends; the thinning within its tolerance). `px2_twin/web/3d/test_motion.py` runs the
checker on the live answers (250 gr and dry fire), checks the default answer is unchanged without the request, and
runs the in-page self-test `?build=p2_pick&selftest=smooth` (the page plays the smooth answer, the bolt drawn at the
payload's pose in the trigger pull and at the end of the ring-down and not in the draw, the drawing blended halfway
across release -> launch).

## 2. Before / after (the checker's printed summary)

Before = the answer as it was with the viewer as it was (blend inside one segment only). After = `"smooth": true`
with the new viewer.

```
--- before, 250 gr
twin motion check: p2_pick 250.0 gr EA 300.0 kN, 241 samples x 21 items; jump = step > 0.5 mm and (snap or > 3x the speed of the 2+2 steps around it)
jumps at stage changes: 67; inside a segment: 11 (items x steps)
  draw.draw -> latch.close: 15 items, worst lever 10.89 mm (sample 91, snap)
  launch.launch -> after_shot.after_shot: 13 items, worst string_primary_left 26.83 mm (sample 227, snap)
  release.release -> launch.launch: 12 items, worst cam_left 19.64 mm (sample 215, snap)
  after_shot.after_shot -> after_shot.ring_down: 12 items, worst string_primary_left 41.76 mm (sample 230, snap)
  ... 9 more boundaries in the table
bolt drawn: 15 samples, from launch.launch (sample 216) to after_shot.after_shot (sample 230), contiguous, last at x -30 mm
marked blend windows: 0 samples
--- after, 250 gr
twin motion check: p2_pick 250.0 gr EA 300.0 kN, 372 samples x 21 items; jump = step > 0.5 mm and (snap or > 3x the speed of the 2+2 steps around it)
jumps at stage changes: 0; inside a segment: 3 (items x steps)
  inside latch.pull_away: 2 items, worst string_primary_left 6.99 mm (sample 126, x26.436)
  inside release.release: 1 items, worst trigger 11.59 mm (sample 207, x22.648)
bolt drawn: 205 samples, from stow.tilt (sample 167) to after_shot.ring_down (sample 371), contiguous, last at x 6889 mm
marked blend windows: 9 samples (release, rest)
--- before, dry fire
jumps at stage changes: 58; inside a segment: 3 (items x steps)
  draw.draw -> latch.close: 15 items, worst lever 10.89 mm (sample 91, snap)
  release.release -> launch.launch: 12 items, worst cam_left 19.64 mm (sample 215, snap)
  launch.launch -> after_shot.ring_down: 12 items, worst string_primary_left 46.52 mm (sample 227, snap)
  loop back (after_shot.ring_down -> return.rest): 7 items, worst string_primary_left 15.00 mm (sample 240, snap)
--- after, dry fire (250 samples)
jumps at stage changes: 0; inside a segment: 3 (items x steps)   (the same two as with a bolt)
marked blend windows: 9 samples (release, rest)
--- after, 154 gr (375 samples)
jumps at stage changes: 0; inside a segment: 7 (4 in the ring-down, worst limb 2.25 mm at x3.03, the bounce of the
  sim itself; plus the same two)
bolt drawn: 208 samples, from stow.tilt to after_shot.ring_down, contiguous, last at x 7417 mm
```

Where the 67 went (250 gr): the old answer played by the new viewer (blend across stage changes) leaves 15: the
release -> launch replay (12 items, cam 19.6 mm at x7.9) and the loop back (nut 3.1 mm, string 0.55 mm, snaps). The
display layer removes those. Largest speed ratio left at any stage change: 1.10 (after_shot -> ring_down, cam
0.61 mm), against 3.

**Sensitivity of the verdict to the threshold (checked):** 0.25 / 0.5 / 1.0 mm at 3x, and 0.5 mm at 2x: 0 jumps at
stage changes in all three answers (250 gr, 154 gr, dry fire); only the inside-segment count moves (3 to 5 at 250 gr,
7 to 13 at 154 gr, all in the ring-down bounce at 2x).

**Ring-down drawn vs simulated (250 gr):** the nock x drawn between samples (straight line) against shot_dynamics'
native 50/200 us samples: worst **47.1 mm** off before (10 ring-down samples, 17.5 ms apart; the nock bounces with a
half-period of 3 to 6 ms), **1.0 mm** after (simulated track, drawn).

## 3. What changed

**Viewer (`cycle.js` frameAtV1, `playback.js` blendFrame):** the drawing is blended between any two consecutive samples,
across a stage change too (numbers stay the nearest sample's, as before). Two polylines with different point counts
(the string changing holder) are blended on the union of their arc-length breakpoints, so each keeps its own vertices
at its end. The loop back (u 1 -> 0) is not blended here; the answer closes it (below). The 3D view asks for the smooth
answer (`TWIN_SMOOTH`, sent by `loadTwinTimeline` and the self-tests' reference requests); `TWIN_REQUEST` is unchanged.

**Answer (`"smooth": true`, `px2_twin/core/cycle_smooth.py` + hooks in `cycle_adapters.py`, service, API):** opt-in, so
every other answer is byte for byte as before (the pre-launch reference hash and every contract test run on the
default). Contract kept at 1.2.0 (scalar and request only; `docs/core/cycle_contract.md`, section TWIN-SMOOTH).

| where | what is drawn | marked |
|---|---|---|
| release, nut not yet free | latch_contact's nut, sear, trigger (unchanged); string, cams, limbs, their scalars and draw_force forces held at the latched state (first release frame) | basis held; note naming latch_contact's own string x of that frame |
| release, from latch_contact's free frame to its end | the same drawing blended (smoothstep) from draw_force's latched state to shot_dynamics' t = 0 state | scalar `blend_window` (weight), basis adapter, note; seam release -> launch `kind: "blended"` |
| stow.tilt (once the carriage clears the shaft) through release | bolt pose: nock end at the string point, along +X | basis adapter / held, source says "placed, not simulated" |
| launch, after_shot | unchanged (shot_dynamics) | |
| ring-down | shot_dynamics' ring-down samples added, thinned to 1 mm; the bolt at the run's own `bolt_x_B` (was `missing`) | ring-down's own marks (past audited end) |
| return.rest (loop back) | blended from the last shot sample to the rest state over the dwell | `blend_window`, basis adapter; seam into return.rest `kind: "blended"` |

**Real mismatches blended, listed (two models, not bookkeeping):**

1. **release -> launch (250 gr):** draw_force's static latched state vs shot_dynamics at t = 0: string / bolt x
   -0.268 mm (latch_contact's latched x -182.867 vs the build definition's -183.135, used by the shot), cam angle
   -0.89 deg, cam axle y -0.36 mm, limb tip y -0.26 mm, tip angle -0.14 deg; same nock z 24.952. Cause: two models of
   the same latched bow (draw_force solves on its own kink basis at latch_contact's x; shot_dynamics starts from its own
   latched x). Window: latch_contact frame where the string is free to the end of release, 4 samples at n 241
   (u 0.8833 to 0.8958, about 0.3 s at 1x). Bow energy seam drops from 4.385 J (the replayed travel) to 0.215 J.
2. **loop back:** the last shot sample (limb tip and nock at 0.4 % and 5 % of their first swing, string z 24.952 from the nut's
   seat) vs the rest state (string z 25.5 from the carriage seat, nut at latch_contact's start angle): nut 12.7 deg
   (fired, open -> start of the latch frames), string z 0.548 mm, cams 0.01 deg. No sim covers the reset between two
   shots. In the dry fire the shot ends at the model's valid end mid-stop (beta -5.9 mm, TWIN-RING), so the blend
   carries the bow from there to rest over the dwell: display only, marked, the open finding DRY-PAST unchanged.

**Small mismatches not fixed, because they are not jumps once blended:** draw -> latch.close (string x 0.879 mm,
z -0.687 mm, cam 0.97 deg: carriage_statics' seat = rear pin + hx vs latch_contact's own string point); the step there
is 3.0 mm in a draw that moves 1.7 to 4.4 mm per sample (ratio 0.88). Still listed as seams.

**Inside a segment, left:** latch.pull_away, string 6.99 mm in one step (the hand-over from the carriage to the nut:
TWIN-SNAP, queued, owns that drawing); release, trigger 11.6 mm at its far corner: latch_contact's own frames 6 -> 9
(the sear breaks, the trigger turns 3.7 -> 17.4 deg in three frames out of 51; a fast event with no time in that sim),
drawn blended over one sample (0.08 s at 1x).

## Decisions

1. **Display layer opt-in on the API, on in the viewer** (`"smooth": true`). Alternatives: change the default answer
   (breaks the pre-launch reference hash and the contract tests that pin the default, which may not be edited), or do
   it all in JavaScript (the checker could then only see it through a browser). Chosen because it keeps every earlier
   answer byte for byte, like TWIN-RING, and puts the marks in the data the checker and the auditor read.
2. **Release drawn at the latched state, not as latch_contact's string travel.** Alternatives: keep the travel and
   blend it back to the shot's start (the string would visibly go forward 14 mm, then back), or start the shot at
   the free frame (would change shot_dynamics' samples). Chosen: the travel is the same stroke the shot sim plays in
   time from rest (TWIN-CHK's own note on that seam: "show release as the nut opening, launch as the stroke from rest");
   nothing is recomputed, latch_contact's string x of each frame is kept in its note.
3. **Blend window = from latch_contact's free frame to the end of release**, smoothstep weight. Alternatives: blend in
   the first launch samples (would overwrite simulated samples), or a fixed number of samples. Chosen: the window
   starts where the latch no longer holds the string, so no held-by-nut drawing is altered, and it leaves launch as
   simulated.
4. **Loop back closed in the rest dwell** (u 0 to 0.02), not across the u 1 -> 0 wrap in the viewer. The rest segment is
   a dwell with no motion of its own, so blending there alters no simulated sample; the cost is that u 0 shows the end
   of the previous shot (nut open, bow settled), which is what the cycle loops from.
5. **Bolt on the rail from the first stow.tilt sample where `carriage_to_string_clearance_mm` >= 2.5 mm** (the Ø5 shaft
   radius, BAL-08, assumed): the carriage returns along the slots at the string's height and then tilts away; drawing
   the bolt earlier would draw it through the carriage. That is sample 167 of 372 (stow.tilt progress 0.16,
   clearance 3.5 mm). Alternative: from the start of the stow (clash drawn) or from the trigger pull (seen later than
   Gabriel asked).
6. **Bolt after it leaves: the ring-down run's own `bolt_x_B`** (shot_dynamics: the free bolt keeps the model's rail
   friction, 41.22 -> 40.89 m/s over 137 ms), at the nock's z, no gravity or drag added. Gravity would drop it 2.9 mm
   by 1 m from the crossbow (24 ms), invisible on the view; adding it would be motion no sim computes. It is drawn to
   the end of the after-shot (x 6.9 m at t = 177 ms after release, `time_s` of the last ring-down sample); "follow the bolt" (opt-in camera) will follow it that far.
7. **Ring-down sampled from the sim's own samples, thinned to 1 mm** (straight line between kept samples within 1 mm of
   every native sample on nock x/z, beta, cam and tip angle x 40 mm). Alternatives: more uniform samples (n up, every
   payload bigger) or a larger u share for the ring-down (moves the u of every sample before it, breaks TWIN-RING's
   rule). Cost: 372 samples instead of 241 with a bolt (answer 7.2 MB raw instead of 5.0 MB); at 0.5 mm it would be
   about 184 ring-down samples instead of 124.
8. **Threshold 0.5 mm and 3x over two neighbours each side.** One neighbour each side flagged the ring-down's bounce
   (a turning point between two samples makes the neighbouring step slow) though the drawing follows the sim within
   1 mm there; two each side does not, and still finds an isolated step (tested). The verdict at stage changes does not
   move between 0.25 and 1 mm or between 2x and 3x (section 2).
9. **Merge failure on `test_effort_selftest_p2_pick_strbal` = the headless-Edge load flake, no code changed for it.**
   It failed once in the single-shard merge suite (7228 s, loaded PC) with "self-test did not run". After merging main
   (CAD-CARW) into this branch, `python -m pytest px2_twin/web/3d/test_effort.py -q -rA` from PowerShell: 6 passed
   (both browser self-tests, p2_pick_strbal and p2_pick) in 116 s; an earlier run of the two self-tests alone: 2 passed
   in 295 s. Audit notes handled: `tools/twin_motion_check.py --smooth` (default on, `--no-smooth` = raw answer) and the
   after-shot end time corrected to 177 ms after release (was mislabelled 145 ms).
