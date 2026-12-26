# Audit HANDLE-DESIGN-5 #1 — PASS-WITH-NOTES
Run 2, 2026-12-26T09:18:32+01:00, branch `run2/HANDLE-DESIGN-5`.

The round 1 blocker is resolved, and I found nothing new that blocks.

- **Retention:** pins A0 and A are now bonded in the short link. That link has 0.2 mm of room on each side, so the pins stay in both ways over the whole swing.
- **Check of the numbers:** I re-ran `pins()` from `check.py` and the output matches `numbers.json` exactly. My own estimate for A0 gives u 0.30 in cocking and 0.59 in the knock, both greased. Pin B gives 0.82.
- **Glue value:** the 2.4 MPa comes from the shopping list's derating of Loctite 641. It is labelled assumed.
- **Scope:** only text, the new check and its results changed since round 1. No solid changed and no protected file was touched. I did not re-run the rest of `check.py`, because its mesh files are not in the worktree.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Pins B and B0 (HANDLE-DESIGN-5, DESIGN.md 'What keeps the pins in' and 'Making it'): extend the 400 N push test and the regular look at the pin ends to these two pins, or give the long links a positive stop when the CAD is made. Why: with no screw heads, their glue is what holds the two outer long links on. Pin B has the highest glue use (u 0.82 greased, 1.37 dry in the assumed 400 N knock, hand calc., upper bound), yet the written test and inspection cover only A0 and A."},
    {"severity": "info", "text": "The clearance between a bonded A0 or A pin end and the long link is exactly 0.0 mm at worst (9.2 against 9.2) and depends on dowels of 18.0 mm or less. DESIGN.md says to grind longer ones. A CAD pocket or a slightly shorter pin would remove the dependence."},
    {"severity": "info", "text": "The 2.4 MPa glue value was first derived for DP460 epoxy in TRIG-GLUE and carried over to Loctite 641 in SHOPPING_LIST S10. It is 0.37 of 641's 6.5 MPa data sheet minimum. It is labelled assumed, and at u 0.30 greased in cocking the A0 and A conclusion would hold even at half that value."}
  ],
  "summary": "Round 1 blocker resolved: A0 and A are bonded in the short link (0.2 mm side room, retained both ways through the swing), the false claim is corrected in DESIGN.md, links.py and the handoff, and a retention check over the motion is added. I re-ran pins() (identical to numbers.json), hand-checked glue u 0.30 / 0.59 for A0 and 0.82 for B, and traced the 2.4 MPa; no solid or protected file changed. Verdict: pass with notes."
}
```
