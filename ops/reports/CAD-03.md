# CAD-03 Known fixes that don't depend on the new trigger
Branch `task/CAD-03`, 10 own commits (3 sessions), 2026-12-01. Every value and its source: `docs/cad/CAD_CHANGES_2026-12-01.md` § "CAD-03 pass" and `data/cad_snapshots/2026-12-01_CAD-03_edits.json`. Labels: geometry read from the CAD (nominal), nothing measured; "derived" means computed from that geometry; masses `assumed` (CAD volume × SolidWorks database density); STOW-01 values `simulated`.

**PC.** SolidWorks failed three times in this task, every time on PlateMidarmV2 or a sketch edit. Session 1: two sketch-edit scripts (MidPlateV2 Sketch10 with PX2 open; PlateMidarmV2 Sketch1 with the part open alone) hung and were killed by PID. Session 3: a read-only face listing of PlateMidarmV2 (part open alone) **crashed SolidWorks at 14:46**. The SLDEXITAPP 'quit unexpectedly' dialog stayed up and pid 12584 sat at 100 % of one core behind it. The MCP `sw_job_result` call then sent nothing for 1800 s. The lane's kill (`Stop-Process -Id 12584 -Force`) was **denied by the permission system** at 15:20 and was not retried another way. The operator killed it and restarted SolidWorks at 15:26 (gui-1796134859, new pid 13176; nothing saved). Each event is logged with `event info`.

## Result
Saved in SolidWorks (session 1, after backup `_backups/PX2_backup_2026-12-01_CAD-03_SW.zip`, 157 files, testzip clean):

| Edit | Was | Is |
|---|---|---|
| C3-1 P2: MidPlateV2 `Cut-MidRearRelief` reversed | x ≤ −189.5: material at \|y\| 3.5…5.5 | material at \|y\| 5.5…7.5; inner face **\|y\| 5.5** for x −265.67…−189.50; volume unchanged (14460.603 mm³). A. Slider `Coincident35`, `Distance3`, `Distance4` alignment 0 → 1 (face normal flipped); trigger and sear did not move |
| C3-2 IF-3: MidPlateV2 `Sketch10` support hole z | 12.8194 | **13.0500**: TriggerSpringSupport +0.2306 z, no rotation; trigger boss gap **0.383 → 0.607 mm** (derived), constant over trigger −30…+30° |
| C3-3 #10: HandleStock-1 | in BOM, hidden | `ExcludeFromBOM` True, still hidden and resolved (suppressing it breaks the in-context handles); physical mass **1897.745 g** (`assumed`) |
| C3-4 #9: A. Arm `Distance1` | 0.55 | **1.05**: midarm pair centred (−0.5 y); rear-eye overlap with the closer bushings 0.5 → **0.0**; gap to the 4.3x0 sliders 0.2/1.2 → 0.7/0.7 |

Not fixed, handed on: **C3-5 midarm stow clash** (26.391 + 17.443 mm³, depth 2.200 mm outline / 1.931 box). The fix is designed (top-edge line at 4.0° to the pin line, −288.42 mm³, apex −0.59) but was never saved. Under SUP 14:15 (a) it goes to **CAD-15**. The part is checked to be in its pre-edit state: volume 9166.421 mm³, file times 2026-11-29 22:46:56, the same as in both backups.

Found and fixed in the docs this session: the change log and the snapshot said the API cannot reach Fillet7's edge list. It can (`AccessSelections` + `Edges`). Both its edges and Chamfer2's single edge are now in C3-5 and `docs/cad/CAD-03_midarm_reads/`. Chamfer2's edge is the z 0 edge of the very line the fix tilts, so CAD-15 has to re-pick Chamfer2 before Fillet7. Also added: `data/cad_exports/tools/cad03_if3_gap.py`, which reproduces the IF-3 gap from repository data alone (it was only a scratch script before).

## Acceptance
Command for the snapshot lines: `python -c "import json;d=json.load(open('data/cad_snapshots/2026-12-01_CAD-03_edits.json'));print(json.dumps(d['edits'],indent=1))"` (S below). The change log is CL.

| # | Line | Verdict | Number | Where |
|---|---|---|---|---|
| 1 | P2: MidPlateV2 inner faces \|y\| ≥ 5.5 for x ≤ −189.5 | **PASS** | inner face y 5.5 over x −265.67…−189.50 (and −5.5 on the mirror); no trigger-zone interference except the known Sear/NutV2 graze | S `P2_mid_rear_relief.faces_B`; CL C3-1 |
| 2 | IF-3: TriggerSpringSupport clearance ≥ 0.5 | **PASS** | 0.607 mm (was 0.383), the same over −30…+30°; sear to support 3.597 | `python data/cad_exports/tools/cad03_if3_gap.py` (0.3831 → 0.6066, min = max over the sweep); S `IF3_trigger_spring_support` |
| 3 | Fix #9 and #10 | **PASS** | #9: y-overlap 0.5 → 0.0 (the faces are coplanar, so there is no axial clearance); #10: HandleStock `ExcludeFromBOM` | S `midarm_centred`, `fix10_HandleStock` |
| 4 | CAD audit checklist | **PARTIAL** | Backup + testzip: yes (also a second one before the midarm attempt, `PX2_backup_2026-12-01_CAD-03-midarm_SW.zip`, 157 files, sha256 00c99c3d…). Rebuild errors: 0. Mate errors: only the 6 known MirrorA. Cam ones (error 48, since CAD-00). Position compare: only the 5 intended components moved. No rename. Saved. Change log and snapshot: yes. **Not met:** interference at catch, mid-stroke, full draw and rear stop (the API cannot drive the mechanism; stowed only); export pack not regenerated (SolidWorks down, then left for CAD-15 after the midarm fix); drift: stale gate exit 3 until CORE classifies the snapshot (requests CORE-1796130829 and CORE-1796135232) | CL "Not done"; `cad03_final_read.json` |
| 5 | Preload float −231.72 mm | **PASS (reason written)** | Left. Preload has no fixed structural part; grounding it means activating and saving Preload, which re-solves the carriage and lever. No rebuild error, no missing mate | CL C3-6 |
| 6 | 0.1213 mm Load/Preload cam offset | **LISTED** (Gabriel 2026-12-01: list only) | Source (CAD-09 1b): the tip clamp's two R2.5 seats are 20.1213 apart for a 20.0 limb flat; reads as an error in the clamp stack; not corrected | CL C3-6 |
| 7 | SUP 02:05 duplicate retainer | **LISTED** (Gabriel overrides suppression) | TopCylLimbRetainer-2 inside BottomCylLimbRetainer-1, 8.53 g `assumed` | CL C3-6 |
| 8 | SUP 02:25 (a) Plane2 refs, (b) PinPathsLocal | **LISTED** (Gabriel: string sketch references list only) | (b) master = `PinPaths` (SliderBody_SlotMaster); RearPin_TravelLimit max 165.340 = the PinPathsLocal line length; which sketch the path mates read was not read | CL C3-6 |
| 9 | SUP 02:40 MirrorA. Cam-3 warning | **PASS (says why)** | Cause: 6 concentric mates on opposite-hand mirrored hardware; API `ModifyDefinition` returns False; operator not allowed (gui-1796129992 failed); UI steps for Gabriel written | CL C3-6 |
| 10 | SUP 03:50 / 05:00 (1) duplicate retainer | **LISTED** (Gabriel overrides) | as line 7 | CL C3-6 |
| 11 | SUP 05:00 (2) midarm stow: faces, depth, smallest relief | **PASS (reported)** | Faces: midarm crank-end top-edge flat + R17 fillet face vs MidPlateV2 bottom z 0, \|y\| 3.5…5.5. Depth 2.200 (outline), 1.931 (box). Smallest relief clearing 0.2 nominal: about 3.3° to the pin line (derived); with STOW-01's pin play (top 2.49, `simulated`) it needs 4.0°, which keeps about 0.30 | CL C3-5; S `open.midarm_stow_interference` |
| 12 | SUP 05:00 (3) Preload secondary string, (4) no rebuild hunt | **LISTED / followed** | goes with line 5 | CL C3-6 |
| 13 | SUP 06:55, 07:15, 11:10: 0.1213 at the tip, right clamps 0.0907 | **LISTED** | 36.3 mm³ each, mirror planes y −0.05 vs y 0 | CL C3-6 |
| 14 | Gabriel 2026-12-01: list-only items; midarm centred and stow fixed from the history | **PARTIAL** | Centred: yes. Stow fix: not saved, so CAD-15 takes it per line 16 (a). No patch cut. The 2026-11-29 zips were not opened | CL C3-4, C3-5 |
| 15 | SUP 11:10 right tip clamps | **LISTED** | as line 13 | CL C3-6 |
| 16 | SUP 14:15 (a) midarm route, (b) Cam-3, (c) PinPathsLocal, (d) classification | (a) **fallback taken**: in the one extra session SolidWorks crashed before the first edit; the part is in its pre-edit state (9166.421 mm³, file unchanged); stow clash → CAD-15. (b) listed with cause and UI steps. (c) listed, no edit. (d) CORE-28 is not merged, so every new file is named in one request to CORE (CORE-1796135232) | CL C3-5, C3-6 |

**Tests.** 439 passed, 1 failed on the final merge (8f36590). The failure is the drift stale gate on this task's new snapshot, which CORE classifies. Details are under "What I did not do".

## Assumptions
- Masses: CAD volume × SolidWorks database density (`assumed`), e.g. 1897.745 g physical, −171.290 g for HandleStock.
- IF-3 gap: trigger boss R 4.0 about B(−215.887, 6.0) against the support's lower R2 corner, translated by +0.2306 z (derived from the CAD-02 latch polygons and the CAD-01 envelope).
- Midarm stow apex for each line angle: sketch outline at the saved stow pose, without fillets and chamfers (derived). Pin play from STOW-01 (`simulated`).
- MidPlateV2 wall above the moved hole, 3.75 mm: sliced from the CAD-01 mesh (pre-edit; the x-z outline is unchanged by C3-1).

## Alternatives considered
| Item | Options | Pick |
|---|---|---|
| IF-3 | `Angle1` 160° (needs about 24° of rotation); lower-left fillet R2.5 (breaks into the d4.2 × 1.0 spring seat); move the locating hole +0.2306 z | hole move: 0.607 mm, no rotation, no other part touched |
| #10 | suppress HandleStock (the handles go out of context, tried and reverted); `ExcludeFromBOM` | ExcludeFromBOM |
| Stow clash | `D4` +0.248 per 0.5, `D6` +0.057, `D8` +0.003 (none clears); `D12` turns the whole outline; top-edge angle 3.3° (0.2 nominal, fails with play); 4.0° (0.59 nominal, about 0.30 with play); patch cut (excluded by Gabriel) | 4.0°, for CAD-15, after checking the possible sliver (6.384° face) |
| Preload float | ground a body part in Preload and save (re-solves the free mechanisms); leave it | leave it |

## What I did not do or check
- **Midarm stow fix**: not saved (C3-5). SolidWorks was down from 14:46 to 15:26. After the restart I did not try the edit again: about an hour was left, the part had just crashed SolidWorks, and the reads show a possible sliver (next item) that needs a design check, not a rushed re-pick.
- **Possible sliver in the 4.0° design** (derived, not seen in SolidWorks). A Boss-Extrude1 plane next to Fillet7 contains Sketch1 S19 and the eye tangent point to within 3e-4 mm, at 6.384° from sketch vertical, against 5.660° for the designed line: 0.13 / 0.25 / 0.38 mm apart at 10 / 20 / 30 mm. CL C3-5 has the details; CAD-15 checks it first.
- **Export pack not regenerated.** `2026-11-30_v1` is stale for MidPlateV2 ×2, TriggerSpringSupport-1, PlateMidarmV2 ×2, M3x8-1/-2 and HandleStock-1 (BOM flag). The new poses are in the edits snapshot. The re-export belongs after the midarm fix (CAD-15).
- Interference at catch, mid-stroke, full draw and rear stop: stowed pose only (the API cannot drive the mechanism).
- #9: no sweep through the stroke. The midarm eye and the closer bushings are coplanar at \|y\| 2.5, so they stack with zero axial clearance; the stack's play is the 0.7 per side to the 4.3x0 sliders.
- MirrorA. Cam-3 warning and the six broken mates are not cleared (UI only).
- The SolidWorks state was not re-checked in session 3 (the crash, then no further SolidWorks work). The last full check, at the end of session 1 (`cad03_final_read.json`), showed 0 rebuild errors, mate errors only in MirrorA. Cam, and What's Wrong showing only MirrorA. Cam-3. Nothing was saved in SolidWorks after that check.
- Test suite (after merging origin/main at dd46287): `python -m pytest -q tests/test_drift.py tests/test_core_line_endings.py` gives **143 passed, 1 failed**. The failure is `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`: `drift_cli` exits 3, not 1, on `2026-12-01_CAD-03_edits.json` alone. That is the stale gate working, because the CAD did change. Not editable by CAD; CORE requests CORE-1796130829 and CORE-1796135232; CORE-30 covers it. Full suite `python -m pytest -q` (431 tests, 15:32–15:54): **430 passed, 1 failed**. The failure is the same drift test, exit 1; nothing else fails. The suite ran slowly because two other pytest runs shared the PC. One was my own first run (pid 20228), still running after its shell wrapper was stopped at the 10-min background limit; stopping it was denied by the permission system, and it ended on its own before 15:58. The other (pid 24508, 15:36) belongs to another session. After a second merge of origin/main (8f36590, 48 commits; CORE had not yet classified the file) the drift tests give the same single failure. Final full run on 8f36590 (`python -m pytest -q`, 440 tests, 16:00–16:22): **439 passed, 1 failed**, the same drift test.

## For the next lane
- **CAD-15** (midarm stow): read C3-5 and `docs/cad/CAD-03_midarm_reads/`. Order: back up; open the part alone, with PX2 closed; set user pref 10 False (and keep 101 True, so an over-defining dimension comes in driven, with no dialog); one action per call, `fast=False`; delete `D6`, then the VERTICAL and PARALLEL relations on the top-edge line, then the eye construction line; add a radius dimension on R81.72 and make it driving at 81.72003474645496; move the line's upper end to a 5.66° tilt; add an angle dimension to the pin construction line and set it to 4.0 (176.0 on the obtuse side); re-pick Chamfer2's edge, then Fillet7's two edges; expect 8878.00 mm³; save; then PX2 interference 0 for both pairs. Never list every face of this part. Before tilting, read what the 6.384° Boss-Extrude1 face is (CL C3-5, possible sliver).
- **VIS / CORE**: physical mass 1897.745 g. The export's `hidden` flag does not mean "not physical" (BoltSpring-1 and IgliCoating-5/-6 are hidden and real).
- **CORE**: one new snapshot, `data/cad_snapshots/2026-12-01_CAD-03_edits.json`, and no new export folder. `docs/cad/CAD-03_midarm_reads/` is under docs, not data. Twin values: MidPlate gap 11.0 behind x −189.5 (7.0 ahead), TriggerSpringSupport T z 13.05, midarm centred (2 × 2.5 thin zone on y 0), mass 1897.745 g.
- **TRIG**: the support moved +0.2306 z. Trigger boss gap 0.607, sear to support 3.597.
- **STOW-01**: PinPathsLocal / RearPin_TravelLimit is listed for Gabriel, with no edit.
