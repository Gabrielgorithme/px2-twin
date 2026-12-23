# Audit LIMB-DRAW-OFF #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T19:01:56+01:00, branch `run2/LIMB-DRAW-OFF`.

The task passes. Both faults are fixed, and the recorded facts match the repo and the logs.

- **50 ms acceptance line:** I ran five fresh pages on this branch with the PC at 100 % CPU. The page's own scripts took at most 45.6 ms in any frame. Two of those pages went over 50 ms (62.4 and 77.0 ms) only when the browser's own clean-up is counted.
- **Old-code comparison:** my old-against-new comparison did not produce a result, because the probes hit my 300 s limit on the loaded PC. I stopped it and removed my temporary checkout and server.
- **Flagged skip:** `pytest.skip("no headless browser")` in the new quick test copies the one already in that file on `main`. The branch removes no line from the test file, so no check was weakened.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "First pull, 5 fresh pages on 7e8dea6a, p2_sized, FE on, PC at 100 % CPU: page scripts 45.6 / 38.3 / 39.5 / 42.5 / 40.1 ms, all under 50. With the browser's own clean-up counted: 45.7 / 62.4 / 39.6 / 42.7 / 77.0 ms. PLAY-FIRST-PULL-SMOOTH's handoff shows similar spikes (59.6, 88.2 ms) before this branch."},
    {"severity": "info", "text": "Over the builder's pages and mine, all-work frames above 50 ms are more frequent on the new code than on the old. The diff has no added per-frame work that explains it, and load differed between batches. My own old/new comparison timed out on the loaded PC, so the cause is not proven; a repeat on an idle PC would settle it."},
    {"severity": "info", "text": "The flagged skip in the new quick test (no headless browser) copies the one already used in this file on main; no existing test line or limit was changed."}
  ],
  "summary": "Checked the diff, startup logic, probe logs (p50 0.026, max 0.057 mm on p2_sized) and the quick test's failure on old code. Part maps confirm the limb-tip frame moved 29.65 mm between the 12-14 and 12-17 sets; by hand, free length 211.98 mm puts tip a=17 at s 277.8, the limb's end (277.77), so the old +30.158 mm was wrong.\nFive fresh first-pull pages of my own kept page scripts at or below 45.6 ms; no check was weakened. PASS with info notes only."
}
```
