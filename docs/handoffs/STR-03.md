# STR-03 handoff: the Prototype 2 build on STR-14's cam D, with a fallback

Frame B, mm, N, J, deg. Every force, energy and strain is `simulated` (draw_force 1.4.0 with cam D passed as
`cam_polylines`; hand force from carriage_statics on the hook plates). E is `assumed` 35 GPa (30–40; forces and
energies scale exactly with E, positions and strains do not). Bolt efficiency η 0.65 is `assumed` (DESIGN_LOCK §2).
Nothing is measured.

Reproduce (about 2 min on 4 processes): `python -m px2_twin.sims.string_opt.build_pick --procs 4`. It writes
`docs/strings/build_pick_metrics.json`, `docs/strings/build_pick_draw_curve.json` and the two presets. Tests:
`px2_twin/sims/string_opt/test_build_pick.py`. The comparison rows (frozen cam, cam E) are STR-14's
(`docs/strings/cam_proposal_metrics.json`), not re-solved.

## 0. Decision and answer

**Gabriel, 2026-12-02 21:14, answer (c) to STR-03's first card:** keep cam D with 30 × 5 mm limbs and accept
about 9.9 J at the bolt, under the 11 J floor. The 0.77 % strain is not relaxed.

- **Pick: cam D (R11 cable circle) + 30 × 5 mm full-width stadium limbs.** Preset `str03_pick_camD_30x5`.
  It stores 15.24 J (13.06–17.41 J at E 30–40), which is **9.90 J at the bolt** at η 0.65, **1.10 J under the 11 J floor** (accepted, decision c).
  Every hard limit passes with margin:
  - force at the nut: 443 N worst, at the rear stop at E 40 (157 N under 600);
  - hand force on the hooks: 105.6 N at E 40 (14.4 N under 120).
- **Fallback: cam D + 25 × 5 mm limbs** (today's limb stack, no widening). Preset `str03_fallback_camD_25x5`.
  - It stores 12.51 J, which is 8.13 J at the bolt.
  - Same cam and **same strings**: its sized primary is 0.007 mm shorter than the pick's, well inside the build tolerance.
  - So the fallback costs only the limbs: use it if 30 mm strip or the widened clamp stack is not available.
- **Frozen cam, comparison row:** it cannot be built at 0.77 % on today's anchor. The string is slack at brace
  (Tp −9.8 N at E 35). It also exceeds both limits at E 40: 711 N at the rear stop and 140 N of hand force.
  - STR-13's best frozen-cam build (15.89 J, 10.33 J at the bolt) needs a new between-limbs bracket. It puts 607 N on the nut at E 40 and 667 N on the hooks at the rear stop.
  - Cam D gives 0.65 J (4 %) less with no anchor move, and 37 % less nut force.

## 1. Builds side by side

Columns E 30 / **35** / 40. "Nut" = string latched on NutV2 (x −183.135, kink y 3.5236). "Hooks" = string on the
hook plates, outer face y 10.0 (full draw, rear stop x −186.32). Hand = hook-held, at the ArmSpacer grip (R 216.77),
crank 140°, whole travel to the rear stop, outer face (inner face 8.1 in brackets, E 35).

| Build | Limbs, stack per limb | ΔU full draw J | On the nut, latched N | Hooks at full draw N | Hooks at rear stop N | Hand N | Brace Tp / Ts N, E 30 | Brace behind catch mm | Cam turn | Valid |
|---|---|---|---|---|---|---|---|---|---|---|
| **Pick: D, 30 × 5** | stadium, +5.0 outward | 13.06 / **15.24** / 17.41 | 283.8 / **331.1** / 378.4 | 317.8 / **370.7** / 423.7 | 332.6 / **388.0** / 443.5 | 79.2 / **92.4** / 105.6 [89.5] | 27.4 / 69.5 | 4.64 | 104.1° | yes |
| **Fallback: D, 25 × 5** | stadium, none | 10.73 / **12.51** / 14.30 | 233.0 / **271.9** / 310.7 | 260.9 / **304.4** / 347.9 | 273.1 / **318.6** / 364.1 | 65.0 / **75.8** / 86.7 [73.5] | 22.5 / 57.1 | 4.64 | 104.1° | yes |
| Frozen cam, 30 × 5 (comparison, STR-14) | stadium, +5.0 | 13.66 / **15.94** / 18.22 | 429.9 / **501.6** / 573.2 | 503.2 / **587.1** / 670.9 | 533.6 / **622.6** / **711.5** | 105.4 / **122.9** / 140.5 | **−8.4 / −11.6** (slack) | 3.84 | 74.7° | **no**: slack at brace; rear stop and hand over the limits |
| Frozen cam, 25 × 5 (STR-14) | stadium, none | 11.22 / **13.09** / 14.96 | 353.0 / **411.9** / 470.7 | – | 438.2 / **511.2** / 584.2 | 86.5 / **100.9** / 115.4 | slack | 3.84 | 74.7° | no: slack |
| Frozen cam, STR-13 best at 0.77 % (lock reference) | 30, bracket B(−120.0, ±78.1) | 13.62 / **15.89** / 18.16 | 532 at E 35, **607 at E 40** | – | 667 (E 35) | – | ≥ 5 N | – | – | over 600 N at E 40; needs a new bracket |
| Cam E (R12), 30 × 5 (STR-14 alternative) | stadium, +5.0 | 13.24 / **15.44** / 17.65 | 302.7 / **353.2** / 403.6 | – | 360.0 / **419.9** / 479.9 | 81.2 / **94.7** / 108.2 | 24.1 / 59.4 | 3.37 | 100.6° | yes; its post margin is thinner (STR-14) |

Pick and fallback: the strain is 0.770 % at full draw on both, with the string on the CAD Load path (kink 3.5236). The rear stop reaches 0.819 %, and the latched state 0.767 %. Work minus ΔU is 2 mJ.
- The primary leaves its track 88.0–95.4 mm from the fixed point, which is 12.9 mm inside the groove end at 108.26.
- The cable leaves 18.2–37.2 mm from its fixed point, inside the 65.3 mm track.

The pick reproduces STR-14's D 30 row: dLp +0.018 mm (inside the sizing tolerance of ±0.027 mm), ΔU −0.005 J, peak −0.09 N, hand −0.03 N. The base preset is the
Gabriel-limits preset (crank 140°) instead of `asbuilt_2026_12_01`.

## 2. Hard limits and their margins (pick)

| Limit (DESIGN_LOCK §2) | Value, worst E | Margin | Worst over the string-length band (§5), E 40 |
|---|---|---|---|
| Nut ≤ 600 N at E 40, full draw (hooks) | 423.7 N | 176 N (29 %) | 411.3 N at the nut kink, 475.7 N on the hooks at the rear stop (cable −2 mm) |
| Nut ≤ 600 N at E 40, rear stop (hooks) | 443.5 N | 157 N (26 %) | 475.7 N (124 N) |
| Nut 517 N nominal, E 35, latched | 331.1 N | 186 N (36 %) | 357.1 N |
| Hand ≤ 120 N hook-held, ArmSpacer | 105.6 N at E 40 (92.4 at E 35) | 14.4 N (12 %) | 116.9 N (3.1 N): cable 2 mm short at E 40 |
| Strain 0.77 % at full draw | 0.770 % (rigid clamp) | 0 by construction (sized) | 0.811 % if the cable is 2 mm short: hence the cut-long rule (§8) |
| Brace behind the frozen catch x −38.01 (≥ 1.0) | 4.64 mm | 3.64 mm | 3.99 mm (primary −2) |
| Brace tension ≥ 10 N at E 30 | Tp 27.4 / Ts 69.5 N | 17.4 N | Tp 22.2 N (cable +2) |
| Cam rotation ≤ 120° (`assumed`) | 104.1° | 15.9° | 106.5° |

## 3. Energy at the bolt (11 J floor)

ΔU of the pick: 15.24 J from brace to full draw (13.06–17.41 J at E 30–40), or 15.07 J to the latched position, where the shot starts.

| Bolt | Mass g | At the bolt, η 0.65 (DESIGN_LOCK), full / latched J | Against 11 J | BAL-06 evidence η low / mid / high → J (full ΔU, E 35) |
|---|---|---|---|---|
| 154 gr | 9.98 | **9.90** / 9.79 (E 30–40: 8.49–11.32) | −1.10 J | 0.35 / 0.54 / 0.86 → 5.33 / 8.23 / 13.10 |
| 250 gr | 16.20 | **9.90** / 9.79 | −1.10 J | 0.55 / 0.70 / 0.86 → 8.38 / 10.67 / 13.10 (band given for 230–260 gr) |
| 400 gr | 25.92 | **9.90** / 9.79 | −1.10 J | no band in BAL-06 (it stops at 260 gr); η rises with bolt mass in every source, so 250 gr's band is a lower bound (`assumed`) |

Fallback: 8.13 J at η 0.65 (−2.87 J); 6.76 J at the 154 gr evidence mid.

**No build at 25 or 30 mm reaches 11 J at 0.77 %.** STR-03's first card has the other options (30 × 6 mm, about 34 × 5 mm), and Gabriel answered (c). η is the dominant uncertainty: at 154 gr the evidence spans 5.3–13.1 J for this build. A chronograph test at two bolt masses (BAL-06 §7) settles it.

## 4. Strain on both limb roots, and the conventions

| Root model, pick (30 × 5), E 35 | Strain at full draw, bending + membrane | Where | Rear stop | Peak N | ΔU J | W − ΔU mJ |
|---|---|---|---|---|---|---|
| Rigid clamp (sizing model) | **0.7700 %** | clamp s 0 | 0.819 % | 333.9 | 15.24 | +2 |
| STR-10 two-support root | 0.7422 % | s 20.11, over the retainer's R1 front blend | – | 335.7 | 15.60 | −1.9 |
| Two-support root + CAD tip grip | 0.7394 % | s 20.11 | – | 334.6 | 15.55 | −2.4 |

The fallback gives the same strains to 0.0001 % (positions do not depend on width). **The rigid clamp governs**: the two-support root is 0.028 points lower, with peak force +0.5 % and ΔU +2.4 %. So the strings are sized on the rigid clamp, and the build holds 0.77 % on both roots. The STR-10 runs use the base case of the root model (cushion off, M3 head not a stop). STR-08 closes the head-contact question on this build.

Strain where the string is held, rigid clamp (positions are E-free):
- On the nut, latched: 0.767 %.
- At full draw on the CAD Load path (kink 3.5236): **0.770 %**. This is the sizing convention of STR-14, its audited value.
- At full draw on the hooks (kink 10.0): **0.800 %**.
- At the rear stop on the hooks: **0.819 %**.

**If 0.77 % were held at the rear stop instead** (no separate search; interpolated from the §5 runs, cable and primary agree): the strings would be 2.36 mm longer on the cable, or 6.53 mm on the primary. The pick would then store **13.30 J**, 8.65 J at the bolt.

## 5. Sensitivity (one input at a time, pick, E 35)

| Input, real uncertainty | Strain at full draw | ΔU | Nut / hooks at E 40 | Hand at E 40 | Verdict |
|---|---|---|---|---|---|
| E 30–40 GPa | none | ±14.3 % | ∝ E (table 1) | ∝ E | governs forces; every limit passes at E 40 |
| Primary half ±2 mm (build band, STR-14) | −0.0075 % per mm (0.785 / 0.755) | ±3.9 % | 390 / 458 N at −2 | 108.9 N | cut long, 0 to +2 mm |
| Cable ±2 mm | −0.021 % per mm (0.811 / 0.728) | +11.3 / −10.8 % | 408 / 476 N at −2 | 116.9 N | **the sensitive one**: set by the tensioner (§8) |
| Root model (rigid / two-support / + tip) | −0.028 / −0.031 points | +2.4 % | +0.5 % | – | rigid clamp governs (§4) |
| η (bolt efficiency) | – | – | – | – | at the bolt, 154 gr: 5.3–13.1 J (§3) |

The cable moves the strain 2.8 times as much as the primary does, per mm. With the cable 2 mm short the hand reaches 116.9 N at E 40, 3.1 N under 120. The nut stays at least 124 N under 600 at every band corner.

## 6. Loads on the carriage and anchors; parts to resize

Nominal at E 40, with the worst corner of the string band in brackets. "Scaled" means STR-16's or TRIG-22's result × (this load / their load), linear statics, `assumed` linear.

| Part | Load on this build | Above 600 N? | What it needs |
|---|---|---|---|
| NutV2, latch (517 / 600 N) | 378.4 N latched (408.1) | no | nothing; 36 % under 517 at E 35 |
| Hook plates PlateSliderV3 / _M (string on the hooks) | 443.5 N at the rear stop (475.7); 423.7 at full draw | no | **STR-16's R1.5 notch round stays required.** The sharp edge is not converged at any load. Scaled from STR-16's E 40 case (698.6 N on the hooks), the round in 7075-T6 gives 227 × 0.635 ≈ 144 MPa |
| SliderSpacer (strut edge bearing) | same hook load | no | STR-16's 7075-T6 change stands. Scaled: 333 × 0.635 ≈ 211 MPa, SF about 1.1 in 6061-T6 against STR-16's allowable. Too thin to undo the change |
| Rear carriage pin Ø3 | 443.5 N (475.7) | no | **Resize per TRIG-22 (Ø5)**. The Ø3 fails at this build's load: 559–1553 MPa at 517 N scales to 480–1334 MPa against 500. Ø5, scaled from TRIG-22's 397 MPa at 600 N: about 293 MPa (TRIG-22 is on its branch, not merged) |
| **CableKnob ×2 (cable post), its screw, the Tensioner slot and body plate around it** | **cable 640.1 N at the rear stop** (686.9 N, cable −2 mm); 573.1 N at full draw | **yes** | **Resize or check:** today's build put about 356 N on it at E 35 at full draw; this build puts 501 N there, 1.4×. Load direction: along the cable, toward the cam, unit (0.925, 0.378) at full draw |
| Cam: H1 boss (cable anchor, Cut-Revolve2, kept) | 640.1 N (686.9) | yes | STR-14 checked it at 745 N: about 4.0 MPa bending, 4.6 MPa shear (hand formula). Passes |
| Cam: new R4.0 primary eye post and lug | primary 232.3 N at the rear stop (247.3) | no | STR-14 sized it at 330.5 N: 65.4 MPa, 24 % of 276. Passes |
| Cam axle and its bores | resultant of string, cable and limb tip loads | – | **not checked here**: Ts rises from about 356 N to 501 N at E 35 |

## 7. Presets (new; frozen presets and baselines untouched)

| Preset | Base | Changed, nothing else |
|---|---|---|
| `data/presets/str03_pick_camD_30x5.json` | `asbuilt_2026_12_01_gabriel_limits` | limb_width 30.0, thickness 5.0, section `stadium`, delta_Lp **65.7627**, delta_Ls 0.0 |
| `data/presets/str03_fallback_camD_25x5.json` | same | limb_width 25.0, thickness 5.0, section `stadium`, delta_Lp **65.7562**, delta_Ls 0.0 |

**The DesignSpec has no cam field.** Solve these presets only with `build_pick.solve_build(name)`, which passes cam D as `cam_polylines`. Through the engine alone they run on the snapshot's frozen cam, which is slack: that is not this build. Both preset descriptions say so. A cam field in the DesignSpec, or a snapshot with cam D, comes once the CAD has the cam.

## 8. String-length table (pitch lengths = cord centre line, inextensible model, per string)

Conventions: the twin's Lp runs from the centre plane, round the nut kink, to the primary's fixed point in the R10 dead-end groove. It is the CAD Load half (164.81, STR-11) plus delta_Lp. Eye loop = two tangent legs from the throat (12.0 from the post centre) plus the arc wrapped round the post's pitch circle. As a check, today's primary in this convention is 464.12 mm, against 461 mm for the CAD string body (BAL-01): 0.7 %.

| String | Segment | Pick (30) | Fallback (25) | Today |
|---|---|---|---|---|
| **Primary** (one string, two halves) | twin path per half, Lp (simulation) | **230.573** | 230.566 | 184.81 in the twin (CAD sketch 164.81 + 20, handoff 3.1); the today column below is the CAD sketch's |
| | fixed point → eye throat, R4.0 post (STR-14) | 34.85 | 34.85 | 19.43 (R6.45 on H2) |
| | half, centre plane → throat | **265.42** | 265.42 | 184.24 |
| | eye loop round R4.0 pitch (legs 2 × 11.314 + 218.9° of wrap) | 37.91 | 37.91 | 47.82 (R6.45) |
| | **finished, throat to throat** | **530.85** | 530.83 | 368.5 |
| | **finished, with both eyes** | **606.67** | 606.66 | 464.12 |
| **Cable ×2** (one per side) | twin path, Ls (simulation; from the polyline start) | 170.853 | 170.853 | 165.02 (other cam) |
| | CableKnob centre → fixed point on R11 | 160.87 | 160.87 | – |
| | lead, fixed point → H1 boss centre | 19.998 | 19.998 | – |
| | **CableKnob centre → eye throat** (throat 12.0 from H1; ≤ 12.05 allowed) | **168.87** | 168.87 | – |
| | eye loop round H1's R8 pitch (legs 2 × 8.944 + 263.6° of wrap) | 54.70 | 54.70 | – |
| | post end round the CableKnob | as today's cable | as today | – |

**Cut lengths to make.** The finished lengths above are what the strings must measure, as cord centre line at brace tension (Tp 32 N, Ts 81 N at E 35). The raw cut adds the maker's splice bury and serving allowance, which the twin does not model; that is Gabriel's, as for today's strings.
- **Primary: build 0 to +2 mm long per half, never short.** −2 mm gives 0.785 %. Twist it to length, and re-twist it before it has crept 4 mm (STR-14's post band).
- **Cable: build 0 to +2 mm long, then take up the excess at the Tensioner.**
  - The slot runs 5.07 mm from B(−188.16, 27.70), today's screw, to B(−193.00, 26.20). Its direction is within 5° of the cable line (cosine 0.996 at full draw), so 1 mm of slot takes up about 1 mm of cable (`assumed` equivalent).
  - At nominal length the screw is at the forward end, as solved. A 2 mm long cable sits 2 mm back, which leaves 3 mm for creep.
  - Set it so that the CableKnob centre → throat measures 168.87 mm.
  - A short cable cannot be corrected, and each mm short adds 0.021 % of strain.

## 9. Draw curve

`docs/strings/build_pick_draw_curve.json` holds both builds, 278 points from brace to full draw. Columns: draw, hook force at E 30 / 35 / 40, Tp, Ts, cam angle, strain. The file also has the rear-stop point.

Pick at E 35: the peak is 333.9 N at full draw (141.0 mm of draw); fill 0.324, against 0.266 for today's build (STR-14, same method). The hook-held hand peaks at 112.7 mm of draw, not at the rear stop.

## 10. CAD change list (cam, anchors, strings, limb stack)

Cam features are in the **LeftCam part frame** (origin on the axle, the sketch frame). Points that move are also given in **B** at brace (axle B(−70.500, 125.427), φ 278.720°) and at full draw (axle B(−65.081, 84.955), φ 174.581°), with B = axle + Rot(φ)·p. That is the +Y cam; the −Y cam mirrors y. The layers are z_B = z_part + 23.279: primary groove at z_B 25.51, cable groove at z_B 21.29.

**Cam (LeftCam and its mirror), STR-14 cam_proposal.md §3, R4.0 close-out:**

| # | Change | Cam frame | B at brace / full draw |
|---|---|---|---|
| C1 | Cable layer re-cut to an **R11 disc on the axle**. Groove 3.0 × 1.5 (Fillet R1.49) from the fixed point to the groove end, plain rim elsewhere. Remove the R28 track, the R5 and R8 corners, today's cable dead end with its R7.5 hub groove and open end, the lobe and its two pockets | arc R11 about (0, 0), −187.986° → −15.136° CCW; fixed point (−10.8933, 1.5283), groove end (10.6184, −2.8723), 33.185 mm | fixed point (−70.640, 136.426) / (−54.381, 82.405) |
| C2 | **Keep the H1 boss (Cut-Revolve2)**, unchanged: it is the cable's anchor | (−8.1149, 21.3320), R8 pitch, Ø6.97 hole | (−50.644, 136.682) / (−59.017, 62.952) |
| C3 | **Remove Cut-Revolve1** (H2 boss, groove, Ø6.97 hole) with the cable lobe under it | (16.351, −7.859) | – |
| C4 | **New primary eye post, R4.0, solid core (no hole).** Full-circle groove 3.0 × 1.5 (bottom R2.5) at z_part 0.6–3.6, open on the primary face, standing on a solid R4.0 pillar through the cable layer (z_part −4.0 to +0.3) | centre (12.5805, 8.5594) | (−60.132, 114.289) / (−78.413, 77.622) |
| C5 | **Lug** joining the pillar to the disc | lower edge (10.9843, 0.5868) → (10.8563, 2.9840); fillet R1.5 at (12.3541, 3.0640), −176.94° → −272.36°; pillar arc R4.0 −92.36° → 96.84°; upper edge (12.1041, 12.5309) → (−1.3102, 10.9217) | – |
| C6 | Primary track and its R10 dead-end groove: **unchanged** | – | – |

**Anchors:**

| # | Change |
|---|---|
| A1 | **Cable post: no move.** It stays on the CableKnob at B(−188.187, ±27.677), at its groove z as today. No bracket and no Tensioner ear is needed (cam D is taut at brace on today's post). This replaces STR-13's bracket at B(−120.0, ±78.1) |
| A2 | CableKnob ×2, their screws, the Tensioner and the body plate round the slot: check or resize for **640 N** (E 40, rear stop; 687 N at the band's worst corner), §6 |
| A3 | Rear-stop hardware: unchanged, rear pin at x −183.52 (§6: pin to Ø5 per TRIG-22) |

**Strings (CAD Load sketch, `strings.Load`):**

| # | Change |
|---|---|
| S1 | Primary: half 265.42 to the throat (Lp 230.573 to the fixed point). The cord leaves R10 at −3.90°, at (10.4162, −23.1870), and runs a 19.82 tail to the throat at (11.7643, −3.4129). The eye's throat is 12.0 from the post centre, with legs 11.314 tangent to R4.0 at (16.2523, 6.9726) and (8.7273, 7.4856) |
| S2 | Cable ×2: CableKnob centre → R11 fixed point 160.87, lead 19.998 to H1, eye throat 12.0 from H1 (≤ 12.05), legs tangent to the R8 pitch |
| S3 | Strings are separate for the Load and Preload configurations, as today. Only the Load string is sized here |

**Limb stack, pick (30 mm)** (CAD-10, `docs/cad/anchor_envelope.md` §4; nothing within 15 mm outward):

| # | Part | Change |
|---|---|---|
| L1 | Limb parts (25mm Limb, 25mm Limb Preload) | new 30.0 × 5.0 mm full-width parts, stadium edges, no rip. The inner faces stay at z 16.80 / 30.00, and the centres move to z 45.00 / 1.80 (twin `z_centres_B` 42.5 / 4.3 → 45.0 / 1.8) |
| L2 | LimbClamp ×4 (and mirrors) | limb slot 25.0 → 30.0 |
| L3 | LimbClampSpacer ×4 | 5.0 mm outward, or remade |
| L4 | M4x12 ×8 at the tip clamps, with nuts and washers | 5 mm longer: M4x16 or M4x18 |
| L5 | Top/BottomCylLimbRetainer ×4, RearLimbHolder ×2 | grow 5.0 mm outward to bear on the full 30 mm. As drawn they bear on 22.4 / 22.3 mm (75 %) |
| L6 | LimbCushion ×4 | fit as drawn; their 9.9 mm band is off-centre on 30 mm |
| – | Inner side (cam gap 2.3 / 2.6 mm) | unchanged. Cam D's cable layer reaches R 30.82, against 33.56 today |

Fallback (25 mm): L1–L6 do not apply. The limbs are today's width as a full-width 25 × 5 stadium strip, with no rip.

## 11. Not checked here
- The cam axle and its bores under the higher cable tension (§6).
- The CableKnob post and Tensioner at 640–687 N (listed for resizing in §6, not sized).
- The limb root at the clamp edge on this build: STR-08, with the M3 head contact.
- After-shot loads and dry fire: BAL-04.
- η at any bolt mass. The bolt energies use the lock's 0.65.
