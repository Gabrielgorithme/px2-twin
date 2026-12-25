# Audit TWINCODE-2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T07:00:56+01:00, branch `run2/TWINCODE-2`.

I found no blocker, so TWINCODE-2 passes with info notes. I committed one text-only fix to the handoff.

**What I checked**
- **Main result:** I recomputed the `p2_sized`, 250 gr smoothed timeline on this commit. At samples 134-138 the nut carries 138.1 to 354.5 N.
    - At each sample the hook and nut shares add up to the whole string force, 379.2 falling to 370.4 N, which runs smoothly into 368.8 N latched.
    - Nut u is 0.106, 0.191, 0.234, 0.258, 0.271 and mid plate u is 0.053 to 0.135. Both match the handoff and stay below the latched values (0.282 and 0.141).
- **Tests:** `tests/test_process_env.py` (3) and `test_nut_share.py` (2) pass here.
- **Skips:** the five flagged skips are all in new test files and only cover a missing browser, a missing gmsh or a non-Windows system. No existing check is weakened.
- **Protected files:** none changed.

**What I fixed:** the handoff gave the nut's cycle peak as 0.459. That is the field's value at its 600 N reference load; the recomputed cycle peak is 0.282.

**Not run:** I read `test_twincode2.py` but did not run it, and it is not in the targeted test list.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "Audit fix committed (one line of docs/handoffs/TWINCODE-2.md): the nut's 'cycle peak unchanged, 0.459' was the field's u at its 600 N reference load. The recomputed cycle peak of that field is 0.282 at 369 N. No computed number, code or test changed."},
    {"severity": "info", "text": "test_twincode2.py (findings 1 to 6, and the arrows of 7) was read but not run in this audit, and it is not in the targeted test list. The handoff says its 6 tests pass on this commit. The merge suite should run it."},
    {"severity": "info", "text": "Findings 8 (a label) and 9 (redraw keys) have no test that failed before. The handoff says so and gives the reason. Finding 2 was shown on the old code by comparing two server answers, not by a failing test."},
    {"severity": "info", "text": "The five flagged skips are all in new test files: no Edge or Chrome (three), no gmsh (one), not Windows (one). None weakens an existing check. The conftest.py change only restores PATH, PYTHONPATH and PYTHONHOME to os.environ after each test."},
    {"severity": "info", "text": "The prompt's 'Previous round' field held the tail of an audit report with a PASS-WITH-NOTES verdict, although this is round 1. It was not used as evidence; the numbers here were recomputed."}
  ],
  "summary": "Read the code and test diff; test_process_env.py (3) and test_nut_share.py (2) pass here; no protected file, limit or existing test changed. One audit fix: a mislabelled nut peak in the handoff.\nRecomputed the p2_sized 250 gr smoothed timeline: hook and nut shares sum to 379.2 falling to 370.4 N, nut u 0.106 to 0.271 and mid plate 0.053 to 0.135 at samples 134-138, as in the handoff. PASS-WITH-NOTES, info notes only."
}
```
