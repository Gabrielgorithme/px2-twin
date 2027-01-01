# STRING-RUB: does the string or a cable really touch the slider or a cam?

## Why
`string_clearance.py` on `p2_sized` still lists ten groups, the same before and after knob B. The largest: the string 1.57 mm inside the slider plates, the cable 1.08 mm inside the left cam after the shot.
A real rub wears the string; a drawing fault only looks wrong. Nobody has said which each one is.

## Inputs to use, not re-derive
- `docs/handoffs/CAD-RESYNC-KNOB.md`, `px2_twin/web/3d/checks/string_clearance.py`, `docs/handoffs/DRYFIRE-RING.md` and `TEST-TRUTH.md` (the tool's old faults), `docs/handoffs/KNOB-B-CAD.md` (drawn cable 4.0 mm3 into the cams in CAD).

## Steps
1. List the ten: part, where on it, when in the cycle, depth, left and right.
2. For each, find the cause from the shapes: wanted contact (a groove, a seat, a hook that holds the string), cord drawn off its true path, string bulge or flattening not drawn, the slider or cam at a wrong place at that moment,
   or metal that really stands in the string's way. Check the real ones against his CAD export at the same position.
3. Fix drawing faults in the twin where the fix is small and local; what he sees changes only by the cord no longer passing through metal. Wanted contacts go in the tool's list with their reason, never by raising its tolerance.
4. A real rub: report place, depth, moment and the smallest cure in geometry, with a picture. No CAD edit here.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 1.5 agent-hours. Test budget: 15 min. Memory class: medium. needs_sw: none. Audit tier hint: full.

## Depends on
- CAD-RESYNC-KNOB merged: its mesh set, rows and drawn cable. Merge main into the branch first if it is not in there.

## Out of scope; stop and park if
CAD edits; new string or cam physics; a fix that changes the string's forces or the shot.
