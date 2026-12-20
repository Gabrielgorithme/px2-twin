# CAM-FLOOR: the cam floor end re-shaped (ramp + R0.5 foot), proved on a copy, steps for Gabriel

## Plain summary

@@SUMMARY@@

Picture: `docs/cards/CAM-FLOOR_steps.png` (side view of the floor end, today against the re-shape, read from the two CAD
files; the fatigue share and the string gap, old against new).

![steps](../cards/CAM-FLOOR_steps.png)

## Read-back of his LeftCam (CAD, measured in the model)

- `Components/LeftCam.SLDPRT` on this PC and on Winder's OneDrive\PX2: SHA-256 **d5ce3f0b...6333d2** both
  (`winder_sw.py check`), copied by `winder_sw.py job-copy CAM-FLOOR` to `C:/PX2work/sw_jobs/CAM-FLOOR/Components/` on
  Winder and opened there only: **6240.447 mm³, 17.536 g (7075-T6 (SN)), one body, 238 faces, 0 rebuild errors**, every
  sketch fully defined. Its last features are `Sketch_LedgeFill`, `Boss_LedgeFill_45`, `Fillet_LedgeFillEnd_R04`,
  `Fillet_FlankWall_R01` = `GABRIEL_CAM_EDIT.md` step 10.
- **So it is FE-1212 trial 18**, not trial 13. CAM-H1-OVAL had it right (6240.4473 mm³, 238 faces). MARGIN-SWEEP's
  "trial 13" came from the recorded hash and FE-1212's trial 13 spot table (352.9 MPa), which predates step 10.
  Trial 18's floor-end corner was 349.4 MPa on FE-1212's submodel (same 154 gr basis).
- `MirrorLeftCam.SLDPRT` sha 159162db...a8587, same on both PCs. It is a MirrorStock of LeftCam and follows it
  (CAD-A, FE-1212 session 16, BOW-CAD). It was copied but not opened on Winder, because its reference would load the
  OneDrive LeftCam.
- **His CAD inventory before and after:** `winder_sw.py check Components/LeftCam.SLDPRT Components/MirrorLeftCam.SLDPRT`
  at the start and at the end: @@INVENTORY@@

## The shape (CAD trial on the Winder copy `C:/PX2work/sw_jobs/CAM-FLOOR/LeftCam_FLOOR.SLDPRT`)

Today the raised floor (z 0.6) ends against the lobe wall in a 0.2 mm step down to the floor drop (z 0.4, a strip
0.26-0.34 mm wide between the lobe wall and the window). The step's R0.2 foot is the cam's hottest spot. The re-shape
leaves the z 0.6 floor and its R0.5 wall round ending exactly where they end today. In place of the step, the floor
runs down a **30° ramp into an R0.5 foot** that is tangent to the z 0.4 drop floor, 0.480 mm further toward the track.
So the 0.4 mm strip gets 0.480 mm shorter (it now spans 0.2 to 1.24 mm before the track start, against 0.2 to 1.72 mm),
and nothing above z 0.6 moves.

- Volume **6240.453 mm³** (+0.006 mm³ against his 6240.447), 17.536 g, one body, 242 faces, 0 rebuild errors,
  `Sketch_FloorRamp` fully defined (`sketch_define`, nothing moved).
- `inventory_diff` against his file: `plane faces 71 -> 70, cylinder faces 98 -> 97, concave R0.200 faces 8 -> 7`. The
  step face, the R0.2 step foot and its sphere corner are gone; the ramp, the R0.5 foot and the new corner blends take
  their place. **Fillet4: 14 edges, R1.49, no error, before and after** (CAM-H1-OVAL's trap checked); every other fillet
  keeps its edge count. `Fillet_StepCorner_R02` keeps 3 edges, on the new corner (step 5 below).
- STEP: `docs/fe/inputs/LeftCam_FLOOR_rampdown.step`.

**Each new face: tool, setup, direction** (top setup = string side up, tool along part −z):

| face | tool | setup / direction | smallest edge or wall |
|---|---|---|---|
| 30° ramp + R0.5 foot (`Cut_FloorRamp_R05`, cylinder R0.5 + plane) | his r0.5 corner-radius end mill: 3D passes across the strip (square to the lobe wall), stepping along the wall; the corner radius leaves the R0.5 foot | top setup, from +z | strip 0.4 mm thick under the foot (tip rule ≥ 0.3), 0.34 mm wide at the window |
| ramp / foot against the lobe wall (`Fillet_FloorDrop_R02`, now one R0.2 run from the drop floor up the foot and the ramp) | r0.2 tool's corner run along the wall, following the floor's height | top setup, +z | round tops out at z 0.8 at the ramp head, under today's R0.5 round (z 1.1) |
| corner where the ramp meets today's round end (`Fillet_StepCorner_R02`, 3 edges) | r0.2 tool, as today's step corner | top setup, +z | as today |
| drop floor z 0.4, now 1.04 mm long | r0.2 tool pocketing, as today | top setup, +z | unchanged |

**No knife edge** (`edge_wedges.py` on the STEP, box part x −2.4…−0.5, y 15.0…17.0, z 0.2…1.2, geometry check, not a
simulation; `docs/cam_floor/edges_rampdown.json`): 37 edges, **no wedge under 30° or over 330°**; the material wedges
run from 97.5° (the foot and ramp meeting the window's vertical wall: a near-square convex edge) to 187.5°. The 21
flags are all edges shorter than 0.3 mm where the new faces meet the window wall and the rounds. Two are degenerate:
a 0.0004 mm edge and a zero-length one, inside the `Fillet_StepCorner_R02` blend at (−1.529, 16.256, 0.716). They are
CAD slivers, not shapes, and no tool sees them. (The rejected first trial: 27 edges, 90-262.5°, `edges_ramp_v1.json`.)

## String clearance (simulated geometry, every sample of the draw, latch, shot and dry fire)

FE-1212's tools: `ZCAP=1.15 floor_points.py`, `ZMIN=0.605 sweep.py` on the twin's p2_sized timelines (shot timeline
with draw, latch, trigger pull, release, launch, after shot; dry-fire timeline; the 12-19 timelines of CAM-H1-OVAL's
worktree, because a fresh twin warm-up did not finish in 15 min). `docs/cam_floor/clear_trial18.json`,
`clear_rampdown.json`.

| shape | smallest gap, string served end (limit 1.0 mm) | where |
|---|---|---|
| today | **1.032 mm** (static wrap on the track floor; every timeline sample is farther) | the top of the R0.2 vertical corner where the R0.5 floor round ends, (−1.529, 16.256, 1.1) |
| re-shaped, as the CAD copy builds it | **1.074 mm** | the ramp's R0.2 wall round at z 0.606, (−1.448, 16.459) |
| re-shaped, counting that corner as a full R0.2 | **≥ 1.032 mm** (that corner is not moved by the edit) | as today |

On the copy, `Fillet_StepCorner_R02` comes out as a blend that narrows toward z 1.1. SolidWorks builds the same thing
on his file, so the CAD reads 1.074. The cutter leaves at least today's corner there, so **1.032 mm is the figure to
use**: the clearance does not get worse. The dry-fire timeline gives the same minimum (static wrap).

## Stress (simulated FE, linear, CalculiX on Winder, `docs/cam_floor/run_fe.py`)

@@FE@@

## Steps for Gabriel (LeftCam, then MirrorLeftCam)

Part coordinates in mm, +z = string side. The volumes are the ones the copy gave. These steps replace the floor-drop
step's foot; nothing else on the cam changes.

1. **Roll back** to just below `Fillet_FloorDrop_R02` (the bar between `Fillet_Steps_R02` and `Fillet_FloorDrop_R02`).
2. **Edit `Sketch_FloorDrop`** (on `Plane_z04`, the 1.0 × 1.52 rectangle). Move its back edge (the one at today's
   step, (−1.603, 16.070)-(−0.674, 15.699)) **0.480 mm along the lobe wall toward the track**; the front edge stays:
   - `D2` 1.52 → **1.0396** (rectangle length along the wall),
   - `D4` 1.602922 → **1.424570**, `D3` 0.674398 → **0.496046**, `D5` 15.699078 → **16.145127** (the back corners, now
     (−1.42457, 16.51640) on the wall and (−0.49605, 16.14513) on the window side).
   Rebuild. Volume with the bar there: 6240.30 mm³ (from 6240.26).
3. **New sketch `Sketch_FloorRamp` on the lobe wall's flat face** (`Boss-Extrude7`'s face the floor runs against,
   normal (0.9285, −0.3713, 0), toward the window). In that face, along the wall from today's step corner
   (−1.603, 16.070) (call it t, + toward the track) and up (z):
   - a vertical line at t 0 from z 0.6 to z 1.3 (it lies on today's step plane: the R0.5 floor round keeps ending there);
   - from (t 0, z 0.6) a line **30° below horizontal** toward the track to (t 0.2304, z 0.4670), model (−1.5174, 16.2843, 0.4670);
   - an **arc R0.5** tangent to it, centre (t 0.4804, z 0.9), ending at (t 0.4804, z 0.4) = model (−1.4246, 16.5164, 0.4),
     tangent to the z 0.4 line = the new back corner of step 2 on the wall;
   - a line along z 0.4 to t 0.5804, up to z 1.3, and back along z 1.3 to t 0.
   Fully define it: R0.5; 120° between the ramp and the vertical line (= 30° ramp); arc tangent to the ramp and to the
   z 0.4 line; z 0.4 line and z 1.3 line from the sketch origin (0.4 / 1.3); vertical line on the step corner's
   position (on the copy: 14.326576 mm from the sketch origin); 0.5804 between the two vertical lines.
   **Cut-Extrude `Cut_FloorRamp_R05`**: blind **1.0 mm**, away from the lobe (toward the window). Check that it did not cut
   into the lobe: the volume with the bar there goes 6240.30 → **6240.27 mm³** (a cut into the lobe would remove
   about 0.6 mm³).
4. **Roll to the end.** `Fillet_FloorDrop_R02` rebuilds by itself: its edge now runs along the wall from the drop floor
   up the R0.5 foot and the ramp (one tangent chain, R0.2).
5. **Edit `Fillet_StepCorner_R02`** (it errors: its step-foot edges are gone). R0.2, replace its edges with these 3:
   - the ramp's top edge across the strip at z 0.6, (−1.286, 15.943, 0.6) → (−1.417, 15.996, 0.6);
   - from there up the `Fillet_FloorDrop_R02` round to the wall, (−1.417, 15.996, 0.6) → (−1.603, 16.070, 0.831);
   - the vertical edge on the wall where the R0.5 floor round ends, (−1.603, 16.070), z 0.831 → 1.1.
   They are the same three roles as today's (step top, its arc, the vertical step/wall edge).
6. **Check:** no red or yellow mark; one body; **6240.45 mm³** (6240.453), 17.536 g; 242 faces; `Fillet4` still 14
   edges. Save.
7. **MirrorLeftCam:** open it, rebuild (Ctrl+Q), save. It follows LeftCam (MirrorStock). Expect about **6240.45 mm³**
   (it read 0.007 mm³ under LeftCam in FE-1212 and BOW-CAD).

How it is cut: steps 2-3 are one pass of the r0.5 corner-radius end mill from the string side, across the strip. Its
corner leaves the R0.5 foot and its tip runs the 30° ramp. The r0.2 tool then runs the wall corner as today (step 4-5).

## Decisions

1. **The ramp runs down into the drop (the z 0.6 floor ends where it does today), not back into the floor.** The first
   trial (`LeftCam_FLOOR_ramp30.step`, foot at today's step, ramp cut 0.48 mm back into the z 0.6 floor) read **367.4 MPa
   at its foot on the coarse mesh against 321.5 for today** (pass 0, same mesh, simulated): cutting back lengthens the
   thin 0.4 mm strip toward the loaded root, the lesson of FE-1212 trial 9. So the ramp was turned round: it shortens
   the strip and leaves everything above z 0.6 (the clearance-limiting R0.5 round) untouched. Its pass 1/2 were not
   solved (stopped). Alternatives: an R0.5 foot alone on the 0.2 step (no ramp: the arc would reach z 0.6 at 53°, a
   steeper step; it costs no clearance either, since the step is below z 0.6, but MARGIN-SWEEP's estimate of 0.24 mm
   clearance loss came from an R0.5 at the wall, not at the foot). Not tried: the ramp met the target.
2. **30° ramp, R0.5 foot.** R0.5 is his r0.5 cutter, as approved. 30° keeps the run short (0.48 mm: the drop stays
   1.04 mm long, so the clearance gain of FE-1212's drop is kept) and leaves an obtuse 150° edge at the ramp head.
3. **Clearance figure: 1.032 mm (today's corner, unchanged), not the copy's 1.074.** The copy's
   `Fillet_StepCorner_R02` builds as a narrowing blend near z 1.1. The cutter leaves at least an R0.2 there, so today's
   value is the honest one. Either way it is ≥ 1.0.
4. **FE basis: FE-1212's 154 gr loads (Ts 1404.0 N), scaled to the 190 gr design case with today's twin (× 0.9606,
   MARGIN-SWEEP)**, the BOLT-190 basis (× 1.0002) given in its own column. The scaling is linear, the same for both
   shapes, so it cannot change the old → new comparison.
5. **Today's cam re-run on the same mesh recipe** (three densities on the shot, two on dry fire) rather than FE-1212's
   submodel numbers. FE-1212 trial 18's submodel (349.4 MPa) is quoted beside it as a check.
6. **Dry fire on two densities only** (pass 0, pass 1): it is read against Sy 503 MPa, and the lock already accepts a
   small permanent mark after an unstopped dry fire (section 2, 12-13); the old → new change is what matters there.
7. **No field registered in `data/fe_fields/manifest.d/`** and no CAD snapshot: a study on a copy; his CAD is not edited.

## Files

- `docs/cam_floor/run_fe.py` (FE batch: `PX2_PASS2=1 PX2_PASS2_TAGS=shot python docs/cam_floor/run_fe.py all today,ramp`),
  `fe_results.json`, `fe_ckpt.json`; `factors.py` → `factors.json`, `factors.md`; `steps_picture.py` →
  `docs/cards/CAM-FLOOR_steps.png`; `edges_ramp.json`; `clear_trial18.json`, `clear_rampdown.json`.
- STEPs: `docs/fe/inputs/LeftCam_FLOOR_rampdown.step` (the shape kept), `LeftCam_FLOOR_ramp30.step` (first trial, rejected).
- Winder job folder `C:/PX2work/sw_jobs/CAM-FLOOR/` (left in place): `Components/LeftCam.SLDPRT` and
  `Components/MirrorLeftCam.SLDPRT` (byte copies, not saved), `LeftCam_FLOOR.SLDPRT` (the edited copy),
  `LeftCam_FLOOR_v1.step`, `LeftCam_FLOOR_v2.step` (first trial), `LeftCam_FLOOR_rampdown.step`, `inv0.json`, `inv1.json`.
- Cache keys (Winder): @@KEYS@@
