# CAD-SKETCH-SWEEP: fold the stacked patch features back into the sketches they correct

## Why
Gabriel 12-23 ~21:55, looking at a cam an agent had drawn with raw lines: "None of the sketches are defined... That was one of the first things we did in the run, establish an agent skill to define everything with easily human editable dimensions... I'm guessing this is the case everywhere in the CAD now. We need to queue going over everything and if needed making a task of getting this skill good".

**His correction, 12-23 ~22:10 (this decides the priority):** "I over reacted the agents just defined later on, I thought there was literally no dimensions. Still the CAD is a lot of agglomerated features instead of correcting for earlier on." So the main fault is patch features stacked at the end of the tree instead of the original sketch or feature corrected (his standing rule 12). Odd or unnamed dimensions come second: put right in what is redrawn anyway, no renaming pass for its own sake.

## Inputs to use, not re-derive
- **SKETCH-SWEEP-DRAFT's proven scripts, one per part: replay them on his files (step 4); steps 1 to 3 are done there.**
- SKETCH-INTENT's `sketch_quality`, method and edit test. First count of all parts on copies, 12-23 (sketches made since 11-29 against older ones): `docs/cad/sketch_method/scan_2026-12-23.json`.
- **A "yes" row in `patch_audit` is a suspect, not a safe fold** (SKETCH-INTENT audit): `Boss_HubNotch_z42` folded into `Sketch_NeckWall` moved the shape 2.73 mm; its home was `Sketch1`. One fold at a time, in the home sketch the audit names, `shape_compare` after each, never in a batch. In an old sketch you fold into, name and round what you add; clean the rest only where it changes no geometry.

## Lock lines
`run2/lock/6_solidworks.md` "Sketches a person can edit" (12-23); `OneDrive/PX2/CLAUDE.md` 11-17 (rule 14: his own experimental parts stay as they are).

## Steps
**What is left after the draft (its audit passed, 12-24): steps 1 to 3 are done, do step 4, 6 and this:**
- Replay `docs/cad/SKETCH-SWEEP-DRAFT/fold_sear.py`, `fold_outplate.py`, `fold_triggers.py` on his files, one at a time, backup first (the scripts refuse any source file whose SHA-256 changed: then rehearse again on a copy, never edit the hash).
- **After `fold_outplate.py`, rebuild and save `MirrorSliderBody_OutPlateV2`**, then check A. Slider and PX2 for mate errors, in files freshly opened from disk. That mirror is not in the script's EDITS or NEEDS, and the draft's clean assemblies came only after `check_assemblies.py` had rebuilt it and TriggerRight in memory, so this step is the unproven one.
- Shape same within 0.001 mm on all five parts, 0 rebuild and mate errors, tree shorter (sear 31 to 17, outer plate 20 to 16, TriggerLeft 12 to 11). MidPlateV2, PlateSliderV3 and HandleLeft stay as they are.
- His own 48 unnamed dimensions in TriggerLeft Sketch1 stay: listed for him, not renamed.

1. `patch_audit` and `sketch_quality` on every part of his CAD (Components, SDSliderTest, Bearings, handles; bought screws only listed). Table: part, who made or changed the sketch (dates, change logs in `docs/cad/`), editable or not, why. Every part appears, also the good ones.
2. Rank what agents made or changed: parts he machines first, then printed parts, then the rest. The cams are left to CAM-FLOW-CAD. Frozen parts (nut) and his own old sketches are not changed: his own under-defined ones go in a short list for him.
3. Per part, on a copy first: **the patches folded into the sketch or feature they correct, same final shape (volume and largest distance), tree shorter: features before and after.** In the sketches touched by that: named dimensions, relations instead of coordinates, round values, patch features folded into the sketch they correct. **A name or relation changes no geometry: do it. Rounding does:** only where no fit, contact, clearance, track or solved strength depends on it, at most 0.05 mm, old and new value listed; the others keep their value with a name and a reason. No strength or clearance gets worse; if one would, keep the value.
4. Then on his files: backup, part by part, saved after each; faces that carry mates keep their identity; 0 rebuild errors in the part, its derived parts and the assemblies; volume and box old against new; edit test on three dimensions per part, on a copy.
5. More than about 8 parts to redo: do the first 8 and propose the split of the rest in the handoff, so other SolidWorks work is not blocked for a day.
6. For him: one picture (before and after of one sketch he will want to edit) and a count: parts gone over, redone, left and why.

## Done when
Every part is in the table with its feature count before and after; on parts he machines no patch feature is left that an earlier sketch could carry, or it is named with the reason; assemblies rebuild with 0 errors.

## Size and budget
- Size: 2.5 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A mate breaks and cannot be re-attached to the same face; a rounding would touch a margin.
