# CAD-GAB3 handoff (2026-12-11, sessions 1–2)

**Left for Gabriel / the coordinator:**
- **Guard accepts (`data/cad_sync/reference.json`).** The export ran, but the guard refused, so the twin's meshes are
  not updated. Two of my parts are ready to accept, and the permission guard did not let me write the reference:
  - `python -m tools.cad_sync accept LoadCableP_ext LoadCableM_ext --by CAD-GAB3` (no sim reads them);
  - `python -m tools.cad_sync accept TriggerReleaseBlock --by TRIG-NOBLOCK`.
- **CAD-SYNC backlog from earlier tasks.** About 20 more refusals come from earlier tasks' unsynced changes (CAD-E,
  CAD-STOW, CAD-GAB2, STR-MODEL-CAD, the Tensioner touch-up). They need their own catch-up task before any export can
  update the twin. Export section below.
- **Item 3: midarm reliefs drawn (session 2), handles not yet.** Sear-boss, nut-closing and stow reliefs are in
  `PlateMidarmV2` / `_M`, all three clashes 0 (`docs/cad/CAD-GAB3.md` §3). The handle crank relief and the 3x27 dowel
  re-centring go to session 3 (Next steps). Items 1, 2 and 4 are done and saved.
- **Gabriel, to look at:** the nut relief takes the whole bottom of the rear lobe up to the eye's tangent (lobe edge
  ~1.4 mm higher than before, not a 0.7 mm notch; D6). If the lobe has a job I could not find in the record, say so.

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

- **D6. Nut and sear reliefs as one Sketch6 edit: the R4 post moved to 0.75 mm from the rear pin centre (on its R8
  circle), so the eye→post tangent rises and the lobe bottom sits at the eye's own tangent.**
  - Alternatives:
    - a ~0.7 mm notch at the nut corner plus a smaller post radius for the sear (R3.85 gives 0.45 to the sear):
      the nut corner is 0.46 mm from the R4.75 eye circle at x −53, so a notch clearing it by 0.3 leaves a concave
      corner (flat-mill R ≥ 1.1 needed) and cuts the loaded eye ring below 2.0 mm;
    - a line not tangent to the eye (offset 4.1 from the pin): nut gap 0.36 but eye-ring wall 1.55 < 2.0.
  - Why: one convex outline, no new internal corner, eye ring 2.20 untouched, nut gap 0.314 over the whole closing
    sweep and sear gap 2.42 (`simulated`). Cost: about 54 mm³ of 7075 (0.15 g).
- **D7. Stow relief exactly as CAD-03 designed it (4.0° to the pin line, D6 length replaced by an angle, R81.72003 held
  by its own dimension), in Sketch1.** Alternative: 4.72° (flush with the inclined Boss-Extrude1 face, CAD-03's
  "sliver" option). DESIGN_LOCK §6 records Gabriel's 4.0°; the 0.72° step it leaves is a stepped profile like the
  one the plate already had under the old chamfer (narrower layer on the z < 2 side, milled from that side), not a
  free sliver. Gap at stow 0.817 nominal, ≥ 0.75 at STOW-01's worst case.
- **D8. Fillet7 deleted.** Its two edges no longer exist after the tilt; it was the plate's only flat-mill FAIL besides
  Fillet10. Re-creating a 3D R1.5 round there has no face pair to sit on.
- **D9. CAD-Z's pose tool: crash fix and a closing sweep** (`data/cad_exports/tools/cadz_pose_interference.py`). With the
  nut clash at 0 the depth code took `argmin` of an empty array, and the blocking-angle bisection reported 0.0° (it has
  nothing to find). Now the depth is 0, and a 0…4.58° sweep (0.1° steps, both plates) decides: the blocking angle is
  `None` when no step touches. The pack itself (2026-12-07_p2) is not rewritten: the tool was run on a scratch copy.
- **D10. Split again.** The midarm took the session (Sketch1 needed a reload after a drag in the wrong sketch axes; no
  file was saved in that state). The handles are independent parts: session 3 draws them, then exports once.

## Next steps (session 3: handles + dowel, the rear-zone check, then the export)

Start: SolidWorks open, `dialogs()` empty. After each part save a `swBalloonTip` appears; hide it
(`win32gui.ShowWindow(h, 0)`), and close a "What's Wrong" window with `PostMessage(h, 0x10, 0, 0)` (STL export of a part
with a feature error opens one). STL export: `swApp.SetUserPreferenceToggle(C.swSTLDontTranslateToPositive, True)`
first, else the mesh is shifted to positive space. Sketch1 of PlateMidarmV2 has sketch axes (x_sk, y_sk) = (part y,
−part x): `ISketchPoint.SetCoords` takes sketch coordinates.

1. **Rear-zone check (PlateMidarmV2, 15 min).** STL of the round-2 backup (`scratch/gab3/bak/bak.stl` was made from it)
   vs the saved part: at x −46 … −43, z 0 … 3, the +y-side edge is at y 9.19 before, 8.58 after. Find the feature
   (`Sketch15` offsets of model edges / `Fillet10` R0.6 / `Cut-Extrude8`): open the part alone, select the face at
   (−44.6, 8.58, 1.5) mm in the PART window (my probe hit PX2 because the part window was not active). If it is a
   re-attached offset edge, repair it in Sketch15; MidPlateV2 gap there is 0.267 mm today (no clash).
   What I found at the end of session 2: the old edge there is `Sketch15` `Line8` (= Sketch1 `Line29` extended, slope
   −0.1119, y 9.19 at x −44.6), i.e. Cut-Extrude8 used to remove z 0…3 up to Line8. The new edge is parallel to it,
   0.61 lower (8.86 / 8.58 / 8.41 at x −46 / −44.6 / −43), so Cut-Extrude8 now stops 0.61 short of Line8 there.
   `SelectByID2(.., "FACE", x, y, z)` picks the first face along the view ray, not the face at the point: use
   `body.GetFaces` filtered by `GetBox` around the point instead (a few faces only; never loop over every face,
   CAD-03 crashed SolidWorks that way).
2. **Handles (relief 4a).** Clash bodies in part frames: `docs/cad/CAD-GAB3.md` §3.4. Handle part x = frame B y (thickness),
   part (y, z) = frame B (−x, z). Put the crank relief as a local cut in HandleLeft and in HandleRight (not HandleStock,
   whose Sketch2 `D2` 45° flips below 42°). Envelope the PlateArm crank end in each handle's frame over rear_x from
   full_draw (−180.79) to rear_stop (−183.52) plus ~0.5 mm; R ≥ 1.1 internal corners; walls ≥ 2.0 on loaded sections.
   Tools: `scratch/gab3/diag.py` (dumps clash bodies and the other part in the edited part's frame; add the handles to its
   `O_` dump filter), `scratch/gab3/gap.py` (min gaps), `scratch/gab3/edge2.py` (edge profile by slabs). These are
   git-ignored: copy them from this worktree's `scratch/` if the next session runs in the same worktree, else they are
   short to rewrite from the descriptions here.
3. **3x27 Dowel-1 (relief 4b):** it spans frame B y −14.5 … +16.5 (PlateArm-1 to y 16.9, PlateArm_M to −16.9); its +y end
   enters HandleLeft (y ≥ 10.5, pocket wall at y 15.2) by 9.11 mm³. Re-centre it on the plate stack with its mate in
   `A. Arm` (stack centre y 0: ends at ±13.5), then update `A. Arm-1/3x27 Dowel-1` in the scratch `transforms.json`.
4. **Verify:** `scratch/p2_gab3/` already holds the new midarm meshes and the moved M3x8-2. Swap in the handle STLs, then
   `python -c "import sys; sys.path.insert(0,'.'); import data.cad_exports.tools.cadz_pose_interference as m, pathlib; m.PACK=pathlib.Path('scratch/p2_gab3'); m.main()"`.
   Every REAL_CAD row must be 0 and `unexpected` empty.
5. **Then:** `asm_check` (Load, Preload), save, re-export STEPs of the edited parts, `python -m tools.cad_sync cosmetic`
   (~8 min; the midarm and handle masses move: expect the guard to ask for `sim` on PlateMidarmV2), snapshot, change log
   §3.4, this file.
