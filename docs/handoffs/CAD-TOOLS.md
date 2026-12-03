# CAD-TOOLS handoff: SolidWorks workflow review and CAD toolbox (2026-12-03)

- **Toolbox:** GG-SolidWorks-MCP branch **`cad-toolbox`**, commit **`b2b4a00`**, local, not pushed. New `sw2025/cad_tools.py` and `sw2025/tests/cad_tools_selftest.py`. `sw_helpers.py` gets an import block appended (18 lines); no existing function changed.
- **How-to:** `docs/cad/toolbox/CAD_TOOLBOX.md`. **Defects (input to CAD-FIX):** `docs/cad/toolbox/defects_found.md`.
- **Review tools in this repo:** `tools/sw/cad_log_review.py` (transcript friction measurement, re-runnable) and `tools/sw/toolbox_scan.py` (read-only defect scan of scratch copies).
- **No PX2 CAD file was changed.** All SolidWorks work was on copies in `C:\PX2work\cad_scratch\`. When this session started, the live documents PX2, A. Slider, A. Riser, TriggerRight, TriggerReleaseBlock, TriggerBlockDowel and the nut drawing already had unsaved changes. I did not save or close them.

## 1. Friction list (measured from the builder transcripts)
**Source:** the 15 builder sessions of CAD-S, C, D, D2, A, A2, D3, B and D1 (Claude transcripts `~/.claude/projects/*/<session>.jsonl`, listed by `run2_state/logs/*CAD-*_builder.json`). Every tool call was paired with its result by id (`tools/sw/cad_log_review.py`).

**Totals (measured):**
- 467 min wall time and 853 SolidWorks calls.
- **66 min inside SolidWorks (14 %)**: median call 1.1–3.6 s per task.
- 710 kchar of script code written.

The remaining 86 % is the agent reading, reasoning and writing scripts. So the toolbox wins time mostly by removing script writing and re-discovery, not by speeding up SolidWorks.

"Agent min" below is the agent time between the previous result and the call in that family (the time spent writing it). Families overlap.

| # | Friction | Scripts | Tasks hit | Agent min | Fix in the toolbox |
|---|---|---|---|---|---|
| 1 | Re-writing small helpers in each session (`def getfeat`, `state[...] = fn`) | 228 | 8 / 9 | 56.6 | the helpers themselves |
| 2 | Finding faces and edges by geometry (GetFaces / GetEdges / IsSame loops) | 233 | 8 | 50.0 | `find_faces`, `find_edges`, `face_info`, `edge_info` |
| 3 | Audit boilerplate (What's Wrong 259, rebuild 229, volume / mass 185, feature walk 170). The full "rebuild + What's Wrong + volume" block was rewritten 59 times | 259 | 9 | 44.5 | `part_check`, `rebuild`, `inventory` |
| 4 | Feature-by-name and cast dead ends (FeatureByName on IModelDoc2 in 6 tasks, uncast GetTypeName2 / GetNextFeature in 5 + 4, ActivateDoc3 tuple, ISelectionManager, ReloadOrReplace × 3, missing `math` / `os` × 5) and 61 `sw_api_lookup` calls | 153 + 62 errors | 9 | 36.0 + 5 recovery | `feature`, `ftype`, `activate`, `open_doc`, `math` / `os` in the namespace, dead-end list |
| 5 | **Silent geometry losses that passed the audits:** cam groove fillets suppressed (CAD-A); limb tip clamp has no single flat-end-mill set-up (pre-Run-2; CAD-B's end cap adds no flagged face); PlateSliderV3 Fillet1 3 → 1 edges not logged (CAD-C) | — | 3 | a whole CAD-FIX task | `inventory_diff`, `flat_mill_check`, `fillet_record` / `fillet_reapply` |
| 6 | Modal dialogs: the Modify-dimension box handled by hand in 26 scripts (6 tasks, 6.8 min); "What's Wrong" windows stacking. Two came from this session's broken-rebuild tests and Gabriel closed them by hand; the self-test reproduced them on `ModifyDefinition` / `ReleaseSelectionAccess` rebuilds | 26 | 6 + this task | 6.8 + Gabriel's clicks | `quiet()` in every helper, `dialogs()`, `rebuild()` |
| 7 | Process slips caught by audits: `~$` lock files in backup zips (2 audits), a backup zip overwritten twice (CAD-A2), STEP exported before the last save (CAD-D1), PX2 left with rebuild errors (CAD-A2, REWORK) | — | 4 | 1 rework round | `backup_zip` (skips locks, never overwrites), `save_verified`, `export_step` note, `asm_check` |
| 8 | Slow or hung calls: only 3 calls over 60 s (open PX2 69 s, Save3 77 s, a batch 61 s); **no hung call**; COM unreachable twice (CAD-D2 ping) and once for an auditor (CAD-A2). The background-job mechanism already copes | 3 | 3 | ≈ 3.5 | `timed_log` per call, for the next review |

Errors are cheap one at a time: 62 errors, 5 min of recovery in total. Their real cost is the look-ups and re-discovery in rows 1–4.

## 2. What was built (`cad_tools.py`, 30 public names)
- **Session:** `open_doc`, `opened` (closes what it opened, warns above 5 windows), `open_windows`, `activate`, `close_doc`, `feature`, `ftype`, `body_list`, `quiet`, `dialogs`, `rebuild`, `dim_input_off`, `copy_to_scratch`, `backup_zip`, `save_verified`, `timed_log`.
- **Checks:** `part_check`, `asm_check`, `snapshot_all`, `nothing_moved`.
- **Inventory:** `inventory`, `inventory_diff`.
- **Manufacturability:** `flat_mill_check` (single axis or `"all"`).
- **Fillets and chamfers that survive an edit:** `fillet_record`, `fillet_reapply`.
- **Geometry:** `edge_info`, `face_info`, `find_edges`, `find_faces`.
- **Output:** `export_step`.

Every helper runs inside `quiet()` and logs its duration to `%LOCALAPPDATA%\GG-SolidWorks-MCP\toolbox_calls.jsonl`.

Not built (lower in the data, or needs a template): an interference-check wrapper (23 scripts in 5 tasks), mates editing, a PDF drawing from a template, and standard-view screenshots (6 scripts).

## 3. Test results (measured, SolidWorks 2025 SP5, copies in `cad_scratch`)
**Self-test `tests/cad_tools_selftest.py`: 26 / 26 PASS** (run `C:\PX2work\cad_scratch\selftest\run_20261203_215437`, result JSON inside it). It covers:
- Dialog guard and preferences: `quiet()` / `dim_input_off()` restore the toggles. No dialog stays open after any step; this is checked after every step.
- PlateSliderV3 copy:
  - `opened` / `activate` / `feature` / `ftype` / `find_*`;
  - `part_check` clean (682.69 mm³, 1.918 g, 7075-T6);
  - `flat_mill_check` = tool z, 1 FAIL (83° sharp corner at (−9.61, 3.5) mm) and 2 WARN (R1.0);
  - `save_verified`;
  - `export_step` (90 kB);
  - the copy closed again.
- **Tensioner copy, fillets and chamfers surviving an edit:**
  - `fillet_record` found 12 features.
  - (a) Chamfer1 and Fillet11 cut back to 1 edge each: `inventory_diff` flags them. `fillet_reapply` restores Fillet11 2/2 and Fillet25. Chamfer1 comes back to **3 of 4 edges**: SolidWorks refuses the mirrored circle edge in this sequence. It is reported (`refused_edges`) and `inventory_diff` shows exactly that gap.
  - (b) The **wing-boss profile edit**, done by redrawing the boss sketch's long side `Line4` in Sketch6 (new entity, new face IDs), breaks Fillet11 and Fillet25. `fillet_reapply` repairs Fillet11 by role, and no fillet or chamfer is left in error. Sketch7's external reference to a model edge also breaks; that is not a fillet and the tool doesn't touch it.
  - In an earlier manual run (dimension edit D2@Sketch6 6 → 7.5, edges dropped, then the redraw), every fillet and chamfer came back and the volume returned exactly to 12066.467 mm³.
- **LeftCam copy:** `inventory` shows Fillet4 suppressed. Unsuppressing it brings back 37 concave R1.49 faces.
- **LimbClamp copies:** `flat_mill_check(d, "all")` has a FAIL on every axis (x 1, y 3, z 2), the same before Run 2 (`scr0_LimbClamp`) and now. x + z set-ups together cover every concave round.
- `backup_zip` zips and refuses to overwrite; the timing log is written.

**Not tested:** `asm_check`, `snapshot_all`, `nothing_moved`. There is no scratch assembly yet, and switching configurations on the live PX2 would rebuild it.

**Defect scan:** 41 parts, read-only, on copies, one copy open at a time. Results are in `defects_found.md`.

**Helper timings (measured, call log):**

| Helper | Time |
|---|---|
| `open_doc` | 3.7 s |
| `part_check` (plate, no sketches) | 1.2 s |
| `flat_mill_check` | 3.2 s median, 9.4 s max |
| `inventory` | 13 s |
| `fillet_record` | 54 s |
| `fillet_reapply` | 96–103 s |
| `export_step` | 0.7 s |
| `save_verified` | 0.3 s |

`fillet_record` / `fillet_reapply` are slow because they read every edge in the rolled-back state of each feature. Run them as background jobs.

## 4. Before / after timing for one typical operation: the post-edit part check
| | Before (measured, 59 hand-written checks in 8 tasks) | After (measured, `part_check(d)`) |
|---|---|---|
| Code the agent writes | median **793 characters** per check | `print(part_check(d))`, 20 characters |
| SolidWorks time | median **4.2 s** | **1.2 s** (PlateSliderV3 copy, sketches skipped) |
| Agent time before the call | median **7.1 s** (mean 9.0 s) | not measured yet (no builder has used it); the call log will give it |
| Catches suppressed features, lost fillet edges, under-defined sketches, mass with the right density | no (Fillet4 got through) | yes, with `inventory_diff` and `sketches=True` |

The "before" checks varied in content, and some were assembly-level, so the SolidWorks-time comparison is indicative only. The code-size and coverage comparisons are not.

## 5. Defects Gabriel found: diagnosis (details in `defects_found.md`)
- **Cam groove fillets:** CAD-A, 13:51 local.
  - A volume probe ran `SetSuppression2(0)` then `SetSuppression2(1)` on Cut-Revolve1. That suppressed its child `Fillet4` (R1.49, 14 edges), and action 1 doesn't bring children back.
  - The volume fell 184.5 mm³ and What's Wrong stayed empty. The part was saved 20 s later.
  - It was neither a rebuild drop nor a broken edge reference.
  - Fix (checked on a copy): unsuppress Fillet4 and remove its stale face reference. Mass with it: 17.34 g (measured) against 16.82 g logged.
- **Limb tip clamp (LimbClamp):** the single-set-up FAILs were there before Run 2.
  - Measured on copies: the same x 1 / y 3 / z 2 on the pre-Run-2 copy and on today's copy.
  - x fails on the pre-existing R3.025 axle half-bore. The U-bottom is flagged only in y and z, never in x.
  - CAD-B's `EndWall` cap adds only a plane and a **convex** R2.55 round. The checker does not see convex faces, so it doesn't explain Gabriel's end-cap defect. The likely issue, the rounded cap top between the walls, needs 3D contouring from z; this is not measured.
  - Removing the cap does not clear the FAILs (options in `defects_found.md` section 2).
- **Proposed audit checklist item:** in `defects_found.md` section 5.

## Decisions
1. **Toolbox in a new module `cad_tools.py`, loaded by an import block appended to `sw_helpers.py`.** The alternative was adding to `sw_helpers.py` itself (2 248 lines, French, sketch-focused). A separate file keeps the existing functions byte-identical, as acceptance asks. The cost: after editing `cad_tools.py` alone, touch `sw_helpers.py` so the server reloads it (the server watches only that file). That is documented in the module header.
2. **Fillet and chamfer edges are matched by role, not position.** A role is the creating features of the two adjacent faces, plus surface types and curve kind and direction. Position is the tie-break within 5 mm, and a role is "complete" when the feature took every edge of that role. Alternatives: stale IDs, which break on any sketch redraw, or position only, which breaks when a boss moves. Role survives a profile change and still adds the new edges when a reshaped boss gains some.
3. **When SolidWorks refuses a full edge set, add edges one at a time and report the refused ones.** This was chosen over failing the whole feature. The spec asks to report what can't be re-applied. The Chamfer1 case (3 of 4) shows it working; root-causing that refusal was not worth more session time.
4. **`flat_mill_check` reports, it doesn't decide.** It runs per axis or on all three; FAIL / WARN / INFO follow DESIGN_LOCK section 6 (R1.1, R0.6). On parts that are not plates it is a list, as the lock says ("list the corner, don't edit blindly").
5. **The face-normal sign is calibrated per body.** `FaceInSurfaceSense` measured the opposite of the API help on this install (checked against `IFace2.Normal` on 11 planes, 0 disagreements after calibration). Hard-coding either convention would be wrong on some install.
6. **Mass uses `CreateMassProperty2`.** `IMassProperty` reported density 1.0 on the Tensioner copy (measured: mass 1.197e-5 kg, numerically the volume in m³, so 0.012 g instead of 32.32 g for 6061).
7. **The defect scan compares with the pre-Run-2 backup (12-02 22:46),** not with each task's own backup. One diff per part covers every Run 2 edit; the task responsible is then identified from the change logs (section 3 of `defects_found.md`).
8. **No live PX2 document was rebuilt, saved or closed,** even those left with unsaved changes before this session. The scan ran on copies, one at a time, after the coordinator's memory note (12-03).
9. **LimbClamp attribution restated after audit.** `flat_mill_check(d, "all")` gives the same x 1 / y 3 / z 2 on the pre-Run-2 copy and on today's copy, and CAD-B's `EndWall` adds no concave face. So the missing single set-up is recorded as pre-existing, and no causation is claimed for the end cap. The alternative was to keep the earlier "after CAD-B" wording; the measurement disproves it. Gabriel's end-cap defect is left to CAD-FIX, with the convex-top blind spot named.
