# PARTS-RING: do the other parts ring in a dry fire too?

Everything here is **simulated on assumed weight and damping**: 30 dry fires of `docs/dryfire/swing/shot`, nine in ten. Nothing is measured. u = 1 is yield, the target is 0.85. Likely damping is 2 %; 5 % is the kind value.

**Answer.** Most parts follow at once. What rings: the riser and the rear limb holder (known from POST-SWING), the cams a little, and, new, the **Tensioner's arm**. Its end (40 g of arm, 32 g of steel knob and screw a side) bobs up and down at about 470 Hz. The spot judged today, the top of the rear corner, hardly feels it. The **low edge of the same corner goes over yield**: u 1.29, and 1.34 at a 0.2 mm ledge the CAD has in that edge. What it leaves is a mark too small to see, not a bend.

| Part | u now | Factor, 2 % / 5 % | u with ringing, 2 % / 5 % |
|---|---|---|---|
| **Tensioner, rear corner's low edge (no row)** | 0.54 | **2.4 / 1.9** | **1.29 / 1.04** |
| **Same edge, at the ledge (no row)** | 0.58 | **2.3 / 2.0** | **1.34 / 1.13** |
| Riser, window corner (POST-SWING, bow's body held still) | 0.91 | 1.23 / 1.20 | **1.12 / 1.09** |
| Riser, neighbour window's corner (same) | 0.82 | 1.22 / 1.20 | **1.00 / 0.98** |
| Rear limb holder (same) | 0.66 | 1.29 / 1.26 | 0.85 / 0.83 |
| Riser, 10 mm hole (same) | 0.55 | - / 1.25 | - / 0.69 |
| Cam, string post: neck / foot / lug | 1.65 / 1.32 / 1.23 | **not known**: 1.03 to 1.7 | over 1.0, accepted mark |
| Cam, cable foot / groove / hole wall | 1.31 / 1.29 / 0.99 | 1.01 to 1.02 | 1.34 / 1.32 / 1.00, accepted mark |
| Cam, cable post's lobe | 0.61 | 1.18 / 1.07 | 0.72 / 0.66 |
| Cam bore (3 rows), needle bearing | 0.16 to 0.49, 2.44 | at once: the cam's bounce is already in the load | same; the bearing's rating is a closed guideline |
| Axle | 0.55 | at once: already solved in time | 0.55 |
| Limb clamp: slot wall / exit edge / end wall; limb's end face | 0.63 / 0.45 / 0.04; 0.03 | up to 1.10 / 1.07 | 0.69 / 0.47 / 0.04; 0.03 |
| Limb clamp: round / axle's dent | 0.66 / 1.05 | up to 1.07 | 0.71 / 1.13, accepted dent |
| Tensioner, rear corner's top (the row) | 0.78 | 1.06 / 1.03 | 0.83 / 0.81 |
| Cable knob / its M8 screw | 0.63 / 0.60 | 1.02 / 1.07, on the cable's share | 0.63 / 0.61 |
| Front limb holder; limb posts, upper / lower | 0.83; 0.77 / 0.74 | at once: over 100 kHz and 11 kHz, load rises in 1.5 ms or more | same |
| String eye, cable eye | 1.00 / 1.06 | at once: the cords are the bow model's own moving masses | same, accepted |
| Carriage, slider, nut, sear, trigger, rear pin, limb strain, crown | no dry-fire load | the string has left them (DRYFIRE-HITS) | |

**Cam, string post.** The string's saved history has steps as short as its own sampling. If they come from the bow model's cord pieces, the factor is near the first pull's 1.03; if they are real, a mass on a spring at the post's 20 kHz makes 1.4 (5 %) to 1.7 (2 %) of them. The mark is accepted either way.

## The arm
| u, low edge / ledge | 2 % | 5 % | 10 % |
|---|---|---|---|
| **Screwed to the riser's lip from above, as it is** | **1.29 / 1.34** | 1.04 / 1.13 | 1.02 / 1.12 |
| Gripped on its sides, as the judging solve held it | 1.27 / 1.25 | 1.12 / 1.13 | 1.05 / 1.15 |
| Lip, cable 0.5 deg down / up from the knob | 1.50 / 1.58; 1.12 / 1.22 | 1.15 / 1.10; 1.10 / 1.19 | |
| Lip, landing on the body's plates (0.30 mm below) | 1.36 / 1.30 | does not land | |
| Lip, half as stiff | 1.08 / 1.18 | | |

- **Why there.** The cable pulls 7 mm above the arm's middle: it stretches the corner and bends the arm's end down. Slowly loaded, the two cancel at the low edge. In a dry fire the bend comes late, so the edge sees first one, then the other. Damping therefore changes little.
- **Second pull.** At 2 % the lip hold is worst at 20.7 ms: the second pull meets an arm that still swings.
- **How bad.** The audit's elastic-plastic solve: 0.1 to 0.35 % strain kept at the edge, a zone under 0.6 mm deep, the knob back within 0.1 um. No crack from one or a few dry fires is expected (general knowledge). A second dry fire adds about as much again. It is still yield on a part where none was accepted.
- **Cable's angle** matters most: the arm is soft up and down (540 N/mm). The CAD's cable is level within 0.1 deg.
- **Cures.** Corner 1.5 mm back, worst place of the corner at 2 / 5 %: 1.08 / 0.99 on the lip, 1.47 / 1.15 gripped, because the ledge moves back with it. Titanium screw set or 1.5 mm more on top: no cure. A pad under the arm: worse. The audit's corner back plus one smooth 1 mm chamfer: 0.96 / 0.85. The cure is being drawn in TENSIONER-EDGE-CAD.

**Checks.** The audit rebuilt it with CalculiX and its own time stepping: 493 Hz, u 1.12 and 1.26 gripped, 1.04 and 1.35 on the lip, where this has 496 Hz, 1.12 and 1.27, 1.04 and 1.29. `modal.py` now refuses inside-out elements and gives them straight sides (85 of 21 995); the results moved by 1 % or less. With the same load, the glued knob joint and the rubbing one agree within 1 % (audit).

**Not covered.** The give of the lip and of the riser under the arm; the hold-down bracket's weight. The ledge is read on one mesh (0.25 mm) and may climb on a finer one. Two of the 30 runs stop at 24 ms, so the arm is judged on two pulls.

**Files.** `hist.py`, `whip.py`: rise times and mass-on-spring factors from the raw histories. `modal.py`: natural shapes, stress over time. `tensioner.py`, `swing.py`: the arm. `parts.py`, `clamp.py`, `rayleigh.py`: the rest. `table.py` -> `results.json`. Run from the repository's root; what they need is in `docs/handoffs/PARTS-RING.md`.
