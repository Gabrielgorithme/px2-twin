# Audit TWIN-RANGES #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T15:20:10+01:00, branch `run2/TWIN-RANGES`.

I confirmed the ranges by hand and found no blocker. I made one text fix to the how-to page and left two follow-ups.

- **Test guard flag:** the `pytest.skip("no Edge/Chrome")` is in a new browser test that only skips when no browser is installed. It ran and passed here, so no check was weakened. The changed gauge text in `test_toy_trigger.py` is what spec step 6 asks for.
- **One gap in the feature:** a draw-force reading past about 103 mm shows on the curve, but its note gives no difference from the page's value. I committed a how-to line saying so.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "px2_twin/web/3d/ranges.js curveAt() uses only the page's 'draw' phase, which ends at 103.3 mm of draw; the plotted curve also uses the 'latch' phase. A draw_force reading from there to full draw (140.6 mm), including the latch force itself, gets its dot but no difference from the page, silently. The browser test's own 120 mm example shows this and nothing asserts it. Action: include the 'latch' phase up to the first bracket on the way out (it comes back over the same draw lengths after over-travel). State which curve is compared: at 140.5 mm the page's hook curve reads about 382 N, against 369 N held by the nut. Assert the 120 mm difference, then remove the caveat added to docs/twin/HOWTO.md."},
    {"severity": "follow_up", "text": "Row 31, 'More than 11 J at the bolt | real limit (goal)': the 190 gr design bolt's likely energy is 11.4 J with a low end of 10.0 J (assumed bands), so the goal is only somewhat more likely than not to be met. The largest contributor is the losses the shot model leaves out (-1.8 to -0.3 J, assumed). Action: chronograph two bolt weights on the first shots and put the readings in data/twin/measured_points.json before relying on 11 J at 190 gr. 250 gr has a likely 12.3 J and a low end of 11.1 J."},
    {"severity": "info", "text": "The handoff says no other limit is crossed. The 154 gr bolt's likely energy is 10.6 J, also under 11 J. It is in the handoff's table and 154 gr is not the design case, so this is not a breach."},
    {"severity": "info", "text": "The limb E 33 GPa and t 5.05 mm runs use limb-root table points filled from neighbours, which is disclosed. Their latch force changes (-20.9 N against +20.8 N for E, +11.9 N against -11.6 N for t) match F ~ E*t^3, so the fill does not matter to the ranges."},
    {"severity": "info", "text": "The run's targeted tests held only test_line_endings.py. I ran tests/test_twin_ranges.py (15 passed) and px2_twin/web/3d/test_ranges.py (1 passed, in a real browser). The flagged skip applies only when no browser is installed. test_toy_trigger.py was not re-run."}
  ],
  "summary": "Checked by hand the root-sum-square ranges for latch force (328 N low end) and 190 gr energy (11.4 J, 10.0 J low end), the E and t^3 scaling, the stretch and loss inputs against their source files, and the three recorded facts; ran both new test files, all pass, and no simulator file or nominal value changed.\nPASS with notes; one 'audit fix:' commit (746c92c6, text only) makes docs/twin/HOWTO.md say that a draw reading past about 103 mm gets no difference yet."
}
```
