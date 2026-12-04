# Audit TWIN-CHK #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T18:46:01+01:00, branch `run2/TWIN-CHK`.

Last round's one blocker is fixed: the rear-stop strain check can fail again on the build presets. Verdict: PASS-WITH-NOTES.

- **Limits:** In `px2_twin/sims/carriage_statics/sim.py`, `draw_strain_rear_stop` warns above 0.77 % and fails above 1.5 %. The 1.5 % comes from the schema's own default (`limb_strain_fail_pct = 1.5` in `px2_twin/core/schema.py:282`), not a new number. On the pick the row warns at 0.812 %, and its margin to fail is 0.688 % (1.5 − 0.812, checked by hand).
- **Other presets:** Run 1 presets still go through the old rule.
- **Handoff:** The "not less margin" claim is withdrawn. Decision 3 now records the warn-only version as rejected because it removed a check.
- **Notes text:** The notes in both build presets and in `build_pick.py` now say the same thing.
- **Recorded fact:** "WARN above 0.77 %, FAIL above 1.5 %; pick 0.812 % WARN, margin 0.688 % (simulated)" matches the code and test assertions.
- **Changed test:** `test_build_pick` now lets the presets differ from their base in one way only, the lock strain limit (it calls `apply_lock_strain_limit`). Every other section must still match exactly, so the check is not loosened beyond that. The rework did not touch `run2/`, `CLAUDE.md`, `.gitattributes` or `ops/`.
- **Tests:** I ran the three test files the orchestrator's targeted list doesn't cover: `px2_twin/twin/test_twinchk.py`, `px2_twin/sims/string_opt/test_build_pick.py` and `px2_twin/sims/carriage_statics`. All passed (exit 0).

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "px2_twin/sims/string_opt/test_build_pick.py was edited, but it only allows the one named difference (apply_lock_strain_limit on the base); every other section still has to match exactly. This follows from Decision 2 and does not loosen the check.",
    "The rear-stop fail limit comes from LimitsSpec.model_fields default (1.5) instead of a preset field. If that schema default ever changes, the build presets' rear-stop fail limit changes silently with it. A named preset field such as rear_stop_strain_fail_pct would be clearer later (idea)."
  ],
  "summary": "Round 2: on the build presets draw_strain_rear_stop now warns above 0.77 % and fails above 1.5 % (schema default), with margin 0.688 % at 0.812 % (checked by hand); handoff, preset and build_pick notes corrected and the 'not less margin' claim withdrawn. Ran test_twinchk, test_build_pick and the carriage_statics tests: all pass. Previous blocker fixed, so PASS-WITH-NOTES."
}
```
