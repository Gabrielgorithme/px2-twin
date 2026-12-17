# Audit E37-SWITCH #1 — PASS-WITH-NOTES
Run 2, 2026-12-17T00:37:48+01:00, branch `run2/E37-SWITCH`.

This round's change is correct and nothing was weakened, so the verdict is PASS-WITH-NOTES.

- **The ring-down fix:** `ringdown.py` used to turn BAL-03's end time from ms into seconds and back again. That round trip isn't exact in floating point, and with the new tip mass it lost the last bit, which broke `test_toy_shot_pack` at merge. The fix passes the stored ms value through unchanged; the seconds value it computes is the same as before. The only number that moves is `window_ms`, by about 1e-15 ms.
- **The test:** it still asks for `end_bal03 == row["t_end_ms"]` exactly. It was not edited and no tolerance was added.
- **Other code that reads the end time:** `cycle_adapters.py`, `toy_shot_pack.py` and `test_ringdown.py` all multiply `audited_end_ms` by 1e-3 or compare it with approx, so they work the same.
- **Protected files:** the branch touches nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`, and no CAD.
- **Handoff:** it records the fix as decision 9 and gives the round-2 test results.

I re-ran no tests and redid no hand check; the builder reports the toy-pack and ring-down tests passing. The four notes from the previous review are still open and are carried forward below.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Carried from the previous review: Handoff section 1 Rule 2 says a dry fire's E effect is 2.3 %; twin_runs.json gives 1668.7/1718.9 = 0.971 (2.9 %) for E alone. The recorded fact (x0.971) is right; fix the prose.",
    "Carried: F1 prose ('the longer life helps, but the heavier tip takes more away') is misleading; on AS-SIZE's own model the load margin goes 0.958 -> 0.969, and the 0.90 comes from the lower project 7075 model. FAIL either way.",
    "Carried: F3 back-computes smax 442.1 MPa from the rounded TENS-ROOT2 margin while H2 gives 450.8 MPa; about 0.80 instead of 0.81, still FAIL, immaterial.",
    "Carried: tip 73.08 g counts the HK0608 as a 3.10 g solid tube (real about 2 g); conservative for loads, labelled assumed.",
    "Round-2 delta (ringdown.py) only removes a ms->s->ms float round trip; audited_end_ms now equals BAL-03's stored t_end_ms bit-for-bit, and every consumer (cycle_adapters, toy_shot_pack, test_ringdown) still reads it consistently."
  ],
  "summary": "Checked the round-2 delta: the ring-down now passes BAL-03's stored end time through unchanged instead of converting ms to s and back. The seconds value is unchanged, the exact-equality test is unchanged, no protected file or CAD was touched, and every reader of audited_end_ms works the same. No tests re-run, no new hand check; the four notes from the previous review still stand: PASS-WITH-NOTES."
}
```
