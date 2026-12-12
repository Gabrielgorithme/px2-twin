# DRY-LOADS: what a dry fire really does to today's bow, what the cutter allows on the cam, where a stop could go

Frame B (loads, poses) and the cam's part frame (section B), mm, N, MPa, J, ms. Build `p2_sized` after TWIN-FIX4 (cable
post at the CAD knob (b), cable -3.30 mm, STR-MODEL cords, cam D drawn mass). Every load is `simulated` on `assumed`
inputs (string EA, masses, damping, limb E); margins are `scaled` (linear in the load) from each part's latest audited
FE; cutter geometry is read from the STEP meshes (`from CAD`) with an `assumed` cutter model. Nothing on the CAD, the
twin, a test or a limit was changed. Data and scripts: `docs/dryfire/`.

## Plain summary (for Gabriel)

- **The twin's dry-fire number is the load at the moment the string passes its rest position, not the peak.** About
  0.2-0.5 ms later the string has to stop the limbs and cams on its own, and the loads roughly double: at today's
  string (EA 222.5 kN) the cable sees **2750 N** (twin shows 1457 N) and each string half **1390 N** (twin 677 N). At
  the soft and stiff ends of the string band: 2400-3080 N cable. With stiffer limbs (E 40) or the knob at the far end
  of the slot, up to 3100 N.
- **The normal shot is fine as it is judged.** The 1404 N the cam is being designed on is already the true peak of
  the 154 gr shot (the twin's shot run does go past the rest position); the more exact past-rest geometry gives
  2.5 % less. Nothing to change for FE-1212.
- **At the true dry-fire peak, five parts would bend in one dry fire at today's string:** the cam's string post
  (margin 0.64), the cam's cable boss (0.46), the Tensioner wing (0.97 at knob (b), 0.73 at the far end), the limb
  clamp wall (0.80), and the cable knob is at 1.05. Some of these were passed earlier on the lower load (list below).
- **The cutter:** your 3 mm shank (with the smallest head that can reach the groove root, Ø6.4) fits round today's
  string post with 0.29 mm per side at the tightest place, the narrow gap between the post and the cam lobe: 0.2 mm
  per side works, 0.3 just fails. With 0.2 mm clearance per side the post can only
  grow from R4.0 to **R4.09** (R4.39 with 0.1 mm clearance). Leaving the groove out where the string does not need it
  does not help: the eye's two straight legs stay inside the post's outline for about 50 degrees past where they leave
  the post, right across the tight gap, so the groove has to run there too (it can only be left out over the last
  30 degrees next to the throat, which is not where the gap is). A 2 mm shank adds 1.0 mm (main post R5.09). **The way
  to a stronger post with your 3 mm shank is an oval post stretched away from the pull**, where the cam has 10 mm of
  room: the side near the gap stays as it is (0.29 mm per side, as today) for any length, and it gives the strength of
  DRY-PAST's R5.2 at **5.7 mm of stretch** (enough for an unstopped dry fire from about 4.3-4.6 mm); it makes the eye
  longer by the stretch on each leg and must clear the cam's swept space.
- **A stop:** in a normal shot almost nothing is left to stop (154 gr: 0.25 J in the limbs and cams after the bolt
  leaves); in a dry fire about 10 J is. The place that works is **at the limb tips** (a pad the tip clamp hits about
  1.4-1.9 mm past its rest position). A stiff pad there cuts the cable load from 2750 to 1340-2160 N but the string
  load only from 1390 to 1190-1330 N, because the string's own momentum still has to be stopped by the string post.
  Pads further down the limb barely work (the limb moves too little there). A pad that catches the string in the
  middle (a string stopper beside the bolt, at the front of the bolt guide) does nothing on its own, but **together
  with the tip pads it brings a dry fire down to 1120 N per string half and 1570 N on the cable** (from 1390 / 2750),
  and the axle from 3590 to 2060 N. With that, the string post reaches margin 1.0 (scaled) as an oval stretched
  about **3.2 mm** (a round post that the 3 mm shank can still go round, R4.09, reaches only 0.86), and the Tensioner
  1.7. Both pads touch in normal shots after the bolt has left: no bolt speed lost (checked), and they lower the shot
  loads a little too. This pair, plus the stretched post, is what DRY-FIX should solve.
- **A blocker that cannot fire without a bolt** fits best on the sear (not the frozen nut): a spring-loaded finger
  the bolt presses down when it is seated, linked to a pawl that keeps the sear from turning. Concept page in C.4.

## A. The loads

### A.1 Which number is which

| number | build, string | instant | code path | where the twin shows it |
|---|---|---|---|---|
| TWIN-FIX4 "dry-fire cable peak Ts 1457 N" (axle 1852) | `p2_sized`, EA 222.5, (b), E 35 | **at the nock's brace crossing** | `shot_dynamics.model.simulate(..., dry_fire_past_brace=False)`: a dry fire stops at s = 0 (`model.py` 955-962); `sim.py` row `dry_fire` | timeline (dry-fire mode ends at the crossing, `cycle_adapters.py` 885-893), the `dry_fire` row, the effort rows' dry-fire loads, the dry-fire FE fields that follow the load (`fe_fields._dry_fire_follow`) |
| DRY-PAST Tp 1757 / Ts 3443 N | `p2_pick`, EA 300, knob (b), E 35 | **true peak**, 0.18 ms after the crossing, bow at beta -5.9 | same model, `dry_fire_past_brace=True`, on `past_brace.fields_past_brace` (solved poses) | nowhere in the twin (only FE-CAM's, FE-RISER2's and FE-LIMB's baked dry-fire fields use it) |
| DRY-PAST 889 / 1825 N | same | at the crossing | same as above | - |
| This task, table A.2 | `p2_sized` (today), EA 158.9-300, (b) and C, E 35 / 40 | both | `docs/dryfire/dry_loads_study.py` (twin fields for the crossing, solved past-brace fields for the peak) | - |
| Shot Ts 1404 N (154 gr) | `p2_sized`, EA 222.5, (b), E 35 | **true peak**, 0.11 ms after the crossing | the shot run continues past brace on the twin's (linear past-brace) table | timeline, `rows[0].Ts_peak_N` |

The twin's dry-fire crossing values are reproduced exactly (1457.10 N, 1404.00 N), so the method transfers.

### A.2 Dry fire on today's p2_sized: crossing against true peak

`docs/dryfire/dry_loads.json`, `tables.json` (simulated). Peak = maximum while the bow is at or past brace in the first
stop (`stop_peaks`). Crossing = the twin's own run. "tip-on-limb" = the tip assembly's load on the limb at the clamp.

| case | EA kN | crossing Tp / Ts | **true peak Tp / Ts** | Ts ratio | axle crossing -> peak | tip-on-limb | peak after crossing ms | bow past brace (beta min) |
|---|---|---|---|---|---|---|---|---|
| b E35 | 158.9 | 545 / 1177 | **1206 / 2397** | 2.04 | 1492 -> 3149 | 1284 -> 2675 | 0.58 | -8.79 |
| b E35 | **222.5** | 677 / 1457 | **1390 / 2749** | 1.89 | 1852 -> 3589 | 1591 -> 3036 | 0.21 | -7.42 |
| b E35 | 270.2 | 765 / 1643 | **1548 / 3078** | 1.87 | 2091 -> 4012 | 1795 -> 3381 | 0.19 | -6.72 |
| b E35 | 300 | 816 / 1752 | **1640 / 3269** | 1.87 | 2231 -> 4258 | 1913 -> 3589 | 0.18 | -6.37 |
| b E40 | 158.9 | 570 / 1233 | **1312 / 2590** | 2.10 | 1563 -> 3411 | 1345 -> 2896 | 0.57 | -9.39 |
| b E40 | **222.5** | 710 / 1531 | **1479 / 2971** | 1.94 | 1945 -> 3888 | 1671 -> 3307 | 0.51 | -7.94 |
| b E40 | 270.2 | 804 / 1729 | **1643 / 3255** | 1.88 | 2199 -> 4247 | 1888 -> 3576 | 0.19 | -7.20 |
| b E40 | 300 | 858 / 1845 | **1741 / 3460** | 1.87 | 2348 -> 4509 | 2015 -> 3799 | 0.17 | -6.82 |
| C E35 | 158.9 | 529 / 1181 | **1200 / 2490** | 2.11 | 1482 -> 3227 | 1292 -> 2786 | 0.60 | -9.22 |
| C E35 | **222.5** | 657 / 1461 | **1359 / 2858** | 1.96 | 1837 -> 3686 | 1600 -> 3185 | 0.53 | -7.78 |
| C E35 | 270.2 | 741 / 1647 | **1497 / 3114** | 1.89 | 2073 -> 4002 | 1804 -> 3430 | 0.20 | -7.04 |
| C E35 | 300 | 791 / 1756 | **1587 / 3310** | 1.88 | 2211 -> 4250 | 1923 -> 3645 | 0.19 | -6.67 |
| C E40 | 158.9 | 554 / 1238 | **1302 / 2683** | 2.17 | 1552 -> 3485 | 1353 -> 3006 | 0.59 | -9.85 |
| C E40 | **222.5** | 690 / 1536 | **1481 / 3099** | 2.02 | 1930 -> 4003 | 1681 -> 3458 | 0.52 | -8.33 |
| C E40 | 270.2 | 780 / 1734 | **1587 / 3343** | 1.93 | 2181 -> 4307 | 1898 -> 3723 | 0.49 | -7.54 |
| C E40 | 300 | 832 / 1850 | **1683 / 3500** | 1.89 | 2327 -> 4498 | 2025 -> 3865 | 0.18 | -7.15 |

- **The coordinator's hand interpolation for 222.5 kN (Ts 2900-3050, Tp 1500-1570 N) is replaced** by Ts 2749 /
  Tp 1390 N at (b) E35 (it was 5-10 % high); at (b) E40 and C E40 the true peak is 2971 / 3099 N.
- Check against DRY-PAST at EA 300 (b) E35: `p2_pick` 1757 / 3443 N, `p2_sized` 1640 / 3269 N (-7 % / -5 %: lighter
  sized cords, cable -3.3 mm, the nut-seat energy). Check against FE-CAM: scaling the twin's post-root u at the crossing
  (TWIN-8: 519.8 MPa at Tp 862 N) to the p2_sized EA 300 true peak gives 989 MPa, FE-CAM's own full-cam number.
- Past brace the solved poses go to dL 48 mm (beta to about -50 mm), the stretch table to s -80 mm; DRY-PAST's 24 mm
  were too short for the soft string (EA 158.9 left the table and the run diverged in the first attempt). After the
  first stop the rebound throws the nock far forward with the string slack (s below -100 mm in some runs): the
  rebound is not modelled; every peak above is in the first stop (t 6.7-7.1 ms, checked per run).
- E 35 to 40 moves the peak +7-8 %, knob (b) to C +4 % on Ts and -2 % on Tp, the string band 158.9 to 270.2 kN
  -13 / +12 %: all three matter (rule 2). DRY-PAST's seam width, time step and mu-hold were negligible (checked
  there, same code).

### A.3 The normal shot: is 1404 N the true peak? Yes

The twin's shot run does not stop at the crossing: it runs 3 ms past the bolt's exit on the twin's linear past-brace
table, and its maximum is in the stop, 0.11 ms after the crossing. On the solved past-brace poses the same shot peaks
2.0-3.4 % lower. So the twin's shot peaks are the true peaks and slightly conservative. The coordinator was told at
about 22:20 (well under the 5 % trigger; message sent because asked).

| case | EA | bolt gr | Ts at crossing | max before crossing | **Ts twin peak** (after crossing) | Ts, solved past-brace | Tp twin / solved | bow past brace |
|---|---|---|---|---|---|---|---|---|
| b E35 | 222.5 | 154 | 1332 | 905 | **1404** (+0.11 ms) | 1369 (-2.5 %) | 652 / 664 | -3.74 |
| b E35 | 222.5 | 250 | 961 | 806 | **983** (+0.08) | 957 (-2.7 %) | 456 / 457 | -2.62 |
| b E35 | 222.5 | 400 | 614 | 602 | **630** (+0.09) | 614 (-2.6 %) | 290 / 287 | -1.63 |
| b E40 | 222.5 | 154 | 1485 | 997 | **1570** | 1530 (-2.5 %) | 728 / 746 | -4.18 |
| C E35 | 222.5 | 154 | 1408 | 956 | **1489** | 1458 (-2.1 %) | 669 / 681 | -4.07 |
| C E40 | 222.5 | 154 | 1563 | 1048 | **1659** | 1625 (-2.1 %) | 744 / 762 | -4.54 |
| C E40 | 158.9 | 154 | 1434 | 945 | **1535** | 1507 (-1.8 %) | 686 / 715 | **-5.92** |

Every case and EA is in `tables.json` `shots`. The Tp of the solved run is 1-4 % *above* the twin's (the solved
past-brace ratio Ts/Tp is lower), so for the string post the twin's shot Tp is 2-4 % low: inside the noise of the
assumed inputs, noted, no action.

### A.4 Verdicts that used the crossing load where the true peak applies

Margin = Sy / (MPa per N x load), linear (`scaled`); coefficients as in `docs/dryfire/tables.py` header. At today's
EA 222.5 kN; the band ends and E40 / C rows are in `tables.json` `margins`.

| verdict (file) | part | old load -> margin | true peak (b E35 / worst of b, C at E40) | margin, scaled |
|---|---|---|---|---|
| TWIN-FIX4 item 3 and CAD-SYNC2 (Tensioner "covered": 1457 / 1701 N = 0.86) | Tensioner 7075 wing, (b) | 1457 N -> 1.83 | 2749 / 2971 N | **0.97 / 0.90** |
| same, knob at C | Tensioner wing, C | 1461 N -> 1.43 | 2858 / 3099 N | **0.73 / 0.68** |
| TENS-ROOT2 established "no yield up to EA 361 kN" (and CAD-SYNC2 notes 378 kN) | Tensioner | judged at TENS-OPT's crossing load | wing (b) reaches Sy at Ts 2668 N: **EA about 207 kN** at (b) E35 (log-interpolated in table A.2), below today's 222.5 | 0.97 |
| TENS-OPT established "dry fire without yield up to EA 271 / 266 kN" (repeated in TWIN-FIX4 item 3) | cam roots | crossing | already superseded by DRY-PAST; on p2_sized the post root is at 0.64, H1 root 0.46 at 222.5 | 0.64 / 0.46 |
| FE-BOW "plastic hinge collapse ~2575-3209 N" | Tensioner | compared with 1704 N (p2_pick crossing) | 2749-3099 N at 222.5 is **inside the collapse range** | collapse possible |
| AS-SIZE "dry fire no yield up to EA 320 kN" and "LimbClamp 6061 dry fire to EA 210" | cam post, LimbClamp | BAL-04 crossing (858 / 1657 / 2146 N) | p2_sized at 222.5: 1390 / 2749 / 3589 N | post 0.64, LimbClamp 7075 wall 3.0: **0.80** |
| Effort rows `cam_post_root` etc., case "dry fire EA 300" (TWIN-4 u 1.029, TWIN-8 u 1.033) | cam | twin `dry_fire` row (crossing) | EA 300 b E35 true peak Tp 1640 N | u about 1.97 (= FE-CAM 989 MPa) |
| BAL-04 established "dry fire 858/1657/2146 N" | - | labelled as the dry-fire load | crossing on p2_pick; superseded by DRY-PAST for p2_pick, by A.2 for p2_sized | - |
| CableKnob 7075 + 5 kN preload | knob lip | 1457 N -> 1.51 | 2749 / 3099 N | **1.05 / 0.96** |
| Axle pin | pin | 1852 N -> 4.58 | 3589 / 4003 N | 2.36 / 2.12 (passes) |

Not affected (already on DRY-PAST's true peak): FE-CAM dry-fire field, FE-RISER2 / FE-WTAIL riser (3789 N tip push),
FE-LIMB limb field, BOLT-G's farthest string front.

**Exact fixes for the twin (listed, not made):**
1. `px2_twin/core/cycle_adapters.py` 888-893: the label "the stop past brace has BAL-04's peak values only (shot_dynamics
   dry_fire row)" is wrong: that row is the brace-crossing load. Say "the dry_fire row is the load at the brace
   crossing; the true peak past brace (about 1.9x, DRY-LOADS A.2) is not simulated in the twin".
2. The dry-fire mode's live loads (timeline, `fe_fields._dry_fire_follow`, effort rows) stop at the crossing, so the
   page never shows the dry-fire peak. Fix: run the dry fire on `past_brace.fields_past_brace` with
   `dry_fire_past_brace=True` (what `dry_loads_study.py` does, about 1 min per build for the poses) and export the
   samples to the first stop; or, smaller, add the true-peak row (Tp, Ts, axle, clamp, beta min) next to the crossing
   row and label both.
3. The effort rows' "dry fire EA 300 / 1200" cases (`docs/as_size/hand_checks.json` loads) are BAL-04's crossing
   loads on the frozen build: relabel as crossing, or replace by the p2_sized true peaks of A.2.

## B. The cutter's envelope round the two posts

`docs/dryfire/cutter_envelope.py` on `LeftCam_2026-12-12_b.step` and FE-1212's trial 4
(`docs/fe/inputs/LeftCam_2026-12-12_trial4.step` on run2/FE-1212), meshed with gmsh (0.3 mm, curvature-refined) and
sliced every 0.1-0.3 mm. **Trial 4 gives exactly the same envelope as the 12-12_b cam**: its raised floor (z 0.5) and
filled R4.5 corner are below the groove's lower edge (z 0.6) and away from both posts' cutter paths.

### B.1 Groove, cutter head, arc

| | main string post | H1 cable post (boss) |
|---|---|---|
| centre (part frame, fitted) | (12.581, 8.559), flange R 3.999 | (-8.115, 21.332), flange R 8.000 |
| groove (from the slices) | full round R1.5: root R2.50 at z 2.1, edges z 0.6 / 3.6, flange R4.0 above and below | full round R1.5: root R6.50 at z -2.1, edges z -3.6 / -0.6, flange R8.0 |
| stands free of the rest of the cam | from just above the floor (z 0.15) to its top z 4.2; root fillet below | from z -0.05 down to z -4.2 |
| cutter comes from | +z (open top; the shank passes the upper flange z 3.6-4.2) | -z (the shank passes the lower flange z -3.6 to -4.2) |
| head needed (full-radius T-slot, 3.0 thick, R1.5 edges) | Rh >= 3.0 + c (shank 1.5 + clearance c + groove depth 1.5): **Ø6.4 at c 0.2; works from Ø6.2 to about Ø6.5** (above that the head edge meets the lobe) | same rule: Ø6.4 at c 0.2; the head-side limit is the R11 disc, works from Ø6.2 to about Ø6.6 |
| cord pull direction (part frame), throat | 266.1 deg, eye throat 12.0 mm away (cam_geom POST_THROAT) | 262.0 deg, toward the R11 disc (cable fixed point 20.0 mm away) |
| arc the eye bears on | from 337.5 via 90 to 194.7 deg (legs' tangent points, cord seated at R2.50 + 1.336) | 329.6 via 90 to 194.4 deg |
| arc the groove must cover | all but **251-281 deg**: each straight leg's cord band stays inside the flange circle to 246.1 / 286.1 deg (audit 12-12), plus 5 deg run-out: 330 deg | all but **235-289 deg** (cord inside the flange to 230.1 / 294.0 deg): 306 deg |
| in / out | plunge outside the cam where 3.4 mm of head clearance exists all round: main 0-80, 100-108, 132-140, 260-356 deg; H1 4-256, 336-356 deg; feed radially to the path circle, run the arc, back out the same way | |

### B.2 Free gap round each post at the shank's heights

Clearance at c 0.2 = distance from the cutter's axis (on the path circle R + 1.5 + 0.2) to other material, minus the
shank radius (shank layer) or the head's radius at that height (groove layer); needs >= 0.2. Every 2 deg in the JSON.

| deg | 0 | 40 | 80 | 120 | 160 | 180 | 200 | **216** | 240 | 260 | 280 | 300 | 320 | 340 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main, min(shank, head) | 11.0 | 11.7 | 10.4 | 7.4 | 3.5 | 1.75 | 0.59 | **0.29** | 1.15 | 2.72 | 4.64 | 6.6 | 8.4 | 9.9 |

| deg | 0 | 40 | 80 | 120 | 160 | 200 | 240 | 260 | 280 | **292** | 300 | 320 | 340 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1, min(shank, head) | 6.8 | 13.3 | 18.0 | 19.7 | 17.4 | 12.2 | 5.6 | 2.6 | 0.72 | **0.41** | 0.60 | 1.27 | 3.57 |

- **Main post: tightest at 216 deg**, the gap to the primary lobe: flange-to-lobe 3.72 mm in the shank layer; shank
  clearance 0.52, head clearance 0.29 (the head's edge near the groove edges against the lobe's own groove, which is
  shallower there). Today the 3 mm shank goes round with 0.2 mm per side, not with 0.3.
- **H1: tightest at 292 deg**, the gap to the R11 cable disc: 3.82 mm; shank 0.63, head 0.41.

### B.3 Largest post radius (centre fixed, groove depth 1.5, R1.5 root profile and cord kept)

| clearance per side | main, groove all round | main, groove on the cord's arc (all but 251-281 deg) | H1, all round | H1, cord's arc (all but 235-289 deg) |
|---|---|---|---|---|
| 0.1 | R4.39 | R4.39 | R8.51 | R8.51 |
| **0.2 (assumed)** | **R4.09** | **R4.09** | **R8.21** | **R8.21** |
| 0.3 | R3.79 (today's R4.0 does not fit) | R3.79 | R7.91 (today's R8.0 does not fit) | R7.91 |

All limited by the head at the tight spot itself (main 216 deg, H1 292 deg), which lies inside the arc the groove must
cover: past each tangent point the straight leg to the throat stays inside the flange radius for another 51 deg (main)
/ 36 deg (H1), so the cord crosses the uncut post at main 195-246 / 286-338 deg and H1 194-230 / 294-330 deg. Leaving
the groove out between the legs (main 251-281, H1 235-289 deg) therefore gains nothing; the first version of this table
(R4.33 / R9.15, "groove on the eye's bearing arc only") stopped the groove at the tangent points and was wrong (audit
12-12). Against DRY-PAST's wish R5.2 for the main post: not reachable with a round post and a 3 mm shank. In strength
terms (post-root bending ~ 1/R^3, scaled): R4.09 gives x1.07, so the root margin at today's dry-fire peak goes 0.64 ->
0.69 (b E35); surviving the unstopped dry fire needs R4.64 (b E35) to R4.74 (worst E40), i.e. x1.56-1.66. The H1 boss at
R8.21 gives x1.08 on the boss-root section, against x2.2-2.4 needed, and FE-CAM found the H1 limit is also in the lobe
and the z 0 step: the H1 side needs a stop, not only a bigger boss.

At R4.09 the main post's leg clearance (cord centreline to the lobe, minus 1.336) is 2.8 mm, and the bare post flange
to the lobe 3.62 mm. The H1 cable is designed to run straight onto the R11 disc, so a straight-leg clearance there
means nothing (reported as negative in the JSON).

### B.4 What would allow more

| change | gain | cost |
|---|---|---|
| **oval / stadium post stretched away from the pull** (main toward 86 deg, H1 toward 82 deg), near side unchanged, `docs/dryfire/stadium_post.py` (main option) | cutter clearance unchanged for any stretch to 12 mm: main 0.29 mm, H1 0.40 mm at c 0.2 (today's tight spots, on the unchanged side; fits at 0.2 per side, main not at 0.3); the far side is free. Main root section modulus (scaled, solid stadium): x1.25 at 3.2 mm (margin 1.0 with the stop pair), x1.56-1.66 at 4.3-4.6 mm (enough for today's unstopped 222.5 kN peak, b E35 to E40), x2.11 at 5.7 mm (= R5.2); H1 x1.23 at 6.2 mm, x2.11 at 11.3 mm | eye longer by the stretch on each leg (string maker); mass about +0.5 g (+3 %), I +2 %; must clear the cam's swept envelope (limbs, tip clamps, cable) at every pose, not checked here; the R0.2 root at the far end is now the tension side (FE) |
| move the neighbouring wall (lobe rim at 190-240 deg for the main post, R11 disc at 270-320 deg for H1) | about 1:1 in R per mm moved | the main post's neighbour is the primary track entry (R10 dead-end corner), the H1's is the cable disc: both change the string paths; re-solve draw_force |
| groove only on the cord's arc (leave it out between the legs) | none: the arc it may skip (main 251-281, H1 235-289 deg) is not where the tight spot is (216 / 292 deg) | - |
| cutting in another order (groove before the neighbouring wall is finished) | none for the shank (it still has to pass the finished wall's flange layer) unless the wall is cut after the groove, which means the wall's own groove is cut later with the post standing: same gap | not useful |
| **2 mm shank** | every clearance term holds the shank radius once, so the largest R grows by 1.0 mm: main R5.09 (x2.07, about DRY-PAST's R5.2; enough for the unstopped dry fire), H1 R9.21 (x1.52) (geometric, same model) | bending of a carbide Ø2 neck, 6 mm reach, at a 21 N cutting force (Kc 700 MPa x 3 mm x 0.01 mm chip, assumed): 3.2 um (Ø3: 0.6 um); at 10 mm reach 15 um; bending stress 160 MPa: fine, but chatter-prone on a hobby spindle; a standard catalogue item only for small heads (check the Ø6.4 x 3.0 full-radius head on a Ø2 neck exists) |

### B.5 A wider post and the string

The eye loop (throat -> round the post -> throat, D = 12 mm): R4.0 37.92 mm; R4.09 38.27 (+0.35); R4.39 39.43
(+1.51); R5.2 42.63 (+4.71); stadium: +2 x stretch (3.2 mm: +6.4). If the eye is made to the new size the throat stays where it is,
and the string beyond it, the draw curve and the brace are unchanged. If the old string is fitted, the throat moves
toward the track by about half the loop change: -0.18 mm (R4.09) to -2.36 mm (R5.2), -3.2 mm (stadium 3.2) per primary half, which pushes
the limb strain up (0.77 % hard limit at full draw: TWIN-FIX4 measured 0.0226 %/mm on the cable; the primary is of the
same order). To re-solve after any post change: draw_force (brace, full-draw and rear-stop strain, hand force),
shot_dynamics (the post-to-R10 tangent changes slightly), the cam mass properties, FE-CAM on the new post, and the
string maker's eye length.

## C. Room for a stop, and not firing at all

### C.1 Energy left at the crossing and how far the bow travels past brace

`docs/dryfire/energy_at_crossing.json` (shot_dynamics' own partition; EA 222.5):

| | bow KE (limbs, cams) | string + nock KE | string stretch | bow past brace (beta min, solved) | tip travel past brace | nock forward of brace |
|---|---|---|---|---|---|---|
| dry fire (b) E35 | **9.90 J** | 2.84 J | 1.74 J | -7.42 mm | 3.44 mm | about 14 mm |
| dry fire C E40 | 11.93 J | 3.03 J | 1.85 J | -8.33 | 3.87 | |
| 154 gr (b) E35 | 0.25 J | 0.49 J | 2.09 J | -3.74 | 1.74 | 5.2 |
| 154 gr C E40 | 0.48 J | 0.54 J | 2.77 J | -4.54 (EA 158.9: **-5.92**) | 2.11 (2.75) | 5.0 |
| 250 gr (b) E35 | 0.02 J | 0.33 J | 1.16 J | -2.62 | 1.22 | 5.5 |
| 400 gr (b) E35 | 0.00 J | 0.22 J | 0.48 J | -1.63 | 0.76 | 6.2 |

The bolt is gone at the crossing in every normal shot, so a stop that touches afterwards costs no bolt speed
(checked: 49.209 m/s with and without the pad).

### C.2 Where a stop could act

From the 12-12 mesh set (`data/meshes/px2_2026-12-12/parts.json`) and DRY-PAST's 12-04 check: nothing static lies
within 40 mm of the limb-tip path or within 6 mm of the free limb span; the cam's layer holds nothing of the tip
assembly. Past brace the tip moves along 105 deg in frame B (mostly outward), 0.46 mm per mm of beta; the limb at 70 %
of its length 0.19 mm/mm.

| place | travel in a dry fire / 154 gr | what it would bolt to | what it loads instead | verdict |
|---|---|---|---|---|
| **1. limb tip (ExtLimbClamp nose or the axle boss)** against a pad | 3.44 / 1.74-2.75 mm | a new arm from the riser (no part within 40 mm today), or a tether from the riser that goes taut (Dyneema, slack by the gap) | the riser and the clamp instead of the cable path | **best**: cuts Ts by up to half |
| 2. limb at 70 % of its length | 1.39 / 0.70 mm | the riser / limb retainer side (closer) | limb in bending, riser | weak: r = 0.19, 6x less effect for the same pad |
| 3. cam (peg against the tip clamp) | 6.4 deg turn | the cam itself | the cam (the weak part) | rejected: loads the cam; the cam's Newton-Euler in the model would not hold |
| **4. string stopper** (pads beside the bolt where the string centre passes, front of BoltGuide / top of SliderBody_MidPlateV2, z 23-26.5, abs y 3-8) | about 14 / 5-7 mm | BoltGuide front or the mid plates | the plates instead of the string post | **second best**: useless alone (raises Tp 0-3 %), takes 12-16 % more off Tp and Ts with the tip pads |

### C.3 Pad forces and what they buy (spring-damper at the stop)

`docs/dryfire/stop_study.py` / `stop_study2.py` (`stop_study.json`, `stop_study2.json`), (b) E35, EA 222.5 unless
stated. The tip pad enters as a force on the bow's coordinate (spring only, both limbs); the string stopper through the
model's `drag` hook (full hysteresis). Pad stiffness range from the material: PU 90 Shore A, E about 21 MPa static
(Gent's Shore-to-modulus relation, A.N. Gent, Rubber Chem. Technol. 31 (1958) 896; dynamic stiffness 2-3x higher at
impact rates, typical PU data sheets): a 10 x 8 x 3 mm pad is about 560 N/mm static, 1100-1700 dynamic; 4000 N/mm is a
stiff 20 x 10 x 2 mm pad. `assumed`.

**Limb-tip pad** (gap given in beta and at the tip):

| pad k N/mm | gap beta (tip) mm | dry Tp / Ts | dry pad force per side | dry beta min | 154 gr Ts | 154 gr pad force |
|---|---|---|---|---|---|---|
| none | - | 1390 / 2749 | 0 | -7.42 | 1369 | 0 |
| 1000 | 3 (1.39) | 1324 / 2261 | 1632 | -6.52 | 1246 | 307 |
| 1000 | 4 (1.86) | 1357 / 2420 | 1314 | -6.83 | 1369 | 0 |
| 2000 | 3 (1.39) | 1272 / 1872 | 2826 | -6.04 | 1150 | 566 |
| **2000** | **4 (1.86)** | **1330 / 2156** | **2318** | -6.50 | 1369 | 0 |
| 2000 | 5 (2.32) | 1369 / 2425 | 1754 | -6.89 | 1369 | 0 |
| 4000 | 3 (1.39) | 1192 / 1342 | 4664 | -5.51 | 1150 | 995 |
| 4000 | 4 (1.86) | 1287 / 1812 | 3905 | -6.10 | 1369 | 0 |
| 2000, EA 158.9 | 4 (1.86) | 1064 / 1492 (from 1206 / 2397) | 2873 | -7.09 | 1080 (touches, 680 N) | |
| 2000, EA 270.2 | 4 (1.86) | 1504 / 2594 (from 1548 / 3078) | 1971 | -6.12 | 1410 | 0 |

Sensitivity: the gap matters more than the stiffness: 1 mm of beta (0.46 mm at the tip) moves Ts by 250-500 N; doubling
k moves it by 250-600 N. The soft string (158.9) gains most (it travels deepest); the stiff string least. Limb at 70 %:
even 4000 N/mm at gap 3 only gives 1345 / 2417 N (full table in `tables.py` output). In normal shots a gap of
beta 4 (tip 1.86 mm) is clear at (b) E35 222.5 but is touched at the soft or stiff-limb ends (154 gr reaches beta
-4.5 to -5.9): the pad then lowers the shot's peak too (1369 -> 1080-1150 N) at no bolt speed; "touch only gently" is
680-1000 N per side there.

**The string load hardly drops**, because about 2.8 J sit in the moving string and nock, which only the string can
stop: with the stiffest tip pad Tp is still 1192 N, 1.8x the shot's 664 N.

**String stopper alone and with the tip pad** (`stop_study2.json`; string-stopper gap = nock travel forward of brace):

| string stopper k / gap | tip pad k / gap beta | dry Tp / Ts | dry axle | stopper force | tip pad per side | 154 gr Ts / stopper / tip pad | 154 gr bolt m/s |
|---|---|---|---|---|---|---|---|
| none | none | 1390 / 2749 | 3589 | 0 | 0 | 1369 / 0 / 0 | 49.209 |
| 500 / 2 | none | 1399 / 2742 | | 1526 | | 1360 / 461 / 0 | 49.209 |
| 1000 / 4 | none | 1405 / 2755 | | 2079 | | 1369 / 384 / 0 | 49.209 |
| 2000 / 7 | none | 1424 / 2791 | | 2619 | | 1369 / 0 / 0 | 49.209 |
| 1000 / 4 | 2000 / 3 | 1126 / 1588 | 2081 | 2080 | 2920 | 1150 / 438 / 566 | 49.209 |
| **2000 / 4** | **2000 / 3** | **1119 / 1574** | **2061** | **3006** | **2928** | 1150 / 607 / 566 | 49.209 |
| 2000 / 4 | 4000 / 3 | 1016 / 1342 | 1728 | 3008 | 4765 | 1150 / 686 / 995 | 49.208 |
| 2000 / 4, EA 158.9 | 2000 / 3 | 869 / 1108 (from 1206 / 2397) | 1453 | 2883 | 3375 | 961 / 722 / 1200 | 47.815 |
| 2000 / 4, EA 270.2 | 2000 / 3 | 1284 / 1922 (from 1548 / 3078) | 2564 | 3075 | 2644 | 1365 / 572 / 150 | 49.889 |
| 2000 / 4, C E40 | 2000 / 3 | 1135 / 1626 (from 1481 / 3099) | 2118 | 3125 | 3380 | 1243 / 602 / 1062 | 51.980 |

- **The string stopper alone does not help** (Tp +0.2 to +3 %): the string wraps round the stopper and its tension
  stays set by the limbs it still has to stop. **With the tip pads stopping the limbs, the stopper takes the string's
  own momentum**: Tp drops a further 12 % (1272 -> 1119 N) and Ts 16 % (1872 -> 1574 N).
- Both pads touch in every normal shot after the bolt has left (154 gr: stopper 440-720 N, tip 150-1200 N per side):
  the bolt speed is unchanged to 0.02 m/s, and the shot's peaks drop (154 gr Ts 1369 -> 1150 N, axle 1772 -> 1496 N).
  Gabriel's "touch only gently": 0.5-1.2 kN of pad force per touch is wear and noise, not a load issue (DRY-FIX: pad
  life).
- Scaled margins with the pair (2000 / 4 + 2000 / 3) at (b) E35 222.5: post root 0.80 at R4.0, 0.86 at R4.09 (the
  largest round post the 3 mm shank allows), **1.0 as a stadium stretched 3.2 mm**; H1 root 0.81 at R8, 0.87 at R8.21
  (stadium 6.2 mm for 1.0; FE needed: FE-CAM's lobe and step); Tensioner wing (b) 1.69, C 1.29 at C E40's 1626 N; CableKnob 1.45 / 1.43; LimbClamp wall 1.40 at axle 2061 N, 1.36 at 2118 N.
- Where the string stopper sits: the string centre passes over the BoltGuide (string bottom z 24.0); pads beside the
  bolt (abs y 3-8, z 23-26.5) at 4 mm in front of the brace string (x about -38.6), on the BoltGuide front or the
  mid plates' top (SliderBody_MidPlateV2, z top 23.0). They must clear the bolt's vanes (BoltFletch z from 26.64: 0.1
  mm, tight) and the carriage's teeth when it picks up the string at brace (PlateSliderV3 travel): **DRY-FIX must
  check both**; if the carriage collides, the stopper has to swing or sit outside the teeth (abs y > 10).

### C.4 A latch that cannot release without a bolt (one page)

- **Where:** the bolt's nock seats against the string at the nut, in the BoltGuide trough just ahead of the nut. The
  sear (4140) holds the nut (frozen D2 NutV2) and the trigger releases the sear through the 7075 release block.
- **What it acts on: the sear, not the nut and not the trigger.** The nut is frozen. Blocking the trigger alone can
  be overcome by a hard pull through the trigger's own compliance and leaves the sear's release path free if the
  trigger linkage is worn. A pawl that sits in the sear's swing path blocks the release itself and only ever sees the
  sear's release force (the trigger pull, 12.3 N at the trigger, TWIN-FIX4), never the 581 N string load, which
  stays on the nut-sear contact as today.
- **How:** a finger (bolt sensor) pivoted in the body plates, its tip standing up through a slot in the BoltGuide
  floor just ahead of the nock seat. A seated bolt's shaft presses it down; through a short link it swings the pawl
  out of the sear's path. Without a bolt, a spring holds the pawl in the path.
- **Fault leaves it blocked (the rule):** (1) the pawl's blocking face is cut so the sear's release force pushes the
  pawl *deeper* into the block (a few degrees of self-locking wedge angle, beyond the friction angle), so a broken
  spring does not free it as long as the bolt is absent: the finger falls by gravity or the sear itself drives the
  pawl home; (2) a jammed finger (dirt) holds the pawl in the block until the finger is pressed; (3) a bolt not fully
  seated does not press the finger far enough: still blocked. The only free state is a bolt fully seated on the
  string. Never a pawl that a bolt must push *into* a block (a missing part would then leave the sear free).
- **Space and rules:** needs a slot about 2 x 6 mm in the BoltGuide floor and a 3-4 mm pocket in the mid arms at the
  sear; it adds one part to the release chain, so the latch checks (TRIG-CHK1 rules at 517 / 600 N, release with the
  pawl out) must be re-run; the trigger pull rises by the finger spring (assume 1-2 N). It costs no bolt speed. The
  bolt's nock must reach the finger in every bolt (154-400 gr): DRY-FIX checks the three bolts.
- **What it does not do:** it does not survive a bolt that breaks or leaves the string at release (a partial dry
  fire); the stop of C.3 is still needed for that.

## Decisions

1. **Peak = the first stop, on the solved past-brace poses (DRY-PAST's method), crossing = the twin's own run.**
   Alternatives: the twin's linear table to the first stop (it is not valid that deep), or interpolating DRY-PAST's
   EA 300 point (what the coordinator did, 5-10 % high). Chosen: the audited method, on today's build.
2. **Solved poses to dL 48 mm and the stretch table to s -80 mm** (DRY-PAST used 24 / -40): the soft string goes
   deeper; the first attempt left the table at EA 158.9.
3. **Knob C's cable = the build's (b) cable plus TENS-OPT's slot_dial step from (b) to C (+5.127 mm)**, i.e. the same
   limb-strain rule as at (b). Alternative: re-solve the strain match at C (not needed for loads within a few %).
4. **E 40 keeps the same cable** (stiffer limbs, same strings), as TENS-ROOT2's E40 cases.
5. **Margins scaled linearly from the latest audited FE per part** (FE-CAM full cam for the cam, not CAD-A's
   submodel rows DRY-PAST used: FE-CAM found the submodel 31-46 % low at H1).
6. **Cutter model: full-radius T-slot head of the minimum size for the shank**, Rh = 3.0 + c. A larger head only
   moves the axis out and loses clearance; a smaller one cannot pass the flange. "Other material" = slice regions not
   containing the post centre (robust to faceting; the first version with a fitted disc reported mesh slivers).
7. **The groove runs wherever the eye's cord is inside the flange circle, plus 5 deg run-out** (the eye's bearing
   arc and each straight leg until its cord band clears the flange: main all but 251-281 deg, H1 all but 235-289 deg).
   The first version stopped the groove at the legs' tangent points and claimed R4.33 / R9.15 (audit 12-12: the legs
   cross the uncut post at the tight spot). With the tight spot inside the groove's arc, the round post stays at R4.09
   / R8.21 and **the stadium stretched away from the pull becomes the main option** (near side, legs and tight spot
   unchanged). Alternatives: a 2 mm shank (R5.09, a tooling question) or moving the lobe / disc (changes string paths).
8. **Stop modelled as a pad on the limbs entering the bow's potential, spring only**; the string stopper through the
   existing `drag` hook. No change to the model code. Alternative: a new model term with damping (not needed for the
   inbound peak; a damper only lowers it).
9. **No resize, no CAD change, nothing in the twin**: options only, as the spec says; Gabriel chooses.
10. **Coordinator messaged once (A.3)** although the shot peak is below the 5 % trigger, because the coordinator asked
    for A.3 first.

## What DRY-FIX must solve (shapes, loads, order)

1. **Loads:** unstopped dry fire Tp 1390 / Ts 2749 / axle 3589 / tip-on-limb 3036 N (b E35, EA 222.5); worst
   C E40 1481 / 3099 / 4003 N. With the pair (tip pads 2000 N/mm at tip gap 1.39 mm + string stopper 2000 N/mm at
   4 mm): Tp 1119 / Ts 1574 / axle 2061 N, 2.9 kN per side on the tip pads, 3.0 kN on the string stopper; worst
   (C E40) 1135 / 1626 / 2118 N, 3.4 kN per tip pad, 3.1 kN stopper.
2. **First the tip stop** (it changes every other load): bracket from the riser or a slack tether, its anchor, riser FE
   with about 3.4 kN per side at the tip along 105 deg (frame B), the pad material (dynamic stiffness, data sheet) and
   the gap tolerance (1 mm of beta = 0.46 mm at the tip moves Ts by 250-500 N); swept envelope of limbs and cams.
3. **Then the string stopper**: its seat (BoltGuide front or mid plates), clearance to the vanes (0.1 mm today) and to
   the carriage teeth when the carriage picks up the string at brace; 3.1 kN into its mount.
4. **Then the cam post** at Tp 1119-1135 N: the stadium stretched about 3.2-3.5 mm toward 86 deg (near side unchanged,
   the 3 mm shank fits with 0.29 mm per side; eye +3.2-3.5 mm per leg; swept-envelope check), FE. A round post only
   reaches R4.09 with the 3 mm shank (margin 0.86 scaled); R5.09 if a 2 mm shank is accepted.
5. **Then the H1 boss and lobe** at Ts 1574-1626 N: R8.21 is the round limit (x1.08); a stadium boss toward 82 deg
   (6.2 mm for x1.23) or the stop alone, plus FE-CAM's z 0 step fillet; FE.
6. **Tensioner, CableKnob, LimbClamp wall** re-checked at Ts 1626 / axle 2118 N (scaled: 1.29 / 1.43 / 1.36).
7. **The no-bolt blocker** (C.4): pawl on the sear, finger in the BoltGuide floor, latch checks at 517 / 600 N.
8. Shot loads with both pads touching (154 gr Ts 1150 N) are lower than today's 1404: the cam may keep its shot design.

## Files

- `docs/dryfire/dry_loads_study.py` -> `dry_loads.json` (part A, 15 min, < 0.2 GB).
- `docs/dryfire/tables.py` -> `tables.json` (A.2-A.4 and C tables).
- `docs/dryfire/cutter_envelope.py` -> `cutter_envelope_b.json`, `cutter_envelope_trial4.json` (part B; input STLs made
  with gmsh from the STEP files, in `scratch/`, ignored).
- `docs/dryfire/stadium_post.py` -> `stadium_post_trial4.json`.
- `docs/dryfire/energy_at_crossing.py` -> `energy_at_crossing.json`.
- `docs/dryfire/stop_study.py` -> `stop_study.json`; `docs/dryfire/stop_study2.py` -> `stop_study2.json`.

## Tests

`C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest tests/test_line_endings.py px2_twin/sims/shot_dynamics/test_past_brace.py px2_twin/sims/shot_dynamics/test_sim.py`: 19 passed (197 s). No package code was changed (scripts only under docs/dryfire/), so no other package tests apply.
