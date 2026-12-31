# Audit SOLVE-HERE-DOC #1 — PASS-WITH-NOTES
Run 2, 2026-12-31T14:40:44+01:00, branch `run2/SOLVE-HERE-DOC`.

I checked every statement in the new part of `docs/fe/CALCULIX.md` against the code, and they all agree. I found no blockers. I did not repeat the two targeted tests, and ran no solve.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "docs/fe/CALCULIX.md, the older line just above the new part: 'to force a solve, set PX2_FE_CACHE to an empty folder' goes straight over ssh. By the code, on a PC that solves for itself this skips both the runner and the away file (it sits in the cache folder), so it fails if the second PC is off. where=\"local\" is the way there. The new part implies this but does not say it next to that line."},
    {"severity": "info", "text": "The refusal in tools/fe/memgate.py:89-91 still says 'run it on Winder (tools.fe.pyjob) or make the job smaller'. With the second PC away, only the second half helps. The page gives the right advice; changing the message was out of scope."},
    {"severity": "info", "text": "'One solve at a time' covers CalculiX solves sent through the runner. A pyjob running here is held back only by memgate's free-memory check, not by the runner's lock, so it can run beside a solve. The page does not claim otherwise."},
    {"severity": "info", "text": "A malformed winder_away.json is silently read as 'not away' (away_state, confirmed by running it), so solves would go to the second PC again. The page does not mention this."}
  ],
  "summary": "Read the new part and the opening lines against winder_runner.py, ccx.py, case.py, memgate.py and pyjob.py; the away file, queue, cache key, ssh fallback, threads order, 12 GB stop and its message, and 6 GB refusal all match. Ran away_state (past, future, bad and missing file), pick_lane when away (one job at a time) and memgate at 6.0 and 6.01 GB (accepted, refused); the cache-key rule was checked by reading only.\nOnly CALCULIX.md and the handoff changed, and the measured solver checks in the opening are intact: PASS with info notes."
}
```
