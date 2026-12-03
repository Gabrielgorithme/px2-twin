# CAD-D2 handoff: sear outline, roller and axle parts (2026-12-03)

Status: ready. Change log `docs/cad/CAD-D2.md`, snapshot `data/cad_snapshots/2026-12-03_CAD-D2_sear.json`, check
`docs/cad/CAD-D2/check_sear_outline.py`.

## Decisions

1. **The sear is one part file with three bodies** (centre plate 7.0, two cheeks 1.75), instead of one plate or three
   new part files. Table 3.4 and `trigger_v3._sear` describe three plates pinned together, with the nut running between
   the cheeks. So a single 10.5 plate would be wrong. Three bodies keep each plate a plain 2D profile for the drawing and
   keep the file name, the material and the assembly mates. New part files would have to replace a mated component in
   the assembly.
2. **Plate stack: 1.75 + 7.0 + 1.75 = 10.5, no gaps** (cheeks at B |y| 3.5–5.25). The generator's feature notes say
   "y ±3.45" and "3.55–5.30". Its docstring says "±3.5..5.25". TRIG-FIX's fork walls (7.0 − 5.2)/2 = 0.9 need 7.0. Pinned
   plates do not have 0.05 gaps. 10.5 is also the old CAD sear's width, so the plate stack does not change. The nut
   (6.60–6.65) keeps ≥ 0.175 per side to the cheeks.
3. **Full R2.0 lug around the axle.** The generator trims the centre plate flat through the axle centre, left over from
   the bonded tail dowel (`tail_trim_mm` 0). That would leave the pressed Ø2 axle in a half-open hole. TRIG-FIX §5.3 says
   "lug R2.0 about it … axle hole Ø2 H7 in both walls", and TRIG-CHK2 checked 1.0 radial wall. The full ring lies
   inside the Ø6 roller's silhouette, which the trigger clearance already sweeps (+0.3). So it reaches nothing the
   roller does not. The table union is unchanged: Hausdorff 0.0058 mm.
4. **Fork-slot floor: a straight line perpendicular to the pivot–axle line, 3.3 from the axle** (the roller R3.0 + 0.3,
   the clearance used for the roller elsewhere). The table gives only the width (5.2) and the walls (0.9). A straight
   floor is the simplest to cut (slot cutter or wire). An arc floor would follow the roller but makes the slot harder to
   machine and adds nothing.
5. **Old features: delete the edge treatments, suppress the rest.** Chamfer1 and Fillet1/2 are deleted: their edges no
   longer exist, and the new outline has its breaks and corners in the sketch. The Run 1 spring hole (Cut-Extrude1 +
   Sketch2) and the unused Sketch3 are suppressed, not deleted. The spring seat is a function to keep (open item 3 for
   CAD-D4), and the coordinator's rule is that unused sketches are left to Gabriel. Alternative: re-attach Sketch3 to a
   new face. It has no meaningful target, and it would need its dangling dimension removed.
6. **Sketch dimensions: pivot-based, by relation where intent is clear.** `sketch_define` fully defined both outlines,
   but chained some positions off the lock-pin centre and the R0.1 breaks. Those were replaced:
   - positions as H/V from the pivot;
   - the front flank collinear across the keep-out;
   - the rear flanks tangent to the R3.05 boss (the boss–lug and boss–nose hulls).

   The lock pin, the pivot and the axle are dimensioned with the same values in each sketch. They are not linked across
   sketches, because a cross-sketch link to an absorbed sketch is fragile.
7. **Roller, axle and needle material: the SolidWorks "Alloy Steel" card**, as for every other hardened pin and
   fastener in the project. The library has no 100Cr6 / 52100 card. The real grade and hardness are in each part's
   `Material spec` property for the drawing. Alternative: a custom PX2 card, which CAD-D also declined for the sear.
8. **Distance4 re-pointed, not suppressed.** The equivalent face is unambiguous: the +Y cheek's outer face lies in the
   old face's plane. Nothing moved (all 211 components, Load and Preload, within 1.8e-12).
