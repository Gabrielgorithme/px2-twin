# MID-WEB: MidPlateV2's thin web beside the carriage's notch, made to hold a dry fire

`simulated` on `assumed` inputs: GUIDE-HOLD's 30 sets of inputs (limb E 37 GPa, cord EA 313 kN, no bolt). No dry fire measured. Shape from his CAD's
export px2_2026-12-25; both MidPlateV2 files and both PlateSliderV3 files still have the SHA-256 recorded with it (checked 12-26). Nothing here touches his CAD.

    python -m docs.dryfire.mid_web.web take | web solve <shape> 1 0.7 | web fit <shape> | loads <shape> | verdict <shape> | web normal <shape> | room <shape> | picture new
    shapes: today, new. GUIDE-HOLD's code: `git archive run2/GUIDE-HOLD docs/dryfire/guide_hold` into scratch/gh_branch until it is merged; its runs: PX2_GH_RUNS.

## 1. What is there today
The groove's front end is a real sharp corner in the CAD: floor |y| 6.2 (1.3 mm web) meets the wall to the full 4 mm at 90 deg, and the first step (|y| 6.4,
1.1 mm web) does the same. No round is drawn. A flat end mill leaves it sharp; one with a corner radius would leave r 0.2 to 0.5, which nobody asked for.
Right beside it the notch's R1.1 corner starts, so both weak spots add up. All of today's web runs 0.30 mm from the carriage's path; the notch's bottom 0.22 mm.

## 2. What helped, step by step
Highest stress in the web, 100 N down on the guide's front pocket, one plate:

| Shape | MPa | Where |
|---|---|---|
| today | 711 (sharp, rises with the mesh; GUIDE-HOLD read 919) | groove's front end |
| round R1.0 there, nothing else | 726 | moves to the notch's corner beside it |
| and the notch's corner 1.5 mm lower | 527 | the same |
| and R1.5, notch's wall 0.25 mm out at its foot | 505 | the web itself, bending: the corner no longer counts |
| **new shape:** R2.0, web 0.05 mm thicker, both steps narrower, round at the rear end | **492** (two densities: 492, 492) | the web itself |

A round alone does not do it. The notch's corner has to move away from the groove's end.

## 3. The new shape, for the CAD task
Frame B, both MidPlateV2 (part and mirror). Depths from the inner face |y| 3.5. Line and arc numbers are nominal, to 0.05 mm.

| Sketch / feature | Today | New |
|---|---|---|
| Cut-StowGroove, depth | 2.70 (web 1.30) | **2.65 (web 1.35)** |
| Cut-StowStep1, depth | 2.90 (web 1.10) | **2.85 (web 1.15)** |
| Cut-StowStep2, depth | 3.25 (web 0.75) | **3.20 (web 0.80)** |
| Front wall of the groove and of both steps | arc R1.69 near (1.27, 9.78) to (2.41, 10.74); steps: R1.1 rounds | **one straight wall** through (2.13, 8.55) and (3.77, 9.70), 35.15 deg from x, from the curved slot into the notch: 1.5 mm further ahead |
| Floor to that wall, all three floors | sharp | **round R2.0**; the flat floors end 2.0 mm before the wall |
| Groove's rear end, wall | arc R39.54 about (-27.15, -16.45), end round R1.0 about (-12.38, 19.15) | **R39.49 and R0.95**, same centres (wall 0.05 mm further out) |
| Groove's rear end, floor to that wall | sharp | **round R0.4** |
| Step 1's side | arc R29.28, then a line from (0.38, 13.18) | arc **R29.55**, same centre (-23.56, -3.67), then its tangent line from (0.60, 13.34) straight to the new front wall at (3.36, 9.42); no R1.1 round |
| Step 2's side | arc R29.78, line from (0.82, 13.42) | arc **R29.90**, same centre, line from (0.92, 13.49) to the front wall at (3.60, 9.59); no R1.1 round |
| Notch's rear wall (SliderBody_SlotMaster, MidPocket) | arc R30.04, line (0.16, 14.76) to (2.81, 10.51) | arc **R30.10**, same centre; line (0.21, 14.80) through (3.07, 10.67) to **(3.92, 9.44)** |
| Notch's lower front corner | R1.1 about (3.74, 11.10), bottom z 10.00 | **R1.1 about (4.83, 10.07), bottom z 8.97**; its front side runs up parallel to the rear wall, 2.2 mm from it, and meets today's front wall at (5.32, 11.28) |

- The notch's outline comes from SliderBody_SlotMaster, so the liner's (IgliCoating) cut follows by itself. The spacer behind starts at x 6.40, the notch ends at x 5.92.
- Metal between the curved slot and the notch's new corner: 2.15 mm, 4 mm thick.
- Cutting: same side, same set-up. Rounds: a finishing pass in steps of 0.05 to 0.1 mm with the 2 mm end mill he uses for the groove (corner radius 0.2 or less, so it
  gets into the two steps). A 4 mm ball would cut 0.9 mm into the thicker floor beside each step: not that one. Inside corners seen along y stay R1.1.
- The curved slot's own wall and the front pin's path do not change. Volume 12688 to 12675 mm3: 0.04 g less per plate.

## 4. Room to the carriage
Least distance over the whole folding path, nominal CAD, mm. Simulated geometry, read at most 0.01 mm too large.

| Zone | Today | New |
|---|---|---|
| Floors | 0.300 | 0.209, at the plate's top edge (-9.95, 6.35, 22.95) |
| Notch's wall and bottom | 0.221, at the bottom (3.74, 7.5, 10.0) | 0.244 |
| Groove's front end | 0.336 | 0.333 |

The least falls from 0.221 to 0.209 mm; the guideline (rule 19, an agents' convention, no real limit) is 0.2. Sideways the carriage
has 0.25 mm over the flat floors (0.30 today, less the 0.05 of thicker web); the 0.209 is beside a step's edge. The rear carriage pin, the midarm and the lever do not reach the changed zone; that was read from bounding boxes in the folded pose only.

## 5. Strength
Web of one MidPlateV2, von Mises over 460 MPa (7075-T6). Typical / 9 in 10 / worst. Elastic. The replay is touchy (a few percent of stiffness moves one
run's highest load by 10 %), so each shape is replayed with its own stiffness and four neighbours 7 % off: 150 replays of 30 sets of inputs.

| Guide | Today (sharp corner, one density, rises with the mesh) | New, density 1 | New, density 0.7 |
|---|---|---|---|
| loose, as built | 0.547 / 0.823 / 1.10 | 0.395 / 0.592 / 0.744 | 0.404 / 0.604 / 0.763 |
| held, no play | 0.651 / 1.04 / 1.44 | 0.439 / 0.696 / 1.03 | 0.442 / 0.703 / 1.04 |
| held, 0.05 mm play at the screws | 0.677 / 1.25 / 1.80 | 0.475 / 0.797 / 1.14 | 0.478 / **0.801** / 1.16 |

Replays over yield, worst zone: today 3, 21 and 23 of 150; new 0, 1 and 2 of 150. The groove's rear end, new: 0.62 at 9 in 10, 0.91 worst.

**The worst runs.** u about 1.16 is elastic. By hand (Neuber's rule) it means about 0.2 % plastic strain in a spot on the web: a small mark. No elastic-plastic FE was run,
because the 9-in-10 load stays under 0.85.

**How sure.** With a front spring of 188 instead of 234 N m/rad (a trial shape's fit) the same shape reads 0.82 at 9 in 10. The fit of the spring misses its FE points by about 4 %.

**Normal use** (one density, MPa in the web, yield 460):

| Case | Today | New |
|---|---|---|
| Highest point of cocking (limb E 40 GPa) | 101 | 72.4 |
| Folding, 100 N of thumb on the front pin (`assumed`, upper bound) | 392 | 290 (u 0.63) |

Latched is below the cocking peak (MID-BR). In a normal shot the string passes 0.47 mm clear of the guide, so nothing presses on the web. Both are reasoned from earlier results, not solved here.

## 6. Limits of the method
- Method: two still FE solves give the stress for any force and moment at the strip's front end; the runs' own force and moment come from GUIDE-HOLD's two-beam
  model with this shape's stiffness. With GUIDE-HOLD's own spring it repeats its numbers (draw 1: 777 and 862 MPa). A push at the rear lug is read about 20 % low by the
  beam: at most 0.02 on u.
- The runs themselves (the string's swing) are GUIDE-HOLD's, made with today's web.
- The two plates are taken to share the load equally, as there.
