# CAD-RESYNC-MOUNT: the twin takes in the new cable mount

## Why
DRYFIRE-PARTS-CAD draws the slimmer, dry-fire-proof mount (Tensioner, cable knob, knob screw; Gabriel 12-25). CAD-RESYNC-LAST ran before it so that the rest of the twin did not wait. This reads in those parts only.

## Inputs to use, not re-derive
- `docs/handoffs/CAD-RESYNC-LAST.md` (steps, scripts), `docs/handoffs/DRYFIRE-PARTS-CAD.md` and `docs/handoffs/DRYFIRE-PARTS-SLIM.md` (shape, stresses, clearances).

## Lock lines
`run2/lock/6_solidworks.md`; `run2/lock/2_build.md` "Tensioner in 15 mm stock".

## Files
- Read: his CAD, read-only
- Change: as CAD-RESYNC-LAST, for these parts; `docs/cad/CAD-RESYNC-MOUNT/`, its handoff
- Must not change: any CAD file; `reference.json` accepts (write the commands, the coordinator runs them)

## Numeric rules
- Ledger #13, #19

## Steps
1. Read-back: what changed since CAD-RESYNC-LAST. A change nobody listed is named first.
2. Meshes, masses, screws and the cable's end point and length of these parts in the twin, old against new; draw force, latched force and bolt energy old against new.
3. The effort rows of the Tensioner, knob lip and knob screw from the solve of the saved shape, with part file and hash.
4. Stress pictures of the Tensioner and cable knob on the saved shape; drop their "older shape" marks (`tests/test_field_shape.py` `OLDER`).
5. Safety button and cable clearances in Play over the whole cycle.

6. The same for the two rear limb holders (HOLDER-CAD): meshes, masses, effort rows and stress picture from the slipping-joint solve of the saved shape, which replaces the glued one.
7. The same for the inner plates (PLATE-CAD), and the bolt guide and outer plates if they changed: meshes, masses, effort rows, stress picture. Sweep the nut's turn against the new guide on the saved CAD (0.94 mm by hand in GUIDE-GLUE; the guide's rear underside is now 0.5 mm lower).
8. `data/string_spec.json`, cable entry: it still has the old mount (knob groove floor R6, eye loop 55.59 mm, take-up at the Tensioner dial). Now: floor diameter 15.0 to 17.4, a 75.9 mm eye loop closed at 22, a plain hole (`docs/handoffs/MOUNT-TAKEUP.md`, BUILD_STRINGS.md). Re-check everything that reads it.
9. The mount's arm pocket is at u 0.847 at 5050 N: if this read-in raises the dry-fire cable force or moves the pull height, say so and solve that spot again (`takeup.py` hole_small, sub).

## Done when
`cad_stale` lists none of these parts, and the numbers above are in the handoff.

## Size and budget
- Size: 1 agent-hour. Test budget: 20 min. Memory class: heavy. needs_sw: read. Audit tier hint: full

## Depends on
- DRYFIRE-PARTS-CAD: the parts it reads
- CAD-RESYNC-LAST: its scripts and the same data files

- EFFORT-EYE-AXLE, FIELDS-TODAY: same rows and marks
- MOUNT-TAKEUP: the mount's last edit
- HOLDER-CAD: the holders' last edit
- HOLDER-PINHOLE: the holders' and riser pin hole's last edit
- PLATE-CAD: the plates' last edit
- GUIDE-LUG: the bolt guide's last edit

## Out of scope; stop and park if
A changed computed value that these parts don't explain.

## SolidWorks only for the read (12-27)
The last resync held SolidWorks 109 min for 10 min of use. So: all reads first in one go (record, STEP, clearances of steps 5 and 7), commit them, then tell COORDINATOR "SolidWorks free" and work from the record. The new folding handle is already in his assembly: record it, but its take-up is CAD-RESYNC-HANDLE's.

## Last session: wording only (coordinator, 12-28)
Don't open SolidWorks, solve nothing. The coordinator has already corrected the inner plates' lines in the handoff, run the accepts, stamped the repaired riser after a read-back (269 parts, none moved) and added a narrow temporary exemption to `merge_problems` (`waits_for`, handle's files at today's hash; test included). Read those commits, check they are right, and close with the facts restated: the plate's 197 MPa is "cocking, 140.7 N of string"; its governing case is PLATE-CAD's dry fire, u 0.85 at 9 in 10, worst 1.13.
