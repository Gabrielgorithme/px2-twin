# SLOT-TBONE: T-bone reliefs in the MidPlateV2 backer slot, applied to Gabriel's CAD, and the 408 N solve (2026-12-20)

## Plain summary
Gabriel's 12-20 ~17:50 choice, "T-bone slot, judge on average (Recommended)", is now in his CAD and checked.
- The backer slot in both inner slider plates (MidPlateV2 and its mirror) keeps its 4.05 x 2.05 mm size. Only the four
  Ø1.5 corner reliefs moved, all cut by the same Ø1.5 end mill:
  - at the pin-D end the two reliefs now sit on the long walls, just behind the end wall. The steel flat's end now pushes
    on a flat wall the full width of the slot. Before, the wall between the two corner reliefs was only 0.55 mm long.
  - at the other end the two reliefs moved into the end wall.
- Everything rebuilds with no errors. The sketch is fully defined. Only the two plate files changed in his CAD folder
  (read back from disk). A. Slider did not need saving.
- The flat still fits with zero overlap and sits where SEAR-BACKER put it. The plate walls got thicker: slot to pin D
  hole 1.52 -> 2.26 mm, slot to outline 3.19 -> 3.43 mm (rule 1.0). Nothing moved in the sear's swing.
- 408 N fatigue shot on the saved slot (simulated): the flat's end pushes on the plate with an average 86 MPa on the
  worse side. That is 23 % of the 369.8 MPa fatigue line (was 86 % with the old slot). The sharp-edge peaks are
  reported only, as Gabriel chose.
  The old slot's queued 408 N run was found finished and collected: 319 MPa average end bearing on the worse side,
  86 % of the 369.8 MPa fatigue line, as HSS-FATIGUE had estimated. That is why the T-bone was taken.
- Picture: `docs/cards/SLOT-TBONE_slot.png` (before / after, from the CAD read-back).

Labels: measured in CAD (read back from disk), simulated (CalculiX through tools/fe, h 0.08, one density), assumed
(the r 0.25 edge break, as HSS-FATIGUE). Change log `docs/cad/SLOT-TBONE.md`; record
`data/cad_snapshots/2026-12-20_SLOT-TBONE.json`; data and scripts `docs/slot_tbone/`.

## Backup, inventory, read-back first
- Backup: `C:/Users/gabri/OneDrive/PX2/_archive/SLOT-TBONE_before_2026-12-20.zip`, sha256
  `8023a08e35cd4bb05847aef859e8aaa98fd0763a90c78bd8a3191f19674b364f` (SliderBody_MidPlateV2, MirrorSliderBody_MidPlateV2,
  A. Slider; testzip clean). Run backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-20_SLOT-TBONE_run2.zip`.
- Inventory before (`docs/slot_tbone/inv.py`, every .SLDPRT/.SLDASM/.SLDDRW outside the archives: size, mtime,
  SHA-256): 210 files, `docs/slot_tbone/data/inv_before.json`.
- Read-back before any edit: SliderBody_MidPlateV2 `a0e1f392…`, MirrorSliderBody_MidPlateV2 `7e1ee89a…`, A. Slider
  `32918285…` = SEAR-BACKER's after SHA-256. Sketch19 corners within 0.00005 mm of SEAR-BACKER's read-back (0.0005 mm
  of `slot_geom.py`'s frame), fully defined, 0 rebuild errors, `sketch_audit` []. It matched, so the edit went ahead.

## The edit as applied (frame B, mm; read back from disk after the save)
Sketch19 rectangle unchanged; the four r 0.75 relief centres moved as `slot_poly_tbone`:

| relief | old centre | new centre | slot_poly_tbone | dev |
|---|---|---|---|---|
| bearing end, back wall (u1 - 0.75, p0) | (-206.778, 11.677) | (-206.05242, 11.48719) | (-206.05233, 11.48682) | 0.0004 |
| bearing end, front (u1 - 0.75, P_BACK + 2.00) | (-206.2592, 13.6603) | (-205.54625, 13.42208) | (-205.54610, 13.42169) | 0.0004 |
| free end, back (u0, p0 + 0.75) | (-202.8598, 10.652) | (-202.67004, 11.37760) | (-202.66995, 11.37712) | 0.0005 |
| free end, front (u0, p1 - 0.75) | (-202.341, 12.6353) | (-202.53084, 11.90969) | (-202.53074, 11.90921) | 0.0005 |

- The front bearing-end relief is centred 2.00 mm from the back wall (P_BACK + T), not on the 2.05 mm front wall line:
  that is the geometry HSS-FATIGUE solved, copied as written (spec note).
- Ø1.5 (four r 0.75 concave cylinders of Cut-Extrude11), same blind-10 cut through the 2.0 mm wall, same cutter.
- Rectangle corners unchanged (0.00005 mm vs SEAR-BACKER). End wall planar over 2.00 mm and within 0.0017 mm of the
  wall line up to 2.05 mm (Decision 2); back wall flat 2.55 mm; front wall flat 2.552 mm.
- Slot sharp 2D area 11.2813 mm² (geom_eb250tb `slot_area_sharp_mm2` 11.2811; the 0.0002 is shapely's 64-segment
  circles). Volume +4.645 mm³ per plate (exact area change x 2.0 mm = 4.6452).
- Fully defined with intent dimensions and relations (change log): seat corner from pin D 0.573 / 3.722, 4.05, 2.05,
  14.66 deg, r 0.75 + equal, 2.00 for the front relief centre, tangencies. `sketch_audit` [] after.
- MirrorSliderBody_MidPlateV2 is a derived MirrorStock (SEAR-BACKER's read): rebuilt, saved, slot outline identical to
  the parent's (Hausdorff 0.0 mm), 12688.291 mm³.
- 0 rebuild errors, What's Wrong empty on both; `part_check` clean.
- `inventory_diff`: `plane faces 44 -> 43` (the free-end wall plane, now inside the two free-end reliefs): intended.
- `flat_mill_check(d, "all")`: best axis z, the same 1 FAIL (pre-existing Cut-Slots/Cut-StowGroove) and 8 WARN (four
  R0.75 = his Ø1.5 end mill, four pre-existing R0.9) as before. Nothing new.
- Inventory after: 210 files, 208 identical; changed only SliderBody_MidPlateV2 (`a0e1f392…` -> `b04fe3b2…`) and
  MirrorSliderBody_MidPlateV2 (`7e1ee89a…` -> `6011308b…`), both in the backup zip. The cad_sync read after them left
  every file identical.

## Fits, walls, interference, before -> after (measured in CAD)
| row | rule | before | after |
|---|---|---|---|
| HSS flat / both MidPlateV2 overlap | 0 mm³ | 0 | **0.0 mm³** (contact; seat faces 0.0003 mm) |
| flat seated on back face and pin-D end | as SEAR-BACKER | yes | **yes** (bar not moved, mates unchanged; slot seat corner unchanged) |
| flat end face on the end wall | full 2.0 mm face | 0.55 mm flat | **2.00 mm planar** (the whole 2.0 mm face) |
| slot -> pin D hole | >= 1.0 | 1.516 | **2.263** (expected 2.26) |
| slot -> plate outline | >= 1.0 | 3.190 | **3.428** (expected 3.43) |
| sear to bar, min over +5..-50 deg | >= 0.2 | 0.906 at -10 deg | **0.906** at -10 deg |
| sear to block | first contact -33.4 deg | -33.4 deg, 0.900 latched | **-33.4 deg, 0.900 latched** |
| sear to SliderBody_MidPlateV2 | — | 0.070 | **0.070** at every pose |
| sear to the slot faces (new row) | > 0 | — | min **0.272** at -10 deg |

- The swing used SEAR-BACKER's method: Sear-1 rotated in memory about the pivot B(-195.433, 9.590) at +5, +4.8, +2, 0,
  -2, -5, -10, -15, -20, -30, -33, -33.4, -34, -45, -50 deg, exact B-rep ClosestDistance, the transform restored,
  A. Slider closed unsaved. Every sear-to-bar and sear-to-block value equals SEAR-BACKER's row to 0.001 mm
  (`docs/slot_tbone/data/swing.json`).
- The bar, block, spring and spacers did not change or move, so the bar-to-coil (0.343 seated) and bar-to-S1-leg
  (0.294) rows stay SEAR-BACKER's.
- A. Slider's interference list with the plates also shows PlateSliderV3 bosses (38.7 mm³), the oblong sliders
  (13.6), SliderSpacer (1.85), M2.5x16 (0.087) and FrontSpacer (0.0014). Their interference bodies lie at x -297..-282
  and -126..-118 in the assembly frame. The slot zone is at x -340..-334. None is near the slot, so none is from this
  edit.

## 408 N T-bone solve on the saved geometry (simulated)
**Recipe:** HSS-FATIGUE's, unchanged.
- `docs/hss_fatigue/slot_fe.py` case `tb408_h080` (added): the chunks of `slot_geom.py 0.25 tb` (r 0.25 edge break,
  `geom_eb250tb`, Decision 3), h 0.08 edge balls, secant 200 stiff block, 866.1 N block force at the 408 N shot,
  frictionless.
- Key `ccb57ab8263f3536`, 244 417 nodes, 3187 s on Winder, equilibrium error 3e-14 %, no warnings.
- Collected by `slot_fe.py` itself; table by `slot_table.py` (`docs/hss_fatigue/slot_table.json`).
- Labels: simulated, one density (h 0.08, the density HSS-FATIGUE converged the old slot at).

**Rated row (Gabriel's choice):** average bearing on the nominal flat walls (wall force from the plate reaction /
(flat length x 1.75 mm)), against 7075-T6 fatigue 369.8 MPa (R 0, 25 000 cycles):

| side | end wall force (N) | **avg bearing, nominal end flat 2.05 x 1.75** | u | back wall, nominal 2.55 x 1.75 | u |
|---|---|---|---|---|---|
| minus (worse, 62 % of the load) | 307.4 | **85.7 MPa** | **0.23** | 98.0 MPa | 0.27 |
| plus | 193.4 | **53.9 MPa** | **0.15** | 60.4 MPa | 0.16 |

Margin to the 0.85 target: 0.62 on the worse side, so no sensitivity pass was needed (rule 2: far from the limit).
HSS-FATIGUE's estimate was about 86 MPa / u 0.23. It is confirmed.

**Reported, not rated (the lock: "nominal end flat and FE contact patch reported"; peaks reported, not rated):**

| quantity | minus | plus |
|---|---|---|
| avg bearing on the FE contact patch, end / back (MPa) | 425 / 600 (patch 0.72 / 0.73 mm²) | 357 / 541 (0.54 / 0.50 mm²) |
| peak von Mises (MPa), location | 1433 at B(-205.09, -5.78, 11.14) | 1287 at B(-205.13, 5.77, 11.20) |
| max principal (tension, MPa) | 238 at B(-204.94, -5.65, 11.17) | 202 at B(-205.19, 5.99, 11.25) |
| min principal (MPa) | -2470 | -2338 |
| HSS flat peak von Mises (compression at the contact) | 2223 MPa at B(-206.27, -7.26, 13.61) | |
| flat contact pressure peak, back / end (MPa) | 2909 / 2664 | 3100 / 1942 |

- The peaks sit where the back wall meets the bearing-end relief (along-slot u 201.2-201.3), on the 0.25 round at the
  plate's inner face. That is where the 600 N T-bone peak was. They are elastic contact-edge peaks at a sharp edge,
  not converged, and about 3.5-3.9 times the line. Local bed-in is accepted by the lock.
- The FE-patch averages are above 369.8 MPa (end 425 on the worse side, back 600). The 600 N T-bone case was already
  in the same position: 469 / 537 MPa against 460, and that was in HSS-FATIGUE's table when Gabriel chose. These
  averages are taken over the small elastic contact patch at the edge, which is exactly what the bed-in reshapes. The
  lock names them "reported", so they are not rated (Decision 7). The tension (max principal) is 0.64 of the line on
  the worse side.

**600 N static row (cited, not re-run):** `tb600_h080`, key `ad97c181cbbb4637`. Nominal end flat 113 (71) MPa,
u 0.25 (0.15) against 460 MPa.

**408 / 600 ratios** (block force ratio 866.1 / 1140.9 = 0.759):
- wall forces 0.758 / 0.759 (minus end / back) and 0.761 / 0.760 (plus): **equal to 0.759**. So the rated row scales
  linearly: 113 x 0.759 = 85.8, against 85.7 solved.
- peak von Mises 0.71 (minus) / 0.85 (plus); max principal 0.83 / 0.76. The contact-edge peaks are not linear in the
  load (the patch and the peak node move with the load, and they are not converged), as on the old slot (0.88 / 0.94).
  This is a further reason they are reported only.

## s408_h080 (today's old slot, reference only): collected
- `C:/PX2work/fe_cache/ea85453157cfa90f` held the finished .frd/.inp/.dat (215 731 nodes; the client PID had stopped).
- Collected with `python docs/hss_fatigue/slot_collect.py s408_h080`, then `slot_table.py`. Nothing was re-asked.
- Worse (minus) side: average end bearing on the nominal 0.55 x 1.75 flat **319 MPa, u 0.86** against 369.8
  (HSS-FATIGUE's estimate was 320, u 0.86). On the FE patch: 669 end / 334 back MPa. Peak von Mises 1869 MPa (u 5.05,
  elastic contact edge, not rated). Max principal 319 MPa.
- Plus side: 201 MPa (u 0.54).
- The wall forces scale exactly with the block force: 0.759 at 408 / 600 on both walls and sides. The contact-edge
  peaks do not: von Mises 0.88 / 0.94, principal stresses about 0.85-0.86. The contact patch shrinks less than the load.

## cad_sync (docs/cad/CAD-RESYNC.md steps 1, 2 and 4)
- **Stale list** (`python -m px2_twin.cad_stale --parts SliderBody_MidPlateV2 MirrorSliderBody_MidPlateV2 --json`),
  taken after the plate saves and again after the read (`docs/slot_tbone/data/stale_{before,after}.json`). The same
  three rows both times:
  - `data/cad_sync/reference.json`;
  - `docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-20.json` (SEAR-BACKER's refresh; its MidPlateV2 slot hole);
  - mesh set `data/meshes/px2_2026-12-20`.
  All three are behind on the two plates. They wait on the coordinator's accept and on CAD-RESYNC-1220 (spec: out of
  scope here). The first list was taken after the save, not before it. Before the save the same three rows were
  already behind on other parts (SEAR-BACKER's after list).
- **Read:** `python -m tools.cad_sync cosmetic --task SLOT-TBONE --no-step --no-mesh`, read-only. PX2 rebuilt with
  What's Wrong empty. The CAD inventory was identical before and after.
- **Guard:** REFUSED. The 7 refused parts are SEAR-BACKER's still-open ones (BackerBar7075, M4x14, SearNeedle,
  SearSpring, SearSpringSpacerA/B, StopBlock98A), unchanged by this task. **The two plates pass:** mass
  35.661 -> 35.654 g (-0.019 %, within 1 %). They are listed under "changes that do not touch a sim input".
- **Refusal committed** as `data/cad_sync/pending/2026-12-20_slottbone.pending.json`, record
  `data/cad_sync/pending/2026-12-20_slottbone.json` (Decision 5).
- **Commands for the coordinator (written here, never run by this task):**
```
python -m tools.cad_sync accept BackerBar7075 StopBlock98A SearSpringSpacerA SearSpringSpacerB SearSpring --by SEAR-BACKER --record data/cad_sync/pending/2026-12-20_slottbone.json
python -m tools.cad_sync accept SearNeedle M4x14 --by SEAR-BACKER --record data/cad_sync/pending/2026-12-20_slottbone.json
python -m tools.cad_sync accept SliderBody_MidPlateV2 MirrorSliderBody_MidPlateV2 --by SLOT-TBONE --record data/cad_sync/pending/2026-12-20_slottbone.json
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-20_slottbone.pending.json --by SLOT-TBONE
```
  The first two lines re-use SEAR-BACKER's re-validation for its parts (its handoff, cad_sync table), now on the
  latest record. The third makes the saved plates the reference (approved edit; mass -0.019 %; walls, fits and swing
  above). SEAR-BACKER's and GAB-CAM-EDIT's older refusals close with their own `pending --close` lines.

## CAM (noted for the next phase, no CAM work)
The slot's corner toolpath changes: the four Ø1.5 relief plunges move. Two go onto the long walls at the pin-D end,
tangent to the end wall. Two go into the free-end wall. The rectangle pocket path is unchanged.

## Decisions
1. **Redraw the slot contour in Sketch19, not a new feature.**
   - Chose: the slot's 9 entities replaced by the T-bone contour on the same rectangle, in the same sketch under the
     same Cut-Extrude11. The rectangle's dimensions keep their intent: seat corner from pin D, 4.05, 2.05, 14.66 deg.
   - Alternatives: drag the existing arcs (their centres were tied to the corners by coincidences, so the relations
     had to change anyway), or a separate cut feature (section 6: edit the original sketch).
   - Tried first on a scratch copy, which gave the same volume.
2. **The 0.05 mm corner sliver is not drawn.**
   - What `slot_poly_tbone` gives: its front bearing relief is centred 2.00 mm from the back wall. The exact union
     therefore keeps a 1.7 um x 0.05 mm sliver of the rectangle corner beyond the relief (2.8e-5 mm²). That sliver
     has a sharp 90 deg internal corner a Ø1.5 end mill cannot cut, and `flat_mill_check` would FAIL it.
   - Chose: the contour follows the relief arc there. The end wall is planar over 2.00 mm, which is exactly the
     flat's 2.0 mm face, and stays within 0.0017 mm of the wall line up to 2.05 mm. That is inside the 0.005 mm
     acceptance on the centres, so "end flat 2.05" holds to that tolerance.
   - Alternative: the exact union with a 1.7 um line. Not machinable, and a fragile sketch.
3. **FE chunks: HSS-FATIGUE's cached `geom_eb250tb` chunks.**
   - Why: the saved centres are within 0.0005 mm of them, and the rectangle within 0.0005 mm, 160 times below the
     0.08 mm mesh. The sliver of Decision 2 is 2.8e-5 mm² against the edge break and mesh.
   - Gain: the 408 N case is the 600 N case's exact geometry and mesh recipe, so the 408 / 600 ratio is clean.
   - Alternative: rebuild the chunks from the read-back. That gives a different STL and the same physics within
     0.0005 mm.
4. **STEP copies to the worktree scratch, not to his `STEP/` folder.**
   - Why: CAD-RESYNC-1220 owns the derived files, and cad_sync ran `--no-step` as SEAR-BACKER did. Writing into his
     folder is avoided when not needed.
   - The exports exist and were made after the last save (`scratch/st/*_SLOT-TBONE.step`, not committed).
5. **Refusal file renamed to `2026-12-20_slottbone.*`.**
   - What happened: `cad_sync cosmetic` without `--tag` writes `<date>_sync.*`. That overwrote GAB-CAM-EDIT's
     committed refusal of the same name in the worktree.
   - Fix: GAB-CAM-EDIT's two files restored from git, unchanged. This read's record and list saved as `slottbone`,
     with their internal tag and paths edited to match. No guard content was changed.
   - Alternative: re-read with `--tag`. That is another 15 min of SolidWorks for the same record.
6. **A. Slider not saved.** It opened clean (not dirty) with the saved plates. The swing poses were in-memory transforms,
   restored and closed unsaved. Its SHA-256 is unchanged.
7. **Rated row = average bearing on the nominal flat; the FE-patch average is reported.**
   - The spec's acceptance line lists "nominal 2.05 x 1.75 flat and FE patch" next to "rated". The lock entry (newer,
     Gabriel's) says: the rated row is the average bearing, "nominal end flat and FE contact patch reported". His card
     showed only the nominal end-flat value, and the lock quotes only nominal numbers (u 0.92 -> 0.25).
   - Chose: rate the nominal flat (u 0.23 / 0.15). Report the patch average plainly: end 425 MPa, u 1.15 on the worse
     side; back 600 MPa, u 1.62.
   - The 600 N T-bone patch values (469 / 537 vs 460) were already on HSS-FATIGUE's table when Gabriel chose. So this
     is the same position he accepted, not a new finding.
   - Alternative: rate the patch average and park needs_human. That would re-ask a question he answered at 17:50, on
     the quantity the bed-in he accepted is about.
8. **No `data/fe_fields/manifest.d/SLOT-TBONE.json`.** No field is exported for the twin. The slot studies of
   HSS-FATIGUE and SEAR-BACKER have no manifest entry either. The plate field resync is CAD-RESYNC-1220's.

## Next steps (coordinator)
- Run the accept and `pending --close` commands above (never run here), then CAD-RESYNC-1220: the envelope, the mesh
  set and the plate FE fields on the saved slot.
- Next phase's CAM: the slot's four Ø1.5 relief plunges moved (Sketch19).
