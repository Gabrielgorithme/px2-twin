# CAM-FLOW-CAD: the smooth cam drawn in his CAD, easy to edit

## Why
CAM-FLOW finds the shape; this task draws it. Gabriel 12-23: "keep it coherent as a whole" and sketches with "easily human editable dimensions".

## Inputs to use, not re-derive
- `docs/handoffs/CAM-FLOW.md`: the shape he said yes to, its round dimensions, solves. SKETCH-INTENT's method, `sketch_quality`, edit test.

## Lock lines
`run2/lock/6_solidworks.md` "Added metal follows the part", "Sketches a person can edit" (12-23); `run2/lock/2_build.md` cam lines.

## Steps
0. The shape is the one CAM-FEET hands over (CAM-TRACKS' t5, last hot spots strengthened, or t5 itself if CAM-FEET confirms it), not f4. If CAM-FEET says a person sees the difference, wait for Gabriel's yes to its picture.
1. **Gabriel said yes to the look on 12-23 ~23:15 ("Smoother cam : looks good"), with CAM-TRACKS' check first.** The older rule was: only with Gabriel's yes to the look (in CAM-FLOW's handoff or the lock). None there: park, saying so.
2. On a copy: correct his original cam sketches (outline, windows, posts) to the new shape and remove every patch feature of 12-13 to 12-23 it replaces; nothing stacked at the end of the tree; few named features, named round dimensions, sketches from the bore and post centres. Edit test. The mirror cam follows.
2a. (CAM-TRACKS step 3b smooths these in the shape; here only check they are gone in the CAD, by sections.) **Two leftovers visible on the cable side of f4** (`docs/cards/CAM-FLOW_shape.png`, lower right): the small chip at the hub-side corner of the first window, and the short step line between the cable post and that window. Find which feature makes each; smooth it into the neighbouring surface, or say why it must stay. Then the solve check of step 3 covers it.
2b. **Grooves cut by the cutter itself** (Gabriel 12-23 ~22:20: "they should make it as it will come out of the machine from the rounded T slot end mill passes, right now it's an approximation"): a tool body (D6, R1.5 edge, 3.0 thick, shank D2.7) in named dimensions and a solid-sweep cut along the cutter's centre path from CAM-FLOW, instead of today's approximated groove features (`Cut-Sweep2`, `Cut-Revolve1/2/3`). The path sketch is offset from the existing track sketch, so the track still drives it. If SolidWorks refuses the solid sweep, say so and use the closest native features with the largest difference in mm.
3. The copy's export against CAM-FLOW's solved shape: volume and largest distance; over 0.02 mm: re-solve dry fire and shot on the export.
4. His files: backup, both cams, 0 rebuild errors, assemblies rebuilt, read-back, clearances, corner script clean, pins by the test's own path.

## Done when
Both cams saved, "editable" by `sketch_quality`, no sharp inside corner, strength as CAM-FEET states it for t5.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium (any solve over 1 GB goes to Winder; DRYFIRE-PARTS solves beside it). needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A track would change; no yes from Gabriel.

## Added 12-24 03:45: two leftovers of the CAD clean-up (same edit session, before the cam)
1. `Sketch_NutStopBoss` in SliderBody_MidPlate2 and SliderBody_OutPlateV2 is unused and still shows the bump's dimensions, so
   a person could edit it and nothing would change. Check that no feature and no mate uses it, then delete it in both. Backup first.
2. The nut-stop bump is drawn three times without a link (Sketch1 of the outer plate and of MidPlate2, Boss-NutStopBoss of
   MidPlateV2). If it is easy, drive all three from SliderBody_SlotMaster (one X, one Y, one radius); else write in the sketch
   names that the three belong together. Shape and masses must not change. If either costs more than 30 minutes, leave it and say so.

## Added 12-24 18:25: CAM-FEET is in
t5 is the shape, confirmed (`docs/handoffs/CAM-FEET.md`, `docs/cam_tracks/geom/t5.step`). At the settled dry fire (cable 5050 N) it reads u 1.39 at the
string post neck and 1.30 at the two cable-side feet (linear), 0.40 % strain left: the small permanent mark that ledger rule 28 accepts. Don't add
metal for it. Gabriel was told on 12-24 with the picture; the look he approved on 12-23 has not changed, so no new question before drawing.
