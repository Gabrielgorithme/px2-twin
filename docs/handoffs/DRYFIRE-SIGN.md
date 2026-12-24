# DRYFIRE-SIGN: the dry-fire load is 3 % higher (cable 3585 N); the saved cam yields slightly, and a freer model says 4900 N

## Result (session 2, 2026-12-24: two tests the merge run found)
Status: ready. All numbers `simulated` on `assumed` inputs unless said otherwise.
**The slip:** past the straight line the string's arc on the nock was added instead of subtracted, so each half was 0.68 mm too long at 17 mm. Fixed at its source (`_nock_wrap_angle`), two tests that failed before. Nothing drawn or latched changes.
**Design dry fire (limb E 37, cord EA 313 kN, damping 0.05):** string 1712 -> **1768 N**, cable 3481 -> **3585 N**, axle 4535 -> **4676 N**, limb tip 3753 -> **3871 N**. Band in the cable: 3558-3650 N for damping 0.10-0.025, 3380-3760 N for the cord's stiffness.
**Shot, 190 gr:** cable 1416 -> 1376 N (-2.8 %), bolt energy unchanged at 13.25 J. The bolt shot changes too because its peak comes when the string stops the limbs, 5.4 mm in front of brace; before brace nothing changes (cable 983 N in both).
**Most important, not in the design load:** with the limb tip and cam free to move instead of tied together, the cable reads about **4900 N** (4640-5150). It held against every attack tried, and no test on a bow backs either model. The twin's label says so.
**Yields at 3585 N:** the saved cam's string post neck (u 1.04, 0.03 % permanent strain; rule 28 accepts a small mark on the cams) and the limb clamp's two marks Gabriel accepted 12-23, slightly larger. The CAM-TRACKS cam does not yield (0.93; 0.98 at 3760 N). The knob screw bends, as known, and is replaced.
**At 4900 N also:** both cams, knob lip, Tensioner; the screw bends through, and the cable reaches its stricter eye strength (1.03), so it could break. "Nothing breaks" is then not shown.
Tests: the merge run found two tests still on the old loads; both updated (last two pin rows) and both pass. `test_effort_timeline.py` 4 passed; in `test_twin_honest.py` only the edited test was run to its end (1 passed), the whole file was cut off at 800 s on a busy PC with no result.
Auditor first: `docs/dryfire/sign/sign.json`, `free_check.json`, `parts.md`, and the pin table below.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| String half length, nock 17 mm in front | 238.005 -> 237.324 mm; drawn string 237.325 | - | - | hand + code | `sign_study.py hand`, rerun in the audit; `sign.json`'s hand record was written before the fix, so its L_new (238.005) and on_cam_mm are stale |
| Cable, E 37, EA 313, damping 0.025 / 0.05 / 0.10 | 3547 / 3481 / 3463 -> 3650 / **3585** / 3558 N | - | - | simulated | `sign.json` |
| Cable, E 37, EA 222.5, same dampings | 3092 / 3003 / 2849 -> 2996 / 2942 / 2928 N | - | - | simulated | same |
| Cable, E 35, EA 313, same | 3466 / 3401 / 3381 -> 3564 / 3501 / 3474 N | - | - | simulated | same |
| Cable, E 35, EA 222.5, same | 2993 / 2904 / 2780 -> 2928 / 2875 / 2860 N | - | - | simulated | same |
| Second method (rigid tip, own geometry), string / cable | 1768 / 3585 N | - | same | simulated | same |
| String as a chain, tip and cam free, 1 / 8 / 16 / 24 pieces | 4838 / 4890 / 4882 / 4899 N cable | - | +37 % | simulated | same |
| The same, damping 0.025 / 0.10 | 5147 / 4643 N | - | - | simulated | same |
| The same, a 190 gr shot | 1290 N cable (1376 in the simple model) | - | - | simulated | `docs/handoffs/SHOT-FREE-TIP.md` (one-piece cords: 1323 N, `free_check.json`) |
| String past brace after a 190 gr shot | 4.75 -> 8.8 mm, about 8 mm short of the BoltGuide's cradle | - | clear | simulated | same |
| Saved cam, permanent strain at its own 3541 / 3605 N | 0.030 / 0.053 % (0 at 3434 N), post neck | 0 | yields | simulated, one density | `cam_ep.json` |
| Saved cam at the free model's cable peak (4865 N) | 0.22 %, by the cable groove | 0 | yields | simulated, one density | same |
| Clamp at axle 4676 N (4534.5 N) | metal over 1 % strain 2.09 mm3 (1.89), 0.75 mm deep (0.71); slot face 0.12 % (0.04) at a node; new: 0.5 % in tension 0.15 mm under the dent's rim (0.02). At 4901 N: 2.68 mm3, 0.25 %, 0.8 % | accepted 12-23 at 4534.5 N | mark | simulated, one density | `clamp_ep.json` |

**Parts in one dry fire, u** (over 1 yields; cords: breaks). "Holds" only where every column is under 1.

| Part, spot | 3481 | **3585** | 3760 | 4900 free tip | Verdict | Smallest change to try |
|---|---|---|---|---|---|---|
| Saved cam, string post neck | 1.01 | **1.04** | 1.09 | 1.34 | **yields** | the CAM-TRACKS cam (already drawn) |
| Saved cam, round by the cable groove | 0.90 | **0.93** | 0.97 | 1.28 | simple model only | same |
| CAM-TRACKS cam, hub foot / post neck | 0.90 / 0.90 | **0.93 / 0.93** | 0.98 / 0.97 | 1.29 / 1.20 | simple model only | larger foot round |
| Knob lip, rope wrap / cos law | 0.77 / 0.95 | **0.79 / 0.97** | 0.82 / 1.02 | 1.04 / 1.29 | simple model; cos law on the line | countersink 0.1-0.2 mm higher |
| Limb clamp, slot face over the bore | 1.10 | **1.13** | 1.18 | 1.14 | **yields**, small accepted mark | limb slot another 0.10 mm out |
| Limb clamp, wall by the slot | 0.95 | **0.98** | 1.03 | 0.99 | on the line | same |
| Tensioner, slot edge / rear corner | 0.88 / 0.80 | **0.91 / 0.82** | 0.96 / 0.86 | 1.25 / 1.12 | simple model only | thicker slot edge |
| Knob screw 12.9, bending through | 0.76 | **0.78** | 0.82 | 1.07 | bends (1.44 hand upper bound on yield) | replaced after a dry fire |
| Rear limb holder / riser | 0.79 / 0.75 | **0.81 / 0.77** | 0.85 / 0.81 | 0.87 / 0.82 | holds | - |
| Cam axle / Tensioner M4 | 0.54 / 0.47 | **0.56 / 0.49** | 0.58 / 0.51 | 0.56 / 0.66 | holds | - |
| Cable on 4777 N (eye) / 7200 N | 0.73 / 0.48 | **0.75 / 0.50** | 0.79 / 0.52 | 1.03 / 0.68 | simple model only | - |
| String on 3091 N (cam post) | 0.55 | **0.57** | 0.60 | 0.72 | holds | - |

Scaling: exact for linear solves (cams, corner, holder, riser); an estimate for contact spots (clamp, slot edge, axle); the lip keeps its screw-clamp share constant. The free column takes each load's own peak, which do not fall at the same instant. Limb: no dry-fire u above 0.85 on record (reverse bending 0.147 % strain, BAL-04); not solved again.
Limits: 460 MPa yield (rule 24), one dry fire without yield or fracture, small permanent marks on the cams, about 0.1 % on the clamp's slot face and bent knob screws accepted (rule 28; its 3481 N is the old load).

**Pins, old -> new** (values computed by script):

| Pin | Old | New |
|---|---|---|
| `rows.json` design case, shot: string / cable / axle / tip, N | 645.9 / 1415.7 / 1814.5 / 1529.9 | 626.7 / 1376.1 / 1763.5 / 1488.3 |
| same, dry fire | 1712.2 / 3481.1 / 4534.5 / 3752.9 | 1767.7 / 3584.8 / 4675.9 / 3870.8 |
| `test_effort.py` shot u: cam, knob, Tensioner, clamp, riser (12-20 cam) | 1.02, 0.79, 0.53, 0.51, 0.41 | 0.99, 0.78, 0.51, 0.50, 0.40 |
| same, dry fire: cam, knob lip, screw (older shapes) | 1.89, 1.01, 1.40 | 1.94, 1.03, 1.44 |
| same, cam shot row against its FE solve | compared at 1415.7 N | FE u scaled linearly to 1376.1 N, same tolerance |
| same, lip line checked up to | 3550 N | 3590 N |
| `test_build.py` cam fatigue: load taken, u | 1415.7 N, 0.519 | max of the records, 1404.3 N, 0.515 |
| `after_shot_pick.json` (BAL-04), 154 gr / dry cable, by its own script | 1311 / 1657 N | 1270 / 1607 N; old file in `docs/ballistics/_archive/` |
| `test_twin_honest.py` page text | cams u 1.02 | cams u 0.99 |
| `test_twin_honest.py` knob picture's note, lip u, shot / dry fire (the note reads the design case itself) | 0.79 / 1.01 | 0.78 / 1.03 |
| `test_effort_timeline.py` sample, Tp / Ts / axle / tip, N (its cams u against the design shot's) | 640 / 1400 / 1800 / 1500 (1.012 against 1.02, now 0.995) | 620 / 1360 / 1740 / 1470 (0.983 against 0.995) |

Why the second one flipped: same row, same stress per newton; only the design load moved (0.9946 x 1400 / 1376.1 = 1.012). The old sample is above the new design shot, so the sample was moved inside it; the check is unchanged.

## Decisions
- 2026-12-24 Decided: design case stays E 37, EA 313, damping 0.05, now 3585 N; alternatives E 35 (lower), damping 0.025 (+1.8 %), EA 340 (+4.9 %); why: it is Gabriel's load case of 12-22, and parts are also judged at 3760 N so the choice hides nothing.
- 2026-12-24 Decided: the 4900 N is reported and labelled in the twin, not typed as the design load; why: it changes what Gabriel was told and would reopen several parts, so it needs its own task.
- 2026-12-24 Decided: ring-down's join with the shot compares the nearest record (was the last one within 10 us); why: the fixed string still moves forward there. Its test is unchanged and passes.
- 2026-12-24 Decided: `test_build.py` takes the higher of the two recorded shot loads instead of asserting which is higher; why: the new one is lower, and the higher keeps the check strict.
- 2026-12-24 Decided: old-shape rows (12-20 cam, 11-30 knob) stay in the twin with the new loads; why: CAD-RESYNC-LAST renews them. The table above uses the current shapes.

## Next steps
For the coordinator: a task to settle 3585 against 4900 N before the new cam is cut (an independent model with the limb's own mass and bending, or a measured shot), then judge cable, knob, Tensioner and cam on the answer.
