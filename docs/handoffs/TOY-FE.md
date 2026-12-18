# TOY-FE: Play mode, the FE stress colours follow what you hold

## In plain words

In Play, with the FE stress colours on (`?fe=1` or the overlay), the parts' stress colours now follow the bow as you
play with it, frame by frame: pull the lever and the slider plates, the midarm, the lever plate and the outer plates
(with their load points sliding along the slots) colour up with the draw; let the lever go and the lever chain goes
to "no data" (the simple lever model computes no internal force there, so nothing is shown rather than an invented
picture); cock it and the nut, sear, trigger and plate parts light up with the latch's loads; pull the trigger and the
sear and trigger colours follow the creep; fire and the risers, limb holders, cams and limbs follow the replayed shot.

Nothing new is invented: the page runs the server's own rules (the same reference loads, the same "unloaded / no data /
approximate" rules, the same superposition weights and moving load points) on the loads Play holds. Fed the loads of a
timeline sample, the page's arithmetic gives the server's numbers at every sample (tables below). The drawing is the
same code and the same shaders as the timeline: only the numbers handed to them change, so nothing is compiled or
uploaded while you play.

The lever-chain plates (PlateArm, PlateArm M, PlateMidarmV2 and its mirror, PlateSliderV3 and its mirror, ArmSpacer)
were each solved once, with the lever at the rear stop. Their colours follow the size of the load, but the load's
direction turns with the lever, so away from the rear stop their pattern is not the true one. In Play they carry the
small "≈" after their name; a click on it explains this. Nothing is added to the default view.

Timeline mode is untouched.

## What was built

- `px2_twin/web/3d/toy/fe_live.js` (new, no DOM, no imports): the port of `fe_fields.py` (`evaluate_field_scale`, the
  latch / carriage / approximate / dry-fire rules, `superposition_weights` / `superposition_entry`,
  `_moving_pins_for_sample` / `_moving_entry_from_pins` / `_moving_no_pin`, compute_fe_scales' per-mode branches) and of
  `plate_loads.py` (the lever-pivot load on the outer plates); `fieldEntry`, `liveScales`; the field group from the
  contact state (`feSample`, `rearStopOfSample`, `FE_GROUPS`); the live peak estimates (`supPeakProbes`,
  `mvPeakProbes`); the lever-chain list and its note.
- `px2_twin/web/3d/fe_stress.js`: `setLive(live)` (Play's one-sample payload and scales; null outside Play), `shownData`;
  `scaleFor`, `paint`, `activeEntry`, `legendHtml`, `panelHtml`, `contourHtml` read the live entry while it is set.
  Without it every path is as before.
- `px2_twin/web/3d/fe_accuracy.js`: the part's marker also reads the painted state's `liveAccuracy` (set only in Play).
- `px2_twin/web/3d/viewer.js`: `liveFe(block, panel)` handed to Play (paint per drawn frame; legend, panel and tree
  marks at the read-out tick); LIMB-ROOT's root and tip read the live payload in Play.
- `px2_twin/web/3d/toy/mode.js`: the load vector TOY-LOADS builds is now built when the effort or the FE colours are on;
  `liveFe` builds the FE sample (contact state, limb strain, carriage position, the statics' slot normals, midarm
  force and hand while the hand holds the lever) and the live scales; `toy.fe()` for the tests.
- `px2_twin/twin/fe_fields.py`: the catalogue summary carries `field_kind` when the field has one (the limbs' beam
  fields), which the port of `_approx_follow` reads. No number changes.
- `px2_twin/web/3d/test_toy_fe.py` (new).

RESULTS_PLACEHOLDER

## Decisions

1. **One live entry hook, the same paint.** Play hands FEStressView a one-sample payload and a scales block in the
   server's own shape (`setLive`); every reader (paint, panel, legend, contour) takes sample 0 of it. Alternative: a
   second paint path for Play. Rejected: two codes to keep equal, and the shader / material keys would differ.
2. **The peaks of the multi-load fields are the page's 256-probe estimates** (the basis record's probes, the moving
   record's outline lines), probes on not-converged or held vertices left out as the server does. The exact peak needs
   every vertex's tensors on the CPU (tens of MB per field). The estimate is a subset of the vertices, so never above
   the server's value; the measured gap is stated above and checked by the test.
3. **Acceptance 1 is tested with the server's peak fed in** for the superposed and moving fields: the peak is not part
   of the load-to-uniform maths, and the status `past_yield` depends on it; the estimate is measured separately (3).
4. **The rear-stop state in contact terms.** Timeline: the string on the hooks, no solved string force on them (the
   draw sims end at full draw) and the over-travel strain present. Play: the carriage on the hooks past the cocking
   pack's `full_draw_xR_B`. The two boundaries are not the same x (the timeline's draw ends at x -181.58 mm, the pack's
   full draw is -181.00 mm on p2_sized); between them Play shows LIMB-ROOT's rear-stop root / tip state and the timeline
   the full-draw one. Both are the same quantity (the limb strain) scaled to the same state; recorded, not changed.
5. **Free flight and the hand-over without a hand: no data, in Play's words.** The server's rule for a carriage-chain
   field without a load while the string is on the hooks is "a range gap of the sims" (no data) for the linear fields
   and "the reference picture, approximate" for the moving plates. In Play that case is the lever let go (the 1-DOF
   lever model has no midarm, slot or hand force), not a range gap: both are no data, with that reason. Showing the
   rear-stop reference picture during a snap-back would be a picture of a load that is not there.
6. **Dry fire before the break** is read from the bolt: no bolt loaded = dry fire's field rules (latched fields in the
   loading phases, as the timeline's dry fire), after the break the run's own flag.
7. **The lever-chain marker is shown whenever those parts show a field in Play**, at any lever angle (the note says the
   pattern is exact at the rear stop only). The mirrored plates (PlateMidarmV2_M, PlateSliderV3_M) are the same solves
   and carry it too.
8. **`field_kind` added to the catalogue summary** (only fields that have it: the 20 limb beam fields): the server's
   `_approx_follow` reads it from the field's meta, which the page does not fetch for every field.
