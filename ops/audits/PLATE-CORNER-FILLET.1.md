# Audit PLATE-CORNER-FILLET #1 — PASS-WITH-NOTES
Run 2, 2026-12-21T23:42:42+01:00, branch `run2/PLATE-CORNER-FILLET`.

The work holds up: I found no blocking defect, and the verdict is PASS-WITH-NOTES.

**Geometry:**
- Both current SLDPRT files hash the same as in PLATE-R075-CHECK.
- The STEP volumes match the CAD read-back: 913.00 against 913.03 mm3 on the right plate, and 959.96 against 959.97 mm3 on the left.
- Every filleted STEP is a single solid with the same outer size as its source.

**Stress:**
- I reloaded four of the builder's cached solves and listed the seven highest separate spots in each: left r 0.75, right r 1.2, and the counterbore cases at 0.2 and 0.35 mm.
- The quoted peaks come back exactly: 232, 286, 333 and 271 MPa.
- With both rounds in place, nothing else on the right plate exceeds 253 MPa.
- The left plate's applied load is the correct mirror of the right's.

**Room:** The hand formula for the round's width gives 0.72 mm at the liner face and 0.16 mm at the MidPlateV2 face for r 1.2. That is consistent with the reported gaps of -0.28 and 0.21 mm. In the upright travel only the string rises above z 25 near the corner, so the folded position does govern.

**Screw head bearing:** My estimate is 248.8 × 6.18 / 5.65 = 272 MPa, against the builder's "about 270". The 250 MPa figure is a guideline (ledger #9: "7075 bearing 250 MPa | guideline"), and the handoff states the miss, so it does not block.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Right plate screw seat, before the CAD edit: a 0.35 mm round on the counterbore floor cuts the M2.5 head's bearing ring from d4.18 to d4.1. Bearing pressure at the maximum E40 preload goes from 249 to about 272 MPa, over the 250 MPa guideline (ledger #9). CAR-W's joint closes with only 1.03 margin, so lowering the torque is not a free fix. The CAD task should compare a slightly smaller round (about 0.30 mm keeps a d4.2 flat; u then needs a solve, probably close to 0.85) or a slightly larger counterbore, or record why 272 MPa is accepted. The question to Gabriel does not mention this."},
    {"severity": "follow_up", "text": "Counterbore floor cutter: the 'today' value of 333 MPa (u 0.984) assumes a 0.2 mm corner on the tool; the CAD is sharp, and the card does not say so. Gabriel said 12-21 that 0.75 is the smallest corner radius on his flat end mills, and r 0.75 in a d4.8 recess leaves only a d3.3 flat, too small for the d4.5 screw head. Confirm which tool cuts a 0.35 mm floor round (small ball end mill, for example) before drawing it, and put it in MACHINING_NOTES."},
    {"severity": "follow_up", "text": "The final pair (lane r 1.2 with counterbore round 0.35) was never solved together: the counterbore rows use lane r 1.25. The lane corner sits at u 0.845 against 0.85 with a 0.7 % mesh change, so it has almost no reserve. Re-solve the real CAD export with both rounds after the edit."},
    {"severity": "follow_up", "text": "The r 1.2 round overlaps the uncut IgliCoating liner by 0.28 mm when folded, so the plate edit and the inner right liner cut must be released together. The liner cut and the 0.2 mm filing of the screw head's under-edge are on the picture but not in the written question to Gabriel; include both when it is put to Gabriel."},
    {"severity": "info", "text": "The first pass over every part and the whole travel (room_all.json) is cited in room.py but its output is not committed. An independent check on the twin meshes found only the string above z 25 mm near the corner in the upright travel, so the conclusion stands."},
    {"severity": "info", "text": "room2d.json gives a maximum liner cut depth of 0.58 mm for r 1.2 with 0.3 mm clearance; the handoff, card and machining note say about 0.7 mm. The outline in room2d.json is the one to use."},
    {"severity": "info", "text": "The stress rise at r 1.5 and 2.0 may partly come from how the round ends at the window in the model; the handoff says this was not isolated. It does not affect the choice, since clearance to MidPlateV2 already limits r to about 1.23."}
  ],
  "summary": "Verified SLDPRT hashes, STEP volumes, room by hand formula and twin meshes, mirrored left load, bearing by hand; reloaded four cached solves, whose peaks match with no hidden higher spot on the proposed geometry.\nr 1.2 at u 0.845, counterbore 0.984 today and 0.802 with a 0.35 mm round, left plate 0.687 are supported; no CAD, test or limit changed. PASS-WITH-NOTES, with screw seat, tool and combined re-solve to settle in the CAD task."
}
```
