# HANDLE-DESIGN-6: smaller linkage, bow body flowing into the grip; drawn as solids, not finished

## Result (session 1, 2026-12-26)
Status: continue. Stopped at the 180 min ceiling; paused by the coordinator from 11:04 on.
- **Main change against option 5:** down, the lock no longer sits on the long links' cam. A tongue on the bow body (HandleMiddle) catches a second bar of the key piece, in the middle between the bones. The cam only holds the folded grip, so cam, links and ears shrink.
- **Smaller:** one long link 1590 to 810 mm2, everything behind bow and grip 3159 to 2430 mm2, stand-out behind the bow's face 38.7 to 33.7 mm, cam 45.0 to 27.4 mm across (geometry).
- **Strength so far, largest usable u 0.71** (key, folded lock, one mesh, before its slot was rounded). Not finished: see Next steps 2 and 3.
- **Known fault in the solids and on the page:** the lower front corner of both bow body halves and wood cheeks has a notch bitten out. Cause: they are trimmed with the grip's ovals, whose top I narrowed. Don't show the page or the STEP files yet.
- Overlap and corner checks (`numbers.json`, `checks`) are from an earlier shape; the rerun was stopped half way.
- Not started: DESIGN.md, card picture, study manifest. Nothing in his CAD, the twin or option 5 was changed.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Tongue on the bow body, knock down (195 degrees) | 291 / 290 MPa, two meshes | 460, u 0.85 | u 0.63 | simulated, converged | fe.json body_down |
| Tongue / bones / key / short link, same knock, contact | 269 / 143 / 158 / 160 MPa | same | u 0.59 / 0.31 / 0.34 / 0.35 | simulated, one density | fe.json tongue_down |
| Key / bones / cam, folded lock (135 degrees) | 327 / 186 / 138 MPa | same | u 0.71 / 0.41 / 0.30 | simulated, one density, slot's inner edge still sharp | fe.json lock_folded |
| Bow piece, folded, pushed back (240 degrees) | 167 MPa | same | u 0.36 | simulated, one density, linear | fe.json bow_folded_back |
| 150 N sideways, down / folded: bones | 143 / 138 MPa | same | u 0.31 / 0.30 | simulated, one density, load assumed | fe.json side_* |
| Same: long link / short link / pins, worst | 91 / 118 / 86 MPa | 460; pins 1100 | u 0.20 / 0.26 / 0.08 | same | fe.json side_* |
| Largest forces: tongue / key / pin A0 | 1533 / 987 / 3118 N | - | - | hand calc. | loads.json |
| Short-of-home band, down / folded | 1.0 to 3.25 / 0.75 to 2.0 mm | option 5: 3.0 to 6.0 / 1.0 to 2.25 | not wider | simulated, flat | numbers.json |
| Nearest part to the arm's sweep, folded (tongue) | 5.8 mm | 2 | 3.8 | geometry, side view | dims.json |
| Large hand folded, to the links / overlap with the cam, down | 1.1 mm / 24 mm2 | option 5: 0.9 / 112 | - | geometry | dims.json |
| Mass with / without wood | 617 / 562 g | - | - | simulated (volumes) | numbers.json |

The mass now includes the bow body halves, middle and cheeks, so it is not comparable with option 5's 406 g.

## Decisions
- 12-26 Decided: down lock on a central tongue of the bow body; alternative the cam for both locks; why: the cam carried 74 N m down against about 11 folded, which forced its size.
- 12-26 Decided: the grip's ovals carry on up into the bow body, wood cheeks in two-level pockets; why: option 5 cut the body flat, 47 mm wide over a 29 mm grip.
- 12-26 Decided: the forward flare at the top of the grip taken off; why: a sharp beak in front of the body. Its side effect is the notch above.
- 12-26 Decided: each pin fixed in its link (A0, A in the short one, B, B0 in the long ones) with Loctite 641 and an M3 set screw on a small flat as a positive stop, six in all; alternative glue alone; why: option 5's pin B stood at u 0.82 greased, 1.37 dry (hand calc.).
- 12-26 Decided: ears run higher into the plate with an R4 round, and the outside round follows the plate; why: a sharp corner there, at u 1.2 under a support that later proved to be on the wrong side. Kept because it adds margin.
- 12-26 Decided: `fe.py` picks the side where the plate rests on the bow from the sign of the foot moment; why: with the side set by hand the support pulled the plate, which a touching face can't do.
- 12-26 Decided: key slot's inner edge rounded R1 as well; why: the key's peak sits there.

## Next steps
Python `P=C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe`, in `docs/handles/fold/option6`. The pause file `C:/PX2work/run2_state/PAUSE` was still there at 12:33: wait for GO.
1. Notch: `bodies.outside_flow()` must trim with ovals wider in front than the grip's (old v1: 50, 46, 43, 41.2, 40.7, 40.3 mm at u -26 to 3), not with `grip_loft()` as it is. Then `$P bodies.py "body left,body right,cheek left,cheek right"`.
2. Two solves finished on Winder but were never read, their waiting scripts were stopped: `fe_cache/eac4276e96b16c0d` (bow_folded_turn), `add2c3d1b7e37193` (lock_folded, slot rounded). Try to read their .frd before solving again. They are not in fe.json.
3. `arm_folded` (46635264675d49e2) is not a result: the grip turned freely, 919 mm. On the seat the key carries nothing; hold the turn lightly in `grip_case`. Then run `$P fe.py bow_down bow_down_back bow_folded arm_folded` and `$P fe.py lock_folded --fine` (u over 0.6). Their old entries were taken out of fe.json, the three bow ones for the wrong support side.
4. `$P check.py` (3 min, 0.8 GB), `$P links.py`, `$P loads.py`; glue and set screws under the sideways push, cocking fatigue, play at the grip end, spring and thumb force (hand calc.).
5. `$P page.py` writes `C:/PX2work/scratch/handle_3d/page_v2/`; before / new, wood on top and folding work. Still open there: the size texts for "new" are not checked.
6. DESIGN.md: worries 1 to 11 one line each, mock-up list, delete / edit / keep list of today's part, set-ups and parts old against new. Then card picture, `data/fe_fields/manifest.d/HANDLE-DESIGN-6.json`, `needs_human`.
7. STEP pair: 55 MB each, not committed. Make it smaller (the knurl borders and wood carry most of it, not checked) or keep it in scratch.
More detail and dead ends: `docs/handoffs/_log/HANDLE-DESIGN-6.md`.
