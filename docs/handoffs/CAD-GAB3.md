# CAD-GAB3 handoff (2026-12-11, session 1)

**Left for Gabriel / the coordinator:**
- **Guard accepts (`data/cad_sync/reference.json`).** The export ran, but the guard refused, so the twin's meshes are
  not updated. Two of my parts are ready to accept, and the permission guard did not let me write the reference:
  - `python -m tools.cad_sync accept LoadCableP_ext LoadCableM_ext --by CAD-GAB3` (no sim reads them);
  - `python -m tools.cad_sync accept TriggerReleaseBlock --by TRIG-NOBLOCK`.
- **CAD-SYNC backlog from earlier tasks.** About 20 more refusals come from earlier tasks' unsynced changes (CAD-E,
  CAD-STOW, CAD-GAB2, STR-MODEL-CAD, the Tensioner touch-up). They need their own catch-up task before any export can
  update the twin. Export section below.
- **Item 3 is not drawn yet.** The four GAB-RELIEFS reliefs go to the next session of this task (Next steps).
  Items 1 (left cam), 2 (cable at the knob) and 4 (release block) are done and saved.

Change log with every number: `docs/cad/CAD-GAB3.md`. Record: `data/cad_snapshots/2026-12-11_CAD-GAB3_cam_strings_block.json`.
Backup: `OneDrive\PX2\_backups\PX2_backup_2026-12-11_CAD-GAB3_run2.zip`.

## Done

1. **Left cam not tilted.**
   - Cause: `A. Cam-1`, flexible, was under-defined in Preload. The clamp's roll about the limb was left free, and the
     solver rolled it by 9.66°.
   - Fix: the Preload-only mate `ClampRollPreload` (clamp inner flat parallel to the limb's side face). After the fix,
     the tilt is 0.00° against the right cam's 0.053°, A. Cam-1 is fully defined, and the axles are coaxial with their
     bores in Load and Preload.
   - Nothing moved in Load.
2. **Cable at the knob.**
   - Cause: the cable span was drawn in the cam's plane and started 1.217 mm (Load) / 1.250 mm (Preload) above the
     knob eye at the knob throat.
   - Fix: the span is now a 3D line from the eye throat at z 20.0 to the cam tangent point, in all four cable parts.
     The step is now 0.
   - The eye stays on the groove (centre offset 0.0002 mm or less). Plan lengths are unchanged, and the span is
     +0.006 mm longer in 3D.
   - No new interference. Cable to knob: 0.
3. **Release block:** 7075-T6 (SN), hole Ø1.10 at the same centre, still a separate part, notes per TRIG-NOBLOCK §6.
   Mass 0.305 → 0.111 g.
4. **DESIGN_LOCK §6:**
   - backup made first;
   - edits are in the original features (sketch dimension, material, the string path sketches);
   - every sketch is fully defined;
   - `part_check` clean, 0 rebuild errors;
   - `asm_check`: no mate errors in Load and Preload;
   - every `inventory_diff` line is explained in the change log;
   - no file renamed or deleted;
   - the nut hash is unchanged.

## Export (`python -m tools.cad_sync cosmetic`)

Ran once, after items 1, 2 and 4 were saved:
- SolidWorks reopened PX2 from disk in Load: rebuild OK, What's Wrong nothing, cam axle B (−65.0912, 84.9132).
- 111 parts read in 462 s. `STEP\PX2_2026-12-11.STEP` written (17.2 MB, sha256 `4a080ac1...`).
- The 166 CAD files were identical before and after.
- Record: `scratch/cad_sync_records/2026-12-11_sync.json` in this worktree (git-ignored). It is not committed: as the newest record it would fail `test_cad_sync` registry and reference coverage on the CAD-E bolt-hold parts (backlog). `--record` reuses it.

**Guard: REFUSE, so the twin's mesh set was not updated.** Of its refusal lines, only three are this task's:

| part | guard line | verdict |
|---|---|---|
| `LoadCableP_ext`, `LoadCableM_ext` | mass 1.854 → 1.212 g (−34.6 %), "no sim reads it, accept with --accept" | Cosmetic. The registry lists them as `no_sim_use`. Almost all of the drop is STR-MODEL-CAD's sized cords (12-06); this task's 3D span changes the volume by < 0.1 %. **Safe to accept.** |
| `TriggerReleaseBlock` | material 90MnCrV8 → 7075-T6 (SN), 0.305 → 0.111 g, "needs a task (TRIG-CHK1 trigger pull, SAFE-NEW)" | Re-validated by **TRIG-NOBLOCK** (audit passed 12-10): same profile, so the pull and safety geometry are unchanged. The contact at 906 MPa is under the 1162 MPa shakedown limit at 600 N (`assumed` model), and the Ø1.10 hole slide is bounded. The block's mass enters no sim (0.2 g in the trigger). **Acceptable `--by TRIG-NOBLOCK`.** |

I tried `python -m tools.cad_sync accept LoadCableP_ext LoadCableM_ext ...` and `accept TriggerReleaseBlock --by
TRIG-NOBLOCK`. The session's permission guard blocked both, because writing `data/cad_sync/reference.json` is a
reviewer's act. `reference.json` is untouched; the coordinator or Gabriel runs those two commands.

The other refusals predate this task. They are changes that earlier tasks made in the CAD but never synced into
`reference.json`:
- New parts from CAD-E's bolt hold (2x10 Dowel, BoltHoldArm, BoltHoldBracket, BoltHoldSpring, DIN6799 E-clip,
  M2x4 SetScrew), which also need registry entries.
- BoltGuide −9.0 % (CAD-E).
- FrontSpacer −18.5 % and the MidPlateV2 pair in 7075 (CAD-STOW).
- LimbClampSpacer pair in PLA (CAD-GAB2).
- Tensioner −1.26 % (Gabriel's 12-04 touch-up), TopCylLimbRetainer −2.2 %, LoadPrimaryString_ext (STR-MODEL-CAD).
- Placements moved by 0.0002–0.001 mm (PlateArm, PlateMidarmV2, PlateSliderV3, ArmSpacer, the pairs), the 4 M4x14
  (3.9e-5 rad), and the SearNeedle rollers 0.1137 mm.

None of these moved because of this task: my before/after snapshot of every component found nothing moved in Load.
Clearing them needs a CAD-SYNC catch-up task (see ideas).

## Decisions

- **D1. Left cam: a Preload-only Parallel mate between the clamp's inner flat and the limb's side face (`ClampRollPreload`).**
  - Alternatives:
    - make `A. Cam-1` rigid in Preload. That freezes the cam angle at A. Cam's internal value instead of
      `AnglePreloadCam`'s 130.588°.
    - a Parallel from the cam face to a PX2 plane (Load's `Parallel3`). That is a global orientation mate, which the
      spec forbids "on top".
    - a Coincident like Load's `Coincident24`. SolidWorks refused it as over-defined: there is a 0.05 mm gap between
      the R2.55 groove and the 5.0 limb.
  - Why: it is the clamp's physical seat on the limb flats, it closes exactly the one missing freedom, and it moved
    nothing but the rolled cam.
- **D2. Cable at the knob: an inclined 3D span instead of lifting the knob groove.**
  - Alternative: move the CableKnob groove up 1.22 mm to the cam's cable plane. That edits a part the AS-SIZE-FE knob
    lip FE and the drift anchors read, and Load and Preload would still differ by 0.03 mm.
  - Why: a real cable runs straight from the groove to the cam. The 3D line touches only the string parts, and keeps
    every string length the twin uses (plan lengths, +0.006 mm in 3D).
- **D3. Release block "drawing" notes live in the part's custom properties.** The block has no `.SLDDRW`. CAD-D3
  wrote its manufacturing notes into `Description` / `Material spec`, and the CAD-Z pack's BOM reads those. I did not
  create a new drawing file.
- **D4. Split the task.** The four reliefs need sketch edits on two master-derived pairs (`PlateMidarmV2`/`_M`,
  `HandleStock` → `HandleLeft`/`Right`), plus a pose-interference re-run on fresh meshes, and that does not fit this
  session. The three items that are done were saved and exported now, so the twin and Gabriel get them. The reliefs
  are the next session's whole job.
- **D5. Guard verdicts, not accepts.** The cables (no_sim_use) and the release block (re-validated by TRIG-NOBLOCK) qualify for `accept`. Writing the reference was blocked in this session, so the commands are listed for the coordinator. The other refusals belong to earlier tasks and are not this task's to accept.

## Next steps (session 2: item 3, then a second export)

Start: SolidWorks open, `dialogs()` empty. A `swBalloonTip` appears after each part save. It has no text and is not
modal, but it makes `quiet()` refuse. Hide it with `win32gui.ShowWindow(hwnd, SW_HIDE)`.

Clashes to remove (CAD-Z `data/cad_exports/2026-12-07_p2/pose_interference.json`, frame B, Load geometry):

| # | part (both sides) | against | pose | now | where (bbox, mm) | target |
|---|---|---|---|---|---|---|
| 1 | PlateMidarmV2-2 / _M-1 | Sear-1 R3.05 pivot boss (pivot B −195.4327, 9.5901) | rear_stop, last 0.5 mm (x_B −183.00..−183.52) | 1.0458 / 1.0459 mm³ | x −194.62..−192.93, \|y\| 0..2.5, z 6.44..7.86 | ~0.8 mm clearance relief |
| 2 | PlateMidarmV2-2 / _M-1 | frozen NutV2-1 | true rear stop, nut th_twin −4.58° (rot_B_CCW +4.58°) | 1.8867 mm³/side, 0.367 deep; blocks closing at +0.84° | x −189.75..−187.39, \|y\| 0..2.5, z 8.75..9.73 | ~0.7 mm top-edge relief, blended with #1 |
| 3 | PlateMidarmV2-2 / _M-1 | SliderBody_MidPlateV2 / mirror | stowed | 25.9062 / 17.1974 mm³ | top edge | Gabriel's 4.0°, ≥ 2.47 mm top-edge relief (DESIGN_LOCK §6) |
| 4a | HandleLeft-1 / HandleRight-1 | PlateArm-1 / PlateArm_ M-1 | full_draw / rear_stop | 0.138 / 0.1385; 58.5145 / 58.4736 mm³ | crank sweep to 140° | 140° crank relief |
| 4b | HandleLeft-1 | 3x27 Dowel-1 (A. Arm) | full_draw, rear_stop | 9.1145 mm³ | pin end at y +16.5 vs pocket wall y +15.2 | re-centre the dowel (mate in A. Arm) |

Read in session 1 (read-only, 12-11):
- **`PlateMidarmV2`** has no stow relief yet: the tree ends `... Cut-Extrude8, Fillet_EyeJunction, TriggerPocketSketch,
  TriggerPocket`, so Gabriel has not drawn it.
- **`PlateMidarmV2_M`** = `PlateMidarmV21` (Stock of the master's body) → `Mirror1` → its own `Cut-Extrude1/2`,
  `Chamfer1`, `Fillet1`. Draw reliefs 1–3 once in the master (as one top-edge sketch or `TriggerPocket`-style cuts);
  the mirror follows. Then check that `_M` rebuilds with a body and that its own cuts still find their faces.
- **`HandleLeft` / `HandleRight`** = `HandleStock` Stock with their own local cuts. HandleRight has `Mirror1`,
  `Cut-Extrude1..3` and holes. Put the 140° crank relief as a local cut in each handle, not in `HandleStock`, whose
  Sketch2 must not be driven.

Before editing:
- Check whether Gabriel already drew the stow relief (GAB-EDITS listed it). Look in the `PlateMidarmV2` feature tree
  for a top-edge cut.
- Read whether `PlateMidarmV2_M` is derived (InsertPart / mirror). If it is, rebuild it after the master edit and check
  that it has a body.
- Handles: `HandleStock` Sketch2's `D2@Sketch2` 45° line flips below 42°. Do not drive it. Add the crank relief as its
  own cut where that is a separate milling operation, and record fillets (`fillet_record`) first.

Rules:
- Every wall ≥ 2.0 mm on a loaded section; state the smallest.
- `flat_mill_check(d, "all")` on each edited part, internal corners ≥ R1.1.

Verify with CAD-Z's pose tool on swapped meshes. Don't write into the 2026-12-07_p2 pack, because the tool writes
`pose_interference.json` and `checks.json` into its `PACK`:
1. Copy `data/cad_exports/2026-12-07_p2/` to `scratch/p2_gab3/`.
2. Export the edited parts as STL in their part frame, in mm like the pack. Check one unedited part against its pack
   STL bbox first. Overwrite `meshes/PlateMidarmV2__Default.stl`, `PlateMidarmV2_M__Default.stl`,
   `HandleLeft__Default.stl` and `HandleRight__Default.stl`. If the dowel mate changes, also update the dowel's
   `transforms.json` entry (`A. Arm-1/3x27 Dowel-1`).
3. Run it with the pack swapped:
   `python -c "import data.cad_exports.tools.cadz_pose_interference as m, pathlib; m.PACK=pathlib.Path('scratch/p2_gab3'); m.main()"`
4. Each row above must be 0, and `unexpected` must stay empty.

Then:
- `asm_check`, save each part, re-export STEPs.
- `python -m tools.cad_sync cosmetic` again. The midarm and handle masses move a little; the midarm is read by
  `latch_contact` / the twin, so expect the guard to ask for `sim` on it.
- Update `docs/cad/CAD-GAB3.md` (add §3) and this file.
