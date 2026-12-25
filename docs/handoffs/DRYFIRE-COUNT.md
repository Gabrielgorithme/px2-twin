# DRYFIRE-COUNT: the cords, not the cam, end the bow, perhaps at the first dry fire

## Result (session 1, 2026-12-25)
Status: ready. Calculated on assumed loads; no dry fire was ever measured. Rule 28 is not judged again.
- **Cam:** the first dry fire marks it and the mark then stops growing; a crack is likely after about 600 dry fires, with a range from 9 to 8 000 (simulated).
- **Whole bow:** the cable ends it first, somewhere between the first dry fire and about the 60th (25 to 86 over the load band), because its real strength is unknown (assumed 4777 to 7200 N against a 5050 N pull).
- **The string is as doubtful (new):** the bow swings back, and the second swing pulls it to 3130 N at 20 ms, not the 2630 N of DRYFIRE-SETTLE, which stopped at 8 ms. Its assumed strength is 3091 N. Less sure: the string meets the bolt guide on the way and that contact is left out.
- **The mark:** 0.50 % permanent strain at the string post neck, 0.26 % by the cable groove; the second dry fire adds none. The cam's tracks move 2 um at most, against 50 that would matter.
- **Rear limb holders and their three M4: uncertain.** The count is for a holder glued to the riser; the real joint slips. HOLDER-SLIP settles it.
- **After any dry fire, before the next shot:** both cables and the string over their whole length and at the eyes (replace them); turn each cam by hand (rough bearing: replace); the cams' string post with a magnifier; the four limb clamps; whether the rear limb holders moved.
Auditor first: `docs/dryfire/count/life.py` from `life_in.json` + `ring.json`; the solver fault in README 2; the string's second swing.

## Dry fires per part, low / likely / high (`docs/dryfire/count/answer.md`)
| Part | First mark | Replace | Crack or break | Label |
|---|---|---|---|---|
TABLE

Low stacks the high load corner, the worst curve and a scatter factor of 5.8. "Replace" is a precaution before a crack is likely; for the cords it is after every dry fire.

**Cable, by its real strength** (dry fires to a break; load low 4740 / likely 5050 / high 5350 N; within a factor of about 5):

| 4777 N | 5050 | 5500 | 5940 | 6500 | 7200 | 8000 |
|---|---|---|---|---|---|---|
CABLE

The break test DRYFIRE-PARTS describes (one finished cable pulled) replaces this table by one column.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Neck, permanent strain, fire 1 first swing / after ringing / fire 2 | 0.27 / 0.50 / +0.00 % | mark accepted (#28) | - | simulated | `cam_cycle.json` mid:cyc:2 |
| Cable groove feet, fire 1 / fire 2 | 0.26 / +0.00 % | same | - | simulated | same |
FINE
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
- 2026-12-25 **Runs shortened:** fine mesh 1 dry fire instead of 3, mid 2 instead of 3 (the second adds nothing); softer material not finished (stopped here at step 2 of 10 for the PC's memory, then withdrawn from Winder's queue); `point.py` covers a yield of 376 MPa instead.
- 2026-12-25 Decided: no question to Gabriel; no limit, part or price changes.

## Next steps
None here. HOLDER-SLIP for the holders; the cable's break test decides the bow's count.
