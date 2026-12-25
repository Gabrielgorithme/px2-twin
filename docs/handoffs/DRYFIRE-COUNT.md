# DRYFIRE-COUNT: the cords, not the cam, end the bow, perhaps at the first dry fire

## Result (session 1, 2026-12-25)
Status: ready. Calculated on assumed loads; no dry fire was ever measured. Rule 28 is not judged again.
- **Cam:** the first dry fire marks it and at the likely load the mark then stops growing (at the high load it may still creep, 0.80 to 0.98 % over 50); a crack is likely after about 500 dry fires, with a range from 9 to 8 000 (simulated).
- **Whole bow:** the cable ends it first, somewhere between the first dry fire and about the 60th (25 to 86 over the load band), because its real strength is unknown (assumed 4777 to 7200 N against a 5050 N pull).
- **The string is as doubtful (new):** the bow swings back, and the second swing pulls it to 3130 N at 20 ms, not the 2630 N of DRYFIRE-SETTLE, which stopped at 8 ms. Its assumed strength is 3091 N. Less sure: the string meets the bolt guide on the way and that contact is left out.
- **The mark:** 0.50 % permanent strain at the string post neck, 0.26 % by the cable groove; the second dry fire adds none. The cam's tracks move 2 um at most, against 50 that would matter.
- **Rear limb holders and their three M4: uncertain.** The count is for a holder glued to the riser; the real joint slips. HOLDER-SLIP settles it.
- **After any dry fire, before the next shot:** both cables and the string over their whole length and at the eyes (replace them); turn each cam by hand (rough bearing: replace); the cams' string post with a magnifier; the four limb clamps; whether the rear limb holders moved.
Auditor first: `docs/dryfire/count/life.py` from `life_in.json` + `ring.json`; the solver fault in README 2; the string's second swing.

## Dry fires per part, low / likely / high (`docs/dryfire/count/answer.md`)
| Part | First mark | Replace | Crack or break | Label |
|---|---|---|---|---|
| Cam, string post neck | 1st | 8.9 / 67 / 370 | 8.9 / 570 / 8 100 | simulated, sourced curves |
| Cam, feet by the cable groove | 1st | 240 / 410 / 5 700 | 240 / 5 200 / 100 000+ | simulated, sourced curves |
| Limb clamps (slot face, cap's bore mouth; dent by the axle) | 1st | 200 / 300 / 1 800 | 200 / 4 900 / 12 000 | estimate from existing solves, sourced curves |
| Cable mount and knob, new shape w13 | none expected | 1 200 / 1 900 / 11 000 | 1 200 / 100 000+ / 100 000+ | estimate from existing solves, sourced curves |
| Riser | none expected | 1 200 / 1 800 / 10 000 | 1 200 / 100 000+ / 100 000+ | estimate from existing solves, sourced curves |
| Rear limb holders | unknown (joint slips) | 2 500 / 4 400 / 26 000 | 2 500 / 26 000 / 92 000 | UNCERTAIN: glued model (u 0.83); the real joint slips, about 2100 N of friction (assumed) against 3920 N. HOLDER-SLIP settles it |
| Rear limb holders' three M4 | unknown (joint slips) | no data | no data | UNCERTAIN: the glued model puts no load on their shanks, so no count can be read from it. HOLDER-SLIP settles it |
| Cam axles, ASP23 | none expected | 33 / 210 / 290 | 170 / 1 000 / 7 300 | estimate, a sister steel's curve |
| Shoulder screw M8 12.9 (w13) | none expected | 310 / 1 500 / 7 700 | 1 500 / 7 700 / 38 000 | estimate, VDI 2230 |
| Cable mount screws M4 | none expected | 100 / 520 / 2 600 | 520 / 2 600 / 13 000 | estimate, VDI 2230, stress assumed |
| Limbs | none expected | 1 000 / 10 000 / 100 000+ | 10 000 / 100 000+ / 100 000+ | assumed: 0.147 % reversed strain of 0.78 %; not solved here |
| Cable | unknown | 1 / 1 / 1 | 0 / 7.4 / 86 | strength assumed; rope curve measured on another rope. Not one number: read by_strength_N |
| String | unknown | 1 / 1 / 1 | 0 / 5.9 / 160 | as the cable; its second-swing peak is less sure |
| Cam needle bearings | 1st | 1 / 5 / 20 | no data | assumed; 2.44 x its static rating, dent about 2.17 um; no data on cracking |

Low stacks the high load corner, the worst curve and a scatter factor of 5.8. "Replace" is a precaution before a crack is likely; for the cords it is after every dry fire.

**Cable, by its real strength** (dry fires to a break; load low 4740 / likely 5050 / high 5350 N; within a factor of about 5):

| 4777 N | 5050 | 5500 | 5940 | 6500 | 7200 | 8000 |
|---|---|---|---|---|---|---|
| 0 / 0 / 0 | 1.6 / 0 / 0 | 4.9 / 2.7 / 0 | 12 / 7.4 / 2.7 | 32 / 21 / 8.1 | 86 / 63 / 25 | 210 / 160 / 69 |

The break test DRYFIRE-PARTS describes (one finished cable pulled) replaces this table by one column.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Neck, permanent strain, fire 1 first swing / after ringing / fire 2 | 0.27 / 0.50 / +0.00 % | mark accepted (#28) | - | simulated | `cam_cycle.json` mid:cyc:2 |
| Cable groove feet, fire 1 / fire 2 | 0.26 / +0.00 % | same | - | simulated | same |
| Neck elastic peak, second swing, mid / fine mesh | 757 / 756 MPa | 460 | 1.64 | simulated, two densities | `second_density.json` |
| Neck, dry fires to a crack, likely reading, mid / fine | 570 / 470 | - | - | simulated; swing on two densities, plastic mark on one | same |
| Feet, same | 5 270 / 5 390 | - | - | same | same |
| Neck over 50 fires, creeping rule: likely / high load | 0.44 to 0.44 / 0.80 to 0.98 % | - | - | simulated, one point | `point.json` |
| Tracks moved, largest / string post's mean | 2.05 / 0.3 um | 50 um | - | simulated | `cam_cycle.json` |
| One dry fire's share of the neck's life | that of about 90 shots (NASA curve, the harshest), thousands on the others | - | - | simulated | `life.json` |
| Dry fires still in the cam after 5 000 shots, low / likely | 2 / about 570 | - | - | simulated | below |

N dry fires plus 5 000 shots: N / N_dry + 5000 / N_shot = 1. Harshest curve with scatter: the shots alone use 79 % (6 320 shots, von Mises as tension), leaving 14 dry fires at the likely load, 2 at the high one. On the middle curve the shots use almost nothing.

## Decisions
- 2026-12-25 Decided: 60 ms of ringing, not 8; why: the second swing holds the string's highest pull.
- 2026-12-25 Decided: the likely cam count reads von Mises as tension (570); alternative the direction really pulled (8 100, given as the high end); why: the neck is partly squeezed, and the safer reading is the honest middle.
- 2026-12-25 Decided: NLGEOM on; why: without it this CalculiX gets kinematic hardening wrong (252 for 650 MPa on a cube).
- 2026-12-25 Decided: low corner EA 272 with loss 0.05 (4740 N); why: the 4620 N case loses its energy balance after 8 ms.
- 2026-12-25 **Runs shortened:** repeated-load solve on the mid mesh only, 2 dry fires instead of 3 (the second adds nothing). Fine mesh (cut to 1) and softer material (cut to 2) were queued on Winder but not solved: withdrawn at 16:44 behind another task's long solves; the softer one had been stopped here at step 2 of 10 for the PC's memory. In their place: the fine linear solves (`second_density.py`) and `point.py` (yield 376 MPa).
- 2026-12-25 Decided: no question to Gabriel; no limit, part or price changes.

## Next steps
None here. HOLDER-SLIP for the holders; the cable's break test decides the bow's count.
