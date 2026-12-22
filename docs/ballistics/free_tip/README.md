# Free limb tip and cam: the loads of a normal shot (SHOT-FREE-TIP, 2026-12-22)

Everything here is `simulated` on assumed inputs; no load has been measured. Loads are per side, N. Nothing uses these
loads yet: the present shot model and every part's sizing load are unchanged.

- Model: `px2_twin/sims/shot_dynamics/free_tip.py` (module doc). Runs: `study.py` -> `runs.json`. Parts: `parts.py` -> `parts.json`, `parts.md`.
- Bow: p2_sized, limb E 37 GPa, 190 gr bolt, cord EA 222.5 kN (split 170 / 238 kN over the 10-strand string and 14-strand cable) unless a table says otherwise.

## 1. Limit checks: tip and cam held on the slow path

| Run, E 37, 190 gr | Tp | Ts | Axle | Bolt m/s |
|---|---|---|---|---|
| Lumped model, today's load (BAL-03) | 646 | 1416 | 1814 | 46.4 |
| New loop, one string piece, tip and cam held | 646 | 1416 | 1814 | 46.4 |
| Chain model (BAL-04 / BAL-11), 4 / 8 / 16 pieces | 637 / 631 / 624 | 1421 / 1468 / 1591 | 1820 / 3338 / 4785 | 46.2 / 46.1 / 46.1 |
| New loop, same end condition, 4 / 8 / 16 pieces | see runs.json (largest piece, not the mean) | 1421 / 1467 / 1595 | 1819 / 3370 / 4744 | 46.2 / 46.2 / 46.1 |

BAL-04's own build (154 gr, EA 300): lumped 1311 (published 1311), new loop 1311; chain with 8 pieces 1711 with the string alone
and 1733 with every loss (published 1735), new loop 1709.

**Why the old chain never converged.** Its string ends at a point given by the bow's slow path, not on the cam. Near
brace that point moves almost infinitely fast with the bow coordinate, so it kicks the chain as the bow passes brace, and a
finer chain feels the kick more. Changing only that end, with tip and cam still held, removes it:

| Tip and cam held, string ending on the cam, 4 / 8 / 16 / 32 pieces | 1384 / 1379 / 1376 / 1374 N of cable |
|---|---|

On BAL-04's build the same change takes 1709 to 1282 N. The 32 % was that end condition, not a real load.

## 2. Convergence, tip and cam free

<!--CONV-->
| Pieces per cord | Tp | Ts | Axle | Limb tips | Energy error, mJ |
|---|---|---|---|---|---|
| 1 | 563 | 1323 | 1622 | 1367 | 0.00 |
| 4 | 584 | 1347 | 1644 | 1387 | 0.01 |
| 6 | 572 | 1349 | 1652 | 1373 | 0.00 |
| 8 | 559 | 1334 | 1630 | 1378 | 0.01 |
| 12 | 571 | 1302 | 1591 | 1339 | 0.01 |
| 16 | 556 | 1291 | 1575 | 1321 | 0.00 |
| 24 | 559 | 1285 | 1574 | 1316 | 0.00 |
<!--/CONV-->

Time step: 0.5, 0.25 and 0.125 us agree within 0.1 % at 8 pieces, 0.25 and 0.125 us at 16. Limb pieces 12 and 24 agree within
0.2 %. The wave damping limits the step: 32 pieces are unstable at 0.125 us and 48 at 0.06 us (48 was not pursued).

## 3. Bolt mass, cord stiffness, limb stiffness (16 pieces against the lumped model)

<!--LOADS-->
| Limb E | EA, kN | Bolt, gr | Tp | Ts | Axle | Limb tips | Ts today's model | Ts ratio | Axle ratio |
|---|---|---|---|---|---|---|---|---|---|
| 37 | 222.5 | 190 | 556 | 1291 | 1575 | 1321 | 1416 | 0.91 | 0.87 |
| 37 | 222.5 | 250 | 493 | 1050 | 1343 | 1141 | 1166 | 0.90 | 0.90 |
| 37 | 222.5 | 400 | 312 | 648 | 841 | 815 | 759 | 0.85 | 0.87 |
| 37 | 170 | 190 | 558 | 1340 | 1620 | 1357 | 1357 | 0.99 | 0.93 |
| 37 | 170 | 250 | 462 | 1015 | 1276 | 1082 | 1145 | 0.89 | 0.87 |
| 37 | 170 | 400 | 322 | 680 | 879 | 815 | 775 | 0.88 | 0.89 |
| 37 | 209 | 190 | 561 | 1280 | 1568 | 1317 | 1404 | 0.91 | 0.87 |
| 37 | 209 | 250 | 486 | 1046 | 1338 | 1131 | 1162 | 0.90 | 0.90 |
| 37 | 209 | 400 | 314 | 650 | 847 | 815 | 758 | 0.86 | 0.87 |
| 37 | 250 | 190 | 576 | 1330 | 1620 | 1356 | 1435 | 0.93 | 0.88 |
| 37 | 250 | 250 | 497 | 1037 | 1342 | 1142 | 1167 | 0.89 | 0.90 |
| 37 | 250 | 400 | 307 | 643 | 823 | 815 | 764 | 0.84 | 0.84 |
| 35 | 222.5 | 190 | 534 | 1241 | 1508 | 1262 | 1349 | 0.92 | 0.87 |
| 35 | 222.5 | 250 | 468 | 992 | 1274 | 1081 | 1106 | 0.90 | 0.90 |
| 35 | 222.5 | 400 | 292 | 610 | 787 | 771 | 722 | 0.84 | 0.85 |
| 35 | 170 | 190 | 530 | 1247 | 1518 | 1271 | 1297 | 0.96 | 0.91 |
| 35 | 170 | 250 | 442 | 968 | 1222 | 1035 | 1088 | 0.89 | 0.88 |
| 35 | 170 | 400 | 305 | 632 | 821 | 771 | 730 | 0.87 | 0.88 |
| 35 | 250 | 190 | 554 | 1266 | 1550 | 1297 | 1367 | 0.93 | 0.88 |
| 35 | 250 | 250 | 473 | 970 | 1262 | 1073 | 1104 | 0.88 | 0.89 |
| 35 | 250 | 400 | 289 | 612 | 779 | 771 | 719 | 0.85 | 0.85 |
<!--/LOADS-->

## 4. What moves the 190 gr value (16 pieces, one input at a time)

<!--SENS-->
| Change | Tp | Ts | Axle | Limb tips |
|---|---|---|---|---|
| none | 556 | 1291 | 1575 | 1321 |
| wave damping 0.02 | 558 | 1295 | 1581 | 1319 |
| wave damping 0.15 | 557 | 1286 | 1572 | 1321 |
| string damping zeta 0 | 828 | 1478 | 1754 | 1483 |
| string damping zeta 0.025 | 617 | 1330 | 1654 | 1433 |
| string damping zeta 0.1 | 558 | 1274 | 1581 | 1334 |
| same EA on string and cable | 575 | 1297 | 1577 | 1311 |
| bearing friction 0 | 557 | 1291 | 1575 | 1321 |
| bearing friction 0.15 | 536 | 1293 | 1573 | 1321 |
| limb loss factor 0.005 | 560 | 1295 | 1581 | 1317 |
| limb loss factor 0.05 | 554 | 1289 | 1572 | 1327 |
| tip assembly mass x 0.97 | 552 | 1271 | 1551 | 1301 |
<!--/SENS-->

String damping is the input that matters and it is assumed (zeta 0.05, as BAL-02). With none at all the cable load would
pass today's 1416 N; the lumped model barely sees it (1436 N at zeta 0).

## 5. Parts

<!--PARTS-->
| Part | Spot | Load | u today | u, free tip | u, top of range | Target u | Load at target, N | Passes | Label | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| Cam, today's CAD | worst spot | Ts | 1.02 | **0.93** | 0.97 | 0.77 | 1065 | **no** | simulated | docs/cam_stronger/fe_balanced.json |
| Cam, stronger shape s13 | worst spot | Ts | 0.76 | **0.69** | 0.72 | 0.77 | 1431 | yes | simulated | docs/cam_stronger/fe_balanced.json |
| Cable knob | lip, worst clamp | Ts | 0.79 | **0.77** | 0.77 | 0.85 | 1621 | yes | simulated, clamp assumed | docs/as_size_fe/report.json |
| Cable knob | groove | Ts | 0.20 | **0.18** | 0.18 | 0.85 | 6148 | yes | simulated | docs/handoffs/FE-KNOB.md |
| Knob screw M6x20 12.9 | one shot, on yield | Ts | 0.74 | **0.70** | 0.72 | 0.85 | 1757 | yes | assumed (hand, upper bound) | docs/dryfire/rejudge/rejudge.py |
| Knob screw M6x20 12.9 | fatigue, bending | Ts | 0.91 | **0.83** | 0.86 | 0.85 | 1327 | at the value, not at the top | assumed (hand, upper bound) | docs/reviews/LOADPATH_2026-12-22.md item 4 |
| Tensioner | knob slot edge | Ts | 0.53 | **0.48** | 0.50 | 0.85 | 2289 | yes | simulated | docs/dryfire/rejudge/rejudge.py |
| Tensioner | rear corner R3 | Ts | 0.48 | **0.44** | 0.45 | 0.85 | 2509 | yes | simulated | docs/tens_resolve/corner/final.json |
| Limb clamp | axle bore end | pin | 0.51 | **0.45** | 0.47 | 0.85 | 3011 | yes | simulated | docs/dryfire/rejudge/rejudge.py |
| Limb clamp | wall beside the limb slot | pin | 0.42 | **0.37** | 0.39 | 0.85 | 3632 | yes | simulated | docs/dryfire/rejudge/rejudge.py |
| Axle pin 6x25 | bending, on yield | pin | 0.21 | **0.19** | 0.20 | 0.85 | 7209 | yes | assumed (hand) | docs/as_size/hand_checks.json |
| Bearing HK0608 (Koyo) | static rating 1950 N | pin | 0.93 | **0.81** | 0.85 | 0.85 | 1657 | yes | simulated load, maker's rating | docs/reviews/CAM_BEARING_2026-12-14.md |
| Bearing HK0608 (SKF) | static rating 1730 N | pin | 1.05 | **0.91** | 0.96 | 0.85 | 1470 | **no** | simulated load, maker's rating | docs/reviews/CAM_BEARING_2026-12-14.md |
| Tensioner M4x12 12.9 | shear, cable pull only | Ts | 0.19 | **0.17** | 0.18 | 0.85 | 6288 | yes | assumed (hand) | docs/dryfire/rejudge/rejudge.py |
| Tensioner M4x12 12.9 | with twist, 4 M4x18 per half | Ts | 0.46 | **0.44** | 0.45 | 0.85 | 4306 | yes | assumed (hand, upper bound) | docs/reviews/LOADPATH_CHECK_2026-12-22.md item 1 |
| Tensioner M4x12 12.9 | with twist, inner 2 M4x18 only | Ts | 0.58 | **0.56** | 0.57 | 0.85 | 3407 | yes | assumed (hand, upper bound) | docs/reviews/LOADPATH_CHECK_2026-12-22.md item 1 |
<!--/PARTS-->

## What this does not settle
- Bolt speed reads 48.4 m/s against the lumped 46.4. It is a side result, not checked against anything; do not use it.
- The bow is planar: no limb twist, no cam lean, no dry fire, no contact between string and cam beyond the last tangent.
- The lumped model's stretch table takes the string's arc on the nock with the wrong sign once the nock is past the string's
  straight line (0.19 mm at 5 mm). With the sign right today's 1416 N would read 1374 N. Not changed here; dry-fire loads
  come from the same table and were not re-run.
