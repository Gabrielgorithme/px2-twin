# Audit PLAY-SHOT-AGREE #1 — PASS
Run 2, 2026-12-24T18:35:45+01:00, branch `run2/PLAY-SHOT-AGREE`.

The task passes: the timeline was the side that was off, and the fix makes it carry the sim's own numbers.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [{"severity": "info", "text": "test_play_accuracy now compares the shot and latch-close samples only at stored states (up to 50 us apart in the shot, 200 us in the ring-down). Play's accuracy between those states rests on the shot pack's own replay_error check, not on this test."}],
  "summary": "Re-ran p2_sized, 250 gr, 222.5 kN from the sim's 10 us records: at the old instants the solver gives Ts 161.72 N, v_nock 32.449 m/s, Tp 128.34 N and Ts 295.47 N, so Play was right and the timeline's straight line was off, as the handoff says; the new timeline values equal the stored records.\nWith the fix on and off (cocking/release layer disabled) the sample count, events, segments and largest time gap are the same and the sampled peaks are no lower. No tolerance changed and only exception rows were removed (stricter). Verdict: PASS."
}
```
