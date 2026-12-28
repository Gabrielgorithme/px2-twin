# CAD-RESYNC-HANDLE-2: the easier-to-mill handle parts reach the twin

## Why
HANDLE-EASY-CAD changes parts that CAD-RESYNC-HANDLE has already read in.

## Inputs to use, not re-derive
- `docs/handoffs/CAD-RESYNC-HANDLE.md` (scripts, order of steps, re-stamping), `docs/handoffs/HANDLE-EASY-CAD.md`

## Files
- Change: the CAD read and mesh set the twin serves, `data/cad_sync/`
- Must not change: physics numbers that don't depend on the handle; the look of every other part (`twin-look-2026-12-09`); `ops/`

## Steps
1. Read in the parts HANDLE-EASY-CAD changed, nothing else. Masses and centre of gravity old against new.
2. Draw, latched force and bolt energy unchanged, shown old against new.

## Done when
`cad_stale` lists none of the handle's parts.

## Size and budget
- Size: 1 agent-hour. Test budget: 20 min. Memory class: heavy. needs_sw: read. Audit tier hint: full

## Out of scope; stop and park if
The look of another part would have to change.
