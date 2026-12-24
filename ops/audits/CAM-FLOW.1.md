# Audit CAM-FLOW #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T23:41:51+01:00, branch `run2/CAM-FLOW`.

The cam can merge: I found no blocker. Its three facts hold on my own checks, with two follow-ups for CAM-FLOW-CAD.

- **Dry fire and shot:** `docs/cam_flow/fe.json` matches the handoff. The post neck is at u 0.993 / 1.001 and the hub foot at 0.946 / 0.952. The shot margin is 1.90 / 1.89. Force balance is within 0.02 % and moment balance within 0.43 %.
- **The "yield spot":** I re-solved the string post's foot on four finer mesh sizes. The 0.015 % strain is indeed mesh noise. However, the builder's meshes under-read a real hot spot there: it converges to about 430 MPa (u 0.94), against about 401 MPa on the saved cam. That is still under the neck and under yield, so the verdict doesn't change.
- **Inside corners:** the script finds none on `f4.step`, and horizontal sections of the part agree for vertical corners. The sections also show three small sharp notches on leaning edges, which come from the original cam. The script can't see them because it only reads edges along the cutter axis.
- **Test guard flag:** the `importorskip("gmsh")` is in a new test file. gmsh is installed here, so no check was weakened.

My separate list of all inside edges on the STEP hit its time limit with no output, so the notch finding rests on the sections alone.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "CAM-FLOW-CAD: solve the string post's foot blend (the R0.2 round of the R8 + R0.2 blend, part about (10.6, 4.95, 0.42)) with elements of 0.035 mm or finer on the final export. The builder's meshes have 0.8 to 1.1 mm elements there and read 110 to 330 MPa, so the handoff calls the place mesh noise. My re-solves of f4 at its own dry-fire load give 356 / 389 / 428 / 431 MPa at h 0.10 / 0.06 / 0.035 / 0.018, so it converges at u about 0.94 on 460 MPa (saved cam 401 MPa at h 0.035, u 0.87; simulated). It stays under yield and under the neck, but it is a third hot spot as loaded as the hub foot. A larger round than R0.2 there, if the string's room allows, would buy margin."},
    {"severity": "follow_up", "text": "tools/inside_corners.py only reads straight edges along the cutter axis, so it misses sharp inside notches whose edge leans. Horizontal sections of f4 show three, all inherited from the original cam: near (-9.6, 5.4) at z -0.5 rising to (-10.4, 4.35) at z -0.05; near (-12.3, 3.8) at z 0.05 to 0.5; near (-16.8, 24.0) at z -0.3 to 0. They are the chip and step line that CAM-FLOW-CAD step 2a already names. A clean script will not prove them gone: check them by section, or extend the script to leaning edges before it is used on other milled parts."},
    {"severity": "info", "text": "Read the recorded fact '0 sharp inside corners' as '0 sharp vertical inside corners', which is what the acceptance line asks and what the script tests."},
    {"severity": "info", "text": "The importorskip('gmsh') flagged by the test guard is in a new test file and weakens no existing check; gmsh is installed here and the script ran on f4 with 0 sharp, 0 small and 0 named."},
    {"severity": "info", "text": "Gabriel's yes to the look is still pending. The picture and the question are in the handoff, no CAD was changed, and CAM-FLOW-CAD is gated on his yes."}
  ],
  "summary": "Checked the acceptance lines, FE rows and equilibrium, cutter and clearance results, re-ran the corner script on f4, cut independent sections, and re-solved the string post's foot on four mesh sizes (about 430 MPa, u 0.94, no yield).\nThe three facts hold (neck u 0.993 / 1.001 as accepted, shot margin 1.90 / 1.89, no sharp vertical inside corner): PASS-WITH-NOTES, two follow-ups for CAM-FLOW-CAD."
}
```
