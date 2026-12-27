# Audit HANDLE-MILL-BONES-2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T20:04:44+01:00, branch `run2/HANDLE-MILL-BONES-2`.

I pass the task with notes. I committed one text-only audit fix (40d8fb50, five lines in two files). The background command I started is stopped.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Before the new shape goes into the CAD, solve side_down and side_down_right again on it (bone u 0.470 and 0.473 as drawn), beside the arm_folded and folded-lock cases the builder already lists. The builder had not said these two were skipped. The risk is low: the metal removed carried 48 and 47 MPa there, and side_folded fell from 0.480 to 0.412."},
    {"severity": "follow_up", "text": "The order of work was never replayed move by move. The right half was never judged by the run's cut checker (it did not finish). Before anything is cut, replay both clampings on the final CAD of each half, including the left half's steel screw heads sitting under the skin while the skin is milled."},
    {"severity": "info", "text": "Recorded fact 1 should read 'that no straight cutter reaches from either of the two sides'. On the left half the branch's own hard.json gets into that area from the top edge (+z), partly with a 1 mm cutter, and leaves only 0.1 mm2 hidden. The design choice does not change. I corrected DESIGN.md and the handoff, but the fact in the builder's closing block still has the old wording."},
    {"severity": "info", "text": "The woods have no cutter check in the branch, although the acceptance line covers them. I ran one on their CAD exports: a 4 mm flat cutter reaches the whole underside. On the outside, what a 4 mm ball leaves is at most 0.8 mm deep, which matches the knurl; grip_a cuts that with a 2 mm ball, and the CAD draws it as flat-bottomed grooves."},
    {"severity": "info", "text": "reach.json (18:13) is older than the final new-shape solids (19:08). Run again on the final solids, it gives the same cutters and stick-outs, with 0.5 / 0.4 mm2 covered instead of 0.2 / 0.1, which is grid noise."},
    {"severity": "info", "text": "The solved bones come from grip_a's solids, not the CAD export. In level sections against the new CAD-based solids, the differences are mostly at the toe, hollows, screw holes and outer edge rounds, with none over 1.5 mm2 at the peak-stress spots. The solids have no toe-hollow shift and no tap or bed changes, as the handoff says."},
    {"severity": "info", "text": "The acceptance line asks for hours old against new. The plan gives clampings, tilts and awkward cuts instead, as the spec's later goal section allows ('No detailed hours')."}
  ],
  "summary": "Recomputed the covered area (20.5 / 12.1 mm2 as drawn, about 0 new) and cutter reach on the final solids, checked the woods, compared the solved bones with the CAD-based solids, and read the peaks (243 to 260 MPa) and force balances from the FE cache; the 87 N imbalance is exactly the short link's mid-plane support, as in grip_a.\nPASS-WITH-NOTES: the main results hold and no limit is touched; one 'audit fix:' commit (text only, 5 lines) corrects the 'no cutter reaches' wording and names the two sideways solves that were not repeated."
}
```
