# Audit GUIDE-GLUE #1 — PASS-WITH-NOTES
Run 2, 2026-12-26T10:44:31+01:00, branch `run2/GUIDE-GLUE`.

The work holds up: the recommendation, its numbers, the picture and the question are all there, and I found no blocking defect.

- **CAD:** the SHA-256 of BoltGuide and both MidPlateV2 match today's sync record. No other part sits in the enlarged lug, pocket or bar volumes.
- **Loads:** I replayed five of the governing runs and got `loads.json` back. The front lug is judged on the high side: 234 MPa node by node, against 263 reported at worst.
- **Weak point:** the README allows play up to 0.1 mm. My own 30-run replay at 0.10 mm gives u 0.90 at 9 in 10 and yield in 1 run of 30 at the rear lug.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Rear lug relief of BoltGuide, before PLATE-CAD draws it: README 3 says 'play 0.05 mm: keep it under 0.1', but 0.10 was never run. My replay of the 30 closed runs at 0.10 mm gives the rear lug 144 / 250 / 356 MPa (u 0.52 / 0.90 / 1.29), over yield in 1 of 30. His mill holds about 0.03 to 0.05 mm on each of the two heights, so 0.10 mm is likely. Either strengthen the relief first (for example a rounder rear end like the front lug's R2.0, with the bow-wise location done elsewhere), or fit the lug height to the measured pocket and state a play limit that was actually checked."},
    {"severity": "follow_up", "text": "MidPlateV2 round the rear pocket also depends on play, and neither the README nor the handoff says so: loads.json at 0.15 mm gives 268 / 403 / 491 MPa, u 0.88 at 9 in 10 and 1.07 at worst (over 460). They report only the guide's lugs at that play. PLATE-CAD should re-check the plate as well as the guide at the play it finally tolerances."},
    {"severity": "follow_up", "text": "The question to Gabriel leaves out the price and the alternative: with closed pockets the guide only comes out with one inner plate off, while the four screws let it lift out. Put both in the text sent with the picture, so he chooses knowingly."},
    {"severity": "info", "text": "The rear relief governs at u 0.80, but no second density was run aimed at it: guide_bend's refinement (+0.3 %) was at the front lug. The peak is on a smooth R0.6 relief and does not change with the 0.2 mm edge mask. PLATE-CAD's check on the final CAD should refine there."},
    {"severity": "info", "text": "The two-density results (1.6 % on the plate, 22 to 32 % on sharp edges) and today's open-pocket 638 MPa are real, but only in the FE cache (result.json of f2f787ae3b246157, 7b30ce6f7ee819d7, 7f84b6499b65a3c5), not in fe.json as the handoff's source column suggests."},
    {"severity": "info", "text": "The front lug figure adds the bending peak and the lug-force peak at different places, so it is on the high side: node by node, draw 21 (the worst) gives 234 MPa instead of 263. The 0.2 mm edge mask does not hide a governing peak in the five draws checked."},
    {"severity": "info", "text": "The glue verdict is elastic with sudden letting-go. A fresh tough epoxy that yields could hold longer than the 15 of 30 shown. The README says this, and the derated strength, the strain needed and the difficulty of removal still support not relying on glue."},
    {"severity": "info", "text": "shapes.py defaults to the B-rep files in another worktree's scratch (C:/PX2work/wt2/w5/scratch/gh). They should be regenerated from the export before PLATE-CAD reuses the script."}
  ],
  "summary": "Checked the diff, CAD hashes against the sync record, plate heights and part collisions in the new volumes, and FE cache convergence and equilibrium; replayed 5 governing dry fires (loads.json reproduced) and all 30 at 0.10 mm play.\nClosed pockets against four screws is supported, with numbers, one picture and one question. The play limit needs tightening or a stronger rear relief before CAD. PASS-WITH-NOTES."
}
```
