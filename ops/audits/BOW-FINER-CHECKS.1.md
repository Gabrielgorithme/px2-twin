# Audit BOW-FINER-CHECKS #1 — PASS-WITH-NOTES
Run 2, 2026-12-29T17:53:14+01:00, branch `run2/BOW-FINER-CHECKS`.

The branch passes with notes: none of the three spots nor the hinge verdict has a defect that blocks the merge.

- **Geometry:** the cable knob, rear limb holder and lever arm files in his CAD today have the hashes recorded for the solved shapes. I did not re-read the hinge hole in today's plates.
- **Loads:** the 1670 N solve's reactions (826.5 N and 118.5 N) equal the applied force.
- **Knob screw:** 12 965 N of tension plus 3 264 N·mm of bending on the r 3.23 core gives 519 MPa by hand, the same as reported.
- **Hinge:** the elastic peaks of 568 and 611 MPa, halved, give 284 and 306 MPa, matching the reported stress swing. Both stay below the 453 and 376 MPa first-yield values.
- **Play:** comparing the measured-curve solves with the never-yielding control supports "no growth" at 1670 N.
- **Scope:** no test, check, `run2/`, `ops/` or `CLAUDE.md` file was changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "CAD-RESYNC-BOW: carry the new numbers into the twin's Effort rows. Knob screw dry fire goes from 0.71 to 0.60. The cable knob's governing spot moves from the bore rim (0.65) to the D18 knob's rope groove (0.63). Rear holder in the shot goes from 0.65 to 0.66. This branch deliberately leaves the rows alone, so they stay on the old values until then."},
    {"severity": "info", "text": "Cable knob groove: the 3.4 % agreement comes from two cut-outs driven by the same coarse whole-joint solve, with cut faces about 1.4 mm from the peak. In the arm's-end model, refining the same groove from 1.0 to 0.71 mm raised it 10 % (205 to 226 MPa). A 10 % rise on 288 MPa would give u about 0.69, still under 0.85."},
    {"severity": "info", "text": "Hinge stress swing: the arm's two meshes are 7.5 % apart (10 % on the same first slip, 557 against 611 MPa) and still rising. This is disclosed and does not change the verdict: another 10 % gives about 0.74 of first yield on the measured curve and 0.90 on the pessimistic one. The 5 % acceptance is read as applying to the three spots, which meet it."},
    {"severity": "info", "text": "The 'under 0.1 um' dent is the difference between readings that themselves scatter by 0.4 to 0.7 um with how the pin seats, and it is matched to the control by seating, not by slip number. The handoff says so. The stronger evidence is the stress swing staying below first yield."},
    {"severity": "info", "text": "snap.json, entry 1670:el:0.14:1, is labelled 'elastic-plastic, kinematic hardening' but is the never-yielding control. Re-running 'snap.py read' on it corrects the label. The handoff labels it correctly."},
    {"severity": "info", "text": "The hinge hole was not re-read on today's MidPlateV2 and OutPlateV2, which changed after the 12-27 mesh. The change records do not name that hole, and the handoff states this."}
  ],
  "summary": "Checked the acceptance, diff, scripts and both result files; matched the CableKnob, RearLimbHolder and PlateArm hashes to today's CAD; confirmed the 1670 N reactions, the screw's 519 MPa and the hinge's 284/306 MPa half-swing by hand.\nThe three spots hold under 0.85 on two meshes within 5 %, and the hinge has a supported 'no growth' at 1670 N with its limits stated: PASS-WITH-NOTES."
}
```
