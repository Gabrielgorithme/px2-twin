# Audit STOP-LIP-CAD #1 — PASS-WITH-NOTES
Run 2, 2027-01-02T08:21:02+01:00, branch `run2/STOP-LIP-CAD`.

The lip in `StopBlock98A` is correct as saved, and nothing blocks the merge. I closed the SolidWorks files I opened without saving, and no CAD file has changed since the builder's edit.

**CAD**
- The saved file's SHA-256 matches the change record. It has 0 rebuild errors, 1 body and a volume of 173.401 mm³, with the lip at 0.25 / 0.70 / 1.20 mm.
- `Sketch_Block` is fully defined and passes both sketch-quality checks. The lock mate in `A. Slider` is intact.
- The backup zip tests clean. Of its 243 SolidWorks files, only `StopBlock98A` differs from the current CAD, and `NutV2` is unchanged.
- Gabriel's yes is logged at 08:12 and the file was saved at 08:16.

**Energy**
- I integrated the torque curves myself. The absorbed energies divided by the quoted ratios all give the same shot energy, 426 to 430 N·mm, so the table is consistent.
- An earlier coarser mesh with the lip needs a 65.0 MPa reading at friction 0.15, against 65.9 here. At friction 0.30 it is 54.6 against 55.7. The lip results are converged within 2 %.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Bench sheet section 5, items 7 and 9: the x1.25 of row 15 (real limit) is kept at friction 0.20 only with a snug lip. With 0.2 mm of play the solves give x1.21 at 0.20 and x1.13 at 0.15 at the 65 MPa line, needing 67 and 72 MPa. When the printed block is fitted, record the coupon reading, the 7c friction angle and the lip play together, and accept the block on the combination, not on each item alone."},
    {"severity": "info", "text": "The no-lip x0.23 (friction 0.20) is from the coarse mesh and is mesh-sensitive: the fine mesh still carries 1092 N.mm and is rising at 6 deg, where its solve stops, while the coarse one peaks at 743 N.mm at 5 deg and then slides. The exact no-lip friction cliff is not established. The handoff and the fact label it coarse, and the lip decision does not depend on it."},
    {"severity": "info", "text": "The lip was solved at 0.245 / 0.68 with a sharp foot; the saved one is 0.25 / 0.70 with R0.2 on the bar's side. Corners differ by at most 0.025 mm, so the results carry over. The two meshes agree within 2 % on the needed coupon reading at friction 0.30 and 0.15."},
    {"severity": "info", "text": "PX2.SLDASM was not opened by the builder or by this audit. In A. Slider the block has one mate, a lock mate to the bar, and What's Wrong is empty. ClipSketch's unexplained BarPastBlock 0.3655 is older and was not edited here."}
  ],
  "summary": "Read the saved StopBlock98A and A. Slider in SolidWorks (hash, volume, lip sizes, sketch quality, mate, gaps, no errors), tested the backup and compared its 243 CAD files, confirmed his yes precedes the save, and re-integrated the torque curves (same shot energy in every row; lip converged within 2 % on two meshes).\nAll acceptance lines are met, no limit changed, the recorded facts match their files: pass with notes."
}
```
