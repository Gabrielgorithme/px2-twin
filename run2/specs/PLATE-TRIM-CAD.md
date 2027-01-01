# PLATE-TRIM-CAD: the middle plate's rear corner trimmed to the new handle

## Why
Gabriel, 1 January 2027, with two pictures of his CAD: "Midplate protruding at the back here looks very wrong, should be trimmed to fit the new handle and look good."
His words are the yes to this change in his CAD. He sees old against new after.

## What he sees
`SliderBody_MidPlate2` (one part, used on both sides, |y| 7.5 to 10.5) still has the outline of the old handle. Behind the new handle a flat triangle sticks out: corners near B (-320, z -10) and (-313, z 6.5),
sharp edges, and a D4 hole at (-304.9, z -0.2) with no screw in it in the 2027-01-01 read. Between x about -296 and -266 its lower edge (z -5 to -8) also shows as a thin strip under `HandleLeft`/`HandleRight`, whose lower edge is at z -3.
Measured by the coordinator on the mesh set `px2_2027-01-01`; read it again in his CAD.

## Steps
1. Backup by hash. Read the bow: what touches, bolts to or rests on the plate behind x -265 in every position of the handle and lever (bow piece, key, links, grip frame). If the empty hole or the corner has a job, say so before you cut.
2. Trim: the plate's rear outline follows the handle parts' own curve (`HandleLeft`, lower curve from about (-296, -3) up to (-314, 4.5), then their sloped rear face), so that nothing of the plate shows past them from the side, behind or below.
   Set back 0.3 to 0.5 mm from the handle's edge where flush would show a mismatch; the strip under the handle too, if the metal there has no job. The empty hole goes with the corner. Internal corners R1.1 or more, his soft 0.5 edges where an edge shows.
   Correct the original outline sketch (few, named, round dimensions); no cut stacked on top. Look at it from his two views before saving.
3. Strength: what the plate carries there, before against after (handle load, cocking, a knock on the grip); one solve only if a loaded section got smaller.
4. **His own edit stays:** he added 0.2 mm fillets to `StopBlock98A` today (saved 10:15). Do not touch that part. Read it: what changed, rebuild clean, its landing face, its hook on the steel bar and its clearances (sear, pin D) still as `docs/established/STOP-BLOCK-KEEP.md`; say if a fillet eats contact that counts.
5. Save in one go, read back: 0 errors, 0 new warnings, nothing else changed. `NutV2.SLDPRT` is not opened for saving.
6. One picture for him: before / after from the same two views as his (side and rear from above), in the bow's own colours.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit. Audit tier hint: full.

## Depends on
Nothing.

## Out of scope; stop and park if
The handle parts' shape; the plate forward of x -265; a trim that would take a loaded section over u 0.85. He uses this PC: if one of his documents is open in SolidWorks, wait, never close it.
