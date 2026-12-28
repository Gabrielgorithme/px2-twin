# STRING-FRONT: does the string hit the front of the bolt guide in ordinary shots, and does the guide stand it

## Why
Two simulations disagree. BOLT-GUIDE-REAL and BOLTGUIDE-WALLS (the twin's simple string path, first swing) say a shot's string stops at x -32.65 and never reaches the guide's front slope. LIMBCLAMP-ONE's detailed string model (`docs/limbclamp_one/shot.json`, `nock_furthest_x_mm`, no guide in it) sends it to x -23 to -33 on ordinary shots, and to -11 with a 400 gr bolt, probably on a later swing. The slope starts at x -29 since GUIDE-LUG's R20 round, and CAD-RESYNC-MOUNT leaves 0.10 mm there. If the string touches, it does so every shot: guide bending and lugs in fatigue, and wear of the string's centre serving.

## Inputs to use, not re-derive
- `docs/dryfire/swing/` (STRING-SWING's model, which has the guide and the deck in the string's way; `guide.py` for the bar and lugs), `docs/limbclamp_one/shot.py` (new clamp's tip masses), `docs/handoffs/GUIDE-LUG.md` (strength of slope foot and lug), the guide's surface from `px2_twin/sims/bolt/guide_real.py`.

## Steps
1. Settle the disagreement: same bolt, both models: when and on which swing does the string come furthest, at what height and speed, and how taut is it then? Say which one to trust and why.
2. Run the model with the guide in the way for 154, 190, 250 and 400 gr, today's clamp and the new one, five bolts near 190 gr. Per run: does it touch, where, with what force and how many times.
3. If it touches: bending of the bar, slope foot and lugs against 6061's fatigue at 25 000 cycles (source it, or use the one the project has), and the pressure on the string's serving in plain words. A few newtons is a "no problem", say so and stop.
4. If something is over u 0.85: a shape fix on the guide (lower front wall, longer slope, larger round) with the same tools and set-up, exact numbers for BOW-EDITS-CAD. The bolt must stay guided (BOLT-GUIDE-REAL's need of 1.35 mm).
5. Correct the wording "only a dry fire's string gets there" in `px2_twin/sims/bolt/test_guide_real.py` and `guide_real.py` if it is wrong; keep the numbers.

## Done when
One table of touches per bolt, a clear yes or no for the guide, the disagreement explained, labels honest.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full
