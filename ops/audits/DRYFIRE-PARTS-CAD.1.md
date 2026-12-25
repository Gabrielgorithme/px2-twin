# Audit DRYFIRE-PARTS-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-25T17:54:08+01:00, branch `run2/DRYFIRE-PARTS-CAD`.

Both round 1 blockers are fixed, so this passes with notes.

- **Knob place:** the results now say which knob place they are for. The builder solved the CAD place itself: u 0.82 with the cable's real 9 N pull. The miss at 30 N down is also reported.
- **Twist advice:** it is gone, and the handoff now warns about the conflict with `BUILD_STRINGS.md`.
- **CAD:** I did not open SolidWorks. All seven saved files still match the snapshot hashes, so round 1's CAD state is unchanged, and the backup zip is there.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Correct docs/strings/BUILD_STRINGS.md sections 4 and 6, which still tell Gabriel to take up a long cable by sliding the knob back (2 mm of cable = 2.6 mm of slot). On the drawn Tensioner that puts the pocket corner at 482-494 MPa in a 5050 N dry fire (yield 460). The 0.85 target is passed from 0.87 mm back and yield from about 2.4 mm. Give a slot limit or a remake-the-cable rule before he builds the cables."},
    {"severity": "follow_up", "text": "Settle the slot-wall mark at his CAD's knob place against ledger row 28 (no yield; its accepted marks do not include the Tensioner's slot). With the screw clamped at 9.6 kN it is 1.2 % plastic strain over about 1 mm3. At 5.3 kN, where the screw slides, the elastic solve still peaks at 539 MPa on the same wall (drawn.json tip_cad, B(-188.82, 43.42, 18.62), one density), so a smaller mark is likely there too, which the handoff does not say. Either move the knob to the front end, change the geometry, or ask Gabriel to accept the mark."},
    {"severity": "follow_up", "text": "Set a tightening torque for the new M8 shoulder screw. BUILD_STRINGS' 5.4-6.0 N m is for the old M6, and the clamp force decides whether the knob slides about 0.5 mm (slack cable) or marks the slot wall in a dry fire."},
    {"severity": "info", "text": "The 1 mm3 of yielded metal, the 334 / 277 MPa tension-side values and the 0.4 mm depth are not stored in drawn.json, which holds only the peaks. I recomputed the first two from the cached fields: 1.02 mm3 over 0.02 % strain, and 333.5 / 277 MPa. The depth was not reproduced."},
    {"severity": "info", "text": "The u 0.82 at the CAD place comes from the arm alone, scaled to two contact solves at the front end that agree within 2.4 %. The whole arm in contact was not solved at that place, and the handoff says so."}
  ],
  "summary": "Checked both round 1 blockers and the diff since: re-derived the 9 N climb pull, the reaction signs, the 0.87 mm and 2.4 mm crossings and the 5350 N scaling, and recomputed the tip results from the cached FE fields. All 7 saved CAD files match the snapshot hashes and the backup exists; SolidWorks was not reopened. Results now name their knob place (u 0.82 at his CAD's), the misses are reported and the twist advice is gone: PASS-WITH-NOTES."
}
```
