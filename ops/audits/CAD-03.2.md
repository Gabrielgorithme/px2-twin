# Audit CAD-03 #2 — PASS
Branch `task/CAD-03`, commit 0a17a8ce4e43 (base bfaeaf131e7c), audited 2026-12-01 by AUD-M on MSI.
Scratch: `C:\PX2work\run\AUD-M.scratch\cad03r2\` (`thick.py`, `mp_all.py`, `onset.py`, `pose_2p0.json`, `full_suite.txt`). Each script takes the repository root as its argument. Numbers are derived from the CAD-01 meshes (2026-11-30_v1) with the CAD-03 edits applied, nominal; nothing was measured.

## What it has to do (A.1, my words)
These are unchanged from audit #1, since the acceptance lines are the same:
- P2: MidPlateV2 inner face at |y| 5.5 behind x −189.5 (inward thickening, outer face stays at 7.5).
- IF-3: TriggerSpringSupport at least 0.5 mm clear of the trigger.
- #9: midarm centred, with running clearance to the 4.3x0 rear-pin slider.
- #10: HandleStock out of the physical model.
- Minor faults: listed, not fixed (Gabriel).
- Stow clash: handed to CAD-15 with the part restored (SUP 14:15 a).
- Midarm smallest section reported, relief sized on 2.27 + 0.2 (SUP 14:55).
- Drift classified, tests green before submitting.

## Assumptions: mine vs the builder's
| Item | Primary source | Builder | Agree? |
|---|---|---|---|
| #9 neighbour | fix list; 4.3x0 rear-pin slider | 4.3x0 slider, 0.7/0.7; closer bushings withdrawn | yes (was finding 3) |
| Relief sizing | SUP 14:55: 2.27 + 0.2 | 2.47 mm → about 3.4°; the 4.0° design keeps 0.52 | yes (was finding 2) |
| Midarm eyes | Sketch1 / mesh | rear eye Ø8, 2.5 thick; crank eye Ø7, 6.45 thick | yes. **My audit #1 note was wrong**: it put the 1.95 ligament in 2.5 mm. The mesh gives a crank eye of y 0.5…6.95 and a rear eye of 0.5…3.0 (`thick.py`). |
| Kinematics for pose checks | asbuilt.json `linkage` | the same, read from the file by the tool | yes |

## Findings
None.

Status of the audit #1 findings:
| # (audit 1) | Status | Evidence |
|---|---|---|
| 1 Failing test, CORE-30 not done | **Fixed.** CORE-30 is `done`, origin/main is merged, and the full suite passes. | `python -m pytest -q -p no:cacheprovider -rf` at 0a17a8c: 510 passed, 0 failed, exit 0 (`full_suite.txt`, result marks counted) |
| 2 Smallest section; 2.49 withdrawn | **Fixed** in CL C3-5, the snapshot (`relief_for_2p27_plus_0p2`, `midarm_smallest_section`) and report acceptance line 11. Interpolation checked: apex −0.27 between 2°(+0.04) and 1°(−0.50) gives 1.43° at stow, so 4.83 − 1.43 = 3.40° to the pin line. 4.0° → 2.79 − 2.27 = 0.52. Section: 35.09 mm² at 4.05 mm from the rear pin, 14.03 × 2.5. | tool rerun (`pose_2p0.json`, `midarm_smallest_section`); `git grep -n "2\.49" HEAD -- docs/cad/CAD_CHANGES_2026-12-01.md data/cad_snapshots/2026-12-01_CAD-03_edits.json` (both hits only say "withdrawn") |
| 3 #9 wrong neighbour | **Fixed.** The zero-clearance statement is withdrawn in CL, snapshot and report. TRIG-1796147824 and CORE-1796147828 are filed. Rerun: closer bushings 0.0 mm² x-z overlap, distance 6.017 (stow) and 4.803…4.83 (−25 … −183.52); 4.3x0 slider 18.0 mm² overlap, y gap 0.7. | `python data/cad_exports/tools/cad03_pose_interference.py --out pose_2p0.json` (`eye_neighbours_after`) |
| 4 Pose interference | **Fixed.** A committed tool does exact mesh booleans. Rerun output equals the snapshot at catch, mid-stroke, full draw and rear stop, and in the sweep maxima (bit-equal JSON). It matches my audit #1 slicing within 1 % (271.7 vs 273.7, 262.4 vs 260.4). The "API cannot drive" claim is corrected, and the reason for not using SolidWorks is given (four hangs or crashes on midarm and assembly reads). The IF-2 layer change is recorded for TRIG. | the same command; comparison in this audit's session |

## Checked and fine
- **Tool is reproducible.** 60 s run. Stow 25.908 + 17.199 mm³ (SolidWorks 26.391 + 17.443).
- **IF-2 onset** (CL rework section). My probe at 0.25 mm spacing: −181.5 none; −181.75 1.67 + 1.63; −182.0 12.0 + 12.0; −182.5 76.2 + 76.0; −183.0 167.4 + 165.6; rear stop 271.7 + 262.4 + 7.67. This matches "starts between −181.5 and −182.5", which is 0.7…1.0 mm past full draw. Command: `python onset.py <repo>`.
- **P2 against every moving part, not only the midarm.** The tool checks only the midarm, but the lever pivots at x −229.9, behind the edited band. I swept every moved part against both edited MidPlateV2 plates at a 1 mm step, before and after: lever, carriage, rear and front sliders, closer bushings, midarm (`python mp_all.py <repo>`).
  - Edited rear band: y 5.5…7.5 and −7.5…−5.5.
  - No lever entry, before or after.
  - Every pair is unchanged before vs after, except the midarm stow clash (41.2 + 8.5 → 25.9 + 17.2, which goes to CAD-15).
  - The P2 edit adds no interference anywhere in the stroke.
- **CAD files on disk.** CAD-03's saved files have not changed since 13:42: MidPlateV2 ×2 at 13:27, A. Slider 13:31, A. Handles 13:36, A. Arm 13:41. Later saves (FrontLimbHolder, LimbCushion, A. Riser and PX2.SLDASM, 18:05–18:10) fall inside CAD-13's `doing` window (18:01–18:46) and are not CAD-03's. Both CAD-03 backup zips are still present.
- **Gaming.** `git diff bfaeaf131e7c HEAD --stat`: data, docs, ops and two tools under `data/cad_exports/tools/`, plus `manifold3d` in requirements.extra.txt (the install is declared in the report). No test, threshold, check or tolerance changed.
- **Provenance.** Values are labelled derived/nominal, masses `assumed`, STOW-01 values `simulated`. No "validated" appears.
- Everything listed as fine in audit #1 (P2 geometry, IF-3 0.3831 → 0.6066, #10 ExcludeFromBOM, centring, fallback state of the midarm part, backups, list-only items) is unchanged. No CAD file of this task was saved since.

## Not checked, and why
- **SolidWorks not opened.** No CAD-03 file changed since audit #1 (file times above). Rebuild state, mate state and What's Wrong rest on the builder's `cad03_final_read.json`, as in audit #1.
- **Pose interference** uses the builder's tool for placement. My independent check is the audit #1 slicing (`sweep2.py`), which agrees within 1 %. Trigger, sear and nut stay in their saved poses, with no play.
- **Convergence.** "Steps 2.0, 1.0 and 0.5 give the same maxima" is true but says little, because every maximum sits at an endpoint the sweep always samples. The meaningful number is the IF-2 onset, which I probed directly (above). The booleans are exact for the meshes, and no solver is involved.
- **Export pack regeneration.** Deferred to CAD-15, as in audit #1 (CORE-1796130026). Until then, drift cannot see the CAD-03 geometry except through the edits snapshot.
- **CAD-13's 18:10 save of PX2.SLDASM** was not checked for any effect on the CAD-03 mates. That save is CAD-13's to audit.

## Out of scope (no effect on the verdict)
- **Stale figure in the report.** `ops/reports/CAD-03.md` line 64 (Alternatives table) still says "4.0° (0.59 nominal, about 0.30 with play)", which is the withdrawn 2.49-based figure. CL C3-5, the snapshot and acceptance line 11 give the correct 0.52. The CAD-15 instructions point to CL C3-5, so nothing downstream reads the stale number. The supervisor can correct the line on merge.
- **Closer bushings vs MidPlateV2 at the rear stop.** 2x1 Oblong Slider Trimmed-1 and Mirror-2 overlap the MidPlateV2 plates by 15.746 mm³ each at x_r −183.52, identical before and after CAD-03 (`mp_all.py`). This is pre-existing, and it could be an artefact of the tool's closer-rod placement. STOW or CAD-15 should look at it.
- **Correction of my audit #1 out-of-scope note.** The 1.95 mm ligament is at the crank eye, Ø7 on d3.1, **6.45 mm thick** (net 24.9 mm²), not at the 2.5 mm rear eye. Under the 2.0 mm trigger, but in a section 6.45 thick. CAD-15 is told to keep it out of the relief.
