# Audit ALLOWABLE-7075 #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T05:16:02+01:00, branch `run2/ALLOWABLE-7075`.

The change holds up: every live 7075-T6 part is now judged at 460 / 338 MPa and nothing blocks the merge. My wider pytest run (bow, riser, trig, dmesh, bolt rail, carriage statics) hit the time limit and I stopped it with no result, so those files rest on my reading of the diff and the orchestrator's merge suite.

**The flagged test edits**
- The tolerance and bound edits in the guard list are the same stress divided by the new allowable. For example, 430 MPa gives a margin of 460/430 = 1.07.
- The old handoffs' margins are still reproduced through `source_allowable`.
- The one test that changed subject is the cam's factor ≥ 1.0 check. It moved to the cam in his CAD, tied by hash, and the bar was not lowered. The old cam stays pinned as a fail at 0.958.
- The handoff says the coordinator approved that move. I found no written approval in `run2/`, only a spec line that takes the 0.955-0.994 figures as the current ones.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Trigger cheek shear-out (trigger_cheek_shear_out, px2_twin/effort/rows.json) is now u 0.967 at N_st 385.4 N (600 N string): 256.6 MPa against 265.4, a hand bound with 3 % reserve and over the 0.85 target. The handoff's next steps give it no task. Re-judge it with a less conservative model or at the real latched band (331-408 N), and add cheek material around the dowel if it stays over 0.85."},
    {"severity": "follow_up", "text": "Three cam dry-fire rows fall under the 1.3 cam margin (ledger row 26): post root 1.21 and lobe 1.26 at EA 270, post lug 1.27 at EA 300. The H1 root was already under and is now 1.17 at EA 270. DRYFIRE-REJUDGE should judge these rows against 1.3 on the cam in the CAD, not only the 190 gr fatigue number."},
    {"severity": "info", "text": "plate_notch_fe.py no longer has the key Sy_B209_plate_min, but docs/cad/CAD-STOW/bridge_fe_verify.py:68 and docs/carriage/MID-BR/mid_br_compare.py:91 still read it, so a re-run of either stops with a KeyError. No Python file imports these two scripts and their recorded results are unaffected."},
    {"severity": "info", "text": "The coordinator's approval of moving the cam's >= 1.0 check is stated in the handoff; I found no written record of it in run2/. I judged the move on its merits: the threshold is unchanged, the new subject is the current CAD cam tied by hash, and the old cam is pinned as a fail."},
    {"severity": "info", "text": "The auditor's wider pytest run (test_fe_bow, test_fe_riser, test_fe_trig, test_fe_dmesh, bolt test_rail, carriage_statics) hit the time limit and was stopped with no result. These files are outside the task's targeted tests, so the merge suite is their check."}
  ],
  "summary": "Checked the diff, 7075 materials against the CAD record, and all 192 vm/u texture pairs (u = vm / allowable, no vm file changed); recomputed the CAD cam by hand: 335.97 x 1404.31 / 1404.00 / 338 = 0.994. The new guard test and both cam factor tests pass (5 tests).\nThe flagged test edits I read follow from the approved allowable, no threshold is lowered, and the crossing rows are listed: PASS-WITH-NOTES."
}
```
