# Spec for CAR-W and CAD-CARW: bring the carriage's string seats in next to the nut

Added 2026-12-05 09:50 by the coordinator, from Gabriel.

## Gabriel's decision (his words, lightly edited)
"The carriage width thing is an oversight we'll need to fix in any case. Modify the carriage, mostly PlateSlider, so instead of simply being cut in 2D from a plate, they go inwards towards each other above the plates so they can almost meet the nut, instead of being 4 mm away on each side. We'll then need to adjust the grooves so the carriage can tuck in cleanly at the front, but that is secondary."

Why: while cocking, the string rides on the carriage, which is much wider than the nut (about 6.5 mm wide, frozen and ordered: DESIGN_LOCK §3). The string is longer and tighter on the carriage than once the nut holds it (STR-SEAT, running in parallel, measures by how much). Narrowing the carriage's seat to almost the nut's width removes most of that jump and makes the hand-over clean.

Two tasks:
- **CAR-W:** the design study, with no SolidWorks.
- **CAD-CARW:** draws it in SolidWorks.

## CAR-W: design study (no SolidWorks)
1. **List the carriage's functions first** (rule 8a). Write each one with its numbers today. They include at least:
   - what the string touches on the carriage, and where;
   - the hand-over to the nut;
   - closing the nut (the split closer rod with its trimmed iglidur bushings, CAD-GAB2 item 3);
   - the oblong iglidur sliders in their slots, and the rear-stop cushion;
   - the pins and bosses (Ø5 rear pin, DESIGN_LOCK §4 and CAD-16);
   - the lever and arm link;
   - clearances to the nut (open 40–60° near the rear stop), sear, midarm, MidPlate2 and the bolt path.
2. **Measure today's geometry** from the current CAD export and docs (meshes, parts.json, docs/cad/*, CAD-GAB2): how far the string-contact edges sit from the nut's seat on each side (Gabriel says about 4 mm), and the stack of plates across the width.
3. **Design the inward seat: Gabriel's design.** PlateSlider (and its mirror) "bends" inward towards the nut above the plates, so the string bears on the carriage as close to the nut's seat as the clearances allow. State the target gap to the nut per side and why.
   - **Gabriel 12-05 10:05: don't work out how it is machined.** He handles the making himself. Design a PlateSlider that works: geometry, strength, clearances, every function kept. No set-up, fixturing, tooling or machining-time analysis, and rule 22a does not limit this part. Give internal corners a sensible radius, and note any feature you think is hard to make in one line, without designing around it.
   - Give the material and thickness you assume. Today's is 6061-T6 plate; a stronger alloy is fine if the numbers need it, with the reason.
   - Only if this direction cannot work (a clearance or strength that no geometry meets), say why with numbers and propose the nearest alternative, for example a separate seat block fixed to PlateSlider. Don't develop alternatives otherwise.
4. **Check the design:**
   - strength of the inward return at the peak string load (bending at its root) at the peak string load (the highest of STR-SIZE, SLIDE-CHK and STR-SEAT if it is ready), dry fire included (DESIGN_LOCK §21);
   - bearing on the string contact edge, with a radius the served string accepts (STR-SIZE gives the served diameter);
   - clearance over the whole stroke, rear stop included: to the nut at every angle it takes, the closer bushings, the sear, the midarm and MidPlate2. This includes the 0.47 mm plate rub found by CAD-GAB2: fold that fix into this design.
5. **Front tuck-in (secondary):** say which grooves or slots must change so the carriage tucks in cleanly at the front with the new seat. Give the geometry change, or stop at a clear description if it would hold up the main design.
6. **Output:**
   - `docs/handoffs/CAR-W.md`: the functions table before and after, the design, the checks, and `## Decisions`, with 3–5 plain lines for Gabriel at the top;
   - `docs/cad/CAR-W_design.md`: a dimensioned description that CAD-CARW can draw (sketch planes, design-intent dimensions, which features change on which parts).

## CAD-CARW: draw it in SolidWorks (after CAR-W, CAD-GAB2B, STR-SEAT)
- Draw CAR-W's design on PlateSlider, its mirror and any new part, following DESIGN_LOCK §6 in full: a backup zip first; edit the originating sketches, don't stack new features on top; fully defined sketches with design-intent dimensions (sketch tool); save after each feature; zero rebuild errors.
- New mates unsuppressed in Preload, and the frame stays grounded (CAD-GND).
- **Moved here from CAD-GAB2C:**
  - The carriage side plates clear MidPlate2 by ≥ 0.5 mm over the whole stroke, with ≥ 2.0 mm of wall around the nut pivot.
  - The carriage travel check, done with a UI drag:
    - it stops at the iglidur stop (pin B −183.52);
    - no iglidur part overlaps a plate (interference volume 0 at the stop);
    - it can't be dragged further.

    If it still can, shorten the path or the limit; add no new stop feature.
- **Then the grooves** for the front tuck-in, as CAR-W describes. If that doesn't fit in this session, say so and leave it for a follow-up task. The main change must not wait on it.
- **Gabriel 12-05 19:45: he enlarges the tooth front fillet and lengthens the tooth himself in SolidWorks** (the running session paused for it). Take his tooth and fillet as given: don't change them, include them in the clearance and interference checks, and report any clearance they reduce.
- Interference table over the stroke (stowed, catch, mid-stroke, full draw, rear stop) and at the nut's angles.
- Write `docs/cad/CAD-CARW.md` and `docs/handoffs/CAD-CARW.md` with `## Decisions`.
