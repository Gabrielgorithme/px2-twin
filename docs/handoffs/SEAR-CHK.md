# SEAR-CHK: the sear as drawn in the CAD, checked (2026-12-16)

Study only. No part, limit or test changed; Sear.SLDPRT was opened read-only and closed unsaved.

**Version checked:** `Sear.SLDPRT` as SEAR-BUSH session 2 saved it (2026-12-16 09:33; branch `run2/SEAR-BUSH`
035a951e, not merged; STOPS-CAD's tooth and lobe step underneath). That version includes the bush change:
- the centre plate's roller fork is gone (no 0.9 mm fork walls any more);
- the axle now sits in the cheeks, inside the 1.0 mm lug ring;
- the lobe step is swept 2.8° further than STOPS-CAD drew it.

## Plain summary (for Gabriel)
- **The lock-pin hole fails.**
  - In the CAD, the edge of the lobe step comes **0.12 mm** from the Ø1.5 lock-pin hole, in the centre plate and in
    the −y cheek. The +y cheek keeps 1.55 mm.
  - SEAR-BUSH's extra 2.8° of step took this wall from 0.22 to 0.12 mm.
  - The project's rule for a pressed pin's wall is 1.5 mm. A 0.12 mm wall:
    - would stretch past yield when the pin is pressed in;
    - cannot be milled reliably on your machine.
  - No pin size and no step angle fixes it in that place: the step itself passes through where the hole's wall has
    to be.
- **The fix I recommend (option A):** move the lock pin to B(−197.94, 6.61), about 4.7 mm away, below and behind the
  pivot.
  - There it has 1.64 mm of wall in all three plates.
  - It carries about 10 % more load, and it still passes (table below).
  - Nothing else on the sear changes. The old hole is simply not drilled.
  - The CAD is not changed here: that is a small CAD task once you agree.
- **The tooth STOPS-CAD drew passes in everyday use, but not at the 600 N design case on the stiffest sleeve you would
  accept.**
  - The tooth is the bump on the sear that lands on the rubber sleeve.
  - Over its 25 000-shot life at 408 N the FE gives **644 MPa**, against 734.5 allowed: it passes.
  - With a sleeve printed from the stiffest reel bench test 0b accepts (143.5 MPa), one 600 N shot gives
    **861 MPa** at the small inside corner where the tooth meets the plate (R1.1), against the 655 MPa yield.
    - That corner is squeezed, not pulled: the worst stretching stress is **666 MPa**, about at yield.
    - The rule counts any stress above yield, so this is a fail. It would show up as a local dent at that corner.
  - On the softest accepted reel (54.3 MPa) it passes at 600 N: **536 MPa**.
  - TRIG-STOPS2's estimate (581 MPa) was a simple beam cut that left out that corner's stress concentration. The drawn
    tooth is also a little smaller than the one it checked.
  - **Two fixes, both with numbers in §4:**
    - **T1:** draw the fuller tooth TRIG-STOPS2 allowed, with its inside corners at R0.75. FE: **711 MPa** at the
      same 600 N case.
    - **T2:** accept only reels up to **75 MPa** in bench test 0b, so the sleeve is softer.
  - **My recommendation is T2.** Only accept a sear-sleeve reel that measures 54.3-75 MPa: 642 MPa at 600 N (u 0.98),
    with no CAD change. T1 alone still fails.
  - The −y cheek's own tooth passes (445 MPa at 600 N, stiff reel).
- **Other sear materials (your "Sear material" idea; scaling only, not a simulation):**
  - At today's stresses, 7075-T6, C45 and S355 all fail the tooth, even at 408 N over 25 000 shots
    (u 1.25-1.86).
  - Only a hardened and tempered steel like the 4140 holds.
  - With the T2 cap, C45+QT would be at u 0.94 at 408 N, but 1.31 at 600 N.
- **New load on the lock pin.** Since SEAR-BUSH put the roller axle in the cheeks, the lock pin no longer carries the
  latch load (TRIG-CHK2's 812 N).
  - It now carries the stop impact instead: the sleeve stops the centre plate's tooth, and the lock pin hands the
    cheeks' share on.
  - That is 0.80-1.66 kN at today's place, or 0.89-1.83 kN at option A.
  - The hardened pin and the 4140 cheeks carry it (table).

## 1. Measured in the CAD (SolidWorks, read-only; `docs/sear_chk/cad_profiles.py`)
**Lock-pin wall.** Measured with SolidWorks' `ClosestDistance` between the hole's face and each outline face, and
again on the tessellated profiles with shapely:

| Plate | Wall (SolidWorks) | Wall (profile) | Nearest face | Rule R11 ≥ 1.5 |
|---|---|---|---|---|
| Centre plate (7.0) | **0.1200** | 0.1209 | step's R3.45 arc about part (7.049, −4.571) | **fail** |
| −y cheek (1.75) | **0.1200** | 0.1209 | the same arc (the step cuts both plates) | **fail** |
| +y cheek (1.75, the rib) | 1.5500 | 1.549 | lock lobe R2.3 / its tangent | pass |

- Before SEAR-BUSH the wall was 0.22 mm, from the rebuild and SEAR-BUSH's decision 16. The step's inner arc is R4.951
  about the pivot, while the hole's far edge is at r 5.05. So the hole has to sit past the step's end, and that end is
  the R3.45 arc.
- The wall points from the pin centre toward 133.7° in frame B (up and back).
- Every other hole, by R11 (`sear_chk.json` → `walls_all_holes`):
  - pivot bore 1.549 (pass);
  - nose dowel 1.799 (pass);
  - **roller axle in the cheeks 0.999, under 1.5.** This was already the case: it is the old centre-plate lug ring
    (R2.0 about Ø2), which TRIG-CHK2 accepted on stress. SEAR-BUSH moved it into the cheeks. Checked on stress in §3.
- **Profiles:** each body's largest planar face was read with the SolidWorks API at 1 µm chord.
  - Areas against the CAD: 69.396 / 113.319 / 117.072 mm², within 0.03 %.
  - Mass properties are kept for the inertia (`cad_profiles.json`).

**Tooth sections, old against drawn** (the same cuts on TRIG-STOPS2's tooth, which its CAD-D2 plate plus its own
outline rebuilt, and on the CAD's centre plate; `sear_chk.json` → `tooth_sections`):

| | TRIG-STOPS2's tooth | Drawn tooth (CAD) |
|---|---|---|
| Area added to the centre plate | 23.33 mm² | 14.22 mm² (STOPS-CAD log) |
| Governing cut, z 16.5 at −20° | 1.811 mm | 1.782 mm |
| Governing cut of the cut-line method, 408 N stiff reel | z 16.5 / −20°, 1.811 mm | z 15.0 / −40°, 2.347 mm |
| Loaded arc about the hollow centre (90 % of the force) | — | −40° … +32° (centre about 0°) |

- The cut-line method's own reproduction of TRIG-STOPS2 gives 425.0 / 575.3 MPa, against its 427.1 / 581.2 (−0.5 / −1 %).

## 2. Loads (simulated; `docs/sear_chk/sear_chk.py`)
- **The stop law, re-run on the CAD outlines.** TRIG-STOPS2's ring law and design energies were applied to the −y cheek
  and the centre plate as drawn. The force is 1 % under TRIG-STOPS2's (CAD tooth: 1050.7 against 1061.3 N at 408 N on
  the stiff reel).
- **Heavier sear (SEAR-BUSH).** The sear now has I = 4.68e-7 kg·m², from the CAD masses plus the stock parts. That is
  +44 % on the 3.24e-7 TRIG-STOPS2 used:
  - the DIN 179 bush alone is 1.21 g at 11.0 mm;
  - the cheek tails add steel too.

  TRIG-STOPS2 found that its tooth's +23.6 % inertia gave +6 % energy, so the design energy is raised by 11.2 %
  (assumed linear).

| State (sleeve reel) | Sleeve force, TRIG-STOPS2 | CAD outline | CAD × 1.112 energy (used) | Centre plate share |
|---|---|---|---|---|
| 408 N, floor 54.3 MPa | 691.0 N | 684.2 | **723.0** | 0.787 |
| 600 N, floor 54.3 | 910.5 | 890.7 | **927.6** | 0.786 |
| 408 N, stiff 143.5 | 1061.3 | 1050.7 | **1111.3** | 0.788 |
| 600 N, stiff 143.5 | 1421.2 | 1408.5 | **1488.3** | 0.787 |

- **The lock pin's load.**
  - **Latch:** after SEAR-BUSH the nose dowel and the roller axle are both in the cheeks. The CAD's centre plate has
    no axle hole and no nose-dowel hole. So the latch torque closes inside the cheeks, and the centre plate carries
    no latch load.
  - **Stop impact:** the sleeve presses on the centre plate's tooth (78.7 % of the force) and on the −y cheek. Every
    part decelerates together. The centre plate keeps the torque for its own inertia (I_c / I = 0.185), and the lock
    pin hands the rest to the cheeks, nose dowel and roller:
    - pin force = (0.787 − 0.185) × F × arm / 4.300, tangential (hand from the simulated force);
    - **1236 N at 408 N on the stiff reel; 1658 N at 600 N on the stiff reel; 804 / 1010 N on the floor reel**;
    - bound with half the centre plate's net force on the pin as well: +6 %.
  - **Release kick:** at most I_c / I × the nut torque, 154 N at 600 N (hand).
- **Where the pin pushes on the centre plate.**
  - At the impact it pushes toward −110° … −128°. That is 98-116° away from the 0.12 mm wall, so the impact does not
    bear on that wall.
  - The release kick pushes toward +70°, 64° off it.

## 3. Checks (4140 Q&T as assumed today: Sy 655, 734.5 MPa at 25 000 cycles R 0; `options_scaling.json`)
Governing reel per row (the stiff end, 143.5 MPa). Floor-reel values are in the JSON.

| Check | Value | Allowable | u |
|---|---|---|---|
| lock-pin wall (centre plate, -y cheek), R11 >= 1.5 mm | 0.120 mm (measured) | fail | geometry rule |
| lock-pin wall, ISO 8734 m6 press fit in H7 (hand) | hoop strain up to 0.53 % vs yield 0.31 % | fail | assembly |
| tooth, FE peak (plane stress), 408 N stiff reel, 25 000 cycles | 643.5 | 734.454 | 0.876 |
| tooth, FE peak (plane stress), 600 N stiff reel, once | 860.7 | 655.0 | 1.314 |
| tooth, FE peak (plane strain bracket), 600 N stiff reel, once | 764.0 | 655.0 | 1.166 |
| tooth, FE largest tension (plane stress), 408 N stiff, 25 000 cycles | 497.8 | 734.454 | 0.678 |
| tooth, FE largest tension (plane stress), 600 N stiff, once | 665.8 | 655.0 | 1.016 |
| tooth, FE peak (plane stress), 600 N floor reel 54.3, once | 535.7 | 655.0 | 0.818 |
| lock-pin ligament today, FE (plane stress), 408 N stiff impact (information) | 764.8 | 734.454 | 1.041 |
| -y cheek tooth, FE peak (plane stress), 600 N stiff, once | 444.9 | 655.0 | 0.679 |
| -y cheek tooth, FE peak, 408 N stiff, 25 000 cycles | 332.7 | 734.454 | 0.453 |
| option T1 (full tooth), FE peak, 600 N stiff, once | 710.7 | 655.0 | 1.085 |
| option T1 (full tooth), FE peak, 408 N stiff, 25 000 cycles | 531.4 | 734.454 | 0.724 |
| lock pin, double shear, 408 N stiff, 25 000 cycles (today / option A) | 349.8 / 386.5 | 572.4 | 0.675 |
| lock pin, double shear, 600 N stiff, once (today / option A) | 469.1 / 518.3 | 780.0 | 0.664 |
| lock-pin hole bearing, each cheek, 408 N stiff, 25 000 cycles (option A) | 260.2 | 734.454 | 0.354 |
| lock-pin hole bearing, each cheek, 600 N stiff, once (option A) | 348.9 | 655.0 | 0.533 |
| roller-axle lug ring 1.0 mm in the cheeks (SEAR-BUSH), 600 N, net x Kt 3 (hand) | 183.3 | 655.0 | 0.28 |
| roller-axle lug ring, 408 N, 25 000 cycles, net x Kt 3 (hand) | 124.8 | 734.454 | 0.17 |

Labels: FE values are simulated (CalculiX, linear-scaled to each state). The lock-pin load and stresses are hand estimates on simulated forces. Wall and fit rows are measured / hand. All allowables are assumed.

**Tooth FE** (`docs/sear_chk/tooth_fe.py`, CalculiX through tools/fe on Winder, keys in `tooth_fe.json`):
- **Model:**
  - a 0.2 mm slab of the CAD centre-plate profile;
  - sleeve load as a cosine bearing on the R3.30 hollow at the ring law's resultant direction, per mm of the 6.35
    loaded width;
  - d'Alembert torque of the plate's own inertia;
  - the lock pin as a bearing load that balances the torque;
  - the pivot as a rigid frictionless pin.
- **Result**, 600 N on the stiff reel, centre-plate force 1171 N (simulated):
  - **Peak: 860.7 MPa (plane stress) / 764.0 (plane strain)**, both converged (+0.7 / +0.5 % from h 0.070 to 0.035).
    - It sits on the R1.1 inside fillet where the tooth meets the plate on the nose side, B(−194.34, 13.32).
    - It is compressive: principal stresses −872 / −5 MPa.
    - The tooth bends as a short cantilever off the plate:
      - the opposite R1.1 fillet, B(−197.26, 13.50), is in tension at 661 MPa;
      - the hollow's surface at −35° (the edge of the loaded arc), B(−195.70, 15.56), is in tension at **666 MPa**,
        the largest tension.
  - **Lock-pin ligament (0.12 mm):** 1023 MPa von Mises, 1075 MPa hoop tension at the impact. This is for
    information: it fails on R11 and on the fit already.
  - **The −y cheek's tooth** (`…_cheek_m`): the same load per mm (the larger of 189 / 185 N/mm), pivot plus lock pin.
    - Result: 445 MPa tension at its R1.05 / R0.75 root, B(−196.94, 13.36).
    - It sits on the h 0.12 zone mesh, not refined there: indicative, about ±10 %.
    - The run's own refined peak (580 MPa) is the lock-pin hole edge, a bearing singularity of the model.
  - **The T1 variant** (`…_full_tooth`): CAD plate + TRIG-STOPS2's tooth outline, inside corners closed at R0.75,
    72.58 mm² against 69.40.
    - Corner peak 710.7 MPa (compressive), hollow tension 644.0. The corner is not refined, so it is indicative.
    - The run's own refined peak (1418 MPa, not converged) is the lock-pin hole edge again: excluded.
  - The tooth is read 1.3 mm or more from the lock-pin centre in every run.
- **Linearity:** the other states are scaled by the centre plate's force (linear elastic).
- **The cut-line estimate on the drawn tooth:**
  - 463.5 / 621.7 MPa at 408 / 600 N on the stiff reel (TRIG-STOPS2's method, its unscaled ring pressure);
  - with cuts widened to ±60°: 481 / 645 MPa, on a cut through the boss at z 11.5, which is not the tooth.
  - The FE replaces these estimates.

## 4. Options for the lock-pin wall (for Gabriel; CAD unchanged)
| Option | What changes on the sear | Wall | Lock-pin load 408 / 600 N (stiff) | Verdict |
|---|---|---|---|---|
| **A. Move the lock pin (recommended)** | Ø1.5 hole at **B(−197.939, 6.613)** (4.71 mm from today's, r 3.892 from the pivot), drilled through the three plates as one stack. The old hole is not drilled; the lock lobe R2.3 can stay | **1.64 / 1.64 / 1.64** mm (centre, −y, +y) | 1366 / 1832 N | passes every row above |
| B. Smaller pin in the same place | Ø1.0 or Ø1.2 | 0.37 / 0.27 | — | fails R11: the step passes 4.32 mm from the pin centre |
| C. Less step | STOPS-CAD's 0° sweep | 0.22 | — | fails R11. No sweep reaches 1.5, and the close stop needs SEAR-BUSH's +2.8° |
| D. Waive R11 at this hole | nothing | 0.12 | — | Gabriel only. The press fit alone yields the wall, and it is not millable to ±0.05 |

**Options for the tooth** (the drawn tooth fails only at 600 N on stiff reels; the stiffest reel bench test 0b accepts
is 143.5 MPa). Peak at 600 N, plane stress, against Sy 655:

| Option | What changes | 600 N peak (stiff end of what is accepted) | 408 N / 25 000 cycles | Verdict |
|---|---|---|---|---|
| As drawn | — | 860.7 (143.5 reel) | 643.5 (u 0.88) | fails 600 N above about 78 MPa |
| **T2. Cap the sear sleeve's reel at 75 MPa** in bench test 0b (accept 54.3-75 instead of 54.3-143.5) | the bench acceptance only; no CAD; the nut sleeve keeps its band | **641.7 (u 0.98)** at 75 MPa; 662 at 80 | 484 (u 0.66) | passes |
| T1. Fuller tooth (TRIG-STOPS2's outline, inside corners R0.75) | the tooth's sketch: about +3.2 mm² of steel at its root | 710.7 (u 1.09), indicative | 531 (u 0.72) | still fails at 143.5. The hollow-lip tension stays at 644 |
| T1 + T2 | both | ≈ 530 at 75 MPa (scaled) | — | passes with margin |
| T3. Accept local yield once | nothing | 861 compressive, 666 tension | — | Gabriel only: it counts a stress over Sy at 600 N |

- **Reel sweep for T2** (simulated law on the CAD outline × 1.112 energy; `optionT2_reel_sweep`): 600 N peak 536 /
  570 / 597 / 621 / 642 / 662 / 703 / 765 / 861 MPa at 54.3 / 60 / 65 / 70 / 75 / 80 / 90.7 / 110 / 143.5 MPa.
  - Sy is reached at about 78 MPa.
  - The cap does not touch TRIG-STOPS2's strain limits: they are set at the floor reel, 54.3.
  - It lowers the stop-dowel stress.
  - It narrows the band of TPU 95A reels that pass test 0b, which TRIG-STOPS assumed at about 40-90 MPa.
- **Recommendation: T2.** No CAD and no cost. It keeps 2 % margin at 600 N and 34 % at 408 N.
  - T1 is a sketch change that alone does not pass.
  - TRIG-STOPS2's window put 143.5 on the dowel's 25 000-cycle limit; that end is now set by the tooth instead.

- **Option A in practice:**
  - The point is the one in all three plates farthest from every edge and hole (shapely `polylabel`). The region with
    ≥ 1.5 mm walls is small: about 0.25 mm² of centres, around B(−198.15, 6.31).
  - The pin stays inside the 10.5 stack (Ø1.5 × 10, as today), so it meets no other part.
  - Its force rises by 4.300 / 3.891 = +10.5 %.

## Decisions
1. **Checked the CAD as it stands (SEAR-BUSH's save), not main's STOPS-CAD version.** The coordinator's note asks for
   it, and it is the version that will be milled. Main's version (0.22 mm) fails R11 the same way.
2. **The lock pin's design load is the stop impact, not TRIG-CHK2's 812 N.**
   - The old load path, latch torque from the cheeks into the centre plate's roller fork, no longer exists in the CAD.
   - The impact gives 1.24-1.66 kN on the stiff reel: higher, so the pin and the cheeks are checked at that.
   - Alternative: keep 812 N. That is not conservative here.
3. **The design energy is raised by 11.2 % for SEAR-BUSH's heavier sear.** TRIG-STOPS2's own inertia-to-energy ratio
   is applied to the whole-sear inertia change (+44 %).
   - Alternative: only the roller's change (+30 %, factor 1.077).
   - The larger value is kept: it adds margin.
4. **No FE for the lock-pin wall.**
   - The spec asks for one only if the hand check is near a limit. Here the wall is 8 % of R11, and the press fit alone
     passes yield (0.53 % hoop strain against 0.31 %): far past the limit, not near it.
   - The tooth FE does contain the ligament: its stress at the impact is reported in `tooth_fe.json` for information.
5. **Tooth FE as a slab (plane stress and plane strain brackets), not the full 7 mm solid.**
   - A 0.5 mm slab with finer zones already tripped tools/fe's 2.8 GB meshing guard. The full 7 mm solid would be
     about 14 times larger.
   - The load is uniform through the loaded width, so a slab gives the in-plane stress.
   - Plane stress is the conservative bracket, and it is the one used.
6. **The tooth FE is not registered in `data/fe_fields/manifest.d/`.** It is a slab in plane coordinates (X = x_B,
   Y = z_B), not a 3D field that maps onto the twin's Sear mesh. Registering it would put wrong colours on the twin.
   Ideas line.
7. **Rotation hold in the CAD FE runs.** The tangential stabilizer node sits on the pivot bore, whose dofs the
   cylindrical radial hold had already turned. So rotation was held only by the exact torque balance:
   - the result is a large rigid turn (max |disp| 1e8 mm), but equilibrium closes to 0.5 % / 0.2 %;
   - a rigid rotation gives no strain, and the peaks converged to 0.7 % / 0.5 %, so the stresses stand;
   - the variants hold it on a node off the bore.

   Plane strain's z reactions (±128 N on the two faces) are its own Poisson force, balanced.
8. **The tooth is judged on the plane-stress peak (861 MPa), against the same Sy 655 the project uses for every converged
   FE peak at 600 N.**
   - Plane strain (764) fails too.
   - The peak is compressive, and the largest tension (666) is also at yield. So it is reported as a fail, not
     explained away.
   - Accepting a local yield (T3) would relax a criterion: Gabriel's call.
9. **T2 (cap the sear sleeve's reel at 75 MPa) is recommended over T1 (a fuller tooth).**
   - T1 alone still fails (711 MPa), because the hollow-lip tension hardly moves.
   - T2 passes with no CAD change, and it adds margin to the stop dowel.
   - The cap is a bench acceptance change and the tooth a part change, so both go to Gabriel with the numbers, as
     the spec asks. Nothing is applied.
10. **Option A's place comes from the geometry alone.**
   - It is the point farthest from every edge in all three plates.
   - It is not checked against the assembly's other parts, but the pin sits inside the plates.
   - The CAD task that applies it re-runs the interference sweep.
11. **No `established` / `superseded` lines in the result block (merge retry, 2026-12-16).**
   - SEAR-CHK is Tier 1: it has no audit round, so the orchestrator wrote `docs/established/SEAR-CHK.md` as
     "audit round 0 passed", which `tests/test_twin_ui.py::test_audits_parse_the_established_first_lines` rejects
     (round ≥ 1). That was the light-merge failure; the study itself was not at fault.
   - Alternatives: edit the test or the orchestrator (forbidden: rule 6, `run2/` read-only), or hand-write the file
     (forbidden by CLAUDE.md). Leaving the lists empty writes no facts file and changes nothing else.
   - The facts stay in this handoff (plain summary, §4, the scaling table) for later tasks to read.

## Files
- `docs/sear_chk/cad_profiles.py` → `cad_profiles.json`: profiles and mass properties read back from the CAD (raw read
  in `scratch/`, git-ignored).
- `docs/sear_chk/sear_chk.py` → `sear_chk.json`: walls, tooth sections and cut-lines old against CAD, the stop law on
  the CAD outline, inertia, lock-pin load.
- `docs/sear_chk/tooth_fe.py` → `tooth_fe.json`: the centre-plate FE.
- `docs/sear_chk/options_scaling.py` → `options_scaling.json`: the check table, the options and the material scaling.

## Material scaling (Gabriel's backlog "Sear material"; SCALING, not a simulation)
The parts are force-loaded, so the 4140 stresses carry over: u = stress / that material's allowable. The tooth uses its
FE peak, option A's lock-pin bearing on each cheek, and the roller-axle lug ring.

| Material | Sy | 25k R0 | tooth 408 / 25k | tooth 600 once | lock-pin bearing (A) 408 / 600 | lug ring 408 / 600 |
|---|---|---|---|---|---|---|
| 4140 Q&T (today, assumed) | 655 | 734.5 | 0.88 | 1.31 | 0.35 / 0.53 | 0.17 / 0.28 |
| 7075-T6 (scaling; Sy 503 typical, 460 guaranteed min; 25k R0 369.8 from SEAR-7075B) | 460 | 369.8 | 1.74 | 1.87 | 0.70 / 0.76 | 0.34 / 0.40 |
| C45+N normalised, as delivered <=16 mm (scaling; Re 340, Rm 620) | 340 | 455.4 | 1.41 | 2.53 | 0.57 / 1.03 | 0.27 / 0.54 |
| S355 as delivered (scaling; Re 355, Rm 470 min) | 355 | 345.2 | 1.86 | 2.42 | 0.75 / 0.98 | 0.36 / 0.52 |
| C45+QT (scaling; Re 490, Rm 700) | 490 | 514.1 | 1.25 | 1.76 | 0.51 / 0.71 | 0.24 / 0.37 |

u = stress / allowable (stiff reel, 143.5 MPa). Above 1 fails. The tooth on the floor reel is 0.65× these values. With the T2 reel cap at 75 MPa, 0.75× the 600 N values.

- **7075:** the lighter plates would lower the stop energy, which is not credited. 7075's known failures stay:
  fretting at the pressed pins, the nose-dowel hole and the pull floor (SEAR-7075 / 7075B).
- **The 25 000-cycle values** for C45 and S355 use TRIG-STOPS2's S-N line with that steel's Rm (assumed).
