# TRIG-STOPS2: design S's sear stop reworked (2026-12-15)

## Plain summary (for Gabriel)
- **The finding was right.** Design S's rubber sleeve meets the sear only on one 1.75 mm side cheek. It is crushed
  through at the bow's real load, and the sear then hits the dowel through it, steel or aluminium.
  - Checked on the CAD export (CAD-D2's sketches) and on the twin's outline, both with design S's lobe step.
  - The centre plate is 3.2 mm lower at that point and never reaches the sleeve.
  - The cheek's head is rounded, which makes it a little worse than SEAR-7075B's estimate.
- **The fix is two small changes. Nothing else in design S moves.**
  1. **A tooth on the sear (all three plates).** One new 2D shape is added to the profile of the centre plate and of
     the cheeks, above the head, between the sleeve and the nut. Its face is a hollow of R 3.30 that wraps the
     sleeve. The sear now lands on about 8 mm of plates on a curved face that fits the sleeve, instead of on a
     1.75 mm rounded edge.
     - It stays 0.2 mm or more from the nut, the sleeve, the Tensioner, the trigger, the coil, the nut's stop and
       every pin, over the whole swing of the sear, including at the latch.
     - It adds 2.0 g of steel.
  2. **The sleeve becomes eccentric.** Same OD 6.5 in the same place, but the Ø3 dowel hole in the plates moves
     0.4 mm (to B(−202.50, 14.18)). The rubber facing the sear becomes 2.15 mm thick instead of 1.75.
     - You push it on with its mark facing the sear's head.
     - Under a shot the sleeve cannot turn: it is pinched in the hollow.
- **Result at the bow's real load (408 N), on the softest reel the bench test accepts (54.3 MPa):**
  - sleeve strain 0.358 against 0.40 for long life;
  - 0.463 at 600 N against 0.60.
  - The sear stops at −39.3° (−40.9° at 600 N): 9.2° / 7.6° short of where the spring leg would slip off its seat.
    Design S on that reel was 5.4° / 3.4° short.
  - Any reel test 0b accepts (54.3-143.5 MPa) is now long-life for the sear sleeve. The old "54.3-90.7 = wear part,
    keep spares" band is gone.
- **Unchanged:**
  - the nut stop (design F, re-checked at this run's energies);
  - the sear spring, pin D and the lobe step;
  - the latch rows: rerun with the tooth in the sear's outline (§5);
  - TRIG-HOLD's creep setting: still 3.97-4.01°, bench test 5 stays the check (§6).
- Labels:
  - geometry and dynamics: `simulated` (2D, frame B);
  - the rubber law, its limits, moduli, steel and dowel fatigue data: `assumed`;
  - nothing is `measured`.
  - No CAD was edited.

## 1. The finding, verified (docs/trig_stops2/verify_contact.py → verify_contact.json; stops2.json `verify`)
- Plates from CAD-D2's own sketches (`docs/cad/CAD-D2/sear_readback.json`: Sketch1 = centre plate, CheekSketch =
  cheeks). Design S's lobe step is cut from the −y cheek and the centre plate, as TRIG-STOPS §4b defines it.
- **Opening, the −y cheek meets the sleeve at −33.96°** (twin silhouette `hw_geom.sear_B`: −33.97°).
  - The contact is at B(−195.476, 15.927) in the latch pose, 6.34 mm above the pivot.
  - The centre plate's top at that x is z 12.69, **3.23 mm lower**.
  - The centre plate never meets the sleeve: 0.97 mm away at first contact, 1.36 at −40°, 1.79 at −48.5°.
- The cheeks are at y −5.25..−3.5 and +3.5..+5.25. The loaded sleeve spans y −5.25..+2.85, and the +y cheek's plane
  holds the rib and the bare dowel. **So only the −y cheek, 1.75 mm, bears.** SEAR-7075B §3 is right.
- New: with the cheek's real rounded head (ring law, §2), design S at the 54.3 MPa floor **bottoms the sleeve** (strain
  1.0) before it has taken 408 N's design energy. SEAR-7075B's 0.92 (flat-face law, w 1.75) was optimistic.

## 2. Method: a sleeve law for any face (docs/trig_stops2/ring_law.py)
- **The model.** The sleeve is a layer of radial springs on a rigid dowel (Winkler). Along each radius, the sear's
  outline enters the outer circle by d, and the layer pushes back with p = E_c d / t.
  - Summed over the circumference this gives force, torque about the sear pivot and peak strain d/t.
  - The dowel bends in series (TRIG-STOPS' k_bend), solved by fixed point.
  - Each y band has its own outline and width: −y cheek 1.75, centre plate 6.35 (to the sleeve's +2.85 end).
- **Check:** for a flat face it reproduces TRIG-STOPS' law F = 4/3 E_c w √d_o δ^1.5 / t within 1 %
  (84.6 / 336 / 684 N against 84.4 / 334 / 676 N at δ 0.2 / 0.5 / 0.8). Bench test 0b's modulus therefore means the
  same thing.
- **Why a tooth and an eccentric sleeve: what was ruled out** (`assumed` TPU law, design energies 0.246 / 0.401 J):
  - **A bigger sleeve.** Needs OD 8 with an 8.1 mm contact (0.38 at 408 N). No OD 8 position fits: `scan_od8.json`,
    14 candidates, all touch the Tensioner or design S's coil. OD 6.5 already has only 0.24 / 0.20 mm to them.
  - **Raising the centre plate under the old contact** (flat face, 8.1 mm): 0.49 at 408 N at the floor. That is
    TRIG-STOPS' own number, which only passes on reels above 90.7 MPa.
  - **The tooth with a centred sleeve:** 0.409 at 408 N.
    - The Tensioner takes the space the upper half of the hollow would need at the stop angles. The hollow still
      covers about 89 % of an ideal half-wrap (contact −36°..+95° round the sleeve).
    - So the extra margin has to come from rubber thickness, not from the shape of the face.
  - **The eccentric sleeve alone:** does not stop the sear (the cheek's edge still crushes it).
  - **Both together:** 0.358 / 0.463.

## 3. The new stop (docs/trig_stops2/stops2.py → stops2.json; geom2.py)
- **Tooth.**
  - **Shape.** A hollow of R 3.30 round the sleeve's place in the sear's frame at −33.6°: B(−198.394, 17.452) in the
    latch pose, part (u, v) = (−7.862, −2.961). It spans ±80° about the sleeve's direction of travel and is 1.5 mm
    thick, filled down to the centre plate under the head.
  - **Trimmed** to keep 0.2 mm (TRIG-HW's clearance rule) from:
    - Tensioner, midarm, trigger sweep, pins C and D, design S's coil, the nut and trigger pivots, design F's sleeve
      and dowel, the plates' top edge (z 22.5), over the sear's reachable swing (−47..+3.5°);
    - the sleeve over the sear's free swing (+3.5..−31°);
    - the nut's relative sweep over the release table, the open band (nut 36-57° × sear 30-51°) and the closed band
      (nut −1..+1°, sear to +3.5°).
  - **Cheek planes.** The nut (6.6 wide) and design F's sleeve are not in them, so the cheeks' tooth is a little
    taller.
  - **Size.** Centre-plate tooth 23.3 mm², cheeks' 25.4 mm²; outside corners r 0.5. Outlines are in
    `tooth_cad.json`.
  - **Clearances found:**
    - nut over the release: 0.20;
    - nut in the closed band: 0.206;
    - sleeve on the closing side: 0.20 at −31°;
    - sleeve missing: the bare dowel stops the tooth at −48.62°, with the Tensioner still 0.35 mm away.
  - **Mass.** +1.98 g, I_sear ×1.236.
- **Sleeve.**
  - OD 6.5, bore centre 0.40 mm off the OD centre, toward 232° in frame B. Wall 2.15 mm toward 52° (the sear's head)
    and 1.35 mm opposite.
  - The OD stays at B(−202.25, 14.5), so design S's lobe step, the close stop (+1.9°) and every clearance of the
    sleeve are unchanged.
  - **The dowel moves to B(−202.496, 14.185):** plate walls 1.92 mm (design S: 1.6; rule 1.5).
- **First contact:** −33.9° (cradle and cheek together). The sear still swings freely to its −31.07° rest on the nut
  rim; OD +0.1 brings it to −33.5°.

## 4. Release, design rows and margins
- **Release rerun** (`release_model.run`; 18 cases per modulus, at the floor and the stiff end):
  - design F at the nut;
  - design S's spring from `sear_session4` (stock d 1.2, 7.0 mm leg, coil seated on the Ø3 pin D, closing curve zero
    past −50°);
  - the new stop law, applied as a torque law;
  - the sear's inertia with the tooth.
- **Design energies** (envelope × EA 160 kN factor, 408 N on the 331 N factor, as TRIG-STOPS): **0.159 / 0.246 /
  0.426 J** at 331 / 408 / 600 N.
  - Design S had 0.155 / 0.246 / 0.401 J.
  - The tooth's +24 % inertia adds 6 % at 600 N. Without it: 0.154 / 0.246 / 0.401 (`release_without_tooth_inertia`).

Design rows (energy method; dowel bending as TRIG-STOPS, span 12, load 8.1; reach to the 6.9 mm leg, −48.5°):

| Measured modulus E_c | Load | Sleeve strain | Force (N) | Dowel (MPa) | Deepest | Margin to reach |
|---|---|---|---|---|---|---|
| **54.3 (test 0b floor)** | 331 / 408 / 600 N | 0.290 / **0.358** / **0.463** | 549 / 691 / 911 | 412 / 518 / 683 | −38.3 / −39.3 / −40.9° | 10.2 / 9.2 / 7.6° |
| 60 (TPU 95A as assumed) | 331 / 408 / 600 N | 0.277 / 0.341 / 0.441 | 575 / 723 / 958 | 431 / 542 / 719 | −38.1 / −39.1 / −40.6° | 10.4 / 9.4 / 7.9° |
| 90.7 | 331 / 408 / 600 N | 0.227 / 0.281 / 0.362 | 691 / 869 / 1163 | 518 / 652 / 872 | −37.4 / −38.2 / −39.5° | 11.1 / 10.3 / 9.0° |
| **143.5 (test 0b top)** | 331 / 408 / 600 N | 0.183 / 0.222 / 0.288 | 844 / 1061 / 1421 | 633 / **796** / **1066** | −36.8 / −37.4 / −38.5° | 11.7 / 11.1 / 10.0° |

Margins to each governing limit (`simulated` loads, `assumed` limits):
- **TPU long life at 408 N:** 0.40 / 0.358 = **1.12** on the floor reel. 0.40 is reached only at E_c 43.6, under the
  floor.
- **TPU once at 600 N:** 0.60 / 0.463 = **1.30**.
- **Dowel (hardened ISO 8734 Ø3):**
  - at 408 N, judged at 25 000 cycles (DESIGN_LOCK §2): 992 / 796 = **1.25** at the stiff end of the window;
  - against TRIG-STOPS' infinite-life 743 MPa it would reach the line at E_c 122.5 (Decision 3);
  - 600 N once: 1066 < Rm 1300 (1.22).
- **Leg reach:** 9.2° / 7.6° at 408 / 600 N on the floor reel (design S on the same reel: 5.4° / 3.4°).
- **Spring wire:** unchanged, 1145 MPa (0.525 Rm) at −35.5°, which every shot passes.

**Sensitivity at the floor, one input at a time** (408 / 600 N strain; `sensitivity_floor`):

| Input | Strain 408 / 600 | First contact |
|---|---|---|
| nominal | 0.358 / 0.463 | −34.0 |
| sleeve OD +0.1 / −0.1 | 0.350 / 0.454; 0.365 / 0.474 | −33.5 / −34.3 |
| eccentricity 0.3 / 0.5 | 0.367 / 0.475; 0.349 / 0.454 | −34.0 |
| sleeve fitted ±15° off its mark | 0.363 / 0.470; 0.357 / 0.461 | −34.0 |
| cradle ±0.05 mm (machining) | 0.352 / 0.456; 0.363 / 0.469 | −33.6 / −34.0 |
| sleeve turned until the coil stops it (41° ccw / 97° cw) | **0.411** / 0.520; 0.356 / 0.475 | −33.9 / −33.4 |

- Every input moves the strain by under 3 % except the sleeve turned far off its mark.
- **The sleeve cannot turn under load.** The hollow pinches it with 690-910 N. Turning it would mean sliding its
  surface along the hollow (μ about 0.4: about 900 N·mm), against at most 280 N·mm of turning moment from the
  off-centre bore (e F sin θ).
  - So only a wrong fitting can put it there.
  - Its mark is checked in test 0c and at every inspection, and a 41° turn also puts it against the coil, which shows.
- **Inertia ±20 %:** carried directly. The release runs with the tooth's +24 %, which gives the energies above.

**Nut sleeve (design F) at this run's nut energies** (0.042-0.059 / 0.224-0.226 J at 408 / 600 N):

| Modulus | Strain at 331 / 408 / 600 N | Pin at 331 / 408 / 600 N |
|---|---|---|
| 54.3 | 0.281 / 0.303 / 0.518 | 198 / 221 / 495 MPa |
| 143.5 | 0.189 / 0.203 / 0.347 | 287 / 321 / 715 MPa |

- Inside TRIG-STOPS' figures (0.38 / 0.54 at the floor): unchanged, no action.

**Stresses at 25 000 cycles (R 0) and 600 N once** (`assumed` 4140 Q&T: Su 1000, Sy 655; S-N line 0.9 Su at 1e3 to
Se 351 at 1e6, Goodman: 734.5 MPa at 25 000 cycles):
- **Tooth, worst cut through the centre plate's tooth** (a 2D cut-line estimate, `assumed`; the cut at z 16.5, 1.81 mm
  of section through the hollow's upper lip):
  - 427 MPa at 408 N on the stiff reel: u **0.58** against 734.5;
  - 581 MPa at 600 N once: u **0.89** against Sy 655.
  - The cheeks carry the same load per mm.
- **−y cheek nose arm:** 364 N at 600 N on the stiff reel. SEAR-7075B's cheek-only section gives 32 MPa (D3 was 103 MPa
  on the old loads). The tooth only adds section there.
- **Dowel:** above.
- **Plate walls at the new hole:** 1.92 mm.
- No FE: the tooth is new geometry, and its first FE belongs to STOPS-CAD / the twin once it is drawn (ideas).

## 5. Latch rows R1-R12 (docs/trig_stops2/twin_rows2.py → twin_rows2.json)
- Rerun: TRIG-STOPS' six session-4 cases (`hw_twin._job`, sear spring 43.4 / 56.0 N·mm, nut stop 42.0-43.7, sear
  close stop 0.8-3.2).
- The steel-nut spec has the tooth's centre-plate outline added to the sear's `sear_vs_nut` rings, the outline the
  nut can touch.
- **Result: all six rows are identical to TRIG-STOPS'** (`vs_trig_stops_s4 [new, TRIG-STOPS]`, `rules_equal` true
  in every case):
  - captured and released;
  - break 3.21 / 2.94°, hold −4.5°;
  - R1 1.379, R3 0.879, R4 0.595 / 0.619 mm;
  - pull 19.1 / 14.4 N, R12 32.93°.
- The tooth is outside every latch contact (≥ 0.2 mm from the nut in all poses), and the latch twin is quasi-static,
  so the sear's extra 2 g does not enter it.

## 6. TRIG-HOLD's creep setting
- Not moved. The creep is set by the nut-sear-trigger contact chain and the sear's bending between the nose dowel and
  the pivot (SEAR-7075B: 3.97-4.01° for the 4140 sear).
- The tooth sits above the head, outside that load path. It adds material, so it can only stiffen the sear.
- Bench test 5 stays the check and backs off above 4.0°.

## 7. CAD steps for STOPS-CAD (replace TRIG-STOPS §4b's steps where named; nothing applied)
1. **Check first in SolidWorks** (read only): TRIG-STOPS §4b step 1, unchanged. The sleeve's OD and length are as in
   design S.
2. **Plates (all six)** (CAD-D5's stop-hole sketches: OutPlateV2 Sketch7, MidPlate2 Sketch10, MidPlateV2 Sketch19):
   - **sear-stop dowel Ø3 H7 at B(−202.50, 14.18)** (drill Ø2.9, ream; walls 1.92). This replaces §4b's B(−202.25,
     14.5);
   - delete the Ø2 H7 sear-stop hole at B(−200.05, 14.44). It is 2.46 mm from the new hole: the holes overlap;
   - pin D Ø2 → Ø3 H7 at B(−208.0, 12.0) as §4b.
3. **Sear: design S's lobe step**, unchanged (§4b step 3: arcs R4.95 about the pivot and R3.45 about B(−202.25, 14.5),
   cut from the −y face to y +3.25).
4. **Sear: the tooth**, a new outline added to the profiles. Outlines in `docs/trig_stops2/tooth_cad.json`, part sketch
   frame (u, v) as CAD-D2: x_B = Sx + v, z_B = Sz − u, S = (−195.4327, 9.5901).
   - **Centre plate:** union the `centre` outline with Sketch1's profile.
   - **Cheeks:** union the `cheek` outline with CheekSketch's profile. Cheek-Mirror gives the +y cheek the same tooth,
     which is harmless: in the rib's plane it clears the bare dowel and leg S1, as checked in 2D.
   - The face is the **arc R 3.30 about part (u, v) = (−7.862, −2.961)**, concave. Outside corners r 0.5. Where the
     tooth meets the old outline, fillet the inside corners with the cutter's radius and re-check the 0.2 mm
     clearances (step 7).
   - **Machining:** 2D profile through each plate, the same set-up as the plate's outline.
     - Ø3 or Ø6 end mill (the hollow is R 3.30), finish pass on the hollow.
     - The tooth's thinnest part is the hollow's upper lip (about 1.8 mm at z 16.5), well over the 0.3 mm edge rule.
5. **Sleeve (new printed part, replaces §4b step 4's sleeve):**
   - TPU, OD 6.5 ± 0.1, 8.85 mm long (y −6.0..+2.85), +y end chamfer 0.3 × 45°, as §4b;
   - **bore 2.9 (press fit on the Ø3 dowel), its centre 0.40 mm off the OD centre**: walls 2.15 / 1.35 mm;
   - a small notch on the +y end face at the thick side (the mark);
   - print standing, 100 % infill, from the reel test 0b accepts.
   - Fit: push it on with the mark (thick side) toward the sear's head, up and forward at 52° from +x in frame B,
     ±15°.
   - The dowel is an ISO 8734 3 × 24 hardened, pressed in the plates as before.
6. **Spring, pin D, spacers:** §4b step 5, unchanged.
7. **After the edit:**
   - interference detection over the sear's swing +3.2..−48.6° and the nut's, at the latch and through the release:
     the tooth keeps ≥ 0.2 mm from everything except the sleeve beyond −33.9°;
   - opening, the sear meets the sleeve at −33.9° ± 0.5; closing, the trimmed lobe still meets it at +1.9°;
   - inventory_diff; flat_mill_check on the six plates and the sear.

## 8. Bench sheet (docs/trigger_hw/bench_sheet.md)
- **Test 0b:** accepted band now 54.3-143.5 MPa, and the sear sleeve is long-life over all of it. The "54.3-90.7: wear
  part" clause is replaced.
  - Over 143.5 still fails: the sear dowel at 408 N is judged at 25 000 cycles (Decision 3).
  - The test sleeves stay centred (OD 6.5, ID 2.9, 10 long): it is a material test.
- **Test 0c and assembly step 5:** the eccentric sleeve's mark is added.

## Decisions
1. **Tooth on all three plates plus an eccentric sleeve.**
   - Alternatives, with their numbers in §2:
     - OD 8 sleeve: no position fits;
     - raising the centre plate under the old contact: 0.49 at 408 N at the floor;
     - tooth with a centred sleeve: 0.409;
     - eccentric sleeve alone: does not stop the sear;
     - moving the rib or the spring to free the +y plane: reopens TRIG-STOPS' sessions 2-3, where the leg seat cost
       days;
     - a harder reel: raises a floor already set, and a reel is Gabriel's purchase.
   - The pick keeps design S's sleeve place, OD, lobe step, spring, pin D and nut stop. It changes one outline on the
     sear's plates (approved 12-14: "changing the sear's shape") and moves one plate hole by 0.4 mm.
2. **The tooth goes in the cheeks' sketch too, not only the centre plate.**
   - Centre plate only: about 0.40 at 408 N, no margin. With the cheeks: 0.358.
   - It only adds steel to the cheeks, outside the latch path, so S9'/S12 cannot rise.
   - CheekSketch is mirrored, so both cheeks get it. The +y one is idle and harmless.
3. **The stop dowel is judged at 25 000 cycles (DESIGN_LOCK §2, 5 000 shots × 5).**
   - At that life it is allowed 992 MPa: an `assumed` S-N line from 0.9 Rm at 1e3 to TRIG-STOPS' Se 520 at 1e6,
     Goodman to R 0, Rm 1300. TRIG-STOPS used the infinite-life 743 MPa.
   - The hollow puts more force into the dowel than design S at the stiff end: 796 MPa at 408 N on a 143.5 MPa reel.
   - On the 25 000-cycle basis test 0b's band stays 54.3-143.5 (u 0.80). On the old basis its top would drop to
     122.5 MPa.
   - Keeping the bench numbers that Gabriel and the bench sheet already carry disturbs least, and the life basis is the
     lock's.
   - If an auditor prefers 743, the only change is test 0b's top: 143.5 → 122.5.
4. **Running clearance 0.2 mm and swing −47..+3.5° for the tooth's trim.**
   - 0.2 is TRIG-HW's rule.
   - −47° covers the deepest swing with the sleeve fitted (−40.9° at 600 N on the floor reel) with margin.
   - With the sleeve missing the bare dowel stops the sear at −48.6°, and the tooth is still 0.35 mm from the
     Tensioner there.
   - An earlier pass at 0.3 mm and −50° cost the hollow's upper part (strain 0.42).
5. **Sleeve orientation held by its press fit and the hollow's grip, not by a key.**
   - A key needs a D-flat on a hardened dowel or a second hole in plates with 1.9 mm walls.
   - The physics says a shot cannot turn it (§4): a wrong fitting is the only way, and ±15° costs 0.005.
   - The worst wrong fitting the coil allows (41°) gives 0.411 on the floor reel, 3 % over long life; 600 N stays at
     0.52 < 0.60. Checked in test 0c and at each inspection.
6. **Design energies rerun with the tooth's inertia**, not reused from TRIG-STOPS: +6 % at 600 N. The rows use the larger.

## Files
- `docs/trig_stops2/verify_contact.py` → `verify_contact.json`: the finding on the CAD plates and the twin outline.
- `ring_law.py`: the sleeve law for any face, with a flat-face check against TRIG-STOPS.
- `geom2.py`: plates, lobe step, tooth and trims.
- `scan_od8.py` → `scan_od8.json`: no room for OD 8.
- `stops2.py` → `stops2.json`: geometry, laws, release, design rows, sensitivity, checks. About 8 min, one process.
  Log in `audit_out/trig_stops2/stops2.log`.
- `tooth_cad.py` → `tooth_cad.json`: tooth outlines for CAD.
- `twin_rows2.py` → `twin_rows2.json`: latch rows with the tooth. 3 workers, a few minutes, after `stops2.py`.
- No FE solve, nothing registered in `data/fe_fields/manifest.d`.
