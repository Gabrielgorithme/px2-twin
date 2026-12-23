# Audit CAD-RESYNC-NEXT #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T01:35:58+01:00, branch `run2/CAD-RESYNC-NEXT`.

I found no blockers. Everything I re-measured on the new mesh set matches the recorded facts, and no check was weakened without authority. I did not open SolidWorks: this task saved no CAD, and the handoff says Winder's was busy tonight and to audit from the record and exports. So I did not check rebuild errors or mates live.

**Test guard flags**
- **`test_cad_contact.py`, R6 to R4:** this is the release-block face Gabriel approved, and it matches the CAD fit. The left-out rim point follows Gabriel's ROLLER-CHECK-2 answer, which I found in the question archive. The 0.5 mm distance check he asked for in its place is there and passes.
- **`test_fe_bow.py`, 0.5 to 2.65 mm:** this applies to the Tensioner only and is a temporary exemption from the coordinator. It ends when TENSIONER-FIELD writes its manifest entry, and that task is queued.
- **`test_fe_pick.py`:** only the mesh set name changed, which is housekeeping.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Coordinator: add tests/test_fe_bow.py to run2/specs/TENSIONER-FIELD.md. The spec does not name it, and the 2.65 mm Tensioner exemption there must be deleted with the one in test_fe_export.py. It ends by itself once manifest.d/TENSIONER-FIELD.json exists, so that task must bring the fields back within 0.5 mm."},
    {"severity": "follow_up", "text": "SLIDER-STOP-MATE: since Gabriel's save of 12-23 00:37, PX2 opened directly in Load already shows StopBlock98A and BackerFlatHSS2x4 217.6 mm off in x (colour_save_2026-12-23.json, old_load -> new_load). The handoff's 'As saved: Load as opened' row and 'Right on disk' line describe the 12-21 file only. Until the mate is replaced, no CAD read or export in Load may use those two places without the step_as_saved.py correction."},
    {"severity": "follow_up", "text": "Merge suite: the slow test_play_trigger has not been seen passing on this branch (cut off at 560 s), although trigger.js and the trigger pack changed. Check its result in the merge or nightly run. The builder's direct Python/JS comparison (8 runs, equal to the last bit) is the only evidence so far, and I did not repeat it."},
    {"severity": "info", "text": "The 'baseline' step now takes two 5 us inner steps, so its 0.5 % check 'at 10 us' really tests 5 us. The limit and test are unchanged, the handoff says so, and the shipped 'halfstep' scheme is at 0.0047 %."},
    {"severity": "info", "text": "Gabriel's ROLLER-CHECK-2 answer is in run2_state/questions/archive but still has no line in run2/lock, although test_cad_contact.py cites it."},
    {"severity": "info", "text": "SolidWorks was not opened in this audit: the task saves no CAD, and the handoff says Winder's was busy and to audit from the record and exports. Rebuild errors and mates were therefore not checked live; the evidence is the file hashes and the committed dumps."}
  ],
  "summary": "Own section code on px2_2026-12-22 gives stop 21.64 / need 19.84 deg (recorded margin 1.77) and inertia 9.307e-6 kg m2; the re-run latch sim gives 15.59 N / 3.84 deg and 18.35 N / 3.60 deg, and the contact lever ratio 1.31 explains the pull rise of 1.34. All 179 CAD hashes match the accepted read or the documented 00:37 save, cad_stale shows no live row behind, p2_sized is on the new set, and 10 tests passed, including the new cached-build test.\nThe three flagged test edits are authorised, no protected file changed, and the acceptance lines are met: PASS-WITH-NOTES, no blockers."
}
```
