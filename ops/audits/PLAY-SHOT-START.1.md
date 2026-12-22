# Audit PLAY-SHOT-START #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T02:26:11+01:00, branch `run2/PLAY-SHOT-START`.

The branch passes: every break in the state table now either moves the string or gives the reason and leaves the lever free.

- **States:** I read the full code diff and checked the builder's per-state report against the acceptance lines. The nut, sear and string start on one clock. A break that is refused keeps the nut at 367 N with the lever free, and waits end within 60 s.
- **Test guard flag:** the new `skipif` is the same no-browser guard already used at line 277 of `test_toy_shot.py`. No existing assert, tolerance or test was changed.
- **Clearance:** the report gives the carriage 4.38 mm under the bolt at the 7.0° stop and 1.51 mm at 9.0°. That is 1.43 mm per degree, so contact falls near 10.05°, which agrees with the recorded 10.1°. The stow samples separately put the plate about 25 mm from the string seat near the stop.
- **Slow frames:** four frames of 1 s at 1/400 should give 10 ms of shot, and the report shows 10.1 ms.
- **Not completed:** I tried to re-measure the clearance in a browser for all moving parts and other bolts. It hit my 5-minute limit on a cold server and gave no result. I removed the temporary test file, and the branch is unchanged.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The 9.0 deg clearance is measured on the carriage mesh only, against the drawn 250 gr bolt. The other parts that move with the lever (closer rod, cushions, links) and the other bolt weights are not measured. My own browser check of these timed out on a cold server, so it is neither confirmed nor contradicted. Display only."},
    {"severity": "info", "text": "The 'contact near 10.1 deg' in the recorded fact is not asserted by a test (CLEAR_JS measures 9.0 deg only). It agrees with a straight line through the handoff's 4.38 mm at 7.0 deg and the report's 1.51 mm at 9.0 deg, which gives about 10.05 deg."},
    {"severity": "info", "text": "While a break waits for its pack, the strip chip already reads 'break · shot: 250 gr, replayed', although nothing has been replayed yet. The line beside the trigger correctly says it is loading, and the chip is corrected if the wait fails."},
    {"severity": "info", "text": "Why Gabriel's page drew about one frame a second was not found (the handoff says so). The shot now keeps its time down to one frame per 2 s, so the symptom is cured but not the slow drawing. A string stiffness change just before the break has no test row of its own; by reading, setEa reloads the bolt and takes the tested wait path."}
  ],
  "summary": "Read the full code diff and checked the per-state report against the acceptance lines: every break shoots on one clock or is refused with a reason, string on the nut and lever free; the flagged skipif is the file's existing no-browser guard and no check was weakened.\nHand checks agree (1.43 mm/deg gives contact near 10.05 deg; 4 s at 1/400 = 10 ms against 10.1 reported); my own browser re-measurement timed out without a result. No sim number changed: PASS-WITH-NOTES."
}
```
