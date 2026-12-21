# PLATE-R075-CHECK: every PlateSliderV3_M corner that relies on the r 0.75 cutter is known and written down for cutting

## Why
PLATE-FIX: the head pocket floor-to-wall corner passes fatigue only with the r 0.75 corner-radius end mill (margin
1.12 at E37; 0.98 with r 0.5), and MARGIN-SWEEP counts on r 0.75 in the window corner (u 0.896 at E37). Neither is
on a drawing (precut note 1, notes triage 2.11; `git grep "head pocket"` finds no manufacturing file, 12-21).

## Inputs to use, not re-derive
- `docs/handoffs/PLATE-FIX.md` items 1 and 6, lines 17-20, 119-134, 198-209 (r 0.75 / r 0.5 stresses, converged).
- `docs/margin_sweep/REPORT.md:77` (window corner r 0.75).
- His cutters: r 0.2, 0.5, 0.75 (DESIGN_LOCK "CAD and hardware").

## Lock lines
`run2/lock/6_solidworks.md` (read-only use); `run2/lock/2_build.md` "Machinable corners".

## Files
- Read: PlateSliderV3_M (and its mirror if separate) in his CAD, through the SolidWorks MCP, read-only.
- Change: `docs/mfg/MACHINING_NOTES.md` (new: one section per part, cutter per corner); `docs/handoffs/PLATE-R075-CHECK.md`.
- Must not change: any CAD file (open, measure, close without saving).

## Steps
1. Open the part read-only; list the head pocket floor-to-wall edges and the window internal corners with their CAD
   radius (0 = sharp, cutter decides). Output: table, part hash before/after identical.
2. For each corner: cutter required, and the PLATE-FIX/MARGIN-SWEEP margin that depends on it.
3. Write the machining note ("head pocket floor: r 0.75 corner-radius end mill"; window corners: r 0.75).
4. One picture of the part with the r 0.75 corners marked (`sw_screenshot`).

## Done when
The table covers every corner PLATE-FIX or MARGIN-SWEEP rates; the note exists; CAD hash unchanged.

## Size and budget
- Size: 1 agent-hour.
- Test budget: 5 min (docs only).
- Memory class: medium (SolidWorks open).
- needs_sw: read
- Audit tier hint: light

## Depends on
- none (start when SolidWorks is free; TRIG-INSERT holds it until it merges)

## Out of scope; stop and park if
A rated corner is drawn with a radius none of his cutters makes, or r 0.75 cannot reach it: report with the picture,
no CAD change.
