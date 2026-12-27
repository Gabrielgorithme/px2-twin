# SMALL-EDITS-CAD: the lever ring, the magnets, the bolt arm and the sear go into the CAD in one session

## Why
One SolidWorks session for four small changes instead of three separate ones (`C:/PX2work/scratch/ahead/CAD-LANE/AHEAD.md`). Gabriel said yes to these changes on 12-27 ("Yes to all 3"; magnets: "Nope that's great"), each if it passes its checks.

## Inputs to use, not re-derive
- `docs/handoffs/LEVER-RING.md`, `LEVER-MAGNET.md`, `SMALL-PARTS.md` and their scripts in `docs/cad/<ID>/`. A change its task left out stays out.

## Lock lines
`run2/lock/6_solidworks.md` (backup, copies first, saves, crash list); `run2/lock/2_build.md` "Yes to all 3".

## Files
- Change in his CAD: only the parts those three handoffs name, and the assemblies that hold them; `docs/cad/SMALL-EDITS-CAD/`, change records with their lines in `classification.json`, the shopping list lines the three handoffs name
- Must not change: every other file (hashes before and after), `NutV2`

## Steps
1. Before SolidWorks: read the three handoffs, check the scripts against each other (same lever, same body plates), prepare everything.
2. Order: LEVER-RING, LEVER-MAGNET, SMALL-PARTS. For each change: back-read, edit on a copy, then the real file, rebuild, read back, **save, note it in its own change log**, next. A change whose back-read or check fails stays out and doesn't hold up the others.
3. A result that no longer matches its strength model: leave the change out and say so; don't solve while SolidWorks is reserved.
4. One check of the whole bow at the end: 0 errors, clashes, lever's full swing with the carriage, nut and trigger.
5. As soon as the last save and check are done, tell COORDINATOR "SolidWorks free", then write pictures, records and handoff.

## Done when
Every change that passed is in the CAD, saved one by one, 0 rebuild errors, one picture old against new per change.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
Two of the changes can't both go in.

## Also (12-27)
FRONT-SAFE's script for the printed cushion (hole closed) runs in this session; so does its small dot on the string side of each cam, if it found no shape that makes the swap impossible (Gabriel's yes, 12-27).
