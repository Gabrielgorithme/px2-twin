# Audit TRIG-23 #1 — PASS
Run 2, 2026-12-02T20:06:37+01:00, branch `run2/TRIG-23`.

The trace matches the claims: sy 7.89996, 7.90186 and 7.90430 for mc777_193 at step /1, /2 and /4, and break 4.36548 at /1 and /2 against 4.36157 at /4.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    "The break_step_trace.py runs reproduce the sy, break and R4 numbers in the _hold_string_mode docstring. I did not run the 'hold forced flat' variant, so that claim is unchecked.",
    "docs/trigger_v3/nut_pivot.md section 8 still says 'cause not traced' and still lists the old 34.32 N as governing. The facts list marks these superseded, but the doc itself was not updated."
  ],
  "summary": "I checked the diff against the acceptance lines: cad_seat arm = 25.0831 - the nut outline's pivot z (9.0831 about the z 16.0 bore, 8.0831 about z 17); it is never refused, and the code comment gives the reason. test_trig23.py passes (7 tests) and covers the 9.0831 +/- 0.001 case. I reran nut_pivot_cases for v3c17 at 517 N: governing pull 31.96 N at mu 0.15 and 55.23 N at mu 0.30, both matching the recorded facts. I also reran break_step_trace.py. No trigger check was weakened and nothing under run2/, ops/ or CLAUDE.md changed. Verdict: PASS."
}
```
