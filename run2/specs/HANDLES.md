# HANDLES: wood handles, a Tensioner that doesn't need the handles, and three rear handle sketches

Gabriel 12-13, his words:
- "I've been thinking about doing the handles in wood. They're not really structural, in my current prototype I didn't even
  bother with the Riserclamp screws that go into the outside handles, only handle middle block. It would look good and save
  on machining time and cost."
- "Also the rear handle, I designed it quickly and never manufactured (not in the current prototype) but I think as drawn it
  will be a) to small to fit my hand in b) probably not ergonomic."
- "I think we should look at options for making the tensioner completely independent from the handle, maybe by extending it
  further back and having it clamped between the riser and handle middle. That's just an idea."
- "Real handle I'd like 3 cheap and easy drawings so I can choose one or a combination to turn into cad"

A study: no CAD edit, nothing applied to the twin, a test or a limit, and never Gabriel's files (read the exports in
`data/cad_exports/2026-12-07_p2` and `2026-12-12_CAD-SYNC2_raw`, the twin meshes, and STEP files). No SolidWorks needed.

## 1. What each handle carries today
Parts in `A. Handles`: HandleLeft, HandleRight (about 165 g each in 6061), HandleMiddle (94 g), HandleStock (171 g),
HandleSwivel (96 g), TopHandle (82 g), Tensioner, BoltSpring, CableKnob, screws. The mate graph
(`raw/cadz_mategraph_load.json`) puts the Tensioner against HandleLeft (concentric) and HandleRight (coincident), and
HandleStock and HandleSwivel on HandleLeft. Find the real load path, from the geometry and the screws, not the mates alone:
- for each handle, the force it carries in a normal shot (Ts, Tp from shot_dynamics or FE-BOW), while cocking (hand force
  up to 120 N, DESIGN_LOCK), in an unstopped dry fire (DRY-LOADS: Ts up to 3343 N at C E40 EA 270), and from the hand
  holding the bow;
- which part is the rear handle he means (check: HandleStock or HandleSwivel), with its size.
Say what is computed and what is a hand estimate.

## 2. Wood, handle by handle
For each handle: wood yes / no / only with a change, from the loads in 1. Use sourced properties for a hard wood (hard
maple, walnut, birch plywood; along and across the grain, bearing strength across the grain). Cover threaded inserts
(type and size) wherever a screw goes in, grain direction, crushing under the clamp screws, seasonal movement, and the mass
saved. A margin of 2 or more on wood's mean strength, since wood varies.

## 3. A Tensioner that doesn't need the handles
Options for carrying the cable load without the side handles. Gabriel's idea first: extend the Tensioner further back and
clamp it between the riser and HandleMiddle. Add one or two others if they're better. For each:
- the load path, and a margin at the normal shot and in an unstopped dry fire (hand calculation, then one quick FE on this
  PC for the best option only: under 3 GB, the lock file `C:/PX2work/fe_cache/heavy_solve.lock` (wait for it), two
  meshes if it decides);
- what changes: the Tensioner's shape and mass, the riser or HandleMiddle features, the cable path and knob travel (keep
  the slot and take-up), assembly, and machining with his tools (DESIGN_LOCK);
- how it fits with DRY-FIX's Tensioner wing result (`git show run2/DRY-FIX:docs/handoffs/DRY-FIX.md`; read only; don't
  edit DRY-FIX files).

## 4. Three rear handle sketches
Three different concepts, simple, cheap and easy to make (wood or simple aluminium, his mill). Each one a clear 2D
drawing: side view and one section, main dimensions in mm, the mounting points on the existing parts, the hand drawn in
outline to scale, and the mass. Size from sourced hand data: clear grip length at least 100 mm (110-120 better), a grip
30-40 mm thick (100-125 mm around), slightly oval, a pistol angle of about 15-20 degrees from vertical, room for the
knuckles. First measure today's rear handle against these numbers and say where it falls short. Concepts that can be
combined are welcome. Plain matplotlib or SVG is enough; no rendering.
Put the three PNGs and a one-page `HANDLE_SKETCHES.md` (each concept's numbers, pros and cons) in `docs/handles/`.

## Hand in
`docs/handoffs/HANDLES.md`: a plain summary first (a few short lines for Gabriel), then the tables, then `## Decisions`.
A card only if something is his to pick; the pick between the sketches is his anyway, so just list them.
