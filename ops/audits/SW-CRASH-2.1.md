# Audit SW-CRASH-2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T07:45:55+01:00, branch `run2/SW-CRASH-2`.

The previous blocker is fixed. I checked it with my own replay of round 1's failure, by reading `cad_sync`'s call path, and against the builder's live Winder log. I did not re-run anything live on Winder.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "With hidden mode off (PX2_SW_HIDDEN_OPEN=0), PX2 itself is still closed with unsaved changes if Gabriel edits it in its window during the read: the rebuild flags it modified anyway, so his edits can't be told apart. main does the same, so this is not new, and hidden mode is the default. The handoff mentions only the master part for this case."},
    {"severity": "info", "text": "close_doc no longer closes a part that open_part opens after PX2 if PX2 had not already loaded it. cad_sync's part_steps only accepts parts read from the open PX2, and the live log shows nothing came after the open, so nothing is left behind today. A future caller must close such a part itself."},
    {"severity": "info", "text": "_record_fault has only an offline test with a stubbed sw_fault. Its calls match the sw_fault.py on the MCP branch hidden-open, but it records nothing until that branch is merged; until then it prints one line. The handoff says so."}
  ],
  "summary": "Round 1 blocker fixed: close_doc closes only what PX2's own OpenDoc6 brought in and leaves anything that got a window since. My replay on the fake SolidWorks loses the user's unsaved document with the old code and keeps it with the new; the builder's Winder log shows two unsaved documents kept, PX2 closed and the CAD copies untouched (log read, not re-run).\ntests/test_cad_sync.py 30 passed, the only production caller (tools/cad_sync.py) is consistent, no existing test line was removed, no protected file changed, and the watchdog patch still applies to this branch. Verdict: pass with info notes."
}
```
