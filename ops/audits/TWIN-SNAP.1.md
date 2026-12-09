# Audit TWIN-SNAP #1 — PASS-WITH-NOTES
Run 2, 2026-12-08T21:08:03+01:00, branch `run2/TWIN-SNAP`.

The branch passes with notes. I re-ran the checker myself and it reproduces the handoff's after-summary exactly: 0 of 97 samples fail, no contact jump, no penetration, no deviation fail.

- **Margins against the stated thresholds:** worst contact step is 0.207 of 0.5 mm, worst gap −0.040 of −0.10 mm, worst deviation 0.183 of 0.25 mm. The theory and the drawing both hand the string to the nut at sample 132, at x −183.124.
- **Before the fix,** the nut took the string at sample 127, while the carriage's seat was still 1.8 mm behind the nut's seat.
- **Hand check:** latch_contact's latched x −182.863 against the CAD nut contact −183.088 gives the stated 0.225 mm. The drawn rest in the nut is 0.114 mm from the CAD contact, under the 0.183 headline.
- **Tests:** `tests/test_twin_motion_check.py` passes (8). No file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **Scope:** the change is opt-in (smooth layer only), and the decisions follow the spec. Decision 5 reports the seat-function mismatch on the CAR-W carriage rather than patching the drawing, as the spec asks.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "p2_pick still opens on mesh px2_2026-12-04 by default (meshes/index.json). There the hand-over check gives 41 deviation fails in the draw phase (pre-CAR-W notch z 24.70 vs 25.50). The default viewer run passes only once FE-EXPORT/TWIN-EXP2 points p2_pick at px2_2026-12-07_final; the handoff says so.",
    "Fact 1 wording: 'within 0.183 mm of the CAD rest point' — 0.183 mm is the worst deviation over the whole window (sample 91, carriage seat during the draw). The rest point in the nut is 0.114 mm. Better worded as 'of the CAD contact'.",
    "The theoretical contact search window depends on the drawn x (x0-2.5..x0+6 mm), so a drawing off by more than 6 mm shows as 'theory None' (still a fail) rather than as a numeric deviation.",
    "Decision 5 (|y| 10 sliders kink vs CAR-W tooth at |y| 3.9-5.9) is an open item for STR-SEAT/the sims' carriage kink; it is reported, not patched, as the spec asks."
  ],
  "summary": "Re-ran tools/twin_motion_check.py on mesh px2_2026-12-07_final (250 gr): reproduced 0/97 fails, hand-over at sample 132 for both theory and drawing, margins 0.207/0.5, -0.040/-0.10, 0.183/0.25 mm; hand-checked the 0.225 mm latch_contact offset; new tests pass; diff limited to the smooth layer and the checker; no protected files touched. PASS-WITH-NOTES."
}
```
