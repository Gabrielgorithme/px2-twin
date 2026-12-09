# TWIN-COCK: the lever tucks in at stow, pins and iglidur cushions on their slot paths, cushions turn with the slot

Frame B, mm, deg. Twin build `p2_pick`, 250 gr, EA 300 kN (assumed), the smooth answer the 3D viewer plays (n 241,
372 samples), mesh `px2_2026-12-04` (the one `meshes/index.json` gives p2_pick). Numbers only, no picture.

## Plain summary (for Gabriel)

- **One cause for the tuck and the pins off their tracks.** The stow simulation placed the curved end of the front
  slot from where the string sits at brace (catch + 20 mm), not where the slot is cut in the plates. On p2_pick
  (30 x 5 limbs, cam D) the brace is 4.64 mm further back than the brace the plates were laid out for, so the whole stow
  path was 4.64 mm short: the carriage stopped 4.64 mm behind its stowed position, the lever 9.1 deg short of tucked, the
  front pin 4.64 mm outside its slot and the closer rod 3.7 mm off its branch.
- **Fix:** the build now gives the stow simulation the curve as machined (centre x -15.2097, from the CAD). From the
  catch the carriage first runs upright along the straight slots to the top of the curve (4.64 mm), then down the curve, as the
  real one does. It ends on the CAD's stowed pose to 0.0001 mm, and the lever tucks to -7.003 deg (CAD -7.013).
- **The cushions now turn with the slot.** Each oblong cushion is drawn on its pin, along the slot there: straight in
  the straight slots, following the curve and the closer branch in the stow. Before, they were carried rigidly with
  the carriage at their stowed angle, so in the upright carriage they were turned up to 55 deg in the slot.
- **Cost:** the lever's crank margin to dead centre at stow drops from 5.73 mm (a number the shifted arc produced) to
  1.09 mm, against the 1.0 mm limit. That is the CAD geometry's own value: Run 1's stow check (docs/stow/stow.md)
  found 1.0877 mm on the CAD curve.

## 1. The checker: `tools/twin_motion_check.py --cock` (on by default)

Thresholds stated before the fix (docstring, `TUCK_DEG`, `TUCK_MM`, `PATH_MM`, `AXIS_DEG`):

| check | what | threshold |
|---|---|---|
| tuck | stowed pose drawn (first trigger_pull sample: the carriage held at stow_kinematics' end state; the last stow sample listed too) vs the CAD's stowed pose (part map cad_pose: the mesh is exported stowed) | lever, midarm, carriage angle 0.1 deg; rear pin and midarm joint 0.1 mm |
| pins on slot paths | every sample and the midpoint to the next (poses blended as playback does): rear pin, front pin, closer rod, and each cushion's bore centre and centre on its long axis, vs the centreline of its slot | 0.1 mm |
| cushion axis | long axis of each cushion as drawn vs the slot path tangent at its pin, mod 180 deg | 1.0 deg |

Centrelines from the CAD: `2026-12-01_asbuilt.json` pin_paths (the SolidWorks PinPaths sketch: rear z 6; front z 17
to x -15.2097 then the arc about (-15.2097, 0) R 17.0 to (1.2853, -4.1127)), the cap centres from
`2026-12-01_asbuilt_2.json` slots_all_plates. The closer branch is the closer rod's locus with the two pins on their
paths. Its end cap (-6.3507, 6.6837) lies 1.46 mm ahead of the locus end, along it: the slider's half travel. The slot
walls of the arc are centred on R 17.033 (walls 14.9 / 19.166), 0.033 mm off the pin path: below the threshold.
Printed in about 8 lines; the per-sample table goes in the `--out` file under `cock`.

## 2. Before / after (the checker's printed lines, 250 gr)

```
--- before (main: brace-derived arc, cushions rigid with the carriage)
cocking check on px2_2026-12-04: tuck FAIL, pins/cushions on slot paths FAIL, cushion axis FAIL (thresholds 0.1 deg / 0.1 mm, 0.1 mm, 1.0 deg)
  held stowed pose (first trigger_pull sample) (sample 188): lever -16.1422 vs CAD -7.0132 deg (-9.129); carriage tilt off +0.004 deg, rear pin off 4.641 mm; midarm joint off 13.752 mm
  last stow sample (sample 187): lever -16.2293 vs CAD -7.0132 deg (-9.216); carriage tilt off +0.702 deg, rear pin off 4.702 mm; midarm joint off 13.883 mm
  worst off slot centreline: cushion_closer bore 3.746 mm, cushion_closer centre 3.759 mm, cushion_front bore 4.641 mm (return.rest #0, the stowed pose)
    cushion_front centre 4.641, cushion_rear bore 0.000, cushion_rear centre 0.719, pin closer 3.746, pin front 4.641, pin rear 0.000
  worst cushion axis vs slot tangent: cushion_closer 50.61 deg (stow.tilt #183), cushion_front 50.42 deg (stow.tilt #166), cushion_rear 55.11 deg (draw.draw #29)
--- after
cocking check on px2_2026-12-04: tuck PASS, pins/cushions on slot paths PASS, cushion axis PASS (thresholds 0.1 deg / 0.1 mm, 0.1 mm, 1.0 deg)
  held stowed pose (first trigger_pull sample) (sample 188): lever -7.0026 vs CAD -7.0132 deg (+0.011); carriage tilt off +0.004 deg, rear pin off 0.000 mm; midarm joint off 0.016 mm
  last stow sample (sample 187): lever -7.2271 vs CAD -7.0132 deg (-0.214); carriage tilt off +0.809 deg, rear pin off 0.071 mm; midarm joint off 0.323 mm
  worst off slot centreline: cushion_closer bore 0.009 mm (stow.tilt #185), cushion_closer centre 0.017 mm (return.rest #0), cushion_front bore 0.016 mm (stow.tilt #169)
    cushion_front centre 0.016, cushion_rear bore 0.000, cushion_rear centre 0.000, pin closer 0.004, pin front 0.016, pin rear 0.000
  worst cushion axis vs slot tangent: cushion_closer 0.24 deg (catch.unstow #25), cushion_front 0.95 deg (stow.tilt #166), cushion_rear 0.00 deg (return.rest #0)
```

- The last stow sample is at stow progress 0.992 of the answer's grid (n 241), not the end, so it sits 0.2 deg short of
  the end by sampling. The tuck is judged on the held end state. The remaining 0.011 deg on the lever is the build's
  lever pivot (-229.89, 6.0) against the mesh's (-229.8867, 6.0).
- Cushion axis 0.95 deg (front, stow.tilt #166) is a blend midpoint: the last straight-slot sample (axis 0) and the first
  arc sample (axis -1.9 deg) are blended while the pin is still on the straight. At the samples themselves the worst is
  0.03 deg (front) and 0.11 deg (closer).
- The other motion checks did not change: 0 jumps at stage changes (24 items now, the three cushions added), the one
  inside-segment jump is TWIN-SMOOTH's known trigger snap in release. The bolt is drawn from stow.tilt #166 (was #167).
  The hand-over check gives the same result as on main on both meshes: 0 failures on px2_2026-12-07_final (TWIN-SNAP's
  mesh); 49 on px2_2026-12-04 before and after (that mesh carries the pre-CAR-W carriage; not this task).

## 3. Where the shortfall came from (numbers)

| | twin before | stow_kinematics before | CAD stowed (mesh cad_pose) | after |
|---|---|---|---|---|
| stow arc centre x | -19.8506 | -19.8506 (= brace -42.6506 - hx -2.8 + dx 20) | -15.2097 (slot walls, PinPaths) | -15.2097 |
| rear pin x | -23.819 | -23.8185 | -19.1777 | -19.1777 |
| front pin | (-3.356, -4.113) | (-3.3555, -4.1127) | (1.2853, -4.1127) | (1.2853, -4.1127) |
| carriage tilt | -55.109 | -55.1091 | -55.1136 (12-04) / -55.1091 (12-07) | -55.1091 |
| lever angle | -16.142 | (closure) | -7.0132 | -7.0026 |

The stow_kinematics end state itself was short: the twin played it faithfully. The adapter, the viewer's
interpolation and the mesh origins are not involved: carriage tilt matches to 0.004 deg, and the 4.64 mm is the whole
of the rear-pin offset. Run 1 knew of it (docs/stow/stow.md section 3: the arc "derived from the simulated brace"; 0.0376
mm on the frozen preset, and a request for a `stow.arc_centre_x_B` field). On p2_pick it grew to 4.64 mm because the
build's brace moved.

p2_pick's stow checks after (simulated): stowed top 22.80 mm (limit 23.0, unchanged), return clearance 7.71 mm (was
3.62), crank margin 1.088 mm (limit 1.0, was 5.73), lever floor (drawn lever) 9.23 vs -1.75 PASS; build 0 FAIL, 6 WARN
(unchanged count).

## 4. What changed

- `px2_twin/core/schema.py` `StowSpec.arc_centre_x_B: float | None = None`. `stow_kinematics` uses it as the arc centre
  and, when it lies ahead of the rule's, puts a straight upright run from the catch to the top of the curve before the
  arc. The run has as many samples as the arc's front-pin step needs (416 samples instead of 361 on p2_pick); progress is
  sample / last sample. When unset, every output is unchanged and the cache key is the same (the field is dropped from the
  slice). An arc centre behind the catch raises an error.
- `data/twin/builds/p2_pick.json` and `p2_pick_strbal.json` `stow.arc_centre_x_B` -15.2097 (from CAD); `build.build_design`
  applies it. strbal is the same crossbow (same plates, same brace; `test_build` requires the two builds to differ only
  in the shot).
- Cushions: `tools/twin_cushions.py` splits the 10 "Oblong Slider" nodes out of `carriage` in the part maps of
  px2_2026-12-04 and px2_2026-12-07_final into `cushion_rear` (4), `cushion_front` (4) and `cushion_closer` (2). Each
  `cad_pose` is the pin centre plus the measured long axis (front -104.000 deg = its slot tangent; rear 0; closer -95.99,
  35.9 deg off its branch tangent in the CAD, CAD-STOW D6's Parallel14 artefact). Each carries `ride_with: carriage`. The
  rest of each map is byte-identical. The 11-15 map is untouched.
- The answer (smooth layer only, `cycle_smooth.cushion_poses`, `CycleModel._sm_cushions`, VERSION 1.3.0): a pose per cushion
  in every sample that has a carriage, origin = the pin, angle = the tangent of the path it runs on (straight slots;
  stow_kinematics' front arc; its closer-rod path). Basis "derived" from the carriage's basis. PartInfo rows are added
  with smooth only. The default answer is byte for byte as before.
- `animate.js`: a part with `ride_with` and no pose of its own in the answer moves with that part (an answer without
  the display layer draws the cushions as before, with the carriage).
- The checker: `cock()`, `cock_summary()`, `--cock`; `tracks()` follows `ride_with` like the viewer.

Untouched: string drawing, FE fields, colours, other phases; p2_sized (read by the cam FE loads) keeps the rule arc.

## Decisions

1. **The fix is in the stow sim's input, not in the adapter or the viewer.** The CAD slot centre now goes in through an
   optional design field, set by the p2_pick build. Alternatives: (a) shift the carriage in the adapter (the sim would
   still report a stowed pose the hardware cannot reach, and its checks would be on a phantom path); (b) change the
   sim's rule for every preset (moves the frozen/cad_baseline results and the pre-launch reference hash for a 0.04 mm
   effect). Chosen because the slot is a fixed cut, so the path must come from the plates. It is the input Run 1's
   stow.md section 9 asked for, and it leaves every other preset bit-identical.
2. **The stow starts at the catch with an upright straight run to the top of the curve.** That keeps progress 0 at the
   brace catch, the seam with the draw continuous (0 jumps), and progress 1 on the CAD stow. Alternative: start the
   arc at progress 0, which would make a 4.64 mm jump between catch/draw and the stow.
3. **Cushion poses in the display layer (smooth) only.** Alternative: in the default contract, which breaks the
   pre-launch reference hash test that may not be edited. The viewer always asks smooth. `ride_with` keeps any other
   answer drawing them as before.
4. **The cushion maps are patched by a dedicated tool rather than by regenerating with `tools/twin_partmap.py`.** A fresh
   run of that tool on the 12-04/12-07 meshes already differs from the committed maps in the cam rows (16 differences,
   `--check`, on main), so regenerating would have changed parts outside this task.
5. **Cushion centre = bore + the along-axis offset of the mesh centroid.** The trimmed closer oblong is asymmetric across
   its axis (centroid 0.1 mm off it). That is shape, not placement, so it is not counted as off the path.
6. **test_twin1b `test_lever_as_drawn_and_rule_box_kept`: the rule box's expected status now follows its value.** The
   test pinned `status == "FAIL"` "as TWIN-1 reported it". That FAIL came from the same 4.64 mm arc offset: the front
   pin under the lever went 4.6 mm too far back and too low. On the cut slot the rule box gives 4.05 mm vs -2.4: PASS.
   The assertion that carries the test's meaning (the rule box still gives its own value, equal to the sim's field) is
   unchanged. Flagged for the auditor: this is an edit of an existing test's expected status, made because the evidence
   shows the old FAIL was the bug.
7. **Crank margin 1.088 mm (limit 1.0) accepted as the hardware's value**, not a new risk introduced here. It is the CAD
   linkage at its CAD stowed pose (stow.md: 1.0877 as-built). The earlier 5.73 mm was produced by the shifted arc.
8. **Merge fix (attempt 2).** The new DesignSpec leaf `stow.arc_centre_x_B` (default None) is classified once in
   `px2_twin/core/drift.py` as `NotCad("model", ...)` with no `cad_ref`, so the drift report gains no row; and the
   generated preset `data/presets/asbuilt_2026_12_01_gabriel_limits.json` is regenerated with
   `docs/core/make_gabriel_limits_preset.py` (its only change: `"arc_centre_x_B": null`). The builds `p2_pick*.json`
   are hand-written build definitions, not generator output, and stay as they are. Alternative rejected: a `Cad` row
   against `front_curve_centre` x, which would report every preset with None as drift.

## Tests

`python -m pytest -q tests/test_line_endings.py tests/test_twin_motion_check.py tests/test_cycle_contract.py`:
49 passed, 1 skipped. `px2_twin/sims/stow_kinematics`: all passed, including the new
`test_arc_centre_as_machined_runs_the_straight_slot_first`. New in `tests/test_twin_motion_check.py`: the three checks on
synthetic strokes on the p2_pick part map (CAD paths with cushions posed: pass; arc 4.64 mm short: tuck and pins fail
with 4.64 mm; cushions rigid with the carriage: axis fails with 55.11 deg).
