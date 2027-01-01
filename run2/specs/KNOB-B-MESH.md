# KNOB-B-MESH: knob B's margins, settled on a finer mesh

## Why
Knob B is in his CAD since 1 January. Three of its figures still climb with the mesh, and he was told "the knob reaches 80 % of its limit". The lock asks two meshes within 5 % where u is 0.6 or more.

## Inputs to use, not re-derive
- `docs/handoffs/CAD-RESYNC-KNOB.md` (Numbers), `docs/cad/CAD-RESYNC-KNOB/effort_src.json`, `docs/handoffs/KNOB-B-CHECK.md`, the model in `docs/dryfire/knob_b/`.

## Steps
1. One more density, refined only at three places: the knob's first and last loaded thread, the upper edge of the bar's knob hole, the screw's core at the first thread. Smallest and largest knob where each governs.
   Dry fire 5050 N, and the 1520 N shot with its fatigue swing. Same play (0.02), clamp and friction as before.
2. A place that never settles because the model makes an endless peak there (glued thread, sharp contact edge): say so, and judge it by a method with a source, chosen before the result is seen
   (a real edge break or thread root radius, stress at a distance, bolt fatigue on nominal stress). Show the raw peak beside it.
3. The arm ringing in the shot: its effect on the knob's and the hole edge's fatigue, from KNOB-B-CHECK's ringing runs. A factor is enough, if it is shown to be safe.
4. Effort rows and notes in the twin follow if a figure moves by more than 5 %; pins through their test's own path, old against new.

## Done when
The acceptance lines hold. A miss against 0.85 is reported as it is, with the cheapest cure in geometry solved, not applied.

## Size and budget
- Size: 1.5 agent-hours. Test budget: 15 min. Memory class: heavy (solves through `tools/fe`, at most 6 GB each). needs_sw: none. Audit tier hint: full.

## Depends on
- CAD-RESYNC-KNOB merged: its mesh set, rows and drawn cable. Merge main into the branch first if it is not in there.

## Out of scope; stop and park if
Any CAD change; the bar's low rear edge (settled: u 0.88 carried); the screw's stress picture.
