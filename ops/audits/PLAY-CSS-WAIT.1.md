# Audit PLAY-CSS-WAIT #1 — PASS-WITH-NOTES
Run 2, 2026-12-25T20:06:06+01:00, branch `run2/PLAY-CSS-WAIT`.

I checked the diff, the acceptance lines and the two causes the builder claims, and I'm passing it with notes. I did not re-run the tests, as instructed.

- **Hint too wide:** the old code added `toy.css` immediately before measuring the hint. An unstyled hint is a full-width block, which is the 1600 px seen in the failure. The new wait is limited to 5 s, and it also ends if the file fails to load. The style sheet is still removed when Play is left.
- **Look test:** the race is real in the code. `a.js` checks the ready flags every 50 ms, while `bootLook` applies the saved choices every 100 ms. The added wait is at most 10 s, runs only with `?lookcheck=2`, and still fails if the choices are never applied. `wsReady` is set to `"1"`, so the wait's end condition `true|1` can be reached.
- **Flagged `skipif`:** it is on the new test only and uses the same "no browser" guard as the other browser tests in that file. No existing check was weakened.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The builder completed 4 of the 5 repeat rounds asked for (all green, stated openly in the handoff). The fifth is the orchestrator's targeted run, reported as passed. The phone-size self-test is nightly and was not run by the builder."},
    {"severity": "info", "text": "The flagged skipif is on the new test only and is the same no-browser guard the file's other browser tests use. No existing assert, limit or skip changed."}
  ],
  "summary": "Read the full diff and traced both causes in the code: Play measured its hint right after adding toy.css, and the look check's 50 ms poll could beat bootLook's 100 ms poll. Both waits are bounded (5 s and 10 s), and choices that are never applied still fail.\nBy hand: an unstyled hint is a full-width block, matching the 1600 px failure, so the late-sheet test is red on the old code. No protected file touched, no check weakened; tests not re-run, as instructed. Pass with info notes."
}
```
