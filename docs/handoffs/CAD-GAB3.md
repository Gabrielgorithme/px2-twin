# CAD-GAB3 handoff (2026-12-11, sessions 1–3)

**Left for Gabriel / the coordinator:**
- **Guard accepts (`data/cad_sync/reference.json`).** The export ran, but the guard refused, so the twin's meshes are
  not updated. Two of my parts are ready to accept, and the permission guard did not let me write the reference:
  - `python -m tools.cad_sync accept LoadCableP_ext LoadCableM_ext --by CAD-GAB3` (no sim reads them);
  - `python -m tools.cad_sync accept TriggerReleaseBlock --by TRIG-NOBLOCK`.
- **CAD-SYNC backlog from earlier tasks.** About 20 more refusals come from earlier tasks' unsynced changes (CAD-E,
  CAD-STOW, CAD-GAB2, STR-MODEL-CAD, the Tensioner touch-up). They need their own catch-up task before any export can
  update the twin. Export section below.
- **Session 3: SolidWorks crashed before anything was saved** ("SOLIDWORKS 2025 has encountered a problem and needs to
  close", PID 19096, about 12:12, during an STL export). The handle crank relief and the dowel were built, checked
  (pose interference 0 everywhere) and then lost; the files on disk are unchanged. Session 4 redoes them from the exact
  scripts and numbers below (about 15 min), then exports. If SolidWorks is still frozen on the crash dialog, someone
  must close it and restart SolidWorks.
- **Item 3: midarm reliefs drawn and saved (session 2); handle relief and dowel designed and verified (session 3), to be
  re-applied and saved.** `docs/cad/CAD-GAB3.md` §3.3–3.4.
- **The 3x27 crank dowel becomes a plain ISO 8734 Ø3×27 pin in the CAD** (DESIGN_LOCK §4), flush with both lever plates.
  The CAD model was a headed pin with a modelled E-clip and a 2.5 mm tail, which is what hit the handle (D13).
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

- **D11. Rear-zone edge of PlateMidarmV2: restore it** (session 4, small). The 0.6 mm step is an unintended side effect
  of the session-2 Sketch1 edit: Sketch15's zero-offset line re-attached to Fillet10's tangent edge instead of the plate
  outline (change log §3.3). Alternative: keep it (0.267 mm gap at stow, no clash). Why restore: it was never designed,
  it costs 0.6 mm of clearance to a moving part, and the round-2 state is the audited one.
- **D12. Handle crank relief = a 1.8 mm band along the PlateArm outline at 140.0°, +0.3 mm clearance, in two depth zones,
  as local cuts in HandleLeft/HandleRight.**
  - Alternatives:
    - turn HandleStock Sketch2 `D2` 45° → 47.5°: one edit for both handles, but the skill record says the sketch flips
      below 42° and must not be driven without Gabriel, and it would move the whole pocket wall;
    - one full-depth straight cut: removes 70–120 mm² per layer at y ≥ 14 where the plate is absent (the handle steps in
      there);
    - a closed wedge through the plate's footprint: same over-cut at y ≥ 14.
  - Why: the band follows the real swept envelope (lines + arcs, no facets), leaves 0 overlap with ≥ 0.3 mm clearance
    at 140° (rear stop 139.7°: 0.3 mm), and removes 273 / 268 mm³ per handle. The walls it leaves are ≥ 2.98 mm.
  - 140.0° is Gabriel's cap. Past it the plate meets the handle again at 140.1° (r 60–63 mm): that is outside the cap.
- **D13. 3x27 Dowel: trim the part to a plain Ø3×27 (ISO 8734) instead of moving it.** The head and the modelled
  clip lock it axially between the plates, so "re-centring" it as modelled is impossible (a centred 31 mm body would hit
  both handles by 0.3). DESIGN_LOCK §4 says every Ø3 lever dowel is a plain hardened ISO 8734 pin, so the CAD now
  matches the bought part. The file is used only by `A. Arm-1/3x27 Dowel-1`. Two trim cuts keep the original features
  (no sketch surgery). Shank Ø3 and axis unchanged, so no sim input moves. Gaps to the handles: 1.7 / 1.8 mm. Axial
  retention of a flush dowel is the handles' walls (1.7 mm each side), as for the other plain dowels.
- **D14. Split again (crash).** I did not restart SolidWorks or kill its process: the process is not mine, and the
  crash dialog was still generating its report. The verified design is in the repo (`docs/cad/CAD-GAB3/relief/`), so
  the redo is mechanical.

## Next steps (session 4: re-apply the handle relief and dowel, restore the rear zone, then export)

Start: `sw_ping`; if SolidWorks is still on the crash dialog ("generating crash report"), it has to be closed and
SolidWorks restarted (not by killing it from a script). Backup `_backups/PX2_backup_2026-12-11_CAD-GAB3_run2_round3.zip`
still matches the disk (nothing was saved in session 3); make the round-4 backup as usual.

1. **Open PX2 first** (`OpenDoc6(".../Assemblies/PX2.SLDASM", 2, 1, "", 0, 0)`), so that HandleStock is loaded. A
   HandleLeft opened alone shows Cut-Extrude1/2 errors (71) on a forced rebuild, because its references are out of
   context; in context it rebuilds clean. Then `OpenDoc6` each handle and **`swApp.ActivateDoc3("HandleLeft.SLDPRT",
   False, 0, 0)` and assert `active_doc().GetTitle()`**: OpenDoc6 of an already loaded part leaves PX2 active (session 3
   drew sketches in PX2 that way once and deleted them; PX2 was not saved).
2. **Handles.** Points: `docs/cad/CAD-GAB3/relief/part_pts.json` (`L`, `R`: `pts` in part mm, `xA`, `xB`). For each
   handle, on `Front Plane` (its transform rows [0,1,0],[0,0,1],[1,0,0]: sketch x = part y, sketch y = part z; NOT
   "Right Plane", which is normal to part y here):
   - sketch A = lines PA_o→T1, arc cc T1→T2 (CCW), T2→E, E→Ei, Ei→T2i, arc cc T1i→T2i (CCW), T1i→PA_i, PA_i→PA_o;
     sketch B = Pb→PA_o→PA_i→Pbi→Pb. `AddToDB=True`, then merge coincident endpoints (`sgMERGEPOINTS`), then
     `sketch_define(doc, sketches=[...])`. Names `CrankRelief140_A_Sketch` / `_B_Sketch`.
   - cuts: `fm.FeatureCut4(True, False, True, 0, 0, (x1-x0)/1000, 0, False×4, 0, 0, False×9, 3, x0/1000, False, False)`
     with (x0, x1) = `xA` for A and `xB` for B. Expected removal: HandleLeft 230.894 + 42.228 mm³, HandleRight
     227.265 + 40.573 mm³.
   - **Before any `SaveAs3` (STL or STEP), `doc.ClearSelection2(True)`**: with a feature selected, SolidWorks exports only
     the selection (27-triangle file in session 3).
3. **Dowel.** Open `Fasteners/3mm/3x27 Dowel.SLDPRT`, activate it, sketch on Front Plane: corner rectangles (−0.005,
   0.002)–(0.005, −0.001) and (−0.005, −0.028)–(0.005, −0.033) m, `sketch_define`, `FeatureCut4(False, False, False, 1,
   1, ...)` (through all, both sides). Expect box (±1.5, ±1.5, −28…−1) mm, 190.852 mm³. Then in A. Arm repair
   `Coincident18`: entity 1 → the dowel face whose `GetBox()[2]` is −1.0 mm (from `comp.GetBodies3(0)`),
   `MateAlignment = 0`, `ModifyDefinition`, `EditRebuild3`; expect error 0 and an unchanged dowel transform
   (T = (86.4, −14.5, 0) mm in A. Arm).
4. **Rear zone (D11).** In PlateMidarmV2 `Sketch15`, `Line122` (offset of Fillet10's tangent edge `Line121`) must go back
   to the outline (y 9.236 at x −44.99, = Sketch1 `Line29` extended). Simplest: delete Line122's offset-edge relation,
   make it collinear with Sketch1 `Line29` (or convert that outline edge), keep its end points on Arc302 / Arc19, rebuild,
   check the volume against the round-2 backup's rear zone and the MidPlateV2 gap (expect 0.865 mm again). Rebuild
   `PlateMidarmV2_M`.
5. **Verify** with fresh STLs of all edited parts in `scratch/p2_gab3/meshes/` (this worktree already holds the
   session-3 handle meshes and a generated Ø3×27 dowel mesh there; replace them with the SolidWorks exports), then the
   pose command:
   `python -c "import sys; sys.path.insert(0,'.'); import data.cad_exports.tools.cadz_pose_interference as m, pathlib; m.PACK=pathlib.Path('scratch/p2_gab3'); m.main()"`.
   Session 3 result to match: REAL_CAD 0 and `unexpected` 0 in all six poses.
6. **Then:** `part_check` + `flat_mill_check` on HandleLeft, HandleRight and PlateMidarmV2; `asm_check` Load and Preload;
   save (handles, dowel, A. Arm, midarm pair; not PX2 unless it needs it); re-export the STEPs of the edited parts;
   `python -m tools.cad_sync cosmetic` (~8 min). Expected guard lines: HandleLeft/Right mass −0.4 %, `3x27 Dowel` volume
   −19.7 % (no sim reads its length: drift `crank_pin_d` reads the shank, TWIN-12 reads the plate span). Then the snapshot,
   change log §3.4 "saved", this file.
