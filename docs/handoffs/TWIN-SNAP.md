# TWIN-SNAP: the string's hand-over from the carriage to the nut, drawn on the seats

Frame B, mm. Twin build `p2_pick`, 250 gr, EA 300 kN (the 3D view's default shot), the smooth answer the viewer plays,
checked on TWIN-EXP2's mesh set `px2_2026-12-07_final` (CAR-W carriage). Nothing here is physics: it decides where the
string is **drawn** between the end of the draw and the end of the stow. No picture: every check is a number.

## Plain summary (for Gabriel)

- What was wrong (numbers below): from the start of the forward stroke the string was drawn 1.8 mm inside the new
  carriage's hook notch; for 15 frames (the over-travel to the rear stop and back) it was not drawn at all, so it hung
  still while the carriage moved under it; then the nut "took" it 5 frames too early, in one 7 mm snap, with the
  string's legs cutting 2.3 mm through the carriage plate; on the nut it sat 0.2 mm inside the groove.
- Now: the string rides in the carriage's hook while cocking, goes back with it to the rear stop and forward again, is
  stopped by the nut when the carriage's seat passes the nut's seat (frame 132, as the CAD says), keeps wrapping the
  carriage's edge for the next 8 frames while the carriage pulls away (12 mm), and then lies in the nut groove. Every
  frame from the end of the draw to the end of the stow passes: no step more than 0.21 mm beyond what the CAD contact
  does, no part entered by more than 0.04 mm, within 0.18 mm of where the CAD says the cord rests.
- One thing for later, not patched here: the seat function says the cord leaves the carriage at the plates' outer
  faces (|y| 10). On the new CAR-W carriage, at the string's height, the cord bears on a tooth at |y| 3.9 to 5.9 and
  leaves it round a ~R1.5 corner; the plates' |y| 9-10 face is 14 mm further forward. The drawing follows the seat
  function (it does not cut any part); the sims' carriage kink should be re-derived from the CAR-W CAD (idea below).

## 1. The checker: `tools/twin_motion_check.py --handover` (on by default)

Extends TWIN-SMOOTH's checker (how-to in its docstring). For every sample from the last draw sample through the end of
the stow (97 samples: rear stop, carriage forward, latch, stow), and at the midpoint to the next sample:

- **drawn**: the primary string the viewer draws there: the sample's `string_primary_left/right` polyline, held from the
  last sample that has one (animate.js `shape()` hold); between two samples playback.js `blendPolyline` (its Python port
  `cycle_smooth.blend_polyline`) with the parts at the blended poses. The viewer draws the payload polyline itself as the
  tube's centreline (animate.js `drawTube` -> `tubePositions(pts, ...)`), so the drawn centreline is the payload's.
- **theory**: STR-SEAT's seats (`px2_twin.core.string_seat`): sliders = the carriage plates `PlateSlider*`, nut =
  `NutV2`, each searched across its seat width (|y| <= 10.0 / 3.3125), served cord centreline offset 1.336 mm, on the CAD
  meshes posed as the viewer poses them. A seat's contact is where the served cord (a cylinder along y of radius 1.336)
  pulled forward comes to rest on that part: the most forward x it can reach over z within +-2 mm of the drawn z (the
  bottom of the notch or groove; with play, the middle of the z band reaching it); only the part's surface from 2.5 mm
  behind to 6 mm in front of the drawn centre counts (the nut's claw swinging up behind the cord is not a stop). The
  string is pulled forward, so the seat with the more rearward contact holds it.
- **checks, thresholds stated before the after-run**: contact jump = the drawn contact point (centre run, y 0) moves more
  than **0.5 mm** farther than the theoretical contact between two samples (TWIN-SMOOTH's pixel); penetration = drawn
  centreline closer than the offset to the nut or slider mesh by more than **0.10 mm** (signed distance from the triangle
  mesh, winding number for inside; mesh chord error and the offset band 1.25-1.423 are below it); deviation = drawn
  contact farther than **0.25 mm** from the holding seat's theoretical contact, or drawn on the other seat (a tie within
  0.05 mm accepts either).

About 10 lines printed; the per-sample table (drawn contact and seat, latch_contact's holder, both seats' contacts,
theory holder, deviation, steps, gaps at the sample and the midpoint with where) goes into `--out` under `handover`.
Tests: `tests/test_twin_motion_check.py` (contact and signed gap in a synthetic U notch; a clean take-over passes, a late
snap onto the nut and an injected 2 mm step are both found; the taut-cord helper wraps the second seat only while it is
under the cord).

## 2. Before / after (the checker's printed hand-over lines, 250 gr)

```
--- before (main's smooth answer, mesh px2_2026-12-07_final)
hand-over check draw.draw (sample 91) -> stow.tilt (sample 187): 97 samples; fail 97 (contact jump > 0.5 mm over theory: 0;
  penetration > 0.1 mm: 97; deviation > 0.25 mm or wrong seat: 40); string held (no shape): 15
  worst contact step: sample 101 latch.close: drawn 0.657 mm vs theory 0.656 mm
  smallest gap to a seat mesh: sample 130 latch.pull_away: sliders -2.3267 mm at [-180.799, 4.891, 24.895]
  worst deviation: sample 120 latch.pull_away: 2.730 mm (drawn sliders at [-183.496, 0.0, 24.819], theory sliders [-186.154, 25.444])
  hand-over sliders -> nut: theory at sample 132; drawn at sample 127
  (whole-cycle motion check: inside latch.pull_away, string_primary_left/right 6.99 mm in one step, x26.4)
--- after (this branch)
hand-over check draw.draw (sample 91) -> stow.tilt (sample 187): 97 samples; fail 0 (contact jump > 0.5 mm over theory: 0;
  penetration > 0.1 mm: 0; deviation > 0.25 mm or wrong seat: 0); string held (no shape): 0
  worst contact step: sample 132 latch.pull_away: drawn 0.621 mm vs theory 0.414 mm
  smallest gap to a seat mesh: sample 135 latch.pull_away: nut -0.0402 mm at [-183.053, 3.312, 25.5]
  worst deviation: sample 91 draw.draw: 0.183 mm (drawn sliders at [-145.988, 0.0, 25.5], theory sliders [-145.821, 25.425])
  hand-over sliders -> nut: theory at sample 132; drawn at sample 132
  (whole-cycle motion check: 0 jumps at stage changes; inside a segment only the trigger's sear-break step, TWIN-SMOOTH's)
```

Same after-result for 154 gr and the dry fire (0 fails, same worst values). Margins to the stated thresholds (after):
contact step excess 0.207 / 0.5 mm, gap -0.040 / -0.10 mm, deviation 0.183 / 0.25 mm (the worst is in the draw, which
this task does not change: carriage_statics' seat vs the CAR-W notch bottom, dx 0.167, dz 0.075).

On the older mesh set `px2_2026-12-04` (what `p2_pick` still opens on until FE-EXPORT flips it, TWIN-EXP2 Decision 8):
0 jumps, 0 penetrations, but 41 deviation fails, all on the carriage, worst 0.853 mm at the draw: the pre-CAR-W
carriage's notch bottom sits at z 24.70 against the design seat's 25.50 (draw phase, not this task's drawing). It
passes once `builds.p2_pick` points at `px2_2026-12-07_final`.

Full tables: `audit_out/twin_snap/{before,after}_250gr_{1207,1204}.json`, `after_154gr_1207.json`, `after_dry_1207.json`.

## 3. What was wrong, in numbers (12-07 CAD, before)

| what | number | where it came from |
|---|---|---|
| string point while the carriage holds it in latch (close, pull_away) | +0.88 mm in x, -0.69 mm in z from the carriage's string seat used by the draw (rear pin + (hx, zs - zR)); cord 1.83 mm into the CAR-W hook notch (cylinder contact), 0.88 mm by centreline distance | latch_contact's own string point (`string_x_B`/`z_B` of its frames) |
| string not drawn, held | samples 112-126 (15): string x -183.72 to -185.44, past draw_force's full-draw end -183.50 (`_draw_state` returns no shape); the animator held sample 111's string while the carriage went 1.9 mm back and forward | draw_force range |
| hand-over | latch_contact names the nut at sample 127 (string x -183.588) while the carriage's seat is still 1.8 mm behind the nut's (CAD contacts -185.42 vs -183.83): the drawn string jumped 7.0 mm (kink |y| 10 -> 2.81) and its legs went 2.3 mm into PlateSliderV3 | latch_contact holder |
| on the nut | latch_contact's latched x -182.863 is 0.225 mm into the NutV2 groove (CAD contact -183.088); the build's latched x -183.135 (shot start, STR-11) is 0.047 mm from it | latch_contact vs build |

## 4. The fix (string drawing and hand-over channel only)

In the smooth display layer (`"smooth": true`, which the 3D viewer asks for; every other answer byte for byte as before,
`test_default_answer_is_unchanged_without_smooth` passes), `CycleModel._sm_handover` (cycle_adapters.py) redraws the
primary string in latch, stow and trigger_pull samples, and the held latched drawing of release:

- **sliders seat** at the carriage's string seat (frame C `(hx, zs - zR)`, the point the draw already uses) carried by
  the carriage pose; **nut seat** at shot_dynamics' latched string point (the shot's start, build latched x -183.135,
  z 24.952) carried by the nut pose relative to the latched nut (first release frame);
- a seat is under the cord only at its working level (carriage upright, nut closed: within 0.5 mm of its working z);
  the more rearward one stops the string (it is pulled forward);
- the half-string is the taut cord over the seats' kink arcs (STR-SEAT: sliders (|y| 10, r 1.336), nut (2.8125, 1.836)):
  the rear/outer boundary of the convex hull of the centre run start, the arcs and the cam tangent point
  (`cycle_smooth.taut_half`). After the nut takes the string the cord keeps wrapping the carriage's edge until that edge
  is inside the hull (8 samples, carriage -179.99 -> -167.98, released by -162.69). While it wraps, the cord climbs from
  the nut seat z to the carriage seat z at the nut's side face;
- legs end at the sample's draw_force tangent points; in the overtravel (no draw_force state) at draw_force's full-draw
  tangent points, the cams being held at full draw there (basis `held`);
- `string_seat*` scalars follow the drawn seat (the hand-over channel the tube reads); `string_holder` stays
  latch_contact's, with a note on the samples where the two differ (127-131). The bolt on the rail is placed at the drawn
  string point. Values, forces and cams are unchanged.

Side effect, checked: release's held drawing is now at the shot's start point, so the string's x mismatch at
release -> launch (TWIN-SMOOTH: -0.268 mm) is 0.

## Decisions

1. **Theory from the seat function on the posed CAD meshes, not from the sims' string points.** Alternatives:
   latch_contact's holder and string point (they are what is wrong), or the seat function's kink alone (it has no x).
   The seat function gives which parts, how wide, and the cord offset; the CAD gives where they are at each sample.
2. **Draw on the carriage's draw seat and the shot's latched point, carried by the poses**, instead of correcting
   latch_contact's string point. Both match the CAR-W CAD within 0.18 / 0.05 mm; latch_contact stays untouched (its
   forces and holder are its own result; changing it is a sim change, outside "string drawing and hand-over channel").
3. **Hand-over by geometry (the more rearward seat)**, not latch_contact's holder flag. It puts the hand-over where the
   CAD puts it (sample 132 for both). Alternative: keep the flag and blend over samples 127-132 (would still draw the
   cord through the plate).
4. **Taut cord over both kink arcs during the pull-away.** Without it the legs from the nut's kink cut the carriage
   plate for 8 samples. Convex hull: no tuning parameter; the wrap releases by itself.
5. **The sliders seat is kept at |y| 10 in the drawing although the CAR-W CAD's tooth is at |y| 3.9-5.9 (~R1.5 edge).**
   The spec says the seat function is the truth and a wrong seat function is reported, not patched in the drawing. The
   drawn cord does not enter any part with it (worst gap -0.04 mm); it just leaves the carriage 4 mm further out, in air.
   Numbers for STR-SEAT / CAR-W: at the string's height (z 24.8-25.5) PlateSliderV3 has material at |y| 3.9-5.9 (rear
   face x_C about -1.4 from the rear pin, outer corner from |y| 4.4 to 5.9), nothing at |y| 6-9, and its |y| 9-10 face
   14 mm forward (x -169.2 vs -183.0 at sample 111, close). draw_force's hook/overtravel kink (10.0, 1.336) would become about
   (4.4, 2.8) on this CAD (assumed R1.5 from the section; to be read from the CAD).
6. **Only in the smooth layer (opt-in), version `cycle_smooth.VERSION` 1.1.0** so the twin service serves no stale
   answer. Same reason as TWIN-SMOOTH Decision 1 (the default answer and its reference hash stay).
7. **Thresholds**: 0.5 mm (TWIN-SMOOTH's), 0.10 mm penetration, 0.25 mm deviation, stated in the checker before the
   after-run; not changed afterwards. The deviation margin is the thinnest (0.183 of 0.25) and sits in the draw phase.

## Tests run

- `python -m pytest tests/test_line_endings.py px2_twin/web/3d/test_animate.py` (test_animate from PowerShell, its
  browser self-tests included): 4 + 9 passed.
- `python -m pytest tests/test_twin_motion_check.py`: 8 passed. `px2_twin/web/3d/test_motion.py` from PowerShell
  (default answer unchanged, smooth answer without stage-change jumps, workstation and smooth self-tests in headless
  Edge): 5 passed.
