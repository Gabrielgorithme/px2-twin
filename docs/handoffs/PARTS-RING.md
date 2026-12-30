# PARTS-RING: the Tensioner's arm rings too, over yield at a hidden edge no row reads; the other parts follow or are known

## Result (session 2, 2026-12-30, after the independent check)
Status: ready. Study only: no CAD, no Effort row, no limit changed. All `simulated` on assumed weight and damping, 30 dry fires, nine in ten; no dry fire has been measured.
- **Tensioner, rear corner's low edge: u 1.29 at the likely 2 % damping, 1.04 at 5 %; at the CAD's 0.2 mm ledge in the same edge 1.34 and 1.13.** Following at once it would be 0.54 to 0.58. The arm's end bobs at about 470 Hz. Held as it really is, screwed to the riser's lip from above.
- **It marks, it doesn't bend** (audit's elastic-plastic solve): under 0.6 mm deep, knob back within 0.1 um. Still yield, on a part where no mark was accepted. The cure is TENSIONER-EDGE-CAD.
- Known and open: riser's window corner 0.91 -> 1.09 to 1.12, neighbour's corner 0.82 -> 0.98 to 1.00 (POST-SWING, bow's body held still; cure RISER-CORNER-CAD). Rear limb holder 0.83 to 0.85.
- The other rows follow at once or stay under 0.85, except those already accepted (cam marks, axle's dent, cords) and the bearing's closed guideline. The cam string post's factor is **not known** (1.03 to 1.7); its mark is accepted either way.
Auditor first: `part(hold="lip")` in `tensioner.py` and the ledge on a finer mesh.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Low edge / ledge, lip hold, 2 % | 594 / 618 MPa | 460 MPa | 1.29 / 1.34 | simulated, one density | swing_lip.json |
| same, 5 % | 480 / 521 MPa | 460 MPa | 1.04 / 1.13 | simulated, one density | swing_lip.json |
| same, sides gripped, 2 %; 5 % | 585 / 574; 513 / 521 MPa | 460 MPa | 1.27 / 1.25; 1.12 / 1.13 | simulated, one density | swing_grip.json |
| same, lip, cable 0.5 deg down, 2 % | 691 / 728 MPa | 460 MPa | 1.50 / 1.58 | simulated, one density | swing_lip.json |
| Corner's top (the row), 2 % / 5 % | factor 1.06 / 1.03 | 0.85 | 0.83 / 0.81 | simulated | results.json |
| Arm's natural frequencies, lip | 471, 1488, 2048 Hz | - | - | simulated | swing_lip.json |
| Middle's front above the body's plates, lowest, 2 % | 0.34 mm down | 0.30 mm gap | touches | simulated, highest of 30 | swing_lip.json |
| Strain kept at the edge; depth | 0.1 to 0.35 %; under 0.6 mm | none | - | simulated, one solve | audit of 2026-12-30 |
| Cable at the knob, rise 10 to 90 % / width | 0.46 / 0.41 ms | - | - | simulated | hist.json |
| Every row with a dry-fire load | table | - | - | simulated | results.json, README.md |

Files: `docs/dryfire/ring_parts/`.

## What the scripts need
- **POST-SWING's files, not on this branch:** `whip.py` needs `docs/dryfire/swing/posts/push.py` and its histories; run it from a tree that has POST-SWING. Without them its saved `whip.json` stands. `table.py` runs here: riser and rear holder numbers are typed in from POST-SWING's handoff, because this branch's Effort rows are older (0.81 and 0.60).
- Histories: `docs/dryfire/swing/shot/study.py` writes `scratch/settle/shot_swing`, POST-SWING's `push.py` writes `scratch/settle/post_swing`; both git-ignored. Other folders: environment `PX2_SHOT_HIST`, `PX2_POST_HIST`.
- FE cache: `tensioner.py` reads `dd1e11c6ea965cdf`; `rayleigh.py` four older solves named in it.

## Decisions
- 2026-12-30 Decided: the arm gets natural shapes and stress over time; alternative: one mass on one spring; why: that guess misses the low edge.
- 2026-12-30 Decided: headline with the lip hold and 2 % damping; before: sides gripped, 5 %, u 1.11; why: the audit read the twin's screws, and little in this joint rubs.
- 2026-12-30 Withdrawn: "the real joint is looser". The judged solve's bigger knob drop comes from its load's 57 N downward part.
- 2026-12-30 Decided: axle, clamp, cam bore and cords take no extra factor for the cam's bounce; it is already in the bow model's loads.
- 2026-12-30 Decided: no Effort row here; TENSIONER-EDGE-CAD brings it with the new shape.

## Next steps
None here. A tap test of the real arm (expected near 470 Hz) would settle frequency and damping.
