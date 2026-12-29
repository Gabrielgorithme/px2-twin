# DECK-HITS: yes, the outer plates stand the string's taps for 25 000 cycles, no shape change

## Result (session 2, 2026-12-28)
Status: ready. All `simulated` on `assumed` inputs unless said; limb E 37 GPa, 7075-T6 (460 yield, 338 fatigue from 0 to max, rule 24).
- **Holds.** The governing spot is the rear end of OutPlateV2's upper slot. Average shot: u 0.38 over the 32 shots of 154 to 400 gr, 0.40 over the 18 input sets. Every shot as bad as the worst run: 0.61 (400 gr). Target 0.85.
- The top strip is at 0.24 on average and 0.34 for the worst run. The slot's front end, a fourth spot, is at 0.24 and 0.36.
- **Front lock: not touched in any of the 53 runs.** If it took the hardest hit of all alone (946 N): about 0.38 in its body and 0.28 in its screw, by hand.
- **What could make it worse:** less damping. At 0.3 % instead of 1 % the worst run goes to 0.80, the average shot to 0.58. Only when the leaning string, its place on the plate's edge, 0.3 % damping and the worst repeat every shot are all piled up does it pass the target: 0.87, still under 1.
- Cocking does not add to it: cocking's own worst spot (262 MPa, u 0.78) is on the other side of the same slot end, where the taps give about 1 % of their stress.
- **Not solved:** the two FE cases with the string on the plate's outer edge (`edge_100`, `edge_43`). They were set aside in Winder's queue. A hand factor of 1.05 stands in for them.
- **STRING-FRONT's runs do not all repeat:** 1 of the 5 I ran again came out the same; 4 part from the saved run after 12 to 19 ms. Read them as a crowd.

Check first: `strength.py` `ring`, `spots`, `edge_factor`; the damping (assumed).

## The table
25 000 cycles (5 000 shots x 5). Peak: median run / worst run, MPa. u in fatigue. `docs/deck_hits/strength.json`; simulated, one density but for the rear end.

| Spot | Peak, all bolts | u, average shot: 190 gr group / all bolts / input sets | u, every shot as the worst run: same three | same, damping 0.3 %: average (highest group) / worst |
|---|---|---|---|---|
| Top strip, lower edge | 31 / 83 | 0.14 / 0.21 / 0.22 | 0.18 / 0.33 / 0.30 | 0.30 / 0.41 |
| Top strip, under the string | 36 / 92 | 0.16 / 0.21 / 0.24 | 0.19 / 0.34 / 0.33 | 0.31 / 0.41 |
| **Slot's rear end** | 52 / 167 | 0.27 / 0.38 / 0.40 | 0.33 / **0.61** / 0.53 | 0.58 / **0.80** |
| Slot's front end | 34 / 88 | 0.16 / 0.23 / 0.24 | 0.21 / 0.36 / 0.33 | 0.34 / 0.46 |
| Front lock | not touched, 53 runs | 0 | 0 | hand bound: body 128 MPa, 0.38; screw shear 104 of 369 MPa, 0.28 |

190 gr group: 10 runs, 186 to 194 gr. All bolts: 32 runs. Input sets: 18 runs. Against yield the highest is 0.36 at the rear end.
Front lock: DRYFIRE-HITS' hand numbers for 1720 N (233 and 190 MPa) scaled to 946 N; the screw is static only.

## Checks and variations
| Quantity | Value | Label | Source |
|---|---|---|---|
| Slot's rear end, FE against the fit used | within 7 % (loads at x -35 to -140) | simulated | `strength.json` |
| Slot's front end, same | within 6 % where the stress is over 180 MPa per 100 N | simulated | same |
| Strip's give, FE / beam, 100 N at x -100: down, sideways | 2.91 / 2.72 mm, 13.8 / 12.5 mm | simulated | same |
| Slot's rear end on GUIDE-HOLD's mesh, two densities within 5 % | 566.9 MPa, here 566.9 | simulated, converged | `docs/dryfire/guide_hold/plate_fe.json` `out_middle_today` |
| String's slope across the plate while it pushes, median / steepest | 0.06 / 0.54 | simulated, 5 runs | `lean.json` |
| Hardest side push on one plate, same 5 runs | 37.5 N | simulated | `strength.json` |
| Rear end, 400 gr old: straight / leaning / leaning on the edge | 0.61 / 0.61 / 0.64 | simulated; the edge by hand | same |
| Rear end, worst repeat (`draw 11`): straight / leaning on the edge / and 0.3 % damping | 0.62 / 0.66 / 0.87 | same | same |
| Cocking at the taps' spot: rear end / front end / strip | 27 / 9 / 12 MPa | simulated | `cocking.json` |
| Wall stiffness 1e5 / 1e7 N/m, one run each | 0.31 / 0.26 | simulated | `strength.json` |

## Limits
- The hits stop at 80 ms; after that only the ringing is counted. By then they have faded (STRING-FRONT: 66 N on the guide in the last 20 ms).
- The string's local press on the plate's edge is not solved. By hand it is about 150 to 250 MPa: at most a polished edge.
- Hits ahead of x -12 come in 4 runs only: 145 N at most on the inner plate's notch edge, 93 N on the carriage. In the model the notch is also cut in OutPlateV2, which really is solid there and holds the string higher.

## Decisions
- 2026-12-28 Decided: no shape change; why: every spot is under 0.85, also with every shot as the worst run.
- 2026-12-28 Decided: reuse STRING-FRONT's 53 runs; alternative new runs; why: same bow, same CAD.
- 2026-12-28 Decided: use GUIDE-HOLD's solid of OutPlateV2; why: his file has the same SHA-256 (68751e4c...) in the 12-25 and 12-27 CAD records.
- 2026-12-28 Decided: slot ends from FE tensors as moment and shear of the strip, so one set of still solves serves every run.
- 2026-12-28 Decided: GUIDE-HOLD's two densities serve as the second mesh for the rear end; alternative three finer solves here; why: same solid, spot and load, and Winder's queue is full.
- 2026-12-28 Decided: runs that do not repeat are kept as extra runs with their own hits; why: the later swings are chaotic.
- 2026-12-28 Decided: the pile-up at 0.87 does not call for a shape change; why: it takes four worst cases at once in every one of 25 000 cycles.

## Next steps
None needed. The two edge requests still lie in Winder's queue as `aside_req_1798467123314_5484_17c902e2` and `aside_req_1798467146817_21536_7e549e15`; nothing waits for them any more. If Winder has room: `python -m docs.deck_hits.plate_fe 1 edge_100 edge_43`, then `python -m docs.deck_hits.strength 3` (8 min) replaces the hand factor by itself.
Inputs not in git: `scratch/settle/string_front`, `scratch/settle/distance_px2_2026-12-27.npz`, `scratch/gh`, `scratch/gh_branch` (also in `C:/PX2work/wt2/w5/scratch`).
