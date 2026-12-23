# Audit STOP-BLOCK-KEEP #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T19:30:35+01:00, branch `run2/STOP-BLOCK-KEEP`.

The block's hook is in his saved CAD, the landing face is unchanged, and I found nothing that blocks the merge.

- **File and backup:** the saved file's hash matches the change log (2f701f4e). The backup zip holds the original (36ad6015).
- **Part read-back in SolidWorks:** no feature errors, one body, 166.927 mm³. The STEP export gives the same volume and a 30.375 mm² landing face.
- **Volume by hand:** the hook's 8.611 mm² section over 4.65 mm gives 40.04 mm³, which matches the increase.
- **Stiffness by hand:** E·A·δ/h gives about 360 N before the stiffening from the bonded back. The solve's 413 N is consistent with that.
- **Assembly:** the branch's own CAD read recorded open error 2 (file not found) for `PX2.SLDASM`. I reopened it read-only: error 0, no missing files, What's Wrong empty, block and bar both resolved.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Update docs/trigger_hw/bench_sheet.md (section 2, step 5) and P33 in docs/procurement/SHOPPING_LIST.md and shopping_list.csv: P33 still says the stop block is held by a drop of CA glue. Say instead: slide the bar through the hook, block's end against the -y plate, no glue, print standing on the -y end."},
    {"severity": "follow_up", "text": "Add a fit check to the bench sheet for the first printed StopBlock98A. The hook is drawn at zero clearance on the bar and only 0.066 mm from SearSpringSpacerA, less than the 0.1 mm print precision. Check that the block seats flat on the bar with the spacer fitted, and that it cannot slide +y into the SearSpring coil (0.325 mm away, and the only stop on that side now the glue is gone). Shave the hook's outer corner if it binds."},
    {"severity": "info", "text": "data/cad_sync/pending/2026-12-23_stopblockkeep.json records open errors = 2 (file not found) for PX2.SLDASM, which the handoff does not mention; three sibling 12-23 reads show 0. The auditor's read-only reopen gave error 0, 134 dependencies with none missing, and What's Wrong empty, so it did not recur. Its cause was not found."},
    {"severity": "info", "text": "The stiffness ratio is linear at a 0.5 mm push. At the real squeeze of about 35 % it is not solved, and the handoff says so. The hook sits behind and beside the bar, outside the main compression path, so a large change is unlikely."},
    {"severity": "info", "text": "The other parts cad_sync refuses are not from this branch: its diff has no other CAD change. Those file hashes differ from the earlier 12-23 slidermate read, and the saved times on the ones checked are before this block's edit."}
  ],
  "summary": "Verified the saved block in SolidWorks (hash, 0 feature errors, 1 body, 166.927 mm3), its STEP (landing face 30.375 mm2), the backup's original hash, a clean read-only reopen of PX2, and hand checks of hook volume and block stiffness.\nThe hook holds the block by shape with at least 0.325 mm to moving parts in the builder's CAD gap record, and the landing face is unchanged: PASS-WITH-NOTES."
}
```
