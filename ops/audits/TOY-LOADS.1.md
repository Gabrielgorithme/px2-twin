# Audit TOY-LOADS #1 — PASS-WITH-NOTES
Run 2, 2026-12-18T09:03:26+01:00, branch `run2/TOY-LOADS`.

I'm passing this with notes. One wording in the branch is wrong, but it doesn't change any pass/fail result, any design margin, or anything that gets built.

**What holds up**
- **Acceptance 1 (page matches the server):** the test is a fair comparison. For every sample it builds the loads from the sample's raw data, works out u, stress and display u in the page, and compares them field by field with the server's effort block. It also asserts that design-case rows stay unanswered, and Python's own `row_value` cross-checks a few samples. The 0 differences across the three timelines are therefore real.
- **Acceptance 2 (rows chosen by contact state):** the gating is checked against the server's own phase placement at every sample.
- **Acceptance 4 (free flight):** the test asserts that midarm, slots and hand get no value during the lever snap-back and that the bow loads are marked ≈. This matches PLAY_LOADS and the handoff's table.
- **Timeline mode untouched:** every change in `effort.js` sits behind `this.live`, and `test_effort.py` was not modified. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **My own check:** at the cocked state, the nut fatigue row gives u = 0.747 × 580.8 / 763.5 ≈ 0.57, below 1, consistent with what the page shows.

**The wrong claim (note, not a blocker)**
When the trigger is held still, the page shows the pull-direction friction value marked ≈ and calls it an upper bound: "the pull sense gives the larger contact loads" (`MARK_STATIC_FRICTION` in `toy/loads.js`, and the handoff's Decision 6). I read the p2_sized trigger tables (`trigger_loads` and `trigger`, string force 363.4 N) and this is false:
- Below 2° of trigger travel, the nut–sear force in the return direction is up to 10.5 % higher (557.9 N against 504.9 N).
- Above 2°, the sear–trigger force in the return direction is up to 27 % higher (196.9 N against 155.8 N).

So with the trigger held past 2°, the "now" reading for the trigger dowel shows about u 0.33 where it could be about 0.42. Why it doesn't block:
- Both values are far below 1, so nothing flips between pass and fail.
- The "peak since reset" already holds the higher cocked values (580.8 N and 210.6 N).
- The server's design check is not affected.

The fix is to show the larger of the pull and return values for each load, or to drop the word "bound".

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "MARK_STATIC_FRICTION (toy/loads.js) and handoff Decision 6 call the trigger-still pull-sense value a bound ('the pull sense gives the larger contact loads'). The p2_sized packs show this is false: below 2 deg N_ns(return) = 557.9 N > N_ns(pull) = 504.9 N (+10.5 %); above 2 deg N_st(return) up to 1.27x N_st(pull) (196.9 vs 155.8 N). The 'now' u of release_dowel_bending can be shown 0.33 where up to about 0.42 is possible. Not blocking: u stays far below 1, the peak since reset already holds the cocked 580.8/210.6 N, and the design check (server timeline) is unaffected. Fix: use max(pull, return) per load in mode.js liveLoads, or drop the word 'bound'.",
    "Shot regime: limb_strain_pct past brace is the bow table held at brace (basis 'held'), listed as 'own' without a ≈. It equals the server's own shot samples (0 difference), so it is consistent, but a ≈ or a 'held' tag would be clearer in Play.",
    "Recorded facts check out against the test as written (full-sample comparison of the page against the server block, gating against effort_timeline.placement, free-flight load sets asserted)."
  ],
  "summary": "Read the full diff and test_toy_loads.py (the page's evaluation is compared to the server's block from raw sample loads, gating against the server's placement, free-flight load sets asserted; timeline path gated behind this.live, test_effort.py unchanged, nothing changed under run2/ or ops/). Independently read the trigger packs: the 'pull-sense bound' mark is not a bound (return sense up to +27 % on N_st), but u stays far below 1 and peaks and the design check are unaffected, so PASS-WITH-NOTES."
}
```
