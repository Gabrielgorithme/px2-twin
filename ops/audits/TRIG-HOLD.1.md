# Audit TRIG-HOLD #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T18:44:55+01:00, branch `run2/TRIG-HOLD`.

I checked the merge: the TRIG-STOPS bench-sheet changes and the set point both survived, and the set-point numbers match the JSON. Writing the verdict now.

**Verdict: PASS-WITH-NOTES.** Nothing in this branch would give a wrong part, a wrong number or an unsafe mechanism.

**The R6 rule change**
- In `px2_twin/sims/latch_contact/sim.py`, R6 now only checks hold ≤ −2°. The FAIL condition is unchanged: a held position above 0 or a missed capture still fails. The sim version goes to 2.6.0.
- `docs/trigger_chk1/chk1.py` drops the −5° end in the same way.
- No test or reference file depended on the −5° end, so no check was weakened.
- No CAD files changed and none of the read-only files did either: the branch diff against main touches 6 files only.

**The set point (rest −0.33°, bush marks 12° down)**
- 1.585 × sin 12° = 0.33°, which matches the rest the sheet gives.
- Hold slope: −4.50 + 2.3 × 0.33 = −5.26°, the same as the twin.
- Test 1 finger travel: 26 × sin 3.1° = 1.41 mm and 32 × sin 3.7° = 2.07 mm, which matches "1.4–2.1 mm".
- Every set-point row in `docs/trig_hold/hold_twin.json` passes at 517/600 N across the 8 Monte Carlo samples:
  - creep (break) 3.08–3.76°, inside 2–4°
  - pull 16.6–33.3 N, inside 15–45 N
  - hold −5.08 to −5.55°
  - worst held position at 331 N μ 0.30: −0.41°, against −0.05° at today's nominal. The self-return margin is better.

**The merge (handoff decision 7)**
Decision 7 says no re-run is needed because the design S sear spring fits the twin's spring band. That holds: TRIG-STOPS gives a latch closing of 38.3–43.1 N·mm, inside the 36.5–44.7 N·mm band this task's twin used.

**Notes for Gabriel**
- **Creep at the bow's real load goes over 4°.** At 331 N μ 0.30 it rises from 3.95° to 4.28°, and to 4.46° with tolerances. Decision 1 judges creep at 517/600 N only. The 4° limit is about feel, not safety, and the bench sheet shows it, but this trade-off should be in front of Gabriel.
- **The creep margin at the set point is thin.** The worst case at 517 N is 3.76° in the 8 pivot-tolerance samples, and the earlier audit estimated 3.90–3.95° with face/dowel tolerances added. Bench test 5's break gate (≤ 4°) is what catches it.
- **Older files keep old verdicts.** `hw_twin.json` and `review_twin.json` still hold the two-sided R6 results; only the TRIG-HOLD handoff's section 1 table re-judges those rows with the new rule.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "At the bow's real 331 N mu 0.30 the creep at the set point is 4.28 deg (4.46 deg with tolerances), over the 4 deg feel limit, because Decision 1 judges pull and creep at 517/600 N only. It is a feel limit, not a safety one, and the bench sheet shows it; make sure Gabriel sees the trade-off.",
    "The creep margin at the set point is thin: worst 3.76 deg at 517 N mu 0.30 in the 8 pivot-tolerance samples, and the earlier audit estimated 3.90-3.95 deg with face/dowel tolerances added. Bench test 5's break gate (<= 4 deg, back off 7 deg) is the real guard.",
    "hw_twin.json and review_twin.json keep their old two-sided R6 verdicts; only the TRIG-HOLD handoff's section 1 table re-judges those rows. Later readers should use that table.",
    "The handoff's merge decision 7 checks out: design S's latch closing (38.3-43.1 N mm, TRIG-STOPS) is inside the 36.5-44.7 N mm band the twin used, so no re-run is needed."
  ],
  "summary": "Checked the R6 one-sided change in sim.py and chk1.py (FAIL logic unchanged, no test pinned -5 deg), the merge resolution of the bench sheet, every set-point row in hold_twin.json (Monte Carlo break 3.08-3.76 deg, pull 16.6-33.3 N, worst held -0.41 deg), and by hand the rest from bush angle, the hold slope and test 1's travel; all match. PASS-WITH-NOTES."
}
```
