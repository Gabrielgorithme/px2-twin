# HOLDER-SLIP: does the rear limb holder survive a dry fire when its screws slip?

## Why
Every dry-fire figure of the rear limb holder (u 0.81 to 0.83) comes from a model with the holder glued to the riser. The limb pushes with 3920 N; the three M4 hold about 2100 N by friction (assumed), so the joint slips onto the screw shanks. The glued edge also reads 368 to 391 MPa at two corners against 276 yield, left out of the verdict as an effect of the glue. FIELDS-TODAY's audit (12-25) asks for the real joint. New input since it was settled: the load went from 3585 to 5050 N at the cable (DRYFIRE-SETTLE 12-24).

## Inputs to use, not re-derive
- `docs/fe/fields_today/solve.py` (today's shape, loads, cached solves), `docs/handoffs/FIELDS-TODAY.md`, `docs/handoffs/FE-RISER.md` (joint, friction), `docs/handoffs/DRYFIRE-SETTLE.md` (loads), `docs/handoffs/DRYFIRE-REJUDGE.md`.

## Lock lines
Rule 28 in `run2/lock/0_rules_and_sources.md`; DESIGN_LOCK "Precision".

## Files
- New: `docs/dryfire/holder/`, `docs/handoffs/HOLDER-SLIP.md`
- Must not change: his CAD, the twin, other studies

## Numeric rules
- Ledger #28

## Steps
1. Holder and riser edge with contact and friction, screws with preload, shanks in their holes with the drawn clearance: 3920 N in a dry fire, and the normal shot. Friction 0.1 and 0.2; clearance taken up on one screw first and on all three.
2. Stresses: slot corner, the two former glued corners, the screw holes (bearing), the M4 (shear with bending), the riser's threads. Two densities where u is 0.6 or more. How far the holder moves, and whether it comes back.
3. Verdict per spot against yield and u 0.85, old (glued) against new.
4. If something yields: the smallest change that fixes it (dowel, tighter holes, a lip on the riser, larger screws, radius), within his machining, with its result. Design only: a follow-up task draws it.

## Done when
The handoff says in one line whether the holder and its screws hold a dry fire, with the numbers above.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: medium (solves on Winder). needs_sw: none. Audit tier hint: full

## Depends on
- FIELDS-TODAY: its solve script and today's shape

## Out of scope; stop and park if
A change he would see on the bow, or one that costs money: park with one picture.
