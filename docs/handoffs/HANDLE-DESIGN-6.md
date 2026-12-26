# HANDLE-DESIGN-6: smaller linkage, bow body flowing into the grip; drawn as solids, not finished

## Result (session 2, 2026-12-26)
Status: continue. The run is on hold at Gabriel's request; the coordinator asked for this handover. **Session 2 ran nothing: no rebuild, solve, check or test.** Only text was written, so every number below is still session 1's.
- **Main change against option 5:** down, the lock no longer sits on the long links' cam. A tongue on the bow body (HandleMiddle) catches a second bar of the key piece, in the middle between the bones. The cam only holds the folded grip, so cam, links and ears shrink.
- **Smaller:** one long link 1590 to 810 mm2, everything behind bow and grip 3159 to 2430 mm2, stand-out behind the bow's face 38.7 to 33.7 mm, cam 45.0 to 27.4 mm across (geometry).
- **Strength so far, largest usable u 0.71** (key, folded lock, one mesh, before its slot was rounded). Not finished.
- **Known fault still in the solids and on the page:** a notch in the lower front corner of the bow body halves and cheeks. The fix is written in `bodies.py` (`BODY_FRONT`), not built. Don't show the page yet.
- Written, never run: the notch fix, the folded solve's support (`fe.py`), `hand.py` (hand sums), size texts in `page.py`.
- `DESIGN.md` is a draft: `@NAMES@` mark missing results, and its text on the shape describes what the rebuild should give, not a checked result.
- **For the coordinator:** the auto-commit 87238bf2 put the two STEP files (55 MB each) on the branch, and it is on `origin`. They are off the tip now, but a normal merge would carry them into main's history. I did not rewrite pushed commits.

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
Python `P=C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe`, in `docs/handles/fold/option6`. Only after the hold is lifted (`C:/PX2work/run2_state/PAUSE` gone).
1. `$P bodies.py "body left,body right,cheek left,cheek right"`; confirm with numbers that the front lower corner is whole and how large the step from body to grip is there. It writes the STEP pair into this folder: move it to `scratch/handle_fold/opt6/` (the current pair, with the notch, is there), don't commit it.
2. Two solves finished on Winder but were never read: `fe_cache/eac4276e96b16c0d` (bow_folded_turn), `add2c3d1b7e37193` (lock_folded, slot rounded). Rerun these cases first: an unchanged input may be picked up; look before solving again.
3. `$P fe.py bow_down bow_down_back bow_folded bow_folded_turn arm_folded lock_folded`, then `$P fe.py lock_folded --fine` (u over 0.6). arm_folded's old result (919 mm) was a free turn; the added support at z -104 must read about 0 N.
4. `$P check.py` (3 min, 0.8 GB), `$P links.py`, `$P loads.py`, `$P hand.py`. Look at the 2.03 mm2 a R1.1 cutter misses on the tongue's outline (session 1's check): real corner or the edge of the test box.
5. `$P page.py` writes `C:/PX2work/scratch/handle_3d/page_v2/`. Check that the size texts change with before / new, the wood switch and the fold; the drawn "29.6 mm" label in `viewer.js` is fixed text.
6. Fill the `@NAMES@` in DESIGN.md and check each worry line against the solids. Then the card picture, `data/fe_fields/manifest.d/HANDLE-DESIGN-6.json`, `needs_human`.
More detail and dead ends: `docs/handoffs/_log/HANDLE-DESIGN-6.md`.
