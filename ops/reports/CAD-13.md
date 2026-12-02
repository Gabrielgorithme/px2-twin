# CAD-13 Limb root M3 screw: head seats on metal, TPU squeezed, tip clear of the limb
Branch `task/CAD-13`, 2026-12-01, PC MSI. One CAD edit, applied to all four limb roots. Geometry read from the CAD after the edit; distances derived; masses `assumed`; nothing measured.

**PC.** SolidWorks answered at the first ping. PX2 opened in 37 s. No hang, no restart.

## Result
Gabriel's intent (2026-12-01): the screw head seats on metal and squeezes the TPU in place. In today's layout no screw length can do that: the head sits in a counterbore inside the TPU, so it always bears on 3.5 mm of TPU, and a longer screw only runs out of the far side of the 3.0 mm holder. The screw was therefore reversed:

| | Before | After |
|---|---|---|
| Screw | M3x6, head on the limb side in a Ø6 × 4 cushion counterbore | **M3x8** from FrontLimbHolder's **outer face** |
| Head seat | TPU (n 6.0, 3.5 mm TPU under it) | **6061-T6** holder outer face (n 12.5), annulus 16.2 mm² |
| Holder hole | Ø2.5 tap drill, 2.5 mm of thread | **Ø3.1 clearance** |
| Cushion hole | Ø3.1 + Ø6 × 4 counterbore | **Ø2.5 pilot**, through; thread **5.0 mm in TPU** |
| Nearest screw point → tension face, straight limb | head 0.50 | **tip 2.00** |
| … straight limb seated on the crown | head **0.15** | **tip 1.65** |
| … drawn limb (SolidWorks ClosestDistance) | head 0.66 | tip **2.205** Load, **2.052** Preload |
| Back-out moves | toward the limb (0.3 turn to contact on the crown) | away from the limb |
| Cushion flat under the limb | 9.39 mm² | **29.66 mm²** |
| Mass | | +0.847 g bow (`assumed`) |

Length: tip n = 12.5 − L. M3x8 is the longest stock length that clears a limb on the crown (M3x10 would be −0.35, touching). Table in the change log.

Files:
- `docs/cad/CAD_CHANGES_2026-12-01_CAD-13.md`: before / after, length table, alternatives, checks. Kept separate from `CAD_CHANGES_2026-12-01.md`, which CAD-03's branch rewrites.
- `data/cad_snapshots/2026-12-01_CAD-13_limb_root_screw.json`
- `data/cad_exports/2026-12-01_CAD-13/`: meshes, masses and poses of the 3 changed parts and 4 screws.
- `data/cad_exports/tools/build_cad13.py` (**37/37 checks**, rebuild byte-identical) and `sw_reads_cad13.py`.

Noticed and fixed within the task: the counterbore had taken 68 % of the cushion's flat under the limb (9.39 of 29.66 mm² left). Removing it restores the flat.

## Acceptance
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, from the clone root.

| # | Line | Result | Number | Command / where |
|---|---|---|---|---|
| 1 | Head seats on metal and squeezes the TPU; find the length and seat; tip clear of the tension face with the limb on the crown; correct it | **PASS** | head underside on the holder outer face (n 12.5, checks `*_head_underside_on_holder_outer_face`); clearance hole, so the thread pulls the TPU onto the pocket floor (squeeze mechanism `assumed`, no torque in the CAD); M3x8; tip **1.65 mm** from the limb seated on the crown, 2.00 straight, 2.205 / 2.052 drawn | `PY data/cad_exports/tools/build_cad13.py` → `37/37 checks pass`; snapshot keys `after`, `length_choice`, `per_limb` |
| 2 | Backup before the first edit; no renamed file or title; no rebuild error, missing or over-defined mate; saved after each step | **PASS** | `_backups/PX2_backup_2026-12-01_CAD-13_SW.zip` 157 files, `testzip` None, made before the first edit. A. Riser What's Wrong empty in Load and Preload. PX2 has 0 mate errors; its What's Wrong shows only the pre-existing `MirrorA. Cam-3` warning (the 6 broken mirrored-hardware mates of CAD-00, files untouched). No file renamed; instances `M3x6-n` became `M3x8-n` because SolidWorks names instances after the part file. Saved after the holder, the cushion, A. Riser and PX2. On reopen, 0 components had moved | `raw/session_cad13.json`; checks `whats_wrong_only_the_known_MirrorA_Cam_warning`, `only_the_screws_moved`, `backup_zip_testzip_clean` |
| 3 | Change log: before and after, clearances in mm | **PASS** | table above, in the change log and in snapshot `before` / `after` | `docs/cad/CAD_CHANGES_2026-12-01_CAD-13.md` |

Tests (full suite `PY -m pytest -q -p no:cacheprovider` on commit 1364b30, MSI, exit 1, **10 failed**):
- **5 were caused by this task and are fixed.** `shot_energy/test_sim.py` ×3 and `tests/test_calibration.py` ×2 failed because `px2_twin/sims/shot_energy/masses.py` picks the newest `data/cad_exports/<id>` holding a `mass_properties.json` as the full CAD pack. My delta folder had that file name, so it was picked (`FileNotFoundError ... 2026-12-01_CAD-13\groups.json`; speed 147.86 against 147.36 ± 0.3). The file is renamed `mass_properties_delta.json`. Rerun of `px2_twin/sims/shot_energy/` and `tests/test_calibration.py`: **84 passed**, exit 0.
- **5 remained, the drift stale gate, by design (now fixed; see "Rework 2026-12-01 22:20" below).** `tests/test_drift.py::test_cli_exit_codes`, `::test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, `::test_missing_positions_file_is_a_failure_not_a_skip`, `::test_unparsable_snapshot_is_exit_2` and `::test_quoted_matches_are_tagged_in_the_cli` all exit 3, because the new snapshot and export are not yet classified in drift.py. That is CORE's path. The supervisor folded request CORE-1796145375 into **CORE-28** (priority 1, "lands with CAD-13's entry"). No test, threshold or drift file was touched. These 5 are a **FAIL until CORE-28 merges**.
- Every other test in the first run passed.

**Rework 2026-12-01 22:20 (SUP merge bounce, acceptance line 4).** Audit CAD-13.1 passed with no finding. The merge bounced on the same 5 drift stale-gate tests. CORE-28 is now on main and lists both CAD-13 files in `data/cad_snapshots/classification.json` (`2026-12-01_CAD-13_limb_root_screw.json` and `2026-12-01_CAD-13`, both "not read yet ..."; asserted in `tests/test_drift_classification.py`). `origin/main` is merged into `task/CAD-13` (merge f07f5ba, no conflict). No CAD work was redone. No test, drift entry or threshold was edited by CAD.

| # | Line | Result | Number | Command |
|---|---|---|---|---|
| 4 | Merge origin/main after CORE-28, run tests/test_drift.py and the full suite, resubmit | **PASS** | `tests/test_drift.py`: 127 passed, 0 failed. Full suite on the merged branch: exit 0, 544 passed, 0 failed, 0 skipped (on f07f5ba + report; log `C:\PX2work\run\CAD.scratch\pytest_full_CAD13.txt`, about 40 min on MSI). Drift CLI: exit 1 (unexplained drift), not exit 3 (stale). Its 133 rows are identical to the same run on the main clone (05903b9), so CAD-13 adds no drift row. All the drift is old twin-vs-CAD drift (lever, latch, string), owned by other lanes | `PY -m pytest -q -p no:cacheprovider tests/test_drift.py`; `PY -m pytest -q -p no:cacheprovider`; `PY -m tools.drift` (here and in `C:\PX2work\main`) |

**Second merge (26 commits, during the suite run).** It brought CORE-29's `tests/test_line_endings.py`, which failed on `docs/cad/CAD_CHANGES_2026-12-01_CAD-13.md`: the file had CRLF line endings. I converted it to LF (8435 → 8357 bytes, 78 lines; the text is unchanged). The test was not touched. The other merged files are an ops state file, an ops request file and the CAD brief, with no code or data. After the merge: `PY -m pytest -q -p no:cacheprovider tests/test_line_endings.py tests/test_drift.py tests/test_drift_classification.py` all pass. I did not rerun the full suite a second time: the CPU rule allows one run per submit, and the merge step runs it again.

## Assumptions
- Limb reference positions are CAD-09's: tension face n 2.50 (straight) and n 2.85 (straight limb seated on the crown apex n −2.15). CAD geometry, derived.
- The squeeze mechanism is `assumed`: a screw turning freely in a Ø3.1 hole and threading into TPU pulls the TPU toward the holder. Torque, clamp force and the hold of a thread formed in TPU 95A are not computed.
- M3 pitch 0.5 is `assumed` (ISO coarse; the thread is not modelled).
- Thread in the Ø2.5 pilot is modelled as a Ø3 overlap, following the CAD's convention for the old Ø2.5 tap hole.
- Screw Preload poses are derived: the Load pose carried by the holder's rigid Load→Preload motion from the CAD-01 pack. In SolidWorks, the Preload screw-in-cushion positions read identical to Load (underside z −3.0, tip z 5.0).
- Masses are `assumed` (CAD volume × density).

## Alternatives considered

| Option | Head on metal | Screw squeezes TPU | Nearest screw point → limb on crown | Verdict |
|---|---|---|---|---|
| **A. Reversed M3x8 into a TPU pilot** | yes | yes | tip 1.65 | **built** |
| B. Limb-side head on a metal compression sleeve (Ø4 × 3.2), M3x6 | yes | yes, 0.3 mm | head 0.45 | new part; head stays beside the limb and still backs out toward it |
| C. Counterbore through to the holder, head on the pocket floor (M3x3) | yes | no | head 3.65 | M3x3 not stocked; the screw no longer holds the cushion |

Within A: M3x4 / M3x6 / M3x8 fit (1.0 / 3.0 / 5.0 mm of thread in TPU); M3x10 touches the limb on the crown (−0.35). M3x8 was chosen for the most thread in a soft material. B and C were compared on geometry only, not built. Decision logged.

## What I did not do or check
- **Under load:** whether the TPU thread holds the torque, and how much the cushion creeps. The squeeze is not quantified.
- **Mechanism poses:** interference was run in the saved Load pose (stow) and in Preload. Catch, mid-stroke, full draw and rear stop were not run as separate poses. The argument for skipping them: every part of A. Arm, A. Slider and A. Handles lies within |y| ≤ 45.0, the screws lie at |y| 79.8…91.6, and those mechanisms move in x and z only.
- **Full CAD export pack:** not regenerated (CAD-07). The delta export covers the three changed parts and the four screws.
- **Drift detector:** CORE-28 (now on main) classifies the new snapshot and export as "not read yet". No drift reader reads the limb-root screw values, so drift does not check them. The stale gate is green.
- The machined holders: the Ø2.5 hole must be opened to Ø3.1, removing the thread. The cushions must be reprinted. Gabriel's to do, not modelled.
- The mass total does not include the CAD-03 / CAD-09 deltas.

## For the next lane
- **STR** (STR-1796145456): the screw is no longer on the limb side. The cushion flat is 29.66 mm² with an open Ø2.5 hole at (s 11.93, w ±1.1). The squeeze is unchanged at 0.85. CAD-09's `screw_M3x6.can_it_reach_the_limb` is superseded by `2026-12-01_CAD-13_limb_root_screw.json`.
- **BAL** (BAL-1796145463): +0.847 g; `data/cad_exports/2026-12-01_CAD-13/mass_properties_delta.json`.
- **CORE**: done in CORE-28 (both names classified as "not read yet"). The names will not change.
- **VIS / exports:** use `meshes/M3x8__Default.stl` and `transforms.json` of the delta folder for `A. Riser-1/M3x8-1..4`, replacing the four `M3x6` riser instances. The holder and cushion meshes there replace the CAD-01 ones. `A. Slider-1/M3x6-1` (trigger group) is a different screw and is unchanged.
- **CAD** (open request CAD-1796146663 from STR, LeftCam Ø6.97 holes): not part of this task; not answered here.
