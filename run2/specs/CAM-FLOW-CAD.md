# CAM-FLOW-CAD: the smooth cam drawn in his CAD, easy to edit

## Why
CAM-FLOW finds the shape; this task draws it. Gabriel 12-23: "keep it coherent as a whole" and sketches with "easily human editable dimensions".

## Inputs to use, not re-derive
- `docs/handoffs/CAM-FLOW.md`: the shape he said yes to, its round dimensions, solves. SKETCH-INTENT's method, `sketch_quality`, edit test.

## Lock lines
`run2/lock/6_solidworks.md` "Added metal follows the part", "Sketches a person can edit" (12-23); `run2/lock/2_build.md` cam lines.

## Steps
1. **Only with Gabriel's yes to the look** (in CAM-FLOW's handoff or the lock). None there: park, saying so.
2. On a copy: correct his original cam sketches (outline, windows, posts) to the new shape and remove every patch feature of 12-13 to 12-23 it replaces; nothing stacked at the end of the tree; few named features, named round dimensions, sketches from the bore and post centres. Edit test. The mirror cam follows.
3. The copy's export against CAM-FLOW's solved shape: volume and largest distance; over 0.02 mm: re-solve dry fire and shot on the export.
4. His files: backup, both cams, 0 rebuild errors, assemblies rebuilt, read-back, clearances, corner script clean, pins by the test's own path.

## Done when
Both cams saved, "editable" by `sketch_quality`, no sharp inside corner, strength as CAM-FLOW solved it.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: heavy. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A track would change; no yes from Gabriel.
