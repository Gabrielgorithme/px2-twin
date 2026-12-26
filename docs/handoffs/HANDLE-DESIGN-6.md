# HANDLE-DESIGN-6: smaller linkage, bow body flowing into the grip; solids rebuilt, three solves and the page open

## Result (session 3, 2026-12-26)
Status: continue. Gabriel paused the run again; the coordinator asked for this handover. No fault stopped it.
- **All solids are rebuilt from the current shape and the notch is gone.** Before this, the wood and the core in the cache were older than `links.py`. The wood's front edge now meets the bow body's front edge at the joint (x -253 both; the old wood stuck out about 11 mm).
- Step in width at the joint, body wider than wood per side: right 0.3 to 0.6 mm in the middle, 1.0 to 2.2 mm towards both ends; left the same, but up to 7.2 mm over the thumb hollow (geometry). Not decided whether to smooth it.
- **Strength, largest u 0.63** (tongue on the bow body, two meshes, 0.8 % apart). The key at the folded lock fell from u 0.71 to 0.47 once its slot was rounded.
- **Not solved on the final shape: `arm_folded` (no valid result at all), `tongue_down` and `side_down`** (older values stand, from before the slot's rounding; the mesher crashed on the new `side_down`).
- `check.py` and `links.py` ran on the new solids: over the motion only two pin holes overlap, by under 1 mm3.
- **The page still shows the old solids. Don't show it.** `loads.py`, `hand.py` and `page.py` were not run; `DESIGN.md` is still a draft with `@NAMES@`.
- **For the coordinator:** commit 87238bf2 carries two 55 MB STEP files and is on `origin`; a normal merge puts them into main's history. I did not rewrite pushed commits.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Tongue on the bow body, knock down (195 degrees) | 287 / 290 MPa (final shape / finer mesh, before) | 460, u 0.85 | u 0.62 / 0.63 | simulated, two meshes | fe.json body_down, body_down_fine |
| Key / bones / cam, folded lock (135 degrees) | 215 / 215 / 137 MPa | same | u 0.47 / 0.47 / 0.30 | simulated, one density | fe.json lock_folded |
| Bow piece: down 0, 170 / folded 35, 55, 240 degrees | 120, 158 / 186, 219, 167 MPa | same | u 0.26, 0.34 / 0.41, 0.48, 0.36 | simulated, one density, linear | fe.json bow_* |
| 150 N sideways, folded: bones / long / short link | 132 / 91 / 123 MPa | same | u 0.29 / 0.20 / 0.27, pins 0.07 | simulated, one density, load assumed | fe.json side_folded |
| Same, down: bones | 143 MPa | same | u 0.31 | same, **older shape** | fe.json side_down |
| Tongue / bones / key / short link, knock down, contact | 269 / 143 / 158 / 160 MPa | same | u 0.59 / 0.31 / 0.34 / 0.35 | simulated, one density, **older shape** | fe.json tongue_down |
| Largest forces: tongue / key / pin A0 | 1533 / 987 / 3118 N | - | - | hand calc. | loads.json |
| One long link / all behind bow and grip | 810 / 2430 mm2 | option 5: 1590 / 3159 | - | geometry | dims.json |
| Stands out behind the bow's face / cam across | 33.7 / 27.4 mm | option 5: 38.7 / 45.0 | - | geometry | dims.json |
| Everything folded to the arm's sweep | 4.7 mm | 2 | 2.7 | geometry, side view | numbers.json |
| Short-of-home band, down / folded | 1.0 to 3.25 / 0.75 to 2.0 mm | option 5: 3.0 to 6.0 / 1.0 to 2.25 | not wider | simulated, flat | numbers.json |
| Large hand folded, to the links / overlap with the cam, down | 1.1 mm / 24 mm2 | option 5: 0.9 / 112 | - | geometry | dims.json |
| Mass with / without wood | 616 / 561 g | - | - | simulated (volumes) | numbers.json |

The bow cases carry an equilibrium warning: the forces are 8 to 63 N out of balance, against reactions of up to 2220 N. Its cause is not traced. The mass includes the bow body, so it does not compare with option 5's 406 g.

## Decisions
- 12-26 Decided: down lock on a central tongue of the bow body; alternative the cam for both locks; why: the cam carried 74 N m down against about 11 folded, which forced its size.
- 12-26 Decided: the grip's ovals carry on up into the bow body, wood cheeks in two-level pockets; why: option 5 cut the body flat, 47 mm wide over a 29 mm grip.
- 12-26 Decided: the forward flare at the top of the grip taken off; why: a sharp beak in front of the body. Its side effect is the notch above.
- 12-26 Decided: each pin fixed in its link (A0, A in the short one, B, B0 in the long ones) with Loctite 641 and an M3 set screw on a small flat as a positive stop, six in all; alternative glue alone; why: option 5's pin B stood at u 0.82 greased, 1.37 dry (hand calc.).
- 12-26 Decided: ears run higher into the plate with an R4 round, and the outside round follows the plate; why: a sharp corner there, at u 1.2 under a support that later proved to be on the wrong side. Kept because it adds margin.
- 12-26 Decided: `fe.py` picks the side where the plate rests on the bow from the sign of the foot moment; why: with the side set by hand the support pulled the plate, which a touching face can't do.
- 12-26 Decided: key slot's inner edge rounded R1 as well; why: the key's peak sits there.

## Next steps
`P=C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe`, in `docs/handles/fold/option6`. Solids, STEP pair, sections (`scratch/logs6/*.png`) and solve logs are in this worktree's `scratch/` (w5), which git ignores; the solids take about 12 min to rebuild with `$P bodies.py`, and its STEP pair then has to be moved out of this folder.
1. `$P fe.py arm_folded`, then `tongue_down`, then `side_down`, one process each: a mesher crash ("ScaledJac") ends the whole process, and lock_folded passed on a second try unchanged. arm_folded was already running on Winder when the pause came (sent 14:18) and was left to end by itself: look in `C:/PX2work/fe_cache/61c7c68831a6b7c4` before solving again; it was not read. Its support at z -104 must read about 0 N. A second mesh only where u is 0.6 or more.
2. The width step at the joint (Result): smooth it in the wood's ovals (`O2.DIM["grip"]` in `links.py`, `BODY_FRONT` in `bodies.py`) or keep it; a change means new solids and checks.
3. `$P loads.py`, `$P hand.py`. Look at the 2.03 mm2 a R1.1 cutter misses on the tongue's outline, and 0.66 in the short link's room: real corner or edge of the test box?
4. `$P page.py` writes `C:/PX2work/scratch/handle_3d/page_v2/`. Check that the size texts change with before / new, the wood switch and the fold; the drawn "29.6 mm" label in `viewer.js` is fixed text.
5. Fill the `@NAMES@` in DESIGN.md and check each worry line against the solids. Then the card picture, `data/fe_fields/manifest.d/HANDLE-DESIGN-6.json`, `needs_human`.
More detail and dead ends: `docs/handoffs/_log/HANDLE-DESIGN-6.md`.
