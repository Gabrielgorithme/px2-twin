# BOW-CAD: HK0608 in both cams, the LimbClamp blind-bore corner R0.5, the Tensioner wing +2.5 / R10.45

Frame B, mm, N, MPa, g. Backup checked before the first save:
`OneDrive\PX2\_backups\PX2_backup_2026-12-14_BOW-CAD_run2.zip` (220 files, `unzip -t` no errors, holds every file
saved here). SolidWorks 2025 via the CAD toolbox; every save after `save_verified` (0 errors, 0 warnings).

## Plain summary (for Gabriel)

- **Cam bearings: they were not in the CAD, now they are.** Neither `A. Cam` nor `MirrorA. Cam` had an HK0608
  (26 components each, none a bearing). Your `Bearings\HK0608.SLDPRT` is now inserted once in each, as its own
  component (the cam part is untouched): concentric with the cam's Ø10 bore (rotation locked) and 0.2 mm in from the
  cam's outer face, so the 8.0 mm cup sits centred in the 8.4 mm hub (B z -4.0 … +4.0 in the sub-assembly). It is
  fully defined, nothing else moved, and the interference check finds nothing on the bearing or the cams (the 14
  overlaps it lists are the modelled screw threads in their nuts and the M3 countersinks, as before).
  The `HK0608 Washer` (0.6 mm thick) is not fitted: it does not fit the 0.4 mm cam-to-clamp gap without moving the cam.
- **Bearing mass and the tip.** The CAD bearing is a plain Ø10/Ø6 x 8 tube; with steel set on the part it weighs
  3.10 g (CAD). A real HK0608 is lighter (needles and a thin cup): about 2 g (distributor figure, assumed). The tip
  assembly goes 69.79 → **72.89 g per side (CAD)**, about 71.8 g with the real bearing: **outside the shot model's
  55-70 g band**. That band is only the assumed spread around the 63 g the shot model uses for the moving tip; it
  protects the bolt speed. Your real cams always had the bearings, so the real tip was always this heavy; only the CAD
  missed it. Effect, scaled from CAD-TOUCH's re-run (-0.014 % speed for +0.154 g at 154 gr): about **-0.3 % bolt
  speed (-0.6 % energy) at 154 gr**, against the 11 J floor that the bow clears by about 4 J. Not redesigned (as asked).
- **LimbClamp blind-bore corner: R0.5.** The Ø6.05 axle half-bore's flat blind end met the bore wall in a sharp
  edge. It now has a **0.5 mm corner radius** (`BlindBoreCornerR0.5`, one Fillet feature): the corner your 0.5 mm
  corner-radius end mill leaves when it plunges the half-bore from the open end. R0.5 is the largest of your radii
  that the 6X25 pin clears: the pin's own R0.5 end round sits 0.1 mm from the floor and clears the fillet by
  0.015 mm; R0.75 would touch the pin end by 0.02 mm. The two mirrored clamps follow (derived parts, rebuilt and
  saved). Mass +0.001 g.
- **Tensioner wing: applied as DRY-FIX wrote it.** `Boss-Extrude5` D1 5.0 → 7.5 mm, then `Sketch10` D3 R9.45 →
  R10.45. Both rebuild with 0 errors, 180 faces, and `Chamfer1` kept all 68 of its edges (no re-pick needed in your
  file, unlike DRY-FIX's crashed scratch copy). After step 1 the part matched DRY-FIX to the digit (19036.1 mm³,
  53.49 g); after step 2 it is **19772.8 mm³, 55.56 g** (43.82 g before).

- **LimbClamp strength with the R0.5 (Winder, CalculiX, FE-BOW's audited 3-body model on the new STEP):** at a
  154 gr shot (axle 1985 N, E40, conservative for E37) the new round itself is only lightly pulled: largest
  tension **184 MPa** (fatigue allowable at 25 000 cycles 359 MPa, **margin 1.95**). The sharp corner's
  628 → 818 MPa that never converged is gone (one mesh so far; the finer mesh was still solving at the end of the
  session). What is left at that spot is the pin's end pressing on the bore wall (compression, 645-700 MPa von Mises,
  above yield locally): it may come from how the model holds the pin's end, and a check of that is queued. So the
  corner is **not yet signed off**: section 2 and Next steps 1.
- **POM spacers (queue review item):** `LimbClampSpacer` and its mirror are now POM Acetal Copolymer, black
  (0.779 → 0.873 g each).
- **LeftCam ledge fill (spec 1b, GABRIEL_CAM_EDIT step 10): done (continuation 1).** Backup first
  (`PX2_backup_2026-12-14_BOW-CAD_run2_round2.zip`, `unzip -t` clean, holds LeftCam as it was). Built in your LeftCam
  exactly as the sheet says, after `Loft_RunoutA_128_138`: `Sketch_LedgeFill` (fully defined: A on the lobe-wall
  vertex, B'B and A'A perpendicular to that edge and 1.00 mm, A'B' parallel), `Boss_LedgeFill_45` (−z, 0.58 mm,
  45° inward draft), `Fillet_LedgeFillEnd_R04` (2 edges), `Fillet_FlankWall_R01` (3 edges). Volume after each step
  **6240.4393 / 6240.4475 / 6240.4473 mm³** against the sheet's 6240.4390 / 6240.4475 / 6240.4474 (all within
  0.01), one body, 0 errors, **17.5357 g**. MirrorLeftCam rebuilt and saved (6240.4402 mm³: the same −0.0071 mm³
  mass-property offset to the parent it had before). PX2 rebuilds with What's Wrong empty; no interference on the
  pin or the bearing. The stress of this exact shape is FE-1212's trial 18 (349 MPa, margin 1.44; the new flank
  round 247 MPa), simulated there, not re-run here.

## 2. LimbClamp blind-bore corner R0.5: FE

Script `docs/bow_cad/clamp_r05_fe.py` → `docs/bow_cad/clamp_r05_fe.json` (FE-BOW's `clamp_assembly_case`:
LimbClamp + fused spacer, steel 6X25 pin in frictionless contact, bolted ExtLimbClamp, split-face contact; loads
1985 N shot = AS-SIZE-FE / FE-BOW's 154 gr E40 axle load, 4003.18 N dry fire = DRY-LOADS C E40 EA 222.5). Two geometry
changes, both from the CAD: the clamp STEP with `BlindBoreCornerR0.5`, and the pin's own R0.5 end round (6X25.SLDPRT;
FE-BOW's plain pin end would have cut 0.2 mm into the new fillet). Corner zones split by post-processing
of the cached results, `docs/bow_cad/clamp_r05_zones.py` (fillet band z_loc -9.52 … -8.95; pin-end contact edge z_loc -9.9 … -9.52).

| case (154 gr shot, 1985 N) | key | nodes | zone | von Mises max | max principal (tension) | min principal | contact p max |
|---|---|---|---|---|---|---|---|
| h 0.12 at the corner | `eabc54f0fa2839a0` | 118 153 | fillet band | 645.1 at (12.60, -6.10, -9.52) | **184.1** at (11.87, -5.38, -9.41) | -742.0 | 2139 |
| | | | pin-end contact edge | 700.2 at (12.29, -5.62, -9.59) | 125.5 | -1231.1 | 1761 |
| | | | bore wall below | 433.7 | 121.5 | -685.1 | 1160 |
| | | | clamp tension wall | 157.0 (FE-BOW sharp: 184.6) | | | |
| h 0.08 | `7593d18b53db7922` | 186 583 | **stopped by the 2400 s solve cap** (21:32-22:12), no result | | | | |
| h 0.12, pin blind end free | `e07c1f62f87fe440` | 118 519 | queued, client stopped at session end; not solved | | | | |

(MPa, clamp-local mm; equilibrium error 4e-6 %, 3.96 GB on Winder.)

**Reading (simulated, one mesh so far, so not yet a converged verdict):**
- The R0.5 does its job in tension: the largest tensile stress at the round is 184 MPa against the 358.9 MPa
  25 000-cycle allowable (margin 1.95) and Sy 503 (2.73). Fatigue cracks start from tension, so this is the number
  that judged the old sharp corner, and it is now finite.
- The 645-700 MPa von Mises at the bottom of the round and just below it is **compression** (min principal -742 to
  -1231 MPa, tension ≤ 184) where the pin's end round bears on the bore wall: the pin edge digging in, located
  exactly at the z where the pin's R0.5 end round meets its cylinder (z_loc -9.6). It exceeds Sy 503 locally, and the
  model's contact pressure (2.1 GPa, penalty contact, edge) exceeds the 7075 line-contact shakedown limit 1162 MPa
  (4k, TRIG-NOBLOCK's value). FE-BOW's model holds the pin's blind end fixed in x and y (assumed); the real pin end is
  free in its blind bore. The free-end case tests whether this spot is that support. **Open until h 0.08 and the
  free-end case report** (Next steps 1). If it stays after both, it is a bedding-in mark under the pin end on the first
  shots, not a crack site (compression), and the dry-fire EP cases size it.
- Dry fire C E40 (4003 N, elastic-plastic): not solved yet.

Fatigue allowable (assumed, the project's 7075 model: Basquin σf′ 1466 MPa, b −0.143, Dowling; Marin ka 0.838
machined; R = 0): at **25 000 cycles** (5 000 shots x 5, DESIGN_LOCK 12-14) σmax 369.8 MPa (SWT) / **358.9 MPa
(Goodman, the lower, used)**; at 10⁵ 303.3 / 311.9.

## 1. Tensioner T6 in Gabriel's part: what was checked

| step | feature | value | rebuild | faces | volume mm³ | mass g (7075-T6 (SN)) |
|---|---|---|---|---|---|---|
| before | | | clean | 180 | 15594.13 | 43.82 |
| 1 | `Boss-Extrude5` D1 | 5.00 → 7.50 | 0 errors | 180 | 19036.14 | 53.49 (DRY-FIX: 19036.1 / 53.49) |
| 2 | `Sketch10` D3 (Arc22) | 9.45 → 10.45 | 0 errors | 180 | 19772.79 | 55.56 |

- `inventory_diff` before → after: one line, "convex R9.450 faces 2 → 0" (the leg-end round is now R10.45, meant).
  `fillet_record` edge counts unchanged on every fillet and chamfer (`Chamfer1` 68 edges). Sketch10 stays fully
  defined. `flat_mill_check` best axis y, 9 FAILs: the existing R1.5 root fillets and the R12 (two-set-up part, as
  before); neither edit adds an internal corner.
- **The CAD's R10.45 adds more than the FE model's.** His Sketch10 holds Line126 at its angle (D8 104.606°), so the
  bigger Arc22 pushes the whole 27.3 mm Line126 out by 1.0 mm: +736.7 mm³ in the CAD against +410.7 mm³ in DRY-FIX's
  OCC model (convex hull of the F/C/L circles; `geom_occ`, half model 205.4 mm³ x 2). The added material checked
  exactly (`docs/bow_cad/tens_t6_added_clear.py`: new STEP minus his 12-12 STEP = 4178.6 mm³ = 3442.0 slab + 736.7
  strip) lies **outside** the FE model's outline: the CAD part contains the FE part plus a ≤ 1.0 mm strip along
  Line126. The FE peaks DRY-FIX found sit at the slot-end round at L (top edge) and the r_out foot by the root block;
  the strip only widens the material beyond them. So DRY-FIX's T6 numbers stand as an upper bound
  (assumed by containment, not re-solved): **wing 494 MPa, margin 1.02 at C E40 EA 270.2** (two meshes), 458 MPa /
  1.10 at the nominal string, 365 MPa / 1.38 with the knob at (b); root at C 751 MPa (0.67, takes a mark at C as the
  card said, accepted), at (b) 467 MPa (1.08); C+2 (the (c) cable only) 0.93. Judged at E40, which is conservative
  for the E37 design case.
- **Clearance of the added material** (Load and Preload, CAD export pack, 0.3 mm node mesh of the added volume):
  nearest the HandleLeft/Right front faces at **0.065 mm** at (-220.82, ±10.5, 17.9), where the strip ends flush at
  the handle cheek the Tensioner already sits against (the old part touches the handles there, 0.0); the slider
  mid plates 0.81 mm; the slab ≥ 1.43 mm from the out-plates (DRY-FIX: 1.65 in plan). No part crosses the added
  material. The knob's own screws, washers and nuts move with the face (DRY-FIX's knob-fit, M6x20, 5.0 mm engaged).
- Knob screws: the assembly still shows the M6x16 parts; the shopping list already has M6x20 (DRY-FIX step 3). Screws
  are Gabriel's (DESIGN_LOCK hobby rules: list them): **M6x20 countersunk 10.9, 2 off, at the CableKnobs**.
  Stock: ≥ 15 mm 7075-T651 plate instead of ≥ 12 (finished 12.6 mm).

## Decisions

1. **Bearing inserted, not checked only.** Gabriel thought it was already in the assembly; it was not (A. Cam: 26
   components, MirrorA. Cam: 26, the 12-12 and 12-14 BOMs and cad_sync reference: no HK0608). Per the spec's "only if
   it is missing", it went in as a separate component in each cam sub-assembly; the cam parts were not edited.
   Mates: Concentric with **Lock rotation** instead of BOW-PAPER's extra Parallel/Coincident: one mate fewer, same
   result (fully defined). Not mated to the pin (BOW-PAPER step 2). In MirrorA. Cam it was mated directly to the
   mirrored cam: that sub-assembly has standalone components, no MirrorComponent feature to regenerate.
2. **Bearing material Alloy Steel on HK0608.SLDPRT** (BOW-PAPER step 3), mass as the part gives it (3.10 g, a solid
   tube), not overridden to the real ~2 g: the distributor figures disagree (0.45-27 g listed; ~2 g the plausible one)
   and no maker datasheet gives it, so the CAD keeps the geometric upper bound and the handoff states both.
3. **Tip mass outside the band: reported, not fixed** (spec). 72.89 / 72.88 g per side in the CAD read (record
   `2026-12-14_bowcad`, PLA spacers), +0.19 g with the POM spacers → about 73.1 g; the twin's shot model still uses
   63 g (CAD-01 export), so no sim number moved. Scaled from CAD-TOUCH's re-run: about -0.3 % speed at 154 gr.
   HK0608 added to `data/cad_sim_deps.json` (feeds the tip mass only) so the guard knows it.
4. **Corner radius R0.5** out of his 0.2 / 0.5 / 0.75 corner radii: the largest that clears the 6X25's own R0.5 end
   round with the pin seated 0.1 mm off the floor (R0.5: 0.015 mm clear; R0.75: 0.02 mm interference; R0.2 also
   clears but concentrates more). Drawn as one Fillet feature (a separate machining result of the plunging
   bull-nose cutter, DESIGN_LOCK §6). Alternative, a drill-point cone: rejected, the half-bore is milled, not drilled
   (LimbClamp two-set-up exception).
5. **The FE pin gets its CAD end round.** Without it the model's pin would overlap the new fillet by 0.2 mm. Every
   other part of FE-BOW's audited assembly is unchanged (same supports, contacts, loads).
6. **Tensioner: DRY-FIX's two numbers as written, nothing else.** Chamfer1 did not need a re-pick in his file. The
   CAD's bigger leg-end strip (Line126 shifted 1.0 mm, +326 mm³ over the FE model) was kept: it is what his sketch
   gives for R10.45 and it only adds material outside the FE outline, so DRY-FIX's margins are an upper bound on the
   stress (not re-solved). Alternative: re-dimension Sketch10 to the FE's convex-hull outline: rejected, it changes
   his design intent for no gain.
7. **cad_sync reference not updated.** The guard refuses for this task's parts (Tensioner +26.8 %, HK0608 new, the
   tip mass outside the band) and for other tasks' changes (LeftCam +1.13 % from FE-1212, SearNeedle ring 2.67 mm,
   placement noise ≤ 0.0002 mm on the arm plates). Accepting only part of it would hide the tip-mass FAIL; the
   Tensioner's automatic recipe (TENS-ROOT2 FE on the part's own STEP) is the right re-validation and is in Next steps.
8. **Spec items beyond the frozen acceptance:** the POM spacers were done (two material swaps); the LeftCam ledge
   fill (1b) was not started, to keep the session's time on the acceptance lines; it is the first next step.

## Next steps

Done and saved in Gabriel's CAD: HK0608 in A. Cam and MirrorA. Cam, HK0608 material, Tensioner T6, LimbClamp R0.5
(+ both mirrors), POM black spacers. PX2 rebuilds with What's Wrong empty (cad_sync read). Left:

1. **LimbClamp FE, finish the cases.** `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe docs/bow_cad/clamp_r05_fe.py`
   skips finished slots and re-asks the rest from the cache (never relaunches a cached solve). The h 0.08 case ran past `timeout_s` 2400 s (186 583 nodes): retry it with `timeout_s` 5400 or at h 0.10 (r 1.2). Keys so far: shot h 0.12
   `eabc54f0fa2839a0`, shot h 0.08 `7593d18b53db7922`, free-end shot h 0.12 `e07c1f62f87fe440`
   (`CLAMP_OUT=clamp_r05_fe_freeend.json ... clamp_r05_fe.py shot_h012_freeend`). Zones of any key:
   `python docs/bow_cad/clamp_r05_zones.py <key>`. Then the dry fire C E40 EP at h 0.12 and 0.08 (plastic strain at
   the fillet and at the pin-end contact, against 7 % elongation / the halved 3.5 %).
2. **LeftCam step 10** (spec 1b): GABRIEL_CAM_EDIT.md section 10 on his LeftCam (starts at 6240.379 mm³ as expected),
   6240.44 then 6240.45 mm³ ± 0.01, one body, 0 errors; MirrorLeftCam follows. Backup round 2 zip first.
3. **Tensioner re-validation on its own STEP:** `python -m tools.cad_sync sim Tensioner --record
   data/cad_sync/records/2026-12-14_bowcad.json --step-part <Tensioner STEP>` (TENS-ROOT2's shot/rear-stop FE on the
   CAD geometry; 3 levels, Winder) and a dry-fire T6 solve on the CAD STEP to replace the containment argument.
