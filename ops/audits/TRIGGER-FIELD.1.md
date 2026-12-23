# Audit TRIGGER-FIELD #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T13:20:02+01:00, branch `run2/TRIGGER-FIELD`.

I found no C1 blocker, so TRIGGER-FIELD passes with notes. My pytest run was cut off at its time limit during `test_view_mesh.py`, so I checked that file's data by hand.

- **Contact stress:** my Hertz hand value for r 3.5 on R4 at 77.9 N/mm is 890 MPa. The FE gives 888 MPa, u 0.836.
- **Loads:** the applied push is 420.4 N, the reactions balance, and the 331 N values scale correctly.
- **Test edits flagged by the guard:** all three follow from the superseded solves. The 5 % tolerance on the block peak is unchanged, and the `TriggerRight` exemption was removed, which makes that check stricter.
- **Tests I ran:** `test_field_shape.py` (6), `test_fe_trig.py` (7) and `test_fe_cock.py` (16) all pass.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Judge the tilted roller on the R4 release block against today's 1063 MPa shakedown limit. The 888 MPa (u 0.836) is for a perfectly aligned roller. SEAR-BUSH's hand model gave 833 MPa aligned and 1146 MPa at 1.3 mrad on the R6 face, a ratio of 1.38. Scaled roughly to 888 MPa that is about 1220 MPa at 600 N (u about 1.15) and about 1010 MPa at the 408 N latch (u about 0.95), before run-in. I found no tilt case in TRIG-SELFHOLD or ALLOWABLE-7075 for R4 with the 460 MPa yield. Compute it, and if it is over, crown the roller or block or tighten the axle alignment."},
    {"severity": "follow_up", "text": "Queue ARMSPACER-FIELD, or drop its exception another way. ArmSpacer still shows a field solved on the bar before it was shortened by 1.4 mm. tests/test_field_shape.py and field_shapes.json name ARMSPACER-FIELD as the task that ends it, but that task is only proposed. Low stress (u 0.01), so no urgency."},
    {"severity": "info", "text": "The block's 184 MPa leaves out everything within 0.6 mm of the bonded seats and load patch, the same window as FE-TRIG. The hole wall inside that zone reads 221 MPa (u 0.48, +7.5 % between densities). The handoff says so, and it changes no pass or fail."},
    {"severity": "info", "text": "My combined pytest run hit its 290 s limit while px2_twin/web/3d/test_view_mesh.py was running, so I did not see that file pass. I read its data for the four new fields instead: edge counts match, and TriggerRight's midpoint distance is 0.025 mm at p95 and 0.29 mm at most, inside the 0.25 and 1.0 mm limits, so deleting its exemption is justified."},
    {"severity": "info", "text": "The shape check guards the CableKnob, riser and limb fields only against later CAD changes. The solves themselves used a simplified knob, risers joined to older retainers, and a beam model for the limbs. field_shapes.json and the handoff both state this."}
  ],
  "summary": "Checked the diff, the trigger and contact solve scripts, load balance (420.4 N), 331 N scaling, field exports, the plate's PLATE-ROUNDS-CAD solve and the Hertz contact by hand (890 vs 888 MPa FE); test_field_shape, test_fe_trig and test_fe_cock pass (29 tests), test_view_mesh did not finish and its data was checked by hand.\nThe three flagged test edits follow from the superseded solves and weaken nothing; no C1 defect, so PASS-WITH-NOTES, with roller tilt on the R4 face as the main follow-up."
}
```
