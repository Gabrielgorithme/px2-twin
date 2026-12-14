# TRIG-STOPS handoff: the nut and sear open stops under the release impact (2026-12-14, session 1)

## Plain summary
- **Today's hard Ø2 stop pins break on the first full-draw shot, and on the bench even at 100 N.** At the bow's real
  load (331-408 N) the release gives the nut up to 0.16 J and the sear up to 0.24 J. On a hard Ø2 pin that means
  1.4-2.5 kN and 3.0-3.8 GPa in bending, against about 1.3 GPa for a hardened dowel (`simulated` energies, `assumed`
  pin data).
- **The sear's impact is the bigger and the steadier one.** The nut's catch throws the sear open at up to 3.7 times
  the nut's speed. The sear leaves the nut at 5-6° of nut travel and flies freely into its stop. At 600 N it carries
  0.27-0.33 J, and 0.40 J with a softer string. TRIG-HW §7 had treated the nut as the main problem.
- **The bow puts less into the latch than TRIG-HW §7 assumed.** In BAL-03 the bow lags the string by more than 1 ms.
  The string centre gets only the string's own stretch energy (0.17 J at 331 N), goes slack within about 1 mm, and is
  pulled tight again later. TRIG-HW's "string held at full force" picture is an upper bound. That picture does fit a
  ratchet-strap bench rig, which is why strap releases are harsher than the bow.
- **A stop that survives needs give, not size.** A Ø4 hard pin still sees 5-10 kN. A POM sleeve is too stiff
  (2-3.4 kN, the POM crushes). A printed TPU 95A sleeve, OD 7, on a Ø3 dowel works on paper: 0.49-0.76 kN, pin
  218-481 MPa, TPU strain 0.32-0.40 at the real loads. At 600 N it reaches 0.71-1.02 kN and strain 0.47-0.51, under
  the 0.60 limit.
- **That sleeve does not fit today's latch.** I scanned every centre where a Ø3 dowel with a Ø6 or Ø7 sleeve would
  stop the nut at 40-56° or the sear at 33.5-42°. Each one crosses the sear's sweep (nut) or the trigger's sweep
  (sear), or leaves under 1.5 mm of plate wall. So there is no recommended design with CAD steps yet. Next steps
  below say what the next session tries.
- **Bench sheet corrected:** no release under load at all on the hard Ø2 pins. Hold-only tests are fine if the strap
  is let off before firing. With soft stops fitted, releases are limited by the rig's stored energy.
- Nothing in CAD was touched.

## 1. Release model (docs/trig_stops/release_model.py, release_model.json)
Four rigid bodies, planar, frame B:
- the string centre at the nut (2.02 g, plus the bolt);
- the bow, referred to that point (82.6 g, driven by F0 and joined to the string point by the string's stiffness);
- the nut (about its Ø3 pivot);
- the sear (about its pivot).

Contacts are one-sided springs: string on the nut horn, nut on the sear (the catch, then the rim), and the two open
stops (linear stop springs at their contact arms). The time step is converged: 1e-7 and 5e-8 s agree to 0.1 %.

The kinematics come from the latch outlines (docs/trig_stops/geom_tables.py):
- the string clears the horn at 31.5° of nut travel, after 6.81 mm of string travel;
- the sear opens by 31.1° at 20° of nut travel, and its ratio peaks at 3.7°/° between 3 and 6°;
- the nut-stop contact arm is 6.46 mm, the sear-stop arm 5.33 mm.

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

**Impact energy and peak force per stop, hard pin (TRIG-HW's 1.5e7 N/m), envelope over the bolts and contact
damping ζ 0 / 0.05** (`simulated`):

| F0 | Nut E (J) | Nut F (N) | Sear E (J) | Sear F (N) | String clears the horn |
|---|---|---|---|---|---|
| 331 N | 0.034-0.124 | 1.0-1.9 k | 0.069-0.103 | 1.4-1.7 k | 1.4-1.7 ms |
| 408 N | 0.042-0.127 | 1.1-1.9 k | 0.117-0.163 | 1.9-2.2 k | 1.2-1.5 ms |
| 600 N | 0.088-0.290 | 1.6-2.9 k | 0.271-0.326 | 2.8-3.1 k | 0.7-1.1 ms |
| rigid-string bound (strap rig), 331 / 408 / 600 | 0.35 / 0.45 / 0.74 | up to 4.7 k | 0.27 / 0.34 / 0.49 | up to 3.8 k | 0.5-0.7 ms |

- The sear always hits first (0.4-1.0 ms), then the nut (1.0-2.3 ms).
- The nut's energy scatters (0.01-0.29 J) because the slack string strikes the horn again. The sear's hardly scatters.

**Sensitivity** (one input at a time, 154 gr, hard stop):

| Change | Sear E at 331 N | Sear E at 600 N | Verdict |
|---|---|---|---|
| EA 300 → 160 kN | +48 % | +24 % | carried into the design energies |
| I_sear ±20 % | −12 / +4 % | ±2 % | negligible, checked |
| I_nut −5 % | +1 % | +1 % | negligible, checked |
| string mass +30 % | −6 % | 0 % | negligible, checked |

The nut's energy moves more, between 0.04 and 0.22 J, through the restrike timing. The design value covers the
envelope.

**Stop stiffness sweep** (1e5 to 5e7 N/m): the peak force is √(2Ek) to within 1 %. The stop hits come after the
string has left and the sear has lifted off, so each impact is one body on one spring, and the energy method sizes
the stops. Example: the sear at 331 N gives 117 / 434 / 1407 / 3167 N at 1e5 / 1e6 / 1e7 / 5e7 N/m.

**Design energies** (bow envelope x the EA 160 kN factor): nut 0.158 / 0.161 / 0.290 J and sear 0.152 / 0.242 /
0.402 J at 331 / 408 / 600 N.

## 2. Stop designs compared (docs/trig_stops/stop_designs.py, stop_designs.json)
Pin model as TRIG-HW §5: nut stop span ±4 with the nut's 6.625 width loading it, sear stop span ±6 with the sear's
10.5. Polymer sleeves use a Winkler-layer law, F = C δ^1.5, in series with pin bending.

Fatigue limit for a hardened dowel at R 0: σmax ≤ 743 MPa (Goodman with Se 520, Rm 1300, `assumed`). Shot count
1e4-1e5 (DESIGN_LOCK limb target 1e5; Gabriel "tens of thousands").

| Design | 331 N nut / sear: F (N), pin σ (MPa) | 600 N nut / sear | Fatigue at the real load | Sleeve worn or left out | Fits today's layout |
|---|---|---|---|---|---|
| A. Today: hard Ø2 h6 dowel | 2495, 3723 / 1397, 3001 | 3388, 5055 / 2275, 4889 | breaks on the first shot (static over Rm) | n/a | yes (51.61° / −34.69°) |
| B. Hard Ø4 dowel, moved | 7173, 1338 / 5068, 1361 | 9834, 1834 / 8297, 2228 | fails; nut contact 5.3 GPa | n/a | not checked (fails anyway) |
| C. TPU 95A sleeve OD 7 on a Ø3 dowel | 494, 218 / 572, 364 (strain 0.40 / 0.32) | 712, 315 / 1022, 651 (strain 0.51 / 0.47) | pin passes (margin 1.5-3.4); TPU at the 0.40 long-life strain (band 0.27-0.47 over E 40-90 MPa) | bare Ø3 pin 1.9-2.5 GPa: breaks, so the sleeve is a safety part | **no** (fit scan, §3) |
| C3. TPU 95A OD 5 on the stock Ø2 dowel | 508, 759 / 553, 1189 | 731, 1090 / 974, 2094 | pin fails at the sear (1189 > 743); nut 759 just over | bare Ø2 as in A | no (the sleeve meets the sear sweep at the nut stop) |
| D. TPU 85A OD 7 on Ø3 | 349, 154 / 407, 259 (strain 0.56 / 0.46) | strain 0.72 / 0.68 | TPU strain over 0.40 | as C | no |
| E. POM sleeve OD 7 on Ø3 | 2119, 937 / 2000, 1273 | 3025, 1337 / 3431, 2184 | POM crushes (107-191 MPa against about 100) | as C | no |

- **Rebound:** TPU gives back about 25 % of the impact energy (restitution about 0.5, `assumed`), so up to 0.04 J at the
  real load; POM gives back about 50 %, steel more. Sear friction on the rim takes only about 0.02 J out between 51°
  and 20° (`assumed`). A nut that bounces back past about 20° meets the sear's cam, and the sear spring can close it
  with no string in it. Today's steel pins bounce more than TPU would. The bench check is in §4.
- **Static angles:** design A keeps TRIG-HW's 51.61° and −34.69°. Any sleeved stop has to give the nut 40-50° with the
  sleeve and at most 58° on the bare pin (the sear rides the rim up to 60°), and the sear about −34.7° with the
  sleeve. Those were the scan's targets; no centre meets them yet.

## 3. Where a sleeved stop could go (docs/trig_stops/fit_scan.py, stop_search.py)
- The scan scored every pin centre by the worse of two things: plate wall minus 1.5 mm, and sleeve clearance minus
  0.2 mm to the sweeps of the other parts. 1.5 mm is TRIG-HW's own rule for frame pins; a soft stop puts at most about
  1 kN into six plates, about 24 MPa of tear-out at a 1.5 mm wall.
- **Nut:** 685-696 centres were scanned for each sleeve size. Every one touches the sear's sweep (0.0 mm). The best
  plate wall was 0.41 mm.
- **Sear:** 454-462 centres were scanned. Every one touches the trigger's sweep (0.0 mm). The best wall was 1.36 mm, at
  B(−205.25, 9.75).
- With the strict 2.0 mm wall rule (stop_search.py) there were no candidates either.
- **Lead found after the scan (nut):** a Ø3 dowel with a TPU sleeve OD 6 at **B(−191.8, 22.4)**, 2.34 mm from
  today's nut-stop pin.
  - Angles: the nut touches the sleeve at 45.2° and the bare pin at 56.6°. That is past the 31.5° string clearance,
    with the sear still on the rim (which it rides to 60°).
  - Sleeve clearances: sear sweep (to −46°) 0.52, Tensioner 7.35, midarm 10.41, trigger 16.1 mm.
  - What is missing: plate material. The plates' top edge there is at z 23.0. A Ø3 hole with 1.5 mm walls needs the
    edge at z 25.4, so all three plates on each side would need a local boss 2.4 mm higher between x −194.8 and
    −188.8. TRIG-HW §3 names a carriage slot in this area, so the boss has to be checked against the carriage's
    path. The carriage is not in the envelope snapshot these scans read.
  - TPU strain with OD 6: 0.49 at 331 N (band 0.41-0.57) and 0.62 at 600 N, over the 0.40 / 0.60 limits. OD 7 at
    B ≈ (−192.2, 22.8) (position estimated, not scanned) would bring it to 0.40 / 0.51 but needs about 0.5 mm more boss.
- The fit scan's best sear centre, B(−205.25, 9.75), is not a real candidate: its sleeve touches the closed sear at
  −3.3°. The scan's "near" filter has to be followed by a first-contact check from the closed pose.

## 4. Bench sheet (docs/trigger_hw/bench_sheet.md §4, corrected)
- With the hard Ø2 pins, the model gives the following on the nut-stop pin (`simulated`):
  - 100 N, released like the bow: 0.015 J, 761 N, 1.1 GPa.
  - 100 N, released from a ratchet strap (rigid-string case): 0.10 J, 2.0 kN, 3.0 GPa.
  - 517 N from a strap: 0.65 J on the nut and 0.45 J on the sear.
- So the stepped 100 → 300 → 517 N plan is withdrawn while the hard pins are fitted. Hold-only tests stay, and the
  strap is let off to zero before any trigger pull.
- With soft stops fitted, a release is allowed only when the rig's stored energy, F x stretch / 2, is at most 0.25 J.
  That is a stretch of 0.97 mm at 517 N, or 1.67 mm at 300 N, so the 517 N releases need a steel cable and a
  turnbuckle, not a strap. Check that the nut stays open on its stop after every release.

## Decisions
1. **String model.** I used the bow body (82.6 g referred mass, string stiffness 330 N/mm). Alternatives:
   TRIG-HW's rigid string (full F0 until the string clears), or the string's stretch alone. BAL-03 shows the string
   going slack within 0.7-1.1 mm and being pulled tight again after 1.4-3 ms, which the bow body reproduces. The rigid
   string is kept as the bound for a strap rig.
2. **Design energies** are the envelope over the bolts (0 / 154 / 400 gr) and contact damping (ζ 0 / 0.05), times the
   EA 160 kN factor (1.48 sear and 1.27 nut at 331 N; 1.23 sear at 600 N). Friction is left out, so they are upper
   bounds. The rigid bound is not used for the bow, since BAL-03 rules it out there; it is used for the bench rig.
3. **Fit scan walls at 1.5 mm,** not 2.0: TRIG-HW's rule for frame pins, with tear-out checked at about 24 MPa.
   Still nothing fits.
4. **No recommendation yet.** I did not shrink the task. The handover is the normal `continue`: design C is the
   physics answer, and placing it needs a layout change on parts that are not frozen.
5. **Bench sheet corrected now** (§4), because the old plan would load a hardened Ø2 pin to about 3 GPa at 100 N.

## Next steps (session 2)
Done: the release model, the design comparison, the fit scan, the bench sheet. Left: a stop design that fits, its
static angles, and the CAD steps.
1. **Sear stop, which carries the most energy.** Find out which trigger feature clashes at B(−205.25, 9.75). Run
   `python docs/trig_stops/fit_scan.py` and look at clearance by trigger angle: the sear only needs its stop once the
   trigger is past the break, but a fixed pin has to clear every trigger pose. Options, in order of disturbance:
   - (a) a TPU 95A pad in a pocket in the sear's upper flank, flush with today's outline, with a Ø3 pin moved 0.5 mm
     out along the contact normal from B(−200.05, 14.44). Sear outline, Gabriel's own part, nothing frozen. Check the
     sear stress at the pocket (SEAR-7075's FE key 1bed47fb85d23aa3 is the base mesh).
   - (b) a relief in the trigger halves (7075, his part, ≥ R1.1 corners) to clear an OD 7 sleeve.
   Size the pad with `stop_designs.solve_sleeve`: the Winkler law applies with the pad thickness as the wall.
2. **Nut stop.** Start from the lead in §3: Ø3 dowel + TPU OD 7 near B(−192.2, 22.8) (estimate: scan it), with a plate boss up to
   z ≈ 25.9.
   - Check the boss against the carriage (PlateSliderV3) and the string's path while cocking. The CAD has them: read
     their sweep from SolidWorks or a fresh envelope export.
   - If the boss collides, try a sear edge trim, or the OD 6 sleeve with TPU 95A at the stiff end of its band.
   - Then rerun TRIG-HW's capture rows at the new 45° open angle (`docs/trigger_hw/hw_twin.py`; TRIG-HW §3 reran
     them at 51.3 and 51.9). A smaller open angle can change how the string enters the nut when cocking.
   - Add a first-contact-from-closed check to fit_scan.py before trusting any "best" centre.
3. Rerun `python docs/trig_stops/release_model.py` (about 2 min). For each chosen sleeve, run
   `release_model.run(..., stop_curve=...)` with its F(δ) law to confirm the energy method, and add the nut-rebound
   check (does the nut come back under 20°).
4. Write the recommended design as CAD steps (hole positions, sizes, sleeve drawing for printing) in this file.

## Reproduce
```
python docs/trig_stops/geom_tables.py      # kinematics tables (seconds)
python docs/trig_stops/release_model.py    # cases, sensitivity, stiffness sweep (about 2 min)
python docs/trig_stops/stop_designs.py     # design comparison (seconds)
python docs/trig_stops/fit_scan.py         # sleeve placement scan (about 3 min)
```
The BAL-03 inputs (Tp 178.5 N, ex 0.927, k 192.1 N/mm, mu 82.6 g, string term 2.02 g, the follow fit) come from
p2_pick's family solved at the nut kink 3.5236 (`px2_twin.sims.shot_dynamics` family_setup + simulate, 1 µs
records, scratch probes not committed).
