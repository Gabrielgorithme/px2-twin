# TRIG-CHK2 handoff: nut closing on the real midarm eye, insert peel, thin sections

Verification only, on the TRIG-03 final layout (`docs/trigger_v3/trigger_v3_trig03_final_spec.json`, v3b16, nut bore B(-185.9867, 16.0)). No rule, threshold, test or part was changed.
Loads are `simulated` (2D latch twin, v3b16 envelope N_ns); stresses are `assumed` (2D plane-strain FE and hand calcs); the adhesive constants are `assumed`. Nothing here has been measured.

**Verdict: two FAILs need Gabriel (sections 1 and 2); the thin-section table (section 3) has no stress failure.**

| check | result | governing number |
|---|---|---|
| R12 closing with the real midarm eye | **FAIL** | the eye blocks the nut at +1.34° (twin: −4.58°): no capture at μ 0.05 / 0.15 / 0.30; closer bushing 0.39 mm into the nut |
| Insert peel, AUDIT_STANDARD §E ("never peel") | **FAIL** | nut insert, deep floor 1 bond-thickness from the inboard end: **166 MPa** tension (t 0.05, E_a 3, walls unbonded, 600 N, μ 0.30), converged 164.8 / 166.1 / 166.8 MPa over 3 meshes |
| Thin sections < 2.0 mm (nut 7075-T6, sear 4140, trigger halves 7075-T6) | listed, none over its limit | least margin: nut insert tip 758.3 MPa vs 763.5 (TRIG-03 FE); nut bore ligament 1.127 mm at about −152 MPa nominal |

---

## 1. Nut closing on the real midarm eye (R12)

Script: `docs/trigger_v3/trigchk2_closing.py`. Results: `docs/trigger_v3/trigchk2_closing_tables.json`.

**Model.** The twin closes the nut with the closer rod and closer bushing. At the rear pin it uses a legacy R3.0 "rear bushing". In the CAD, the only body at the rear pin inside the nut band (nut |y| ≤ 3.30) is the PlateMidarmV2 / _M thin zone, |y| ≤ 2.5 after CAD-03 centring. The script replaces the rear bushing with the real midarm outline: the y-slab section from `data/cad_snapshots/2026-11-30_trigger_zone_envelope.json`, the R4.0 eye blending into the plate profile. The outline turns with the real linkage (P(−229.89, 6.0), crank R86.4, midarm L125.4; +21.6° at the rear stop) and is wrapped around `latch_contact` at run time. A static frame-B overlap check agrees with the sim's frame mirroring (nut at its rear-stop angle: 0.38–0.42 mm² overlap).

| variant (517 N; 600 N for the fixes) | μ 0.05 | μ 0.15 | μ 0.30 | interference during closing | min push | nut at rear stop |
|---|---|---|---|---|---|---|
| twin as audited (R3.0 rear bushing) | captured | captured | captured | 0 | 32.93° | −4.58° |
| **real eye, CAD R4.0** | **not captured** | **not captured** | **not captured** | **0.39 mm** (closer bushing into nut) | 32.93° | **+1.34°** |
| real eye, TRIG-22 Ø5 option (R4.75) | not captured | not captured | not captured | 0.39 mm | 32.93° | +1.34° |
| real eye, no closer rod / bushing | not captured | not captured | not captured | 0 | n/a | +46° (eye never reaches the open nut: 1.58 mm away) |
| fix (a) eye relieved, R4.0 and R4.75 | captured | captured | captured | 0 | 32.93° | −4.58° |
| fix (b) nut relieved, against R4.0 and R4.75 | captured | captured | captured | 0 | 32.93° | −4.58° |

- **The contact is not the R4 eye circle.** It is the plate profile just behind the eye, 5.4 to 6 mm from the pin, where the eye blends into the top edge. It meets the nut's bottom R8 periphery at B(−188.5, 8.4). That is why growing the eye to R4.75 changes nothing. Run 1's "relieve the eye to ≤ R3.3" (05_review.md, a circle about the pin) does not describe this geometry.
- The 0.038 mm reported at μ 0.30 in every captured row is at t = 120 mm, during firing, not closing. It is TRIG-03's inherited dry-μ 0.30 string-squeeze report, and that case does not release on any route.
- R12 margin with either fix: push 32.93° against 12° (+20.9°). This number comes from the closer bushing, the same as in TRIG-03.

**Fixes (both run in the sim, 0.3 mm clearance = the twin's `midarm_clear_mm`):**
- **(a) Relieve the midarm top edge behind the eye:** 1.51 mm² per plate, at most 0.96 mm deep (0.66 mm with no clearance). The eye ring is not cut: the least ligament stays 2.42 mm at the Ø3.1 bore. On TRIG-22's Ø5 option (R4.75 eye, Ø5.1 bore) the relief takes the ring to R4.29, leaving **1.74 mm (< 2.0)**. This is a PlateMidarmV2 / _M edit, on Gabriel's own midarm edit list.
- **(b) Relieve the nut's bottom periphery:** 1.03 mm², at most 0.96 mm deep (0.66 mm with no clearance), inside B x −190.14…−187.89, z 8.39…9.86. The 7075 under the pocket floor stays ≥ 2.69 mm and the cut is 4.91 mm from the bore. It works against both eye sizes. Insert peel moves from 166 to 169 MPa (+2 %).
- **(c) Make the eye the closer by design:** not available today. The eye never touches the open nut (1.58 mm gap at the rear stop), so a new eye lobe would have to reach the nut's front face. Not sized.

**Other items in the spec.**
- *Closer bushing orientation:* CAD-03 and CAD_CHANGES_2026-12-01 (`closer_bushing_warning`) already record it. In its modelled orientation (5.9 mm tall in the 4.2 mm `Parallel14` slot) it cannot ride the straight slot. It must turn with its long side along the slot. The twin still uses the legacy `bush_upper_plate_C` polygon. Not re-derived here.
- *Physical nut stop (Ø3 dowel in the "empty MidPlate2 hole B(−184.79, 19.82)"):* this does not exist. CAD-12 shows the "hole" is the concave R1.5 face of `Fillet2` on SliderBody_MidPlate2, at |y| 7.5…10.5, outside the nut band (±3.3). A dowel there cannot stop the nut. No stress is computed for a part that cannot touch.
- *CAD-03 rear-stop interference between PlateMidarmV2 and the trigger halves* (271.7 / 262.4 mm³, CAD-03 report): that was the CAD trigger. The v3 trigger cuts the midarm keep-out (`trigger_v3_midarm_keepout.json`, 0.3 mm clearance), so it is not a closing item.

## 2. Bonded inserts in the normal direction (peel)

Script: `docs/trigger_v3/trigchk2_peel.py`. Tables: `docs/trigger_v3/trigchk2_peel_tables.json`.

**Model (nut catch insert).** 2D plane-strain continuum: the steel insert (TRIG-03 §4.3 geometry: 1.25 heel, 0.80 tip, root land, 0.25 chamfer), a continuum epoxy layer, and 7075-T6 on the **real nut outline**. The nut lip is free on the R8 periphery and clamped toward the pivot (clamp at s −5.5 / −6.0 / −6.5 moves the result 188 → 175 → 166 MPa at the end cell and 124 → 120 MPa at 0.2 mm in). The load is an elliptic Hertz patch, a = 0.05, of N_ns / 6.4 mm at each dowel position s −0.015 … 1.345, plus friction ±μN. Both friction directions are run at every position: latched, creep out and in, release slide, pull-away. The sweep covers t 0.02 / 0.05 / 0.08, tip fit 0 / +0.02, E_a 2 / 3 GPa, ν 0.38. The walls (inboard end, shoulder face) are run either bonded ("butter floors and walls") or unbonded.
**Equilibrium check:** floor bond normal forces sum to −158 N/mm, against 158 N/mm applied.

**Winkler recovered as the limit, and why Run 1's number is replaced.**
- Winkler springs on the same insert give **32.5 / 41.0 MPa** at 600 N, μ 0.30 (t 0.05 / 0.02), in the range of Run 1's 37–57.
- The continuum on a rigid pocket gives **27 / 38 MPa**.
- Hetényi's semi-infinite beam (0.134 Pβ) gives **27.5 / 34.6 MPa** by hand.
- The real 7075 lip under the insert is a cantilever from the nut body. Under N_ns it bends, and the steel insert bonded on its tension face behaves like a doubler: the peel and shear peaks sit at the insert's inboard end (s −3.90), where the lip root is. The rigid and Winkler models cannot see this.

**Nut catch insert, 600 N (517 N in brackets), envelope over t / fit / E_a, cells more than one bond thickness from a bond end (the corner cell is singular):**

| walls | line | peel tension MPa, μ 0.05 / 0.15 / 0.30 | compression MPa (allow 70–100) | shear MPa | length in tension |
|---|---|---|---|---|---|
| unbonded | deep floor (heel) | 88–150 / 99–174 / **119–213** (102–184 at μ 0.30) | ≤ 63 | **129–384** | 1.25–1.31 mm |
| unbonded | tip floor | ≤ 3 | **276–451** (tip-end bond corner, dowel at s 1.2–1.345) | ≤ 129 | ≤ 0.08 mm |
| bonded | inboard wall | 416–822 / 450–885 / **505–988** | ≤ 114 | ≤ 126 | 1.16 mm (whole wall) |
| bonded | shoulder wall | 95–123 / 99–129 / 106–139 | — | ≤ 27 | 0.39 mm |
| bonded | deep / tip floor | 13–39 / 9–20 | 35 / 458 | 66 / 131 | 2.94 / 0.55 mm |

- **Convergence** (h_min 0.02 / 0.01 / 0.005, 2 / 4 / 8 bond rows, about 10k / 31k / 103k nodes):
  - Unbonded walls, nominal (t 0.05, E_a 3): deep-floor peel 164.8 / 166.1 / 166.8 MPa.
  - Unbonded walls, t 0.02: 234.0 / 214.6 / 211.3 MPa.
  - Bonded walls, inboard wall: 695 / 688 / 694 MPa (t 0.05) and 985 / 988 / 983 MPa (t 0.02).
- **Tension at the latch itself** (s −0.015, μ 0.30, unbonded walls, nominal) already reaches about 109 MPa on the heel. The deep floor is in tension in every phase: latched, both creep directions, release and pull-away.
- **Tilt (2–5.6 mrad):** the line load at one y end is ×2.62 / ×4.39 (`handcalc_review.misaligned`). That factor applies to the contact-local values (tip compression). It is not applied to the lip-bending peel, which comes from the whole lip moment.
- **Meaning:** every bond line in this joint goes into tension. The magnitude is far above any epoxy's tensile strength (about 30–50 MPa, `assumed`), so the heel bond, or a wall bond if the walls are buttered, should be expected to crack at the first full-load cycle.
  - The R9c average-shear rule (9.47 MPa at 983.8 N) is still met, but the peak shear at the heel is 129–384 MPa. R9c is not edited here.
  - With the heel debonded, TRIG-03's "bond-lost, s ≤ 0.6" FE case is the remaining state. Past s ≥ 0.94 the insert has no equilibrium without the bond (TRIG-03 tipping cases), and that is exactly where Gabriel's epoxy-only retention relies on the bond.

**Other bonded inserts:**

| insert | method | peel (600 N) | compression | note |
|---|---|---|---|---|
| Trigger blade 0.65 in the 0.50 pocket (N_st 418.3 N on 5.4 mm, pre-break max) | Hetényi end-load beam on a rigid pad, checked against the nut continuum within 2–10 % | **15.8 / 19.8 MPa** (t 0.05 / 0.02), at about 1.5 mm from the release end | end pressure 2Pβ ≈ 236 MPa, above the 70–100 allowable | lower bound: the 1.2 mm 7075 pad's own bending (the nut-lip effect) is not modelled. **FAIL §E** |
| Sear tail dowel Ø2 in a > 180° seat (227° wrap, 0.6 proud) | Winkler ring, M(E_a) and G_a, rigid 4140 and dowel | **13 MPa** at the seat lips with the load on the seat axis, 26 MPa with it 30° off | 32 MPa | the dowel is captive in the plane (wrap > 180°), so lip debond does not change the load path. It is still tension under §E. |

**Fixes for peel (numbers at 600 N, μ 0.30):**
- **(a) Capture the nut insert's heel mechanically** (undercut or dovetail inboard wall, or a 7075 hook over the heel). The capture must hold about **442 N** of lift at the inboard end (381 N at 517 N). The bond then carries only shear and compression. This reopens Gabriel's 12-02 20:40 epoxy-only decision, so it is his call.
- **(b) No bonded insert: an integral catch.** Make the nut in one piece from through-hardened tool steel, with the same outline and tip. Bond peel goes away. The tip carries TRIG-03's 758.3 / 880.0 MPa against 763.5 / 1000 (valid only if Sut ≥ 2000 MPa). It must be ground or wire-EDM cut (not the Genmitsu), and it changes the lock's nut material (7075-T6).
- **(c) Not enough alone:**
  - A 4140 nut body with the bonded insert: peel 67–171 MPa.
  - A softer, thicker bond (t 0.08, E_a 2): 119 MPa.
- The trigger blade and the tail dowel need the same choice. Options: blade captured in an undercut pocket, or accept the captive tail dowel as is.

## 3. Part sanity: loaded sections under 2.0 mm

Method:
- Morphological opening with R1.0 on the final spec outlines (spec arrays, frame B).
- The pin bores and dowel holes are added as circles.
- Every component under 2.0 mm is listed with its load path.

Materials per DESIGN_LOCK §3: nut 7075-T6 (Sy 503), sear 4140 heat-treated (Sy ≥ 655 normalized, `assumed`), trigger halves 7075-T6.

| part / location (frame B) | section mm | loaded by | stress (600 N unless noted) | limit / status | why it is that thin |
|---|---|---|---|---|---|
| Nut: catch insert tip (steel, s 0.94–1.445) | 0.80 (0.79 min) | N_ns at the catch edge | TRIG-03 FE 758.3 MPa at 517 N, W 6.4 (843.6 MPa/kN class); 880.0 MPa at 600 N | 763.5 fatigue / 1000 static: margin 0.7 % / 12 % | 0.45 rebate over the 7075 step (R5 backing); TRIG-03 auditor: face mesh conservative |
| Nut: 7075 step under the tip, outboard of s 0.94 | 0.0–1.0 (runs out at R8) | tip bearing | bond/7075 contact 276–451 MPa at the tip-end bond corner (section 2) | above R9b 250 (rule not edited); R5 < 1.0 here (known since TRIG-03) | R8 periphery crosses the step top |
| Nut: pivot-bore ligament to the outer land relief | **1.127** | sear-load bending through the nut (auditor TRIG-03.5) | −152 MPa nominal (beam cut, 600 N env), −300…−460 MPa with a hole Kt of 2–3; 50 % overload −228 nominal | Sy 503 compression: SF 1.1–1.7 at Kt 3–2 | R11 relaxed by TRIG-03 (s_in 3.90 for R9c length); FE not run here |
| Nut: front horn of the string hook, z 25–27 | 1.89–1.97 (1.09 at the tip, z 28, unloaded) | string bearing (600 N) | bending at z 24.05 on the two cheeks (3.6 wide): 171 MPa, with shear von Mises 211 MPa | Sy 503: SF 2.4; 0.1 under → 186 MPa | CAD NutV2 outline (lock §2), R1.5 groove + 3 mm slot |
| Nut: bottom periphery cusp B(−188.5, 8.4) | 0.61 (corner) | no load path (convex corner) | — | — | NutV2 outline; removed by closing fix (b) |
| Nut: land-relief shoulder corner B(−188.8, 14.6); edge slivers at (−189.8, 17.8 / 19.9), (−188.3, 13.8) | 0.18–0.48 (corners) | no load path | — | filed square shoulder: machinability only | engrave + file features |
| Sear (4140): pivot boss wall (R3.05 about Ø3.05) | **1.525** | pivot reaction ≤ N_ns + N_st = 1430 N, 10.5 mm wide | lug net 45 MPa, with Kt 3 about 134 MPa; bearing 45 MPa | Sy ≥ 655: SF ≥ 4.9 | boss fixed by the midarm keep-out arc R9.4 |
| Sear: lock-pin hole wall (Ø1.5 at r 4.3) | **1.548** | lock pin ≈ 812 N (pull_model R9d: 229.7 MPa double shear) | bearing 77 MPa, tear-out 37 MPa | SF ≥ 8 | pin radius fixed by the cheek layout |
| Sear cheeks: nose-dowel hole wall (2 × 1.75) | **1.797** | N_ns 1011.5 N | bearing 94.0 MPa (R9b), root bending 164.6 MPa (R9d), +3 % for the TRIG-03 envelope | 250 (R9b) / Sy ≥ 655 | TRIG-03 note (≥ 1.798) |
| Sear: tail-dowel seat wall (R2.0 boss − R1.0 seat) | 1.0 | N_st 418 N into the seat | bearing 23.1 MPa (R9b); wall in compression | SF > 20 | 227° wrap for capture |
| Sear: corner wedges at (−201.5, 1.1) and (−198.0, 2.0) | 0.32–0.49 | no load path | — | machinability | keep-out arc R9.4 meeting the seat-boss tangents |
| Sear: CAD Ø1.6 blind hole (0.201 mm mouth / 1.167 mm floor) | — | — | — | **not in the v3 sear**: the mouth B(−206.53, 12.53) is 4.9 mm outside the v3 outline | the spring seat must be re-placed in the trigger CAD task (Run 1 options: wall 1.0 / Ø1.2 / tail flat) |
| Trigger: pocket end wall at the blade release end, B(−198.6, 0.5) | 0.55 | blade drag only if the blade bond is lost (μN_st 125 N) | bending about 115 MPa, bearing 46 MPa | Sy 503: SF 4.4 | face-plane clearance R3.5 around the blade |
| Trigger: sliver at the blade's lower end, B(−199.3, −1.6) | 0.18 | none while bonded | — | **machinability: will break off** (engrave + file) | same clearance cut |
| Trigger: rear tab at the Ø4.2 × 1.0 spot face, B(−226.5, 7.7 / 5.9) | 0.13–0.38 (edge slivers); 2.19 under the spot-face floor | spring seat only (nothing modelled bears on it, CAD-09) | — | not loaded | CAD spot face, |y| < 2.1 |
| Trigger: pad corner at the cut line, B(−195.2, −3.1); near the sear clearance B(−206.6, 7.5) | 0.47 / 0.64 (corners) | no load path | — | — | keep-out chord / sear clearance cut |

**R9c on TRIG-03's final width** (bond alone, μ 0.30, worst chamfer length 4.8686 mm):
- N_ns 983.8 N: **9.47 MPa** at w 6.4 (margin 5.3 %), 9.18 MPa at w 6.6.
- N_ns 847.7 N: 8.16 / 7.92 MPa.
- At the segment rule length (4.9186 mm) and 983.8 N, w 6.4: 9.38 MPa.

## 4. Reproduce

```
python docs/trigger_v3/trigchk2_closing.py twin,eye40,eye475,eye40_only 517            # about 1 min, 4 workers
python docs/trigger_v3/trigchk2_closing.py eyerel,eye475rel,nutrel,nutrel475 517,600   # about 3.5 min
python docs/trigger_v3/trigchk2_peel.py                                                # about 2 min, 4 workers
```
