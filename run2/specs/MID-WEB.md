# MID-WEB: the inner plate's thin web beside the carriage's notch holds a dry fire

## Why
GUIDE-HOLD (12-26, simulated): the 1.3 mm web of MidPlateV2 beside the carriage's notch yields on a sharp inside edge in a dry fire, in 2 runs of 30 today and 5 to 7 with the bolt guide held (about 1.24 to 1.37 of yield at 9 in 10, mesh not converged). Rule 28 is a real limit. MID-BR found no room to reshape the web; a rounded floor edge was not tried. Internal corners must be at least R0.6 anyway (his cutters).

## Inputs to use, not re-derive
- On branch run2/GUIDE-HOLD until it merges (read with `git show`): `docs/handoffs/GUIDE-HOLD.md`, `docs/dryfire/guide_hold/` (README 5, `plate_fe`, `loads.json`), `docs/handoffs/MID-BR.md`, today's CAD export

## Lock lines
Rule 28; DESIGN_LOCK "geometry first", his cutters (a floor-to-wall corner has no upper radius limit), internal corners; no sharp vertical inside corner; added metal follows the part.

## Files
- New: `docs/dryfire/mid_web/`, `docs/handoffs/MID-WEB.md`, one picture
- Must not change: his CAD; the carriage, the nut

## Steps
1. Read the edge as drawn: is it a real sharp corner in the CAD, and what would his cutter really leave there.
2. The largest rounded floor edge the carriage, slider and nut leave room for over their whole travel; and, if needed, the web a little thicker where nothing passes.
3. Solve both plates' web at the loads with the guide held and with it loose, two densities where u ≥ 0.6. Aim u ≤ 0.85 at 9 in 10. If geometry can't: one elastic-plastic run for the size of the mark, said plainly.
4. Exact dimensions for the CAD task and the strength in a normal shot and at latch, old against new.

## Done when
One shape with its numbers, the picture, and whether its CAD edit goes with the guide's screws in one save.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: light. needs_sw: none. Audit tier hint: standard. Both PCs restart at 08:30 on 12-26: nothing running past 08:05.

## Out of scope; stop and park if
A CAD edit, or a change to the carriage's travel.
