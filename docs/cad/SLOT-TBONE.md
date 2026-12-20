# SLOT-TBONE change log: T-bone reliefs in the MidPlateV2 backer slot (2026-12-20)

Approval: Gabriel 12-20 ~17:50, "T-bone slot, judge on average (Recommended)" (`run2/lock/7_order_and_later.md`), on
HSS-FATIGUE's card `docs/cards/HSS-FATIGUE_slot.png`.
Record: `data/cad_snapshots/2026-12-20_SLOT-TBONE.json` (measured in CAD, read back from disk after the save); data and
scripts `docs/slot_tbone/`. Frame B, mm. Plate sketch to B: x_B = sy - 235.8867, z_B = -sx (as SEAR-BACKER).

## Backup and inventory
- `C:/Users/gabri/OneDrive/PX2/_archive/SLOT-TBONE_before_2026-12-20.zip`, sha256
  `8023a08e35cd4bb05847aef859e8aaa98fd0763a90c78bd8a3191f19674b364f` (SliderBody_MidPlateV2, MirrorSliderBody_MidPlateV2,
  A. Slider; testzip clean). Run backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-20_SLOT-TBONE_run2.zip`.
- Inventory (every .SLDPRT/.SLDASM/.SLDDRW outside `_archive`/`_backups`/`_archive_run1`: size, mtime, sha256;
  `docs/slot_tbone/inv.py`): 210 files before, 210 after, 208 identical. Changed: SliderBody_MidPlateV2
  (a0e1f392 -> b04fe3b2), MirrorSliderBody_MidPlateV2 (7e1ee89a -> 6011308b). A. Slider unchanged (32918285): it
  opened clean and was closed unsaved.

## Read-back before the edit (matches SEAR-BACKER's save)
- SHA-256 of both plates and A. Slider = SEAR-BACKER's after values.
- Sketch19: rectangle corners (relief centres) B(-206.778, 11.677), (-202.85985, 10.65202), (-202.34103, 12.63528),
  (-206.25918, 13.66026): within 0.00005 mm of SEAR-BACKER's read-back, 0.0005 mm of `slot_geom.py`'s frame. Fully
  defined, What's Wrong empty, `sketch_audit` [] (nothing under-defined in the part).

## Edit (SliderBody_MidPlateV2, Sketch19 only)
The slot's 9 sketch entities (Line9-13, Arc10-13) were replaced by the T-bone contour on the same rectangle, drawn and
related first on a scratch copy (`C:/PX2work/cad_scratch/scr_SliderBody_MidPlateV2.SLDPRT`, same result), then on the
live part inside `quiet()`:

| relief | old centre (B) | new centre (B, read from disk) | slot_poly_tbone (B) | dev |
|---|---|---|---|---|
| bearing end, back wall | (-206.778, 11.677) corner | (-206.05242, 11.48719) on the back wall, tangent to the end wall | (-206.05233, 11.48682) | 0.0004 |
| bearing end, front | (-206.2592, 13.6603) corner | (-205.54625, 13.42208), 2.00 from the back wall, tangent to the end wall | (-205.54610, 13.42169) | 0.0004 |
| free end, back | (-202.8598, 10.652) corner | (-202.67004, 11.37760) on the u0 line, p0 + 0.75 | (-202.66995, 11.37712) | 0.0005 |
| free end, front | (-202.341, 12.6353) corner | (-202.53084, 11.90969) on the u0 line, p1 - 0.75 | (-202.53074, 11.90921) | 0.0005 |

- Contour: back wall line (2.55 mm flat), bearing-end relief arc (180 deg), end wall line 2.00 mm, front bearing-end
  relief arc, front wall line (2.5517 mm), two free-end relief arcs meeting at a cusp. The free-end wall line
  (old Line10) is now a construction line (it lies inside the two free-end reliefs).
- Relations and dimensions (design intent, no auto-dimensioning): seat corner from the pin D centre D2 0.573 /
  D5 3.722 (as before), D12 4.05 (free-end construction line to end wall), D19 2.05 (front to back wall), D20 14.66 deg
  (back wall to a vertical construction line, = 165.34 deg in B), D21 r 0.75 + three equal radii, D22 2.00 (front
  relief centre from the back wall), end wall perpendicular to the back wall, relief tangencies to the end wall (bearing
  end) and to the back / front walls (free end), relief centres on the back wall line / the free-end line. Fully
  defined (swConstrainedStatus 3), `sketch_audit` [].
- Cut-Extrude11 (blind 10 mm through the 2.0 mm wall) unchanged; same cutter (r 0.75).
- **The 0.05 mm corner sliver (Decision 2).** `slot_poly_tbone` centres the front bearing relief 2.00 mm from the back
  wall, 0.05 mm inside the 2.05 mm front wall line, so the exact shapely union keeps a 1.7 um x 0.05 mm sliver of the
  rectangle's corner beyond the relief (2.8e-5 mm2) with a sharp 90 deg internal corner. The CAD contour follows the
  relief arc there instead: the end wall is planar over 2.00 mm and stays within 0.0017 mm of the wall line up to
  2.05 mm (inside the 0.005 mm acceptance), and no sharp corner is left for the Ø1.5 end mill.
- Volume 12683.646 -> 12688.291 mm3 (+4.645; exact area change x 2.0 mm = 4.6452). Mass 35.641 -> 35.654 g.

## After
- MirrorSliderBody_MidPlateV2 (derived MirrorStock, no sketch of its own) rebuilt from the parent: 12688.291 mm3,
  slot outline identical to the parent's in part coordinates (Hausdorff 0.0 mm), 0 errors.
- Read back from disk (both parts closed and reopened): see the table above; relief Ø1.5 (four r 0.75 concave
  cylinders, Cut-Extrude11); rectangle corners unchanged (0.00005 mm vs SEAR-BACKER); end wall flat 2.00 + 0.05 within
  0.0017 mm, back wall flat 2.55 mm; sharp 2D area 11.2813 mm2 (geom_eb250tb 11.2811, 64-segment circles).
- `inventory_diff` (both plates): `body 0: plane faces 44 -> 43` = the free-end wall plane, now inside the two
  free-end reliefs. Intended. On the mirror the diff against the parent's inventory also lists the parent's fillets and
  chamfer as "disappeared": the mirror has no features of its own (MirrorStock); its body line is the same.
- `flat_mill_check(d, "all")`, both plates: best axis z, the same 1 FAIL as before (the pre-existing
  Cut-Slots/Cut-StowGroove corner) and the same 8 WARN (four R0.75 slot reliefs = his Ø1.5 end mill, above the R0.6
  strict minimum; four pre-existing R0.9 corners). Nothing new.
- `part_check`: clean, 1 body, 7075-T6, no under-defined sketch. `save_verified`: ok, 0 errors / 0 warnings.
- STEP copies of both saved plates exported after the last save to the worktree scratch (`scratch/st/*_SLOT-TBONE.step`,
  not committed, not in his folder: Decision 4).

## Fits, walls, swing (measured in CAD, A. Slider loaded with the saved plates, never saved)
| row | rule | before | after |
|---|---|---|---|
| HSS flat / both MidPlateV2 | 0 mm3 (contact) | 0 | **0.0** (contact; seat faces 0.0003 mm) |
| flat end face on the end wall | full | 0.55 mm flat between reliefs | **2.00 mm planar = the flat's 2.0 mm face** (2.05 wall) |
| slot -> pin D hole | >= 1.0 | 1.516 | **2.263** |
| slot -> plate outline | >= 1.0 | 3.190 | **3.428** |
| sear to bar, min over +5..-50 deg | >= 0.2 | 0.906 at -10 deg (SEAR-BACKER) | **0.906 at -10 deg** (every pose equal to SEAR-BACKER's row to 0.001) |
| sear to block, first contact | -33.4 deg | -33.4 | **-33.4** (0.900 latched) |
| sear to SliderBody_MidPlateV2 | — | 0.070 | **0.070** at every pose |
| sear to the new slot faces | > 0 | — | min **0.272** at -10 deg |
The bar and block do not move and their parts are unchanged, so the bar-to-coil and bar-to-S1-leg rows are SEAR-BACKER's.
The other interferences A. Slider reports with the MidPlateV2 plates (PlateSliderV3 bosses, oblong sliders, SliderSpacer,
M2.5x16, FrontSpacer) lie 40 mm and more from the slot (interference body boxes in the handoff): not touched by this edit.

## CAM (out of scope, noted)
The slot's corner toolpath changes: the four Ø1.5 plunge/relief positions move (two onto the long walls at the pin-D
end, two into the free end). The next phase's CAM takes the new Sketch19. No CAM work here.
