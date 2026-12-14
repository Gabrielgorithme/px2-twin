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

FE_SECTION_PLACEHOLDER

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
