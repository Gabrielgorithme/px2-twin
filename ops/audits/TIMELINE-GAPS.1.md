# Audit TIMELINE-GAPS #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T09:39:48+01:00, branch `run2/TIMELINE-GAPS`.

I'm passing this with notes: I found no C1 blocker.

**Rear stop.** My own run of the 250 gr answer gives 403.8 N string, 614.8 N cable, and 56.0 N hand pulling against 30.9 N letting back. Two independent checks support these:
- **Hand force:** the frictionless value is 43.013 N, against 43.015 N by virtual work.
- **Energy:** the work under the force curve is 17.14 J, equal to the limb energy gained.

**Release.** With the new layer switched off, none of the 660 compared shot values changed. The trigger while closing and the finger force are also identical, so the two "not from this task" claims hold.

**Flagged assert.** `test_handoff_tables` used to require that the hooks-against-nut-seat difference existed. It now forbids any bow or lever load difference while drawing or closing. That is stricter, and it follows from the timeline now using Play's hooks table.

**Not verified.** I ran `test_timeline_gaps.py` (9 passed) and `test_handoff_tables` (passed). `test_limb_load.py` and `test_small_movers.py` gave no result before I stopped them at my pytest limit. I did not run `test_toy_fe.py`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Read the results of px2_twin/web/3d/test_toy_fe.py, test_small_movers.py and test_limb_load.py in the merge's whole-suite run before relying on this branch. Neither the builder nor this audit got a result from them (time limits), and they cover the changed fe_live.js rearStopOfSample condition and the sear's and trigger's new motion after the break."},
    {"severity": "info", "text": "The 'nut inside the 0.91 mm groove play' result holds at 250 gr (0.88 mm, reproduced) and 190 gr (0.80 mm), but not for heavier bolts the page allows: 1.14 mm at 400 gr and 1.36 mm at 600 gr (simulated, my run), because the release model always uses a 154 gr bolt. Display only: the nut is drawn up to about 0.23 mm (400 gr) or 0.45 mm (600 gr) past the groove play. The recorded fact is correctly limited to 250 gr."},
    {"severity": "info", "text": "The superseded fact 'TOY-ACC E1: now none beyond T-state' and the same sentence in docs/handoffs/TOY-ACC.md are slightly too strong. One E1 row remains: scalar.string_on_carriage_N at latch/ease_off, 0.702 N (0.17 %), as the TOY-ACC table and the handoff say. String force and hand force themselves have no exception left."},
    {"severity": "info", "text": "p2_pick keeps its force gap at the rear stop: its two tables differ by 8.1 % there (reproduced), over the spec's 2 % park limit. The samples say why. The acceptance is met for p2_sized, the build the handoff names as the played timeline."},
    {"severity": "info", "text": "Test guard flag checked: the removed assert in test_handoff_tables required the hooks-against-nut-seat row to exist. Its replacement forbids any bow or lever load exception in draw/draw and latch/close, so it is stricter and follows from the change."}
  ],
  "summary": "Rebuilt the p2_sized timeline: rear-stop forces reproduced, hand force matches virtual work (43.01 N frictionless), energy closes at 17.14 J, shot samples unchanged (660 values, max diff 0), nut lead 0.88 mm at 250 gr. test_timeline_gaps (9) and test_handoff_tables pass, no weakened check or forbidden file; limb_load and small_movers tests were stopped without a result. PASS-WITH-NOTES."
}
```
