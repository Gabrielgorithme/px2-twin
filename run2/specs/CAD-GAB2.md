# Spec for CAD-GAB2: Gabriel's CAD review fixes (12-04 evening)

Added 2026-12-04 20:20 by the coordinator. Gabriel finished his touch-ups (GAB-EDITS) and found the issues below. **Every function kept** (Gabriel's rule): list the functions each change touches, with numbers before and after; stop with needs_human if one would be lost.

DESIGN_LOCK §6 applies in full: backup zip first, originating sketches edited with `sketch_define`, design-intent dimensions, save after each part, zero rebuild errors in Load and Preload, a snapshot comparison (nothing moves that shouldn't). New mates arrive suppressed in Preload: unsuppress them (CAD-GND). Gabriel's machining rule for plate parts (lying flat, internal corners ≥ R1.1) applies to every new pocket or cut.

## What Gabriel changed (don't undo; record in the snapshot)
- Slider M: string fillet moved to the correct side (cosmetic); inner-corner fillet (manufacturability).
- MirrorA. Cam: "create opposite hand" unticked for all symmetric components; constraints fixed.
- IgliCoating: modified for manufacturability. Check that its contact faces with the track and pins (the ones SLIDE-CHK uses: contact length, width, pin bores) are unchanged. If one changed, list it with numbers so SLIDE-CHK's pressures can be re-checked.
- Tensioner: reshaped. Strength re-validation is CAD-SYNC's (`cad_sync sim Tensioner`); don't redo it here, but write the new governing dimensions into the handoff.
- MidPlate: modified for manufacturability (no validation needed).

## Fix, in this order
1. **Right cam rotates freely** (after the opposite-hand change). Restore its rotation mate the way the left cam is held; same pose in Load and Preload as before.
2. **Carriage over-travel.** The carriage can slide back further than it should: the iglidur bottoms against the end of the track slots and the oblong slider enters the nut. Find what the design's real rear stop is (the E40 rear stop in the twin; `RearPin_TravelLimit` 165.340 vs 164.342 is an open item for CAD-Z; TRIG-22, CAD-C). Then:
   - add a limit mate at that stop, so dragging can't go past it;
   - at the stop, give the clearances: iglidur to slot end, oblong slider to nut. If the real stop leaves the iglidur bottoming or the slider in the nut, that is a design conflict, not a CAD one: stop with needs_human with the numbers and two fix options (which part changes, by how much).
3. **The top rear pin is split in two.** Find out why (CAD-C, TRIG-22: possibly two dowels by design, or a modelling leftover). If it's by design, write the reason in the handoff (Gabriel asked). If not, make it one pin of the right length, with the same fits.
4. **Midarm pocket out of date.** The pocket in the midarm doesn't match the current trigger and doesn't leave enough room. Redraw it from the current trigger geometry (TRIG-FIX, CAD-SAFE's tooth and keyhole) with a stated clearance over the trigger's full travel (rest to fired, Safe and Fire). Interference check over that travel. Machinable: lying flat, corners ≥ R1.1, no undercut.
5. **Upper sear dowel missing.** Add it (size from TRIG-FIX / CAD-D tables), mated in the subassembly it belongs to.
6. **Limb clamp screws:** one side is M4x18, the other M4x12. Gabriel says 12 is correct. CAD-B chose 18 because the stack grew (wall 3.0 + spacer 5.10 + wall 2.0 = 10.1, plus washer and nut). Check how the clamp is held (a nut, or a tapped hole) and the thread engagement. If 12 gives full engagement, set 12 on all four. If not, use the shortest standard length that does, on all four, and say so plainly for Gabriel.
7. **FrontSpacer flush** with the front of the plate: remove the 0.2 mm offset in the master drawing (the master sketch that drives it); the derived parts follow; rebuild every child.
8. **Components in the right subassembly:**
   - the strings and the dowels (CAD-STR's string and cable parts, TIP-PIN's 3x10 dowels, any other) were added at the PX2 top level; move each into the subassembly it belongs to, mated as before, keeping the configuration behaviour (Preload vs Load strings);
   - the old virtual string parts (greyed out, suppressed) are removed from the assembly (they're inside the assembly, not files; nothing on disk is deleted).
9. **LimbClampSpacer material: black PLA.** Add PLA to the PX2 material database if missing (density about 1.24 g/cm³), black appearance. The twin's mass list follows if it lists this part.

## Output
- `docs/cad/CAD-GAB2.md`: per item, what changed (part, sketch, dimension, before → after) or why not.
- `docs/handoffs/CAD-GAB2.md`: the answers for Gabriel (split pin, screws, rear stop clearances), the functions table, and `## Decisions`.
- A new snapshot in `data/cad_snapshots/`.
