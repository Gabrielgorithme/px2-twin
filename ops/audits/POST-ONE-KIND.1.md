# Audit POST-ONE-KIND #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T21:52:41+01:00, branch `run2/POST-ONE-KIND`.

The answer holds: one kind of upper post and one kind of lower post works, with both pin holes 5.02 to 5.035 at s ±7.50. I found no blockers. I changed nothing on the branch.

- **Strength:** the solved results match the handoff table, and the 1540 N push balances (about 1204 + 336 N, the second from the clamped foot and screw side). Both pins are contacted from the start in the solves where the spacing is off.
- **Shape:** the crown and outline are drawn symmetric in the model, so the hole sizes were the only thing making a post left or right.
- **Fit:** two holes of 5.035 on 5.012 pins leave 0.0115 mm of play each, so 0.023 mm of spacing error, as stated.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "POSTS-SCREWS-CAD / bench sheet: add a way to check the post's pin hole size before a post is accepted. The window 5.02 to 5.035 is only 0.015 wide, while his mill holds about 0.03 to 0.05, and a loaded hole of 5.05 or more takes the mark to 0.096 to 0.141 mm deep, past or at the 0.1 mm Gabriel accepted. The bench steps catch a hole that is too tight (the post does not go on) but nothing catches one that is too big. A trial hole in scrap 6061 and a 5.04 no-go check would do."},
    {"severity": "info", "text": "fit.json's 1.298 mm overlap for the post 'turned half a turn' is an optimiser artefact: the solution has turned the post a further 180 degrees (turn = -31.4/10 rad), back onto its pins, while flat() still treats it as spun. Without that extra turn the overlap is 3.29 mm. The conclusion (blocked) is unchanged and the stated number is on the low side."},
    {"severity": "info", "text": "The 1308 N row of the mark table compares unlike runs: the 5.03 values (0.019 / 0.020 %) come from blocks carrying 560 / 524 N against the correct 584 N, and RETAINER-FLAT itself puts the real value nearer 0.05 %. The growth from 5.03 to 5.04 at a hard shot is therefore overstated. No decision rests on it."},
    {"severity": "info", "text": "5.035 was not solved for the mark; about 0.09 / 0.08 mm is a straight line between 5.03 and 5.04, and the handoff says so. The 5.04 coarse mesh reads 0.107 mm, but its block carries 743 N against 709 N in the global solve, so it reads high."},
    {"severity": "info", "text": "With the spacing 0.02 off, the largest tension is 229 to 234 MPa on the coarse mesh. The handoff judges the dry fire on yield, as the spec asks. Scaled to the 1308 N shot that is about 199 MPa, u about 0.75 on 264 (auditor's estimate), so fatigue is not at risk."}
  ],
  "summary": "Checked the diff, read the quoted stresses and mark depths back from post_results.json and edge_results.json, re-ran the fit calculation for 5.035 holes and the half-turn case, hand-checked the 0.023 mm spacing play, and confirmed the modelled crown is symmetric so nothing else makes a post left or right.\nThe yes to equal holes 5.02 to 5.035 at s +-7.50 is supported (u 0.77 to 0.78 at the mouth, 0.81 with spacing off, mark under 0.1 mm by interpolation) and the CAD size table is complete: pass with notes."
}
```
