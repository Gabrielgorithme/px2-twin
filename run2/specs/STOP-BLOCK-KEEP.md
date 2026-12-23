# STOP-BLOCK-KEEP: the sear's printed stop block stays in place without relying on glue

## Why
Trigger review 12-22: the printed stop block (`StopBlock98A`) lost its key on 12-20; a drop of superglue on flexible TPU is all that keeps it on the steel backer bar. The glue carries no load when the sear lands, but if the block comes loose the sear lands on the bare bar. It is a printed part, so a shape that holds itself costs nothing to make.

## Inputs to use, not re-derive
- His CAD: `StopBlock98A`, `BackerFlatHSS2x4`, `MidPlateV2`, `Sear` (today's rounds, SEAR-ROUNDS-CAD), `Trigger Assembly`.
- `docs/handoffs/SEAR-ROUNDS-CAD.md`, `docs/handoffs/SEAR-STOP-RESOLVE.md`, `docs/sear_backer/`, `docs/stops_cad/`, `run2/lock/2_build.md` (stop block and backer bar lines).

## Lock lines
DESIGN_LOCK "Design target and limits" (geometry first, without asking), "CAD and hardware"; `run2/lock/6_solidworks.md`.

## Files
- Change: `StopBlock98A.SLDPRT` only, with a backup; `docs/cad/STOP-BLOCK-KEEP/`, `docs/cards/STOP-BLOCK-KEEP_done.png`, `docs/handoffs/STOP-BLOCK-KEEP.md`
- Must not change: the landing face, its thickness and its place; the bar, the plates, the sear

## Steps
1. Measure the free room round the bar and the block through the sear's whole travel. Output: table of gaps.
2. A lip or clip in the printed part round the bar that holds it with no glue: printable in Flexfill 98A with his nozzle, wall at least 1.2 mm, not on the side the block compresses, at least 0.3 mm from every moving part.
3. The block works as before: same landing face, stiffness changed by less than 5 % (hand or one coarse solve, `simulated, one density`).
4. Apply on a copy, check interference through the travel, then in his CAD. One picture, old against new.

## Done when
The block holds itself on the bar in his CAD with the room it needs, or the measured reason why there is no room, in which case the glue note in the build documents says how to check it.

## Size and budget
- Size: 1 agent-hour.
- Test budget: 5 min
- Memory class: sw
- needs_sw: edit
- Audit tier hint: full

## Depends on
- CLAMP-BORE only for the SolidWorks lane; nothing else.

## Out of scope; stop and park if
Any other part would have to change.
