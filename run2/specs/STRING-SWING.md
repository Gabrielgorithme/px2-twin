# STRING-SWING: the string's real peak in a dry fire, with the bolt guide in its way

## Why
DRYFIRE-SETTLE stopped at 8 ms and gave the string 2630 N. DRYFIRE-COUNT ran 60 ms and finds 3130 N at 20 ms on the second swing (3980 N in the high corner), over the string's assumed 3091 N, and puts the cam's string post neck at u 1.64 linear instead of 1.38. On the way to that peak the string passes through the bolt guide, and that contact is left out. Rule 28's typed loads still say 2630 N.

## Inputs to use, not re-derive
- `docs/dryfire/count/` (`ring.json`, README), `docs/dryfire/settle/` (model, `runs.json`), `docs/handoffs/DRYFIRE-RING.md`, the bolt guide as in his CAD (BOLT-GUIDE-WALL-CAD, `px2_twin/sims/bolt/`).

## Lock lines
Rule 28 (`run2/lock/0_rules_and_sources.md`); `run2/lock/2_build.md` "Settled 12-24 (DRYFIRE-SETTLE)". New input: 60 ms of ringing instead of 8.

## Files
- New: `docs/dryfire/swing/`, `docs/handoffs/STRING-SWING.md`; change: `px2_twin/effort/rows.json` dry-fire loads and their pins (step 5), `docs/dryfire/count/` (step 6)
- Must not change: his CAD, the rest of the twin, rule 28 (propose the new row's text; the coordinator writes it)

## Numeric rules
- Ledger #28

## Steps
1. Where the string goes after the first swing: does it reach the bolt guide, plates or carriage, when, and how fast.
2. The second swing with that contact (stiff and soft bounds, friction range) and without it; losses over a sourced range; time step and string mesh halved. String and cable peaks each with their time.
3. If the string hits the guide: the force on the guide and whether it holds.
4. The dry-fire design loads that follow: string, cable, axle, limb end, with a band. If the string's peak moves: string on 3091 N, cam string post neck with permanent strain (existing deck, solves on Winder), and the bearings, old against new. The count per part where it changes (`docs/dryfire/count/life.py`).

5. List every place the 2630 N is typed (`px2_twin/effort/rows.json` design_case.dry_fire, DRYFIRE-SETTLE's string row) with its new value; change the Effort rows and their pins here if the peak moves, old against new.
6. Cam axle (audit of DRYFIRE-COUNT): its count uses 1780 MPa in bending at 4750 N, while the clamp contact solve reads 2258 (`docs/dryfire/settle/parts_fe.json` clamp_s): real bending or the edge of the contact? Correct the count (about 1000 or 190).
7. Cables in normal shots (`docs/dryfire/count/others.json`): 2740 shots at 4777 N of strength, 7090 at 7200 N, on another rope's curve, within a factor of 5, against the 5000-shot life. Check it, and give a plain replacement interval for the string sheet with its label, beside the usual advice of string makers.

## Done when
One string load with a band and its reason, and the proposed text for rule 28.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Depends on
- DRYFIRE-COUNT: its model and results

## Out of scope; stop and park if
A change of shape, string or cable.
