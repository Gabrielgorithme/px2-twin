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
