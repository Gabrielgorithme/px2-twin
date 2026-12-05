# Audit TWIN-RING #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T19:29:44+01:00, branch `run2/TWIN-RING`.

I'm passing TWIN-RING with notes. No blockers: no part, margin or load is wrong, and the merge rework changes no physics.

**What I checked**
- **Merge-rework delta:** the new `px2_twin/twin/ring.py` only moves the same `ring_fields` / `ring_table` / `ringdown` calls and the cache file out of `service.py`, with the same file name and version. `test_service.py`, `tests/test_twin_ring.py` and `test_ringdown.py` all pass (15 tests).
- **Read-only files:** nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.
- **Loads:** every load in the handoff's section 4 is in `ring_study.json`. I redid the worst dry-fire margin by hand: 1676 / 861.85 = 1.945× the sized load, so the post-root stress is 503 / 1.05 × 1.945 ≈ 931 MPa and the margin is 0.54, as stated. That failing margin is Gabriel's decision (a) and stays an open finding under DRY-PAST.
- **Sanity check:** going from EA 300 to EA 1200 should roughly double the dry-fire load (square root of 4). 1676 × 2 = 3352 N against 3539 N simulated, which is consistent.
- **Convergence:** across time steps of 0.25, 0.5 and 5 µs the peak loads move by 0.2 N or less. Only the settle time moves, and the handoff calls it the weak number.

**Notes (none block)**
1. **Settle times don't match what the twin plays.** The handoff's table, its "125-135 ms" summary and its 75-142 ms band come from runs at 0.5 µs. The twin actually runs at 5 µs after BAL-03's end (`dt_after_auto`, EA 300), where `ring_study.json` shows settling at 136.2, 156.9 and 127.3 ms. The 250 gr timeline bolt is outside both stated ranges. No load changes (0.2 N or less).
2. **Dry fire at EA 1200 (sensitivity case, not the build's EA 300):** the twin's own run stops at 31.1 ms because the energy check tripped, not at the 200 ms cap as the handoff says. The peak is the same (3539 N).
3. **154 gr peak sits on extrapolated geometry.** Its largest load after BAL-03's end comes at a limb position (beta) of -1.87 mm, past the -1.6 mm that BAL-03.1 checked. The twin flags those samples correctly, but section 4's "how much to trust it" only mentions this for the dry fire. The margin there (1.45) is above the sized one either way.
4. **Two leftovers from the earlier review still stand:**
   - The 154 gr EA 1200 margin of 1.28 is a hand calculation in the handoff only; I checked it at 1.275.
   - The dry-fire 1676 N is the load when the run left its valid range, with the bow still moving, so the real peak could be higher. DRY-PAST should expect that.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff section 2 table, the '125-135 ms' summary and the 75-142 ms band come from the 0.5 us step-after runs (dt_after None). The twin ships dt_after_auto (5 us at EA 300), whose ring_study.json runs settle at 136.2 / 156.9 / 127.3 ms (154/250/400 gr): the 250 gr timeline bolt is outside both ranges. State the twin's 5 us step-after and widen the band to about 75-160 ms. Peaks differ by 0.2 N or less, so no margin is affected.",
    "Dry fire EA 1200: the twin's own run (auto step 2.5 us) stops on the energy residual at 31.1 ms, not at the 200 ms cap the handoff quotes (that is the 0.5 us run). Same peak, 3539 N.",
    "The 154 gr post-end peak (Tp 613 N at 17.5 ms) sits at beta -1.87 mm, past BAL-03.1's audited -1.6 mm. The twin marks those samples extrapolated_geometry correctly, but section 4's trust paragraph and Decision 11 ('if a bolt ring-down ever goes that deep') suggest no bolt case reaches that depth. Margin 1.45 > sized 1.33, so not material.",
    "Still open from the earlier review: the 154 gr EA 1200 margin 1.28 is a handoff-only hand calculation (checked at 1.275); the dry-fire Tp 1676 N is the load at the stretch-table exit with the bow still moving, not a turning-point peak, so DRY-PAST should expect it could be higher."
  ],
  "summary": "Verified the merge-rework delta (ring.py bridge: same calls and cache, no physics; test_service, test_twin_ring and test_ringdown pass, no read-only files touched), every section 4 load against ring_study.json, the dry-fire post-root margin by hand (1.945x -> 931 MPa -> 0.54), a square-root-of-EA sanity check (3352 vs 3539 N), and peak convergence across 0.25/0.5/5 us steps. PASS-WITH-NOTES: the settle times and the dry-fire EA 1200 stop quote the 0.5 us runs rather than the twin's 5 us runs, which changes no margin."
}
```
