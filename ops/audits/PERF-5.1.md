# Audit PERF-5 #1 — PASS-WITH-NOTES
Run 2, 2026-12-10T16:48:30+01:00, branch `run2/PERF-5`.

**Verdict: PASS-WITH-NOTES.** Nothing would produce a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **Protected files:** none touched. The branch changes no file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.
- **The gate:** `test_perf.py` only checks counters and same-run ratios. No time in ms is asserted. Every limit lives in `perf_baseline.json` with a reason.
- **Draw-call limits, by hand:** 493 × 1.05 = 517.65, recorded as 517. 506 → 531.3, recorded as 531. 507 → 532.35, recorded as 532. All match +5 %, rounded down, which is slightly stricter.
- **FE self-test:** the branch doesn't change `test_fe_tex.py` or `fe_check.js`, so its timeout check was not weakened.
- **Latest delta (handoff only):** the A/B table names its method and gives both times: 834 s on main, 827 s on PERF-5, with only `fe_live_ok` false in both. That is the builder's measurement. The probe script and its logs are in `scratch/`, which git ignores, so the handoff is the only record. The explanation holds up: both runs overran the 600 s wait by the same ~230 s, and `fe_live_ok` includes a wall-clock ratio.
- **Decisions 1–8:** each is reasonable and none lowers a margin or a hard limit.

**Notes (none blocking)**
- The phone pass checks fewer things than the desktop pass, and the phone shadow check takes its call count after only one warm draw.
- In the evening JSON, scenarios D and C have identical frame-time percentiles. This is probably frame-timing quantisation, and the handoff should say so.
- The overlay ceiling is about 11 % above the measured value, not the stated 10 %. This is a rounding detail.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Latest delta is handoff-only: the main-vs-branch fe_tex self-test A/B (834 s vs 827 s, only fe_live_ok false on both) is consistent with load; the evidence script (scratch/fe_probe.py) is in ignored scratch, so the handoff table is the only record. Acceptable as 'measured', but a one-line pointer that the probe log is not kept would be clearer.",
    "test_fe_tex.py and fe_check.js are unchanged vs main (empty diff), so no threshold or wait in the FE self-test was weakened; the timeout remains a load issue to re-confirm on an idle PC.",
    "Carried from earlier review: phone perf pass is narrower than desktop (orbit shadow check after a single warm draw); D vs C identical percentiles in the evening JSON are likely rAF quantisation and deserve a word; overlay ceiling 30.5 is ~11 % over 27.4 (rounding)."
  ],
  "summary": "Checked the full diff stat (no protected paths), the latest handoff-only delta and its A/B claim, gate asserts (counters/ratios only, no ms), untouched fe_tex test, and recomputed draw-call limits (493/506/507 x1.05 -> 517/531/532). All acceptance lines met; notes only: PASS-WITH-NOTES."
}
```
