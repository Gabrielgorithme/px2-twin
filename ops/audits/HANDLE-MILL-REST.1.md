# Audit HANDLE-MILL-REST #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T23:10:30+01:00, branch `run2/HANDLE-MILL-REST`.

The three round 1 blockers are fixed, and I found no new defect in the changes since then.

- **Long link shape:** it is now solved with both rounded edges. I re-ran `cross.py --volume` and got 3372.3 mm3 with the drawn holes, against 3372 mm3 in the CAD.
- **Long link stress:** the builder's 357 and 359 MPa on two meshes match my round 1 solves on separately built geometry (357 and 359). That gives u 0.78. As drawn it is 520 MPa, u 1.13. In cocking it scales to 135 MPa, u 0.40.
- **Old results:** the rows solved without the R2 are flagged `not_to_be_used` in `fe.json`.
- **Choice of 30 degrees:** the angle table now covers 20 to 36 degrees on the real shape, plus two inward hole offsets, and 30 degrees in the middle is the lowest case solved. The two edges carry 357 and 354 MPa there, which supports the new reason. The stated worst set-up error gives 387 MPa, u 0.84.
- **Middle's riser holes:** they are now listed as change 2b, 12 mm deep.
  - From `HandleMiddle.step` I get 23 mm as drawn, with a 0.52 mm cut into the lower cross hole.
  - At 12 mm deep, 4.39 mm of metal is left at the drill tip, against the 4.4 mm claimed.
  - The upper cross hole stays 1.45 mm clear sideways.
  - The M4x18 goes 9 mm in, so it does not bottom out in 10 mm of thread.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Long link, handle-end set-screw hole: the peak (359 MPa, u 0.78; 387 MPa, u 0.84 at the allowed set-up error) sits exactly where the screw hole opens into the pin bore, and the M3 thread's notch is in no solve. At the redraw (HANDLE-EASY-CAD), break that edge with a small chamfer or keep the thread short of the bore if the screw still reaches the pin's notch, and re-solve the drawn part, because there is almost no margin left to the 0.85 target."},
    {"severity": "info", "text": "The set-up tolerance of 2 degrees and 0.1 mm was solved at one corner only (32 degrees, 0.1 mm towards the R2). The 28 degree corner with the same offset was not solved; from the neighbouring solves I estimate about the same stress (hand estimate)."},
    {"severity": "info", "text": "The 20 and 25 degree values in the angle table are the round 1 auditor's solves. DESIGN.md names their cache keys, but they are not rows in fe.json."}
  ],
  "summary": "Checked the three round 1 blockers and the diff since: re-ran the long link's volume (3372.3 mm3 against CAD 3372), compared the new 357/359 MPa with my own round 1 solves, checked the fe.json rows and the cocking scaling, and measured the middle's holes from HandleMiddle.step (4.39 mm left at 12 deep, 0.52 mm overlap as drawn).\nAll three blockers are resolved and the recorded facts match fe.json: pass, with one follow-up on the thread edge at the long link's peak."
}
```
