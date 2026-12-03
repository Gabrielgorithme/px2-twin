# CAD-A change log, session 1: the cam (LeftCam / MirrorLeftCam) for STR-03's pick (2026-12-03)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-A_run2.zip` (279 files, testzip None;
no SolidWorks file was newer than the zip at the start). Snapshot: `data/cad_snapshots/2026-12-03_CAD-A_cam.json`.
Geometry is `from CAD` (SolidWorks 33.5, nominal). Frame: the LeftCam part frame (cam frame of STR-14 / AS-SIZE: x-y,
origin on the axle, z_part; z_B = z_part + 23.279 in Load). Sketch2 and Sketch5 sit on Top Plane, whose sketch axes
are rotated: sketch (u, v) = cam (y, −x). Decisions: `docs/handoffs/CAD-A.md`.

Only LeftCam.SLDPRT was edited. MirrorLeftCam.SLDPRT (a MirrorStock of it) follows; only its material was set.
No file was renamed or deleted. Saved after each clean step (zero rebuild errors at every save).

## What the part is now

| Layer, z_part | Shape | Source |
|---|---|---|
| Primary, 0 … 4.2 | unchanged: primary lobe (Sketch1), its R10 dead-end groove and track (Cut-Sweep2), pockets (Cut-Extrude3), H1 hub (Boss-Extrude7) | – |
| Cable, −4.2 … +0.3 | **R11 disc on the axle + R4.0 pillar + lug** (Sketch2): lower edge tangent to the disc at −2.5°, (10.98953, −0.47981) → (11.14693, 3.12521); R1.5 fillet centre (12.6455, 3.05978); pillar arc R4.0 about (12.5805, 8.5594) to (12.10406, 12.53092); upper edge tangent to pillar and disc, to (−1.31021, 10.92169) at 96.84°; Ø10 bore (converted edge, unchanged) | AS-SIZE §3.1 decided lug; STR-03 C1, C4, C5 |
| Cable groove | 3.0 × 1.5 on the R11 rim, bottom R9.5 with R1.49 corners, z −3.6 … −0.6, **from 140.76° to 344.86°** (cam angle), i.e. 6.0 mm of arc before STR-03's fixed point (172.014°) to its groove end (344.864°) | STR-03 C1 + decision 2 |
| H1 boss | unchanged: R8 at (−8.1149, 21.3320), full-circle groove (Cut-Revolve2), Ø6.97 hole (Cut-Extrude2) | STR-03 C2 |
| Primary eye post | **R4.0 solid** at (12.5805, 8.5594), z_part 0 … 4.2 over the pillar; groove 3.0 × 1.5 at z 0.6 … 3.6, bottom R2.5 with R1.49 corners (Cut-Revolve1) | STR-03 C4 |
| Post roots | **R0.2** on the post / lug-top edge (z 0.3, the 173.8° on the lug side) and on the H1 boss / lobe edge (z 0, the 206° on the lobe side) | acceptance; `docs/cad/CAD-A/root_r02_checks.json` |

Volume 7099.237 → **5986.126 mm³**; material 6061-T6 (SS) → **7075-T6 (SN)** on both cams; mass 16.821 g each
(SolidWorks density 2810 kg/m³). Body box x −32.561 … 16.581, y −32.507 … 29.332, z ±4.2 (the cable layer no longer
reaches R 30.82 beyond the H1 boss; nothing grew outside the old envelope).

## Per feature

| Feature | Change |
|---|---|
| Boss-Extrude7 (H1 hub, primary layer), Boss-Extrude8 (H1 boss, cable layer) | end condition "up to" a vertex / edge of the old cable lobe → **Blind 4.2** (same faces; volume unchanged, 7099.237) |
| Fillet1 (R1.0, pocket mouths and the H1 hole edges) | the 4 edges on the old cable-lobe pockets removed; deleting Cut-Extrude1 drops Fillet1 with it (a face-ID dependency, not an edge), so it was **re-created with the same 10 edges and R1.0** and moved back to its place (after Cut-Extrude2) |
| Cut-Extrude4 + Sketch18 (two pockets in the cable lobe) | deleted: the lobe is gone and the triangle would cut through the new post |
| Cut-Extrude1 + Sketch7 (Ø7 hole through H2) | deleted: the new post is solid (DESIGN_LOCK §2) |
| Sketch5 → Boss-Extrude3 (eye post) | moved from H2 (16.3513, −7.8594) R6.45 to (12.5805, 8.5594) R4.0; sketch moved from the old lobe face to Top Plane (the old face no longer exists at z 0); the tangency and the 5.0 distance to old lobe edges removed; dims D1 Ø8, D2 8.5594, D3 12.5805 from the origin; Blind 4.2 |
| Sketch6 → Cut-Revolve1 (post groove) | follows the post (Plane1 is defined by Sketch5); profile redrawn: bottom R2.5 (D6 2.0 from the outer line at R4.5, D4 4.5 from the post axis), width 3.0 (D5), z 0.6 (D3), **R1.49 corners** (D1, equal). The old H2 groove had square corners; AS-SIZE's FE models the round bottom. Its broken midpoint relation to an external point was replaced by a centre line at the post axis (D2 8.5594) |
| Sketch2 → Boss-Extrude2 (cable layer) | redrawn as the table above (R28 track, R5 / R8 corners, R7.5 hub dead end and all construction removed). Dims: D1 R11, D2 R4.0, D3 R1.5, D4 / D5 pillar centre 8.5594 / 12.5805 from the origin, D6 177.5° (the lug edge's tangent point 2.5° below the cam x axis, on a reference centre line equal to the radial line), tangencies; **both directions: 4.2 down and 0.3 up**, so the lug top face is at z 0.3 as AS-SIZE's FE has it |
| Fillet8 (R10 on the old hub junction), CompCurve1, Cut-Sweep1 (R28 cable groove sweep) | deleted, after taking the 12 old cable-groove edges out of Fillet4 (Fillet4 keeps its 14 other edges) |
| Sketch3 → **new Cut-Revolve3** (cable groove) | Sketch3 (the old sweep profile, Right Plane) redrawn as the revolve profile at −x: bottom R9.5 (D2), width 3.0 (D5), z −0.6 (D3), R1.49 corners (D1, equal), outer line at R11.5 (D4 2.0); revolve about the sketch's centre line (the axle), 164.864° one way and 39.254° the other → 140.75° … 344.86°. Placed where Cut-Sweep1 was |
| Fillet9 (R1.5 at the primary flank over the old cable lobe) | deleted: its edge no longer exists |
| Sketch19 (unused profile of the old R7.5 hub groove, no feature) | deleted (METHOD rule 5; its reference was the removed hub) |
| **Fillet_PostRoots** (new) | R0.2 on the two root edges above: a separate machining operation (corner-radius end mill) |
| Material | 7075-T6 (SN) on LeftCam and MirrorLeftCam |

Every sketch created or edited (Sketch2, 3, 5, 6) is fully defined (status 3) with the dims above; `sketch_define`
moved nothing (0.0 m) and changed no volume. No other sketch was touched.

## Checks

- LeftCam and MirrorLeftCam: zero rebuild errors after a forced rebuild, saved.
- A. Cam: 19 mates, no error. Interference (A. Cam, Default): nothing involving the cam; only the modelled-thread
  overlaps of the M4 / M3 fasteners, as before.
- PX2 (Load): rebuild shows the pre-existing `MirrorA. Cam-3` warning (Gabriel's MirrorComponent1 edit, DESIGN_LOCK §6)
  and **two new warnings, `LoadPrimaryString^PX2-1` and `LoadSecondaryString^PX2-1`**: their sketches follow edges of
  the old cam in context. The strings are redrawn in the next session (see the handoff); PX2 was not saved.
- MirrorA. Cam: Concentric1, 2, 4, 5, 6, 7 broken as before (Gabriel's own repair, untouched).
- The lug lower edge equals AS-SIZE's decided line within 0.0001 mm, so its clearance to the last free cable stays
  AS-SIZE's 1.45 mm (hand; minimum 1.0).

## Corners listed, not edited (DESIGN_LOCK §6: not a plate part)

- Where the disc / lug top face (z 0.3) meets the flanks of the primary lobe and the H1 hub: sharp internal step
  0.3 mm high, as a 3-axis mill leaves it with its tool radius.
- The cable-groove ends at 140.76° and 344.86°: flat radial end walls (a revolve); the cutter that
  machines the groove leaves them rounded in plan.
