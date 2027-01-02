# KNOB-ON-FLARE: the longer flare stays; the knob needs a bigger hidden round (R0.6, not R0.4) with it, or it yields

## Result (session 1, rework 1, 2027-01-02)
Status: ready. No CAD, limit or visible shape changed. All simulated on assumed loads, 5350 N unless said.
- **The knob's weak spot is not the thread. It is the small round where the spigot meets the foot (R0.4).** Earlier meshes (about 0.8 mm there) hid it. Meshed at 0.15, 0.08 and 0.05 mm, largest knob, play 0.02, 4.2 kN of screw pull: **498 / 492 / 491 MPa on the longer flare, u 1.08, over yield**; 457 / 465 on the old one, u 1.01. So his knob as drawn is at yield with either flare, and the longer flare costs it 6 %.
- **Cure, hidden, one size in the knob: R0.6.** Full solves 411 / 414: **u 0.90**. **Tolerance 0 / -0.05** (was -0.1): at its small end, R0.55, 427 / 427, **u 0.93**. R0.5 reads 445 / 443, u 0.97, over the 0.96 Gabriel was told, so it is out. The longer flare makes the room: its mouth is D14.29, the round ends at D14.2. The old mouth (D14.22) leaves 0.01 a side, less than his tolerances.
- **For BAR-FLARE-CAD: the flare of BAR-TOP-LOAD stands, R10 over 3.5** (`docs/tens_topo/result/Tensioner_flare.step`), **and `CableKnob` gets `Root_R` 0.4 -> 0.6** (feature `Fillet_SpigotRoot`), 0 / -0.05. Target solids: `docs/dryfire/knob_b/CableKnob_*_root0.6.step`. Both together, never R0.6 on a bar with the old mouth: the knob could stand on its round.
- **Worst of the two then: hole u 0.94 to 0.96, knob 0.90, 0.93 at its smallest round.** The hole does not feel the new round (438 before and after). No new flare, so the mount's corner keeps 0.852 / 0.843.
- **Thread: settled, u 0.66 at most** (was 0.60 on the old flare).
- **Corner under the screw's head: nominal u 0.44.** With the standard's least round (R0.25) its skin reads 1625 MPa on two meshes, over 940 only 0.05 mm deep. See Decisions.
Auditor first: the `+R0.55+root` and `+R0.5+root` rows under `knob` in `knobflare.json`.

## Numbers
`docs/tens_topo/knobflare.py` -> `knobflare.json`, rows of the solves in `topload.json`. Pull = screw with the cable slack. u of 460 MPa, screw of 940.
| Quantity | Value | u | Label |
|---|---|---|---|
| Spigot's root R0.4, old flare, floor 19.0, 0.02, 4.2 kN | 457 full, 465 cut-out at 0.08 mm | 0.99 / 1.01 | simulated, two densities |
| Same, longer flare | 498 / 492 full, 491 / 491 cut-out at 0.08 / 0.05 | 1.08 / 1.07 | simulated, three densities |
| Same, floor 16.6 | 470 | 1.02 | simulated, one density |
| **Root R0.6, longer flare, floor 19.0, 0.02, 4.2 kN** | **411 / 414 full, 407 / 406 cut-out** | **0.90** | simulated, three densities |
| **Root R0.55 (tolerance's end), same fit** | **427 / 427 full** | **0.93** | simulated, two densities |
| Root R0.5, same fit: not allowed | 445 / 443 full | 0.97 | simulated, two densities |
| Root R0.6, floor 19.0, other ends of the fit: play 0.02 with 2.8 kN; play 0.002 with 4.2 kN | 392; 389 | 0.85 | simulated, one density |
| Root R0.6, hole's worst fit (16.6, 0.002, 2.8 kN) | 361 | 0.79 | simulated, one density |
| Root R0.6, knob's worst fit, 5050 N | 392 | 0.85 | simulated, one density |
| Root R0.6, 25 000 shots with ringing (2070 N), of 338 | half swing 25, mean 193 | 0.46 | simulated, one density |
| Hole's edge, longer flare, worst fit (16.6, 0.002, 2.8 kN), R0.4 -> R0.6 | 438, 441 / 434 -> 438 | 0.94 to 0.96 | simulated, two densities |
| Hole's edge with the knob's worst fit, old -> longer flare | 413 to 415 -> 385 to 389 | 0.90 -> 0.85 | simulated, two densities |
| Spigot's wall where the flare starts, play 0.002, longer flare | 386 / 320 | 0.84 | simulated, two densities, one contact node |
| First thread at 0.41 mm, 0.075 / 0.0375 mm mesh, floor 19.0: old, longer, longer with R0.6 | 273 / 262, 303 / 289, 300 / 285 | 0.59, 0.66, 0.65 | simulated, two densities |
| Last thread, same | 267 / 269, 268 / 267, 264 / 266 | 0.58 | simulated, two densities |
| Screw under its head, nominal; with 103 MPa of twist | 371; 411 | 0.39; 0.44 | simulated, twist from BAR-TOP-LOAD |
| Same corner, R0.25, elastic, longer flare, 0.06 / 0.03 mm | 1625 / 1624; 949 / 941 at 0.05 mm deep, 468 / 472 at 0.2 | skin over 1 | simulated, two densities |
| Same, old flare; tightening alone | 1491 / 1490; 834 / 839 | | simulated, two densities |

**Fit his build sheet allows** (`BUILD_STRINGS.md` section 4): floor D16.6 to 19.0, play 0 to 0.02 on the diameter, 4 N·m = 2.8 to 4.2 kN. The two ends are opposite: a tight spigot with a weak screw is worst for the hole, 0.02 with a strong screw worst for the knob. CAD read by hash: Tensioner 6bccc96a, CableKnob eae1b5c2, as recorded.

**One row to read with care:** in the two solves that mesh the hole's *other* flank finely, one node at 297.9 deg reads 448 / 450 MPa (u 0.98). Its neighbours are 0.46 mm off there. Where they are 0.1 mm off (four solves of the same STEP) the same spot reads 403 to 409, and the flank's highest is 432 to 441. So 0.96 stands.

**Not solved:** R0.4 at the knob's easier fits with a fine root (read on the coarse mesh only, in `knobflare.json` `knob`); R0.6 on floor 16.6 with the strong screw (with R0.4 it reads 6 % under floor 19.0).

## Decisions
- 2027-01-02 Decided: R10 over 3.5 stays; an in-between flare was not solved again: BAR-TOP-LOAD's R8 over 3.2 gave the hole 462 against 443 (467 old), and R0.6 needs the wide mouth. A wider mouth (R7 over 3.5) with R0.8 was started and dropped: the knob at 0.90 no longer governs.
- 2027-01-02 Decided: two-arc rounds (R2 or R4 into R0.5, R3 into R0.3) ruled out on the cut-out: 495 to 551 against 446 for a plain R0.6, same driver. The foot's end of the round is the hot one.
- 2027-01-02 Decided (rework): the cut-out `ring` only ranks shapes under one driver. It gives a strength figure only when its driver has the same round: 0 to 2 % off the full solve (491 / 492, 465 / 457, 407 / 411). With a driver of another round it is 5 to 9 % off: the 422 first given for R0.5 was such a figure, the full solve gives 445.
- 2027-01-02 Decided (rework): `Root_R` 0 / -0.05, not 0 / -0.1: R0.5 would make the knob the worst place (0.97). 0.05 is what the knob's groove and floor already ask.
- 2027-01-02 Decided: the thread is judged 0.41 mm deep, as KNOB-B-MESH does (glued edge, endless peak).
- 2027-01-02 Decided: the screw passes on its nominal stress, as VDI 2230 judges screws and KNOB-B-MESH did. The sharp corner of the old reading climbs without end (1808, 2549 MPa), so the 788 MPa meant nothing. R0.25 is ISO 10642:1997 table 1, least r for M6. A skin of 0.05 mm yields once in such a dry fire; that is stated, not hidden.
- 2027-01-02 Decided: R0.6 is offered as part of BAR-FLARE-CAD under Gabriel's rule of 12-21 (hidden, no harder to machine: his least inner round is R0.6).

## Next steps
None here. BAR-FLARE-CAD: the flare, `Root_R` 0.6 (0 / -0.05), and in its milling note and string sheet: round of 0.6 at most, the foot must sit flat.
