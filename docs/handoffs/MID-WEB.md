# MID-WEB: a 2 mm round at the groove's end and a lower notch corner bring the web to u 0.80 in a dry fire

## Result (session 1, 2026-12-26)
Status: ready. `simulated` on `assumed` inputs (GUIDE-HOLD's 30 sets of inputs), elastic; no dry fire measured. No CAD or twin touched.

- **One shape, u 0.80 at the 9-in-10 load with the guide held (0.05 mm play); 0.60 with today's loose guide.** Target 0.85. Today's sharp corner reads 1.25 and 0.82 (not converged). Two densities agree within 5 %.
- With a softer front spring (188 instead of 234 N m/rad) it reads 0.82. The margin to 0.85 is thin, and it is the design target, not the fail line.
- **Worst of 150 replays: u 1.16.** One or two replays pass yield. By hand (Neuber) that is about 0.2 % plastic strain in a spot, a small mark; no elastic-plastic run. Rule 28 ("One accidental dry fire: no yield, no fracture", real limit) is met at its 9-in-10 load, not at the very worst draw.
- **The shape:** round R2.0 between the groove's floors and a straight front wall 1.5 mm further ahead, the notch's lower corner 1.0 mm lower and 1.1 mm further ahead, web 0.05 mm thicker, round R0.4 at the groove's rear end. A round alone does not work: the peak moves to the notch's corner (726 against 711 MPa per 100 N). Exact dimensions: `docs/dryfire/mid_web/README.md` 3.
- Least room to the carriage 0.209 mm (today 0.221; guideline 0.2). Same set-up, his 2 mm end mill in 0.05 to 0.1 mm steps.
- **The CAD edit fits one save with GUIDE-HOLD's screws** (same MidPlateV2 files), and is worth making without them.
- Auditor first: README 3 and 5; `python -m docs.dryfire.mid_web.verdict new` (cached solves).

## Numbers
Web of one MidPlateV2, von Mises / 460 MPa, typical / 9 in 10 / worst of 150 replays, highest zone.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| New, guide loose | 186 / 278 / 351 MPa | 460 | 0.40 / 0.60 / 0.76 | simulated, two densities | mid_web/verdict.json |
| New, guide held, no play | 203 / 324 / 476 MPa | 460 | 0.44 / 0.70 / 1.04 | simulated, two densities | same |
| New, guide held, 0.05 mm play | 220 / 369 / 535 MPa | 460 | 0.48 / 0.80 / 1.16 | simulated, two densities | same |
| New, groove's rear end, play | 173 / 285 / 420 MPa | 460 | 0.38 / 0.62 / 0.91 | simulated, two densities | same |
| Today, guide loose | 252 / 378 / 507 MPa | 460 | 0.55 / 0.82 / 1.10 | simulated, one density, sharp corner | same |
| Today, guide held, 0.05 mm play | 311 / 573 / 828 MPa | 460 | 0.68 / 1.25 / 1.80 | simulated, one density, sharp corner | same |
| Highest point of cocking, web | 101 -> 72.4 MPa | 460 | 0.22 -> 0.16 | simulated, one density | mid_web/normal.json |
| Folding, 100 N of thumb, web | 392 -> 290 MPa | 460 | 0.85 -> 0.63 | simulated, one density; load assumed, upper bound | same |
| Least room to the carriage | 0.221 -> 0.209 mm | 0.2 guideline (rule 19) | 0.009 mm | simulated on CAD | mid_web/room.json |
| Mass per plate | -0.04 g | - | - | hand, from volume | README 3 |

Geometry: export 2026-12-25; the SHA-256 of both MidPlateV2 and both PlateSliderV3 files still matched on 12-26. A normal shot and latch were not solved: the string clears the guide by 0.47 mm, and latch lies below the cocking peak.

## Decisions
- 2026-12-26 Decided: the notch's corner goes lower together with the round; alternative a round R0.7 to 1.0 alone; why: alone it only moves the peak.
- 2026-12-26 Decided: wall 1.5 mm ahead and R2.0; alternatives R1.0, R1.5; why: the web itself then governs, not the corner, and nothing passes there.
- 2026-12-26 Decided: web only 0.05 mm thicker; why: the carriage's side room goes 0.30 -> 0.25 mm and the least room stays above the 0.2 guideline.
- 2026-12-26 Decided: R0.4 at the rear end with the wall 0.05 mm out; alternative R0.5; why: R0.5 left 0.19 mm to the carriage.
- 2026-12-26 Decided: 9 in 10 taken over 150 replays (30 sets of inputs, 5 stiffnesses each); why: a few percent of stiffness moves one run's highest load by up to 10 %.
- 2026-12-26 Decided: no elastic-plastic run; why: the 9-in-10 load is under 0.85, and the spec asks for it only otherwise.

## Next steps
A CAD task: README 3 on both MidPlateV2 and SliderBody_SlotMaster (the liner follows), with GUIDE-HOLD's screws if they are approved by then. Then re-solve the twin's MidPlateV2 stress field.
Old against new, to show after the edit: `docs/cards/MID-WEB_round.png`.
