# HANDLE-DESIGN-6: smaller hinge behind the grip, one shape from bow to grip, the worries answered

## Result (session 4, 2026-12-26)
Status: needs_human. One design, drawn as solids, solved, with a 3D page (before / new, wood on top as a switch). Parked for Gabriel's go; nothing is in the CAD.
- **Hinge:** one long link 1590 to 810 mm2, everything behind the bow and grip 3159 to 2430, 38.7 to 33.7 mm out behind the bow, cam 45.0 to 27.4 mm across (geometry). A tongue of the bow body, hidden between the bones, now holds the lowered grip.
- **Upper part:** the grip's ovals run on into the bow body, two maple cheeks. Recommended with wood.
- **Strength: largest u 0.63** (tongue, two meshes, 1 % apart; was 0.76 to 0.82). The rest is at 0.59 or less (simulated). The 400 N knock and 150 N sideways are assumed.
- **Fixed this session, found by looking at the 3D page:** a cut had removed the back of the middle wood down the whole grip, up to 24 mm deep; it's whole again. The thumb hollow left a 7.2 mm ledge at the joint; now a closed dish. One sharp inside corner in the key is round (R1.2).
- Everything folded is 4.7 mm off the arm's sweep in the side view (2 needed, 17.1 before).
- Page: `C:/PX2work/scratch/handle_3d/page_v2/`. Design: `docs/handles/fold/option6/DESIGN.md` (worries in part 3, CAD list in part 6). Solids: `C:/PX2work/scratch/handle_6_solids/`.
- **For the coordinator:** commit 87238bf2 carries two 55 MB STEP files, already on `origin`; a normal merge puts them in main's history, a squash merge doesn't.
- Auditor first: `fe.json` (`body_down`, `tongue_down`), `check.py`, DESIGN.md part 4.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Tongue, knock down (195 degrees), alone | 287 / 290 MPa | 460, u 0.85 | u 0.62 / 0.63 | simulated, two meshes | fe.json body_down, body_down_fine |
| Same with contact: tongue / short link / key / bones | 269 / 158 / 158 / 143 MPa | same | u 0.59 / 0.34 / 0.34 / 0.31 | simulated, one density | fe.json tongue_down |
| Folded lock (135 degrees): key / bones / cam | 215 / 215 / 137 MPa | same | u 0.47 / 0.47 / 0.30 | simulated, one density | fe.json lock_folded |
| Folded, largest pull (35 degrees): bones / key / long link | 164 / 143 / 77 MPa | same | u 0.36 / 0.31 / 0.17 | simulated, one density, on the high side | fe.json arm_folded |
| Bow piece: down 0, 170 / folded 35, 55, 240 degrees | 120, 158 / 186, 219, 167 MPa | same | u 0.26, 0.34 / 0.41, 0.48, 0.36 | simulated, one density, linear | fe.json bow_* |
| 150 N sideways, bones: down / folded | 142 / 132 MPa | same | u 0.31 / 0.29 | simulated, one density, load assumed | fe.json side_* |
| Cocking 25 000 times, worst spot (bow piece) | 116 MPa | 338 | u 0.34 | hand calc., scaled from the knock | numbers.json |
| Set screw alone against a pin pushed out: cocking / knock | 480 against 173 / 374 N greased, 288 / 624 dry | - | dry knock needs the glue too | hand calc., friction assumed | numbers.json |
| Largest forces: tongue / key / pin A0 | 1533 / 987 / 3118 N | - | - | hand calc. | loads.json |
| Overlaps over the swing, 47 positions | two pins in their holes, under 1 mm3 | 0 | - | geometry | numbers.json |
| Everything folded to the arm's sweep | 4.7 mm | 2 | 2.7 | geometry, side view | numbers.json |
| Short-of-home band, down / folded | 1.0 to 3.25 / 0.75 to 2.0 mm | option 5: 3.0 to 6.0 / 1.0 to 2.25 | not wider | simulated, flat | numbers.json |
| Springs finish alone, level: down / folded | from 5.9 / at least 2.9 mm short | - | - | hand calc., springs assumed | numbers.json |
| Large hand: folded, to the links / down, overlap with the cam | 1.1 mm / 24 mm2 | option 5: 0.9 / 112 | - | geometry | dims.json |
| Step at the joint, body wider than wood per side | 0.3 to 1.5 mm, 2.2 at the ends | - | - | geometry | solids |
| Mass, new parts without the bow body | 374 g | option 5: 406 | - | simulated (volumes) | numbers.json |

The key was solved just before its corner got the R1.2: 0.33 mm2 of metal added where it reads about 104 MPa (u 0.23), so the values stand and were not solved again. The balance warnings in `fe.json` are double counting: mirror-plane nodes also report the force of the tie they belong to. Supports and loads agree within 2 N without them.

## Decisions
- 12-26 Decided: down lock on a central tongue of the bow body; alternative the cam for both locks; why: the cam carried 74 N m down against about 11 folded, which forced its size.
- 12-26 Decided: the grip's ovals carry on up into the bow body, wood cheeks in two-level pockets; why: option 5 cut the body flat, 47 mm wide over a 29 mm grip.
- 12-26 Decided: each pin fixed in its link with Loctite 641 and an M3 set screw on a small flat, six in all; alternative glue alone; why: option 5's pin B stood at u 0.82 greased, 1.37 dry (hand calc.).
- 12-26 Decided: ears run higher into the plate with an R4 round; why: a sharp corner there.
- 12-26 Decided: `fe.py` picks the side where the plate rests on the bow from the sign of the foot moment; why: with the side set by hand the support pulled, which a touching face can't do.
- 12-26 Decided: thumb hollow R16 instead of R30; alternatives carry the hollow into the bow body (leaves under 1 mm of metal), keep the ledge; why: closed dish, joint now like the right side. The room for the thumb goes on the mock-up list.
- 12-26 Decided: the small overhang at the joint stays; why: 1 mm of flare over a 0.9 mm gap, 2.2 only at the ends.
- 12-26 Decided: no entry in `data/fe_fields/manifest.d`; why: it feeds the twin's stress colours, and none of these parts is in the twin or the CAD. Solve keys are in `fe.json`.
- 12-26 Decided: the three contact solves were not repeated for the key's R1.2; why: metal added at a quiet spot, and Winder was full with other tasks (my queued one was withdrawn).

## Next steps
1. Gabriel's answer. Yes: a CAD task from DESIGN.md part 6 (read the trees back first; HandleLeft, HandleRight, HandleMiddle rebuilt on copies), after the wooden or printed mock-up.
2. The coordinator puts `page_v2/` online and decides about the STEP files in the history.

## Open for Gabriel
Are you okay for changing the handle design to this one, a smaller hinge and wood up to the bow, for a handle that looks less heavy behind and doesn't look cut off? Picture: `docs/cards/HANDLE-DESIGN-6_smaller.png`.
