# GAB-CAM-EDIT: change log of Gabriel's CAD (2026-12-20)

CAM-FLOOR's cam floor-end re-shape (30° ramp into an R0.5 foot), applied as written (`docs/handoffs/CAM-FLOOR.md`,
"Steps for Gabriel", steps 1-7) to `Components/LeftCam.SLDPRT`, then `Components/MirrorLeftCam.SLDPRT` rebuilt.
Local SolidWorks 2025 through GG-SolidWorks-MCP, CAD toolbox recipe (`docs/cad/toolbox/CAD_TOOLBOX.md`).
Approval: Gabriel 12-20 ~09:05 "Re-shape + Koyo (Recommended)", 12-20 ~13:40 "If there's no reason have a worker do it"
(`run2/lock/2_build.md`). Record: `data/cad_snapshots/2026-12-20_GAB-CAM-EDIT.json`. Part coordinates in mm.

## Backup and read-back before (measured in CAD)
- `C:/Users/gabri/OneDrive/PX2/_archive/GAB-CAM-EDIT_before_2026-12-20.zip`, SHA-256
  `e4660270d7931b41eef3b14bdcadb87c9606d8e5f8e4b7e0339bea6ea611a9e7` (testzip clean; inside: LeftCam d5ce3f0b...6333d2,
  MirrorLeftCam 159162db...a8587). The run's whole-folder zip `_backups/PX2_backup_2026-12-20_GAB-CAM-EDIT_run2.zip` also exists.
- LeftCam: SHA-256 d5ce3f0bbc2d3ce933d5387c15fdb64a9a1f4504b3ffc0d59e922d006b6333d2, 6240.447 mm³, 17.536 g (7075-T6 (SN)),
  one body, 238 faces, 0 rebuild errors, What's Wrong empty, `sketch_audit` empty, Fillet4 14 edges R1.49, last features as
  CAM-FLOOR lists, `Sketch_FloorDrop` D2 1.52 / D3 0.674398 / D4 1.602922 / D5 15.699078. Its toolbox `inventory` is
  **identical** to CAM-FLOOR's copy `inv0.json` (title aside). MirrorLeftCam SHA-256 159162db...a8587.
- `fillet_record` taken before the first edit (13 features); not needed afterwards (no fillet lost its edges except
  `Fillet_StepCorner_R02`, which step 5 re-picks by hand as written).

## Edits (all inside `quiet()`, saved after step 2, after step 3 and at the end)
| step | feature | old | new |
|---|---|---|---|
| 1 | rollback bar | end | before `Fillet_FloorDrop_R02` |
| 2 | `Sketch_FloorDrop` D2 | 1.52 | 1.039615 |
| 2 | `Sketch_FloorDrop` D4 / D3 / D5 | 1.602922 / 0.674398 / 15.699078 | 1.424570 / 0.496046 / 16.145127 |
| 2 | check: volume with the bar there | 6240.256 mm³ | 6240.303 mm³ (copy: 6240.26 -> 6240.30) |
| 3 | `Sketch_FloorRamp` (new) on `Boss-Extrude7`'s wall face, normal (0.928524, -0.371274, 0) | - | 5 lines + 1 arc, fully defined: R0.5; 14.326576 origin to the vertical line; 1.3 and 0.4 origin to the two horizontals; 0.580385 between the verticals; 120° vertical-to-ramp; 0.7 vertical length; vertical x2, horizontal x2, tangent arc-ramp and arc-z0.4 line |
| 3 | `Cut_FloorRamp_R05` (new) | - | blind 1.0 mm, toward the window (reverse direction, as the copy) |
| 3 | check: volume with the bar there | 6240.303 mm³ | 6240.267 mm³ (copy: 6240.27) |
| 4 | rollback bar | before `Fillet_FloorDrop_R02` | end; `Fillet_FloorDrop_R02` rebuilt by itself (1 edge, R0.2, tangent chain) |
| 5 | `Fillet_StepCorner_R02` edges, R0.2 | 3 lost edges (error) | the 3 edges of step 5, found at < 0.0002 mm from the copy's: (−1.286, 15.943, 0.6)-(−1.417, 15.996, 0.6); (−1.417, 15.996, 0.6)-(−1.603, 16.070, 0.831); (−1.603, 16.070) z 0.831-1.1 |
| 7 | MirrorLeftCam | 6240.440 mm³ (old) | rebuilt and saved, 6240.446 mm³ |

The sketch frame of the new sketch came out identical to the copy's (origin (−6.922, 2.768, 0), x (0.371274, 0.928524, 0)),
so the copy's dimension values were used unchanged.

Step 3, first try: `FeatureCut4` made the cut toward the lobe (volume 6240.303 -> 6239.817, −0.486 mm³, the "cut into the
lobe" the step warns of). The direction was flipped in the same feature (`ReverseDirection`, as on the copy) before any save;
the check then read 6240.267. Nothing else was tried.

## Checks after (measured in CAD, read back from disk after closing)
- LeftCam: SHA-256 ff360b5a9e8a5257a40108df2a369cfd5d8b2346c257f96d08c0f2fd325e89ae, **6240.453 mm³, 17.536 g, one body,
  242 faces, 0 rebuild errors, What's Wrong empty, Fillet4 14 edges (R1.49)**, `Fillet_StepCorner_R02` 3 edges R0.2,
  `Fillet_FloorDrop_R02` 1 edge R0.2, `sketch_audit` empty (every sketch fully defined).
- `inventory_diff` against the before-inventory: `plane faces 71 -> 70`, `cylinder faces 98 -> 97`, `concave R0.200 faces 8 -> 7`
  = CAM-FLOOR's diff (the old step face, the R0.2 step foot and its corner are gone; the ramp, R0.5 foot and blends replace
  them). The full after-inventory is **identical** to the copy's `inv1.json` (every fillet's edge count and radius, every face
  type and radius count, 242 faces, 568 edges, 6240.453 mm³).
- MirrorLeftCam: SHA-256 5da382c8493b253254637732dabd756aabc4d13f19f502c991a4b58906dde897, 6240.446 mm³ (0.007 under LeftCam,
  as before), 242 faces, one body, 0 rebuild errors. Its external references are unchanged in kind (body of LeftCam, in-context;
  a PX2 plane, out of context, as before).
- `flat_mill_check`: not run, not required: the cam is not a plate part and not one of the aluminium plates or triggers
  (spec step 4). CAM-FLOOR's handoff gives the tool, set-up and direction of each new face.
- His CAD folder (301 SolidWorks/STEP files outside `_archive*` and `_backups`, size, mtime, SHA-256): **299 identical, only
  LeftCam.SLDPRT and MirrorLeftCam.SLDPRT changed**, none added or removed. No assembly or other part saved.
- Same as the copy: STEP of the saved LeftCam (`scratch/gce/LeftCam_GAB-CAM-EDIT.step`, exported after the last save, kept
  out of his `STEP/` folder) against `docs/fe/inputs/LeftCam_FLOOR_rampdown.step`: 286 faces each, OCC volume 6240.5059 both,
  the 19 faces in the floor-end box x −2.4..−0.5, y 15.0..17.0, z 0.2..1.2 all match by type, area and centroid
  (worst area + centroid difference 1e-5). **Same geometry: no FE re-run.**

## Left as it is (out of scope)
- RightCam side: MirrorLeftCam is the LeftCam mirror (MirrorStock body of LeftCam); nothing else edited.
- Gabriel's `STEP/` folder exports and the twin's cam rows, meshes and FE fields: CAD-RESYNC-1220.
