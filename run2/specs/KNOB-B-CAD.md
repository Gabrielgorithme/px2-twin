# KNOB-B-CAD: the cable knob with a flush screw goes into his CAD

## Why
Gabriel on 31 December, about today's big shoulder screws: "This needs to be fix to recover aesthetic harmony. Either make the knobs part of the riser like on the cams with their posts, or
find another solution. Consult me before putting it in cad". He was shown four versions side by side and picked **"B, separate knob"**, "Goes into CAD".
Picture: `docs/cards/KNOB-LOOK_shapes.png`. This task draws that shape, nothing else.

**The drawn cable misses the knob (Gabriel, 31 December):** "when I looked before telling you, the string wasn't aligned vertically with it, it came in at the wrong height and clipped it".
Measured read-only the same evening, Load and Preload, both sides: the cable's eye sits at z 20.00 with its centreline at R 7.48; the knob's groove is at z 21.00 and wants the cord's
centre at R 9.0 on today's knob. DRYFIRE-PARTS-CAD raised the groove on 25 December and left the drawn cables to "a string task" that was never made. The simulations already use z 21: only the drawing is wrong.

## Inputs to use, not re-derive
- The cables: `Components/Strings/LoadCableM_ext`, `LoadCableP_ext`, `PreloadCableM_ext`, `PreloadCableP_ext` (`Path_EyeKnob`, `Path_SpanFree`; how they were drawn: `docs/handoffs/STR-MODEL-CAD.md`, `CAD-GAB3.md`).
- `docs/handoffs/KNOB-B-CHECK.md`: the final dimensions and STEP files. `docs/handoffs/KNOB-LOOK.md`, "If one is chosen": what changes in the CAD, the string sheet and the order list.
- `run2/lock/6_solidworks.md` (his edges stay, sketch rules) and the skill `solidworks-2025-mcp`. SolidWorks is 2027 here; there is no second PC to rehearse on: rehearse on copies in `C:/PX2work/sw_jobs/KNOB-B-CAD/`.
- `docs/handoffs/DRYFIRE-PARTS-CAD.md` and `TENSIONER-EDGE-CAD.md`: how these parts were drawn last.

## Steps
1. Backup of every file that will be touched, checked by hash, path in the handoff. A read of the bow first: his CAD is as last recorded, else stop.
2. On copies: `Tensioner` (hole, seat, edge breaks), `CableKnob` (spigot, bore, thread, rim), both hands. Correct the original sketches and features; few, named, round, editable dimensions; knob size as one
   named dimension. His visible chamfers on the bar stay.
3. In the assemblies: the M6 countersunk screw in, `shoulder screw`, big washer and nut out, both sides. Files that nothing uses any more go to `_archive/`, never deleted. Mates by geometry that will not break when the knob size changes.
4. Export, compare with the solved STEP within 0.02 mm. Clearances in Load and Preload and in both handle positions, the cable on the knob, the screw's head inside the arm.
5. Then the real files, in one go: save, read back, 0 errors, 0 new warnings, nothing else changed. `NutV2.SLDPRT` is not opened for saving.
   **The four drawn cables go in the same save:** eye round the new knob's groove floor at the groove's mid-height (cord radius included), then a straight 3D line to the cam's track at the cam's own height, tangent at both ends,
   no kink. The eye's height and radius follow the knob's named dimensions if that holds through a rebuild, else are written beside them as named dimensions.
   Keep it small (Gabriel, 31 December: "Knob doesn't need to be perfectly level with the cam post, a small height difference should be okay [...] Don't turn this into a mega task"): the groove stays at z 21, the cam's track at 21.22 to 21.25. No height
   study. Hand estimate by the coordinator, assumed: up to 1 mm of difference is under 0.5 degree and about 40 N sideways in a dry fire; the knob goes no lower than z 21 because of the bar's rear edge, not because of the cable.
6. Papers: the string sheet (cables 1.8 mm longer on the same pin, eye closed at 23.5, served length, table of sizes) and the order list (shoulder screws, washers and nuts out; the two M6 screws in, with the tightening). **The fit is a written check there, for every knob ever made:**
   the spigot cut to its own hole with **0.02 mm of play at most** (coordinator, 1 January: the largest knob reads u 0.80 at 0.02, 0.91 at 0.03; the smallest yields at one thread at 0.06; simulated),
   and how he checks it in the garage without a bore gauge (creep up on the spigot, try it in its own hole; what too loose feels like). This number replaces the 0.03 in KNOB-B-CHECK's README wherever the two differ: drawing, tolerances, papers.
   The bar stays at its thickness: the 0.5 mm thicker one is not applied (body plates kept, 30 December); its low rear edge is carried at u 0.88 with ringing.
7. One picture, his CAD before against after, same views as the picture he chose from.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 3.5 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit. Audit tier hint: full.

## Depends on
- KNOB-B-CHECK (the final dimensions), CAD-HASH-2027 (the records know the 2027 files)

## Out of scope; stop and park if
What he would see differs from the picture he chose from; a bought screw that is not stock; the cam; the bar's mount. No orders, no prices.
