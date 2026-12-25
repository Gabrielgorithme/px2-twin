# Audit EFFORT-EYE-AXLE #1 — PASS-WITH-NOTES
Run 2, 2026-12-25T14:12:26+01:00, branch `run2/EFFORT-EYE-AXLE`.

The branch passes: all three acceptance points hold. I found nothing that would make a wrong part or number.

- **Eye strengths:** 4777 N and 3091 N match `data/string_spec.json`, SHOT-CORD's table and DRYFIRE-SETTLE's table. By hand, 5050 / 4777 = 1.06 and 1520 / 4777 = 0.32 for the cable. The string gives 2630 / 3091 = 0.85 and 880 / 3091 = 0.28.
- **Axle fatigue row:** the solved moment of 11143 N·mm on a 6 mm round pin gives 525.5 MPa at 1814.5 N. Scaled to 2020 N that is 585 MPa, or u 0.62 on 951.6 MPa. The row answers only for bolt shots; a dry fire stays on yield at 0.56.
- **Test guard flag:** both allowables became stricter. The new assert ties them to DRYFIRE-SETTLE's table, the skip is gone, and the 0.5 % and 3 % bounds are unchanged. This is not a weakened check.
- **Protected files:** nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.

**Tests I ran:** `test_effort_timeline.py` (4 passed) and `test_rows_hand.py` (147 passed). My second batch hit its 280 s limit, so `test_twinchk.py`, `test_twin_consistency.py`, `test_toy_loads.py` and the web `test_effort.py` have no result from me. A text search of those four found no pin on the old values.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "Test guard flag checked: the changed allowables are stricter (7200 to 4777 N, 6000 to 3091 N) and are now tied to docs/dryfire/settle/parts.json; the skip is removed and the 0.5 % / 3 % bounds are unchanged. Not a weakened check."},
    {"severity": "info", "text": "No auditor result for test_twinchk.py, tests/test_twin_consistency.py, web/3d/test_toy_loads.py and web/3d/test_effort.py: the batch hit its 280 s limit on a busy PC after test_rows_hand.py passed. A text search found no pin on the old values in them; the merge suite is their check. The builder's nightly browser self-test also has no result, as the handoff says."}
  ],
  "summary": "Checked the eye strengths against string_spec.json and the SHOT-CORD and DRYFIRE-SETTLE tables, recomputed all u values by hand and through design_case() (cable 0.32 / 1.06, string 0.28 / 0.85, axle 0.62 / 0.56), and confirmed the axle's 526 MPa from M/W on a 6 mm pin.\nThe skip is gone, no check is weakened, no protected file is touched; test_effort_timeline.py (4) and test_rows_hand.py (147) pass. PASS-WITH-NOTES, info only."
}
```
