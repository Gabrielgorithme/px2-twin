# Spec for CAD-R: machinable internal corners on the sliders and plates

Added 2026-12-03 by the coordinator from Gabriel's review of the assembly. Low priority: it runs after the other CAD edits, before CAD-Z.

## Why
Gabriel opened the assembly and found sharp internal corners on the sliders and plates. A sharp internal (concave) corner can't be milled: an end mill always leaves its own radius. It is also a stress raiser that makes the part fragile for no gain. When he tried to fillet one by hand on the slider, the fillet tool failed: the extra lug on the slider had been added as a second extrusion on top of the first, so the corner was split between two features and the tool did not see it as one edge. (CAD-S folded Boss-FrontPinArm into PlateSliderV3 Sketch1; check whether that was the case he hit, and whether other stacked features remain.)

## Rule (DESIGN_LOCK section 6)
**Only plate parts:** the rule is for parts profile-milled from plate (the sliders and plates), where the machining is obvious. Don't extend it to other parts (cams, nut, blocks, turned parts): their machining isn't known here. A corner you aren't sure about is listed, not edited, and never blocks the task.

Internal vertical corners of milled profiles get a radius, either in the originating sketch or as a Fillet feature afterwards (Gabriel 12-03: both are fine; a Fillet feature is often simpler). What matters is that the features underneath come from clean sketches, so each corner is one edge the fillet tool can take: fold any stacked feature that splits a corner into the original sketch first (CAD-S's method, `docs/cad/CAD-S.md`). Default radius **R1.1 mm** (Gabriel 12-03: a Ø2 end mill), larger where there is room; **R0.6 is the strict minimum** (Ø1 end mill), only where the geometry needs it, with the reason. Corners that a mating part must sit into (a square part in a pocket) get a corner relief instead, or a matching chamfer/radius on the mating part, with fit kept. Sketches end fully defined with design-intent dimensions (`tools/sw/define_sketch.py`).

## Scope
1. The sliders and plates only: PlateSliderV3 (and its mirror/derived parts), MidPlateV2, OutPlateV2, PlateArm / PlateArm_ M, PlateMidarmV2, the slotted plates (SlotMaster and its children), IgliCoating parts, and any other flat plate part a Run 1 or Run 2 CAD agent created or edited (CAD-S's list in `docs/cad/CAD-S.md`, and the CAD-A..E change logs). Not cams, nut, trigger blocks or other 3D-milled or turned parts.
2. Gabriel's own experimental parts that no agent touched are out of scope; list any you notice with sharp internal corners, don't edit them.
3. For each part: list its internal vertical corners, the radius given, and any corner that can't take R1.0 and why. Fold any remaining stacked extrude/cut that splits a corner (only where the body stays identical apart from the new radii; otherwise leave it and say why, as CAD-S did for Cut-StowClearance).

## Checks
- A radius must not change a fit, a clearance or a validated margin: check slot widths, pin paths, mating pockets and the slider travel (no interference, nothing moved: snapshot and compare positions in Preload and Load).
- Zero rebuild errors in each edited part and its derived children; derived parts rebuilt after a master changes.
- Volumes change only by the corner material (state it per part).

## Output
`docs/cad/CAD-R.md`: per part, the corners and radii, folds done or refused, volume change, and the snapshot comparison. DESIGN_LOCK section 6 applies in full (backup zip first, save after each part).
