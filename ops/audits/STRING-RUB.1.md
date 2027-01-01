# Audit STRING-RUB #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T04:01:29+01:00, branch `run2/STRING-RUB`.

The work passes. All ten groups reproduce with the depths and causes the builder gave, and the cable fix holds in every past-brace sample I checked.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Twin drawing, string through the nut at the trigger break: in the answer the 3D view plays, the string is drawn up to 1.70 mm inside NutV2 (release 1.695 mm, launch 1.163 mm, samples 207-219 of 382), because the drawing jumps from the string bent round the jaws to a straight V. The handoff leaves it open as not small. Queue a drawing task for the timeline and Play that keeps the string round the jaws until the nut has opened about 30 deg, so that a real nut contact at release could be told apart from this fault."},
    {"severity": "info", "text": "The recorded cable fact's 0.014 mm is the depth at the furthest past-brace sample only. Over the other past-brace segments string_clearance gives up to 0.021 mm (raw, after the shot), 0.023 mm (launch group) and 0.024 mm (ring-down group), the same groove-floor touch as at rest. The difference is far below the precision rule and changes nothing."},
    {"severity": "info", "text": "results.json covers the slider teeth only in the close and pull-away segments, and the cable's distance from its disc only in launch and after-shot. My run over all 382 samples of the played answer lists no string-to-slider group, and the cable end is at R 10.621 mm in the ring-down too, so both facts hold more widely than the file shows."},
    {"severity": "info", "text": "A comment in docs/string_rub/causes.py says it also covers the bolt guide in the ring-down, but it writes no such row. The handoff's 1.29 mm comes from string_clearance.py, which gives 1.290 mm in my run. STRING-FRONT's record does hold the guide u 0.44 and the plates' rear pocket u 0.69 quoted with it."}
  ],
  "summary": "Rebuilt the raw (121) and played (382) answers and re-ran string_clearance: the ten raw groups reproduce, the slider-teeth groups are gone in the played answer, and the cable end is on R 10.621 mm and tangent, left and right, in all 43 played past-brace samples, with its force point within 0.012 mm of the brace point. Tolerance still 0.02 mm, no protected file touched, test_cycle_contract 34 passed 1 skipped, the Play arrow test passed; Play's radius was read from the builder's saved output, not re-run. PASS-WITH-NOTES."
}
```
