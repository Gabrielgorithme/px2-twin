# CLOSER-CLEAR-CAD: the carriage's closer no longer squeezes the nut at the end of the stroke

## Why
TWIN-TRUTH-FIX (docs/handoffs/TWIN-TRUTH-FIX.md, `docs/latch_margin/margin.json`, key `pinch`): on the drawn parts the closer bushing presses the closed nut onto the midarm 0.30 mm before the rear stop (simulated, rigid outlines, from the CAD export). The latch has caught 0.63 mm earlier, so nothing is gained by it: the lever's force goes into nut, bushing and midarm.

## Steps
1. Confirm it in SolidWorks on a copy: carriage at rear pin x -183.52, nut closed against the midarm; interference between bushing, NutV2 and PlateMidarmV2. If there is none, stop: write down why the study differs, change nothing.
2. Take the smaller change that clears it: about 0.5 mm off the bushing's nut side, or the closer's pin hole about 0.5 mm forward. **NutV2 is frozen and ordered, never touch it; the midarm stays too.** Say how he makes the part; no thin wall, no shape that fits only one way round unless it can't be put in wrong.
3. Latch margin again on the new shape with the study's own script, and 1000 builds with its bands: catches at least 0.3 mm before the stop, no pinch at nominal; say how many builds still pinch and by how much.
4. Rehearse on copies on Winder, back up, then his CAD: correct the original sketch, named round dimensions, rebuild clean (skill `solidworks-2025-mcp`).

5. How deep (TWIN-TRUTH-FIX's audit): 0.5 mm off the bushing leaves about 0.37 mm of latch margin. The study's bands need 0.22 mm for 99 of 100 bows, 0.49 mm with every tolerance at its worst, so a worst-case bow would no longer latch. 0.4 mm still pinches by 0.01 mm. Compare a smaller cut, a cut on the nut side only and the moved hole, and take the one that keeps the most margin without a pinch.

## Done when
No interference at the rear stop, margin from step 3, backup path and old against new in the handoff.

## Size and budget
- Size: 1.5 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
The nut, the midarm, the rear stop. Park if neither change clears the pinch and keeps 0.3 mm.
