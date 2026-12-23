# CAM-FLOW: the dry-fire cam redrawn as one coherent, millable shape

## Why
Gabriel 12-23 ~21:40, on the picture of the cams CAM-DRYPROOF-CAD saved: **"Adding some non machinable internal corners I see? Also don't add material only where it's needed breaking the flow of the part, keep it coherent as a whole. To be applied after the demo"**. He is right: the export (`docs/fe/inputs/LeftCam_2026-12-23_dp4.step`) has six sharp vertical inside corners, part mm (x, y, z range): (10.84, -1.89, -4.2..0.1), (-7.46, 8.08, -4.2..-3.6), (4.30, 12.30, -1.25..-0.6), (3.83, 6.45, 3.6..4.2), (7.75, -4.38, 0.1..0.6), (-1.11, 17.31, 0.6..0.98). The audit only checked that a cutter reaches, not that it leaves no sharp corner.

## Inputs to use, not re-derive
- `docs/handoffs/CAM-DRYPROOF-CAD.md`, `docs/cad/CAM-DRYPROOF-CAD/`, `docs/cam_dryproof/` (loads, model, `cutter.py`, `clear.py`, `fe.json`: where the stress is), `docs/handoffs/CAM-STRONGER-CAD.md`.

## Lock lines
`run2/lock/6_solidworks.md` "Machinable internal corners" and "Added metal follows the part" (12-23); `run2/lock/2_build.md` cam lines; `run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; ledger #19, #26, #33, #34.

## Steps
1. Redraw, don't patch. Treat the outline of each layer (string side, plate, cable side) as one line round the whole cam: long tangent arcs and straights, the same corner radii family, webs and rim of even width, the hub flowing into the arm, the arm into the string post and the hub into the cable post. d12's additions say WHERE metal is needed, not what shape it has. Windows re-spaced if that makes the ribs even. Both cams stay mirrors.
2. Every vertical inside corner R1.1 or more (larger where it is free, R2 to R3 on the outline), except where the cutter that makes the wall leaves its own radius and that is named (T-cutter D6 R1.5, shank 2.7). Every floor-to-wall corner a radius he has (ball mills d 3, 4; corner radius). Test it with a script on the export: list of sharp vertical inside edges = empty, list of inside rounds under R1.1 = empty or each named with its tool. The script goes in `tools/` with a test, for every later milled part.
2b. **Grooves as machined (Gabriel 12-23 ~22:20: "they should make it as it will come out of the machine from the rounded T slot end mill passes, right now it's an approximation").** Both cord grooves (lobe, cable side, round the posts, and where one runs into another) are what the real T-cutter leaves: head D6, edge R1.5, so 3.0 mm thick, shank D2.7, axis along z. Build the cutter as a solid, sweep it along its centre path (the track's floor line offset by 3.0 mm) and subtract it; as many z passes as the groove needs. That gives the true section, the true round run-ins and run-outs, what the shank cuts, and what the head cannot reach (an inside curve of the track tighter than R3). No flat groove ends, no groove by revolve or by a profile sweep where the cutter would leave something else. The path is one continuous line with its entry and exit drawn, clear of posts and of the metal that must stay. The floor line the cord lies on stays where it is; if the cutter cannot follow it somewhere, give the place and the gap in mm. Report old groove against cutter-made groove: largest distance, volume, and where. The solves in step 4 run on this shape.
3. Must not change: the floor line of both string tracks (their ends and sections follow 2b), bore, post positions and flanges, thickness, what touches another part. Cords, clamps, limbs and bearing keep today's room (`clear.py`, 0.2 mm guideline; string eye to new metal back to 0.2 or more).
4. Solve the export: dry fire at the shape's own load, two densities at the hot spots: u at the post neck about 1.00 as he accepted, better if the smoother shape gives it for free; the 190 gr shot margin >= 1.3; mass and inertia; bolt energy within 0.05 J of today's cam and over 11 J.
5. **Round numbers from the start:** radii, centres and widths of the outline are round values (0.05 mm or coarser) before the solve, given as a table with a name each (`PostArm_Width`, `WindowCorner_R`), so CAM-FLOW-CAD can draw it from about that many named dimensions and he can edit it. Odd values only where a track or a fit fixes them.
6. **Show him:** one picture, 3D stills rendered from the STEP of today's saved cam and the new one, both faces, same view and light. Put the question in the handoff's "Questions for Gabriel" for the coordinator: "Are you okay for changing the cams to this smoother shape, for making them millable and in one flow?" Finish the task; don't park. At most two candidate shapes.

No SolidWorks in this task (split 12-23 ~22:05): CAM-FLOW-CAD draws the shape after his yes.

## Done when
The shape's STEP, its table of named round dimensions, the clean corner script with its test, solves on that STEP and the picture for him are in the handoff.

## Size and budget
- Size: 3.5 agent-hours. Test budget: 10 min. Memory class: heavy (this PC while Winder is Gabriel's: at most about 112 000 nodes, behind `tools/fe/memgate.py`). needs_sw: none. Audit tier hint: full

## Depends on
- CAM-DRYPROOF-CAD: the saved cam and its solves. Starts after the coordinator's SolidWorks demo (held until then).

## Out of scope; stop and park if
A track would have to change; u over 1.03 after two rounds of the coherent shape: park with the best and what it costs in grams.
