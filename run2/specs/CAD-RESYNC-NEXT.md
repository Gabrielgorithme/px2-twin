# CAD-RESYNC-NEXT: the twin, its meshes and the CAD reference match his CAD after this round of saves

## Why
His Tensioner fillet (saved 12-21 19:49), KNOB-M6X20-CAD and possibly TRIG-SELFHOLD (trigger shape) change the CAD; stale geometry fed a day of reviews on 12-18. If he approves the trigger trim (G1), the coordinator adds TRIG-STOP-TRIM as a dependency before this starts.

## Inputs to use, not re-derive
- Method and files: `docs/handoffs/CAD-RESYNC-1220.md` (mesh id, trigger packs, `cad_sim_deps`), `docs/cad/CAD_SYNC.md`.
- `data/cad_sync/reference.json` and the six open refusals: the coordinator runs the accept list of that handoff before this task.

## Lock lines
`run2/lock/6_solidworks.md` ("Sim outlines from the CAD"); DESIGN_LOCK "CAD read-back first".

## Files
- Read: his CAD, read-only
- Change: `data/meshes/px2_<read date>/` (new id), `data/cad_sync/`, `data/twin/builds/p2_sized.json` (mesh id), re-baked packs, `docs/cad/CAD-RESYNC-NEXT/`, `docs/handoffs/CAD-RESYNC-NEXT.md`
- Must not change: any CAD file; older mesh sets; `reference.json` accepts (write the commands, don't run them)

## Numeric rules
- Ledger #13
- Ledger #19, guideline

## Steps
1. Read his CAD: changed files against the 12-21 read, with what changed. A change nobody listed is named first. Output: table.
2. Export STEP and meshes under a new id; volumes within 0.01 % of SolidWorks. Point p2_sized at it.
3. Re-derive what `px2_twin.cad_stale` lists as behind; re-bake the trigger packs if a trigger file changed. Output: cad_stale before and after.
4. Measure the trigger over-travel margin on the new meshes (was 0.74 deg). Output: deg and mm.

## Done when
`cad_stale` shows no live row behind the CAD except the reference row waiting on accepts; the twin shows the new parts; accept commands written and checked on a copy.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 30 min.
- Memory class: heavy
- needs_sw: read (measure and export; saves nothing)
- Audit tier hint: full

## Depends on
- KNOB-M6X20-CAD, TRIG-SELFHOLD: reads the CAD those tasks save.

## Out of scope; stop and park if
His CAD changes during the read, or an unlisted change touches a stressed part: finish the read, then park with the list.
