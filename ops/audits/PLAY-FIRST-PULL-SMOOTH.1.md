# Audit PLAY-FIRST-PULL-SMOOTH #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T14:21:42+01:00, branch `run2/PLAY-FIRST-PULL-SMOOTH`.

I checked the work and found nothing that blocks the merge.

- **Not confirmed:** my run of `test_toy_fe.py` and `test_fe_tex.py` hit the 5-minute pytest limit with no result. The PC was also running the orchestrator's own suite. I stopped the browser it left behind.
- **Skip flag:** the flagged `skipif` is the usual "no Edge/Chrome" guard on a newly added test, so no check is weakened.
- **Cleanup:** the branch is unchanged. I left three small check files in `scratch/aud`, which git ignores.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The 50 ms target is met with little room. Final batch: 0 of 6 pages over, worst 49.9 ms (42.5 ms for page scripts). The batch before, which the handoff says ran the same page code, had 2 of 6 pages with one frame over (88.2 and 59.6 ms). The handoff and the recorded fact both say so. Blaming the browser's memory clean-up for those two frames is labelled likely, not shown."},
    {"severity": "info", "text": "test_toy_fe.py, test_fe_tex.py, test_toy_2d.py and test_toy_perf.py cover code changed here (float FE flags, delayed closed-mesh cull, shared material per part, 2D windows up to one frame late) and were not run by the builder. My run of the first two hit the 5 minute limit with no result, with another suite running on the PC. The merge suite is their first full check; test_play_frame_counters runs only in the nightly."},
    {"severity": "info", "text": "The skipif flagged in test_toy_loads.py is the no-browser guard on the newly added test. No existing assert, tolerance or skip was changed in the test diff."},
    {"severity": "info", "text": "The handoff's 'longest single loading task 13.8 ms' varies by run: the latest audit_out/toy_first_pull.json shows 34.2 ms, a browser memory clean-up task with no page script. It is still under the test's 50 ms limit."}
  ],
  "summary": "Read the whole diff and matched the handoff's old and new frame times to the raw probe files (old 180/181/198 ms with 7/9/32 frames over; final six pages 39.4 to 49.9 ms with none over). By reading the code, the sliced triangle order, closed-mesh check, basis texture and worker copy do the same arithmetic as before, and the new test compares the moving textures with the files and the graphics card bit for bit.\nNo protected file touched and no check weakened; my own pytest run of two neighbouring files timed out without a result. Verdict: pass with notes."
}
```
