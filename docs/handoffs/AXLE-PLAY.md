# AXLE-PLAY: with the limb's real play the axle is strong enough, but the clamp gets too near the cam in a dry fire; axle 26.3 instead of 26.1, pocket opening stays 0.10

## Result (sessions 1 and 2, 2026-12-28)
Status: ready. The CalculiX cross-check of the clamp's pocket (spec step 4) is split off by the coordinator (2026-12-28): it was sent twice and never left Winder's queue. It runs before BOW-EDITS-CAD draws the pocket, as AXLE-PRESS-CHECK. Until then the pocket stresses 63.9 (shot) and 96.8 MPa (dry fire) rest on one solver. The answer below doesn't wait for it (see "How sure").
- **For BOW-EDITS-CAD: pocket ends opened 0.10 mm (0.05-0.15), as LIMB-PRESS. Axle drawn 26.2, cut 26.3 +-0.1** (= both bores' measured depths + 9.2 + 0 to 0.2), ends R1 as before.
- **Why longer:** at 26.1 the lighter clamp with the opened pocket comes 0.37 of the 0.40 mm towards the cam in a dry fire; at 26.0 it touches (0.41). At 26.3: 0.25; over 26.2-26.4: 0.31-0.20. On heavier loads (rule 28's 4750 N, AXLE-BEND's traces) 0.34 at worst, 0.06 left.
- **At 26.3-26.4 the axle is up to 0.2 longer than the room between the bore floors.** It holds the clamps up to 0.1 mm further out each; that costs 31-34 N on its ends at full draw.
- **Today's bow, axle 26.1:** its limb's play already takes the clamp to 0.38 mm (LIMBCLAMP-ONE's loads) or 0.44 (AXLE-BEND's: it touches), not the 0.30 recorded. 26.3 gives 0.28 / 0.34.
- **Axle bending at 26.3:** shot 415 MPa (606 with AXLE-BEND's higher load), u 0.44 (0.64) of 951.6; dry fire 1460 (1652), u 0.46 (0.52) of 3150.
- **Limb strain at full draw:** 0.737 + 0.016 = 0.753 % of 0.77 %. Play lowers it slightly.
CAD, limits and tests unchanged. All `simulated`. Auditor first: `play` in `docs/axle_bend/dyn.py`, `docs/axle_play/joint.py`, `curves.json` (its check against `press.json`).

## Old against new
"Towards the cam": 0.40 is contact, the cam left out of the way. No friction; with 0.15 the stress moves by at most 6 %, the distance by at most 0.02 (0.04 at full draw).
Loads: AB = AXLE-BEND's traces (1814 / 4535 N); LO = LIMBCLAMP-ONE's own (today 1509 / 4695 N, one-piece 1339 / 4422 N).
| Clamp, pocket, axle | Loads | Shot: MPa (u) / towards the cam | Dry fire: MPa (u) / towards the cam |
|---|---|---|---|
| Today, limb held (AXLE-BEND, 26.1) | AB | 526 (0.55) / 0.15 | 1696 (0.54) / 0.30 |
| Same through the new joint, no play: check | AB | 528 / 0.15 | 1709 / 0.31 |
| Today, real play, 26.1 | AB | 629 (0.66) / 0.24 | **1902 (0.60) / 0.44: touches** |
| Same | LO | 517 (0.54) / 0.23 | 1736 (0.55) / 0.38 |
| One-piece, not opened, 26.1 | LO | 396 (0.42) / 0.20 | 1439 (0.46) / 0.34 |
| One-piece, opened 0.05, 26.1 | LO | 414 (0.44) / 0.21 | 1455 (0.46) / 0.35 |
| One-piece, opened 0.10, 26.1 | LO | 409 (0.43) / 0.21 | 1488 (0.47) / **0.37** |
| Same | AB | 606 (0.64) / 0.24 | 1668 (0.53) / **0.39** |
| **One-piece, opened 0.10, 26.3** | LO | **415 (0.44) / 0.11** | **1460 (0.46) / 0.25** |
| Same | AB | 606 (0.64) / 0.13 | 1652 (0.52) / 0.29 |
| Same, 26.2 / 26.4 (ends of the tolerance) | LO | 408 / 0.16; 406 / 0.06 | 1481 / 0.31; 1453 / 0.20 |
| Same, 26.2 / 26.4, dry fire raised to 4750 N | LO | - | 1580 (0.50) / 0.33; 1555 / 0.22 |

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Full draw, final: bending; towards the cam | 216 MPa; 0.05 mm | 951.6; 0.40 | 0.23; 0.35 left | simulated | `docs/axle_play/results.json` |
| Limb strain at full draw, final | 0.753 % at most | 0.77 % | 0.98 | simulated; 0.737 from fe_limb_results.json | same |
| Axle's end on the bore floor, dry fire, final | 715 N (1226 AB), about 190 (320) MPa | 460 | 0.41 (0.70) | simulated / hand, AXLE-BEND's 3.8 mm2 | same |
| Highest couple on the limb's end, shot / dry, any play case | 8.7 / 23.0 N m | 10.4 / 22.4 used by LIMB-PRESS | shot covered; dry 3 % over in one case | simulated | same |
| Limb's turn against `press.json`, 12 cases | within about 5 % | - | - | simulated | `curves.json` |

**How the play works:** the limb's end sits flat on the pocket's floor and does not turn until the couple passes about 4.5 mm x the axle force; then it turns 5 to 9 mrad almost freely until its two edges touch. The limb then holds the clamp less, so the axle bends more and the clamp leans more.

**How sure:** single changes to the final case (`final, ...` in `results.json`) leave the dry fire at 0.21-0.33 mm and 1430-1600 MPa. Making the pocket turn 25 % more moves the distance by 0.01 mm, so the cross-check of the pocket's pressures can't change the length. Worst pair, a bore bed half as stiff and 0.04 clearance: 0.38 at 26.3; at 26.2 and 4750 N it would touch (0.44). AXLE-BEND's worst pair touched too.
Not modelled: any play of the limb about its own length (4 mrad of it, tried, changes under 0.01 mm); the cam's outline (its flat face is taken as reaching under every corner, safe side). The cap is his current one: AXLE-CAP-FLUSH may change the clamp's weight.

## Decisions
- 2026-12-28 Decided: the opening stays 0.10; alternative 0.05; why: 0.05 gives back only 0.01-0.02 mm and costs the limb u 0.60 -> 0.67.
- 2026-12-28 Decided: axle 26.3 +-0.1; alternatives 26.2 +-0.1 (0.03 left at its short end, under the 0.05 asked), the clamp's face relieved (a 0.5 mm edge cut gains about 0.015); why: nothing is bought, same cuts, and 0.1 is what his garage holds on hard steel.
- 2026-12-28 Decided: drawn 26.2, so that the CAD shows contact and no overlap; the +0.2 is in the note for cutting.
- 2026-12-28 Decided: `dyn.py` keeps its old path when `play` is not given (525.5 and 1696.2 MPa come back exactly); the lighter clamp's inertia is worked out from its solid.

## Next steps
Only the cross-check is left (spec step 4); no solve has started yet. Session 1: both requests waited about 2 h. Session 2: sent 11:28, set aside at some point from 11:38 to 11:51 by the coordinator's `front_pids.py`, which lets other tasks' solves go first; still aside at 12:31 with more solves ahead, so withdrawn (both are `cancelled_req_*` in the queue, their processes stopped).
1. Another session that just waits will fail the same way. A solve takes 46 to 70 min on this mesh, one at a time in the long lane, and a background command here ends after 2 hours. Start it only when the coordinator puts these two in front with `front_pids.py`, or at night with the long lane empty.
2. `python -m docs.axle_play.crosscheck_one shot` and `... dry`, each in its own background process (44 000 nodes, 3.8 GB or more: too big for this PC). The meshes are cached, so each is in the queue within seconds. The coarser mesh is no substitute: LIMB-PRESS found it 8 to 31 % off. Nor is the short lane: it is for 5-minute solves.
3. Each writes `docs/axle_play/crosscheck_<shot|dry>.json` with `mean_1mm_MPa`: `press.json`'s value (63.9 shot, 96.8 dry), CalculiX's, and CalculiX's scaled to the same force on the axle-side wall. Within about 10 %, or say why not. Add the two numbers to the table and set the status to ready.
