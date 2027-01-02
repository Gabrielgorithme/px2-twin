# HANDLE-KEY-STATE: the handle's key holds in one way only; the odd solve was the solver's mistake

## Result (session 1, 2027-01-02)
Status: ready. All simulated; the 400 N knock at the toe is an assumption. His CAD unchanged, no limit changed.
- **The odd position is not real.** The odd mesh, loaded in steps from zero, settles like the accepted ones: lip u 0.74, key 0.75, left half 0.71, contact 0.003 mm deep, lip pressed on its top.
- **Pushed there by force, the key comes back.** Under the whole knock a couple of 5.2 N·m tips it 1.4 to 1.5 degrees the wrong way (the odd solve: 1.0). Let go, it returns, 5 times out of 5: loose slots, tight slots, twice the slot error, load 2.5 mm off to either side.
- **Why it must:** tipped the odd way, the lip pushes up 3 mm in front of where the slots push down. That turns the key back with 4.4 N·m at 1.0 degree, more the farther it tips. A quick model of the real outlines finds one resting place in each of 35 combinations of play, slot error, key depth, load line and stiffness, from 5 starts each, three of them in the odd position under full load.
- **What the solver did:** it put the whole load on at once, before anything touched. The key flew 641 mm; the solver stops when a correction is under 1 % of the largest move, so it accepted a key still 2.5 mm out of place and then settled on the wrong side of the lip's front edge.
- **Guard:** the handle's script now refuses a solve whose contact sinks over 0.01 mm, or whose lip is pressed on its front edge, or whose key tips the wrong way. It refuses both odd solves and passes the accepted ones.
- The key (0.77) and the body middle's lip (0.75) stay **ready** in `CUT_GATE.md`, with the answer in their rows.
- Auditor first: `steps.json` rows `odd` and `c_p10_push650`, then `guard.py`.

## The odd mesh beside the accepted solves
| Solve | Contact sinks, mm | Key tips against the grip, deg | Lip pressed at x (front edge starts -303.2) | Lip MPa | u lip / key / left half |
|---|---|---|---|---|---|
| Accepted, mesh 1 (`e992dd50`) | 0.0030 | +1.24 | -303.97 | 503 | 0.75 / 0.77 / 0.72 |
| Accepted, finer mesh (`cf792be1`) | 0.0030 | +1.19 | -303.97 | 500 | 0.75 / 0.74 / 0.70 |
| Odd mesh, load at once (`aff6aa75`) | 0.0494 | -0.99 | -303.73 | 9888 | 6.27 / 2.86 / 1.18 |
| Odd mesh, 95 % at once (`e9125dae`) | 0.0527 | -0.98 | -303.73 | 10538 | 6.20 / 2.82 / 1.15 |
| **Odd mesh, load in steps** | **0.0031** | **+1.23** | **-303.96** | **499** | **0.74 / 0.75 / 0.71** |

## The key pushed towards the odd position (3D, coarser mesh, one density)
Tilt with the whole knock on: pushed, then let go. Files: `docs/fe/handle_key_state/steps.json`.
| Case | Pushed, deg | Let go, deg | Lip pressed at x | u lip / key / left half |
|---|---|---|---|---|
| Both slots 0.10 mm more room | -1.49 | +1.47 | -303.93 | 0.81 / 0.82 / 0.75 |
| Both slots 0.05 mm less room | -1.43 | +0.93 | -304.1 | 0.78 / 0.84 / 0.78 |
| Left/right slot error 0.10 mm, twice the usual | -1.49 | +1.21 | -303.99 | 0.80 / 0.85 / 0.80 |
| Load 2.5 mm to the left | -1.45 | +1.25 | -303.99 | 0.81 / 0.84 / 0.78 |
| Load 2.5 mm to the right | -1.45 | +1.25 | -303.99 | 0.81 / 0.84 / 0.78 |
| Not pushed, as drawn, 0.05 mm error | - | +1.27 | -303.95 | 0.83 / 0.86 / 0.79 |

The coarse mesh reads high: not pushed it gives 0.83 / 0.86 / 0.79 (key just over 0.85) where the three fine meshes give 0.74 to 0.75 / 0.74 to 0.77 / 0.70 to 0.72. Use its tilts, not its stresses. On that one mesh more room, less room, slot error or load line change the lip and key by 0.06 at most, and never upwards.

The sideways load changes little because the model screws the halves together and holds them sideways. A push that twists the grip sets one slot higher than the other: that is the 0.10 mm row.

## Other numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file (`docs/fe/handle_key_state/`) |
|---|---|---|---|---|---|
| Resting places found | 1 in each of 35 combinations, 175 runs | 1 | - | simulated, rigid outlines with springy touch | `planar.json` |
| Tilt at rest over them | +0.01 to +2.76 deg | over 0 | see below | same | same |
| Couple to hold the key at -1.0 deg | 4.35 to 4.42 N·m | over 0 = comes back | - | same | same, `held_at_a_tilt` |
| Same at 0 and at -3.0 deg | 2.8 to 3.1; 7.4 to 7.8 N·m | over 0 | - | same | same |
| Friction the key needs not to slide out in a knock | 0.064 at most | dry aluminium 0.3 or more, greased about 0.1 (handbook, assumed) | 1.6 greased | same | same, `rod_hold_N` |

The +0.01 is the tightest slots with the largest left/right error and stiff parts: the key is jammed straight, the lip pressed at its normal place. That one had 6 N of 1750 left to settle; the other 34 had under 2.

Play used: each slot's two faces and the key at 0.05 mm less and 0.10 mm more room than drawn; left/right error 0, 0.05 and 0.10; key resting 0.5 mm deeper or shallower; load line 20 mm off in the side view. The 0.05 mm left/right error and the 0.5 mm are HANDLE-KEY-SEAT's assumed milling errors; the other ranges are assumed here, on the wide side.

## Decisions
- 2027-01-02 Decided: a quick model of the outlines for the wide search, 3D solves only for the worst pushes; alternative, all in 3D (about 12 min each); why: it gives the 3D solves' own contact places (lip -304.07 for -303.97, slots -303.0 and -298.2) and tries 175 starts.
- 2027-01-02 Decided: the stepped solves start with 5 % of the knock, then steps of 19 %, and hold key and grip with weak springs (10 and 5 N/mm, about 1 % of the load at the end); why: without them the key still flies off before it touches.
- 2027-01-02 Decided: the guard refuses at 0.01 mm of sinking, three times the accepted solves; folded solves are judged on sinking only. An old folded row (0.20 mm error, `folded_left_20`, 0.014 mm) would be refused today; it was already marked not converged and nothing uses it.
- 2027-01-02 Decided: the guard sits in `docs/fe/handle_key_seat/seat.py`, which `handle_solve.py` and `halves.py` both run through; the cases themselves are unchanged, so stored solves stay valid.
- 2027-01-02 Decided: no change of shape proposed; why: there is no second position.

## Not in the model
No friction (careful for the key tipping back), links' pins without play. The key is held along its slot, as in the accepted solves; in the hand friction and the two springs do that.

## Tests
`tests/test_handle_key_guard.py` 6 passed (new). `tests/test_line_endings.py` 4 passed.
