# TRIG-STOPS handoff: the nut and sear open stops under the release impact (2026-12-14, sessions 1-3)

## Plain summary
- **Today's hard Ø2 stop pins break on the first full-draw shot, and on the bench even at 100 N.** At the bow's real
  load (331-408 N) the release gives the nut up to 0.16 J and the sear up to 0.24 J. On a hard Ø2 pin that is
  1.4-2.5 kN and 3.0-3.8 GPa in bending, against about 1.3 GPa for a hardened dowel (session 1; `simulated` energies,
  `assumed` pin data). A stop that survives needs give (an elastomer), not size: a Ø4 hard pin still sees 5-10 kN.
- **Nut stop: solved, recommended below as CAD steps (nothing applied).** A Ø3 hardened dowel carrying a printed
  TPU 95A sleeve (OD 6.5) at B(−192.0, 22.4). The dowel sits in a small boss added to the top edge of the six frame
  plates (z 23.0 → 25.4). The nut meets the sleeve at 42.85° (the bare pin at 56.3°).
  - At the real load: 219-247 N on the sleeve, 179-203 MPa in the pin against a 743 MPa fatigue limit, TPU strain
    0.25-0.27 against the 0.40 long-life limit.
  - At 600 N: 627 N, 514 MPa, strain 0.50 against the 0.60 maximum.
  - Even at session 1's higher nut energies (a sear bouncing off a hard stop) the pin stays at or under 597 MPa
    (`simulated` energies, `assumed` TPU and dowel data).
  - The latch twin gives the same capture, release and R1-R12 rows at 42.0-43.7° as TRIG-HW's at 51.6°.
- **Sear stop: still not solved. Session 3 shows that no stop placed in today's layout can solve it: the sear spring
  decides it.** (§4)
  - The spring's leg pushes on the corner of the sear's lobe when the sear is wide open. It runs off that corner at
    −38.75° (7.0 mm leg), and the sear has to swing freely to −31.07°, where it rests on the open nut.
  - Every soft stop that fits under the plates' edge sits exactly where that corner is when the sear is closed. So the
    corner has to be cut away, and then the leg slips off the lobe long before the sear stops: between −15° and −38°,
    where the stop needs about −46°. That holds for legs of 7.0, 7.5 and 8.0 mm.
  - Session 2's plan was a 7.5 mm leg, a sleeve clear of its seat and a small cut on the Tensioner's corner. It fails
    on two counts:
    - no sleeve position keeps the seat;
    - while cocking, the 7.5 mm leg beats the trigger's push by only 1.36 (TRIG-HW's rule is 1.5). Getting back to
      1.5 needs 57 N·mm of preload instead of 41, which puts the wire at 1343 MPa: 0.62 of its strength, against
      0.48 today.
  - The other ways out fail too (`simulated`, 2D):
    - moving the coil within its pocket, legs of 6-8.5 mm: where the leg holds on, the wire goes to 2100-3000 MPa;
    - holding the leg tip in a notch: 1600-3000 MPa;
    - a pad on the Tensioner's corner: the sear never comes nearer than 2.9 mm, and it moves almost parallel to the
      corner;
    - a pin through the sear running in a slot of the inner plate: no room (0 mm walls).
  - A stop that needs no cut on the lobe only fits where the Tensioner's centre plate is, and only as a large block.
  - Even where a TPU 95A sleeve fits, it is strained over its long-life value at 408 N: 0.47 for OD 6, 0.43 for
    OD 6.5 (`assumed` TPU data).
  - So the sear needs its own design change, not only a stop. Session 3 found one that nearly closes, the
    **stepped lobe** (§4):
    - the lobe's corner is kept only as a thin rib in the plane of the spring's leg, and the rest of the width is cut
      back for a shorter sleeve (Ø3 dowel + TPU OD 6.5 at B(−202.25, 14.5));
    - the leg is cut about 0.6 mm longer (7.0 mm from the coil axis, modelled as the real Ø1.2 wire). It then keeps
      the lobe to −49°;
    - the spring becomes a 1.3 mm wire, 3.5 coils, with the same 28.1 N·mm at the latch: it beats the trigger's push
      by 1.62, and the wire is at 1021 MPa (0.48 of its strength, as today).
  - In the release model with all three changes (7.0 mm wire leg, d 1.3 spring, a 7.7 mm sleeve in two pieces either
    side of the rib), the sear stops by 46.8° at 600 N: 2.2° inside the leg's −49.0° reach, on the soft end of the
    TPU band. The pin passes fatigue at the real load (532 MPa at 408 N, against 743).
  - Still open for session 4:
    - the TPU 95A sleeve is at 0.48 strain at 408 N (0.40 for long life) and at 0.695 at 600 N on the soft end of its
      band (0.60 maximum). A grade whose compressive modulus measures 93-146 MPa passes both and keeps the pin under
      743 MPa (`sear_elastomer_grade.json`); with TPU 95A's spread and no measurement the window is only 93-98 MPa;
    - a stock source for the 1.3 mm spring;
    - the rib's place checked in SolidWorks (the CAD export pack puts the leg at y +1.2..+2.4, so the rib at
      +0.8..+2.8).
  - Then come the sear CAD steps.
  - Modelling note: TRIG-HW's leg model treats the wire as a line. For the leg as CAD-D5 draws it (6.42 mm), the
    wire model gives the same limit (−39°), so today's numbers stand. Longer legs must be sized with the wire model.
- **Until both stops are soft, no loaded release on the bench** (bench sheet §4, corrected in session 1 and confirmed
  here): with only the new nut stop fitted, the sear's hard Ø2 pin still takes 1.4-1.7 kN at 331 N.
- Nothing in CAD was touched.

## 1. Release model (docs/trig_stops/release_model.py, release_model.json; session 1, extended in session 2)
Four rigid bodies, planar, frame B:
- the string centre at the nut (2.02 g, plus the bolt);
- the bow, referred to that point (82.6 g, driven by F0 and joined to the string point by the string's stiffness);
- the nut (about its Ø3 pivot);
- the sear (about its pivot).

Contacts are one-sided springs: string on the nut horn, nut on the sear (catch, then rim), and the two open stops at
their contact arms. Time step converged: 1e-7 and 5e-8 s agree to 0.1 %.

Session 2 added three options to `run()`, each defaulting to session 1's behaviour (the 331 N, 154 gr hard-stop case
reproduces session 1 to the last digit):
- per-stop force laws `curve_nut` / `curve_sear`;
- stop angle and arm per stop (`nut_stop`, `sear_stop`);
- a restitution `e_stop`: the stop unloads at e² of its loading force, so TPU (e 0.5, `assumed`) gives back 25 % of
  the energy.

| Input | Value | Label |
|---|---|---|
| F0 at the nut | 331 N (2 x Tp 178.5 x ex 0.927; twin latch 328.3), 408 N (real band top), 600 N (hard limit) | simulated / DESIGN_LOCK |
| string stiffness at the nut | 330 N/mm (2 k ex², k 192.1 N/mm per half at EA 300 kN) | simulated, EA assumed |
| string-point mass | 2.02 g (BAL-01 string term) + bolt 0 / 154 / 400 gr | simulated / assumed |
| referred bow mass | 82.6 g (BAL-03 mu at latch; BAL-03's free-bow follow fits 75-85 g) | simulated |
| I_nut | 1.95e-7 kg m² (frozen outline, D2, 6.625 wide, string slot kept: upper bound) | simulated |
| I_sear | 2.63e-7 kg m² (5.56 g x rg² 47.2 mm²) | simulated mass, distribution assumed ±20 % |
| sear spring | TRIG-HW curve, 28 → 100 N·mm closing | assumed |
| friction (nut-sear, pivots, string on horn) | none, so the energies are upper bounds | assumed |

**Session 1, today's hard Ø2 pins (TRIG-HW's 1.5e7 N/m), envelope over the bolts and contact damping ζ 0 / 0.05**
(`simulated`):

| F0 | Nut E (J) | Nut F (N) | Sear E (J) | Sear F (N) | String clears the horn |
|---|---|---|---|---|---|
| 331 N | 0.034-0.124 | 1.0-1.9 k | 0.069-0.103 | 1.4-1.7 k | 1.4-1.7 ms |
| 408 N | 0.042-0.127 | 1.1-1.9 k | 0.117-0.163 | 1.9-2.2 k | 1.2-1.5 ms |
| 600 N | 0.088-0.290 | 1.6-2.9 k | 0.271-0.326 | 2.8-3.1 k | 0.7-1.1 ms |
| rigid-string bound (strap rig), 331 / 408 / 600 | 0.35 / 0.45 / 0.74 | up to 4.7 k | 0.27 / 0.34 / 0.49 | up to 3.8 k | 0.5-0.7 ms |

- The sear hits first (0.4-1.0 ms), then the nut (1.0-2.3 ms). The sear is thrown open at up to 3.7 times the nut's
  speed and flies freely into its stop.
- Peak force is √(2Ek) to within 1 % over a 1e5-5e7 N/m stop sweep, so each impact is one body on one spring and the
  energy method sizes the stops.
- Sensitivity (154 gr): EA 300 → 160 kN +48 % (331 N) / +24 % (600 N) on the sear, carried into the design energies.
  I_sear ±20 % (−12/+4 %), I_nut −5 % (+1 %) and string mass +30 % (−6 %) are negligible, checked.
- Design energies (session 1, hard sear stop): nut 0.158 / 0.161 / 0.290 J, sear 0.152 / 0.242 / 0.402 J at
  331 / 408 / 600 N (envelope x the EA 160 kN factor).

**Session 2, with the recommended nut stop and a soft sear stop** (docs/trig_stops/stops_recommended.py, .json):
- The nut stop is at 42.85° with a 7.79 mm arm. The sear stop is lead L (§4): −33.98° and a 5.54 mm arm, OD 6 TPU law.
  Both stops use TPU hysteresis (e 0.5).
- The nut then carries much less (`simulated`): 0.010-0.035 J at 331-408 N and 0.032-0.131 J at 600 N, against
  0.034-0.29 J in session 1.
- The difference comes from the sear. A hard, elastic sear stop throws the sear back onto the nut and kicks it; the
  soft one doesn't.
- So the nut's energy depends on what the sear stop becomes. The nut sleeve is therefore also checked at session 1's
  energies (§3), and it passes there too.

## 2. Stop designs compared (docs/trig_stops/stop_designs.py, stop_designs.json, stops_recommended.json)
Pin model as TRIG-HW §5, simply supported at the inner plates. The nut stop at the new position is taken with the
sear's half span (±6), which is conservative. Polymer sleeves use a Winkler-layer law, F = C δ^1.5, in series with
pin bending. Hardened-dowel fatigue limit at R 0: σmax ≤ 743 MPa (Goodman, Se 520, Rm 1300, `assumed`). Shot count
1e4-1e5. TPU: long life at ≤ 0.40 local strain, never above 0.60 (`assumed`).

| Design | 331 N nut / sear: F (N), pin σ (MPa) | 600 N nut / sear | Fatigue at the real load | Sleeve worn or left out | Static angles, fit |
|---|---|---|---|---|---|
| A. Today: hard Ø2 h6 dowel | 2495, 3723 / 1397, 3001 | 3388, 5055 / 2275, 4889 | breaks on the first shot (static over Rm) | n/a | 51.61° / −34.69°, fits |
| B. Hard Ø4 dowel, moved | 7173, 1338 / 5068, 1361 | 9834, 1834 / 8297, 2228 | fails; nut contact 5.3 GPa | n/a | fails anyway |
| C. TPU 95A OD 7 on Ø3 (session 1) | 494, 218 / 572, 364 (strain 0.40 / 0.32) | 712, 315 / 1022, 651 | pin passes; TPU at 0.40 | bare Ø3 1.9-2.5 GPa: breaks | **no fit**; sear version also opens past the leg limit (§4) |
| C3. TPU 95A OD 5 on the stock Ø2 | 508, 759 / 553, 1189 | 731, 1090 / 974, 2094 | pin fails at the sear | as A | no fit |
| D. TPU 85A OD 7 on Ø3 | 349, 154 / 407, 259 (strain 0.56 / 0.46) | strain 0.72 / 0.68 | TPU over 0.40 | as C | no fit |
| E. POM sleeve OD 7 on Ø3 | 2119, 937 / 2000, 1273 | 3025, 1337 / 3431, 2184 | POM crushes (107-191 MPa vs ~100) | as C | no fit |
| **F. Nut: TPU 95A OD 6.5 on Ø3 at B(−192.0, 22.4), plate boss (recommended)** | 219, 179 (strain 0.25); at session 1's energy 507, 415 (0.43) | 627, 514 (strain 0.50); at session 1's energy 728, 597 (0.55) | pin margin 3.7 (1.5 at session 1's energy) | bare Ø3: 1368 N, 1121 MPa at 331 N (over 743, under Rm); 2721 MPa at 600 N: the sleeve is a safety part | 42.85° sleeve / 56.3° bare; twin rows unchanged |
| L. Sear: TPU 95A OD 6 on Ø3 at B(−202.0, 14.5), lobe trimmed (rejected) | 623, 396 (strain 0.39; 0.47 at 408 N) | 1109, 706 (strain 0.58) | pin passes, TPU over 0.40 at 408 N | bare Ø3 3064 N, 1950 MPa | −33.98° / −47.97°; **opens the sear to 38.4-42.4°, past the spring leg's −38.75°, and the trim removes the leg seat** |

Rebound: TPU gives back about 25 %, POM about 50 %, steel more. The nut check is in §3.

## 3. Recommended nut stop (design F)
**Geometry and statics** (`simulated`, 2D outlines; nut_boss_scan.py, stops_recommended.json):
- Ø3 h6 hardened dowel (ISO 8734 3 x 24) at **B(−192.0, 22.4)**. Printed TPU 95A sleeve on it: OD 6.5, ID 3.0, wall
  1.75.
- The nut's tail meets the sleeve at **42.85°** at B(−193.07, 19.33), arm 7.79 mm. It reaches the bare pin at
  56.3°, under the 60° where the sear leaves the nut rim. Closing from the latch it never touches.
- Sleeve clearances: sear sweep out to −48° 0.21 mm (−48° is lead L's bare-pin angle, so this covers any sear stop
  inside the spring-leg limit). Tensioner 6.9, midarm (R4.75 eye) 10.2, trigger sweep 15.7 mm.
- The plates' top edge there is z 23.0, so today the Ø3 hole would break out of it (wall −0.9 mm). A 1.5 mm wall needs
  the edge at **z 25.4** (2.0 mm needs 25.9).
  - The boss is plate material outside the latch gap, so it cannot touch the nut or the sear.
  - It must clear the carriage (PlateSliderV3) and the string path. The carriage is in no snapshot these scans can
    read, so that check is CAD step 1.
- The old Ø2 nut-stop hole at B(−191.0, 20.2) is 2.42 mm from the new one, so the two holes would overlap
  (1.0 + 1.5 = 2.5). It is deleted.

**Release dynamics at this stop** (bow model, TPU law, e 0.5; 18 cases, `simulated`):
- Nut impact energy 0.010-0.035 J at 331-408 N, peak 98-206 N, deepest angle 44.7-46.0°.
- At 600 N: 0.032-0.131 J, 197-457 N, 45.9-48.2°.
- EA 160 kN factor for this stop: 1.36 (331 N), 1.72 (600 N).
- The energy method on the design energies agrees with the dynamic peaks; the laws are the same.

| Load | Design E (J) | F (N), TPU E 40-90 band | Pin σ (MPa), band max | TPU strain, band | Deepest angle, soft end |
|---|---|---|---|---|---|
| 331 N | 0.039 | 219 (187-256) | 179 (210) | 0.25 (0.21-0.29) | 46.6° |
| 408 N | 0.047 | 247 (211-289) | 203 (237) | 0.27 (0.23-0.32) | 47.0° |
| 600 N | 0.226 | 627 (536-732) | 514 (600) | 0.50 (0.42-0.59) | 50.6° |
| bound: session 1's nut energies 0.158 / 0.161 / 0.290 J | | 507 / 513 / 728 | 415 / 420 / 597 (max 696) | 0.43 / 0.43 / 0.55 (to 0.51 / 0.65) | about 51° |

- **Margins:**
  - Pin fatigue 743 / 203 = 3.7 at the real load (1.5 on the bound).
  - TPU 0.40 / 0.27 = 1.5 at the real load. On the bound it is 0.43, 7 % over the long-life value, so it would be a
    wear item there.
  - At 600 N, 0.60 / 0.50 = 1.2 (0.59 at the soft end of the TPU band).
  - The deepest nut angle, 51°, leaves 7° to the 58° the rim allows.
- **Sleeve left out or worn through:** the bare Ø3 pin takes 1368 N and 1121 MPa at 331 N. One shot survives
  (under Rm 1300); repeated shots fail fatigue. At 600 N it breaks (2721 MPa). The sleeve is a safety part: look at it
  at every inspection, and keep spares.
- **Nut rebound:** the nut leaves the stop with at most 0.009 J at the real load (408 N dry fire), at most 0.007 J
  with a bolt, and up to 0.033 J at 600 N.
  - The sear's rim friction takes 0.0075 J out between 42.85° and 20° (μ 0.15, sear spring 101.5 N·mm at the rim,
    normal force 15.4-15.8 N, `assumed`).
  - So at the real load the nut stays above 20° in a normal shot, and is borderline in a dry fire. At 600 N it can
    swing back under 20°, where the sear spring can close the empty nut.
  - That is a re-cocking nuisance, not a safety issue. The bench sheet checks it after every release.
- **Latch twin rows** (docs/trig_stops/twin_rows.py, twin_rows.json; TRIG-HW's runner). Cases:
  - 600 N μ 0.30 and 517 N μ 0.05 at the nut's 42.85°;
  - the band corners, 42.0° with the sear close stop at 0.8°, and 43.7° with the close stop at 3.2°.

  All four rows match TRIG-HW's final rows: captured, released, R1 1.379, R3 0.879, R4 0.596 / 0.619, R6 −4.5°,
  R7 3.20 / 2.93°, R8 29.03 / 21.91 N, R12 push 32.93°. The capture push angle 32.93° leaves 9.1° under the open
  stop. The R9a 2.0 mrad row is false in both, as before (pre-existing, not this task).

**CAD steps (Gabriel or a CAD task; nothing applied):**
1. **Check the boss space first.** In PX2 (Load and Preload), sketch the boss outline below on the frame plates and run
   interference detection against PlateSliderV3 / PlateSliderV3_M and the string, at the rear stop and over the
   carriage travel. If anything crosses it, stop and report: the next fallback is the OD 6.0 sleeve at
   B(−192.2, 22.2), which needs the edge only at z 25.2 and still fits (sear sweep 0.22 mm).
2. **Boss on all six frame plates** (SliderBody_MidPlateV2, MidPlate2, OutPlateV2, both sides).
   - Add to each plate's top-edge profile an arc R3.0 centred on B(−192.0, 22.4). Its top is at z 25.4.
   - It runs from where it meets that plate's edge on the left to B(−189.06, 23.0) on the right. The left end is
     B(−194.96, 22.87) on MidPlateV2 and B(−195.0, 22.36) on MidPlate2 and OutPlateV2, where the edge is already
     sloping down.
   - Blend both junctions with concave R1.1 fillets (Ø2 end mill, his plate rule). Cut in the same set-up as the
     profile.
3. **Hole:** Ø3 H7 (drill Ø2.9, ream) at B(−192.0, 22.4) through all six plates, in the sketch that holds the other
   stop holes. CAD-D5 names those features as OutPlateV2 Sketch7/Cut-Extrude4, MidPlate2 Sketch10/Cut-Extrude5 and
   MidPlateV2 Sketch19/Cut-Extrude11.
4. **Delete the Ø2 H7 nut-stop hole** at B(−191.0, 20.2) in the same sketches. If the plates are already drilled
   there, tell the coordinator: the new hole breaks into the old one.
5. **Parts:**
   - The nut's StopPin2x24 becomes an ISO 8734 3 x 24 hardened dowel (the same stock dowel the build already uses).
   - New part, TPU sleeve: OD 6.5 ±0.1, ID 3.0 (print at 2.9-3.0 for a light push fit). Length = the gap between the
     two inner plates at the pin minus 0.4 mm. It must cover the nut's full 6.625 width.
   - Print it standing (axis vertical) in TPU 95A or harder, 100 % infill, all perimeters. Check the OD with
     calipers.
6. **After the edit:**
   - The nut must touch the sleeve at 42.85° ±0.8 (twin rows run 42.0-43.7) and must not touch it from the latch to
     the rear stop.
   - flat_mill_check on the six plates; inventory_diff.

## 4. The sear stop (open after session 3)
**The limit:** the sear spring's working leg (TRIG-HW, 7.0 mm from pin D) presses with its tip on the lobe's left
flank. As the sear opens, the lobe moves away from the coil. The tip walks up to the lobe's top-left corner (sear frame
B(−200.67, 13.02)) and loses it at **−38.75°** (`simulated`, TRIG-HW's leg model, stops_recommended.json
`sear_spring_leg`).
- Past that angle the leg springs free and can come back on the wrong side of the lobe, leaving the sear with no
  closing spring. TRIG-HW's hard stop at −34.69° kept 4° from it.
- A 7.5 mm leg keeps the lobe to −47.75°, but it moves the tip on the lobe at the latch, so the 28.1 N·mm closing
  torque and the twin rows would have to be redone.
- The sear rests on the open nut at −31.07°. So with the 7.0 mm leg the sear stop has a window of 7.7° (about 5.7°
  with 1° margins).
- At the head's 5.5 mm arm that is about 0.55 mm of travel. TPU 95A needs 0.6-1.0 mm of layer travel for 0.15-0.40 J,
  so the contact arm would have to be about 7.5 mm or more, or the window longer.

**Where a soft sear stop was tried** (all `simulated` 2D scans):

| Zone | Script | Result |
|---|---|---|
| valley, with the lobe top trimmed (lead L) | sear_lobe_scan.py | OD 6 fits at B(−202.0, 14.5) (Tensioner 0.55, spring coil 0.80, leg 0.46 mm; 1.60 mm walls; head untouched). Rejected: the dynamic sear goes to 38.4-39.2° (331 N), 39.5-40.3° (408 N) and 41.8-42.4° (600 N), past −38.75°. The trim also removes the leg seat: the trimmed sear gives the leg no contact at −31.07 or −36°. TPU strain 0.47 at 408 N. |
| above the head, where its top-left corner arrives at −34° | sear_stop_scan.py, sear_boss_scan.py | 82 candidates; none has a plate wall over 0.35 mm, and those inside the plates' outline touch the Tensioner (58 of the 60 kept). With a plate boss allowed (z up to 25), 9 centres at x −198.5..−197, z 21.75-22.75 fit, but the head's top meets them almost radially: contact arm 1.1-2.5 mm, less travel per degree than the flank's 5.5 mm. None is usable. |
| the tail, roller end (arm up to 11 mm) | sear_tail_scan.py | No plate material (the plates' diagonal edge) and the midarm sweep: 216 candidates, best wall −0.34 mm, midarm 0.0 mm. |
| today's pin centre with a sleeve | session 2 hand check (sleeve swept over −33..+2°) | The head would lose 2.0-2.35 mm (OD 6-7), cut into the part that carries the nose dowel to the pivot (SEAR-7075's upper cheek), within 3.2-3.7 mm of the pivot centre. Not done. |

**Where the spring can go** (session 2, last check, `simulated`):
- The sear spring's coil (OD 5.4 + 0.2 mm, on a Ø2 pin with 1.5 mm walls) has free space only in the pocket
  x −211.5..−203.5, z 9.5..15.0, left of the lobe. The trigger's sweep is below it, the Tensioner above, pin C to the
  left and the sear's sweep to the right. Today's pin D at (−208, 12) has 0.99 mm.
- So moving the spring does not free the lobe's top-left corner: any leg from that pocket works on the lobe's left
  flank and corner.
- A coil closer than about 5.9 mm to lead L's sleeve centre also overlaps that sleeve.

**Session 2's plan** was three changes together: a 7.5 mm leg, a sleeve that never takes the leg seat, and a
0.5-1 mm relief on the Tensioner's latch-side corner. Session 3 checked it, and the ways out of it, in
docs/trig_stops/sear_seat_scan.py → sear_seat_scan.json (about 4 min). All numbers are `simulated` 2D, TRIG-HW's
leg model; spring data and the 1.5 cocking rule are `assumed` (TRIG-HW).

**The 7.5 mm leg on the uncut lobe** (`spring_7.5`):

| | 7.0 mm (TRIG-HW) | 7.5 mm, 28.13 N·mm at the latch | 7.5 mm, cocking balance 1.5 |
|---|---|---|---|
| leg loses the lobe at | −38.75° | −47.75° | −47.75° |
| spring torque at the latch (T0) | 34.6 N·mm | 41.3 N·mm (preload 4.47°) | 57.2 N·mm |
| sear closing at the latch (twin input) | 28.1 N·mm | 28.1 N·mm | 38.9 N·mm (twin rows to redo) |
| sear closing at −30.5°, cocking ratio (needs 1.5) | 101.7, 1.52 | 91.4, **1.36** | 100.6, 1.50 |
| largest spring torque, wire σ (d 1.2, Rm 2180) | 139.9, 1048 MPa (0.48) | 163.3, 1223 MPa (0.56) | 179.3, **1343 MPa (0.62)** |

The longer leg touches the lobe lower down, where the same spring torque gives less closing torque (ratio 0.57
against 0.73 at −30.5°). So the cocking balance can only be kept with more torque in the wire.

**Why no sleeve keeps the seat** (`candidates`, `concepts`):
- The seat conflict is at the latched end, not the open end.
  - With lead L's sleeve, the distance from the sleeve to the 7.5 mm seat is 0 from +2° to −16° and grows to 2.9 mm
    at −46°.
  - When the sear is near the latch, the sleeve sits on the lobe's top-left corner. The leg needs that same corner
    only when the sear is wide open (−35..−47°).
  - Material cannot be both there for the leg and gone for the sleeve.
- Under the plates' edge, 13 sleeve positions meet the head at −32..−36.5° (OD 5.5-6.5; OD 7.0 none; walls
  ≥ 1.5 mm, ≥ 0.2 mm to coil, trigger, nut, midarm and pin C). None needs a Tensioner relief.
  - On each one's cut lobe, the leg, followed angle by angle, runs off at:

    | Leg | Runs off at |
    |---|---|
    | 7.0 mm | −15..−26.5° |
    | 7.5 mm | −22..−32.5° |
    | 8.0 mm | −28..−38° |

  - The need is −43.4 to −48.4° (first contact − 10.9° − 1°). None comes close.

**The other ways out** (each reduced to the number that decides it):

| Idea | Result |
|---|---|
| coil pin moved within its free pocket (x −208.6..−206.4, z 11.5-12.5), legs 6.0-8.5 mm, on lead L's cut lobe and its two neighbours | 12 combinations reach far enough (8.0-8.5 mm legs), but the cocking balance then needs 2120-3025 MPa in the wire (Rm 2180) |
| captive leg: the tip held in a notch at 8 points of the lobe flank, 3/4/5 coils | the notch makes the leg wind 17-40° (7.0 mm sliding leg: 11.3°); best 1635 MPa |
| a stop that needs no cut on the lobe (largest sleeve clear of the sear's free swing −31.5..+2.5°, grid over the latch) | no OD 6.5 position with plate walls ≥ 1.5 mm meets the head at −32..−36.5°. Large free sleeves (OD ≈ 10, first contact −32.5..−39°) exist only inside the Tensioner's centre plate front (x −203..−205, z 18.75-20), where the frame plates have no material |
| a pad on the Tensioner's own front corner | the head never touches it: gap 3.75 mm at −31.07°, 2.88 mm at −40° (0.1 mm per degree, almost tangential) |
| a pin through the sear running in an arc slot of MidPlateV2 (sleeved end, slot 6.4 wide, +2.5..−38.75°) | 3 positions inside the plate's outline, all with 0 mm wall to a hole or edge |
| **stepped lobe (lead for session 4):** the corner kept as a rib in the leg's plane; the sleeve covers the rest of the width | the bare Ø3 dowel at B(−202.0, 14.5) clears the **uncut** sear by 0.39 mm over −33.98..+2.0° (tightest at +2.0°) and the 7.5 mm seat by 0.39 mm. So the rib can pass the dowel and keep the full seat |

**The elastomer is short of life even where it fits** (energy method on lead L's design energies 0.153 / 0.243 /
0.404 J, TPU 95A, `assumed` data):

| Sleeve | Strain at 331 N | Strain at 408 N | Strain at 600 N |
|---|---|---|---|
| OD 6, full width | 0.39 | 0.47 | 0.58 |
| OD 6.5, full width | 0.35 | 0.43 | 0.52 |
| OD 6.5, 8.1 mm long (stepped lobe) | 0.39 | 0.47 | 0.58 |
| OD 6, 8.1 mm long | 0.44 | 0.53 | 0.64 |

- At 408 N every variant is over the 0.40 long-life value. So session 4 also needs a harder elastomer.
- The pin stays at 380-555 MPa at 408 N, under 743.

**The stepped lobe, end to end** (docs/trig_stops/sear_stepped_lobe.py → sear_stepped_lobe.json).
Set-up:
- the rib keeps the uncut lobe for the leg;
- first two rows: TRIG-HW's 7.5 mm line-model leg (holds to −47.75°) and a sleeve 8.1 mm long;
- last row, the lead (run last in session 3, variant `OD6.5_w7.7_wire7.0_d1.3`): the 7.0 mm wire-model leg (holds to
  −49.0°) and the sleeve in two pieces either side of the rib, 5.65 + 2.05 = 7.7 mm (Next steps 1);
- spring: d 1.3, 3.5 coils, 28.13 N·mm at the latch;
- nut stop: design F;
- 18 cases, plus the EA 160 kN factor and the energy method (`simulated`; TPU and spring data `assumed`).

| Sleeve | Load | Design E (J) | TPU strain (nominal) | Pin σ (MPa), band max | Deepest sear angle, soft end | Margin to the leg's reach |
|---|---|---|---|---|---|---|
| OD 6.0 at B(−202.0, 14.5), first contact −33.98° | 331 / 408 / 600 N | 0.157 / 0.247 / 0.407 | 0.44 / 0.53 / **0.65** | 428 / 561 / 754 (499 / 654 / 878) | 42.3 / 43.9 / 46.1° | 5.5 / 3.8 / 1.6° (to −47.75°) |
| OD 6.5 at B(−202.25, 14.5), first contact −33.98° | 331 / 408 / 600 N | 0.157 / 0.247 / 0.407 | 0.40 / **0.48** / 0.58 | 409 / 537 / 722 (478 / 626 / 842) | 42.6 / 44.3 / 46.6° | 5.2 / 3.4 / 1.15° (to −47.75°) |
| **Lead: OD 6.5 at B(−202.25, 14.5), 7.7 mm in two pieces, 7.0 mm wire leg** | 331 / 408 / 600 N | 0.151 / 0.241 / 0.402 | 0.40 / **0.48** / 0.59 | 402 / 532 / 721 (469 / 620 / 840) | 42.6 / 44.4 / 46.8° | 6.4 / 4.6 / **2.2°** (to −49.0°) |

- With OD 6.5 the geometry works:
  - the lead's leg keeps its seat with 2.2° to spare at 600 N on the soft end of the TPU band (1.15° with the
    shorter line-model leg);
  - the pin passes fatigue at the real load (743 / 532 = 1.40; 1.20 on the band);
  - in the rib's plane the bare dowel clears the uncut sear by 0.55 mm over −33.98..+2.0°
    (`bare_dowel_sweep_to_uncut_sear_mm`; 0.39 mm at B(−202.0, 14.5));
  - the close stop stays the trimmed lobe at +2.0° (twin rows at 0.8-3.2° pass);
  - the sleeve-omitted angle is −50.1°, past the leg's reach, so the sleeve is a safety part, as for the nut;
  - the plate walls round the Ø3 hole are 1.6 mm (rule ≥ 1.5). In 2D the sleeve clears the Tensioner by 0.24 mm and
    the sear spring's coil by 0.32 mm (rule ≥ 0.2). Its 0.14 mm to the leg's sweep does not apply: the sleeve pieces
    sit outside the leg's plane, where the bare dowel clears the leg by 1.89 mm (`walls_and_clearances`, the same
    check as lead L).
- What is left is the elastomer: 0.48 at 408 N against the 0.40 long-life value.
- The 408 N design energy includes the soft-string factor EA 160 kN (×1.48). Without it the strain is about 0.41.

**The elastomer stiffness the lead needs** (docs/trig_stops/sear_elastomer_grade.py → sear_elastomer_grade.json).
Method: the lead's design energies through the same energy method, for a range of nominal moduli, each with TPU 95A's
relative band (−33 % / +50 %). Energies `simulated`, elastomer data `assumed`.
- TPU 95A as assumed (E_c 60) also breaks the 0.60 maximum at 600 N on the soft end of its band: 0.695 (nominal 0.59).
- At a nominal E_c of 93.4 MPa:
  - 408 N is at 0.40 strain (band 0.34-0.47);
  - the pin is at 629 MPa, 732 at the band's stiff end (under 743);
  - 600 N is at 0.49 (0.41-0.58, under 0.60), with the pin at 852 / 990 MPa (one static load, under Rm 1300);
  - the sear stops by 44.8° at 600 N, 4.2° inside the reach.
- Above 97.5 MPa nominal, the band's stiff end puts the pin over 743 at 408 N. So with TPU 95A's spread the window
  is only 93.4-97.5 MPa.
- With the sleeve's modulus measured (no band), the window is 93.4-146.2 MPa.
- So a harder grade works only with its modulus measured on the printed sleeve itself (Next steps 3).

**A modelling point that matters for any longer leg: the leg is a Ø1.2 wire, not a line**
(`wire_model_uncut` in the same JSON).
- TRIG-HW's leg model, used throughout this task, puts the leg's centreline on the sear. The wire's surface meets
  the sear 0.6 mm earlier, so the centreline really meets a sear grown by 0.6 mm.
- CAD-D5 draws the leg from r 1.5 to 6.42 mm, with its tip corner on the flank at −18.59°. Modelled as a wire, that
  leg reaches −39.0°: the same as session 2's −38.75° limit, so today's numbers stand for today's spring.
- A wire leg of 7.0 mm (from the axis) reaches about −49° on the uncut lobe.
- It sits about 5.7° lower at the latch and has its own closing ratio (0.778). So the longer leg must be sized with
  the wire model:
  - to keep 28.13 N·mm at the latch, or the 1.5 cocking balance;
  - and to check the wire stress.
  - The numbers for both springs are in `wire_model_uncut`:

    | Wire leg (from the axis) | Reaches | Spring | Tuned to | Latch closing (N·mm) | Cocking (≥ 1.5) | σ max (σ/Rm) |
    |---|---|---|---|---|---|---|
    | 6.42 mm (CAD-D5 as drawn) | −39.0° | d 1.2, 3 coils (today) | 28.13 at the latch | 28.13 | 1.64 | 970 MPa (0.45) |
    | 7.0 mm | −49.0° | **d 1.3, 3.5 coils** | 28.13 at the latch | 28.13 | **1.62** | **1021 MPa (0.475)** |
    | 7.0 mm | −49.0° | d 1.2, 3 coils | 28.13 at the latch | 28.13 | 1.45 (fails) | 1144 MPa (0.52) |
    | 7.0 mm | −49.0° | d 1.2, 3 coils | cocking 1.5 | 32.33 (twin rows to redo) | 1.50 | 1184 MPa (0.54) |
    | 7.5 mm | ≤ −50° | d 1.3, 3.5 coils | 28.13 / cocking 1.5 | 28.13 / 37.63 | 1.39 / 1.50 | 1157 / 1245 MPa |

  - So the best of these is a 7.0 mm wire leg on the d 1.3 spring. It is 0.58 mm longer than CAD-D5 draws it.
- On lead L's cut lobe the wire model changes nothing: 7.0 mm runs off at −31.5°, 7.5 mm at −36.5°, and 8.0 mm
  needs 1980 MPa.

Until then the sear keeps TRIG-HW's hard Ø2 pin, which breaks on the first loaded release (1.4-1.7 kN, 3.0 GPa at
331 N). The bench rule stands: no loaded release.

## 5. Bench sheet (docs/trigger_hw/bench_sheet.md §4)
- Session 1's correction stands: no release under any load on the hard Ø2 pins.
- Session 2 adds:
  - "soft stops" means both. With only the nut stop of §3 fitted, still no loaded release, because the sear's Ø2 pin
    breaks.
  - Tests 8 and 9 now look for cuts, flats or cracks on the TPU sleeves, and peening on the bare pins.
  - The nut-stays-open check after each release stays: at 600 N the model lets the nut swing back under 20°.
- The 0.25 J stored-energy rule for the rig is unchanged.
- Session 3: the rule is unchanged. The sheet now says that the sear's soft stop needs a lobe-and-spring change
  first (§4).

## Decisions
1. **String model** (session 1): the bow body (82.6 g referred mass, string stiffness 330 N/mm). Alternatives were
   TRIG-HW's rigid string or the string's stretch alone. BAL-03 shows the string going slack and being pulled tight
   again later, which the bow body reproduces. The rigid string stays as the bound for a strap rig.
2. **Design energies** (session 1): the envelope over the bolts (0 / 154 / 400 gr) and contact damping (ζ 0 / 0.05),
   times the EA 160 kN factor. Friction is left out, so they are upper bounds. In session 2 the same rule was
   recomputed for the new stops.
3. **Fit-scan walls at 1.5 mm** (session 1): TRIG-HW's rule for frame pins, with tear-out at about 24 MPa. The
   sleeves keep 0.2 mm to every other sweep.
4. **Nut stop: design F, Ø3 + TPU 95A OD 6.5 at B(−192.0, 22.4) on a plate boss** (session 2).
   - Alternatives: OD 6.0 at B(−192.2, 22.2) (boss z 25.2; TPU 0.49 at session 1's energy); OD 7 (does not fit:
     sear sweep); any position under today's edge (none, session 1's scan).
   - Why: of the sleeves that fit, it has the lowest TPU strain. The change touches only the plates' top edge, which
     the nut and sear never see. The latch twin rows are unchanged.
   - The nut is frozen and the stop has to sit where its tail arrives at 40-50°, which is above today's edge.
5. **Nut pin span taken at ±6 mm** (the sear's gap) at x −192, rather than TRIG-HW's ±4 at the old nut pin.
   MidPlateV2's y band changes at x ≤ −189.5; ±6 gives the higher bending stress, so it is the conservative choice.
6. **Sear lead L rejected** after the spring-leg check. Its numbers stay in stops_recommended.json so the reason can
   be reproduced.
   - Sleeve-as-close-stop: its angle tolerance would be about ±1.2° per ±0.1 mm on the printed OD (oblique
     contact). The twin rows at 0.8 and 3.2° show it would have been harmless.
7. **Spring-leg reach treated as a hard limit for the sear's travel** (−38.75° with the 7.0 mm leg). TRIG-HW's spring
   curve only covers −36..+2.5°. Beyond it, the leg can end up on the wrong side of the lobe, leaving the sear with no
   closing spring.
8. **Status `continue`, not `needs_human`:** the sear stop needs one combined change: a 7.5 mm leg, a sleeve clear of
   the leg seat, and a small relief on the Tensioner's latch-side corner. That is a design choice section 0 leaves to
   the builder, and it needs a session of geometry and twin rows. The one point that may need Gabriel is the
   Tensioner corner: his 12-14 line keeps the mount, and session 3 should confirm with the coordinator that a
   0.5-1 mm corner relief is not covered by it.
   (Session 3: superseded by decisions 9 and 12; the plan failed, so no relief and no question are needed.)
9. **Session 2's sear plan rejected** (session 3; sear_seat_scan.json). The plan was a 7.5 mm leg, a sleeve clear
   of its seat and a Tensioner corner relief.
   - No sleeve keeps the seat. Under the plates' edge, every Ø3 + TPU sleeve (OD 5.5-7.0) that meets the head at
     −32..−36.5° sits on the lobe corner while the sear is near the latch (+2..−16°). With the trim that this forces,
     the leg runs off early: 7.0 mm at −15..−26.5°, 7.5 mm at −22..−32.5°, 8.0 mm at −28..−38° (`candidates`).
     It needs about −46° (first contact minus lead L's 10.9° at 600 N, minus 1°).
   - The spring loses the cocking balance. At TRIG-HW's 28.13 N·mm latch closing, the 7.5 mm leg gives 1.36
     (91.4 against 67.0 N·mm at −30.5°). Getting back to 1.5 needs T0 57.2 N·mm, i.e. 38.9 N·mm at the latch (a
     new twin input) and 1343 MPa in the d 1.2 wire, against 1048 today (`spring_7.5`, `scan`).
10. **The leg is followed angle by angle** (`leg_track`: ±4° window at each 0.5° step). A jump to another face, or a
    lost contact, ends the reach.
    - Alternative: contact anywhere in the leg's full range, as `stops_recommended.leg_reach` checks it. That misses
      the jumps. An 8.0 mm leg on lead L's trim "reaches" −52° that way, but at −35.5° its angle springs from −36°
      to −23° and the spring torque falls from 181 to 60 N·mm.
    - Check: the tracker reproduces TRIG-HW's untrimmed 7.0 mm leg (reach −38.5°, T0 34.66 N·mm, 1048 MPa).
    - Superseded by this: session 2's `stops_recommended.json` → `sear_spring_at_deepest` (1252 MPa at −44.9°). It
      extrapolated the 7.0 mm leg's curve past that leg's run-off. The tracked values are 1223 MPa (7.5 mm leg at
      28.1 N·mm, `spring_7.5`) or 1343 MPa (at the 1.5 balance), and 1021 MPa for the lead's 7.0 mm wire leg on d 1.3.
11. **TRIG-HW's cocking balance kept at 1.5** (sear closing ≥ 1.5 × the trigger's opening push, −31..−19°) for every
    spring variant.
    - Lowering it would trade latching reliability for a stop, and it would not cure the lobe conflict anyway.
    - Wire stress is compared with today's 0.48 Rm. TRIG-HW set no limit, so I take about 0.5 Rm (about 1100 MPa)
      as the target for 1e4-1e5 shots (`assumed`).
12. **No Tensioner relief, so no question for the coordinator.** No design in session 3 uses one: only session 2's
    plan needed it.
    - For the record: in the sear's band the Tensioner is its centre plate (z 17.9-23.0, front face x −201.96, a
      1 mm chamfer at the bottom).
    - TENS-ROOT2's hot spot (lower block front, x −203.5) is at |y| ≥ 13.9, outside that band.
    - The centre plate carries the two wing pulls to the riser screws, so a stop built into its front would still
      need its own FE.
13. **Status `continue`, not `needs_human`.** The sear stop needs a change to the sear's lobe and to its spring.
    - Both are builder choices under section 0: the sear is Gabriel's own machining and the spring is a stock part.
    - Nothing here lowers a margin or spends money.
14. **The stepped lobe is the lead for the sear stop** (session 3, sear_stepped_lobe.json).
    - Alternatives: a TPU block in the Tensioner's centre-plate front (needs the Tensioner FE and a large block), or
      a new sear-spring concept (a bigger change).
    - Why: it is the only option found that keeps the spring where it is (same pin, same pocket; a slightly stronger
      stock spring with a 0.58 mm longer leg), leaves the Tensioner and the plates' outline alone, and changes only the
      sear, which Gabriel machines himself.
    - Its dynamics pass with OD 6.5 (46.8° at 600 N, 2.2° inside the reach; pin 532 MPa at 408 N). What it still lacks
      is the elastomer: life at 408 N and the 0.60 maximum at 600 N on the soft end. An elastomer whose modulus
      measures 93-146 MPa covers both (sear_elastomer_grade.json).
15. **The leg is modelled as a Ø1.2 wire when a longer leg is sized** (the sear's outline grown by 0.6 mm).
    - TRIG-HW's line model under-reads the reach of any leg longer than CAD-D5's 6.42 mm (7.0 mm wire: −49.0°, against
      −38.5° as a line).
    - For today's spring both models give about −39°, so TRIG-HW's numbers and session 2's limit stand for it.
    - The wire model is only applied where a longer leg is proposed. TRIG-HW's audited curve is not redone here.

## Next steps (session 4)
Done:
- the release model;
- the design comparison;
- the nut stop: recommended, checked and written as CAD steps;
- the bench sheet;
- session 3: the proof that no stop alone fits the sear in today's layout (§4, sear_seat_scan.json).

Left: the sear stop as a small sear-and-spring design. Lead: a **stepped lobe**.
- The lobe's top-left corner is kept only as a rib in the plane of the spring's leg. The rest of the width is cut
  back for a shorter sleeve.
- The leg keeps its seat in the rib, and the sleeve meets the head across the rest of the width.

1. **Geometry.**
   - Leg plane, read in session 3 from the CAD export pack (data/cad_exports/2026-12-07_p2, meshes on their Load
     transforms):
     - the sear spring's coil spans y −2.4..+2.4, and its working leg runs at y +1.2..+2.4;
     - the sear spans y −5.25..+5.25.
   - So the rib (about 2.0 mm: Ø1.2 wire + 0.4 a side) sits at y +0.8..+2.8. The sleeve is then two pieces on the one
     dowel, 5.65 + 2.05 = 7.7 mm.
   - Alternatively, slide the coil along pin D (a spacer) so that the leg runs at the +y face. Then one sleeve of
     about 8.45 mm fits, provided leg S2 still reaches pin C.
   - Confirm in SolidWorks before the CAD steps.
   - In the rib's plane, the bare Ø3 dowel at B(−202.25, 14.5) clears the uncut sear by 0.55 mm over
     −33.98..+2.0° (session 3).
   - The step is cut from the face(s) on his 3-axis mill (r 0.5 corner end mill). List the tool, set-up and direction
     (DESIGN_LOCK 12-13 rule).
2. **Spring: a 7.0 mm leg (wire model, 0.58 mm longer than CAD-D5's 6.42) on a d 1.3 wire, 3.5 coils.**
   - It holds the lobe to −49.0°, keeps 28.13 N·mm at the latch (twin input unchanged), gives a cocking balance of
     1.62, and puts the wire at 1021 MPa (0.475 Rm, `wire_model_uncut`).
   - The spring: Di 3.0, D 4.3, OD 5.6, body 5.85 mm, rate 10.66 N·mm/deg (`springs`; Rm 2150 assumed).
   - Find a stock source (Amazon.fr / AliExpress, d 1.3 torsion springs, 180° legs, cut to length) and check that the
     coil fits its pocket: 0.99 mm free today, about 0.89 with OD 5.6.
   - Leg angles: the wire-model leg sits at −24.33° at the latch, 5.74° lower than TRIG-HW's −18.59°.
     - So the installed included angle between the legs becomes about 202.9° (TRIG-HW: 197.2°).
     - After the 3.39° preload (36.17 / 10.66), the free angle is about 199.5° (TRIG-HW: 193.5°).
     - From a 180° stock spring, that is S2 re-bent by about 19.5° (TRIG-HW re-bends 13.5°), or wound to order.
   - The body is 5.85 mm long against today's 4.8 (the coil spans y −2.4..+2.4 in the CAD). So leg S1's plane moves
     by up to 1.05 mm in y: place the rib and the sleeve split (step 1) on the spring actually bought.
   - Fallback without a new spring: today's d 1.2 spring with the 7.0 mm leg at the 1.5 balance. That means 32.33
     N·mm at the latch (rerun the twin rows) and 1184 MPa (0.54 Rm).
3. **Elastomer** (§4, sear_elastomer_grade.json).
   - The lead's sleeve (TPU 95A OD 6.5, 7.7 mm in two pieces) is at strain 0.40 / 0.48 / 0.59 at 331 / 408 / 600 N
     (design energies, which include the EA 160 kN factor). At 408 N that is over the 0.40 long-life value.
   - On the soft end of TPU 95A's band, 600 N reaches 0.695, over the 0.60 maximum.
   - Needed: a compressive modulus of 93.4-146.2 MPa, measured on the printed sleeve. That gives 0.40 at 408 N, at most
     0.49 at 600 N, and the pin ≤ 743 MPa at 408 N. Unmeasured, with TPU 95A's spread, the window is 93.4-97.5 MPa.
   - So:
     - write a bench compression test of a printed sleeve on a Ø3 pin (a known load, the deflection read with a dial
       gauge or calipers, the modulus from `stop_designs.solve_sleeve`'s law);
     - print a harder grade (TPU 98A or 64D) and keep the one that measures inside the window;
     - if none does, use a wear-part rule (inspect after each session, spare sleeves), as the nut sleeve has. That still
       leaves the 600 N proof test over 0.60 on the soft end.
4. **End to end.**
   - Session 3's last run already has the lead's leg, spring and split sleeve (variant `OD6.5_w7.7_wire7.0_d1.3`):
     deepest 46.8° at 600 N, 2.2° inside the 7.0 mm wire leg's −49.0° reach. Rerun `sear_stepped_lobe.py` with the
     chosen elastomer, and with the d 1.2 fallback if that becomes the spring.
   - The deepest sear angle must stay ≥ 1° inside the reach at 600 N, soft end of the TPU band.
   - The nut sleeve clears the sear sweep by 0.21 mm to −48°: recheck it if the deepest angle passes 48°.
   - The close stop stays the trimmed lobe at +2.0°, so no new twin rows unless it moves out of 0.8-3.2°.
   - Then write the sear CAD steps:
     - the Ø3 H7 hole at B(−202.25, 14.5) in all six plates, and the old Ø2 sear-stop hole at B(−200.05, 14.44)
       deleted (2.2 mm apart: they overlap);
     - the lobe step and rib on the sear;
     - the TPU sleeve;
     - the spring and its leg length.
   - Then update the bench-sheet line.
5. **If the stepped lobe fails:**
   - the next option is a TPU block in the Tensioner's centre-plate front, the only zone where a stop needs no lobe
     cut (`concepts.no_trim_stop`), with the 7.5 mm leg;
   - it needs a Tensioner FE (TENS-ROOT2's model, tools/fe).
   - If that fails too, the sear spring needs a new concept (TRIG-HW §4.3), which is better run as its own task.

## Reproduce
```
python docs/trig_stops/geom_tables.py        # kinematics tables (seconds)
python docs/trig_stops/release_model.py      # session 1 cases, sensitivity, stiffness sweep (about 2 min)
python docs/trig_stops/stop_designs.py       # design comparison A-E (seconds)
python docs/trig_stops/fit_scan.py           # session 1 sleeve placement scan (about 3 min)
python docs/trig_stops/nut_boss_scan.py      # nut stop on a plate boss (about 1.5 min)
python docs/trig_stops/sear_lobe_scan.py     # sear lead L (about 1 min)
python docs/trig_stops/sear_stop_scan.py     # sear stop above the head (about 1 min)
python docs/trig_stops/sear_boss_scan.py     # same with a boss allowed (seconds)
python docs/trig_stops/sear_tail_scan.py     # sear stop on the tail (seconds)
python docs/trig_stops/stops_recommended.py  # design F and lead L end to end, leg reach, rebound (about 1 min)
python docs/trig_stops/twin_rows.py          # latch twin rows at the new stop angles (3 workers, about 3 min)
python docs/trig_stops/sear_seat_scan.py     # session 3: 7.5 mm leg, leg-tracked sleeve scan, the other concepts (about 4 min)
python docs/trig_stops/sear_stepped_lobe.py  # session 3: stepped-lobe lead end to end, springs, wire-model legs (about 3 min)
python docs/trig_stops/sear_elastomer_grade.py  # session 3: elastomer stiffness the sear lead needs (seconds)
```
The BAL-03 inputs (Tp 178.5 N, ex 0.927, k 192.1 N/mm, mu 82.6 g, string term 2.02 g, the follow fit) come from
p2_pick's family solved at the nut kink 3.5236 (`px2_twin.sims.shot_dynamics` family_setup + simulate, 1 µs
records, scratch probes not committed).
