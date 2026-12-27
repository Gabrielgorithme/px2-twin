# SMALL-PARTS: bolt hold arm, sear cheeks and eccentric bush, better and simpler

## Why
Gabriel 12-27, on the pictures `pic_hold_arm.png` and `pic_sear.png` (and the lever's ring, which is LEVER-RING): "Yes to all 3", asked as going into his CAD if they pass their strength and clearance checks. Source: `C:/PX2work/scratch/mill_all/small/DESIGN.md`, `changes.json` (read only).

## Inputs to use, not re-derive
- That folder; `git grep -n -i "BoltHold\|sear\|EccentricBush" -- docs/established docs/handoffs run2/lock`; trigger and sear loads in `px2_twin/effort/rows.json`

## Lock lines
`run2/lock/6_solidworks.md`: the feature that makes the shape is corrected, named round dimensions, copies first, backup. u 0.85. The trigger nut is frozen; the trigger's shape and feel stay as validated.

## Files
- Change in his CAD: `BoltHoldArm`, `BoltHoldBracket`, `Sear` (both halves), `EccentricBush`; the washers, stop pin and screws they make useless, out of the assembly; `TriggerLeft`/`TriggerRight` only the two blind holes of the release block's pin, 1.0 to 1.1 mm; shopping and screw lists (also line P35, which still says the sear plates come from his steel plate); a change record with its line in `classification.json`
- Must not change: every other file (hashes); trigger geometry and kinematics

## Steps
1. CAD read-back of each claim; drop what is wrong and say so.
2. **Hold arm:** stop screw in the bracket 7 mm ahead of the pivot, plain arm. Check: the nut's whole real range of turn (one angle left 0.15 mm), stop sleeve, string and carriage at the rear stop, bolt loading, the arm lifted by the carriage, foot still 0.15 mm above the tang, arm and tongue strength (9 N at the stop), and that a hex key reaches the screw.
3. **Sear:** cheeks 0.3 mm thicker inside, two washers out. Check: gap to the release block over the whole swing (0.46 mm drawn), roller's side play the same, its ends rubbing on greased 7075 against today's washers (wear, friction on the pull), sear strength no worse, mass and timing negligible (number).
4. **Eccentric bush:** one straight slot in line with the offset; the adjustment range and its lock unchanged.
5. A change that fails its check stays out: report it, apply the others.
6. Apply, fits, 0 errors, one picture old against new.

## Done when
Each of the three changes is in the CAD with its checks passed, or left out with the reason; 0 rebuild errors.

## Size and budget
- Size: 4 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`). One heavy calculation on this PC at a time, the rest on Winder.

## Out of scope; stop and park if
The trigger's pull, feel or safety would change.

## Work done ahead
A subagent works ahead on this task since 12-27 18:45: `C:/PX2work/scratch/ahead/SMALL-PARTS/` (`AHEAD.md`, read only for you). If the page is there, start from it: check its shape against the live CAD and its loads and solves against their sources, then apply; don't solve again what holds. If it isn't there yet, begin with the CAD read-back and look again. Its numbers count only once you have checked them.

## Split, 12-27 19:00 (wins over the lines above)
SolidWorks was reserved 70 % of its time by tasks that were calculating. So this task doesn't open SolidWorks: it ends with the exact shape, margins old against new, clearances, and one edit script per change in `docs/cad/SMALL-PARTS/` (reads the live geometry back first and stops if it isn't what the design assumed; corrects the feature that makes the shape, named round dimensions; reads the result back). `SMALL-EDITS-CAD` runs the scripts. The CAD read-back steps above become checks inside the script; geometry here comes from the newest export and records.

## Bench walk of the body (12-27, `C:/PX2work/scratch/ahead/BENCH-BODY/AHEAD.md`; check it)
- Hold arm: the stop screw's socket faces up, so it can be set with the arm lifted. Today's M2 set screw can't be reached at all.
- Bush: a slot in line with the offset ends up under the lever's hub at the set point (214 to 222 degrees, the hub covers 140 to 228); across the offset it can be turned with the lever mounted. Check and choose.
