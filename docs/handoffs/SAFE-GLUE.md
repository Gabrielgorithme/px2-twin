# SAFE-GLUE handoff: glued sleeves on a Ø2 pin, checked and not taken (2026-12-15)

**In plain words.** Gabriel asked for the glued safety bolt "if there's no downsides". There is one. Most checks pass,
and several improve on the tapped bolt:
- the fit (a Ø2.05 drill fixes a small bore);
- the 9 N click;
- pushing hard against either stop (the sleeve itself takes that push, not the glue);
- the neck and the sleeve bending with a Ø2 hardened core;
- the stops, the neck clearance in the trigger slots, and the detent.

The problem is the moment the bolt **snaps into its Fire stop**. After the detent pops, the thumb carries the bolt
3 mm and it hits TriggerRight. At that hit, only the glue line on the end sleeve S3 stops the rest of the bolt: the pin
and the other three sleeves. That impact is short, but it comes back every time he switches to Fire. By the project's
own glue allowable (TRIG-GLUE), it is too much for the joint at a normal thumb speed. Snapping into Safe has the same
problem on the other three sleeves' glue.

If the joint lets go, nothing dangerous happens. The bolt can still be pushed to Safe and still blocks the trigger.
It just no longer goes to Fire until it is re-glued. So the risk is a nuisance, not a hazard. But it is a downside
that the tapped bolt doesn't have, because a thread carries that impact easily. As the spec says for a failed check,
**SAFE-SOURCE's tapped design is kept**. Nothing was changed in the CAD, the twin, the shopping list or the Excel file.

Labels:
- Geometry: design values (SAFE-NEW outlines, as in the CAD).
- Break angle: `simulated` (hw_twin, via SAFE-NEW).
- Everything else is `assumed`: stresses, impact forces (a 1-D model), adhesive strengths (data-sheet minima read in
  search snippets), tolerances and thumb speed.
- Nothing is measured.

Script: `docs/safe_glue/safe_glue.py` → `docs/safe_glue/safe_glue.json`. It reuses SAFE-SOURCE's beam and stop
model and SAFE-NEW's geometry and detent model.

## The checks (spec items 1-5)

| # | Check | Glued on Ø2 | Tapped (SAFE-SOURCE) | Verdict |
|---|---|---|---|---|
| 1 | Fit and bond gap | Tube bore 1.92-2.08 (E235+C ±0.08, assumed). Against an m6 pin (2.002-2.008) that gives −0.088 to +0.078 diametral. If the pin doesn't enter, run a Ø2.05 drill (the M2.5 tap drill) through the sleeve by hand: the gap becomes 0.04-0.11, inside 648's 0.15 | n/a | pass |
| 2a | 9 N click, bond | S3 bond 9 N: margin 6.4 (641), 25 (648), 14 (TRIG-GLUE 2.4 MPa fatigue), 4.9 (648 shear-lag peak) | thread | pass |
| 2b | ≥ 100 N finger pushing into either stop | 0 N on the bond. At Safe over-push, S0→S1→S2 butt end to end onto TriggerRight; at the Fire stop, S3's own face lands on TriggerRight | thread | pass |
| 2c | **Snap into the Fire stop** (bolt and thumb at v when S3 lands) | Force through S3's bond: **102 / 171 / 341 N at v 0.3 / 0.5 / 1.0 m/s**. S3 bond capacity 128 N on the TRIG-GLUE fatigue allowable (margin **1.25 / 0.75 / 0.37**); 648 derated, repeated: 223 N (2.2 / 1.31 / 0.65); 641: 58 N (0.57 / 0.34 / 0.17); 648 shear-lag peak: 44 N (0.43 / 0.26 / 0.13) | same impact as 50-100 MPa tension pulses in the M2.5 neck: within a rolled thread's endurance (below) | **fails at v ≥ 0.37 m/s** (TRIG-GLUE allowable) |
| 2d | Snap into the Safe over-push stop | S0-S2 stop on their faces. The core and S3 decelerate through the S0-S2 bonds: 107 / 179 / 358 N; TRIG-GLUE margin 1.62 / 0.97 / 0.48 | thread | fails at v ≥ 0.48 m/s |
| 2e | 100 N on a Ø≤2 punch pushed onto the recessed core (abuse, once) | 648: margin 4.5 (−y end, S3) / 6.0 (+y end); 641: 1.16 / 1.57 | n/a | pass (648) |
| 3 | 150 N yank in Safe, S2 bending (with the core) | **275 / 165 / 296 MPa** (plate mid-layers / hole edges / no −y prop), against Re 384 | 302 / 181 / 324 | improves (−9 %) |
| 3 | 150 N yank, neck | **125 MPa** (prop model); with Kt 1.55, 194 against hardened Rp0.2 ≥ 1000 (assumed): margin 5.1 | 133 MPa against A2 210: 1.58 | improves |
| 3 | Plates and TriggerLeft bearing | MidPlateV2 133.8 / 107.0 MPa; TriggerLeft 73.5 | 133.9 / 107.1; 73.5 | unchanged |
| 3 | Peel at S2's inner end (the neck moment passes into the sleeve) | 150 N yank: M 98.5 N·mm → peak radial glue stress **49 MPa** over 1.4 mm (Hetenyi; the prop model); 45 N cap: 15 MPa. 648 tensile is about 20 (assumed), so the first 1-1.5 mm can crack. The core then bears on the bore and S2's remaining 5 mm of bond carries its axial job | thread flanks | minor downside, not safety-critical |
| 4 | Safe stop and margin to the break | outer shape unchanged: 0.853° at OD 4.000, 0.645° at 3.980 (same as SAFE-SOURCE) | same | unchanged |
| 4 | Neck in the 3.00 slots, whole travel −1.6…22.6° | **0.445 mm** least gap (Ø2 neck, core 0.055 off centre in the glue gap) | 0.25 | improves |
| 4 | Lever sweep, detent | outer shape and grooves unchanged: 5.03 mm; push 9.0 N | same | unchanged |
| 5 | Mass | 2.31 g (chamfers ignored) | 2.42 g | |

**How the snap load arises** (`stop_impact`):
- The model is a 1-D chain: the core as an elastic bar, the sleeves bonded rigidly to it, and the stopped sleeve held
  against a rigid stop.
- TriggerRight's contact is about 6× stiffer than the core over that length, so a rigid stop is a fair bound.
- Converged: 163 / 176 / 171 / 176 N at 0.5 m/s for 32 / 63 / 125 / 249 nodes.
- For scale, the bare core alone gives ρcAv = 63 N at 0.5 m/s. The bonded sleeves add impedance.
- The pulse lasts tens of microseconds, and adhesives are stronger at that rate. That is not counted, so the stated
  margins are on the safe side.

**Thumb speed (assumed).** The thumb pushes about 9 N until the detent pops, then carries the bolt 3 mm. With 30-50 g
of effective thumb mass, that is 1.0-1.3 m/s if the force stayed on. Muscle slows as it speeds up, and the fingertip
pad gives, so the table spans 0.3-1.0 m/s. The joint fails on the project's allowable from 0.37 m/s. Even the most
favourable reading, 648 with its average shear and a 1e4-cycle knock-down, fails above 0.65 m/s.

**Sensitivity (rule 2).**
- The snap force scales linearly with v.
- The allowable spans about 10× between readings: 641 to 648, average to shear-lag peak, TRIG-GLUE's fatigue value.
- Both move the result by far more than 5 %. No reading passes across the whole speed range, and the project's audited
  allowable fails from 0.37 m/s, inside the likely range.
- Negligible, checked:
  - glue gap (factor 0.6 assumed; even 1.0 leaves 648 repeated at 0.65 m/s → margin 0.65 × 1.67 = 1.09, and the
    TRIG-GLUE reading is gap-independent);
  - bond length (+0.5 mm on S3 with a flush core: +6 %).

**The tapped bolt under the same snap.** The same 170-340 N passes through the M2.5 neck as tension: 50-100 MPa on
A_s 3.39 mm², pulsating, so an amplitude of 25-50 MPa. The thread endurance of a rolled M2.5 in 8.8 is about
0.85·(150/d + 45) ≈ 89 MPa amplitude (VDI 2230 form, assumed). A2 is lower, roughly half.
- 8.8 passes with margin.
- A2 is about 0.9-1.8 at 1.0 m/s.
- SAFE-SOURCE's list line allows "A2 or 8.8": see ideas.
- The threads in S3 (shear area about 40 mm²) are far from this load.

## Decisions

1. **The tapped design (SAFE-SOURCE) is kept; the glued bolt is not applied.**
   - Alternatives:
     - (a) Apply the glue design anyway with 648. Rejected: it fails the impact check at a normal thumb speed on the
       project's audited glue allowable. Gabriel asked for the glue only "if there's no downsides", and the spec says
       to keep the tapped design when a check fails.
     - (b) A hybrid, with only S3 tapped. Not possible: one core cannot be both a Ø2 pin and an M2.5 rod.
     - (c) Press-fitting S3. Not garage work: it needs ±0.01 on the bore.
   - Why: the downside is real but not dangerous. A failed joint leaves the bolt stuck in Safe, and the trigger stays
     blocked.
   - Gabriel can still choose the glue knowing this: use 648, not 641, and re-glue if the bolt stops reaching Fire.
     The assembly steps for that case are below. No CAD, twin, shopping-list or Excel change was made.
2. **The bond load cases include the stop impact, not only static pushes.**
   - The spec asked for static finger force on the stops. Those load the bond with zero, because the pushed sleeve is
     the one that lands.
   - The real bond load at a stop is the deceleration of the rest of the bolt, which comes back on every switch to
     Fire. Leaving it out would have passed the design on a load case that never loads the glue.
3. **The project's audited adhesive allowable (TRIG-GLUE: 8.1 MPa static, 2.4 MPa fatigue) is the verdict reading.**
   - Rejected alternative: my own 648 derating (25 × 0.7 × 0.8 × 0.6 = 8.4 MPa static, 4.2 repeated). It is shown
     beside the audited value but not used for the verdict, because docs/established/TRIG-GLUE.md is the audited value.
   - The shear-lag peak is shown as the brittle bound.
4. **641 vs 648 (spec, queue review).**
   - 641 fails the snap at every speed (0.17-0.57), so a glued bolt would need 648 back on the list.
   - Moot, because the glue is not applied. C01 (641) and the list are unchanged.

## If Gabriel chooses the glue anyway (not applied; for reference)

- **Core.** Ø2 dowels stop at 20-25 long (ISO 8734 / DIN 6325 tables, Ganter's Ø2 rows end at 20), so P11 is too
  short.
  - Use a Ø2 ejector pin x 100 (ISO 8694 / DIN 1530, 1.2344 nitrided, g6) or an HSS round blank Ø2 x 100 (h6).
  - Cut it to 31.0 with an abrasive disc and break the edges. One piece makes three bolts.
  - Price not read.
- **Fit.** Try the pin in each sleeve. If it does not enter, run a Ø2.05 drill through.
- **Glue.** Clean with acetone. Use Loctite 648 (≥ 25 N/mm², gap ≤ 0.15).
- **Jig.** Lay the sleeves on the pin in a 90° V-groove (a chamfer mill in scrap on his CNC).
  - The V lines up the sleeve outsides rather than the pin, so the plate holes (Ø4 H7, 0-0.032 play) still pass the
    whole stack.
  - Push S0-S1-S2 end to end against a stop.
  - Set S3 11.10 from S2 with a milled spacer, checked with calipers.
- **Cure.** Handle after about 1 h, full strength after 24 h. A stainless or nitrided pin is a passive surface: give
  it 72 h, or use activator 7649.
- **Taking it apart.** Off the crossbow (no 7075 nearby), heat the bolt to about 250 °C with a heat gun and push the
  sleeves off.

## Labels and sources (all `assumed` unless stated)

- Loctite 648 ≥ 25 N/mm² (Henkel TDS 2016, ISO 10123, search snippet); gap ≤ 0.15 mm (retailer listing).
- Loctite 641 ≥ 6.5 N/mm² (Henkel TDS 2004, LMS minimum, search snippet).
- EN 10305-1 +C ±0.08 on OD and ID, remembered and not read. The verdict does not depend on it.
- Tube Re 384 and the A2 / hardened core strengths: as in SAFE-SOURCE, or a stated lower bound.
- TRIG-GLUE allowables: audited (docs/established/TRIG-GLUE.md).
