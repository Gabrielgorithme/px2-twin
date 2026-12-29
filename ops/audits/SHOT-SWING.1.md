# Audit SHOT-SWING #1 — PASS-WITH-NOTES
Run 2, 2026-12-29T23:37:21+01:00, branch `run2/SHOT-SWING`.

The work holds up, and I found no blockers.

- **Post fatigue:** my own cycle count on the saved histories matches the builder's to 0.05 N. The counted margin is 1.40 at 190 gr and 1.26 for 154 to 158 gr.
- **Crowd loads:** recomputed from `runs.json`, they match the recorded facts: string 936 N, limb end 4082 / 4353 N, axle 4674 / 4762 N. Re-running shot `190 02` gave identical peaks.
- **Hand check:** 0.2441 MPa/N × 936 N = 229 MPa, so 338 / 229 = 1.48.
- **Flagged test edits:** all five follow from loads that went up (string 880 to 940 N, limb end 3920 to 4080 N). The 1.3 limit is untouched, and the tests gained a check that neither load drops below the older studies' value.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Rule 28 in run2/lock/0_rules_and_sources.md still says limb end 3920 N, while the Effort table now judges at 4080 N. The coordinator should apply the handoff's proposed text, so the next dry-fire study does not start from the old load."},
    {"severity": "follow_up", "text": "Limb posts in a dry fire: read the push on the posts swing by swing. SHOT-SWING only scaled their u with the limb end's load (upper post 0.77 -> 0.80, 0.86 in the highest run) and says the push was not read. The posts' dry load case is itself a second-swing case (limb_root_solve.py, 12.27 ms), and the highest limb-end load, 4353 N, also comes in the second swing. A push growing about 10 % instead of 4 % would take the upper post to the 0.85 target."},
    {"severity": "info", "text": "The 190 gr nine-in-ten load of 936 N is known only to 798-967 N (5 to 95 % resampling of 30 runs), so the 1.48 margin is about 1.43 to 1.73. It clears 1.3 throughout."},
    {"severity": "info", "text": "For 154 to 158 gr, the recorded 1.26 with all pulls counted is not the lowest figure: the hardest bow's average shot gives 1.24 (load.json, margin_hardest_bow_average_shot). Gabriel's lightest bolt is 190 gr (12-17), so nothing changes."},
    {"severity": "info", "text": "Two of the 30 dry fires lose their energy balance and stop at about 24 and 25 ms, after the second swing. 'All swings' therefore covers 28 full 60 ms runs plus two cut ones; the README says so."},
    {"severity": "info", "text": "Flagged test edits checked: each pin moves because a load rose (string 880 -> 940 N, limb end 3920 -> 4080 N). No limit or tolerance was loosened, the 1.3 assertion stays, and the riser's 0.81 is newly pinned."}
  ],
  "summary": "Verified: crowd statistics recomputed from runs.json, an independent rainflow and Miner count on the saved 190 gr and light histories (margins 1.40 and 1.26, within 0.05 N per run), one shot re-run with identical peaks, a hand check of 1.48, and the five flagged test edits.\nThe post passes 1.3 at 190, 250 and 400 gr, and the dry-fire limb end and axle loads over all swings are supported and labelled simulated: PASS-WITH-NOTES, no blockers."
}
```
