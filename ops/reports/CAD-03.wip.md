# CAD-03 wip (end of session 1, 2026-12-01)

Read first: docs/cad/CAD_CHANGES_2026-12-01.md section "CAD-03 pass" and data/cad_snapshots/2026-12-01_CAD-03_edits.json. They hold every number.

## Done and saved in SolidWorks (backup zip _backups/PX2_backup_2026-12-01_CAD-03_SW.zip taken first)
- C3-1 P2: MidPlateV2 Cut-MidRearRelief reversed. A. Slider Coincident35/Distance3/Distance4 alignment flipped (the face normal flipped). Trigger-zone interference: none except the known Sear/NutV2 graze.
- C3-2 IF-3: MidPlateV2 Sketch10 fixed hole point z 12.8194 -> 13.05. Support +0.2306 z. Gap 0.383 -> 0.607 (trigger -30..+30 deg).
- C3-3 #10: HandleStock-1 ExcludeFromBOM, stays hidden and resolved. Physical mass 1897.745 g.
- C3-4 midarm centred: A. Arm Distance1 1.05. #9 y-overlap 0.5 -> 0.0.
- Saved docs: SliderBody_MidPlateV2, MirrorSliderBody_MidPlateV2, A. Slider, A. Handles, A. Arm, PX2. MirrorA. Cam is dirty on every open; never saved (not ours).
- State on open: mate errors only the 6 known MirrorA. Cam ones; What's Wrong shows MirrorA. Cam-3 warning (GUI request gui-1796129992).

## Open, next session
1. Check whether GUI request gui-1796129982 (midarm Sketch1 top edge at 4.0 deg to the pin line + Fillet7 re-pick) was done:
   - PlateMidarmV2 volume 8878.00 mm3 (was 9166.42).
   - Interference PlateMidarmV2-2 x SliderBody_MidPlateV2-1 and _M-1 x Mirror MidPlate both 0 (were 26.391 / 17.443). Use body copies + Operations2(15901), see the change log.
   - Rebuild clean, positions unchanged.
   If not done: try the API route again, ONE action per sw_run_script call with fast=False:
   - set user pref 10 (swInputDimValOnCreate) False first, restore it after;
   - sequence: radius dim on R81.72 -> make it driving = 81.72003474645496; delete VERTICAL/PARALLEL/DISTANCE(D6) on the top line (x_sk -3.6777); delete the horizontal construction line at y_sk -70.4313; SetCoords the top line's upper end to a 5.66 deg tilt; angle dim to the pin construction line (-0.1777,-70.4313)-(3.4556,54.916) and set 176.0 deg.
   Blocker: Fillet7 edges. ISimpleFilletFeatureData2.Edges works (original: 2 edges, between the top-edge face and Chamfer2 faces). After the edit no face reported a Chamfer2 feature. Find the edges by geometry (the new top-edge face is adjacent to the eye R3.5 cylinder), then set fd.Edges.
2. Re-export (CAD-01 pack tools, data/cad_exports/tools/build_cad01.py) or at least regenerate the transforms of the moved parts, after the midarm is final. Request CORE-1796130026 filed.
3. Write ops/reports/CAD-03.md (acceptance table: P2 PASS, IF-3 PASS, #9 PASS, #10 PASS, Preload float reason, list-only items, MirrorA. Cam-3 reason, midarm stow per item 1), self-audit A-H, submit.

## SolidWorks hangs this session (both logged with event info)
Both were sketch edits in one big script: MidPlateV2 Sketch10 with PX2 open, and PlateMidarmV2 Sketch1 with the part open alone. 100 % of one core, Not Responding; killed by PID. Small single-action calls with fast=False worked.
Also: AddDimension2 opens a "Modify" dialog when pref 10 is on. Dismissed it with PostMessage WM_COMMAND IDOK.

## Test suite
`python -m pytest -q` on this branch: 1 failure, tests/test_drift.py::test_cad02_snapshot_and_cad01_pack_are_classified_and_read. drift_cli exits 3 instead of 1 because the new snapshot 2026-12-01_CAD-03_edits.json is not in KNOWN_SNAPSHOTS. That is the stale gate working; the CAD did change. It passes on main. Not editable by CAD (tests and drift code are CORE's): request filed to CORE. Before submitting, merge origin/main once CORE has classified the file, then rerun the suite. Do not move or hide the snapshot to make the test pass.
