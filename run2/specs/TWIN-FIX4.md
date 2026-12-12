# Spec for TWIN-FIX4: the twin follow-ups from TWIN-GAB4's audit, in one pass (coordinator 12-11)

Added 2026-12-11 by the coordinator. These are display and accuracy follow-ups found by TWIN-GAB4's builder and its
audit (`run2_state/IDEAS.md` 12-11, TWIN-GAB4 entries). They are batched to save merge time.

## Do
0. **First, Gabriel's bug report 12-11 21:10.** He wrote: "Big error with the position of the string at the knob.
   To correct in interface and if sim if needed too". Screenshots: `docs/twin/TWIN-FIX4/refs/gabriel_knob_string_overview.webp`
   and `gabriel_knob_string_top.png`. They show TWIN-GAB4's cable eye loops drawn round the CableKnobs, with the cable
   lines leaving from a place that does not match the loop.
   - Find by numbers where each one sits in frame B: the knob centres and groove radius (CAD mesh), the eye loop as
     drawn, the drawn cable line's end, and the sim's `secondary_post_B` (−188.187, 27.677; `cad_import.py:230`).
   - Decide which is right: the sim post may be the cable's tangent point on the knob rather than its centre.
   - Then fix the drawing so the loop and the line are one continuous cable on the knob groove, at the CAD height.
   - If the sim's post is what's wrong, item 3 below covers the sim fix with its before/after table.
   - Check left and right, at brace, latch and through the shot.
0b. **Second, Gabriel's report 12-11 21:15:** "Also the issue with the arm not tucking in fully and the sliders not
   following the grooves in back".
   - TWIN-COCK (`docs/handoffs/TWIN-COCK.md`) fixed this on `p2_pick`: the stow path came from the brace instead of the
     machined curve. The front page now opens on `p2_sized` (TWIN-FIX3), and CAD-GAB3 changed the midarm and handle
     since then.
   - Run `tools/twin_motion_check.py --cock` on the build and mesh the front page actually shows. Find each cause by
     number: build-dependent brace, rear slot path, an old mesh, or the cushions' slot axis.
   - Then fix it: the lever tucks to the CAD's stowed angle, and every pin and cushion stays on its slot centreline,
     front and rear, over the whole cocking and stow motion, on every build the selector offers.
   - TWIN-COCK's thresholds are unchanged. The 1.0 mm crank-margin limit stays.
   - If the only cause is a mesh the twin hasn't received yet (the CAD-SYNC backlog), say so with the numbers and do the
     kinematic part anyway.
1. **Sear, trigger and release block at latch samples 127–129** (p2_sized):
   - The nut holds the string there, but latch_contact does not evaluate N_ns_N / N_st_N. The fields show 0
     "unloaded", while `cycle_adapters.py` says the sear reaction exists.
   - Evaluate the contact there, so the fields carry the real load.
   - Fix the reason text and the TWIN-GAB4 handoff line ("before the latch closes the nut is open").
   - The cycle peak 0.352 must not change; say if it does.
2. **Cheaper `/api/fe_fields/scale`** (compute_fe_scales takes 1.8–4.7 s in-process under load): cache or precompute
   it, so the FE self-check's fallback path no longer depends on server speed. Gates unchanged.
3. **Cable post from the CAD:**
   - The twin's draw_force `secondary_post_B` (−188.187, 27.677) is about 11 mm from the CableKnob centres in the mesh
     (−190.50, ±38.50).
   - Re-read the post from the current CAD. This moves the cable geometry downstream.
   - Report before/after for draw force, latch force, stored energy, bolt speeds, limb strain and every check that
     moves.
   - If any check crosses its limit, stop with `needs_human` and the numbers. Don't switch it.
4. **The main string wraps the cam all the way to its attach point.** Gabriel 12-11 21:20: "And the main string doesn't
   fully wrap around the cam and come to its attach point".
   - Draw the primary from its tangent point along the cam's track groove, over the whole wrapped arc, to the end eye
     on its post, in the cam frame from CAD-STR and the string model. Do the same for the cable on its H1 track.
   - Check by numbers, both sides, at brace, latch and every shot frame:
     - the drawn wrap lies on the track groove within 0.5 mm;
     - the wrap angle matches the string model's;
     - the eye ends on the post.
   - This is part of the strings round the cams that Gabriel asked for (TWIN-GAB4 item 1), so it is allowed in the
     default view.
   Then:
   **String end eyes round the cam posts** (primary end eye, cable H1 eye; CAD-STR, in the cam frame). This is a
   visual addition that Gabriel asked for in TWIN-GAB4 item 1 (strings round the cams), so it is allowed in the default
   view.
5. **Release block allowable 1000 → 503 MPa (7075-T6), authorised test edit.** Gabriel 12-11, quoted: "Release
   block value should be updated."
   - Re-export the twin's TriggerReleaseBlock field with allowable_MPa 503.
   - Update the pinned 1000.0 in `tests/test_fe_trig.py` line 21 (TriggerReleaseBlock#1) to 503.
   - Line 150 (`release_block_vm < 1000.0`) judges the same block against the old steel. Set it to 503 as well.
   - If the block's stress then exceeds 503, do not loosen anything: stop with `needs_human` and the numbers.
   - The NutV2 row and the other 1000 values stay: they are other parts.
   - Gabriel 12-11: "Let's not add another test for the mesh". So no mesh-on speed check. No other test edit is
     authorised.

## Rules
- The twin look is locked (DESIGN_LOCK §1): nothing else visual changes by default.
- No threshold, gate or test changed, except item 5.
- Labels honest.
- No test sprawl: at most one small check per item.

## Acceptance
- Item 0 fixed and shown by numbers: loop, line and knob groove coincide within 0.5 mm on both sides, every phase.
- Item 0b: twin_motion_check --cock passes on p2_sized and every selectable build (tuck and slot-path numbers in the handoff).
- Item 4: primary and cable wraps on their track grooves to the post, within 0.5 mm, both sides, every phase.
- Items 1–5 done with numbers.
- `docs/handoffs/TWIN-FIX4.md` with the plain verdict first and `## Decisions`.
