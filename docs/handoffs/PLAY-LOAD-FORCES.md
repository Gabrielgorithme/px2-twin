# PLAY-LOAD-FORCES: in Play the bolt slides in under the arm, and the string, nut, sear, trigger and cable forces are drawn

## Result (session 1, 2026-12-23)
Status: ready, with one acceptance point not met as written (arrows while the hooks hold the string).
Decided: while cocking, Play's arrows show Play's own simulated force, not the timeline's (TOY_DECISIONS D4).
- **Slide.** The Load bolt button slides the bolt 60 mm back along the guide in 0.5 s, under the hold arm, to the nocked place.
  Overlap over the slide (190, 250, 400 gr): 0 mm with every part near it except the guide it rests on, 0.006 mm, the same as nocked.
- **Arrows.** String and cable tension, string on hooks and on nut, nut-sear, sear-trigger; the timeline's switch, scale, colours.
  - Within 1 % of the timeline at rest, cocked, carriage away from the nut, trigger pull (0.04 % worst) and the shot's first
    20 ms (0.7 % worst).
  - **Not within 1 %: hooks holding the string, 0 to 5.0 % higher than the timeline** (hooks force 1.3 to 5.0 %, cables and
    string up to 3.9 %). Two different simulated curves, already exception E1 in `TOY-ACC.md`; each arrow equals Play's own force.
  - Hand-over from hooks to nut (about 3 mm of carriage): Play splits the force between both, the timeline gives it all to the nut.
  - Ring-down after 20 ms: 6 of 116 samples over 1 %, at most 6.5 N (0.6 % of the peak); replay grid.
- **Frame time pulling the lever:** median 24.0 ms before, 24.0 ms after. First pull the same within noise.
- **Bug fixed:** after "Cocked", the drawn string stayed at brace while the numbers said cocked (`setBowHeld` in `live_sample.js`).
Auditor first: the hooks gap above; `toy/arrows.js`; the test `test_play_arrows_and_the_bolt_sliding_in`.

## Numbers
All forces simulated. Play against the timeline of the same page, p2_sized, 250 gr, EA 222.5 kN.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Rest: string / cable tension | 29.8 / 80.2 N, gap 0.00 % | 1 % | met | simulated | test_toy_loads.py |
| Cocked: nut / nut-sear / sear-trigger | 369 / 617 / 249 N, gap 0.00 % | 1 % | met | simulated | same |
| Trigger pull at 3 angles, all arrows | gap at most 0.04 % | 1 % | met | simulated | scratch run, 2 angles in the test |
| Carriage away from the nut, 2 poses | gap at most 0.01 % | 1 % | met | simulated | scratch run |
| Shot, 0 to 20 ms, string and cables | gap at most 0.67 % | 1 % | met | simulated | test_toy_loads.py |
| Ring-down, 20 to 138 ms | 6 of 116 samples over 1 %, worst 6.5 N (cable, 84 ms) | 1 % | not met there | simulated | scratch run |
| Hooks force, carriage x -53.5 / -143 / -181.6 | 6.6 / 178 / 390 N, gap +1.3 / +3.3 / +5.0 % | 1 % | **not met** (D4, E1) | simulated | scratch run |
| String / cable tension on the hooks | gap 0.1 to 3.9 % / 0.0 to 3.9 % | 1 % | **not met** above 80 to 110 mm of stroke | simulated | scratch run |
| Arrow against Play's own force on the hooks | under 1e-9 | equal | met | simulated | test_toy_loads.py |
| Slide: time, travel | 0.5 s, 60 mm | about 0.5 s | met | assumed (display rule) | toy/mode.js |
| Slide: overlap with the hold arm, nut, plates, string | 0 mm | 0 | met | geometry on the drawn meshes, 15 heights | scratch run |
| Slide: overlap with the guide | 0.006 mm, same nocked | 0 | mesh rounding | geometry | same |
| Arm lift at the end of the slide | 0.54 deg | - | - | display rule (SMALL-MOVERS) | movers_rule file |

Frame time, before and after in alternation (3 sessions of 10 s and 6 first pulls each; graphics card; PC at 100 % CPU from other work):

| Quantity | Before | After | Label |
|---|---|---|---|
| Lever moving, median of each session | 23.9, 24.0, 24.1 ms | 24.0, 23.6, 24.0 ms | measured |
| Lever moving, worst of each session | 468, 504, 844 ms | 277, 609, 310 ms | measured |
| First pull, median of each | 32.3 to 34.6 ms | 31.0 to 33.6 ms | measured |
| First pull, page's own work in its heaviest frame | 42.0 to 57.0 ms | 42.8 to 51.3 ms | measured |
| Arrow update stage, median | 0.2 ms | 0.2 ms | measured |

These counts can show a change of about 1 ms in the median. They cannot show a small change in the worst frame: that one is set by
the load of the PC.

## Decisions
- 2026-12-23 Decided: on the hooks, the arrows show Play's own force; alternative the timeline's values, which would meet the 1 % but
  put an arrow up to 5 % off the force Play states beside it, on a cam drawn elsewhere; why D4 already chose the hooks curve for Play.
- 2026-12-23 Decided: with the trigger pulled, nut-sear and sear-trigger come from the timeline's samples at the same trigger angle;
  alternative Play's finger model (nut-sear about 532 N against 617 N, E6); why it matches the timeline, joins the cocked value without
  a jump and is the higher load. The arrow's source text says so.
- 2026-12-23 Decided: the arrows live in `payload.arrows`, beside the live sample's `forces`; why the 2D windows and FE loads read that list.
- 2026-12-23 Decided: the slide is a drawing: the bolt counts as loaded from the click, a break during it puts the bolt on the string at
  once. "Ready" and `PX2V.toy.loadBolt()` place it directly, as before. Marked by a "≈" beside the button, shown only with a bolt loaded.
- 2026-12-23 Decided: hover, pin and the family switches read Play's frame while Play is on (they read the timeline's hidden frame).

## Next steps
None.
