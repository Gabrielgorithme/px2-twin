# Spec for STR-SEAT: the string rides on the wide carriage sliders while cocking, then on the narrow nut

Added 2026-12-05 08:40 by the coordinator, from Gabriel's review of the twin.

## Gabriel's observation (his words, lightly edited)
"The sliders are way wider than the nut, so the string has more tension in it during latching than after the carriage slides back forwards. Not only does this change the sims and sizing I think, but it should also be fixed and animated in the twin."

## Why it matters
With the string held at two points a distance w apart, the path between the cams is longer than with a narrow seat at the same depth; per unit of seat width the path grows by about (1 − cos θ), θ being the angle between a string leg and the seat line. During cocking the carriage sliders carry the string (wide seat), and the carriage goes to the rear stop (pin at B −183.52, past the latched position); the nut (frozen, about 6.5 mm wide, DESIGN_LOCK §3) then takes it and the carriage goes forward. So the string and cables likely peak at the rear stop on the sliders, not at the latched pose, and the energy at the shot comes from the narrow nut seat.

## What to do
1. **List the functions first** (Gabriel's rule 8a). Each one stays, with numbers before and after.
2. **Find out what the sims assume today.** Look at every place where the string seat enters: `px2_twin/sims/string_opt/positions.py` (`NUT_FROZEN_HALF_WIDTH`, `kink_y`), the draw and latch sims, the presets, STR-SIZE (`data/string_spec.json`, `docs/handoffs/STR-SIZE.md`). Say plainly which sims use which seat (point, nut width, slider width) and at which poses.
3. **Use the real string, not the CAD's.** The CAD strings are a placeholder 3 mm cylinder (STR-MODEL corrects them later). Take the string from STR-SIZE (`data/string_spec.json`, `docs/handoffs/STR-SIZE.md`): the primary string is 10 strands of Dynaflight 97 with Halo .017 serving, and its served diameter and centreline offset are given per seat. Use the served section where the string touches each seat (sliders, nut, cam grooves). Gabriel asked for this explicitly (12-05).
4. **Get the real geometry** from the current CAD export and data, not from memory: the string contact width on the carriage sliders (where the string actually touches, including the centreline offset STR-SIZE gives), the nut's string seat, and the carriage's travel to the rear stop and back to latched. Read-only. No SolidWorks: use the exported meshes, parts.json and the CAD handoffs (CAD-GAB2 for the rear stop).
5. **Model it in one place.** Write one function for the seat (sliders or nut, by carriage pose and phase) that the sims and the twin both read. Re-run the sims that change.
6. **Report the effect** in a before/after table:
   - string and cable peak tension and where it happens;
   - draw force curve (peak and at the latch);
   - limb strain peak;
   - nut and latch load at handover;
   - carriage pin and iglidur loads at the rear stop;
   - stored energy and bolt speed at the shot.
7. **Re-check the margins** that use those peaks: STR-SIZE's safety factors (normal and dry fire, DESIGN_LOCK §21), the limbs, the latch and nut, the carriage pins and the iglidur cushion (SLIDE-CHK). A margin may drop and still pass: say how much and why. If a margin fails, stop with needs_human. Propose the smallest design change that fixes it, but don't make it. The nut is ordered and frozen, so the change can't be to the nut.
8. **Twin:** add a per-sample channel for the seat (sliders or nut, and its width). Make the twin's string drawing read it, so the 3D view and the sections show the string on the sliders while cocking, the hand-over to the nut, and the string resting on the nut once the carriage goes forward. Change only the string-drawing function (TWIN-UI2 made it one function); the TWIN-UI4 tasks run in parallel and own the rest of the viewer.

## Rules
- No SolidWorks, no CAD edit. STR-MODEL will later rebuild the string parts and read your seat function.
- Keep every function (rule 8a). Every number that moves more than 1 % is listed.
- Output: `docs/handoffs/STR-SEAT.md`, with the functions list, the table, the margins and `## Decisions`; a short explanation for Gabriel in plain words (3–5 lines) at the top.
