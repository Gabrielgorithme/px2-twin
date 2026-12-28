# DECK-HITS: half done, no verdict yet; first look says the outer plates' slot end is far from yield

## Result (session 1, 2026-12-28)
Status: continue. Put on hold by the coordinator at 11:41 for a safety task; nothing failed.
- **No fatigue number yet.** The acceptance table (three spots, average and worst shot) is still to be made.
- Done: the hits sorted by place and part; the strip's dynamics as a beam; 9 of 18 still-load FE cases of today's OutPlateV2.
- **First look, slot's rear end:** 83 MPa in `190 gr new`, 146 MPa in `draw 01` (946 N on both plates, the hardest hit of all runs), against 460 yield and 338 fatigue from 0 to max. This is the beam's stress times one FE factor (567 / 409), by hand; cycles are not counted, and only these two runs were looked at.
- **Front lock: no run touches it.** The model has no contact place on it, so this is read from the string's middle: one run of 53 (`draw 09`) passes over it, lowest z 25.2 against 24.34 to touch.
- `docs/deck_hits/strength.py` is written but **never run end to end**: check it before trusting it.

## Numbers
| Quantity | Value | Label | Source |
|---|---|---|---|
| Hardest push on both plates at y 11.5: `190 gr new` / worst of all | 322 N at x -39.9 / 946 N at x -43.1 | simulated | STRING-FRONT's runs |
| Beam bending at the slot's rear end, same two runs | 59.7 / 105 MPa | simulated, beam | `strength.py` `ring` |
| `ring` against the older stepping (`parts.Beam.run`), `190 gr new` | 59.7 / 59.3 MPa | check | - |
| Strip's own frequency | 798 Hz | simulated, beam | `strength.py` `beam` |
| FE, still 100 N at x -100: slot's rear end / front end | 567 / 308 MPa | simulated, one density | `docs/deck_hits/plate_fe.json` |
| FE, highest front end so far (100 N at x -60) | 405 MPa | simulated, one density | same |
| Strip moves under 100 N at x -100, FE / beam | 2.91 / 2.72 mm | simulated | same |

## What the hits land on
- At y 11.5 nearly all land on the plates' flat top (z 23), mostly x -35 to -50.
- Ahead of x -12 only 4 runs hit anything at y 4.5 or 11.5: `154 gr E35 new`, `154 gr old`, `250 gr old`, `draw 09`. Hardest 145 N, on the inner plate's notch edge; hardest on the carriage 93 N.
- The model's deck outline leaves OutPlateV2 out (`swing/model.py` `DECK`), so there the string dips into the notch at y 11.5, where OutPlateV2 is really solid up to z 23.

## Decisions
- 2026-12-28 Decided: reuse STRING-FRONT's 53 runs; alternative new runs; why: same bow, same CAD.
- 2026-12-28 Decided: use GUIDE-HOLD's solid of OutPlateV2; why: his file has the same SHA-256 (68751e4c...) in the 12-25 and 12-27 CAD records.
- 2026-12-28 Decided: slot ends from FE tensors as moment and shear of the strip, so one set of still solves serves every run.
- 2026-12-28 Decided: the slot's front end (x -12, z 18.9) is read as a fourth spot; why: FE gives more there than at the rear end for pushes ahead of about x -65.

## Next steps
1. Inputs, not in git: `scratch/settle/string_front/*.npz` and `scratch/settle/distance_px2_2026-12-27.npz` (copied from `C:/PX2work/wt2/w2/scratch/settle`, the same as in w3), `scratch/gh/out.brep`, `scratch/gh_branch`.
2. `python -m docs.deck_hits.plate_fe 1 down_25 down_15 side_140 side_100 side_60 side_43 side_30 edge_100 edge_43` (about 45 s each). The other 9 `down` cases are solved and cached; their keys are in `plate_fe.json`. `down_25` may have been cut off mid-solve.
3. `python -m docs.deck_hits.strength 3`, then check: beam against FE give, fit against FE at both slot ends, the sign of the top edge's stress.
4. Not covered yet: the string leaning on the plate's outer edge or pushing sideways. `side_` and `edge_` give the stress; the string's slope at the hit is not in the saved runs, so re-run the worst few with `snap` kept.
5. Front lock: a hand bound under the hardest push. Second mesh only where u is 0.6 or more.
6. Over u 0.85: the smallest shape change, as a proposal; his visible edges stay.
