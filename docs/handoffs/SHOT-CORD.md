# SHOT-CORD: a normal shot is best described by a 209 kN cord; the parts are judged at 313 kN and hold

## Result (session 1, 2026-12-24)
Status: ready.
Decided: one shot load set for fatigue, 190 gr, limb E 37, per side: **cable 1520, string 880, axle 2020, limb end 1720 N** (simulated on assumed inputs, free-cam model, highest of 12 runs at EA 313 kN, rounded up). It replaces 1376 / 627 / 1764 / 1489 N (EA 222.5, cam tied to the limb).
- The likely cord at a shot's speed and load is **209 kN (170 to 250)**, estimated from sources, not measured on his cord. It gives about 1250 N in the cable (1220 to 1340).
- Every machined part holds at the new set: cam 0.71 (margin 1.41, limit 1.3), next cam t5 0.69 (1.45), knob lip 0.78, limb clamp 0.70, axle 0.62, Tensioner 0.56, riser 0.47.
- Two rows pass 0.85. Knob screw 0.97 by the hand upper bound; about 0.34 (0.65 finger loose) read from contact solves, coarse, trust +-30 %. Bearing 1.04 on its static rating, a guideline (ledger #27) closed by Gabriel's choice of the Koyo 12-20: not a breach, a dent is possible.
- The free cam describes the shot better. Slow motion can check it; paper tabs cannot.
- Speed to quote for 250 gr: 39.0 m/s expected (37.1 to 40.6).
- Changed: only `docs/ballistics/cord/` and this file. No CAD, limit, test or twin load.
Check first: the choice of 313 for judging (Decisions 1), then the knob screw reading (`screw.py`).

## In plain words, for Gabriel
Your cord stiffens when it is pulled fast, but nobody has measured it on your actual string, so there is a likely value and a stiffest possible one. Until now a normal shot was calculated with a middle value and a dry fire with the stiffest. That was inconsistent: it is the same cord. I now check both with the stiffest one. The cable then sees about 10 % more force per shot than we thought, and the string about 40 % more. The parts you machine still last 5 000 shots with the usual safety factor of 5, and nothing needs to change on your drawings for this. The likely cord is softer, and pulls the cable less than the old figure. Two bought parts are less certain: the needle bearing is slightly over its maker's rating and may get a small dent (you already chose the stronger of the two makes), and the knob's screw is above our target by the crude calculation, though well inside by a finer but still rough one; that joint is already being improved. These are calculations, not measurements.

## Loads
Newtons per side, 190 gr, E 37 (simulated on assumed inputs; `docs/ballistics/cord/loads.json`).

| Case | Cable | String | Axle | Limb end |
|---|---|---|---|---|
| Old typed set, EA 222.5, tied cam | 1376 | 627 | 1764 | 1489 |
| Likely cord 209, middle of 12 runs | 1252 | 637 | 1441 | 1342 |
| Cord 170 to 250, 42 runs, low to high | 1223-1341 | 588-848 | 1402-1727 | 1282-1534 |
| Cord 313, 12 runs, low to high | 1386-1516 | 720-879 | 1733-2016 | 1556-1710 |
| **Set to use** | **1520** | **880** | **2020** | **1720** |
| 250 gr, highest at 170-250 / at 313 | 1099 / 1206 | 717 / 673 | 1407 / 1488 | 1227 / 1166 |
| 400 gr, highest at 170-250 / at 313 | 890 / 1063 | 586 / 646 | 1085 / 1233 | 1005 / 1014 |

- **Why two values existed.** `docs/strings/CORD_STIFFNESS_2026-12-22.md`: slow pull 170, shot 209, dry fire 229 kN. 222.5 is a middle with no speed correction; 313 is the top of the band times 1.15 for speed. They do not describe one cord. The same cord is only about 1.1 times stiffer in a dry fire.
- **Why a highest value.** Short waves in the cords move the peaks by about 5 % between neighbouring stiffnesses, so one run is not a load. The set's four peaks do not all come from one run: safe side. The auditor's run at 313 (1436 / 805 / 1872 / 1679) lies inside.
- **Are the peaks inside the stretch table?** Yes, all 24 runs of the tied model (EA 146 to 340, three bolts): worst -5.64 mm at EA 146, table to -6 (`tied.json`). The free model has no table. SHOT-SEAM's 75 kN rows are not used.

## Free cam or tied
Free: the real cable stretches by itself and nothing ties the cam to the limb. The tied cable peak barely moves with the cord (1333 to 1411 N for EA 170 to 313), so it hides the effect asked about. What a check would show (190 gr, simulated):

| On the bow | Free cam | Tied cam | Tells them apart? |
|---|---|---|---|
| String forward of rest (paper tabs) | 5 to 13 mm | 8.4 to 9.3 mm | no |
| Cam mark when the string stops, 7.8 to 8.0 ms after release | 0.7 to 1.2 deg short of rest | 3 to 5.5 deg past rest | **yes**, about 10 000 fps, mark on the cam |
| Limb axle outward past rest | 0.7 to 1.05 mm | 1.3 to 2.2 mm | weakly |

DRYFIRE-SETTLE's paper-tab test (4.8 against 8.1 mm) no longer works: 4.75 mm was the tied model before DRYFIRE-SIGN corrected it to 8.8.

## 250 gr speed
All three are limb E 35, EA 222.5, simulated. **40.7** m/s: tied model, no bearing loss. **40.3**: the same with needle-bearing friction. **41.5 to 41.7**: free tip, no losses; freeing the cam and tip adds about 0.9. Quote TWIN-RANGES' **39.0 m/s (37.1 to 40.6)**, which includes the losses; 40.7 only as "calculated, upper". Do not quote 41.5 to 41.7. The 0.9 gain would lift 39.0 to about 39.9, inside the range.

## Numbers
Fatigue, 25 000 cycles unless said (`docs/ballistics/cord/parts.md`, `parts.json`). Scaled from existing solves; no new FE. u is the share of the limit used.

| Quantity | u old | u at 209 | u at the set | Target | Label | Source file |
|---|---|---|---|---|---|---|
| Cam in his CAD (d13), worst spot | 0.50 | 0.51 | **0.71** | 0.77 | simulated | `docs/cam_dryproof/fe.json` |
| Next cam t5, cable groove round / string post neck | 0.49 / 0.45 | 0.50 / 0.46 | **0.69 / 0.63** | 0.77 | simulated | `docs/cam_tracks/fe.json`, `docs/dryfire/settle/parts_fe.json` |
| Knob lip | 0.77 | 0.76 | **0.78** | 0.85 | simulated, clamp assumed | `docs/dryfire/gains/knob.json` |
| Knob screw M6x20, hand, all the pull on the screw | 0.88 | 0.80 | **0.97, over** | 0.85 | assumed, upper bound | `docs/ballistics/free_tip/parts.py` |
| Knob screw from contact solves, tight / finger loose | 0.31 / 0.59 | 0.28 / 0.54 | **0.34 / 0.65** | 0.85 | simulated, one density | `docs/ballistics/cord/screw.json` |
| Knob screw, one shot, on yield | 0.75 | 0.71 | **0.79** | 0.85 | assumed, upper bound | `docs/dryfire/rejudge/rejudge.py` |
| Tensioner, slot edge / rear corner | 0.51 / 0.43 | 0.46 / 0.39 | **0.56 / 0.47** | 0.85 | simulated | `parts.json` |
| Tensioner screws M4x12 | 0.45 | 0.44 | **0.47** | 0.85 | assumed, upper bound | `docs/ballistics/free_tip/parts.py` |
| Limb clamp, slot face / wall / cap bore mouth | 0.59 / 0.50 / 0.61 | 0.48 / 0.41 / 0.50 | **0.67 / 0.58 / 0.70** | 0.85 | simulated, scaled estimate | `docs/dryfire/settle/README.md` 7 |
| Cam axle ASP23 | 0.54 | 0.44 | **0.62** | 0.85 | simulated, sister steel's limit | `docs/axle_bend/results.json` |
| Rear limb holder / riser | 0.31 / 0.40 | 0.28 / 0.36 | **0.36 / 0.47** | 0.85 | simulated | `parts.json` |
| Bearing HK0608 Koyo, static rating | 0.90 | 0.74 | **1.04, over** | guideline #27 | maker's rating | `docs/reviews/CAM_BEARING_2026-12-14.md` |
| Cable / string, one pull (no fatigue data exists) | 0.29 / 0.20 | 0.26 / 0.21 | **0.32 / 0.28** | 0.85 | assumed strength | `parts.json` |
| Nut riser / sear corner / sear axle bore / trigger cheek | 0.58 / 0.76 / 0.79 / 0.41 | same | **same** | 0.85 | simulated, latched 408 N (cheek: static, against 460 MPa at a 600 N string) | `px2_twin/effort/rows.json` nut_riser_fatigue, `docs/established/SEAR-ROUNDS-CAD.md`, `docs/established/TRIG-CHEEK-REJUDGE.md` |

The nut, sear and trigger feel the latched string force, not the shot's cable peak, so the cord choice does not change them. Shapes checked: SHA-256 of the cam, knob, Tensioner, clamp, holder and riser files match the recorded read-backs. t5 is not in his CAD yet.

## Typed loads for CAD-RESYNC-LAST (nothing changed here)
| Where | From | To |
|---|---|---|
| `px2_twin/effort/rows.json` `design_case.shot.loads`: Tp_N / Ts_N / axle_N / clamp_N | 626.7 / 1376.1 / 1763.5 / 1488.3 | 880 / 1520 / 2020 / 1720 |
| same, `label` | "..., cord EA 222.5 kN" | "190 gr bolt, limb E 37 GPa, cord EA 313 kN, cam free, highest of 12 runs (likely cord 209 kN: cable about 1250 N)" |
| same, `source_file`, `source_key` | `docs/dryfire/rejudge/shot_load.json`, `rows[2]` | `docs/ballistics/cord/loads.json`, `set` |
| `rows.json` `knob_screw_fatigue` | hand bound, u 0.88 | shows 0.97: replace with the joint DRYFIRE-PARTS chooses, or the contact reading, labelled |
| `rows.json` notes quoting "design case" u or 1376.1 N (cam window corner, knob lip, Tensioner, clamp, riser) | old u | u at the new set, after the rows are renewed for today's shapes |
| `px2_twin/effort/test_effort.py:621` (source of the design loads) and the pinned u of `test_fatigue_row_per_shot_loaded_7075_part_at_the_design_case` | `shot_load.json`; 0.99 / 0.78 / 0.51 / 0.50 / 0.40 | `loads.json` `set`; regenerate by the test's own path, old and new shown |
| `px2_twin/twin/test_build.py:334-342` (cam factor, `shot["Ts"]`) | 1376 N, u 0.515 | 1520 N, about 0.57 by scaling for the shape that test reads |
| `px2_twin/twin/test_effort_timeline.py:73` (comment; the sample stays inside the case) | 1376.1 N | 1520 N |

With the old cam's row (0.99 today) the page would show about 1.09 at the new set: renew the cam row in the same change. `docs/dryfire/rejudge/shot_load.json` stays as the record. CAM-FEET takes the new set for its fatigue margin.

## Decisions
- 2026-12-24 Decided: judge parts at EA 313 kN in the shot as in the dry fire; alternatives 209 (likely), 250 (top of the shot band), keep 222.5; why: one unknown cord cannot be soft in one case and stiff in the other, and the machined parts hold anyway. It is on the safe side: a cord at 313 in a dry fire would be about 284 in a shot.
- 2026-12-24 Decided: the highest of 12 runs, not one run; alternatives the middle, one run; why: peaks jump about 5 % between neighbouring runs.
- 2026-12-24 Decided: loads from the free-cam model; alternative the tied model; why: it lets the cable stretch by itself. Unproven until the slow-motion check.
- 2026-12-24 Decided: re-read the knob screw from TENSIONER-SLOT-CONTACT's cached contact solves; alternative a new solve; why: DRYFIRE-PARTS is replacing that joint.
- 2026-12-24 Decided: quote 39.0 m/s (37.1 to 40.6) for 250 gr; alternatives 40.3, 40.7, 41.6; why: the only one with the losses in it.

## Next steps
None.
