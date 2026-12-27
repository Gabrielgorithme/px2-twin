# HANDLE-MILL-BONES-1: both grip halves redesigned so two clampings make them, walnut included

## Result (session 1, 2026-12-27)
Status: ready.
Design in `docs/handles/fold/mill/bones_1/DESIGN.md`, picture `setups.png`. Nothing in the CAD, nothing cut.
- **As drawn the halves can't be milled:** 82 (right) and 50 mm3 (left) of the side plates' room are covered by metal from both sides (simulated). Opened from the inside face, everything is reachable, confirmed by the coordinator's cut checker (0.00 cm3 left, no gouge): 2 clampings instead of 9 (11 with that room), no tilt, no tool to buy.
- **Better at their job:** clamp screws no longer bottom out (5.6 mm of thread, 2.2 spare), walnut on one flat glue face, 2.0 mm floors under it become 5.0.
- **Strength:** as before: highest 262 MPa against 261, u 0.57 of 460 (knock, one density); right half alone 252 against 260. The round of the opened room is the spot to watch: 245 to 262.
- **Cost:** +24 g on 511 g.
- Outside look unchanged, except the three screw heads 1.0 nearer the skin on the left, still 0.2 to 1.0 below it.
- Hands about 3.5 h against 8 h, cutting about 5 h in both (rough, assumed minutes).
Check first: `geo.bone` (the new shape), `reach.json` "new", `fe.json` against `../../grip_a/fe.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Covered room, old right / left | 82 / 50 mm3 | 0 | - | simulated, 0.2 mm grid | `bones_1/reach.json` |
| Covered room, new | 0 | 0 | - | same | same |
| Not reached: insides / outside metal / walnut in | 0.16 in specks / 1.0 (needle file) / 0.32 mm2 in specks | 0.1 mm left counts | - | same | same |
| Cutter out of the nut, 2 to spare: insides / outsides / edges | 11 / 17 / 22 mm | 25 fine, 30 with care (MILL-REACH, final) | - | simulated; nut 19 mm assumed | same |
| Halves, knock 400 N (assumed), highest | 262 MPa (261 before) | 460; target u 0.85 | u 0.57 | simulated, one density | `bones_1/fe.json` tongue_down |
| Right half alone, knock | 252 MPa, 0.45 mm (260, 0.47) | same | u 0.55 | same | same, grip_right |
| Sideways 150 N (assumed), not solved again | about 236 MPa (221 before) | same | u about 0.51 | hand calc., scaled like the knock | `../grip_a/fe.json` |
| Thread in the right half, spare below | 5.6, 2.2 mm (6.6 and 0.4 as drawn) | - | - | hand calc. from the CAD | `geo.py` |
| HANDLE-EASY-MILL key (18:37) to halves, home and pulled | 0.045 mm, as drawn | 0.05 | - | simulated | `geo.py` |
| Lever to left half through its 36 degrees | 0.30 mm, as drawn | - | - | simulated | `geo.py` |
| Mass, both halves and walnut | +24 g | 511 g before | - | simulated | `geo.py` |

## Decisions
- 12-27 Decided: open the side plates' room from the inside face, rear wall x 5.8, to |y| 11; alternatives T-cutter on edge (2 more clampings), rear wall 4.0 to |y| 13 (278 MPa, thins the stub), lower outer lip (shows).
- 12-27 Decided: walnut fields flat at 9.2; alternative the 3 mm step; why: one plane seats and glues, no thin floors or rims. Costs 18 of the 24 g.
- 12-27 Decided: head seats 1.0 higher, taps 7.8, left holes 5.3; alternative shortened screws; why: a stock screw that can't bottom.
- 12-27 Decided: upper hollow goes, the others 5.0 deep; why: thicker skin where a knock lands; costs 7 g.
- 12-27 Decided: the first bar's slot keeps R2 and its 0.8 wall; alternative R2.7 (wall 1.1); why: HANDLE-EASY-MILL's key of 18:37 would hit it by 0.9 mm3.
- 12-27 Decided: hinge pin holes 8.02 to 8.03 (the pin turns in the halves, the links hold it), lever pin hole H7 (holds).
- 12-27 Decided: round R0.5 at the foot of the stub behind the lever pocket; both heels R10; middle wood glued to the right half only.
- 12-27 Decided: walnut glued in on the machine, both halves in one mirrored plate; why: metal and walnut finished in one zero, one turn-over.

## Fable review
1. Screws bottom out: right, taken (tap floor measured at |y| 11.2 on the CAD solid).
2. Depth 13 against 11: right, 11 now, with the reason (13 halves the stub's foot). `tongue_down` and `grip_right` solved on the final shape: u 0.57 and 0.55. One density: below u 0.6 the lock asks for one. The finer `tongue_down` didn't come through the queue in time.
3. Wood step: right, the document now says flat fields and why.
4. Flat fields: kept, cost stated.
5. Thin wall by the first bar's slot: right, 0.8 mm. Under 190 MPa in the knock, so it stays; a larger corner hits the new key (DESIGN.md part 5).
6. Hollows 5.0: taken, and the upper one goes.
7. Middle wood on one half only: taken. Its outline stays 0.3 over and is sanded flush, because a net edge shows any step.
Later messages: final depth table worked in; no reamer in the hinge holes, they turn; a long 3 mm cutter is not needed (agreed with MILL-REACH). Left holes 5.3: taken. Wood tongue under the key: idea, the short link's sweep isn't checked.

## Assembly walk (coordinator, 19:10; not solved here)
- M5 heads open to a 3 mm key with the wood on: yes, the three seats lie in the metal band.
- Middle wood on the right half only: in. Wood 8.2 instead of 8.3: taken, 0.2 free to the left half.
- Left half off sideways by 12 mm with the bow strung: not checked. The left long link sits outside it on pin B, so that link has to come off first.
- Pin A as 8 x 16 in blind bores: not taken yet. It leaves 1.2 mm of the 5 mm plate behind the bore and 3.8 of bearing length instead of 5, so it needs its own solve and the play judged.
- 0.5 round the key, spacers standing in the wood, spring rooms closed to the left, lever pin's hole from the real pin: middle wood details for the redraw, not checked here.

## Next steps
The two open points of the assembly walk (left half's way off, pin A in blind bores) want their own short task before the redraw. When the CAD is redrawn: DESIGN.md part 2, then the fold, `docs/cad/HANDLE-CAD-PARTS/fit.py` and the sideways cases again on the saved parts.
Finer mesh, if wanted: `python docs/handles/fold/mill/bones_1/fe.py tongue_down --fine` (after `make`).
