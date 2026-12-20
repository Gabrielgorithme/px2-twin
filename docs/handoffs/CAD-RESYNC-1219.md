# CAD-RESYNC-1219 handoff (2026-12-20, session 2)

## Plain summary

The twin and the studies now match Gabriel's CAD after the sear-stop edits of 12-19 (SEAR-CAD) and the slider
re-mate of 12-20 (SEAR-ASM), with one exception left for the next session.

- **The latch still works with the new sear and spring.** The new sear's latch face is the old one (matches to
  0.0008 mm next to the nut contact), and the latch twin run at the old spring and at both ends of the new spring's
  band gives the same capture, release, break angle and pull (moves of 0.03 N at most). Every case passes.
- **The two waiting refusals are closed.** The 19 parts CAD-STALE could not accept, and the 15 this task's own read
  found, were accepted only after their checks passed. The "moved" placements of 12-17 23:02 and the sear needles are
  the CAD's own loose freedoms (a screw spinning on its axis, needles rolling round their axle, 0.0003 mm mate noise),
  not edits: the same unchanged files read differently at each opening. The guard now passes on all 120 parts.
- **A new 3D mesh set (px2_2026-12-20) is built from today's CAD** and checked in the viewer (pose 0.098 mm, all 237
  parts drawn). The twin's builds still open their old sets, because the stress fields are baked on those; moving
  p2_sized to the new set needs those fields re-baked (a follow-up).
- **Fresh STEP copies for FE** (two slider plates, Tensioner, both trigger halves), each within 0.05 % of the part's
  volume in SolidWorks, the plates in the same frame as the old copies with the moved pin D hole in place.
- **Sear outlines re-read** (plates and the slice the nut sees); the trigger study loader now uses them.
- **Gabriel's CAD was never saved**: 209 files identical before and after (size, time, SHA-256). SolidWorks crashed
  once during a STEP export of the whole assembly (02:39); it was restarted once and nothing was lost (nothing of his
  was open). The read then reused the complete export of 02:30 from the same unchanged files.
- **Left for the next session:** `data/cad_snapshots/2026-12-01_cam_grooves_hooks.json` (CAD-11) is not just missing a
  fingerprint as CAD-STALE thought: it describes the 12-01 cam, and the cam was redrawn on 12-12/13. Its re-extraction
  is in "Next steps".

## 1. Pending refusals

### Re-validation: latch (TRIG-CHK1 loads 517 / 600 N, TRIG-HW's four final load cases)
`docs/cad/CAD-RESYNC-1219/latch_recheck.py` runs SEAR-CAD's latch twin (`docs/sear_cad/latch_cad.py` ->
`docs/sear_bush/bush_twin.py`, nothing edited), design `l2cad_v-0.52_c2.8`, drawn rest −0.95°, nominal geometry,
spring offset at the latch s −14.0 (old spring) -> −12.7 / −10.1 N·mm (new 1.4 mm stock spring, SEAR-CAD band).
Table `docs/cad/CAD-RESYNC-1219/latch_recheck.json`. **Simulated** (2D latch twin); spring torques **assumed**.

| load | spring s (N·mm) | capture / release | break ° (≤ 4.0) | pull N (15-45 window) | R1 mm | R3 mm (0.8-1.0) | N_ns N | fails |
|---|---|---|---|---|---|---|---|---|
| 517 N μ 0.05 | −14.0 -> −12.7 / −10.1 | yes / yes | 3.201 -> 3.201 / 3.202 | 18.01-25.25 -> 18.01-25.24 / 18.00-25.22 | 1.564 | 0.917 | 818.4 | none |
| 517 N μ 0.30 | −14.0 -> −12.7 / −10.1 | yes / yes | 3.561 -> 3.561 / 3.562 | 21.01-29.47 -> 21.01-29.46 / 21.00-29.44 | 1.564 | 0.917 | 896.5 | none |
| 600 N μ 0.05 | −14.0 -> −12.7 / −10.1 | yes / yes | 3.105 -> 3.105 / 3.106 | 20.29-28.47 -> 20.28-28.47 / 20.27-28.45 | 1.558 | 0.918 | 949.9 | none |
| 600 N μ 0.30 | −14.0 -> −12.7 / −10.1 | yes / yes | 3.434 -> 3.434 / 3.435 | 23.75-33.35 -> 23.74-33.34 / 23.73-33.32 | 1.558 | 0.918 | 1040.5 | none |

Margins: break 0.44° under the 4.0° creep limit (μ 0.30, 517 N), pull floor 3.0 N over 15 N, cap 11.7 N under 45 N,
R3 0.08 mm inside the band. These agree with SEAR-CAD's 300-draw Wide run at s −10.1 (0 no-latch, 95 % bound 1.0 %,
`docs/sear_cad/latch_rows.json`), which was made on the same Sear file (SHA-256 `65772b22…`, this task's read).
The latch faces themselves were checked on the CAD read-back: the nut-sear contact B(−192.036, 13.694) lies on the
re-read slice (0.0 mm) and the nose outline within 1.5 mm of it matches both the TRIG-FIX and SEAR-BUSH specs to
0.0008 mm (section 4). The SEAR-BUSH re-read (`searbush_reread_2026-12-20.json`) finds sear pivot, pose 2.7908°, axle
hole, roller, needles, axle, trigger and nut pivots as the latch spec has them. (The first, unwatched session's
`hw_twin` rows in `audit_out/` were made by a script it did not keep; they are not used here.)

### The 12-17 23:02 saves and the other placement-only refusals (`placement_check.json`, measured)
| part | 12-19 read vs reference | 12-20 read vs reference | what it is |
|---|---|---|---|
| ArmSpacer, PlateArm, PlateArm_ M | 0.00027 mm, rotation entry 2.4e-6 | 0.00000 mm, 1e-8 | mate-solver noise of one opening (25x under drift's 0.01 mm) |
| PlateMidarmV2(_M), PlateSliderV3(_M) | ≤ 0.00008 mm, ≤ 1.9e-6 | ≤ 0.00001 mm, ≤ 1.1e-7 | same |
| M4x14 (4 + 4) | 0 mm, spin 0.025° | 0 mm, spin 1.914° about the screw's own axis | free spin of a screw: engagement and tip pin unchanged |
| SearNeedle (9) | 0.117 mm | 2.93 mm; 0.45 mm in the 02:30 read | needles at r 1.500 mm about the unchanged roller axle in every read: free roll (TRIG-STOCK saw the same) |

The CAD files are identical across the 12-19 and 12-20 reads for these parts, so nothing a simulation reads moved.

### The approved edits, as read (12-20 record)
- Six slider plates: pin D hole (r 1.5) from part (−12.0, 27.887) to (−12.25, 25.387) = B(−208.0, 12.0) -> (−210.50,
  12.25); MidPlateV2 (and mirror): the stop-dowel hole B(−202.5, 14.18) replaced by the backer slot; boxes and masses
  unchanged or −0.048 %. The guard also listed an r 0.9 cylinder of MidPlateV2 at part (−21.04, 69.73) as gone: its
  faces are identical (centre, radius, area 1.6965 mm²) in SEAR-CAD's pre-edit archive copy and in the current file
  (`cyl_check_2026-12-20.json`): a change in what the read's cylinder filter keeps, not in the part.
- SearSpring, SearSpringSpacerA/B and the pin D dowel (StopDowel3x24-4) at B(−210.50, 12.25) (SEAR-ASM's re-mate);
  StopDowel3x24-1 (the old sear-stop dowel) and SearStopSleeve gone: **superseded** (12-19 ~20:55,
  `run2/lock/7_order_and_later.md`), not accepted as live stop parts: SearStopSleeve left the reference ("removed"),
  StopDowel3x24 is accepted for its live instances (nut stop -2, pin D -4).
- Sear: 7075-T6 (SN), 2.663 g; StopBlock98A (no SolidWorks material, printed Flexfill 98A) and BackerBar7075
  (7075-T6, 0.390 g, 14.8 mm) inserted; both added to the registry (`data/cad_sim_deps.json`, trigger hardware group,
  with SEAR-CAD's stop rows).

### Accepts run (`--by CAD-RESYNC-1219`), each after its check above
```
python -m tools.cad_sync accept Sear SearSpring SearSpringSpacerA SearSpringSpacerB StopDowel3x24 SearNeedle SliderBody_MidPlateV2 MirrorSliderBody_MidPlateV2 SliderBody_OutPlateV2 MirrorSliderBody_OutPlateV2 SliderBody_MidPlate2 ArmSpacer PlateArm "PlateArm_ M" PlateMidarmV2 PlateMidarmV2_M PlateSliderV3 PlateSliderV3_M M4x14 --by CAD-RESYNC-1219 --record data/cad_sync/pending/2026-12-19_cadstale.json
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-19_cadstale.pending.json --by CAD-RESYNC-1219   # closed
python -m tools.cad_sync accept ArmSpacer M4x14 PlateArm "PlateArm_ M" PlateMidarmV2 PlateMidarmV2_M PlateSliderV3 PlateSliderV3_M SearNeedle SearSpring SearSpringSpacerA SearSpringSpacerB StopDowel3x24 SearStopSleeve StopBlock98A BackerBar7075 Sear SliderBody_MidPlateV2 MirrorSliderBody_MidPlateV2 SliderBody_OutPlateV2 MirrorSliderBody_OutPlateV2 SliderBody_MidPlate2 --by CAD-RESYNC-1219 --record data/cad_sync/pending/2026-12-20_resync1219.json
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-20_resync1219.pending.json --by CAD-RESYNC-1219  # closed
python -m tools.cad_sync pending   # 0 open pending refusal(s)
```
The second accept re-takes the 12-17 group from the 12-20 read: the first accept had put the 12-19 opening's noise
into the reference (rotation entries 2.4e-6 against the guard's 1e-6).

## 2. cad_sync to a PASS, mesh set
- Read: `cosmetic --tag resync1219 --task CAD-RESYNC-1219 --no-step --no-mesh` (12-20 02:41-02:51, 120 parts, rebuild
  OK, What's Wrong empty, CAD identical after), refused 15 parts (parked under `data/cad_sync/pending/`, committed),
  then the accepts: **`guard`: PASS, 120 parts read, 120 in the reference.** Record filed in
  `data/cad_sync/records/2026-12-20_resync1219.json` with the STEP `PX2_2026-12-20.STEP` (17 817 828 bytes, SHA-256
  `f69a7104…`) exported 02:30 by this task's first session from the same files.
- Mesh: `cosmetic --record data/cad_sync/records/2026-12-20_resync1219.json --mesh-id px2_2026-12-20`: frame check
  PASS (0.0002 mm), part map residuals as the 12-17 set (cams 0.0003-0.0004, limb tips 0.06, nut 0.298; sear 0.729 and
  trigger 1.719 not animated, as in 12-17), **viewer: ok, badge "CAD of 2026-12-20 ... matches this build", pose
  0.098 mm (≤ 1.0), 237 parts, 0 missing**. The tool returns 1 on its "unassigned nodes 9" line: the same nine small
  latch-hardware nodes are unassigned in the 12-17 set (spacers, washers, sleeves, stop block, backer).
- `index.json`: the new id is listed; `builds` are kept as they were (p2_sized 12-17, p2_pick 12-14), see Decisions 3.
  Default view unchanged; no option added.

## 3. FE STEP copies (`fe_steps.py` -> `fe_steps.json`, measured)
Exported read-only by `sw_export.py` (selection cleared before reading and before exporting, AP214, into `scratch/`,
never into his folder), then written beside the old copies.

| copy (new file `docs/fe/inputs/`) | SolidWorks volume mm³ | STEP volume mm³ | vs SolidWorks | old copy mm³ -> new |
|---|---|---|---|---|
| `SliderBody_MidPlate2_frameB_2026-12-20.step` | 8125.048 | 8124.174 | −0.011 % | 8111.160 -> 8124.174 (+0.16 %) |
| `SliderBody_OutPlateV2_frameB_2026-12-20.step` | 7867.484 | 7863.871 | −0.046 % | 7851.098 -> 7863.871 (+0.16 %) |
| `Tensioner_2026-12-20.step` | 19772.792 | 19772.795 | 0.000 % | 15747.145 -> 19772.795 (+25.6 %, the 12-14 Tensioner) |
| `TriggerLeft_2026-12-20.step` | 3399.314 | 3399.383 | +0.002 % | 3475.602 -> 3399.383 (−2.19 %) |
| `TriggerRight_2026-12-20.step` | 3286.654 | 3286.652 | 0.000 % | 3383.294 -> 3286.652 (−2.86 %) |

Plates: same affine as the old copies (FE-COCK `geom_meta.json`, FE-HANDLE `geom_SliderBody_MidPlate2.json`); boxes
equal the old ones except the top, 23.0 -> 25.4 mm (the STOPS-CAD boss, CAD-STALE's number); the new pin D hole is
open at B(−210.50, 12.25) with material all round at r 1.65 (12/12) and the old place B(−208.0, 12.0) is solid (the
old copies show the reverse). Tensioner and triggers: part frame, as the old copies.

## 4. Other derived files
| file | what was done | old -> new |
|---|---|---|
| `docs/sear_chk/cad_profiles.json` (SEAR-CHK, 12-16 steel sear) | superseded by `docs/cad/CAD-RESYNC-1219/sear_cad_profiles_2026-12-20.json` (`sear_profiles.py`, gmsh on the STEP copy). SEAR-CAD's sear is two 5.25 mm plates, so the old three plates are layer bands (y_B = 5.25 − z_m) | centre volume 485.65 -> 525.61 mm³, silhouette 69.40 -> 75.19 mm²; cheeks 198.28 / 204.85 -> 213.25 / 208.67 mm³; whole sear 947.53 mm³ (SolidWorks 947.529) |
| `sear_vs_nut_B()` centre plate | new `sear_vs_nut_2026-12-20.json` (slice \|y_B\| ≤ 3.33 + Ø3 nose dowel); `docs/trigger_hw/hw_geom.py` loads it through the manifest, `historical=True` keeps TRIG-FIX's | area 107.0 -> 91.0 mm²: + the flat stop lug (+5.8 mm² vs SEAR-BUSH), − the roller fork; nose within 1.5 mm of the contact 0.0008 mm |
| `docs/sear_bush/searbush_asbuilt_spec.json` | checked (re-read, table in section 1); `cad_resync_1219` block added: new spring band, stop block, TRIG-STOCK channel | geometry unchanged; s −14.0 -> −12.7..−10.1 N·mm |
| `data/string_spec.json` | checked: CAD cord diameters are this spec's (2.673 / 1.895 / 2.117 ...); the 12-17 saves re-posed paths only | none (Load primary +1.43 mm³ = 2 × 0.253 mm of the 1.895 zone) |
| `docs/cad/CAD-STR/string_geometry.json` | `string_geometry.py` regenerates it byte-identical; string parts' volumes and boxes equal LIMB-PATH's 12-17 read, which drew them from it | none |
| `data/cad_snapshots/2026-12-03_CAD-D1_nut.json` | hash read: NutV2 745.0369 mm³, 5.856 g = CAD-D1's read; not saved since 12-03 | none |
| `data/cad_exports/2026-12-14_TWIN-MESH_cam` | hash read: LeftCam 6240.379 -> 6240.447 mm³ (+0.0011 %), +0.0002 g, CoM ≤ 0.0002 mm (12-14 23:28 save); not re-extracted (Decisions 5) | none used |
| `data/cad_snapshots/2026-12-01_cam_grooves_hooks.json` | **behind** (12-01 cam; redrawn 12-12/13); next session | — |

Every refreshed row of `data/cad_sync/derived.json` carries the hash of this task's own read
(`update_manifest.py`, from the record's `cad_files.files`).

## `python -m px2_twin.cad_stale` (12-20 03:16, exit 1; full JSON `docs/cad/CAD-RESYNC-1219/cad_stale_after.json`)
```
STALE (1):
- data/cad_snapshots/2026-12-01_cam_grooves_hooks.json (read 2026-12-01 by CAD-11): LeftCam unknown, saved 12-14 23:28
    why: LeftCam redrawn after this read (FE-1212's 12-12/13 cam); genuinely behind. Re-extraction: next session
Current: 19. Pinned on purpose: 5. Superseded (newer file named): 9.
  pinned: frozen baseline, drift's 11-30 pack, 12-01 as-built (as before); data/meshes/px2_2026-12-17 (p2_sized's set,
          FE fields baked on it); data/meshes/px2_2026-12-14 (p2_pick's rigid snapshot limb)
  superseded: CAD-D3 trigger faces, 11-30 envelope, trigfix sear (as before + sear_vs_nut now from this task); the five
          old FE STEP copies -> their _2026-12-20 copies; sear_chk/cad_profiles.json -> sear_cad_profiles_2026-12-20.json
No open pending refusal.
```

## CAD inventory (`docs/cad/CAD-RESYNC-1219/cad_inventory_2026-12-20.json`, `inventory.py`)
209 SolidWorks files (`.SLDPRT/.SLDASM/.SLDDRW`, outside `_backups`, `_archive`, `STEP`): identical at 02:19 (first
session), 02:36, after the crash, and 03:17 (size, mtime, SHA-256; digest `fcef509885af87c2` before and after). The
only file added under the PX2 folder by this task is the first session's `STEP/PX2_2026-12-20.STEP` (cad_sync's
standard export); the crashed second export left no file.

## Decisions
1. **Latch re-validation re-run, not only cited.** SEAR-CAD's rows are on the same Sear file (same SHA-256) and could
   have been cited; the four TRIG-HW final loads × three spring values are cheap (12 cases, 3 workers), so they were
   re-run with SEAR-CAD's twin and cited alongside. Alternative: TRIG-HW's `hw_twin.py` as it is: it runs the 12-03
   TRIG-NUT spec with the old roller-less sear, not the sear that is built.
2. **Placement-only refusals accepted as CAD freedoms**, with the evidence of three reads of identical files
   (`placement_check.json`) and TRIG-STOCK's same finding for the needles. Alternative: fixing the free spins in his
   CAD: an edit of his assembly, outside a read-only task, and it changes nothing a simulation reads.
3. **New mesh set registered, builds not moved.** `cad_sync` would set p2_sized to px2_2026-12-20; the FE fields
   (glb_sha256 of px2_2026-12-17) and `tests/test_fe_pick.py` / `tests/test_fe_export.py` are tied to the 12-17 set,
   and p2_pick keeps the rigid snapshot limb of the 12-14 set (LIMB-TWIN). Re-pointing would show stale fields or need
   a test edit nobody authorised. The two old sets are `pinned` in the manifest with that reason; the field re-bake on
   the new set is a follow-up (ideas). Alternative: build a p2_pick set from today's CAD: it would draw the sized limb
   on p2_pick.
4. **STEP copies beside the old ones** (`*_2026-12-20.step`), old rows `superseded_by` (CAD-STALE decision 2). The old
   copies are inputs of committed FE results; overwriting them would make those irreproducible. Their readers still
   name the old files; a new study uses the dated copy.
5. **TWIN-MESH cam export not re-extracted**: the cam changed by 0.0685 mm³ (0.0011 %) and 0.0002 g since the export,
   far under anything `masses.py` uses; the row records today's hash and that difference.
6. **The read ran `--no-step` and took the 02:30 export** after SolidWorks crashed in the second export (02:39,
   restarted once per section 6). Same tool, same files (inventory identical 02:19 / 02:36 / after), so the STEP is the
   CAD of the record. Alternative: a third full export: the same crash risk on a shared PC for a byte-equivalent file.
7. **Sear plates as layer bands.** SEAR-CAD's 7075 sear is two 5.25 mm plates, not SEAR-CHK's three bodies; the bands
   (cheek 1.75 / centre 7.0 / cheek 1.75) keep SEAR-CHK's meaning. New files beside the old (decision 2 of CAD-STALE).
8. **Registry entries for StopBlock98A and BackerBar7075** in the trigger hardware group (same re-validation as the
   spring and stops). Data the guard asked for; no threshold or check changed.
9. **The CAD-11 cam snapshot left for the next session** (see below), not pinned: its readers are live code.

## Next steps (status continue)
Done and committed: everything above. Left: **`data/cad_snapshots/2026-12-01_cam_grooves_hooks.json` (CAD-11)**.
- It is behind on two sources, not one: LeftCam (redrawn 12-12/13 by FE-1212: 17.340 g in the 12-04 TWIN-1C export -> 17.535 g; this snapshot's
  `cam` section still has the 12-01 R8-hub / R28 tracks) and PlateSliderV3 / _M (saved 12-06 20:48 / 20:49, the
  `hooks` section). The row names only LeftCam: add the two plates as sources.
- Readers: `px2_twin/core/string_seat.py` (`hooks` only), `px2_twin/sims/string_opt/buildable.py` (cam
  `primary_track` R6 arc), `px2_twin/sims/carriage_statics/plate_notch_geom.py` / `rear_stop_study.py` (C frame,
  between-and-behind hook plates), `px2_twin/core/validation.py` (cites it for carriage_statics).
- Recipe: CAD-11's builder `data/cad_exports/tools/build_cad11.py` on a fresh raw read (part documents opened
  read-only, as in `data/cad_exports/2026-12-01_CAD-11_raw/`: LeftCam sketches / comp curves / faces, PlateSliderV3
  faces and features) into a new dated snapshot beside the old one (old row `superseded_by`), then each reader's number
  old -> new; a design number that moves is a card for Gabriel. The 12-13 cam's tracks are in
  `data/cad_snapshots/2026-12-13_FE-1212_LeftCam.json` and the twin's cam outline
  `px2_twin/web/3d/twin/cam_outline_px2_2026-12-17.json` (compare first: the hooks may be unchanged).
- Then `python -m px2_twin.cad_stale` must list no stale row; the tests below again.

## Files
- `docs/cad/CAD-RESYNC-1219/`: `latch_recheck.py/.json`, `placement_check.py/.json`, `sw_export.py` +
  `sw_export_2026-12-20.json`, `sw_cyl_check.py` + `cyl_check_2026-12-20.json`, `fe_steps.py/.json`,
  `sear_profiles.py`, `sear_cad_profiles_2026-12-20.json`, `sear_vs_nut_2026-12-20.json`, `searbush_reread.py` +
  `searbush_reread_2026-12-20.json`, `update_manifest.py`, `inventory.py`, `cad_inventory_2026-12-20.json`,
  `cad_stale_after.json`
- `data/cad_sync/`: `reference.json`, `derived.json`, `records/2026-12-20_resync1219.json`, `pending/` (both closed)
- `data/cad_sim_deps.json` (two parts), `docs/trigger_hw/hw_geom.py` (`sear_vs_nut_B`), `docs/sear_bush/searbush_asbuilt_spec.json` (block)
- `data/meshes/px2_2026-12-20/`, `px2_twin/web/3d/meshes/px2_2026-12-20/`, `index.json` (id only),
  `px2_twin/web/3d/twin/partmap_px2_2026-12-20.json`, `data/cad_snapshots/2026-12-20_CAD-SYNC_export.json` (classified)
- `docs/fe/inputs/*_2026-12-20.step` (5)

## Tests
`tests/test_line_endings.py tests/test_cad_sync.py tests/test_cad_stale.py px2_twin/sims/latch_contact/test_chk1.py`:
37 passed. `tests/test_drift.py tests/test_drift_classification.py`: 150 passed. `tests/test_twin_partmap.py
tests/test_fe_pick.py -m "not slow"`: 8 passed. `px2_twin/web/3d/test_viewer3d.py -m "not slow"`: 13 passed.
No test, guard or threshold changed.
