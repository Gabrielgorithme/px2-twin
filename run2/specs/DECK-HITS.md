# DECK-HITS: do the outer plates stand the string's taps in ordinary shots, 25 000 times

## Why
STRING-FRONT (12-28): after every shot the string also hits the outer plates' top beside the guide. Its strength read only the guide and the inner plates. The audit's note, word for word: `STRING-FRONT` (2026-12-28T09:11, audit round 1 note): Read the fatigue of OutPlateV2's top strip and slot end (and the front lock) in ordinary shots at 25 000 cycles. In STRING-FRONT's runs the string also hits the deck at |y| 11.5 mm, around x -35 to -50 in the runs looked at, 168 N typical and 946 N at most (draw 01). strength.py replays only the guide and the MidPlateV2 strips, so these repeated hits have no u. The handoff says so under Limits, but nothing is queued. GUIDE-HOLD already had OutPlateV2's slot end at u 0.70 (9 in 10) and 1.06 (worst) in a dry fire, so it is not obviously a strong spot.

## Steps
1. Hits: `docs/string_front/runs.json` and its runs (190 gr first, then the worst of the set); place and force on `OutPlateV2`, the front lock, and the carriage if it is hit.
2. Stress at the top strip, the slot end and the front lock per hit (`docs/string_front/strength.py`'s way, GUIDE-HOLD's fields or one new solve on Winder), fatigue at 25 000 cycles for the average shot and for every shot as bad as the worst one. Target u 0.85.
3. Over the target: smallest shape change that stays easy on his mill, as a proposal; his visible edges stay (lock 6).

## Done when
One table of the three spots, average and worst shot, and either "holds" or the shape that does.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: quick
