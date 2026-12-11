# BOLT-WING: winglets (vanes) on the bolt: where they fit, three options, one recommendation

Gabriel 12-10: "add winglets to the bolt". This is a study only. Nothing in the CAD, the twin code or `bolts_v1.json` changed.

- Frame B: x forward, y left, z up, in mm. φ is the vane's angle round the bolt, measured from straight up and positive towards +y.
- ξ is the distance along the bolt from the tang's rear face, which sits at x −181.635 at the latch (BOLT-G).
- Scripts and full outputs are in `docs/cad/BOLT-WING/`:
  - `clearance.py` → `clearance.txt` / `.json`
  - `options.py` → `options.txt` / `.json`
- Run them with `PYTHONPATH=. <venv python> docs/cad/BOLT-WING/<script>.py` (5 s and 12 s).

Labels used below:
- **CAD**: read from the CAD export `2026-12-07_p2` (CAD-Z, Load pose: string latched, carriage stowed).
- **simulated**: twin models.
- **assumed**: design values and hand calculations.

## 0. What governs, in three lines
- **No room below the bolt.** The bolt lies on the BoltGuide. Ahead of the guide, the FrontLock, both MidPlateV2 and the FrontSpacers fill the space below the bolt axis all the way to the frame front (x 9–14). The bolt tip is at x 2–20. So every vane must sit in the upper half.
- **The BoltHold arm decides how far back a vane can go.** Its foot and body sit straight over the shaft (|y| ≤ 1.5) up to x −154.80. So a top vane cannot start further back than that.
- **Stability.** The bare bolts are solid uniform rods with FOC +0.5 %. Without vanes their centre of pressure is at the nose, so they are statically **unstable** by −17 to −19 calibres (assumed, Barrowman). The vanes alone provide the restoring moment.
- **Upstream choices still open** do not change any of this. The bolt length per target mass, the string, and the vane material move the numbers by a few percent and do not move the layout.

## 1. Clearance table (CAD scan + simulated string)

### Method
The bolt only moves forward along its own axis. So a vane point at (r, φ) whose trailing edge is at x_v at the latch sweeps every x ≥ x_v at that (y, z).

- For each part, `clearance.py` finds X_last: the frontmost x of that part on the line through that point.
- It checks 8 more points round each vane point at 0.5 mm, so a 0.5 lateral pad is built in.
- The vane is clear of a part when x_v > X_last.

Bolt axis: the trough bottom line + 2.5 (BOLT-G), so z_axis = 25.50 at the nock.

### Where a vane can and cannot go

| sector (φ from top) | r 2.6–4 (vane root) | r 4–16 | governing part | earliest trailing edge x_B (ξ) | verdict |
|---|---|---|---|---|---|
| 0° (top), \|y\| ≤ 1.5 | BoltHoldArm foot −160.44 … −159.03 | arm body −158.0 … **−154.80** (r ≥ 8) | BoltHoldArm (CAD) | > −154.80 (ξ > 26.84) | **free ahead of the arm** |
| ±30° | BoltHoldArm −160.84 … −160.17 | free | BoltHoldArm (CAD) | > −160.2 at the root | free ahead of the arm |
| ±45° | NutV2 −180.02 … −180.81 | free | NutV2 (CAD, frozen nut) | > −180.0 (ξ > 1.6) | **free** |
| ±60° | NutV2 −179.75 … −180.20 | free | NutV2 (CAD) | > −179.75 (ξ > 1.9) | **free** |
| ±90° (in the string plane) | NutV2 −179.40 (r ≤ 3) | parts free | the **string** (simulated) | its centreline reaches ξ 8.2 / 17.5 / 23.3 at \|y\| 6 / 10 / 12.5 | possible but tight; not used |
| ±120° | BoltGuide −13.44 … −12.89 | MidPlateV2 / FrontSpacer / OutPlateV2 to +10.9 … +13.9 | frame (CAD) | > +13.9 | **blocked** |
| ±135°, ±150°, 180° | BoltGuide −12.9, FrontLock +9.2 … +12.5 | FrontLock / MidPlateV2 / FrontSpacer to +14.0 | frame (CAD) | > +14.0 | **blocked** |

### Other clearances

**String.**
- Over the whole stroke, brace to full draw (simulated, the twin's `p2_sized` draw_force), each string half leaves the nock swept 1.0–66.7° forward of the y axis.
- Its centreline sits 0.11–0.57 below the bolt axis (BAL-08), so its top is at most 1.39 above the axis.
- A vane in the upper half at |φ| ≤ 60° has z ≥ 0.5 r above the axis. It could only reach the string at its root (|y| ≤ 2.6), and there the string stays behind ξ 1.3.
- 3D check, vane surface to cord surface over the whole stroke (Ø3 cord, string centre at the high end, 0.11 below the axis):
  - options A and B: **4.36 / 4.46**;
  - option C: **6.96**.

**Nut.** NutV2's swept circle (r 13.44 about (−185.99, 16.0)) reaches x −172.55. That is 20.1 behind the vane trailing edge at ξ 29. The vanes never meet the nut, open or shut.

**Carriage.**
- It is stowed when the bolt goes in, and the stowed pose is in the scan. Result: free.
- The bolt cannot be on the guide while the carriage moves:
  - at the rear stop the SliderSpacer covers x −181.37 … −174.27 down to z 27.40, below the tang top (27.50);
  - the stow swing goes down to z 25.83 over zone B, 2.2 below the top of the Ø5 shaft (BOLT-G_design §1, CAR-W).
- So the sequence is: cock, latch, stow, then load. Vanes on a bolt never meet the moving carriage.

**Strings and cables in the CAD.** The cables stay ≥ 30.95 from the bolt axis between x −186.6 and +40 (CAD, Load and Preload).

**Bolt roll in the guide.** The flat tang (2.5 wide) in the nut's 3.0 groove allows about ±8° of roll (hand geometry, assumed).
- With roll, a ±60° vane reaches at most ±68°.
- The nearest blocked direction (±120°, the BoltGuide) is still 52° away.

### Vane station chosen
All vanes share one station: trailing edge at **ξ 29 (x_B −152.64)**.
- It is **2.17 mm ahead** of the BoltHoldArm front face (−154.80) when the bolt is seated.
- It is the rearmost station a top vane can use with a hand-loading margin (Decision D2).

## 2. Options (labels per cell)

Common to all options:
- Vane trailing edges are in line at ξ 29. The leading edge is swept, a trapezoid of root chord c_r and tip chord c_t.
- Height is measured from the shaft surface.
- Speed comes from the twin's own `shot_energy` rows of the default build `p2_sized`: E_shot 14.31 J, EA 300 kN, ζ 0.05, interpolated in log mass. Bare rows are B154 48.62, B250 40.27, B400 32.60 m/s.
  - Cross-check: `launch()` on the rebuilt path gives the same Δv to ±0.01 m/s.
- Stability: Barrowman (1967, NAR TIR-33).
  - Nose cone C_Nα 2 at 2/3 of its length.
  - Fin term with interference factor 1 + r/(s + r).
  - A fin at φ counts cos²φ in yaw and sin²φ in pitch; the weaker plane is reported.
  - "Body lift" adds slender-body crossflow lift (Galejs, K 1.5) at α 5°, the pessimistic case.
  - Criterion (assumed, rocketry rule of thumb for slender bodies): ≥ 2 calibres **and** ≥ 10 % of the length.

| | A: Trident, printed | B: Trident, bought vanes | C: V pair, film | D: classic 3×120° with a cock vane |
|---|---|---|---|---|
| vanes, angles | 3 at 0°, +60°, −60° (assumed) | 3 at 0°, +60°, −60° (assumed) | 2 at +45°, −45° (assumed) | 3 at 180°, ±60° |
| stability per plane (Σcos²φ yaw / Σsin²φ pitch) | 1.5 / 1.5, equal | 1.5 / 1.5 | 1.0 / 1.0 | 1.5 / 1.5 |
| height × root × tip chord × thickness | 8 × 36 × 12 × 0.8 (assumed) | 8 × 38 × 12 × 0.6 mean (assumed) | 10 × 45 × 18 × 0.25 (assumed) | — |
| tip radius / span from axis | 10.5 | 10.5 | 12.5 | — |
| position (ξ) / x_B | 29–65 / −152.6 … −116.6 | 29–67 | 29–74 | — |
| material | PLA (PX2 Materials card 1.24, as the LimbClampSpacers); TPU 95A possible | moulded 1.5 in. low-profile plastic vanes, trimmed (ρ 1.2 assumed) | PET film 0.25 (ρ 1.39) with a folded 3 mm base tab | — |
| added mass (vanes + base + CA 0.02 g each) | **0.871 g, 13.4 gr** (assumed) | **0.492 g, 7.6 gr** (assumed) | **0.353 g, 5.4 gr** (assumed) | — |
| Δv, rods unchanged: B154 / B250 / B400 | −1.44 / −0.89 / −0.51 m/s (−3.0 / −2.2 / −1.6 %) (simulated) | −0.83 / −0.51 / −0.29 (−1.7 / −1.3 / −0.9 %) (simulated) | −0.60 / −0.37 / −0.21 (−1.2 / −0.9 / −0.6 %) (simulated) | — |
| bolt KE B154 / B250 / B400 (bare 11.80 / 13.14 / 13.77 J) | 12.08 / 13.24 / 13.79 J (simulated) | 11.96 / 13.20 / 13.78 (simulated) | 11.91 / 13.18 / 13.78 (simulated) | — |
| static margin, calibres / % of length: B154, B250, B400 | 6.33 / 16.1; 7.07 / 17.5; 5.90 / 16.1 (assumed) | 6.54 / 16.6; 7.15 / 17.7; 5.87 / 16.0 (assumed) | 5.94 / 15.1; 6.50 / 16.1; 5.16 / 14.0 (assumed) | — |
| same with body lift at α 5° | 4.87 / 12.4; 5.47 / 13.5; 4.75 / 12.9 (assumed) | 5.12 / 13.0; 5.60 / 13.9; 4.76 / 12.9 (assumed) | 4.73 / 12.0; 5.16 / 12.8; 4.24 / **11.5** (assumed) | — |
| FOC with vanes | −1.9 / −1.0 / −0.4 % (assumed) | −0.9 / −0.4 / 0.0 % | −0.5 / −0.1 / +0.2 % | — |
| frame clearance (worst) | top vane 2.17 to the BoltHoldArm (CAD) | same | ±45° vanes ≥ 27 to NutV2 (CAD) | the cock vane needs a slot through the BoltGuide, FrontLock and the MidPlateV2 gap to x +14 (CAD) |
| string clearance (simulated) | 4.36 | 4.46 | 6.96 | — |
| how Gabriel makes it at home | print the half-shell saddle (open below, φ −90…+90°, 0.6 wall on a Ø5.1 bore) on its back, vanes up, 0.4 nozzle, 2 perimeters; slide it on the shaft against a printed stop gauge at ξ 29, align the top vane with the tang flats, CA | buy 1.5 in. low-profile vanes; trim to 8 high on a printed template; glue with CA in a printed 3-slot jig indexed on the tang flats | cut film on a printed template, fold the tab, CA in a printed 2-slot jig indexed on the tang | — |
| verdict | **recommended** | good; lighter; needs a purchase and a jig | lightest; fragile film; least margin | **rejected**: it cuts 4 finished parts (Decision D1) |

### Sensitivity (B250, option A, one input at a time; `options.txt`)

| input changed | static margin | speed v | treatment |
|---|---|---|---|
| height 8 → 6 | −23 % | +0.4 % | governs |
| height 8 → 10 | +12 % | — | governs |
| root chord 36 → 28 | +10 % | — | governs; the shorter root puts the fin centre further back, with the trailing edge fixed |
| station ξ 29 → 40 | −26 % | — | governs: keep the vanes as far back as the arm allows |
| thickness 0.8 → 1.2 | −2.6 % | −0.7 % | **negligible, checked** |
| string EA 150 / 600 kN (B250) | — | Δv from the vanes −0.73 / −0.99 m/s, against −0.89 nominal | **negligible for the choice, checked** |

Speed changes stay under 1 % for every input above.

### Holding Gabriel's 154 / 250 / 400 gr

If the complete bolt keeps its target mass, the rod is shortened by the vane mass (`length_for_mass`). The twin's speed rows then do not change.

| option A, target mass held | B154 | B250 | B400 |
|---|---|---|---|
| rod length change | 196.5 → 180.7 | 201.9 → 191.9 | 183.8 → 178.1 |
| static margin | 5.13 cal / 14.2 % L | 6.29 / 16.4 | 5.46 / 15.3 |
| with body lift | 4.04 / 11.2 | 4.94 / 12.9 | 4.44 / 12.4 |

All three still pass both criteria (assumed).

## 3. Recommendation

**Option A: a printed trident.** Three PLA vanes, 8 high, 36 root chord, 12 tip chord, at 0° and ±60° on a printed half-shell saddle. The trailing edge sits at ξ 29 (x_B −152.64), and the top vane is aligned with the tang flats.

Why A:
- **It is the only way to get equal stability in pitch and yaw with every vane in the free upper half.**
  - Vanes at 0°/±60° act like the usual three at 120° (a vane at φ and one at φ+180° act alike), so they score 1.5 in both planes.
  - Option C's V pair scores only 1.0 in each plane.
- **Margin is ≥ 5.9 cal and ≥ 16 % of the length on all three bolts.** With the pessimistic body lift it is ≥ 4.75 cal and ≥ 12.4 %.
- **It clears everything:**
  - 2.17 to the BoltHoldArm;
  - ≥ 27 to the nut;
  - 4.36 to the string;
  - about 52° of roll before the guide.
- **It needs no change to any CAD part, the frozen nut, or the guide.**
- **It uses the FDM printer PX2 already relies on** (PLA LimbClampSpacers, TPU cushions), and the saddle sets the three angles by itself.
- **It cannot be loaded upside-down.** Turned over, the vanes land on the guide and the bolt will not seat.
- **Cost:** 13.4 gr, which is 0.5–1.4 m/s (1.6–3.0 %) at unchanged rod length. Bolt KE does not fall (+0.2 to +2.4 %), so the 11 J floor is unaffected. If the rod is shortened to hold the gr target, the twin's speeds do not change at all.

B is the fallback if printed vanes prove too brittle or too heavy. It is 0.38 g lighter and has the same layout, but it needs bought vanes.

## 4. Follow-up CAD and twin edit list (for a later task, not done here)

1. **`px2_twin/sims/bolt/bolts_v1.json`**: add a `vanes` block with provenance `assumed`:
   - count 3, angles [0, 60, −60] deg, trailing edge ξ 29.0;
   - root 36, tip 12, height 8, thickness 0.8;
   - saddle wall 0.6, bore 5.1, PLA ρ 1.24, CA 0.02 g per vane;
   - source this handoff.
   - Decide there whether 154/250/400 gr is the complete bolt (recommended: yes, `length_for_mass` net of the vanes, rods 180.7 / 191.9 / 178.1). Changing the target meaning is a lock decision: write it in DESIGN_LOCK §2 "Bolts".
2. **`px2_twin/sims/bolt/design.py`**:
   - `Bolt.volumes / mass_g / com_from_rear` include the vanes and saddle;
   - `length_for_mass` subtracts them;
   - FOC is reported with the vanes;
   - add a static-margin output (Barrowman, as `options.py` `barrowman`) to the bolt plugin rows, labelled assumed.
3. **`px2_twin/sims/bolt/sim.py` and its tests**: rows carry the vane mass and margin. Add a check `bolt_static_margin ≥ 2 cal and ≥ 10 % L`, WARN only (the criterion is assumed). Update the pinned masses and lengths in `test_sim.py` deliberately, in that task.
4. **`px2_twin/twin/service.py` `run_info`**: pass `bolt.vanes` through.
5. **`px2_twin/web/3d/shot.js` `buildBolt`**: add three thin trapezoid meshes (and the saddle half-tube) in the bolt group's local frame (+X from the rear face, axis y = z = 0, +Z up, rotation φ about +X). Check the result with numbers (vane tip positions in B at the latch and at exit), not a picture.
6. **`px2_twin/core/cycle_smooth.py`**: if anything there uses `BOLT_SHAFT_R_MM` as the bolt's swept envelope, the vanes widen it in the upper half to r 10.5.
7. **CAD** (needs_sw):
   - new parts:
     - `BoltFletch.SLDPRT`: the saddle and three vanes, PLA;
     - `Bolt_B250.SLDPRT`: the BAL-08 rod, Ti-6Al-4V, its length from item 1. No bolt exists in the CAD today.
   - Insert both in `PX2` Load at the seated pose: rear face at the latch, tang vertical, saddle at ξ 29.
   - Run interference against all parts in Load. Then confirm these minimum gaps against this study:
     - BoltHoldArm ≥ 2.0;
     - NutV2 ≥ 20;
     - string `LoadPrimaryString_ext` ≥ 4.0 at the latch;
     - BoltGuide ≥ 1.5 (the saddle edge at φ ±90° clears the guide's zone B wall top by about 0.66).
   - Make the Bolt part's length a configuration for B154 / B400.
8. **Drawing**: a one-page print-and-glue sheet for the saddle (bore Ø5.1, stop gauge at ξ 29, top vane on the tang flats).
9. **Later test (Gabriel)**: shoot a paper-tune or a 10 m group to measure flight. The margin here is a hand calculation.

## Decisions

- **D1: all vanes in the upper half; no cock vane in a groove** (option D rejected).
  - Alternatives:
    - (a) a slot through the BoltGuide (CAD-E done), the FrontLock and between the MidPlateV2 to x +14 for a bottom vane;
    - (b) horizontal vanes in the string plane.
  - Why:
    - (a) cuts four finished, costed parts, and section 0 says to disturb the least.
    - (b) leaves only 4.2 mm to the string at |y| 12.5 (simulated) and puts the vane in the string's plane at every frame.
  - The upper half is free of every part from ξ ≈ 2 (nut) or ξ 26.8 (BoltHold arm) forward (CAD).
- **D2: common vane station, trailing edge at ξ 29 (x_B −152.64).**
  - Alternatives: ξ 27.3 (top vane 0.5 from the arm), or side vanes further back (from ξ ≈ 3).
  - Why: one station keeps the saddle and the jig simple. A 2.17 mm gap to the arm tolerates hand loading and the string's latched x (−182.86 in `p2_sized` against −183.135 in the BOLT-G basis). Each extra mm forward costs about 2.4 % of margin, and moving 12 mm forward costs 26 %.
  - Side vanes further back would sit on the flat tang (ξ < 18), which is awkward to bond.
- **D3: 0°/±60° trident rather than a ±45° V pair.**
  - Why: equal stability in both planes (1.5/1.5 against 1.0/1.0) for 0.5 g more.
  - Margin with body lift: B400 4.75 cal / 12.9 % against 4.24 / 11.5 % for the V pair, which is within 15 % of the 10 % criterion.
- **D4: printed PLA (option A) over bought vanes (B) and film (C).**
  - Why: no purchase (money is Gabriel's call); the printer is already in PX2's process; the angles are built into one part.
  - B is the named fallback.
  - The speed difference A against B is 0.4 m/s on B250 (1 %), smaller than the string-EA spread of the bare B250 (−1.31 / +0.75 m/s over EA 150–600 kN).
- **D5: the speed is the twin's own `p2_sized` rows**, interpolated in log mass, cross-checked by a direct `launch()` on the rebuilt path. The direct call's absolute speed is 0.5 % off the twin's rows because it rebuilds the mass model outside `run_build`. Only Δv is taken from it, and it agrees to ±0.01 m/s.
- **D6: stability criterion ≥ 2 cal and ≥ 10 % L (assumed).**
  - The bare BAL-08 rods fail it badly (−17 to −19 cal), so this study is the first stability statement for the bolts.
  - FOC with vanes is −1.9 to +0.2 %. That is far below the 7–15 % usual for arrows, but the vane margin carries it.
  - A heavier point is a separate idea and is not needed for the margin.
