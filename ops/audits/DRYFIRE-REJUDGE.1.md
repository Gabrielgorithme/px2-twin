# Audit DRYFIRE-REJUDGE #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T16:55:30+01:00, branch `run2/DRYFIRE-REJUDGE`.

The branch passes with notes. The dry-fire and shot numbers reproduce, and nothing in it would lead to a wrong part.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "DRYFIRE-GAINS, cable knob lip: u 1.01 at EA 313 uses only AS-SIZE-FE's rope-wrap cord pressure (uniform in angle). The same report.json also holds the cos-law case, which AS-SIZE-FE kept as the upper band. Interpolated the same way at 3481 N it gives 539-554 MPa, u 1.17-1.20 (0.91 becomes 1.07 at EA 222.5). Rope wrap is the reasonable main case, but the row does not state the band. Size the new lip on both pressure laws and report both, otherwise a lip that ends just under 1 may still yield."},
    {"severity": "follow_up", "text": "Knob screw torque 5.0-5.6 N.m (clamp 4.17-5.83 kN) was set by BOW-PAPER at a lower dry-fire load. At the ruling 3481 N the frictionless clamp needed to keep the head seated is 4432 N, above the bottom of the band. By my hand check the head stays down there only if cone friction is at least about 0.03, which is likely but assumed. If it lifts, the screw is at 2559 MPa (u 2.33) and neither the 1.40 'upper bound' nor the 1.34 bend-through factor applies. Re-check the torque window at 3481 N in DRYFIRE-GAINS, together with the lip that caps its top end."},
    {"severity": "follow_up", "text": "Cam at the normal 190 gr shot is at fatigue u 1.00 (1.02-1.03 with a stiffer cord, EA 256-272), over the 0.85 target and the 1.3 cam margin. CAM-STRONGER must use Ts 1415.7 N. test_bolt190_cad_cam_fatigue_factor still uses 1404.3 N and would read 0.998 at the right load, so it currently passes on a superseded load: update it with the stronger cam."},
    {"severity": "follow_up", "text": "SHOPPING_LIST.md needs three corrections. Axle load at the 190 gr shot is 1814 N, so Koyo HK0608 is at u 0.93 and the SKF spare at 1.05, over its static rating. Knob screws are replaced after any dry fire, not only if bent (Gabriel 12-22). The M6x20 row should ask for 12.9 only, since 10.9 has a bend-through factor of just 1.10-1.17 at EA 313."},
    {"severity": "info", "text": "The knob screw fact says 'hand upper bound'. It is an upper bound only while the screw head stays seated (friction 0.2 on the cone, assumed). The table note and the handoff Decisions say so; the recorded fact does not."},
    {"severity": "info", "text": "The live CAD files were locked by another process, so I could not re-hash them. The cam hash ff360b5a and Tensioner hash 02bd291f match data/cad_sync/derived.json. The 'unchanged' status of the other parts was not independently checked."}
  ],
  "summary": "Re-ran rejudge.py (outputs identical) and traced the cam, Tensioner, lip, clamp, holder, riser, M4 and screw rows to their source solves and to ea_load.json. By hand: cam 685.6 x 3481/2749 = 868 MPa, M4 shear margin 2.13, cam shot 336.0 x 1415.7/1404.0 = 339 MPa, and 1348.7 N is reproduced at limb E 35.\nAll listed parts have u at both loads with label and geometry date, the M4 mount and card are present, and no test, limit or protected file changed: PASS-WITH-NOTES, mainly for the lip's unstated cos-law band (u up to 1.20)."
}
```
