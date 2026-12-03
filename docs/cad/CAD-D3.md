# CAD-D3 change log: trigger halves, finger groove, release block (2026-12-03)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-D3_run2.zip` (made by the orchestrator,
184 entries, `testzip` clean, its TriggerLeft/TriggerRight identical in size and date to the files opened). Snapshot:
`data/cad_snapshots/2026-12-03_CAD-D3_trigger.json`. Decisions: `docs/handoffs/CAD-D3.md`. Frame B (mm). Values read
in SolidWorks are `from CAD`; outlines are `simulated` (TRIG-FIX generator) or `assumed` (TRIG-CHK1 finger band).

Sources, in the order the acceptance gives: TRIG-MFG §5.1–5.2 (design A, Gabriel's pick 12-03 14:25) for the block
recess, cheek, dowel and block; TRIG-CHK1 §6.1 for the groove; the TRIG-FIX generator (`trigfix_spec.json`, the same
geometry as `docs/cad/CAD-D/trigfix_lines_arcs.md`) for the pad, web and clearance cuts; the CAD for the finger lever.
Geometry script: `docs/cad/CAD-D3/trigger_d3_geometry.py` → `trigger_d3_entities.json` (every entity drawn, model
and frame B). Read-back check: `docs/cad/CAD-D3/check_readback.py`.

## 1. Frame and pose

- TriggerLeft part: Sketch1 on Top Plane (part z 0 = outer face, B y 5.25), inner face part z −5.25 (B y 0).
  `B = T + Rot(φ)·(x_m, −y_m)`, T = TRIG-FIX pivot (−215.89, 6.0), **φ = 1.5346°**: the as-built Load pose of
  TriggerLeft-1 (assembly rotation rows 0.999641 / 0.026781, from CAD), so the CAD R26 front edge sits where TRIG-CHK1
  and CAD-D decision 6 put it.
- The TRIG-FIX generator's lever is the CAD lever **rotated −2.95°** about the pivot (best fit of the tip and of the
  rear tab, symmetric difference 0.35 mm² at the tip): it came from the 11-29 STEP study. Re-running the generator with
  the CAD lever at φ gives the **same pad, block, web and clearance cuts** (symmetric difference 0 in the latch box)
  except at the lobe top (z 5.8–8.2) and the web/R26 junction. Decision 1.
- The CAD pivot is at −215.8867; the drawing is relative to −215.89 (TRIG-FIX). The groove was moved −0.0032 in x
  with the R26 centre. CAD-D4 sets the bores.

## 2. Per feature (TriggerLeft; TriggerRight is TriggerLeft inserted and mirrored and follows)

| Step / feature | What changed | TriggerLeft volume after (mm³, from CAD) |
|---|---|---|
| Start | Run 1 outline, 7075-T6 (CAD-D) | **2988.956** (TriggerRight 2852.747) |
| **Sketch1** (originating sketch, Boss-Extrude1 5.25) | R5 boss-front arc trimmed at the sear/roller clearance; R26 split. The top piece (old R5 junction to the web) and the groove span were deleted. New chain of 30 entities: TRIG-CHK1 groove (R4.0 scallop centre (−214.0049, −23.1943), 1.016 deep, R0.5 lips tangent at (−216.8447, −26.1606) and (−216.7871, −20.1740)), R1.05 R26/web fillet, web hull H1 (−211.5, −10.9) → H2 (−208.0, −10.79) → web cut line, pad cut line, pad front edge, R3.3 roller clearance, the cheek over the block (block outline offset 0.15: floor, spine, R1.35, R5.85 to its apex, then the 7075 face plane v 1.85), R1.05 corner, the sear/roller sweep envelope (fitted arcs R3.29–3.41, R11.78), R0.1 breaks. The notch at the lobe top got its two R1.05 corners (TRIG-MFG seg 29/31) | 3383.488 (VarFillet1 failing, see next row) |
| VarFillet1 | Its R26 edge was gone (the old edge ran from z −25.2 into today's groove). **Recreated, same name, last in the tree**: R1.0 on the R26 lower edge (tip to the groove lip), 1.0 → 0 over the R2 tip, tangent propagation off (it would run into the R0.5 lips) | 3379.788 |
| Sketch5 (M3 joining-screw holes), Sketch9 (blade thinning, Cut-Extrude5) | Their relations to the old R26 edge dangled (its midpoint, a point on it). Deleted. The points did not move: they are held by dimensions from the pivot (D4/D5/D6 in Sketch5). Holes unchanged | 3379.788 |
| Sketch3 | Unused, under-defined Run 1 sketch, dangling: **deleted** (METHOD rule 5, `sketch_delete_unused`, 0 moved) | 3379.788 |
| **Recess floor plane** (new) | Top Plane offset 1.75 inward = recess floor at B \|y\| 3.50 | — |
| **RecessSketch + Block recess** (new cut, through all toward the inner face) | Pocket for the block, cut from each inner face to \|y\| 3.50: floor v 0, **K fillet R0.60** centre (−197.8855, −1.4685), end wall to v 1.60, **45° chamfer** (−199.0094, −1.7799) → (−199.3170, −1.9541) to the 7075 face plane, and the cheek region above the floor (with the R1.1 blend under it) | 3358.299 (−21.489) |
| **DowelHoleSketch + Dowel hole** (new cut) | Ø1.000 H7 at B(−198.0791, −0.8559), **1.20 deep from the recess floor, flat bottom** at \|y\| 4.70 (wall 0.55 to the outer face) | **3357.356** (−0.942) |
| TriggerRight (derived) | Rebuilt from the master. Its own Sketch7 holes unchanged, fully defined | 2852.747 → 3242.797 → **3220.365** |

Masses (from CAD, 7075-T6 card 2810 kg/m³): TriggerLeft **9.43 g**, TriggerRight **9.05 g**.

**Sketches.** Sketch1, Sketch5, Sketch9, RecessSketch, DowelHoleSketch (TriggerLeft) and Sketch7 (TriggerRight) are
fully defined. `sketch_define` moved nothing (1.3e-13 m) and changed no volume. TriggerRight checked as the derived
child: 0 volume change, no error. Dimensions:
- the design values: R26, R4.0, R0.5, R1.35, R5.85, R1.1, R0.6, R1.05, R0.1; 135° and 45° at the chamfer; the 1.00
  end-wall height; the dowel hole Ø1 from the pivot.
- the sear/roller sweep-envelope arcs are sampled curves of the generator, with no design radius. They carry their
  fitted radii and centre offsets.

**Read-back** (`check_readback.py`, from the saved solid):
- every drawn entity lies on the solid within 0.001 mm (tessellation chord);
- the recess floor is at \|y\| 3.50 and the hole bottom at \|y\| 4.70;
- the only off-chain edge is the CAD's own Fillet1 R0.25 at the R5 top (pre-existing).

**Against the table** (`trigfix_lines_arcs.md`, trigger), in the latch region:
- web, pad, clearance envelope and R1.05 corners: within **0.0092 mm**;
- pad cut line: 0.0205 (the generator's 0.022 dip is a union artefact, drawn straight: Decision 6);
- R1.1 blends: up to 0.045 (lock §6);
- cheek: 0.15 by design;
- the TRIG-MFG coordinates (fillet, chamfer, dowel, block) to 1e-4.

The lever side (R26, groove, lobe top) differs from the table by the generator's −2.95° lever (Decision 1).

## 3. New parts (Components, not placed: CAD-D4 places them)

| Part | Geometry (in-plane = TriggerLeft model coordinates; z mid-plane) | Volume / mass (from CAD) | Material |
|---|---|---|---|
| TriggerReleaseBlock.SLDPRT | One profile (BlockProfile): back, **0.65×45° chamfer** at K, lower end, **face arc R6.0** centre (−193.1905, −1.7504), **release arc R1.5** centre (−197.3053, 0.0713), spine, R0.1 breaks at the two square corners. Extruded mid-plane **7.0**. Separate cut: **Ø1.05** through at (−198.0791, −0.8559), least wall 0.425 | 40.066 mm³ / 0.305 g | SW card **1.2842 (90MnCrV8)** (DIN library; no O1 card). Description: O1 (1.2510) or D2 (1.2379), 58–62 HRC hardened before shaping, wire-EDM with skim cuts, ground 7.00 −0.01 (TRIG-MFG §5.4) |
| TriggerBlockDowel.SLDPRT | Ø1 × 9.30 mid-plane (axis z) | 7.304 mm³ / 0.056 g | Alloy Steel. Description: Ø1 m6 hardened 58–62 HRC, L 9.30 −0.05/0, ISO 8734 Ø1×10 ground to length |

All sketches are fully defined, with zero rebuild errors.

## 4. Assembly

- **Positions:** 211 components snapshotted in Load and Preload before the first edit. Compared after the last
  save: max difference **1.7e-12 (Load), 3.9e-12 (Preload)**. Nothing moved, the triggers included.
- **Trigger mates (A. Slider):** Concentric22/23/25, Coincident26, Distance3, Concentric28/29 and Coincident33/34
  (M3 joining screws). All solve, no error. **Parallel6** (TriggerRight to A. Slider) was suppressed before this task
  and is still suppressed. No mate was suppressed or re-pointed by CAD-D3.
- **Rebuild:** PX2 shows the known MirrorA. Cam-3 warning. The four string parts (Load/Preload Primary/Secondary) fail
  on LeftCam edges, which is CAD-A's redrawn cam (CAD-A log; CAD-A3 redraws the strings); none references a trigger
  part. The assemblies were not saved (nothing in them changed).
- **Interference at rest** (pose = design rest, Decision 1): TriggerLeft/Right against the MidPlateV2 pair, the
  Sear (old pose), the PlateArm pair, the limbs, the handles, the spring support and the M3x35 screws: **none**.
  The plates clear the 5.25 halves over the pad at rest (TRIG-MFG D5). Only the M3x6/M3x4 joining screws show,
  as modelled threads in the unchanged tapped holes (8.10 / 7.02 mm³).

## 5. Corners (lock §6, seen along the pivot axis; `check_readback.py`)

- Closing R0.59 on both bands (y 0–3.50 and 3.50–5.25) finds only the **pre-existing Ø4.2 spot face**
  (Cut-Extrude3, rear tab, \|y\| < 2.1, depth 0.17). Not edited: see open item 5.
- Closing R1.09 adds only:
  - the four **R1.05** generator corners (TRIG-MFG seg 11, 29, 31, 129; TRIG-MFG D2 keeps them);
  - the **K fillet R0.60** (TRIG-MFG §5.1: R0.6 is the variant its FE checked).
- Every other internal corner is ≥ R1.1. The blends added:
  - R1.1 at the cheek floor / roller clearance (29.0°);
  - R1.1 at two envelope kinks (11.1°, 3.1°).
- One 0.37° kink in the fitted envelope is left: an R1.1 blend there would move the edge by 6e-6 mm.

## 6. Open items for CAD-D4

1. **Place the block and the dowel.** Block in-plane coordinates = TriggerLeft model coordinates; block z 0 =
   TriggerLeft z −5.25 (B y 0). The dowel goes through the Ø1.05 hole, centred on y 0 (end play 0.09–0.25).
2. **Trigger latch pose.** Today the trigger hangs on its concentric mates (Parallel6 suppressed), and its saved
   angle is the one this drawing assumes (φ 1.5346°). Give it the TRIG-FIX rest pose by a latch mate. The pivot moves
   from −215.8867 to −215.89 with the plate bores (Ø3 h5 pin, H6 bores, CAD-D decision 7).
3. **Interference over the motion**, at catch, rest and release and over the ≥ 18° overtravel:
   - the pad and the 5.25 cheeks against the plates;
   - the new sear (CAD-D2) against the trigger. The sear is still at its old CAD pose, so nothing was checked
     against it.
4. Groove and TRIG-CHK1 tolerances (outline ±0.02, depth 1.02 +0.03/−0, lips R0.5 +0/−0.1) are drawing callouts
   for CAD-Z.
5. **Spot face Cut-Extrude3** (Ø4.2 × 1.0 on the rear tab, axis in the part plane): it needs a second set-up and
   leaves sharp notch corners. What bears there is not established (a spring seat by its shape). Gabriel decides
   (keep as a hand operation, or replace).
6. The block's SW card density is 7610 kg/m³ (90MnCrV8 card). O1 is about 7830: +3 % on a 0.3 g part.
