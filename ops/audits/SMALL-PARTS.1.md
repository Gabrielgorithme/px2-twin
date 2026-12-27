# Audit SMALL-PARTS #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T20:22:58+01:00, branch `run2/SMALL-PARTS`.

**PASS-WITH-NOTES.** No blockers. I made one text fix (9a26f26d): the handoff now says where the 0.40 mm swing gap comes from.

- **Inputs:** The six live part files match recorded SHA-256 hashes. Hold arm and bracket dimensions match the 23 December CAD scan. The 600 N figures scaled in the hand calculations match the stored solves.
- **Shapes:** My hand volume balances for the arm, bracket, bush and pin holes match `shapes.json`. The new sear's pocket flats are 17.71 mm², as the edit script expects.
- **Sear strength:** The baseline spots in the new solve match the stored runs of today's sear. The axle bore drops from 264 to 228 MPa.
- **Clearance:** I re-ran the sear swing. The gap is 0.40 mm from the drawn trigger rest onward.
- **Edit scripts:** All six pass the static check, but none has run in SolidWorks. Each compares the part with what the design assumed and stops if it differs.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "SMALL-EDITS-CAD: none of the six edit scripts has ever run in SolidWorks (static check only). Run each on a copy first. In sear_edit.py, confirm both R0.75 rounds took the new R4.05 foot edge (pocket flats 17.71 mm2, torus major radius 3.30) before saving: a sharp foot gives 294 MPa, u 0.87 at 408 N, over the 0.85 target."},
    {"severity": "follow_up", "text": "SMALL-EDITS-CAD: asm_edit.py slider() checks only that no part moved after the two washers go, not that the sear roller is still located sideways. Compare the roller's constrained status before and after, and if its axial mate went with a washer, mate it again to the new pad face (|y| 3.2)."},
    {"severity": "info", "text": "The 0.40 mm whole-swing gap was not in sear_swing.json, which holds 0.442 drawn and 0.298 at -0.6 deg. The auditor re-ran the scan from the drawn rest and got 0.400 mm (sear +0.3 deg, trigger 0). Handoff line corrected; the recorded fact's value is right."},
    {"severity": "info", "text": "The committed sear_pad_fe.py is the density B version. The density A script that made fe_stop_A.json is only in C:/PX2work/scratch/ahead/SMALL-PARTS/sear_pad_fe_A.py; it differs in density, names and output file only."},
    {"severity": "info", "text": "The bush blade gaps are tabled for 34 to 42 deg, while the set point runs to 44 deg. There a 5 x 1.0 strip still has 0.15 mm, but a 6 x 1.1 blade touches the lever hub (-0.01), so the 5 x 1.0 strip is the one to use."},
    {"severity": "info", "text": "The 6 mm from the stop screw to the carriage at the rear stop is stated in the handoff, but stop_screw_room.json has no rear-stop case. The auditor did not check it; the work done ahead gave 9 mm."}
  ],
  "summary": "Checked live file hashes, arm and bracket dimensions against the CAD scan, volumes of arm, bracket, bush and pin holes by hand, new sear pocket faces, FE baselines against the stored runs, and the stop screw, tongue and bush hand calculations; re-ran the sear swing (0.40 mm confirmed).\nPASS-WITH-NOTES: no blockers; one text-only audit fix committed (9a26f26d, source of the 0.40 mm in the handoff); the edit scripts are unrun, but each checks the part first and stops on a mismatch."
}
```
