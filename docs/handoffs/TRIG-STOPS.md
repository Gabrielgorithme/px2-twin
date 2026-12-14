# TRIG-STOPS handoff: the nut and sear open stops under the release impact (2026-12-14, sessions 1-6)

## Plain summary
- **Session 6 (merge with main, TRIG-REVIEW-CHK's spring acceptance): design S's sear spring is now accepted on the
  kitchen scale, and its bend angle is corrected.**
  - TRIG-REVIEW-CHK accepts both springs, trigger and sear, by force on a kitchen scale. Its trigger spring band
    pushes the sear open while cocking with at most 66.28 N·mm, under the 67.0 N·mm design S was sized against, so
    design S's spring stands: 49.9 N·mm at the latch, cocking balance 1.517 against the stiffest accepted trigger
    spring.
  - Its sear spring check (0.66-0.80 kg at 7.0 mm on a 197.2° jig) is for today's Ø2 pin D. For design S the same
    check runs on a Ø3 rod at design S's own installed angle, **198.6°**, and must read **0.71-0.80 kg** (48.7-54.9
    N·mm). Under 0.71 kg the cocking balance falls under 1.5 (1.472 at 0.66 kg); at 0.80 kg the wire is at 0.542 Rm
    (`simulated` geometry, `assumed` spring data).
  - **Correction:** sessions 4-5 gave the bend as a 194.6° free angle on a 200.8° installed angle. That held leg S2 at
    its centred-coil direction; with the coil seated on the Ø3 pin D, S2 turns 2.1° under pin C, so the installed
    angle is 198.6° and the free angle about 192.5°. A spring bent to 194.6° would carry only 32.4 N·mm (balance
    1.345). The scale check catches either error; the template is only a starting point.
  - Test 2b (TRIG-REVIEW-CHK's self-return at 331 N) can end in a release, so it waits for both soft stops, like the
    100 N and 300 N releases in the bench sheet's assembly steps 7-8.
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
  - With design S at the sear (session 4), the nut gets a little more back from the sear than in session 2. At 408 N
    its sleeve is at strain 0.37 (0.43 on the soft end of TPU 95A's band); at 600 N it is at 0.51 (0.60 on the soft
    end), with the pin at 379 / 625 MPa on the stiff end. All of this is inside the bound design F was checked
    against (§4b). Printing the nut's sleeve from the reel test 0b accepts brings it under 0.40 at 408 N (0.38 at
    test 0b's 54.3 MPa floor).
  - The latch twin gives the same capture, release and R1-R12 rows at 42.0-43.7° as TRIG-HW's at 51.6°.
- **Sear stop: solved in session 4, recommended as CAD steps (design S, §4b; nothing applied).** The sear spring's leg
  must keep its seat on the sear while the sear swings into its stop, so it takes three small changes together:
  - **the sear's lobe gets a step:** its top-left corner is cut back (two arcs, 3.3 mm², at most 1.3 mm deep) across
    8.5 mm of its width. A 2.0 mm rib at the sear's +y face keeps the old corner as the seat for the spring's leg;
  - **a Ø3 hardened dowel with a printed TPU sleeve** (OD 6.5, 8.1 mm loaded) at B(−202.25, 14.5) replaces the Ø2
    stop pin. The sear meets it at −33.98° and stops by 44.3° at 408 N and 46.5° at 600 N (soft end of the TPU band);
  - **the sear spring is the stock spring HW-BUY already lists** (d 1.2, OD 6, 3 coils, 180°). Leg S1 is cut to
    7.0 ± 0.1 mm and S2 bent until the kitchen scale reads 0.71-0.80 kg at 7.0 mm on a 198.6° jig (free angle about
    192.5°, session 6). It sits on pin D, which grows from Ø2 to a Ø3 dowel, and two
    printed spacers place it along the pin so that S1 runs on the rib.
  - At the real load (408 N), `simulated` with `assumed` material data:
    - stop dowel: 536 MPa, against its 743 MPa fatigue limit;
    - spring wire: at most 1145 MPa (0.525 of its strength) on every shot;
    - the leg keeps its seat to −48.5° even when cut 0.1 mm short, 2.0° past the deepest swing at 600 N.
  - The latch twin was rerun with the stronger spring (39.2 N·mm closing at the latch; rows at 43.4 and 56.0). Every
    row passes and matches TRIG-HW's (groove pull 28.94 against 29.03 N).
  - **What is left is a measurement, not a design.** TPU 95A as assumed is a wear part on the sear (strain 0.47 at
    408 N, 0.40 for long life), and on the soft end of its band it goes over the 0.60 maximum at 600 N (0.68).
    - A sleeve whose compressive modulus **measures 90.7-143.5 MPa** passes life, the dowel's fatigue and the 600 N
      maximum. Bench test 0b (new) measures it on a printed sleeve with calipers or a dial gauge.
    - Print 95A first and measure it:
      - **under 54.3 MPa the reel is rejected for both sleeves**, sear and nut. At 600 N (the latch's limit; bench
        test 4 fires at it) the sear sleeve would go past the 0.60 maximum. Fit neither sleeve and make no loaded
        release until a harder grade (98A or 64D) measures at least 54.3;
      - 54.3-90.7 MPa: the sear sleeve is a wear part (inspected after every session, spares on hand); the nut's
        stays under its 0.40 long-life strain. A harder grade brings the sear's into the window;
      - a new reel is a purchase, so it is Gabriel's call.
  - Found on the way, and true for today's design too: HW-BUY's stock spring is loose on today's Ø2 pin D (bore 3.6).
    Its legs push it down onto the pin, where it clears the trigger's sweep by only 0.02 mm (rule 0.2). On the Ø3
    pin D of design S it clears by 0.43 mm.
- **How session 3 got there (history; §4):** no stop placed in today's layout can solve the sear on its own, because
  the sear spring decides it.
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
  - Session 3 left three things open: the elastomer, a stock source for the 1.3 mm spring, and the rib's place.
    Session 4 closed them:
    - the stock d 1.2 spring replaces the d 1.3 one;
    - the coil is placed by spacers, so the rib can sit at the sear's +y face;
    - the elastomer becomes a bench measurement with a window.
  - Modelling note: TRIG-HW's leg model treats the wire as a line. For the leg as CAD-D5 draws it (6.42 mm), the
    wire model gives the same limit (−39°), so today's numbers stand. Longer legs must be sized with the wire model.
- **Until both stops are soft, no loaded release on the bench** (bench sheet §4, corrected in session 1 and confirmed
  here). With only the new nut stop fitted, the sear's hard Ø2 pin still takes 1.4-1.7 kN at 331 N.
  - "Both soft" now means design F and design S fitted, and the sleeve modulus checked (bench tests 0b and 0c).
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
| **S. Sear: stepped lobe (2.0 mm rib at +y), Ø3 + TPU OD 6.5 (8.1 mm) at B(−202.25, 14.5), stock spring (leg 7.0) on a Ø3 pin D (recommended, §4b)** | 541, 406 (strain 0.39; 0.47 at 408 N, TPU 95A as assumed). Modulus measured 90.7-143.5 MPa: strain ≤ 0.40 and pin ≤ 743 at 408 N | 955, 716 (strain 0.58, soft end 0.68). Measured window: strain ≤ 0.48, pin ≤ 998 once; a reel measuring under 54.3 MPa is rejected (0.60 at 600 N, session 5) | pin margin 1.39 at 408 N (TPU 95A), 1.0-1.17 (window); spring wire 0.525 Rm per shot | bare Ø3 meets the head at −50.1°, past the leg's reach (−48.5° on the 6.9 mm end): a safety part; as L, about 3 kN and 1.9 GPa | −33.98° open / +1.9° close (trimmed lobe); twin rows pass at sear spring 43.4 and 56.0 N·mm |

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

## 4. The sear stop, sessions 2-3 (the record; closed by design S in §4b)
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

## 4b. Recommended sear stop: design S (session 4)
docs/trig_stops/sear_session4.py → sear_session4.json (about 3 min); latch rows: `twin_rows.py s4` → twin_rows_s4.json.
Geometry and dynamics are `simulated` (2D, frame B). Spring, elastomer and dowel data are `assumed`. The stock spring's
size is HW-BUY's shop listing, not measured.

**The spring actually bought.** HW-BUY (decision 2) buys a stock 1.2 mm, OD 6, 3-coil 180° spring for the sear. No
d 1.3 spring has a stock source. Session 3's d 1.3 spring had a 5.85 mm body, which would also have moved the leg's
plane. On session 3's 7.0 mm wire-model leg (coil centred, as session 3 modelled it):

| Spring, tuning | Latch closing (N·mm) | Cocking (≥ 1.5) | σ max (σ/Rm) | Free angle (re-bend from 180°) |
|---|---|---|---|---|
| stock d 1.2 OD 6, 28.13 at the latch | 28.13 | **1.31** (fails) | 1000 MPa (0.46) | 198.5° (18.5°) |
| stock d 1.2 OD 6, preload for 1.5 | 43.42 | 1.50 | 1143 MPa (0.52) | 196.0° (16.0°) |
| d 1.3 3.5 coils (session 3), 28.13 | 28.13 | 1.62 | 1021 MPa (0.48) | 199.5° (19.5°); no stock source |

**Where the coil really sits** (`coil`). The stock coil's bore is 3.6 mm, on a Ø2 pin D.
- Both legs push it the same way. S1's reaction at the lobe and S2's under pin C are each perpendicular to their own
  leg, and their sum points at 258° (down, slightly to −x) at the latch, and at 252° at −40°.
- So the coil rests on the top of the pin, with its axis (Di − d_pin) / 2 below the pin's (friction neglected).

| Pin D | Coil axis | Clear to the trigger sweep (≥ 0.2) | Reach, leg 6.9 / 7.0 / 7.1 mm | Latch closing at 1.5 (7.0 mm) | σ max (7.0 mm) |
|---|---|---|---|---|---|
| Ø2, coil centred (session 3's model) | B(−208.0, 12.0) | 0.69 | −47.5 / −49.0 / −50.5° | 43.4 N·mm | 1143 MPa |
| Ø2, seated (today's pin, real) | B(−208.16, 11.22), 0.8 mm | **0.02** | −50.5 / −52.0 / −53.5° | 31.8 N·mm | 1146 MPa |
| **Ø3, seated (design S)** | B(−208.06, 11.71), 0.3 mm | **0.43** | **−48.5 / −50.0 / −52.0°** | **39.2 N·mm** | **1145 MPa** |

- The Tensioner (3.2 mm), pin C (4.1), the midarm (11.1) and the sear's sweep (3.2) stay clear in every case.
- A Ø3 H7 hole at pin D leaves plate walls of 3.75 mm.
- The reach moves 15-20° per mm of leg. So the cut tolerance (±0.1 mm by hand, DESIGN_LOCK hobby rule) matters, and
  the margins below are counted to the **6.9 mm** leg (−48.5°). If the coil stayed centred, that leg would reach
  −47.5° (decision 18).

**Design S's spring** (`springs.final`). Stock d 1.2, D 4.8, 3 coils, rate 8.09 N·mm/° (E 206 GPa, Wahl 1.23).
Leg S1 radial (as CAD-D5 draws it), 7.0 ± 0.1 mm from the coil axis, on a Ø3 pin D, coil seated.
- Preload for the 1.5 cocking balance: 49.9 N·mm (6.17°). That gives **39.2 N·mm sear closing at the latch**, up
  from TRIG-HW's 28.1. The installed included angle is **198.6°** and the free one **192.5°**: S2 re-bent 12.5° from
  the stock 180° (TRIG-HW: 13.5°). Session 6 corrected sessions 4-5's 200.8° / 194.6° (and 14.6°): those held leg S2
  at its centred-coil direction (182.88°), but seated on the Ø3 pin D it runs at 180.77° under pin C.
- Largest torque 158.1 N·mm at −35.5°: **1145 MPa, 0.525 Rm** (Rm 2180), and 1140-1145 MPa from −34 to −38°.
  Every shot passes it (the sear meets the sleeve at −33.98° and swings on to 38° or more), so it is the cyclic peak
  at the real load too.
  - Against decision 11's target (about 0.5 Rm, `assumed`), that is 5 % over.
  - Against a typical 1e5-cycle limit for unpeened music-wire torsion springs loaded from zero (about 0.53 Rm,
    `assumed` handbook value), it passes. It passes by more at the real stress ratio: the 345 MPa preload gives
    R 0.30.
  - Decision 18 says why the leg stays at 7.0 mm rather than 6.9.
- The S2 bend sets the preload: each degree is 6.35 N·mm of closing at the latch.

  | S2 bend off nominal | Latch closing | Cocking balance | σ max |
  |---|---|---|---|
  | ±1° | 32.8-45.5 N·mm | 1.42-1.58 | 1087-1204 MPa (0.50-0.55 Rm) |
  | ±2° | 26.5-51.9 N·mm | 1.34-1.66 | 1028-1262 MPa (0.47-0.58 Rm) |

  So the bend is accepted on a kitchen scale, not on a template (session 6, `springs.final.scale_acceptance`;
  TRIG-REVIEW-CHK's method). The jig puts S2 against a stop at 198.6°, and the scale presses S1 at 7.0 mm.

  | Scale at 7.0 mm (198.6° jig) | Spring at the latch | Latch closing | Cocking vs the stiffest accepted trigger spring (≥ 1.5) | σ max |
  |---|---|---|---|---|
  | 0.66 kg (TRIG-REVIEW-CHK's low end) | 45.3 N·mm | 35.6 N·mm | **1.472** (fails) | 1112 MPa (0.510 Rm) |
  | **0.71 kg** (low end; exact floor 0.702) | 48.7 N·mm | 38.3 N·mm | 1.506 | 1137 MPa (0.521 Rm) |
  | 0.727 kg (nominal) | 49.9 N·mm | 39.2 N·mm | 1.517 | 1145 MPa (0.525 Rm) |
  | **0.80 kg** (top, TRIG-REVIEW-CHK's) | 54.9 N·mm | 43.1 N·mm | 1.567 | 1182 MPa (0.542 Rm) |

  - The stiffest accepted trigger spring is TRIG-REVIEW-CHK's top, 2.68 kg at L 22.76. It pushes at most 66.28 N·mm
    at the worst point (sear −30.5°, trigger 15.1°), against TRIG-HW's 67.035 N·mm, which design S was sized on.
  - A spring accepted on the shopping list's 197.2° jig (today's design) and fitted to design S carries 56.6-66.2
    N·mm (0.548-0.580 Rm): over the band, so it is re-bent on the 198.6° jig.
  - The band moves the spring's work over the sear's opening swing by −0.5 to +2.3 mJ, against 164.7 mJ at the
    stop at 408 N: negligible, checked. The release results below stand. The latch closing (38.3-43.1 N·mm) stays
    inside the twin rows' 43.4 / 56.0 N·mm. Wire stress up to 0.542 Rm is judged at the new design life (25 000
    cycles, DESIGN_LOCK 12-14), under the 10⁵-cycle 0.53 Rm handbook value used before.
- **Latch twin rows** (twin_rows_s4.json, TRIG-HW's runner). Sear spring 43.4 N·mm (the centred-coil value, above
  design S's 39.2) and 56.0 N·mm (a 2° over-bend), at the nut's 42.85° and at the band corners (42.0° with the sear
  close stop at 0.8°, 43.7° with it at 3.2°).
  - All six rows are captured and released, with R1 1.379, R3 0.879, R4 0.595 / 0.619, R6 −4.5° and R12 32.93°, as
    TRIG-HW's.
  - R7 3.21 / 2.94°, against TRIG-HW's 3.20 / 2.93°.
  - R8 groove pull 28.94 / 21.83 N (56.0: 28.87 / 21.76), against TRIG-HW's 29.03 / 21.91: the stronger spring
    takes a little load off the block.
  - The R9a 2.0 mrad row is false in all of them, as in TRIG-HW's (pre-existing).
  - At 28.1, 43.4 and 56.0 N·mm the rows are the same, so 39.2 ± 6.3 needs no extra row.

**The lobe step** (`trim`). In the sleeve's planes, the lobe material inside the sweep of the sleeve, grown by a
0.2 mm running clearance, is removed. The sweep runs from the head contact (−33.98°) to 0.0°.
- The cut's outline, with the sear at its latch pose (frame B):
  - an arc **R4.95 about the sear pivot B(−195.43, 9.59)**, from B(−198.75, 13.27) to B(−199.62, 12.27);
  - an arc **R3.45 about B(−202.25, 14.5)** (the sleeve's centre: its radius 3.25 + 0.2), from B(−199.62, 12.27) to
    B(−201.77, 11.08);
  - the lobe's existing outline round its top-left corner.
- Area 3.33 mm², at most 1.33 mm deep, 0.79 mm from the head (the latch path is untouched).
- The true sleeve then meets the trimmed lobe at **+1.9°**, the close stop. The twin rows cover 0.8-3.2°.
- It opens onto the head at −33.98° as before, and keeps 0.2 mm from the cut over the whole swing. The tightest point,
  0.09 mm at −33°, is the head arriving at its stop.
- In the rib's plane only the bare dowel is there. It clears the uncut sear by 0.55 mm over −33.98..+2.0°
  (session 3) and the leg by 1.89 mm. The sleeve keeps 0.4 mm along the dowel from the rib's plane.

**Release with design S** (bow model, design F at the nut, the spring's own closing curve, 18 cases per modulus, EA
160 kN factor; reach counted to the 6.9 mm leg, −48.5°):

| Sleeve modulus E_c | Load | Strain (soft end) | Sear dowel σ (MPa), stiff end | Deepest sear angle, soft end | Margin to −48.5° |
|---|---|---|---|---|---|
| TPU 95A as assumed, 60 (band 40-90) | 331 / 408 / 600 N | 0.39 / **0.47** / 0.58 (0.47 / 0.56 / **0.68**) | 406 / 536 / 716 (474 / 625 / 834) | 42.5 / 44.3 / 46.5° | 6.0 / 4.2 / 2.0° |
| measured 93.4 (no band) | 331 / 408 / 600 N | 0.33 / 0.40 / 0.48 | 480 / 634 / 846 | 40.1 / 41.4 / 43.0° | 8.4 / 7.1 / 5.5° |
| measured 146.2 (no band) | 331 / 408 / 600 N | 0.27 / 0.33 / 0.40 | 568 / **748** / 998 | 39.2 / 40.2 / 41.6° | 9.3 / 8.3 / 6.9° |

- **Measured-modulus window for this sleeve:** **90.7 MPa** brings 408 N to 0.40, and at **143.5 MPa** the dowel
  reaches 743 MPa at 408 N (`window_measured_E_c_MPa`). Any measured value ≥ 54.3 MPa keeps 600 N under the 0.60
  maximum.
- **Reject floor for the reel: 54.3 MPa, both sleeves** (session 5, after session 4's audit; `floor_measured_E_c`).
  Session 4 left test 0b without a lower bound ("under 90.7: a wear part"), but bench test 4 fires at 600 N and the
  latch is sized for 600 N. The floor is the softest measured modulus that every limit at 600 N accepts:
  - sear sleeve at the 0.60 maximum: 54.3 MPa. **This one governs**;
  - the leg reach at 600 N: 33.1 MPa keeps the deepest swing 1° inside −48.5°, and 27.6 MPa puts it on −48.5°.
    A printed TPU under about 33 MPa would carry the sear off the leg;
  - nut sleeve (same reel) at the 0.60 maximum at 600 N: 41.2 MPa (0.40 at 408 N: 48.3 MPa).
  - Release rerun with the sear sleeve at 54.3 MPa (18 cases, same energies as above):
    - sear sleeve strain 0.41 / 0.49 / 0.60 at 331 / 408 / 600 N;
    - sear dowel 391 / 515 / 689 MPa;
    - deepest sear angle 41.6 / 43.1 / 45.1°, 6.9 / 5.4 / 3.4° inside −48.5°.
  - The nut's energies in that run (0.063 / 0.076 / 0.241 J) stay under the largest of the other three runs, which
    are used below.
  - So a reel measuring 54.3-90.7 MPa leaves the sear sleeve a wear part at 408 N (0.40-0.49), the nut sleeve
    under 0.40 (0.38 at the floor, table below), and both inside every limit at 600 N. Under 54.3 MPa it is
    rejected.
  - Session 3's 93.4-146.2 was for the 7.7 mm split sleeve; the one-piece 8.1 mm sleeve moves the window down by
    2-3 %.
- The design energies (0.155 / 0.246 / 0.401 J) are within 3 % of session 3's lead (0.151 / 0.241 / 0.402 J): the
  spring and the sleeve length barely change the sear's impact.
- The 600 N cases load the dowel to 716-998 MPa once, under Rm 1300 (a proof load, not a fatigue case).
- Sleeve left out or worn through: the bare dowel takes the head at −50.1° (the head is untouched), past the leg's
  reach. So the sleeve is a safety part, as the nut's is.
- **The nut sleeve at these runs** (design F; a stiffer sear stop throws the sear back onto the nut a little harder):
  - with the sear sleeve in TPU 95A as assumed:
    - nut design energy 0.079 / 0.104 / 0.242 J at 331 / 408 / 600 N (envelope x the nut's own EA 160 kN factor,
      3.1 at 331 N and 1.8 at 600 N);
    - nut sleeve strain 0.33 / 0.37 / 0.51, and 0.39 / **0.43** / **0.60** on the soft end of TPU 95A's band;
    - nut dowel 274 / 324 / 535 MPa (stiff end 321 / 379 / 625);
    - deepest nut angle 47.9 / 48.5 / 50.8° (the rim allows 58°);
  - with the sear sleeve measured in the window, the nut's energy at 331-408 N is 0.041-0.073 J (strain ≤ 0.32, soft
    end ≤ 0.37); at 600 N it is as above;
  - all of it inside the bound design F was checked against in session 2 (session 1's nut energies: strain
    0.43 / 0.43 / 0.55, up to 0.51 / 0.65 on the soft end). Unmeasured TPU 95A on the nut is therefore a wear item at
    408 N (0.43 on the soft end) and sits on the 0.60 maximum at 600 N;
  - printed from the reel test 0b accepts and measured, the nut sleeve takes the largest of these energies with
    room to spare (`nut_sleeve_at_window`):

    | Nut sleeve modulus | Strain at 331 / 408 / 600 N | Nut dowel at 331 / 408 / 600 N |
    |---|---|---|
    | 54.3 MPa (test 0b's floor; session 5) | 0.34 / 0.38 / 0.54 | 264 / 312 / 520 MPa (deepest nut angle 49.9°, the rim allows 58°) |
    | 90.7 MPa | 0.28 / 0.31 / 0.43 | 322 / 380 / 633 MPa |
    | 143.5 MPa | 0.23 / 0.26 / 0.36 | 383 / 452 / 751 MPa (751 once at 600 N, under Rm 1300) |

    So both sleeves come from the same reel, and test 0b's floor applies to both (`nut_at_floor`).

**Margins at the real load (408 N), design S with a sleeve measured inside the window, against each limit**
(`simulated` loads, `assumed` limits):
- sear dowel: 743 / 634 = 1.17 for a sleeve measuring 93.4 MPa, falling to 1.0 at the window's 143.5 MPa end, which
  is how that end is defined;
- TPU: 0.40 / 0.40 = 1.0 at the window's 90.7 MPa end (how that end is defined), 0.40 / 0.33 = 1.2 at 143.5 MPa;
- leg reach: 7.1° to the 6.9 mm leg's −48.5°, and 5.5° at 600 N;
- spring wire: 0.525 Rm (above);
- coil to the trigger sweep: 0.43 against 0.2 mm;
- plate walls: 1.6 mm at the stop dowel and 3.75 mm at pin D, against 1.5.

With TPU 95A unmeasured, the same holds except the sleeve: it is a wear part at 408 N (0.47), and its soft end
goes over the 0.60 maximum at 600 N (0.68). That is why test 0b rejects a reel measuring under 54.3 MPa.

**CAD steps (Gabriel or a CAD task; nothing applied):**
1. **Check first in SolidWorks** (PX2, Load and Preload; a read and an interference check, no edit):
   - the inner plates' faces at the sear and at pin D are at y ±6.0 (assumed: the sear's ±5.25 plus 0.75 a side);
   - the sear spring's working leg S1 leaves the coil's +y end (export pack: coil y −2.4..+2.4, S1 at
     y +1.2..+2.4);
   - with the coil moved to y +0.05..+4.85 (S1 at y +3.65..+4.85) and the sleeve modelled (y −6.0..+2.85), run
     interference detection over the sear's swing (+2..−50°) and the trigger's (−1.7..22.4°): detent wire, pin C,
     trigger halves and plates.
   - If anything crosses, use session 3's layout instead: coil where it is, rib at y +0.8..+2.8, the sleeve in two
     pieces (5.65 + 2.05 mm), and the step cut from both faces (two set-ups).
2. **Plates (all six).** In the sketch that holds the stop holes (CAD-D5: OutPlateV2 Sketch7 / Cut-Extrude4, MidPlate2
   Sketch10 / Cut-Extrude5, MidPlateV2 Sketch19 / Cut-Extrude11):
   - add **Ø3 H7 (drill Ø2.9, ream) at B(−202.25, 14.5)** for the sear-stop dowel (walls 1.6 mm);
   - **delete the Ø2 H7 sear-stop hole at B(−200.05, 14.44)**: the two are 2.2 mm apart and would overlap. If the
     plates are already drilled, tell the coordinator;
   - **pin D: Ø2 H7 → Ø3 H7 at B(−208.0, 12.0)** in its own sketch (walls 3.75 mm).
   - With the nut stop's steps 3-4 (§3), pin C is then the only Ø2 hole in the latch.
3. **Sear: the stepped lobe**, one new cut on Gabriel's steel sear.
   - Sketch on the sear's −y face. With the sear at its latch pose, the closed profile in frame B is:
     - the arc R4.95 about B(−195.43, 9.59), from B(−198.75, 13.27) to B(−199.62, 12.27);
     - the arc R3.45 about B(−202.25, 14.5), from B(−199.62, 12.27) to B(−201.77, 11.08);
     - lines outside the part round the lobe's top-left corner, back to the start (the profile only has to enclose
       the corner).
     - The CAD task converts these to the sear part's own frame, or sketches in the assembly at the latch pose.
   - Cut-Extrude from the −y face to **y +3.25 (8.5 mm deep)**. That leaves the original outline as a **2.0 mm rib at
     y +3.25..+5.25**, the seat of leg S1.
   - Machining: sear lying on its +y face, tool along y, one set-up.
     - Tool: a Ø3 end mill with an r 0.5 corner.
     - Side passes on the two arcs (at most 1.33 mm of radial stock), the floor at y +3.25 (r 0.5 along the floor
       edge).
     - Where the two arcs meet, the outline turns by about 8°: blend it with the tool's R1.5.
     - Break the new edges by at most 0.1 mm. Leave the rib's corner as it is: it is the leg's seat.
   - Check after: the head and the rest of the outline are unchanged (the cut stays 0.79 mm from the head);
     flat_mill_check.
4. **Sear-stop parts:**
   - Dowel: ISO 8734 3 x 24 hardened, pressed into the plates (the same stock dowel as the nut stop).
   - New part, TPU sleeve: OD 6.5 ± 0.1, ID 2.9 (a press fit on the dowel, so it cannot walk), **8.85 mm long**, from
     the −y inner plate's face (y −6.0) to y +2.85.
     - Loaded length 8.1 mm (y −5.25..+2.85). It stops 0.4 mm short of the rib's plane, and its +y end gets a
       0.3 x 45° chamfer.
     - Print it standing, 100 % infill, in the grade that bench test 0b accepts.
5. **Spring and pin D:**
   - Pin D: an ISO 8734 Ø3 hardened dowel, the same length as today's Ø2 pin D.
   - Sear spring: the stock d 1.2, OD 6.0, 3-coil 180° spring (HW-BUY S2).
     - Bend leg S1 radial at the coil exit, as CAD-D5 draws it, and cut its tip to **7.0 ± 0.1 mm from the coil
       axis**: with calipers, from the tip to the far side of the coil, 10.0 ± 0.1 mm.
     - Bend S2 against a printed **192.5°** free-angle template, then accept it on the kitchen scale
       (TRIG-REVIEW-CHK's method, session 6): the coil on a **Ø3 rod**, leg S2 against a stop at an included angle
       of **198.6°** (printed), S1 pressed down to that angle with the scale at 7.0 mm from the axis. It must read
       **0.71-0.80 kg** (48.7-54.9 N·mm); more is better than less up to 0.80.
     - Don't use the shopping list's 197.2° jig (today's Ø2 pin D): fitted to design S, a spring accepted there carries
       56.6-66.2 N·mm.
     - STOPS-CAD's and SEAR-BUSH's specs say "S2 bent to 194.6°". That predates session 6: this step replaces it.
   - Two printed PETG spacers on pin D (ID 3.1, OD 5.0) place the coil at y +0.05..+4.85:
     - 6.05 mm on the −y side (y −6.0..+0.05);
     - 1.15 mm on the +y side (y +4.85..+6.0); trim it at assembly to the coil bought.
     - S1 then runs at y +3.65..+4.85, inside the rib with 0.4 mm a side.
   - In CAD: move the sear spring's three plane-distance mates (CAD-D5 decision 19) by +2.45 mm in y and set S1 to
     7.0 mm; add the spacers.
6. **After the edit:**
   - opening, the sear meets the sleeve at −33.98° ± 0.5; closing, it meets the trimmed lobe at +1.9°, inside
     0.8-3.2;
   - in the rib's plane the bare dowel clears the sear by ≥ 0.5 mm over the swing;
   - S1 bears on the rib at the latch;
   - inventory_diff, and flat_mill_check on the six plates and the sear.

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
- Session 4: first-shot steps confirmed. Still no loaded release until designs F and S are fitted. Then
  100 → 300 → 517 N, inspecting both sleeves, under the 0.25 J rig rule. The sheet adds:
  - **test 0b, sleeve modulus**: a printed test sleeve squeezed on a Ø3 dowel between two flats at 50-200 N, giving
    E_c from the approach. Pass: 90.7-143.5 MPa (expected approach at 100 N: 0.30 mm at 90.7 MPa, 0.22 mm at
    143.5 MPa, 0.39 mm for TPU 95A as assumed);
  - **test 0c, leg and spring check** before the first loaded release:
    - S1 measured 10.0 ± 0.1 mm over the coil and the free angle 194.6 ± 1° (session 6: replaced by the scale check
      at 198.6°, 0.71-0.80 kg);
    - at the latch, S1 bears on the rib only;
    - the sear opened by hand onto the sleeve, S1 still on the rib;
    - let go, the sear returns to the latch 10/10;
  - test 2's repeat with the trigger spring in now also checks the cocking balance: the sear clicks in 20/20 while
    cocking slowly;
  - assembly step 4 notes the Ø3 pin D, its spacers and S1 on the rib, once design S is applied.
- Session 5 (session 4's audit): test 0b gets the reject floor.
  - Any reading under 54.3 MPa (approach over 0.42 mm at 100 N) rejects the reel for both sleeves: no sleeve is
    fitted and no loaded release is made until a harder grade measures at least 54.3.
  - 54.3-90.7 MPa: the sear sleeve is a wear part.
  - Over 143.5 MPa: fail, on the sear dowel's fatigue at 408 N.
- Session 6 (merge with main, which brought TRIG-REVIEW-CHK's sheet). The first-shot steps are confirmed: no loaded
  release until designs F and S are fitted and tests 0b and 0c pass, then 100 → 300 → 517 N under the 0.25 J rig rule,
  inspecting both sleeves after each step. In detail:
  - kept from main: its assembly order (dry tests first, bond last with Loctite 641, paint marks), the needle-roller
    pivots, the springs accepted by force (step 3), test 2b, test 9 at the real draw, and test 10. Kept from this task:
    the soft-stop rule, tests 0b and 0c, the sleeve checks in tests 8 and 9, and design S's assembly notes;
  - the 100 N and 300 N releases in main's steps 7-8 (test 1, the dry marker test) wait for both soft stops. So does
    test 2b, because a fail there is a release at 331 N (decision 25). Test 10 has no latch load and is allowed. The rig
    rule gains its 331 N line (stretch ≤ 1.51 mm);
  - step 3 gains design S's sear spring check: Ø3 rod, 198.6° jig, 0.71-0.80 kg at 7.0 mm (decision 23). Test 0c
    points to it, in place of the 194.6 ± 1° template;
  - steps 1 and 5 name the soft stops' holes and parts (designs F and S) and say when tests 0b and 0c run. Step 9
    says that after the cure you fire only as §4 allows;
  - step 3 also notes that on today's Ø2 pin D the loose coil sits 0.8 mm low, where the installed angle is about
    191°, not the 197.2° of the shopping list's jig (`coil.configs.pin_D_2_seated`, 7.0 mm leg, `simulated`).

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

16. **The sear spring is the stock spring HW-BUY lists, not session 3's d 1.3** (session 4, `springs`).
    - Alternatives:
      - the d 1.3 3.5-coil spring: no stock source (HW-BUY found the 1.2 mm one only), and its 5.85 mm body moves
        the leg's plane;
      - the stock spring at TRIG-HW's 28.13 N·mm latch closing: cocking balance 1.31, under the 1.5 rule (decision
        11), so rejected;
      - a hand-wound Di 3.0 coil (HW-BUY's fallback): more work for the same result.
    - Why: Gabriel's hobby rule (a stock part, and the one already on the buy list).
    - Preloaded for the 1.5 balance it puts 39.2 N·mm on the latch, a twin input that was 28.1. So the twin rows were
      rerun at 43.4 and 56.0 N·mm: all pass and match TRIG-HW's. The twin preset itself is not changed (nothing
      applied).
17. **Pin D becomes a Ø3 hardened dowel** (session 4, `coil`).
    - The stock coil's 3.6 mm bore is loose on the Ø2 pin. The legs push it down onto the pin (0.8 mm off the pin's
      axis), where it clears the trigger's sweep by 0.02 mm (rule 0.2). On Ø3 it sits 0.3 mm off and clears by
      0.43 mm. Plate walls are 3.75 mm.
    - Alternatives: a tube on the Ø2 pin (an extra small part, not searched for), or a hand-wound Di 3.0 coil.
    - The Ø3 dowel is the stock dowel the build already uses.
    - This also concerns HW-BUY's spring on today's design, with or without design S. It is in the ideas for the
      coordinator.
18. **Leg S1 at 7.0 ± 0.1 mm, its reach counted to the 6.9 mm end (−48.5°)** (session 4).
    - The reach moves 15-20° per mm of leg. The 6.9 mm leg still leaves 1.97° at 600 N on the soft end of TPU 95A's
      band.
    - If the coil also stayed centred (it is pushed onto the pin, so this is not expected), the margin would be 0.97°,
      just under the 1° rule, in that one corner (unmeasured TPU 95A, soft end, 600 N). With a measured sleeve it is
      4.5° or more.
    - Alternative: 6.9 ± 0.1 mm. The wire would be at 1085 MPa (0.498 Rm, inside decision 11's target), but its short
      end (−46.0..−47.0°) fails the 1° margin unless the sleeve's modulus is measured.
    - Why: the reach is the safety limit (past it the sear has no closing spring and the bow cannot latch). The wire's
      0.525 Rm is 5 % over an `assumed` target and under a typical 1e5-cycle limit (about 0.53 Rm from zero,
      `assumed`). A stock spring is cheap to replace, so it is checked at test 8's inspection.
19. **The rib at the sear's +y face, the coil placed by spacers, the sleeve in one piece** (session 4).
    - Alternative: session 3's rib in the middle (y +0.8..+2.8) with the sleeve in two pieces.
    - Why:
      - The coil is loose along pin D in any case (12 mm gap, 4.8 mm body), so either layout needs spacers to keep
        the leg on a 2.0 mm rib.
      - With the rib at the face, the step is one cut from one face (one set-up instead of two) and the sleeve is
        one piece, 8.1 mm loaded instead of 7.7.
    - Session 3's layout stays the fallback if CAD step 1 finds a conflict.
20. **The lobe trim keeps a 0.2 mm running clearance** (session 4, `trim`). It is the sweep of the sleeve grown by
    0.2 mm, run from the head contact to 0.0° rather than to +2.0°.
    - The true sleeve then meets the trimmed lobe at +1.9°, in the 0.8-3.2° band the twin rows cover, and never
      rubs during the swing.
    - Session 2-3's trim (zero clearance) would let the sleeve rub along the arc over the whole swing. With the
      sleeve's ±0.1 mm on the OD that is up to 0.1 mm of interference, which is friction on the release.
21. **The elastomer is decided by a bench measurement, not a grade name** (session 4, `window_measured_E_c_MPa`;
    floor added in session 5 after session 4's audit, `floor_measured_E_c`).
    - The 0.40 long-life and 0.60 maximum strain limits are kept.
    - A sleeve measuring 90.7-143.5 MPa passes the long life at 408 N, the dowel's 743 MPa and the 600 N maximum.
    - **Under 54.3 MPa the reel is rejected, for both sleeves.** The sear sleeve then goes past the 0.60 maximum at
      600 N, the load the latch is sized for and the one bench test 4 fires at. The other limits need less, so 54.3
      governs and one floor serves the one reel:
      - the leg reach at 600 N needs 33.1 MPa with a 1° margin (27.6 MPa with none);
      - the nut sleeve's own 0.60 at 600 N needs 41.2 MPa.
    - TPU 95A is printed and measured first, because Gabriel already prints it.
      - 54.3-90.7 MPa: the sear sleeve is a wear part (inspection and spares). The nut's stays under 0.40 at 408 N.
      - Under 54.3 MPa: a 98A or 64D reel, measured again, before either sleeve is fitted or any loaded release.
      - Buying the reel is Gabriel's call.
    - Alternatives:
      - session 4's text, with no floor: a soft reel would be fitted as a wear part. Test 4 would then take the sear
        sleeve past the 0.60 maximum, and under about 33 MPa carry the sear off its spring leg;
      - a floor at the reach (33.1 MPa): too low, because the strain maximum is the tighter limit;
      - a separate, lower floor for the nut (41.2 MPa): no gain, since both sleeves are printed from one reel.
    - The floor adds margin and lowers no limit, so it is a builder choice under section 0.
22. **Status `ready`.** Both stops are now sized and recommended with CAD steps, and the bench sheet is confirmed.
    Session 6 keeps it: the merge added the spring check (23-24) and the test 2b rule (25), and no stop changed.
    - What is left is physical and Gabriel's: buying the dowels and the spring, printing and measuring a sleeve,
      applying the CAD steps.
    - None of it needs another design session. The one open number, the sleeve's modulus, has its pass window, its
      reject floor (54.3 MPa, session 5) and its fallback written down.

23. **Design S's sear spring is accepted by force at its own installed angle: 0.71-0.80 kg at 7.0 mm, 198.6° jig,
    Ø3 rod** (session 6, `springs.final.scale_acceptance`).
    - Alternatives:
      - (a) keep session 4's template bend (194.6° ± 1°) with test 2's cocking check. The template angle was 2.1° off
        (decision 24), and ±1° alone spans a balance of 1.42-1.58;
      - (b) TRIG-REVIEW-CHK's band and jig as written (0.66-0.80 kg at 197.2°). That is the wrong angle for design S,
        and its low end gives 1.472 there;
      - (c) a tighter band round design S's nominal 0.727 kg. Hand bending and the scale don't support it, and the
        rule does not ask for it.
    - Why: the scale reads the torque the rule needs, whatever the wire, the coil or the angle model
      (TRIG-REVIEW-CHK decision 2's reasoning). The low end is the 1.5 rule against the stiffest accepted trigger
      spring (exact floor 0.702 kg, rounded up to the scale's 10 g). The top is TRIG-REVIEW-CHK's 0.80 kg: the wire is
      then at 0.542 Rm, within the 25 000-cycle design life, and the latch closing (43.1 N·mm) is inside the twin rows.
    - It disturbs the least: the same tool and method as main's S1 and S2 checks; only the jig angle and the rod
      change with design S.
24. **The installed angle follows leg S2 too** (session 6). `tune` now turns S2 with the coil axis (the tangent under
    pin C), as `push_dir` already did. Only the angles move: installed 200.8 → 198.6°, free 194.6 → 192.5°, re-bend
    14.6 → 12.5°. Every torque, stress and release number is unchanged, because those are computed from the torque at
    the latch, not from the angle. TRIG-HW's own 197.2° (centred coil, 6.42 mm line-model leg) is not touched.
25. **Test 2b and the assembly's 100 N and 300 N releases wait for both soft stops** (session 6).
    - Alternatives:
      - (a) allow 2b as a hold test, like test 2. At 331 N the twin puts the held trigger's margin (−0.05 to −0.27°)
        inside its own ±0.15° scatter, and bench §3 already plans for 2b failing. So a release at 331 N on the hard Ø2
        pins (1.4-1.7 kN on the sear pin) is a likely outcome, not a rare one;
      - (b) drop 2b until the bow. That loses the bench check main added before the bow.
    - Why: both intents hold. Main's check still happens on the bench before the bow, and this task's rule (no loaded
      release on the hard pins) stands. The bow needs the soft stops anyway.

## What is left (after session 6)
Done: the release model (§1), the design comparison (§2), the nut stop (design F, §3) and the sear stop (design S,
§4b), each recommended with CAD steps, and the bench sheet (§5).

For Gabriel or a CAD task (nothing here was applied):
1. Apply §3's and §4b's CAD steps, each starting with its SolidWorks check (the boss space for the nut; the coil move
   along pin D for the sear).
2. Parts:
   - three ISO 8734 Ø3 hardened dowels (nut stop, sear stop, pin D);
   - the stock sear spring (HW-BUY S2, already listed), accepted at 0.71-0.80 kg at 7.0 mm on a 198.6° jig with a Ø3
     rod (§4b CAD step 5), not on the shopping list's 197.2° jig. STOPS-CAD's shopping-list step carries this over;
   - PETG spacers and TPU sleeves (printed).
3. Bench test 0b on a printed TPU 95A sleeve (window 90.7-143.5 MPa). Under 54.3 MPa the reel is rejected for both
   sleeves: a harder grade, measured again, before any sleeve is fitted. 54.3-90.7 MPa: the sear sleeve is a wear
   part. Then tests 0c and 2 before any loaded release; test 2b once both soft stops are in.
4. When design S is applied, the latch twin's sear spring input (`latch.sear_spring_torque_Nmm`, TRIG-HW's 28.1)
   becomes 39.2 N·mm (the scale band gives 38.3-43.1). The rows at 43.4 and 56.0 already pass.
5. If CAD step 1 of §4b finds that the coil cannot move along pin D, use session 3's layout. The rib goes at y
   +0.8..+2.8 and the sleeve in two pieces. Rerun `sear_session4.py` with `W_SLEEVE = 7.7`: that window was 93.4-146.2
   MPa in session 3. The spring check stays the same (198.6° jig, 0.71-0.80 kg): the coil only moves along the pin.
6. The fatigue verdicts here were judged at the old life: the dowel against its Goodman endurance limit (743 MPa,
   infinite life) and the spring wire against about 0.53 Rm at 10⁵ cycles. At DESIGN_LOCK's 25 000 cycles (12-14)
   they are conservative. E37-SWITCH re-judges fatigue verdicts at the new life.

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
python docs/trig_stops/sear_session4.py      # session 4: design S (stock spring, coil seat, lobe trim, release at 3 moduli, window; session 5: reject floor with a release at it; session 6: leg S2 follows the coil, scale acceptance; about 1-5 min)
python docs/trig_stops/twin_rows.py s4       # session 4: latch twin rows at sear spring 43.4 / 56.0 N mm (3 workers, about 3 min)
```
The BAL-03 inputs (Tp 178.5 N, ex 0.927, k 192.1 N/mm, mu 82.6 g, string term 2.02 g, the follow fit) come from
p2_pick's family solved at the nut kink 3.5236 (`px2_twin.sims.shot_dynamics` family_setup + simulate, 1 µs
records, scratch probes not committed).
