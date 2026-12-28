# Audit SOLVE-HOST #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T11:35:48+01:00, branch `run2/SOLVE-HOST`.

I found no blockers: the branch meets its acceptance line. The runner's half still has to be landed by the coordinator before the 31st.

- **No settings file:** I ran it on the real PC state and got host `winder`, 6 threads, 16 GB and the same ssh config path as before.
- **Cache:** the key code and `VERSION` are untouched by the diff. I loaded the stored case `001816c20445e0cf` by its key. The whole-solve test finds a stored case again after the solve PC changes, with the same key and peak.
- **Broken file:** empty, truncated, wrong-type or missing-field files stop with a clear message, and the tests confirm no command is sent. I also pointed the setting at a folder, and it stopped too.
- **PC name:** I read the code that carries the name from the solving PC into `result.json`. Every parser of the `CCX_DONE` line, including the runner's log history, still accepts the longer line.
- **Tests:** I ran `tests/test_solve_host.py` (22 pass) and `tests/test_winder_compute.py` (14 pass).
- **Not run by me:** a real solve, and the patched runner. I only checked that the patch applies cleanly.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Land docs/handoffs/_log/SOLVE-HOST_run2.patch and restart the runner before solve_host.json is written on the 31st. Until then run2/coord/winder_runner.py ignores the file's ram_gb (it keeps 16 GB, a 12.5 GB budget) and does not announce its PC in its log or heartbeat, although docs/fe/CALCULIX.md already describes ram_gb as read from the file. If the new PC had less than 16 GB, the runner would overcommit it. The patch applies cleanly on this commit (git apply --check); I did not run its two extra tests."},
    {"severity": "follow_up", "text": "Before the switch, run the equal-numbers test on the new PC as in the handoff's step 2 (a new empty PX2_FE_CACHE, PX2_FE_SSH_HOST and PX2_FE_SSH_CONFIG set) and check that r['pc'] names the new PC. The host switch has only been tested up to the ssh command, never against a real second host, and the cache key does not separate results from the two PCs, so a solver difference there would mix silently into the shared cache."},
    {"severity": "info", "text": "The targeted list held only tests/test_line_endings.py. I ran tests/test_solve_host.py (22 passed) and tests/test_winder_compute.py (14 passed) myself."},
    {"severity": "info", "text": "PYJOB_TIMEOUT carries no pc name, unlike CCX_TIMEOUT and CCX_MEMORY. Only failed jobs are affected, so no result record lacks its name because of it."},
    {"severity": "info", "text": "solve(cache=False) also skips the stored result, but it still goes through the live runner to the current solve PC and writes into the shared cache folder. The recorded advice to use an empty PX2_FE_CACHE is the right one for testing another PC."}
  ],
  "summary": "Checked the diff, the default settings on the real PC, a stored case loaded by its key, unchanged cache-key code, broken-file stops, every parser of the CCX_DONE and PYJOB_DONE lines, and that the runner patch applies; 36 tests pass.\nNo file behaves as today, a broken file stops loudly, new results name their PC: pass, with the runner patch to land before the 31st. No real solve or patched runner was run in this audit."
}
```
