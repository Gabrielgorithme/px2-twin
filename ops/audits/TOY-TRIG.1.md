# Audit TOY-TRIG #1 — PASS-WITH-NOTES
Run 2, 2026-12-18T00:29:53+01:00, branch `run2/TOY-TRIG`.

The code hasn't changed since round 1 passed, and nothing protected was touched, so the verdict is PASS-WITH-NOTES.

- **What changed since round 1:** only `docs/handoffs/TOY-TRIG.md`. The two newest commits (f6d5685 and 91fd7c69) add text explaining that the `test_perf` frame-time gate (the FE-on to default-view ratio, which must stay under its limit) fails on `main` for every task. They say the extra cost of the FE colours is owned by TWIN-SPEED.
- **Code since the audited commit (6151c132):** none of the branch's code files, its test file or `toy_trigger_loads.py` differ. The merge from `main` (d27bfa65) brought in only `main`'s own changes.
- **Protected files:** nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/` is in the branch diff.
- **Tests:** `test_perf.py` is the same as on `main`, so no threshold was loosened. The orchestrator reports the targeted tests passed on HEAD, so I did not re-run them.
- **Not checked:** I did not verify the new handoff text against the run logs (15 failing runs, ratios 1.1503 to 1.2329). It is a merge-timing note, not a recorded fact, and it changes no number or pass/fail.

The round-1 notes still stand and are carried below.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Carried from round 1: the build's trigger pull at rest (11.9 N, simulated) is below the design lock's 15 N floor. Play shows it honestly with the 15 N mark; it comes from TOY-TRIG-REF's design, not this task, and Gabriel should see it.",
    "Carried from round 1: Play uses the pack's string_force_N (363.4 N) for the nut holder rather than the live latch value (0.006 % apart, recorded). A later change to the latched force needs the trigger tables re-baked.",
    "The test_perf FE ratio gate failing at merge (1.15-1.23 on 12-17 per the handoff) is a main-wide condition attributed to TWIN-SPEED; this branch changes nothing in the timed default view or test_perf.py. Merge order is for the orchestrator to decide."
  ],
  "summary": "Since the round-1 PASS-WITH-NOTES, only docs/handoffs/TOY-TRIG.md changed (merge-timing notes): no code, test, data pack or protected file differs from the audited commit (git diff 6151c132..HEAD on the branch files), and test_perf.py is identical to main. PASS-WITH-NOTES."
}
```
