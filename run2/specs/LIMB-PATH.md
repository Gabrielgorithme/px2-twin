# LIMB-PATH: redraw both limbs' sweep path from the beam simulation (Gabriel 12-16, option A, "next CAD task, priority")

## Why
Gabriel 12-16: "In the CAD the limbs look completely kinked out of the riser, looks completely wrong." Measured (coordinator's
subagent, pictures in C:\PX2work\scratch\limb_kink\): CAD-TOUCH session 2 (12-14, commit 65cadf27) rewrote Sketch1 (the
sweep path) of `25mm Limb.SLDPRT` (Load = full draw) and `25mm Limb Preload.SLDPRT`: 58 mm root line, then R220 outward,
then a tight R65.2 arc back (20.7° in 23.6 mm), then 50 mm straight rejoining the old path at s=156. Up to 3.49 mm
sideways at x −250 (Load), 2.2 mm / R124 in Preload. A real limb pressed on the TPU pad cannot take that shape. Before
(12-12): root line then R340.1 / R429.1, drawn through the TopCylLimbRetainer crown (342 / 135 mm³), which is what
Gabriel's CAD-TOUCH request ("limb should be clipping the TPU instead of the limb retainer") was about.

Gabriel 12-16, his words, to "Are you okay for changing the path of both limb parts (full-draw and preload) to the shape
the beam simulation gives against the TPU pad, so the limbs look and sit as the real ones would?": "Option A".

## Job
1. From the limb beam model the design already uses (at E37, per DESIGN_LOCK; the same model as FE-LIMB / draw_force,
   limits unchanged: strain 0.77 %), compute the limb's elastic centreline at Preload (brace/rest) and at Load (full
   draw), WITH contact against the LimbCushion TPU pad and the TopCylLimbRetainer crown (and the rear/front holders).
   Label it simulated. Report the pad press and any crown contact.
2. Back up first: zip every file you will save to the OneDrive backups folder (as the other CAD tasks do), check it.
3. Replace Sketch1 of both limb parts with that centreline (spline or arcs fitted within 0.05 mm, smooth: no radius
   tighter than the simulation's own curvature), each in its own configuration. Save only those two parts (and the
   PX2 assembly if a rebuild requires it). 0 rebuild errors, What's Wrong empty, interference: limb vs TPU pad = the
   simulated press, limb vs retainer crown = 0 (or the simulated contact if the model says it touches: then STOP and
   bring it to the coordinator as a part-change question, e.g. a lower crown; do not change any other part).
4. Twin: re-export the limbs, refresh the twin's limb mesh, remove the temporary limb exemption from TWIN-MESH
   (the limb position check measuring from the re-centred line, DESIGN_LOCK "TWIN-MESH test exemptions") and undo
   `LIMB_CROWN_OFFSET` / the mass record if they no longer apply. The limb position check must pass unchanged
   (3.5 mm bound) against the raw line.
5. LIMB-RESHAPE-CHK's question, answered on the new shape: does any limb result move (root strain, pad contact,
   draw-force curve, crown/retainer FE, energy, cams, latch load)? Old vs new table; anything over 1 % named with
   what it touches.
6. Pictures for Gabriel: top view old (12-12) / CAD-TOUCH (12-14) / new path, same scale, and a SolidWorks screenshot
   from the same top view as his.

## Rules
No limit changed. Never save a part this task doesn't change. Label simulated / measured / assumed.

## Handoff
docs/handoffs/LIMB-PATH.md: plain summary first (smooth path, numbers, does anything move), then the tables.

## Order (coordinator 12-16)
LIMB-PATH waits for STR-REPOSE and draws the limbs from its Preload and Load poses (crown + TPU root), not from the
stale CAD-A2 poses. The Preload limb tip moves about 2.7 mm against the CAD Preload cam: re-posing the cam and strings
in Preload is only done if Gabriel okays it (ask before saving anything but the two limb parts).

## Gabriel 12-16, his words, to "Are you okay with 1. keeping the cable Tensioner at today's setting (no extra 0.9 mm),
## and 2. letting the limb redraw also re-pose the cams and strings in the brace (Preload) configuration to the
## re-solved pose?": "Yes to both"
- Tensioner: today's setting (0.71 mm take-up). No change.
- Preload configuration: besides the two limb parts, re-pose the cams and the string/cable parts in the Preload
  configuration only, to STR-REPOSE's Preload pose (backup first, save only what changes; the Load configuration only if
  its re-solved pose differs by more than 0.1 mm, then say so). Interference and rebuild checks as above.
