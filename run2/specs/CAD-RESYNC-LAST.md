# CAD-RESYNC-LAST: the twin and the machining files take in the last strength edits (dry-fire gains, stronger cam)

## Why
DRYFIRE-GAINS and the stronger cam save his CAD after CAD-RESYNC-NEXT has run. The machining files and the twin must show the parts he will cut.

## Inputs to use, not re-derive
- `run2/specs/CAD-RESYNC-NEXT.md` (steps, files, limits) and `docs/handoffs/CAD-RESYNC-NEXT.md` (what it did, its scripts).

## Lock lines
`run2/lock/6_solidworks.md`; DESIGN_LOCK "CAD read-back first".

## Files
- Read: his CAD, read-only
- Change: as CAD-RESYNC-NEXT, for the parts saved since its read; `docs/cad/CAD-RESYNC-LAST/`, `docs/handoffs/CAD-RESYNC-LAST.md`
- Must not change: any CAD file; older mesh sets; `reference.json` accepts (write the commands, don't run them)

## Numeric rules
- Ledger #13, #19

## Steps
1. Read his CAD: what changed since CAD-RESYNC-NEXT's read. A change nobody listed is named first. Output: table.
2. Its steps 2 and 2b for those parts: STEP, meshes under a new id, old machining files archived. Output: part, dates, volume against SolidWorks.
3. If the cam changed: re-derive what `cad_stale` lists behind it (cam outline, tracks, mass and inertia), bolt energy and string clearance old -> new. Energy stays over 11 J.

## Done when
`cad_stale` shows no live row behind the CAD except the reference row waiting on accepts.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 30 min.
- Memory class: heavy
- needs_sw: read
- Audit tier hint: full

## Depends on
- DRYFIRE-GAINS, CAM-STRONGER and its CAD edit (the coordinator adds that task here).

## Out of scope; stop and park if
A changed computed value that is not explained by the edits.
