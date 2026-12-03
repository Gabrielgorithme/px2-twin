# CAD-D2 change log: sear outline, roller and axle parts (2026-12-03)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-D2_run2.zip` (65.2 MB, 275 entries,
`testzip` clean, its `Sear.SLDPRT` identical in date and size to the file opened). Snapshot:
`data/cad_snapshots/2026-12-03_CAD-D2_sear.json`. Decisions: `docs/handoffs/CAD-D2.md`. SolidWorks was pinged first and
every file was opened from disk (re-run after the 12-03 hang). Values read in SolidWorks are `from CAD`; geometry is
`simulated` (TRIG-FIX generator) or `assumed` where marked.

## 1. Sear (Components\Sear.SLDPRT), 4140 = 1.7225 (42CrMo4) DIN card, unchanged

Table 3.4 describes a forked sear of three plates pinned together (TRIG-03 / `trigger_v3._sear`): a 7.0 centre plate
(pivot boss, lock-pin lobe, roller lug and fork) and two 1.75 cheeks (pivot boss, lock-pin lobe, nose-dowel arm). The CAD
part was one 10.5 plate. It is now one part file with three bodies, `Sear centre plate` (part z 1.75–8.75, B y ±3.5),
`Sear cheek +Y` (z 0–1.75, B y 3.5–5.25) and `Sear cheek -Y` (z 8.75–10.5). The overall width stays 10.5, so the plate
stack around it is unchanged.

| Step / feature | What changed | Sear volume after (mm³, from CAD) |
|---|---|---|
| Start | one body, old outline, 10.5 thick: Boss-Extrude1, Chamfer1, Fillet1, Fillet2, Cut-Extrude1 | **1282.9313** |
| Cut-Extrude1 + Sketch2, Sketch3 | **suppressed, not deleted**. Cut-Extrude1 is Run 1's sear-spring hole Ø1.6 × 2.5 (spring screw, Gabriel 12-01); its mouth B(−206.53, 12.53) is 4.9 mm outside the v3 outline (TRIG-CHK2). Sketch3 is an unused Run 1 sketch on a face of the old outline (D1 3, R2.5, 1.5); unsuppressed it shows warning 51 (dangling reference) | 1310.6445 (with the deletions below) |
| Chamfer1 (0.2 × 45°, 2 faces), Fillet1 (R3), Fillet2 (R3) | **deleted**: edge treatments of the old outline's edges, which no longer exist. The new outline carries its own R0.1 breaks and R1.05 inside corners in the sketch | (see line above) |
| Sketch1 (originating sketch) | old outline and its dimensions removed, pivot circle Ø3 and its D1 kept; new centre-plate outline: boss R3.05, lug R2.0 about the axle hulled to the boss (two tangent lines), lock-pin lobe R2.3, keep-out arc R9.4 centre B(−189.02, −1.10) with R0.1 breaks, inside corner R1.05; holes Ø2 axle and Ø1.5 lock pin. 11 outline entities + 3 circles, fully defined | 813.8364 (still 10.5 thick) |
| Boss-Extrude1 | start offset 1.75 from the sketch plane, depth 10.5 → **7.0** (centre plate) | 542.5576 |
| Sear mid plane (new ref plane) | Top Plane + 5.25: mirror plane of the cheeks and mid plane of the fork slot | — |
| CheekSketch + Cheek-Extrude (new) | cheek outline: boss R3.05, nose arm R3.3 about the nose dowel hulled to the boss, lock lobe R2.3, inside corner R1.05; holes Ø3 pivot, Ø3 nose dowel, Ø1.5 lock pin; blind 1.75, separate body | 670.9724 |
| Cheek-Mirror (new) | the cheek mirrored about the mid plane, separate body | 799.3872 |
| ForkSlotSketch + Fork slot (new) | slot **5.2 wide** (mid plane, B y ±2.6) through the lug for the roller; floor perpendicular to the pivot–axle line, **3.3 from the axle centre** (roller R3.0 + 0.3); leaves the two 0.9 fork walls with the Ø2 axle hole | **708.6666** (mass 5.528 g) |

End state: zero rebuild errors (ForceRebuild), Sketch1 / CheekSketch / ForkSlotSketch fully defined. `sketch_define`
added the tangent, concentric and equal relations and the radii and diameters. Its non-design dimensions were replaced
by pivot-based ones, each fully defining with nothing moved and volume unchanged:
- **Pivot-based positions:** axle centre H 8.938993 / V 6.431552 from the pivot; keep-out centre 10.690148 / 6.412657;
  lock pin 1.470687 / 4.040678 (r 4.3 at 160° in B); nose dowel 5.60059 / 3.298999.
- **Front flank:** collinear across the keep-out.
- **Rear flank and cheek flanks:** tangent to the R3.05 boss (the boss–lug and boss–nose hulls).

Sketch3 stays under-defined and suppressed (see the table above).

**Check against the table (from CAD):** `docs/cad/CAD-D2/check_sear_outline.py` reads the saved sketches
(`sear_readback.json`), maps them to frame B at the rest pose and builds the same union the table describes (centre
plate + cheeks + Ø6 roller + Ø3 nose dowel). Hausdorff to the table outline **0.0058 mm** (limit 0.01). Areas are
142.966 against 142.933 mm²; the table's own fit is 0.005 inside the spec polygon. Axle at B(−201.8643, 0.6511), nose
dowel at B(−192.1337, 15.1907). Separately:
- **Centre plate against the generator's centre polygon:** 0.0050 mm outside the roller disc. Inside it, the generator
  trims the plate flat through the axle centre (a left-over of the bonded tail dowel); CAD-D2 keeps the full R2.0 lug,
  see Decision 3.
- **Cheek against the generator's cheek polygon:** 0.0018 mm.

Angles: the part frame is the TRIG-FIX rest pose (sketch v = B x − Sx, u = −(B z − Sz)). No angle was taken from the CAD
pose. In the assembly the sear sits at its old CAD pose: rotation 0.818° off that frame and pivot B(−195.09, 14.31)
instead of (−195.43, 9.59). CAD-D4 sets both.

## 2. New parts (Components)

| Part | Geometry (part z = axis, centred on the origin) | Volume (mm³) / mass (g), from CAD | Material (SW card) and spec |
|---|---|---|---|
| SearRoller.SLDPRT | tire Ø6.000 OD, Ø4.000 bore, width 5.00 mid-plane, outer edges **R0.3** (R9a uses 5.0 − 2 × 0.3 = 4.4 contact) | 77.828 / 0.599 | Alloy Steel; property: bearing steel 58–62 HRC, ground (e.g. DIN 179 4×7 bush ground to Ø6) |
| SearRollerAxle.SLDPRT | Ø2 × 7 mid-plane (spans the 5.2 slot + 2 × 0.9 walls) | 21.991 / 0.169 | Alloy Steel; property: ISO 8734 hardened ground, m6 |
| SearNeedle.SLDPRT | Ø1 × 4.8 mid-plane, 9 per roller | 3.770 / 0.029 | Alloy Steel; property: ISO 3096 G2 |

Tolerances (OD −0.005, bore +0.005, width −0.05, m6, H7) are drawing callouts for CAD-Z. They are written in each part's
`Description` property. Every sketch is fully defined, with zero rebuild errors. The parts are not placed: D1–D3 leave new
parts out of the assembly.

## 3. Assembly (A. Slider, PX2)

- **Concentric26** (Sear pivot bore to SliderBody_OutPlateV2-1): kept on the centre plate's bore, no error.
- **Distance4** (Sear outer face to SliderBody_MidPlateV2-1, 0.25): broken by the new bodies (error 48). It was
  re-pointed to the equivalent face, the +Y cheek's outer face in the same plane (part z 0). No error.
- **Parallel7**: suppressed in Load and Preload before this task and still suppressed. Its Sear entity was a flank of the
  old outline. → CAD-D4.
- **Positions:** a snapshot of all 211 components in Load and Preload was taken before the first edit and compared after
  the last save. Every transform entry is within 1.8e-12 of the snapshot, the Sear included. Nothing moved.
- **Rebuild:** PX2 only shows the pre-existing MirrorA. Cam-3 warning (Gabriel's own edit). A. Slider has no errors.
  PX2, A. Arm and MirrorA. Cam were dirty from the rebuild alone and were saved with it.

## 4. Open items for CAD-D4

1. **Sear pivot and pose.** The plate bores still hold the sear at B(−195.09, 14.31). TRIG-FIX puts the pivot at
   (−195.4327, 9.5901), Ø3 H6 line-reamed through each plate, with a Ø3 h5 pin bonded in the sear. The latch angle comes
   from the TRIG-FIX rest pose: the part frame already is that pose, so the component rotation is the exact
   [−1 0 0; 0 0 −1; 0 −1 0] (today it is 0.818° off). Parallel7 is suppressed with a dead entity; replace it with the
   latch-pose mate.
2. **Place the roller, the axle and the 9 needles.** The axle is coaxial with the Ø2 hole at sketch (8.938993,
   −6.431552), i.e. B(−201.8642, 0.6512) at rest. The roller and the needles are centred on the `Sear mid plane`.
3. **Sear return spring seat (a function to keep).** Run 1's Ø1.6 spring-screw hole (Cut-Extrude1 / Sketch2,
   suppressed) has no material left under it. The seat has to be re-placed: Run 1 options are wall 1.0, Ø1.2 or a tail
   flat. It goes with the −Y Ø2.5 spring-anchor screw hole in the plates.
4. **Interference.** The new sear at its final pivot has to be checked against the nut, the trigger, the block and the
   plates at catch, rest and release. Nothing was checked at the old CAD pose: it is not the design pose.
5. **Sketch3** (Run 1, unused, suppressed, under-defined): Gabriel cleans up or deletes it.

Corners (lock §6): the sear is a hardened 4140 part from an outside shop, not one of Gabriel's flat-milled aluminium
parts. Its profile inside corners are R1.05 (centre plate rear flank to lock lobe; cheek rear flank to top line). The
fork-slot floor corners (seen along the arm) are drawn sharp and are listed here for the drawing: they are a slot-cutter
or wire-EDM detail.
