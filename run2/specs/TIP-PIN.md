# Spec for TIP-PIN: a positive hold for the limb tip in its clamp (cross pin)

Added 2026-12-03 19:30 by the coordinator. Gabriel approved a cross pin at the limb tip ("Cross pin OK for limb tip").

## Why
The independent audit (`C:\PX2work\run2_state\research\audit_fable.md`, worry 4) found the problem:
- the limb tip sits in a clearance slot in the tip clamp, with a stop in one direction only (`docs/handoffs/STR-08.md` near line 164);
- BAL-04 gives the sizes of the after-shot and dry-fire loads, not their directions;
- if the tip load reverses during the shot or a dry fire, only the strings keep the cam on the limb.

A cross pin near the tip, where the limb barely bends, is a cheap positive hold.

## Do
1. **Find the direction of the tip-clamp load.** From the twin's existing outputs (BAL-04, STR-03, STR-08), give its direction in brace, at full draw, through the shot and in a dry fire. Say whether it ever reverses, and by how much. Reuse existing scripts and outputs: no new physics.
2. **Size the cross pin:**
   - a bought steel dowel or a ground pin;
   - its diameter, position along the limb (where the strain is lowest) and the hole in the limb stack;
   - the limb net section and bearing at the hole, against the 0.77 % strain limit and the limb material (STR-08, DESIGN_LOCK §2);
   - the pin in double shear at the worst reversed load, with a hobby-sensible margin;
   - the clamp holes.
   Hand formulas are fine. Keep it simple: one pin per tip.
3. **Draw it in SolidWorks:**
   - the holes in the limb tip and in the tip clamp, and the pin part (DESIGN_LOCK §6 applies: backup zip, originating sketches edited with sketch_define, design-intent dimensions, save after each feature, zero rebuild errors);
   - the aluminium clamp follows Gabriel's machining rule (lying flat, corners ≥ R1.1, through holes only).
   - Nothing else moves (position snapshot compared).

## Machining reality
Gabriel's machine is a Genmitsu CNC with a VFD, linear rails and ball screws, with AliExpress end mills and no gage blocks. Use hole fits his machine can hold:
- drill undersize and ream, or use a bought slip-fit dowel;
- no H7 bands that need precise metrology.

## Output
- `docs/handoffs/TIP-PIN.md`: the load direction table, the pin sizing, the CAD change list and `## Decisions`.
- `docs/cad/TIP-PIN.md`: per feature, what changed.

## Re-scope (coordinator, 12-04 18:35): step 1 is done, the pin stays but is small

Gabriel asked whether the end cap is enough. A quick run of the twin's own shot model answered step 1 (`docs/tip_load/tip_axial_table.md`, script `tip_axial.py`; N < 0 pushes the limb into the cap):
- **With a bolt it never reverses, but the margin is thin:** least push −51 N (154/250 gr), −10 N (400 gr, bounce back after the stop), −2.4 N at the soft string (EA 75 kN).
- **A dry fire reverses it:** +7.4 N for 0.40 ms (EA 300/1200 kN), **+30.5 N for 1.37 ms** at EA 75 kN, mid-stroke. Cause: the string goes slack and the tip assembly's own inertia pulls outward.
- Not modelled: limb vibration modes, string waves, ring-down after the first stop. These can move tens of newtons either way.

So the pin is kept as a positive hold, sized for the reversed load, not for the kN loads (those are compressive, into the cap). **Do not redo step 1;** cite the table. Steps 2 and 3 change like this:
- **Design load:** 150 N reversed, per cam (shared by the two limb tips as the model shares it), i.e. about 5x the 30.5 N worst case, covering the unmodelled modes and ring-down. Check the pin, the limb hole and the clamp holes at that load, with a normal margin.
- **Smallest pin that is easy to buy and to drill:** a Ø2 to Ø3 hardened dowel (ISO 8734 m6, same family as DESIGN_LOCK's Ø3 dowels) is expected to be ample. Prefer the size that costs the limb the least: the hole must sit where the limb strain is lowest (near the tip, inside the clamp), and the limb net section with the hole must stay under the 0.77 % strain limit at full draw and the rear stop (STR-08).
- **The limb hole (Gabriel, 12-04: "negligible, the limb gets almost no bending there"):** put it inside the clamp, near the end face, where the bending moment goes to zero. Confirm that in a few lines: the moment and strain at the hole from the elastica at full draw and the rear stop (well under the 0.77 % limit, net section included), the edge distance to the end face and the sides, and the bearing at 150 N. State how it is drilled in the limb laminate (DESIGN_LOCK §2). No FE, no long study; only if a number surprises, stop with needs_human.
- **Keep every function** of the clamp and the limb tip (seat, end cap, axle bore, the clamp's machining in Gabriel's two set-up rule for the LimbClamp, DESIGN_LOCK §6): list them with numbers before and after.
- Step 3 (CAD) as written.
