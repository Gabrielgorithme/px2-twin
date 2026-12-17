# SEAR-7075C: can the sear be all 7075-T6? Four stop routes checked (study, 2026-12-17)

Study only: no CAD, no part, no limit and no test changed. The nut is untouched (it enters only through its fixed
latch loads and its own stop). SEAR-7075, SEAR-7075B and SEAR-CHK files are untouched; everything new is in
`docs/sear_7075c/`.

## Plain answer (for Gabriel)

**Only R3 (Gemini's trigger-pocket stop) lets an all-7075-T6 sear pass, and only on paper so far.** Its stop
catches the sear's steel bush on a 3.2 mm TPU liner carried by a new hook on the trigger. That puts the stop force
where 77 % of the 7075 sear's inertia already is (the steel bush, needles and axle in the cheeks), so the 7075 holes
see small loads. On the sear side every stop row passes: TPU strain 0.39 / 0.47 against 0.40 / 0.60, needles s0 ≥ 2.6,
axle 617 / 829 MPa against 700 / 1200, 7075 lug u 0.44, lock pin u 0.18, 0.205 mm sweep clearance. The latch side of
today's SEAR-BUSH cheeks in 7075 (route independent): S9 374 MPa (u 0.81, was SEAR-7075B's fail), F3 313 MPa
(u 0.85), and two rows **at the line**: the pivot-bore S12 upper bound 456-463 MPa against the 460 minimum
(u 0.99-1.01; 0.92 against the typical 503), and the trigger creep window, 3.97° against 4.0° once the rest is moved
0.04° to hold the 15 N pull floor.

What R3 still needs before it is real: the trigger hook drawn and FE'd (only a hand value now: 251 MPa, u 0.55), a
bench check of the drag pulse it puts on the finger (19-51 N for 1-2 ms, estimate), a bare Ø3 close-stop dowel at
B(−202.0, 14.0) in place of the deleted sleeve, and a 3D check of S12 for today's sear (the 2D load-ratio estimate gives
only 321 MPa; the 456-463 is SEAR-7075B's bound scaled).

**R1 (inverted stop), R2 (refinement suite) and R4 (your thin sleeve) fail in 7075** for the same reason: they stop the
centre plate, which holds 9 % of the inertia, so the Ø1.5 lock pin must hand 0.69-0.91 of the stop torque on to the
cheeks, and its 7075 hole edge fails 25 000 cycles (u 1.03-2.42) on every accepted reel. R2 also needs a reel cap at
63 MPa for its tooth. R4 also needs Ø9 grommet bores that break out of the frame plates. A thin sleeve on its own would
push 2.0-3.3 kN into the sear: any rubber stop needs about 3 mm of TPU somewhere.

**Fallback if the hook cannot be packaged:** none worth having in all-7075. The lightest mixed option, steel cheeks with a
7075 centre plate, passes only with the reels capped at 59.8 MPa, for 2.45 g. I would keep today's steel sear instead.

## One-page comparison (7075-T6 sear plates; hardened stock pins, dowels, bush and needles kept)

| Row (408 N floor / stiff reel; 600 N in brackets) | Today (steel) | R1 inverted stop | R2 refinement suite | **R3 trigger pocket** | R4 thin sleeve |
|---|---|---|---|---|---|
| Where the stop force enters | centre tooth | centre pad | centre tooth T1 | **bush (cheeks)** | centre tooth |
| TPU strain, limit 0.40 (0.60) | 0.36 (0.46) | 0.40 / 0.25 (0.51) | 0.36 (0.46) | **0.39 / 0.26 (0.47)** | grommet 0.40 by sizing |
| Stop force N | TRIG-STOPS2 | 760 / 1236 (971 / 1578) | 686 / 1053 (893 / 1412) | **499 / 736 (669 / 988)** | ≤ 667 allowed |
| Stop part in 7075, u | — | cap ok | T1 0.89 / 1.36 (0.93 / 1.47) | **no 7075 stop part; lug 0.44** | T1 as R2 |
| Lock-pin hole edge 25k, u (7075) | — | **1.49 / 2.42** | **1.03 / 1.58** | **0.18** | ≈ 1.0 at its cap |
| Pins (dowel / axle), u | — | dowel 0.93 | dowel 0.80 | **axle 0.88 / 0.69 (static)**; needles s0 2.6 | as R2 |
| Deepest angle, margin to the leg reach | 7.6° | not swept | 7.6° (600) | **6.0° (600 floor)** | — |
| Clearance sweep | 0.2 | pocket fits, 0.07 (hand) | TRIG-STOPS2 0.2 | **0.205 mm** | plates break out 1.09 mm |
| Latch S9 / S12 / F3 at 600 N (7075, today's cheeks) | steel | 374 / 456-463 / 313 MPa: u 0.81 / **0.99-1.01** / 0.85 (same for every route) | ← | ← | ← |
| Creep / floor (window 4.0°, 15 N) | 3.80° / 15.2 N | 3.97° at 15.0 N (rest +0.04°), same for every route | ← | ← | ← |
| New loads on other parts | — | none | none | **trigger hook 988 N, pivot pin +988 N, finger drag 19-51 N** | six frame plates bored Ø9 |
| Verdict in 7075 | — | **fail** | **fail** | **pass on paper (2 rows at the line)** | **fail** |

Units: MPa against Rp0.2 min 460 (static), 369.8 (25k, R0), 334 (50k); TPU limits 0.40 / 0.60. Labels in the line below.

Labels: energies `simulated` (TRIG-STOPS2's release model) with an `assumed` inertia scaling; TPU law, reel window,
every allowable, Kt 3 and the fretting factor `assumed`; stop forces and strains are hand values on simulated energies
(2D, frame B); the cheek stresses are `simulated` (CalculiX 2D slabs, converged, calibrated on SEAR-7075's 3D run);
tooth stresses are SEAR-CHK's FE (`simulated`) scaled by force (linear). Nothing is `measured`.

## Outline pictures

`docs/sear_7075c/outlines.png`: each route's sear (colour) over today's (grey dashed). R3 is drawn in frame B with the
trigger hook and its liner, the sear at first contact (−34°) and latched (ghost). The R1 pocket and the R4 grommet are
schematic (sizes from `routes.json`).

## What sets the answer (three facts that hold for every route)

1. **A 7075 sear is mostly steel in inertia.** With 7075 plates the sear's inertia is 3.30e-7 kg·m² (today's 4140 sear
   4.68e-7), and 77 % of it is the steel stock parts: the DIN 179 bush and needles alone are 56 %, the bush assembly
   (with axle and washers) 69 %, and all of it sits in the cheeks. The centre plate is 9.4 % (`routes.json` inertia;
   CAD masses from SEAR-CHK). So the stop energy is TRIG-STOPS2's again: 0.247 J at 408 N, 0.403 J at 600 N
   (×1.004 for the inertia).
2. **Where the stop force enters decides the 7075 hole loads.** A stop on the centre band (today's tooth, R1's pad, R2,
   R4) decelerates a plate that holds 9 % of the inertia: the lock pin must hand about 0.69 (R2/R4) to 0.91 (R1) of the
   stop torque on to the cheeks. In 7075 that pressed Ø1.5 pin's hole edge (net section × Kt 3 × fretting 1.5,
   SEAR-7075's rule) fails at 25 000 cycles on every accepted reel. A stop on the bush (R3) puts the force where the
   inertia already is: the axle carries 0.44 of it, the cheek lugs 0.31, the lock pin 0.02.
3. **Any rubber stop obeys one trade.** For a pad, sleeve or grommet whose stiffness goes as E_c / t, the force on the
   stiffest accepted reel times the strain on the softest is fixed: F_stiff × ε_floor = 2 U √(143.5/54.3) / t. With
   U = 0.247 J, holding ε ≤ 0.40 on the 54.3 MPa reel and the force under what a 7075 part can take (~670-770 N at
   408 N for today's tooth and lock pin) needs about 2.6-3.0 mm of TPU. A thin (0.6-1.0 mm) sleeve on a rigid pin would push
   2.0-3.3 kN into the sear; that is why Gabriel's thin sleeve needs the cushioning moved somewhere else (R4), and why R3's
   liner is 3.2 mm.

## Common rows: the latch side (no stop route touches it)

Since SEAR-BUSH both latch pins (nose dowel, roller axle) sit in the cheeks, so the latch's 600 N closes in each
cheek's plane. These rows are the same for every stop route (`latch_rows.json`; CalculiX 2D plane-stress slabs of one
cheek, two densities each, `cheek_fe.json`; `simulated`, calibrated on SEAR-7075's 3D run):

| Row (7075, 600 N µ 0.30, +3 % TRIG-03 envelope) | +y cheek | −y cheek (with step) | Limit | Verdict |
|---|---|---|---|---|
| S9 upper cheek (was SEAR-7075B's 486 MPa fail) | **374.4 MPa** | 359.4 | 460 (typ 503) | pass, u 0.81 / 0.78 |
| S12 pivot bore, SEAR-7075B's 473.5 upper bound × 2D bore ratio | **455.8** | **463.0** | 460 | **at the line**, u 0.99 / 1.01 (0.91 / 0.92 of 503) |
| S12 by the cheek's bore load (637 / 939 N vs CAD-D2) | ≈ 321 | | 460 | pass, u 0.70 (estimate) |
| F3 nose-dowel hole edge, 25k | 312.6 | 312.7 | 369.8 | pass, u 0.85 |
| Creep (517 N µ 0.30), SEAR-BUSH worst build + 7075 shift × compliance | 3.929° | 3.930° | 4.0° | pass |
| Pull floor | 14.77 N | 14.77 N | 15.0 N | fail by 0.23 N, unless the rest moves |
| After a 0.04° rest shift (TRIG-HOLD trade) | 3.968° at 15.0 N | 3.970° at 15.0 N | 4.0° / 15 N | pass, **0.03° margin** |

- Calibration: the CAD-D2 slab with SEAR-7075's loads peaks at B(−197.15, 13.21), the 3D peak's spot (−197.1, 13.2), at
  467.7 against 472.2 MPa (factor 1.0096).
- Convergence (h 0.10 → 0.05 mm at the peaks): S12, F3 and the lug and lock holes within 0.2 % (lock hole 2.1 %). S9
  rises 5.3-5.6 % in every geometry alike: it sits on a faceted R1.05 fillet (9° per facet). So S9 uses the ratio to
  CAD-D2 at equal density: 0.7677 / 0.7697 at the two densities (+y), 0.7371 / 0.7389 (−y), i.e. converged to 0.3 %.
- Why S9 dropped 23 %: SEAR-BUSH moved the axle into the cheeks, so the latch load now closes through the cheek between
  the nose dowel and the axle, not round the head.
- A head grown 1.0 mm outward (variant "deep") was also run: its outline leaves a sharp re-entrant corner where the
  grown band meets the old fillet (raw S9 peak 921 → 1126 MPa, +22 % per halving, singular; 1171 MPa as the
  scaled row in `latch_rows.json`). Not judged; no route needs it
  (`latch_rows.json` S9_note). It would add 0.026° to the creep margin.
- S12 is the one latch row this study cannot close in 2D: the 3D bore peak comes from the pin's bending in the bore. A
  3D run of today's sear in 7075 is the next check (ideas).

## R1, inverted stop (Gemini #1): TPU pad under a 7075 cap in the centre band, bare Ø3 dowel. **Fails in 7075.**

Sizing (`routes.json` R1, hand on simulated energies): a uniform pad under a rigid cradle cap is the most efficient
rubber layout (linear spring), so it is sized for its best case: pad 7.0 × 5.0 mm (35 mm²), **1.63 mm** of TPU, cap
with an R1.6 cradle on the dowel.

| Row | 408 N floor / stiff reel | 600 N floor / stiff | Limit | Verdict |
|---|---|---|---|---|
| TPU strain | **0.40** / 0.25 | 0.51 / 0.31 | 0.40 / 0.60 | pass (sized to it) |
| Stop force on the dowel | 760 / 1236 N | 971 / 1578 N | — | — |
| Bare Ø3 dowel bending (SEAR-CHK's rate 0.75 MPa/N) | 570 / 927 MPa | 728 / 1183 MPa | 992 (25k) / 1300 | pass, u 0.93 / 0.91 |
| 7075 cap thickness needed (beam on the pad) | 1.05 / 1.34 mm | 1.06 / 1.36 mm | — | 1.4 mm cap |
| Cradle bearing on the cap | 34 / 55 MPa | 43 / 70 MPa | 250 | pass |
| **Lock pin hand-over (0.906 of the torque to the cheek side), option A place** | **1405 / 2284 N** | 1794 / 2916 N | — | — |
| lock-pin hole edge, net × Kt 3 × fretting 1.5 (25k) | **551 / 895 MPa** | — | 369.8 | **fail, u 1.49 / 2.42** |
| lock-pin bearing per 1.75 mm cheek | 268 / 435 MPa | 342 / 556 MPa | 250 | **fail** |
| Space: pad + cap + 0.2 running clearance | 3.18 mm needed | | 3.25 mm freed (sleeve wall 1.75 + tooth 1.5) | fits, 0.07 to spare (hand, not swept) |

- **Clearance sweep:** the bare Ø3 dowel at design S's hole B(−202.50, 14.18) is first touched by today's sear only
  at **−53.0°** (swept, `bare_dowel_open_contact_deg`), so the cap and pad must stand where the sleeve wall and the
  tooth are now; their exact outline was not swept (the route fails on the hand-over first).
- **Why it fails:** the stop torque enters the centre plate (9.4 % of the inertia); 90.6 % must cross the Ø1.5 lock
  pin into the cheeks, bush and dowel. Passing it in 7075 fatigue needs 13.9 mm² of net section per cheek round the pin;
  option A has 5.74. A bigger pin needs walls the plates do not have there (SEAR-CHK: only 0.25 mm² of centres with
  1.5 mm walls).
- **To make R1 work** the pad would have to bear on the cheeks themselves (the full 10.5 width), which means cutting
  the pocket into the cheeks' head, the region that carries the latch (row S9 below). Not pursued.
- New loads: none outside the sear (the dowel is the stop dowel already in the plates).

## R2, refinement suite (Gemini #2): TRIG-STOPS2 sleeve, full-buttress tooth T1, reel cap T2, lock pin option A. **Fails in 7075.**

Strain, deepest angle and dowel are TRIG-STOPS2's (the 7075 energy is within 0.4 % of its own): 0.358 / 0.463 at
408 / 600 N on the floor reel, deepest −39.3 / −40.9° (9.2 / 7.6° to the leg reach), dowel 796 MPa at 408 N on the
stiff reel (992). Clearances: T1 is TRIG-STOPS2's own tooth outline, trimmed to 0.2 mm over the swing (TRIG-STOPS2
§3); option A's pin stays inside the plates (SEAR-CHK).

| Row (7075, `routes.json` R2) | 408 N floor / stiff | 600 N floor / stiff | Limit | Verdict |
|---|---|---|---|---|
| Stop force (CAD outline law at the 7075 energy) | 686 / 1053 N | 893 / 1412 N | — | — |
| Tooth as drawn (SEAR-CHK FE 0.578 MPa/N) | 397 / 609 MPa | 516 / 816 MPa | 369.8 / 460 | fail, u 1.07-1.77 |
| **Tooth T1 (full buttress, FE 0.4775 MPa/N)** | **327 / 503 MPa** | **426 / 674 MPa** | 369.8 / 460 | floor reel pass (u 0.89 / 0.93); stiff reel **fail** (u 1.36 / 1.47) |
| T1 with a reel cap (T2) | passes up to **63.3 MPa** | | | the accepted band would shrink to 54.3-63.3 MPa |
| **Lock pin at option A (1.414 N per N of stop force)** | **970 / 1489 N** | 1263 / 1996 N | — | — |
| lock-pin hole edge, net × Kt 3 × fretting 1.5 (25k) | **380 / 584 MPa** | — | 369.8 | **fail, u 1.03 / 1.58** |
| lock-pin bearing per cheek | 185 / 284 MPa | 241 / 380 MPa | 250 | fail on the stiff reel |
| Lock-pin wall (R11 ≥ 1.5) | 1.64 mm at option A | | 1.5 | pass |

- Even on the softest accepted reel, the lock-pin hole edge is 3 % over in fatigue; on any stiffer reel the tooth
  fails as well. No reel in the window passes both.
- New loads: none outside the sear.

## R3, trigger-pocket stop (Gemini #3): the bush caught by a TPU liner on the trigger. **Passes on the sear; the trigger hook is new and only hand-checked.**

Layout (`routes.json` R3; picture panel 3): the upper sear-stop sleeve is deleted. The trigger halves get a hook whose
inner face is an arc **R 24.96 about the trigger pivot**, lined with **3.2 mm of TPU** (same bench reels, 54.3-143.5
MPa) and backed by 3.0 mm of 7075; it spans −27.0…−0.5° in the trigger's rest frame (the contact angles for a trigger
at 3.2-8°, plus the contact half-width and 2°). The bush (Ø7 × 6.0, on its needles) meets the liner at **−34.0°**, as
today's head meets the sleeve. A force on an arc concentric with the trigger pivot passes through the pivot: no torque
on the trigger from the normal force.

| Row | 408 N floor / stiff | 600 N floor / stiff | Limit | Verdict |
|---|---|---|---|---|
| Liner strain (cylinder on a concave Winkler layer, R_eff 4.07) | **0.388** / 0.263 | **0.471** / 0.320 | 0.40 / 0.60 | pass, margin 3 % / 21 % |
| Stop force on the bush | 499 / 736 N | 669 / 988 N | — | — |
| Arm about the sear pivot | 10.0-10.2 mm (today's tooth 7.9) | | | |
| Deepest sear angle / margin to the leg reach (−48.5°) | −40.9 / 7.6° ; −38.7 / 9.8° | −42.5 / 6.0° ; −39.7 / 8.8° | ≥ 1° | pass |
| Needles (0.554 of F) s0 (SEAR-BUSH L2 rating) | 5.2 / 3.5 | 3.9 / 2.6 | ≥ 1 | pass |
| Ø2 axle (0.435 of F), SEAR-BUSH L2 model | 419 / 617 MPa | 561 / 829 MPa | 700 (25k) / 1200 | pass; with the latch cycle (561 MPa) each shot: Miner 0.30 (steel slope 0.085, assumed) |
| 7075 cheek lug ring (0.314 of F, both cheeks), net × Kt 3 × fretting | 101 / 149 MPa | 135 / 200 MPa | 334 (50k: two pulses a shot) / 460 | pass, u 0.44 / 0.43 |
| Lock pin, today's place (centre plate's own inertia only) | 110 / 164 N | 145 / 218 N | — | — |
| lock-pin hole edge, net × Kt 3 × fretting | 46 / 68 MPa | 60 / 91 MPa | 369.8 | pass, u 0.18 |
| Lock-pin wall | **1.55 mm** (no lobe step: the step existed only for the sleeve) | | 1.5 | pass |

**Clearance sweep** (2D, frame B, `routes.json` R3 clearance):
- the sear's plates (bush excluded) against the hook over the whole sear swing (+3.5…−48°) at every trigger angle
  (−0.8…19.9°): **0.205 mm** (rule 0.2: pass, at the line);
- the bush before contact: first touch at −34.0° by design (0.09 mm at −33.5°);
- the bush at the sear's open rest (−31.07°), trigger anywhere: 0.54 mm;
- the hook swept over the trigger's travel: nut sweep 2.12 mm, Tensioner 16.9, spring coil 15.4, leg sweep 9.9, pin C
  25.1. 'midarm' reads 0.0 but is not in this band: the sear's own bush and cheek lugs cross it on every shot. The
  trigger's stop bolt, spring and plunger sit at the trigger's pivot end, not swept here.
- **Close stop:** deleting the sleeve deletes the soft close stop it gave. A bare Ø3 dowel at **B(−202.0, 14.0)** (scan,
  `close_stop_dowel_candidate`) meets the uncut lobe at **+2.27°** closing, clears the opening swing to −49.4°, and keeps
  1.48 mm from the coil, leg sweep and Tensioner. Design S's own hole (−202.50, 14.18) gives no close contact up to +6°.

**New loads on other parts (labelled):**
- **Trigger halves (7075):** 499-988 N radial on the hook, through the trigger pivot. The hook's 7075 back, taken as the
  full 10.5 width × 3.0 mm with the force 4 mm off its centre (assumed section, hand): 187 MPa at 408 N stiff (u 0.51 of
  369.8), 251 MPa at 600 N stiff (u 0.55 of 460). The hook must join the trigger body away from the 2.94 mm neck at
  B(−200.09, −3.10), which already carries the latch. **No FE: the hook has no drawn outline yet.**
- **Trigger pivot pin (Ø3) and its plate holes:** up to 988 N more, radial, once a shot (today the pivot sees the
  latch block load, 428 N at 600 N). Double shear 70 MPa; bending with 3.2 mm of lever (assumed): 444 / 596 MPa at
  408 / 600 N stiff, against 992 / 1300 (hand).
- **Friction pulse on the trigger (estimate):** the bush rolls on its needles, so the tangential force is rolling
  resistance in the rubber, taken as 3-6 % of F (assumed). The bush slides toward larger angles about the trigger pivot,
  so the drag pushes the trigger **forward, against the finger**: 0.55-1.10 N·m at 408 N stiff (19-38 N at the finger's
  29 mm), up to 1.48 N·m (51 N) at 600 N, for the 1-2 ms of the stop. A bench check (finger feel, test 0c style) is
  the honest way to judge it.
- Sear spring, nut, nut stop (design F) and plates: unchanged. With the 7075 sear's inertia (3.30e-7) about
  TRIG-STOPS2's steel value (3.24e-7), the nut keeps TRIG-STOPS2's share of the energy (SEAR-7075B's N2 failure came
  from the old, lighter 7075 sear without the bush).
- Assumption: the trigger is between 3.2 and 8° while the sear stops (the stop comes about 2 ms after the break; a
  finger moves the trigger well under 1° in that time). A trigger already at full over-travel when the sear swings
  would meet the hook's end only partly; that case is not designed.

## R4, Gabriel's thin sleeve: 0.6 mm skin on the dowel, cushioning in TPU grommets in the frame plates. **Does not fit.**

`routes.json` R4 (hand, linear law): the sear keeps today's tooth (T1 shape) and the stop force still enters the
centre band, so the force it can take at 408 N on the stiffest reel is set by the lock pin at option A (**667 N**; the
T1 tooth would allow 774 N).

| Row | Value | Limit | Verdict |
|---|---|---|---|
| TPU wall needed in the grommets (ε ≤ 0.40 on 54.3, F ≤ 667 N on 143.5) | **3.01 mm** | — | — |
| Grommet bore in each of the six frame plates | **Ø9.0** | plate edge 3.42 mm from the dowel centre | **breaks out by 1.09 mm**; a 1.5 mm wall needs the plates grown 2.6 mm |
| Space for that growth | today's OD 6.5 sleeve keeps 0.20-0.24 mm to the Tensioner and coil (TRIG-STOPS2) | 0.2 | **no room** |
| Skin strain (conforming hollow, OD 4.2) | 0.15 stiff / 0.25 floor | 0.40 | pass |
| Lobe step with a 4.2 mm skin (estimate) | the step's arc moves out ~1.15 mm → lock-pin wall ~1.27 mm | 1.5 | still needs option A |
| A thin sleeve on a rigid pin instead (t 0.6-1.0, ε 0.40 on the floor reel) | 2.0-3.3 kN on the stiff reel | lock pin 667 N | fail |

- R4 changes six frame plates and still carries R2's lock-pin hand-over at its limit; not a route for a 7075 sear.

## Lightest fallback if R3's hook cannot be packaged: steel cheeks, 7075 centre plate (`routes.json` hybrid_fallback)

Today's stop (TRIG-STOPS2 sleeve), T1 full tooth, lock pin at option A; cheeks in Gabriel's steel, centre plate in
7075. Inertia 4.12e-7 kg·m² (energy ×1.069 on TRIG-STOPS2). The cheeks then carry the latch in steel (today's rows),
and the lock pin hands 1.45 N per N of stop force into steel cheeks:

| Row (408 N, 25k) | 54.3 MPa reel | 60 | 65 | 143.5 | Limit |
|---|---|---|---|---|---|
| T1 tooth in 7075, u (worst of 600 N static / 408 N fatigue) | 0.94 | 1.00 | 1.05 | 1.51 | 1.0 |
| Lock-pin hole edge in the 7075 centre plate, u | 0.55 | 0.57 | 0.59 | 0.84 | 1.0 |
| Lock-pin hole edge in a steel cheek, u | 0.55 | 0.58 | 0.60 | 0.84 | 1.0 |

It passes only with a reel cap at **59.8 MPa** (bench band 54.3-59.8 MPa), for **2.45 g** saved. That is a narrow
reel band for 2.5 g; I would keep the steel sear rather than this.

## How each failed row of SEAR-7075, SEAR-7075B and SEAR-CHK is answered

| Old row | Was | R1 | R2 | R3 | R4 |
|---|---|---|---|---|---|
| SEAR-7075 / 7075B row 1: cheek S9 at 600 N | 486 MPa, u 1.06 | SEAR-BUSH fixes it for all routes: 374 MPa, u 0.81 | ← | ← | ← |
| SEAR-7075B: S12 pivot bore | 473.5 (bound) | 456-463, u 0.99-1.01: at the line, needs 3D | ← | ← | ← |
| SEAR-7075B: creep / pull floor | fail (old sear, without the bush) | 3.97° at 15.0 N with a 0.04° rest shift: at the line | ← | ← | ← |
| SEAR-7075B: roller-fork hole edge | fail | SEAR-BUSH fixes it: lug 187 MPa with fretting, u 0.51 | ← | + 149 MPa stop pulse, u 0.44 (50k) | ← |
| SEAR-7075B: stop on one 1.75 mm cheek | fail | 7 mm cap on the centre band | T1 tooth on the centre plate | stop on the bush, both cheeks | today's tooth |
| SEAR-7075B N2: nut energy share | fail | gone: the 7075 sear with the bush has TRIG-STOPS2's inertia (3.30 vs 3.24e-7) | ← | ← | ← |
| SEAR-CHK: lock-pin wall 0.12 mm at the lobe step | fail | 1.55 mm (no step) | 1.64 mm (option A) | **1.55 mm (no step)** | ≈ 1.27 mm: needs option A |
| SEAR-CHK: tooth in 7075 | 816 MPa | no tooth | T1 674 MPa, u 1.47; passes only ≤ 63.3 MPa reels | **no tooth** | as R2 |
| New here: lock-pin hand-over in 7075 | — | **u 1.49 / 2.42 fail** | **u 1.03 / 1.58 fail** | u 0.18 | **≈ 1.0 at 667 N** |

## Decisions

1. **Static rows judged against the guaranteed minimum Rp0.2 460 MPa** (typical 503 beside), as SEAR-7075B and this
   spec's row 1 ask. The spec's input line ("7075-T6 allowables as the design lock states them", Sy 503) is the more
   lenient reading; judging at 460 adds margin, so it is mine to choose.
2. **Stop energy = TRIG-STOPS2's design energies at the 7075 sear's inertia** (0.247 / 0.403 J, ×1.004), not
   SEAR-7075B's 0.238 / 0.318 J. Those came from the old 7075 sear without the DIN 179 bush; with the bush, the 7075
   sear's inertia (3.30e-7) is TRIG-STOPS2's own value (3.24e-7). The larger energies are the conservative choice.
3. **Latch-side FE as 2D plane-stress slabs of one cheek, calibrated on SEAR-7075's 3D run**, not a new 3D model.
   Since SEAR-BUSH both latch pins sit in the cheeks, so the latch load closes in each cheek's plane; the CAD-D2 slab
   with SEAR-7075's loads lands on the same spot as the 3D peak, B(−197.15, 13.21) against (−197.1, 13.2), at 467.7
   against 472.2 MPa (1 %). A 3D model of the SEAR-BUSH sear would need a new geometry builder (the FE-TRIG one reads
   CAD-D2) for no better answer to an in-plane question. The S9 spot sits on a faceted R1.05 fillet (9° per facet),
   whose 2D peak creeps ~5 % per mesh halving in every geometry; the rows use the ratio to CAD-D2 at equal density,
   listed at both densities.
4. **The lock-pin hand-over is judged with SEAR-7075's pressed-pin rule** (net section × Kt 3 × fretting 1.5 against
   the 25 000-cycle R 0 value). It is the rule that sank 7075 at the nose dowel in SEAR-7075; using a softer one here
   would judge one 7075 hole differently from the others. With fretting at 1.0, R2's floor-reel row would pass (253 /
   369.8) but its stiff-reel row would not (389).
5. **R1 sized at its best case** (a uniform pad under a rigid cap, the most efficient rubber layout), so its failure
   does not depend on the pad's shape. Its outline was not swept for clearance: it fails on the hand-over first.
6. **R3's trigger angle during the stop taken as 3.2-8°** (assumed: the stop comes about 2 ms after the break). This
   sets the hook's angular length. Covering the full over-travel (19.9°) would make the hook reach into the latched
   sear and the nut sweep at trigger rest (first sweep: 0.0 mm).
7. **R3's close stop: a bare Ø3 dowel at B(−202.0, 14.0)** found by a small scan (closing contact +2.27°, opening
   contact −49.4°, 1.48 mm to coil, leg and Tensioner). Alternatives: keep design S's sleeve as a close stop only (keeps
   the lobe step and its 0.12 mm lock-pin wall), or let the trigger pocket be the close stop (loads the trigger's rest
   stop on every snap). The bare dowel changes the least.
8. **No hook FE for R3.** The hook has no drawn outline; a hand value on an assumed section (10.5 × 3.0, 4 mm offset)
   is given and labelled. The FE belongs with the drawn hook (ideas line).
9. **Not registered in `data/fe_fields/manifest.d/`:** the cheek runs are 2D slabs in plane coordinates (X = x_B,
   Y = z_B), not fields that map onto the twin's Sear mesh (SEAR-CHK decision 6, same reason).
10. **No `needs_human`:** the spec says "report, don't decide": Gabriel redesigns the sear from this. Nothing here lowers
    a margin or changes a limit.
11. **R3 keeps today's cheeks; the 1.0 mm head growth is dropped.** Its outline left a singular corner (S9 +22 % per
    halving) and no row needs it; the sweep and every R3 row use today's plates.
12. **S12 reported as "at the line" on SEAR-7075B's bound scaled by the 2D bore ratio** (the conservative of two
    scalings; the bore-load scaling gives 321 MPa). Not called a pass: it needs a 3D run.

## Files and commands
- `docs/sear_7075c/routes.py` → `routes.json`: inertia and energies, R1-R4 stop laws, forces, strains, deepest angles,
  pin and hole rows, R3's hook, clearance sweep and close-stop scan (about 3 min on a busy PC).
- `docs/sear_7075c/cheek_fe.py` → `cheek_fe.json`: 8 CalculiX solves on Winder (2D cheek slabs: CAD-D2, today's +y and
  −y cheeks, the deepened head; two densities each). Cache keys in the JSON; a re-run reads the checkpoint
  `scratch/sear7075c_cheek_ckpt.json` or the cache.
- `docs/sear_7075c/latch_rows.py` → `latch_rows.json`: S9 / S12 / F3 and the creep / floor estimate per cheek geometry.
- `docs/sear_7075c/outlines.py` → `outlines.png`: the route outlines.
- Commands, in order: `python docs/sear_7075c/routes.py`, `python docs/sear_7075c/cheek_fe.py`,
  `python docs/sear_7075c/latch_rows.py`, `python docs/sear_7075c/outlines.py`.

