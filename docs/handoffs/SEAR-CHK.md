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
- **The fix I recommend (option A):** move the lock pin to B(−197.94, 6.61), about 4.5 mm away, below and behind the
  pivot.
  - There it has 1.64 mm of wall in all three plates.
  - It carries about 10 % more load, and it still passes (table below).
  - Nothing else on the sear changes. The old hole is simply not drilled.
  - The CAD is not changed here: that is a small CAD task once you agree.
- **The tooth STOPS-CAD drew passes in everyday use, but not at the 600 N design case on the stiffest sleeve you would
  accept.**
  - The tooth is the bump on the sear that lands on the rubber sleeve.
  - Over its 25 000-shot life at 408 N the FE gives **TOOTH408 MPa**, against 734.5 allowed: it passes.
  - With a sleeve printed from the stiffest reel bench test 0b accepts (143.5 MPa), one 600 N shot gives
    **TOOTH600 MPa** at the small inside corner where the tooth meets the plate (R1.1), against the 655 MPa yield.
    - That corner is squeezed, not pulled: the worst stretching stress is **TENS600 MPa**, about at yield.
    - The rule counts any stress above yield, so this is a fail. It would show up as a local dent at that corner.
  - On the softest accepted reel (54.3 MPa) it passes at 600 N: **FLOOR600 MPa**.
  - TRIG-STOPS2's estimate (581 MPa) was a simple beam cut that left out that corner's stress concentration. The drawn
    tooth is also a little smaller than the one it checked.
  - **Two fixes, both with numbers in §4:**
    - **T1:** draw the fuller tooth TRIG-STOPS2 allowed, with its inside corners at R0.75. FE: **T1600 MPa** at the
      same 600 N case.
    - **T2:** accept only reels up to **REELCAP MPa** in bench test 0b, so the sleeve is softer.
  - My recommendation is in §4.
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

CHECKTABLE

**Tooth FE** (`docs/sear_chk/tooth_fe.py`, CalculiX through tools/fe on Winder, keys in `tooth_fe.json`):
- **Model:**
  - a 0.2 mm slab of the CAD centre-plate profile;
  - sleeve load as a cosine bearing on the R3.30 hollow at the ring law's resultant direction, per mm of the 6.35
    loaded width;
  - d'Alembert torque of the plate's own inertia;
  - the lock pin as a bearing load that balances the torque;
  - the pivot as a rigid frictionless pin.
- **Result:** FERESULT
- **Linearity:** the other states are scaled by the centre plate's force (linear elastic).
- **The cut-line estimate on the drawn tooth:**
  - 463.5 / 621.7 MPa at 408 / 600 N on the stiff reel (TRIG-STOPS2's method, its unscaled ring pressure);
  - with cuts widened to ±60°: 481 / 645 MPa, on a cut through the boss at z 11.5, which is not the tooth.
  - The FE replaces these estimates.

## 4. Options for the lock-pin wall (for Gabriel; CAD unchanged)
| Option | What changes on the sear | Wall | Lock-pin load 408 / 600 N (stiff) | Verdict |
|---|---|---|---|---|
| **A. Move the lock pin (recommended)** | Ø1.5 hole at **B(−197.939, 6.613)** (4.48 mm from today's, r 3.891 from the pivot), drilled through the three plates as one stack. The old hole is not drilled; the lock lobe R2.3 can stay | **1.64 / 1.64 / 1.64** mm (centre, −y, +y) | 1366 / 1832 N | passes every row above |
| B. Smaller pin in the same place | Ø1.0 or Ø1.2 | 0.37 / 0.27 | — | fails R11: the step passes 4.32 mm from the pin centre |
| C. Less step | STOPS-CAD's 0° sweep | 0.22 | — | fails R11. No sweep reaches 1.5, and the close stop needs SEAR-BUSH's +2.8° |
| D. Waive R11 at this hole | nothing | 0.12 | — | Gabriel only. The press fit alone yields the wall, and it is not millable to ±0.05 |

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
   - The full 3D mesh refined at the tooth passed the 2.8 GB memory guard at the first try.
   - The load is uniform through the loaded width, so a slab gives the in-plane stress.
   - Plane stress is the conservative bracket, and it is the one used.
6. **The tooth FE is not registered in `data/fe_fields/manifest.d/`.** It is a slab in plane coordinates (X = x_B,
   Y = z_B), not a 3D field that maps onto the twin's Sear mesh. Registering it would put wrong colours on the twin.
   Ideas line.
7. **Option A's place comes from the geometry alone.**
   - It is the point farthest from every edge in all three plates.
   - It is not checked against the assembly's other parts, but the pin sits inside the plates.
   - The CAD task that applies it re-runs the interference sweep.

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

SCALINGTABLE

- **7075:** the lighter plates would lower the stop energy, which is not credited. 7075's known failures stay:
  fretting at the pressed pins, the nose-dowel hole and the pull floor (SEAR-7075 / 7075B).
- **The 25 000-cycle values** for C45 and S355 use TRIG-STOPS2's S-N line with that steel's Rm (assumed).
