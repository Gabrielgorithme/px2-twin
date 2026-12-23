# Audit PLAY-DECOCK #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T13:52:33+01:00, branch `run2/PLAY-DECOCK`.

I found nothing that blocks this merge.

- **Tests:** the branch's own new tests, `test_decock.py` and `test_toy_decock.py`, all pass when I run them. That covers the at-rest and no-shot checks, the 1 % energy limit and the unchanged shot path.
- **Friction balance:** I re-solved the nut and sear balance on the builder's contact points, with my own friction directions and pivot loads. I get a nut peak of 101.6 N against the recorded 103 N, and a hang friction of about 0.227 against 0.23.
- **Hand force:** the cocking pack's own returning-force table peaks at 56.9 N, against 56.8 N recorded.
- **Skip flag:** it only skips the new browser test when no Edge or Chrome is installed. It weakens no existing check.
- **Protected files:** nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The task's targeted test list leaves out its own new tests, px2_twin/decock/test_decock.py and px2_twin/web/3d/test_toy_decock.py. I ran both at audit: 3 passed and 1 passed. The skipif is only for a PC without Edge or Chrome, on a new test; no existing check is weakened."},
    {"severity": "info", "text": "The hang friction of 0.23 is for nominal geometry. The older sear's 300-build study put the worst build about 0.04 lower, so roughly 0.19 if that carries over, still above the 0.15 assumed for grease. The slow-release check in docs/trigger_hw/bench_sheet.md step 11 already covers this per build."},
    {"severity": "info", "text": "The 56.8 N hand force is not stored or asserted in test_toy_decock.py, which only checks it is below 120 N. The value is in the handoff, and the cocking pack's return_hand_N peak of 56.9 N supports it."}
  ],
  "summary": "Re-solved the nut and sear friction balance with my own friction directions and pivot loads on the builder's contact points (peak 101.6 N vs 103 N, hang friction about 0.227 vs 0.23), checked the hand force against the cocking pack (56.9 vs 56.8 N), and read the Play ledger and diff.\nRan the branch's new Python and browser tests: all pass, covering rest without a shot, energy within 1 % and the shot path. PASS-WITH-NOTES, info notes only."
}
```
