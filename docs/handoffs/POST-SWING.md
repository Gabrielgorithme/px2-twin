# POST-SWING: the limb posts are fine in a dry fire (u 0.77); the riser's window corner is over the target (0.91)

## Result (session 3, 2026-12-30, after the independent check)
Status: ready. `simulated` on `assumed` inputs, limb E 37 GPa, hardest cushion; 30 dry fires, every swing. No dry fire has been measured. No CAD changed.
- **Posts: nothing to do.** Push 1540 N in nine runs of ten, 1581 highest: upper post u **0.77** (0.79 highest), lower 0.74 (0.75). SHOT-SWING's scaled 0.80 and 0.86 were too high: the post is pushed when
  the string is slack, not when it pulls. Second swing, in 30 runs of 30. Post and pull never peak together.
- **Riser, window corner by the body: u 0.91 at nine in ten. Over the 0.85 target: not a pass.** The highest of 30 is 1.00, one draw. The limbs' root pushes 7 % harder than the limb end's load
  it was judged at. This edge is pressed, not pulled: past yield it dents a little.
- **That takes the riser as following at once; on its own spring it rings.** With the bow's body held still: 1.09, range 0.99 to 1.20 by the stiffness, weight and damping assumed. A bow in the hands is freer, so probably
  lower: about 0.8 to 0.95 in the check's two-weight estimate, a direction only. So: near or over his limit, not settled.
- **Cure, a proposal: that corner R3 -> R6.** u 0.67. Then the neighbour window's corner, across the same neck and **in tension**, governs: 0.82 today, 0.67 with R6, 0.79 to 0.81 ringing (body held still). +0.4 g a riser half.
- Front holder 0.83, rear holder 0.66 (0.76 highest, ringing 0.83 to 0.85): under the target at nine in ten.
- **Effort table:** riser's dry fire 0.81 -> 0.91, rear holder's 0.60 -> 0.66. No limit touched.

Auditor first: `docs/dryfire/swing/posts/gives.py` (the root's move added to the bow model's text; energy check), `load.py` `parts`, the test edit below.

## Numbers
Limit: yield, 276 MPa (posts, 6061), 460 (the rest, 7075), assumed. Target 0.85. Loads per limb.

| Part, spot | Load at 9 in 10 / highest | u at 9 in 10 / highest | Ringing, body held still, 9 in 10 | Before | How |
|---|---|---|---|---|---|
| Upper post, mouth of the loaded pin hole | 1540 / 1581 N | **0.77 / 0.79** | 0.76 | 0.77 at 1540 N; scaled 0.80 / 0.86 | line through CAD-RESYNC-BOW's three solves, two meshes within 2 % |
| Lower post, same | same | **0.74 / 0.75** | 0.73 | 0.74 | same, within 3 % |
| Front holder, edge of the M4 hole | 754 / 756 N | **0.83 / 0.83** | not read | 0.84 at 765 N | scaled, two meshes |
| Rear holder, 10 mm pin's hole | 2190 / 2443 N | **0.66 / 0.76** | 0.83 (0.85 at 2 % damping) | 0.58 at 1960 N | HOLDER-PINHOLE's contact solve; all that is added goes to the pin |
| **Riser, window end by the body** (pressed) | 2190 / 2443 N | **0.91 / 1.00** | **1.09** | 0.67 with post and pull added at once; 0.81 in Effort | solved here, two meshes 0.1 % apart |
| **Riser, neighbour window's corner** (in tension) | same | **0.82 / 0.90** | **0.98** | not read | solved here, 0.25 and 0.16 mm there, 0.2 % apart |
| Riser, 10 mm pin's hole | same | 0.55 / 0.63 | 0.69 | 0.48 | contact solve, scaled; at most 0.79 / 0.88 with the pin as a smooth push (reads half again high) |
| Riser, front 5 mm pin's hole | same | 0.51 / 0.55 | - | - | solved here, two meshes 2 % apart |

With R6, two meshes at each spot: window corner 303 MPa, neighbour's corner 310 MPa (0.25 mm; 309.8 at 0.16) at 2221 N per limb, so u 0.67 at both at 2190 N; highest 0.74 and 0.73.

A post reaches 0.85 at 1728 N (upper) and 1829 N (lower): 12 and 19 % over the nine-in-ten push. Swing by swing, the crowd run twice, the ringing cases and the radii tried: `docs/dryfire/swing/posts/README.md`.

**Why the riser grew:** the push at the root instead of the limb end's (+7 % on 4080 N a side), his riser solved alone (+5 %; 4 of it is the 7075's stiffness FE-RISER2 had already named). In 0.67 the post's push, which closes
the window, was counted at the same instant as the pull.
**An error found, no effect on the corner:** CAD-RESYNC-BOW gave the 10 mm pin 60 % of the push; HOLDER-PINHOLE's file says 80 % (3125 of 3920 N): friction and screws were taken off twice. The corner moves 0.1 %.

**Repaired after the independent check (12-30):** `push.py` damped the limb's own squash with the bending's damping (its line 100): the push at the root read 0.6 to 2.9 % high. 30 runs again, on one thread: 2221 -> 2190 N per
limb at nine in ten (the same runs with an unmeasurable change: 2192). First pulls came down 1.5 %; the rest of the highest run's drop (2542 -> 2443) is chance. The ringing runs carry their own damping: their push on the riser came back the same.
The neighbour's corner was not read; it is now, on meshes made fine there. The solver's warnings on the cure's solves are kept in `riser.json`: all name a higher spot outside the window looked at: the rigid hold's edge (2 mm from it, 322 to 335 MPa),
the 10 mm hole (318, its own row above) or, on the neighbour's R3 mesh, the window corner itself (411).

**Test edits, old -> new** (loads changed by these runs, no limit touched): `test_effort.py` pins rear holder 0.60 -> 0.66, riser 0.81 -> 0.91 (0.68 and 0.92 before the repair); the design table takes both from this task's
`effort_src.json` and asserts they are never under the older tables. `rows.json`: two rows (`riser_window_end`, `rear_holder_dry`) read that file, stress per newton 0.0917 -> 0.1025 and 0.0680 -> 0.0750; the riser's note says it is
over the target and what ringing may do. `geometry.json`: the riser row's basis is today's shape. Run: `px2_twin/effort`, `test_effort_timeline.py`, `tests/test_line_endings.py`: all pass. `test_twin_honest.py`: two bolt-energy tests fail (likely 11.60 J against 11.27; efficiency 0.703 against 0.675), and fail the same way
with the Effort rows from before this task, so they are not from it; its browser test did not run (the page's server did not warm up in time, PC shared); the other seven pass.

## Decisions
- 12-30 Decided: riser and rear holder are judged at the push of the limbs' root, not the limb end's load; why: it is what reaches them.
- 12-30 Decided: the Effort row shows 0.91, the riser following at once, as every other row is read; the ringing is in its note. Alternative: 1.09; not taken because weight and damping are assumed, the body is held still in it, and no other part has been read so.
- 12-30 Decided: R6, not R5 (ringing 0.86) nor R7 (0.71, more change than needed; the neighbour's corner, which governs from R6 on, was not read finely there).
- 12-30 Decided: posts, front and rear holder scaled, not solved again: none passes 0.85 at nine in ten.
- 12-30 Decided: a first, unfinished set of ringing runs was thrown away: the root was moved one time step late, which cancelled half its damping. Energy is now kept to 0.16 J of 17.

## Next steps
Proposed, not done:
1. CAD: the window's corner R3 -> R6 on both riser halves, its 1 mm rounds and the round clearance over the handle's nose carried on under it; read back, with the gap to the handle's nose (checked on boxes only), solve once on the saved shape with both corners fine. If that sketch is open, a larger radius on the neighbour's corner is the next gain. Picture: `docs/cards/POST-SWING_corner.png`.
2. The page's dry-fire picture of the riser halves (310 MPa) adds post and pull at once: solve it again at the pull alone, with the pin at 80 %, after that edit.
3. Rule 28 (the coordinator's file): add "push at the limbs' root 4380 N a side, nine dry fires in ten".
4. Whether other parts loaded by the first pull (clamps, axle, cams' posts) also ring has not been looked at.

## Coordinator, 2026-12-30
Test edits accepted: both pins go up with the loads (rear holder, riser), the table may only rise, no limit touched. An independent check (PASS WITH NOTES) was done before this repair; its three notes are in. The cure is already in his CAD (RISER-CORNER-CAD), the twin follows in CAD-RESYNC-RISER. The two bolt-energy tests in test_twin_honest.py are repaired on CAM-FACTOR-TEST.
