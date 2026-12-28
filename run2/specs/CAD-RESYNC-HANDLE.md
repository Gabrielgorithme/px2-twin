# CAD-RESYNC-HANDLE: the folding handle reaches the twin

## Why
The folding handle Gabriel chose is in his CAD after HANDLE-CAD-ASM; the twin still shows the swivel handle and the old rear grip.

## Inputs to use, not re-derive
- `docs/handoffs/CAD-RESYNC-MOUNT.md` (the last read-in: its scripts, order of steps and re-stamping of `data/cad_sync/derived.json`), `docs/handoffs/HANDLE-CAD-ASM.md`
- `docs/handoffs/RISER-FRONT-HOLE.md`: the risers' front hole
- `docs/handoffs/LEVER-MAGNET.md`: magnets, hand bar, middle plates
- `docs/handoffs/LEVER-RING.md`: the cocking lever's parts changed too
- `docs/handoffs/SMALL-PARTS.md`: bolt hold arm, sear, eccentric bush

## Files
- Change: the CAD read and mesh set the twin serves, `data/cad_sync/`, the pages that name the old handle's parts
- Must not change: physics numbers that don't depend on the handle (list old against new: draw, latched force, bolt energy must be identical); the look of every other part (`twin-look-2026-12-09`); `ops/`

## Steps
1. Read-in as the last resync did; old handle parts out of the lists, new ones in with material and mass.
2. The twin shows the handle down at rest and folded for cocking, if the cocking view already moves the handle or its arm; otherwise down only, and say so. No new interface element.
3. Clearance page and part lists: new parts named in plain words. Mass and centre of gravity updated.
4. Speed: page load and frame time within 5 % of before (many knurl triangles: use a lighter mesh with a normal map or decimation).

## Done when
`cad_stale` lists none of the handle's parts, the twin shows the new handle, the unchanged numbers are shown unchanged.

## Size and budget
- Size: 2 agent-hours. Test budget: 20 min. Memory class: heavy. needs_sw: read. Audit tier hint: full

## Out of scope; stop and park if
The look of another part would have to change.

## One read-in for everything (12-27)
Runs after HANDLE-EASY-CAD (the handle's final parts, `docs/handoffs/HANDLE-EASY-CAD.md`) and SMALL-EDITS-CAD (`docs/handoffs/SMALL-EDITS-CAD.md`; the ring, magnets, bolt arm and sear), so the handle parts as first drawn are never read in. It replaces CAD-RESYNC-HANDLE-2: do that page's steps too (`run2/specs/CAD-RESYNC-HANDLE-2.md`). RISER-FRONT-HOLE only if it was applied. SolidWorks only for the read: all reads first, commit, tell COORDINATOR "SolidWorks free", then work from the record.

## From HANDLE-CAD-ASM's audit (12-27)
Handle down, the cocking arm hits the grip about 96 degrees into its 132.7. The twin shows cocking with the handle folded (or says so); check no view shows the arm passing through a lowered handle.

## Remove the temporary exemption (coordinator, 12-28)
CAD-RESYNC-MOUNT merged with the new handle still missing from the twin. For that, three rows of `data/cad_sync/derived.json` and `data/cad_sync/pending/2026-12-27_resyncmount.pending.json` carry `waits_for: CAD-RESYNC-HANDLE`. Take up the handle, then delete every `waits_for`, close that pending file with the accepts, and accept the removal of `TopHandle` and `HandleSwivel`. Done when `git grep waits_for -- data` is empty and `merge_problems` is empty for your branch.
