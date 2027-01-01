# HANDLE-KEY-STATE: does the handle's key really hold in only one way?

## Why
The audit of CAD-RESYNC-REAR left one open point. On one mesh of the saved handle the key tips the other way and bears on the lip's front edge (lip u 6.3, key 2.9, grip halves 1.1 to 1.2). Two other meshes agree on u 0.77 or less. It was put down to the solver, not proven. Both parts are marked ready to cut.

## Inputs to use, not re-derive
- `docs/handoffs/CAD-RESYNC-REAR.md` (Decisions, the two `not_used` solves), `handle_halves.json`, the scripts and meshes named there.
- The follow-up of 1 January 2027, 23:35, quoted in that handoff's audit note.
- `docs/handoffs/HANDLE-KEY-SEAT.md` (29 December): springs, free play and milling errors of the key, and why the lip is slightly round. Its errors are the ones to use in step 2.

## Steps
1. Repeat the odd mesh with the load put on in steps from zero, with the same contact settings as the accepted solves, and check how deep the contact sinks (accepted 0.003 mm, odd one 0.049 mm). Does it settle like the others?
2. Take the accepted state and push it towards the odd one: key started at the far end of its free play each way, play at both ends of its tolerance, load line a little off centre. Does the key ever tip the other way and stay there?
3. Judge: a solver state (say what in the settings caused it, and guard against it in the script with a check on sinking and on the side of contact), or a real second position (then the worst row counts, with its u).
4. Write the answer in the handoff and in the two rows of `docs/mfg/CUT_GATE.md`. If it is real: both rows back to not ready, and propose the smallest shape change with its solve. Do not edit the CAD.

## Lock lines
DESIGN_LOCK on the handle; the 400 N knock is an assumption and stays so labelled.

## Files
- Change: the handle's solve script, its records, CUT_GATE rows, handoff
- Must not change: his CAD, the twin's look, any limit

## Numeric rules
Design target 0.85, simulated.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 2.5 agent-hours. Test budget: 10 min. Memory class: heavy. needs_sw: none. Audit tier hint: full.

## Depends on
- CAD-RESYNC-REAR: the saved handle and its solves

## Out of scope; stop and park if
A CAD change (propose it, with a picture on the bow). New loads.
