# HANDLE-KEY-SEAT: folded, ten minutes of blue and file seat the key on both sides; handle down, the hook's lip needs a slight barrel shape

## Result (session 1, 2026-12-29)
Status: continue: the two cures still need their finer mesh. All stresses simulated, 400 N knock at the toe (assumed), yield 460 MPa, no friction.
- **Springs: yes.** They push the key the extra 0.67 mm with 9 to 17 times the drag, folded and down (hand calc.; springs, friction 0.1 to 0.2 and masses assumed, springs not bought).
- **Folded: not safe as milled.** Four places can differ left to right, 0.05 mm each (assumed): 0.10 likely, 0.20 at worst. At 0.20 one side carries all 1089 N and the key reads u 0.96, over the 0.85 target and still climbing (0.72 on the coarser mesh). At 0.10 both sides carry, 843 / 242 N.
- **Folded cure, a fitting step:** blue, then file the marked flank until a 0.05 feeler no longer goes in on the bare side. Tight side about 694 N, key about u 0.61 (scaled by hand, not solved). No part changes.
- **Down: both sides always carry, but the lip of the bow body's hook is over the target as drawn:** u 1.2 to 1.3 in a tiny spot at its front end, with 0.02 or 0.05 mm of error. Edges rounded R1.0, or a crown across only, do not cure it (1.31).
- **Cure: the lip slightly round both ways.** At 0.05 mm error: lip u 0.78 (was 1.35), key 0.76, halves 0.72 / 0.66. One density.
- Bench lines (blue, 0.10 feeler, rattle) are in `CHANGE_LOG.md` and `changes.md`.
- Auditor first: `seat.json` (`folded_left_20`, `downB_left_5`), and that its `down_left_5` row is from an earlier version of the script (below).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Springs at 0.67 mm past drawn, against drag | 16.0 N against 0.9 to 1.7 | push > drag | 9 to 17 times | hand calc., inputs assumed | `docs/handles/key_seat/push.json` |
| Same at 1.0 mm past, end of the slots | 15.5 N | same | 9 to 17 times | same | same |
| Same, down, 0.08 mm past | 16.9 N against 1.0 to 1.8 | same | 9 to 17 times | same | same |
| Drag that would stop it (dirt, burr) | about 14 N | - | - | same | same |
| Folded, no error: key / links / halves | 181 / 177 / 176 MPa; sides 543 / 545 N | 460 yield | 0.40 / 0.39 / 0.38 | simulated, one density | `docs/fe/handle_key_seat/seat.json`, `folded_left_0` |
| Folded, 0.10 mm: link / key / half | 260 / 252 / 251 MPa; sides 843 / 242 N | 460 | 0.57 / 0.55 / 0.55; key about 0.74 scaled from the finer mesh below | one density, not converged | `folded_left_10` |
| Folded, 0.20 mm: key / link / half | 332 / 318 / 263 MPa; sides 1089 / 0 N | 460 | 0.72 / 0.69 / 0.57 | one density, not converged | `folded_left_20` |
| **Same, elements 0.15 mm at the hot spots: key / link / half** | **441 / 347 / 280 MPa** | 460 | **0.96 / 0.75 / 0.61** | simulated, not converged | `folded_left_20_spot` |
| Folded, 0.05 mm: tight side; key | about 694 N; 281 MPa | 460 | about 0.61 | by hand, 441 MPa scaled by load | here |
| Down, 0.02 mm, lip as drawn: lip / halves / key | 560 / 355 / 350 MPa | 460 | 1.22 / 0.77 / 0.76 | one density, lip not converged | `down_left_2` |
| Down, 0.05 mm, lip as drawn: lip / halves / key | 619 / 339 / 356 | 460 | 1.35 / 0.74 / 0.78 | same, earlier script | `down_left_5` |
| Down, 0.05, lip edges R1.0: lip / key | 602 / 474 | 460 | 1.31 / 1.03 | one density | `downR_left_5` |
| Down, 0.05, lip crowned across R100: lip / key | 603 / 339 | 460 | 1.31 / 0.74 | one density | `downC_left_5` |
| **Down, 0.05, lip round both ways: lip / key / halves** | **359 / 352 / 331 and 304**; contact 574 MPa | 460 | **0.78 / 0.76 / 0.72 and 0.66** | simulated, one density | `downB_left_5` |
| Wedge: key travel per 0.05 mm of flank | 0.7 mm | 1.0 to the slots' end | - | hand calc. | `push.json` |

**Size for HANDLE-LOOK-CAD (`HandleMiddle`, the hook's lip; now a flat 8.0 wide and 3.2 mm long):** barrel R60 along the lip, R100 across, highest on the middle line 1.6 mm behind the flat's front end. That takes off 0.07 mm at the two long edges, 0.02 at the front end, nothing on top. Ball end mill, same set-up. The rest of the hook stays.

**Why the lip was missed:** the half model read 0.64 there with coarser elements. The peak sits where the flat runs into the R0.4 round at the tip (x -303.2). It is there with only 0.02 mm of error, so most of it probably comes from the drawn shape, not from milling errors; a solve with no error at all was not run.

**What the model leaves out:** play in the pins (it would let the loose side help earlier); slip between the halves at their screws; the right side as the tight one; a down case at 0.10 mm. The error is put in the slot of one half, since what counts is only the left to right difference. In `folded_left_10` the loose half's bores were probably only partly picked; the moment it carries is still 0.996 of the statics. The contact peak of 2801 MPa in `folded_left_20` is one small spot on the side that carries 0 N; that half reads 0.34.

**`down_left_5`** was solved with the first version of the script (springs tied to the ground, coarser lip). Its lip number is only used as "over the limit", which `down_left_2`, on the current script, shows too.

## Decisions
- 12-29 Decided: folded, fit by blue and file, no change of shape; alternatives both slots cut in one clamping (does not remove all four differences), a rounded flank or key edge (not tried); why: ten minutes, no new part, and it corrects all four at once.
- 12-29 Decided: 0.05 mm feeler as the limit at the bench; alternative 0.10; why: 0.10 scales to about 0.74 on a peak that still climbs, 0.05 to about 0.61.
- 12-29 Decided: blue before filing the short link's flat; why: 0.05 mm off a flank costs 0.7 mm of the key's 1 mm.
- 12-29 Decided: barrel-shaped lip; alternatives edges R1.0, crown across only; why: only a shape that also falls away at the front end lowers the peak. Added strength, no added set-up, so it needs no question (lock, 12-21).

## Next steps
1. Two solves, about 12 min each on Winder: `python docs/fe/handle_key_seat/seat.py folded_left_5 downB_left_5 --spot` -> rows `*_spot` in `seat.json`. The first checks the feeler's 0.05 mm (expected about u 0.61), the second the shaped lip against its 0.78 (its mesh is checked: 194 464 nodes).
2. If `folded_left_5_spot` is over 0.85, round the long edge of the key's low face where it peaks (-315.3, 5.0, -39.4), same set-up, and solve `folded_left_20 --spot` again.
3. If `downB_left_5_spot` is within 5 % and under 0.85, the lip size above is final for HANDLE-LOOK-CAD. If not, try a longer radius along the lip (R100).
4. Then Status ready. Springs and bench lines are done; no CAD was touched.
