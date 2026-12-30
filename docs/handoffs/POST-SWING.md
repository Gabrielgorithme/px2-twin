# POST-SWING: the limb posts are fine in a dry fire (u 0.77); the riser's window corner is not (0.92, about 1.09 when it rings)

## Result (session 2, 2026-12-30)
Status: ready. `simulated` on `assumed` inputs, limb E 37 GPa, hardest cushion; 30 dry fires, every swing. No dry fire has been measured. No CAD changed.
- **Posts: nothing to do.** Push 1539 N in nine runs of ten, 1570 highest: upper post u **0.77** (0.79 highest), lower 0.74 (0.75). SHOT-SWING's scaled 0.80 and 0.86 were too high: the post is pushed when
  the string is slack, not when it pulls. Second swing, in 30 runs of 30. The split changes completely: post and pull never peak together.
- **Riser, window corner by the body: over the 0.85 target.** Judged before at the limb end's load; the limbs' root pushes 9 % harder. **u 0.92** at nine in ten, **1.05** in the highest run (0.81 in the Effort table).
- **That still takes the riser as following at once. It doesn't: on its own spring it rings,** the first pull is the hard one every time, and the corner reads **1.09** (0.99 to 1.13 over the damping and stiffness tried).
  An estimate: weight and damping are assumed. **It says his real limit, no yield in one dry fire, is about reached or passed, at that one edge.**
- **Cure, a proposal: that corner R3 -> R6.** Two meshes: u 0.68, ringing 0.80 to 0.83. +0.4 g a riser half, same cut with a larger curve. Do it before the riser is cut.
- Front holder 0.83, rear holder 0.68 (0.80 highest, ringing 0.83 to 0.85): under the target at nine in ten.
- **Effort table:** riser's dry fire 0.81 -> 0.92, rear holder's 0.60 -> 0.68. No limit touched.

Auditor first: `docs/dryfire/swing/posts/gives.py` (the root's move added to the bow model's text; energy check), `load.py` `parts`, the test edit below.

## Numbers
Limit: yield, 276 MPa (posts, 6061), 460 (the rest, 7075), assumed. Target 0.85. Loads per limb.

| Part, spot | Load at 9 in 10 / highest | u at 9 in 10 / highest | Ringing, 9 in 10 | Before | How |
|---|---|---|---|---|---|
| Upper post, mouth of the loaded pin hole | 1539 / 1570 N | **0.77 / 0.79** | 0.76 | 0.77 at 1540 N; scaled 0.80 / 0.86 | line through CAD-RESYNC-BOW's three solves, two meshes within 2 % |
| Lower post, same | same | **0.74 / 0.75** | 0.73 | 0.74 | same, within 3 % |
| Front holder, edge of the M4 hole | 754 / 756 N | **0.83 / 0.83** | not read | 0.84 at 765 N | scaled, two meshes |
| Rear holder, 10 mm pin's hole | 2221 / 2542 N | **0.68 / 0.80** | 0.83 (0.85 at 2 % damping) | 0.58 at 1960 N | HOLDER-PINHOLE's contact solve; all that is added goes to the pin |
| **Riser, window end by the body** | 2221 / 2542 N | **0.92 / 1.05** | **1.09** | 0.67 with post and pull added at once; 0.81 in Effort | solved here, two meshes 0.1 % apart |
| Riser, 10 mm pin's hole | same | 0.56 / 0.66 | 0.69 | 0.48 | contact solve, scaled; at most 0.80 / 0.91 with the pin as a smooth push (reads half again high) |
| Riser, front 5 mm pin's hole | 1539 / 1570 N | 0.51 / 0.56 | - | - | solved here, two meshes 2 % apart |

A post reaches 0.85 at 1728 N (upper) and 1829 N (lower): 12 and 19 % over the nine-in-ten push. Swing by swing, the crowd run twice, the ringing cases and the radii tried: `docs/dryfire/swing/posts/README.md`.

**Why the riser grew:** the push at the root instead of the limb end's (+9 % on 4080 N a side), his riser solved alone (+5 %; 4 of it is the 7075's stiffness FE-RISER2 had already named). In 0.67 the post's push, which closes
the window, was counted at the same instant as the pull.
**An error found, no effect on the corner:** CAD-RESYNC-BOW gave the 10 mm pin 60 % of the push; HOLDER-PINHOLE's file says 80 % (3125 of 3920 N): friction and screws were taken off twice. The corner moves 0.1 %.

**Test edits, old -> new** (loads changed by these runs, no limit touched): `test_effort.py` pins rear holder 0.60 -> 0.68, riser 0.81 -> 0.92; the design table takes both from this task's `effort_src.json` and asserts they are
never under the older tables. `rows.json`: two rows (`riser_window_end`, `rear_holder_dry`) read that file, stress per newton 0.0917 -> 0.1037 and 0.0680 -> 0.0763; the page's note says about 1.1 if it rings. `geometry.json`:
the riser row's basis is now today's shape. Run: `test_effort.py`, the rest of `px2_twin/effort`, `test_effort_timeline.py`, `tests/test_line_endings.py`: all pass.

## Decisions
- 12-30 Decided: riser and rear holder are judged at the push of the limbs' root, not the limb end's load; why: it is what reaches them.
- 12-30 Decided: the Effort row shows 0.92, the riser following at once, as every other row is read; the ringing is in its note. Alternative: 1.09; not taken because weight and damping are assumed and no other part has been read so.
- 12-30 Decided: R6, not R5 (ringing 0.86) nor R7 (0.70, more change than needed).
- 12-30 Decided: posts, front and rear holder scaled, not solved again: none passes 0.85 at nine in ten.
- 12-30 Decided: a first, unfinished set of ringing runs was thrown away: the root was moved one time step late, which cancelled half its damping. Energy is now kept to 0.16 J of 17.

## Next steps
Proposed, not done:
1. CAD: the window's corner R3 -> R6 on both riser halves, its 1 mm rounds and the round clearance over the handle's nose carried on under it; read back, solve once on the saved shape. Picture: `docs/cards/POST-SWING_corner.png`.
2. The page's dry-fire picture of the riser halves (310 MPa) adds post and pull at once: solve it again at the pull alone, with the pin at 80 %, after that edit.
3. Rule 28 (the coordinator's file): add "push at the limbs' root 4440 N a side, nine dry fires in ten".
4. Whether other parts loaded by the first pull (clamps, axle, cams' posts) also ring has not been looked at.
