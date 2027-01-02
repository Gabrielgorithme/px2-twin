# STOP-98A-CAP: no source sets a limit for the rubber stop block; its real weak point is a reel near the soft pass line

## Result (session 1, 2027-01-02)
Status: ready. His CAD, the limits and `rows.json` are unchanged.
- **The cap: no source fits a printed 98A block** for 5 000 single knocks or one overload. Cast and moulded neighbours are allowed 5-25 %. So it stays `assumed`, and 0.40 is above every one of them. Proposed: **0.25** for the 408 N shot (a 95A spring maker's own limit, at the nearest knock rate). 0.60 stays for the one overload (printed 95A cubes came back 93-97 % from 70 %).
- **The squash, second way** (CalculiX, large strain, `simulated`): 408 N shot **0.309** at the softest 98A, 0.142 at the stiffest (law 0.353 / 0.162). 600 N: 0.423 / 0.202.
- **u, 408 N: 0.89 before; against 0.25 now 1.24 softest, 0.83 at a likely reel (`estimate`), 0.57 stiffest.** Against the careful end, 10 %, every 98A is over. u, 600 N: 0.79 before, 0.71 now.
- **No shape fixes the softest:** the best that fits the room still squashes about 0.30-0.33 (law estimate). What fixes it is a reel reading ≥ 110 MPa (2 200 N).
- **New, and more important: the bench pass line (40.3 MPa) did not keep his x1.25.** At that reading the block takes up only x0.85 of the 600 N shot. x1.25 needs 60 on dry steel; the line is now **65 MPa (1 300 N)**, here and in the shopping list. 40.3-65 is "keep the reel, tell the coordinator", not a reject.
- **New: mostly friction keeps the block from sliding out.** The bar is tilted 35° to the lug's face. At friction 0.15 (a little grease) its push drops to 0.39 of the dry one at 6° of turn, with the hook catching on spring spacer A (solved to 6° only), and to about 0.1 without that catch. Smallest shape change: **a lip 0.68 x 1.2 mm over the flat's inner end**, x1.25 again even at 0.15 (from 65 MPa). Room checked. Until then: no grease, in the bench sheet.

Check first: the coupon-to-rubber conversion (below), and the 65 line.

## Numbers
E_c = what the bench coupon reads at 20 %, dry. All block rows: friction 0.3 and a measured printed-95A squeeze curve scaled to the reading (`assumed`), 10 700 nodes; a finer mesh (`finer`) gives the same squash within 1 %. Lip with friction 0.15, other rubbers and frictions: one density.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Squash 408 N, softest 98A (rubber 42.3, coupon reads 57.9) | 0.309 | 0.25 proposed (0.40 before) | 1.24 (0.77) | simulated | `docs/fe/stop_block/squash.json` |
| same, E_c 111 / 200 | 0.207 / 0.142 | same | 0.83 / 0.57 | simulated | same |
| Squash 600 N, softest / 111 / 200 | 0.423 / 0.291 / 0.202 | 0.60 assumed | 0.71 / 0.49 / 0.34 | simulated | same |
| Energy held at 600 N, E_c 40.3 / 57.9 / 65 | x0.85 / x1.22 / x1.37 | ≥ x1.25, real limit, row 15 | **fails** / short / ok | simulated | same |
| E_c for x1.25, by rubber curve and friction 0.3-0.6 | 46-60 (law said 40.3) | | line set at 65 | simulated | same |
| Same, friction 0.15, no lip, hook left out | 650 | | not reachable | simulated | same, `mu15` |
| Push at 6°, friction 0.15 against 0.3, hook and spacer A in | 683 / 1 771 N·mm (rubber reading 65.6) | | 0.39 | simulated, one density | same, `full_slip`, `full_dry` |
| Lip: E_c for x1.25, friction 0.3 / 0.15 | 56 / 65 | | | simulated | same, `toe_fine`, `toe_mu15` (one density) |
| Lip: squash 408 N at the softest | 0.318 | 0.25 proposed | 1.27: no help here | simulated | same |
| Lip to the sear, latched / while the lug presses | 0.35 / 1.27 mm | inward bulge ≤ 0.70 | ok | simulated | `room.json` |
| Outward bulge 408 / 600 N at E_c 65 | 0.89 / 1.22 mm | Tensioner at 1.14 | clear / touches at 600 N only | simulated | `squash.json` |
| Least squash of any shape in the room, W 8.1 / 9.85 | 0.328 / 0.297 | 0.2125 | over | law estimate | `room.json` |

**Sear angle at rest:** first contact stays -33.4° (the lip leaves the landing face alone). Stop at the softest: -43.6° (408 N), -47.1° (600 N); room ends at -48.5°.

## Sources for the squash
| Source | Measured or given for | Value |
|---|---|---|
| Gallagher, design table (gallaghercorp.com) | cast PU, average service, approximate | 95A 10-20 %; **60D (= 98A) 5-10 %** |
| Century Spring, urethane springs (centuryspring.com) | moulded 95A springs | 25 % up to 700 knocks/h; 15 % non-stop |
| Boedeker, Die-Thane guide | cast 95A / 75D | 15 % / 5 % |
| BASF Elastollan, material properties | moulded TPU, no lasting set | 5 % harder, 10 % softer grades |
| Sardinha 2025, doi 10.1108/RPJ-06-2024-0241 | **printed** 95A cubes, one slow squeeze to 70 % | 93-97 % of height back after 2 weeks; one-way infill split |
| Fillamentum Flexfill 98A sheet | the reel itself | 60 Shore D, stretch 318 %; **nothing on squash** |

## Decisions
- 2027-01-02 Decided: propose 0.25, not the careful end 0.10; why: 0.10 is a duty figure for parts that must not take a set, and this block is cheap, looked at and changed. At 0.10 no 98A and no shape passes. The coordinator sets it.
- 2027-01-02 Decided: bench line 40.3 -> 65 MPa; alternative leave it and report; why: 40.3 was there to keep his x1.25 and does not. It is stricter, costs nothing, and the reel is likely to read about 115 (`estimate`). It narrows a bench window, which is normally his call, so 40.3-65 is a hold, not a reject.
- 2027-01-02 Decided: the coupon is solved in the same rubber as the block; why: steel faces grip it, so it reads about 1.4 x the rubber's own stiffness (model check: 47.9 MPa nearly slippery, printed cubes measured 47).
- 2027-01-02 Decided: added bench item 7b (50 squeezes to 25 %, one to 60 %, calliper next day), crossed infill, "no grease", and a change rule for the block; why: with no source, only his own test settles the cap.
- 2027-01-02 Decided: lip proposed, not drawn; alternative a 0.8 mm longer block too (x1.25 from E_c 50, one density; 0.28 mm to the sear): not needed at 65.

## For the coordinator
1. Row 16 of the rules and the two `sear_stop_block_strain` rows: cap 0.25 / 0.60 (`assumed`), values 0.309 / 0.423, if you agree. u 1.24 then shows until the coupon reads ≥ 110.
2. A small CAD task for the lip: part sketch corners (6.20, 2.99), (6.755, 3.383), (6.061, 4.362), (5.506, 3.968), full length; then print. It is a new shape on his part: show him old against new.

Not covered: rate (a real knock is stiffer than the slow curve: safe side for squash), ageing, and whether the hook on spacer A holds a greased block past 6° (the printed spacer is a rigid round there). Dead ends: `_log/STOP-98A-CAP.md`.
