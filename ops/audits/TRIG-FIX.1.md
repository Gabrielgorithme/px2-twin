# Audit TRIG-FIX #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T04:51:22+01:00, branch `run2/TRIG-FIX`.

The round-2 verdict is **PASS-WITH-NOTES**: nothing blocks, and one wording note from round 1 is still open.

- **Since round 1:** commit `94b6d2cb` adds one line to `px2_twin/core/drift.py` at line 1220. It records the sear-trigger friction coefficient (`latch.mu_st`) as an assumed value rather than a CAD value.
- **Is the new line correct?** Yes. The field exists in `px2_twin/core/schema.py:181` and defaults to `None`. The new line describes it correctly. `tests/test_drift.py` passed in full (127 tests).
- **Protected files:** no file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed against `main`.
- **Round-1 blockers:** none. The round-1 note is still there. Decision 3 in the handoff (`docs/handoffs/TRIG-FIX.md`, line 150) still says "(and of the 12 `closing` rows)". That reads as 7 of 12, but the closing table has 6 of 12 under 15 N. It's a side comment about the legacy model, which isn't judged, so no part, number or pass/fail changes.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Still open from round 1: handoff Decision 3 '(and of the 12 `closing` rows)' implies 7 of 12; trigfix_tables.json closing has 6 of 12 legacy rows under 15 N (12.79-14.35 N). Correct the parenthetical; no part or pass/fail is affected."
  ],
  "summary": "Round 2: the only change since round 1 records LatchSpec.mu_st as assumed (not CAD) in the drift field map; checked it against schema.py and ran tests/test_drift.py (all passed); no protected path changed against main. No blockers; the round-1 closing-row count note is still open."
}
```
