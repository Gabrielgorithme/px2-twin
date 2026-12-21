# PLAY-RING-SETTLE: Play's wobble after a shot runs as long on screen as the timeline's

## Result (session 1, 2026-12-21)
Status: ready.
- Cause: the clock, not the data. Play already replayed the ring-down to the same bow time as the timeline (127.7 ms at
  190 gr, 137.9 ms at 250 gr), but sped the clock up from 1/400 to 1/20 there. 119 ms of wobble lasted 4.9 s instead of
  47.8 s, and the string moved up to 30 mm between two 60 Hz frames.
- Fix: one factor, the chosen slow motion, from the break to the end of the ring-down, as the timeline's shot clock does.
  The 0.8 s marked display blend to rest is unchanged.
- Dry fire: nothing to lengthen. The dry run leaves the model's valid range at 6.84 ms, 0.17 ms after the string crosses
  brace, and the timeline stops at the same instant. Neither shows a dry-fire wobble because none is modelled. Play's
  0.8 s settle stays "display-only ... not modelled", and that text is still true.
- No sim number, pack or timeline file changed. The lever can still be grabbed during the wobble, which ends it.
- Auditor, look first at: `toy/shot_play.js` (`factor()`, `frame()`) and `RING_JS` in `test_toy_shot.py`.

## Numbers
p2_sized, EA 222.5 kN, 60 Hz steps, default slow motion 1/400, from BAL-03's end. Source: `scratch/prs/ring.json` (not in
git); `test_play_shot` writes the same rows to `audit_out/toy_shot_report.json` under `ring`. Bow times and mm: simulated.

| Quantity | 190 gr | 250 gr | dry |
|---|---|---|---|
| Ring-down end, timeline / Play (ms) | 127.7 / 127.7 | 137.9 / 137.9 | 6.84 / 6.84 |
| Timeline sample step there (ms) | 0.47 | 0.53 | 0.014 |
| On screen, timeline (s) | 47.8 | 51.8 | 0.07 |
| On screen, Play before (s, + 0.8 blend) | 4.9 | 5.1 | 0.07 |
| On screen, Play after (s, + 0.8 blend) | 47.8 | 51.7 | 0.07 |
| Largest string step per frame in the ring-down, before / after (mm) | 30.4 / 2.4 | 27.2 / 2.1 | 4.3 / 4.3 |
| Largest string step per frame in the blend to rest, before / after (mm) | 0.90 / 0.08 | 0.77 / 0.07 | 0.43 / 0.43 |
| String from rest when the blend starts (mm) | 0.83 | 1.76 | 13.8 |
| Largest swing in the last 20 ms, nock / limb tip (mm) | 3.7 / 0.11 | 3.2 / 0.02 | n/a (model ends) |
| String from rest on the last blend frame (mm) | 0.001 | 0.002 | 0.02 |

The timeline and Play wall times differ by one 60 Hz frame at most (where the first frame falls).

## Decisions
- 2026-12-21 Decided: remove the speed-up to 1/20 rather than soften it. Any faster factor would end sooner than the
  timeline. It replaces the coordinator's TOY_PLAN D2 ("ends in seconds, not minutes"): Gabriel's 12-21 request is newer.
- 2026-12-21 Decided: a long wobble needs no skip button. Grabbing the lever ends it, and the speed menu shortens it.
- 2026-12-21 Decided: no invented dry-fire wobble; it would be motion no sim gives.
- 2026-12-21 Test pins that followed the change, old -> new: `test_toy_shot.py` ring-down factor 1/20 -> 1/400, and its
  frames past 12 ms are 0.1 s. `test_toy_loads.py` plays its shot at 1/100 so its 400-frame loop still reaches the end;
  its assertions are unchanged. That loop was checked on its own (275 frames to the end of the run); the whole file did not
  finish in the 500 s left of the session's pytest budget on a busy PC, so its pass is not claimed here.
- The new check fails on the old code with a bolt (4.9 s against 47.8 s). Dry, it passes on both, because dry already
  matched.

## Next steps
None.
