# Audit PLAY-CONTACT-FREEZE #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T03:03:50+01:00, branch `run2/PLAY-CONTACT-FREEZE`.

The first carriage-string contact no longer freezes the page, so this passes, with two follow-ups and four info notes.

- **Contact frame, my own runs:** I re-ran the builder's probe three times from fresh pages with a working worker. All 9 contacts were at 24-55 ms by the clock. The no-module-worker case did not finish because my own timeout cut it.
- **Old behaviour:** the builder's logs show 6300-10231 ms in one frame, and the new test fails on the old code at 7267 ms.
- **`test_toy_fe.py`:** the handoff said this was not run, so I ran it. All 5 tests pass.
- **Candidates:** the sliced path visits vertices in the same rising order and uses the same code as before, so the result does not depend on the slice size. The test compares lines and peaks to the bit.
- **Skipif flag:** it is the usual "no browser installed" guard, already used by `test_toy_fe.py`. No check is weakened.
- **My fix:** I committed one comment correction (`5f4eccd2`) in `fe_cand.js`, which named a test file that does not exist.
- **Clean-up:** my timeout left a headless Edge open; I closed it by process id.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "px2_twin/web/3d/toy/fe_cand.js _start: posting the second moving record to the worker copies its data on the main thread in one go. In 2 of my 3 fresh-page probe runs this gave frames of 107 ms (postMessage 81 ms) and 346 ms (postMessage 301 ms), 3 to 4.5 s after the pull started. A first contact landing in that frame would still hitch. The handoff does not list it. Copy or transfer the buffers in chunks across tasks, or have the worker fetch the files itself."},
    {"severity": "follow_up", "text": "px2_twin/web/3d/fe_stress.js feClosed (closed-mesh check when an FE field first lands in Play) blocks the main thread for about 80 to 100 ms per field, in frames of 140 to 200 ms in my runs (the builder saw up to 520 ms). Precompute it or move it off the main thread, since Gabriel sees it as a stutter during the first pull."},
    {"severity": "info", "text": "The recorded 25-84 ms is the page's own work, not the frame length. By the clock, two of the builder's final runs were over 100 ms near the contact: 519 ms (459 idle) and 166 ms (78 idle). Similar idle stalls occur with FE colours off and before the change. My 9 contacts with a working worker were all 24-55 ms by the clock. The figure excludes the emulated 4x slower CPU case (236 ms, 232 ms of it work, median frame 105 ms)."},
    {"severity": "info", "text": "test_first_contact_does_not_freeze compares min(clock, CPU time) of toy.frame() only. It catches the candidate build (7267 ms on the old code), but not a stall outside that call, such as the worker postMessage or feClosed on landing. The handoff discloses this."},
    {"severity": "info", "text": "If a plate's moving-lines files never load (6 retries over about 30 s), its peak reads 'being prepared' for good, with no failure wording."},
    {"severity": "info", "text": "The skipif flagged in test_toy_loads.py is the standard no-browser guard used by the other headless tests, not a weakened check. test_toy_fe.py, which the builder had not run, passes (5 passed, 218 s)."}
  ],
  "summary": "Checked the diff, before/after logs and the chunk-independence of the candidates; ran test_toy_fe.py (5 passed) and re-ran the contact probe 3 times (9 contacts with a working worker, 24-55 ms by the clock; no-module-worker case not completed, cut by my timeout). The 6-10 s main-thread build is gone from Play and the bit-identity test is sound.\nPASS-WITH-NOTES. One audit fix committed (5f4eccd2): a comment in fe_cand.js named a non-existent test file."
}
```
