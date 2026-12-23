# CAD-SKETCH-SWEEP: go over every part so he can edit it by hand

## Why
Gabriel 12-23 ~21:55, looking at a cam an agent had drawn with raw lines: "None of the sketches are defined... That was one of the first things we did in the run, establish an agent skill to define everything with easily human editable dimensions... I'm guessing this is the case everywhere in the CAD now. We need to queue going over everything and if needed making a task of getting this skill good".

## Inputs to use, not re-derive
- SKETCH-INTENT's `sketch_quality`, method and edit test. First count of all parts on copies, 12-23 (sketches made since 11-29 against older ones): `docs/cad/sketch_method/scan_2026-12-23.json`.

## Lock lines
`run2/lock/6_solidworks.md` "Sketches a person can edit" (12-23); `OneDrive/PX2/CLAUDE.md` 11-17 (rule 14: his own experimental parts stay as they are).

## Steps
1. `sketch_quality` on every part of his CAD (Components, SDSliderTest, Bearings, handles; bought screws only listed). Table: part, who made or changed the sketch (dates, change logs in `docs/cad/`), editable or not, why. Every part appears, also the good ones.
2. Rank what agents made or changed: parts he machines first, then printed parts, then the rest. The cams are left to CAM-FLOW-CAD. Frozen parts (nut) and his own old sketches are not changed: his own under-defined ones go in a short list for him.
3. Per part, on a copy first: named dimensions, relations instead of coordinates, round values, patch features folded into the sketch they correct. **A name or relation changes no geometry: do it. Rounding does:** only where no fit, contact, clearance, track or solved strength depends on it, at most 0.05 mm, old and new value listed; the others keep their value with a name and a reason. No strength or clearance gets worse; if one would, keep the value.
4. Then on his files: backup, part by part, saved after each; faces that carry mates keep their identity; 0 rebuild errors in the part, its derived parts and the assemblies; volume and box old against new; edit test on three dimensions per part, on a copy.
5. More than about 8 parts to redo: do the first 8 and propose the split of the rest in the handoff, so other SolidWorks work is not blocked for a day.
6. For him: one picture (before and after of one sketch he will want to edit) and a count: parts gone over, redone, left and why.

## Done when
Every part is in the table; every agent-made sketch on a part he machines is "editable" or named with the reason it cannot be; assemblies rebuild with 0 errors.

## Size and budget
- Size: 6 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A mate breaks and cannot be re-attached to the same face; a rounding would touch a margin.
