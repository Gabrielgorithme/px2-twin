# STR-SIZE: strings and cables in Dynaflight 97, servings in Halo .017 / .030

Script: `docs/strings/str_size.py` (hand sizing, no new physics) → `data/string_spec.json` (STR-MODEL, TWIN-UI2).
Units mm, N, kN, g/m. Labels: loads `simulated` (BAL-04, lumped model); material data `cited` or `typical` as marked;
every derived strength, diameter and EA is `assumed`. Nothing is measured.

## 0. Answer

- **Primary string: 10 strands** of Dynaflight 97, endless (5 turns on the jig), Halo .017 everywhere it is served.
- **Each cable: 14 strands** (7 turns), body bare, Halo .017 on the cam eye, **Halo .030 on the CableKnob eye**.
- The whole groove and seat geometry of PX2 was drawn for a Ø3.0 cord. Every served zone fits its seat, worst case
  included. The tightest fits are the carriage hook notch and the cam primary groove, each 0.155 mm clear at the
  largest served diameter.
- **Governing case:** the dry fire at the cord's own upper EA at E 40 governs both runs on strength. The safety factors
  on the realised strength are 3.20 (primary, R4.0 post loop) and 2.56 (cable, knob loop), against a 1.5 target. A 154 gr
  shot at E 40 gives 2.95 (primary, at the nock) and 3.10 (cable), against 2.5.
- Both runs survive even the lock's worst dry fire (EA 1200 kN), with factors of 1.33 and 1.08, so DESIGN_LOCK §21 holds
  for the cords.
- **For the twin:** EA 222.5 kN (158.9–270.2) as the single EA of `shot_dynamics`, replacing the 300 kN placeholder.
  The centreline sits 1.06–1.48 mm from each seat instead of the 1.5 the twin assumes for a Ø3 cord (§3).

## 1. Materials (cited or typical)

| item | value | source |
|---|---|---|
| Dynaflight 97 | 100 % Dyneema SK75, "low creep"; 6,700 ft/lb waxed → **0.2221 g/m per strand**; crossbows 26–32 strands, compounds 14–16 | BCY Bowstring.php / Crossbow.php (cited) |
| strand break | **556 N (125 lb)** | Lancaster Archery listing. BCY: "we no longer publish breaking strengths" (cited). Cross-check: 0.204 g/m of fibre × 3.5 N/tex SK75 yarn = 714 N, so 78 % realised, plausible (typical) |
| strand diameter | not published (BCY: "strands are flat") | bundle Ø from mass: waxed density 0.96, packing 0.75 / **0.82** / 0.90 (typical) |
| strand EA | **17.0 kN** (12.2–20.7) | fibre area 0.210 mm² (8 % wax) × SK75 116 GPa × 0.50 / 0.70 / 0.85 kept in a twisted, pre-stretched string (typical) |
| Halo .017 | 0.432 mm, 75 lb, 7,000 ft/lb (0.213 g/m) | BCY Serving.php (cited) |
| Halo .030 | 0.762 mm, 215 lb, 2,850 ft/lb (0.522 g/m) | BCY Serving.php / Crossbow.php (cited) |
| rules | realised strength = n × 556 N × 0.75 (assembly) × bend efficiency 1 − 0.5/√(D/d), 0.50 over an edge (D/d < 1); serving adds 0.8–1.0 × its thread Ø per side | rope and bowstring rules of thumb (typical, not published) |

Loads: BAL-04's run maxima (E 35, knob (a), lumped model) are interpolated log-log over its EA points (75/300/1200 kN)
at this cord's EA. They are scaled × 40/35 for E 40 (BAL-04 §2) and × 16.015/15.24 for the (b) knob energy (TENS-OPT),
1.201 in all. Static: Tp at the rear stop, 186.8 × 40/35 = 213 N. Ts is 640 N at the E 40 rear stop (STR-03).

## 2. One table per run

The twin's EA is one value for string and cable in series through the cam ratio at brace:
EA = (Lp + r²Ls) / (Lp/EA_p + r²Ls/EA_c), with Lp 230.57, Ls 167.56 and r 2.532. The cable carries 82 % of the compliance.
**Twin EA 222.5 kN, range 158.9–270.2 kN.** The upper EA ("EA hi") below is 270.2 kN.

### Primary string (one, two halves)

| quantity | value |
|---|---|
| strands | **10** (endless, 5 turns) |
| loads, N | static rear stop E40 **213**; 154 gr E40 **797**; dry fire E40 at EA 222 / 270 / 1200: 854 / **965** / 2317 |
| governing | dry fire at EA hi on strength; the 154 gr shot at the nock is the closest to its target (2.95 vs 2.5) |
| raw strand sum | 5,560 N; held static load 3.8 % of it (creep target ≤ 10 %) |
| bare bundle Ø | **1.895** (1.809–1.982) |
| served Ø, centre / end / loop leg | **2.673** (2.50–2.85) / **2.673** (2.50–2.85) / **2.117** (1.97–2.27), all Halo .017 |
| mass, g/m | bare 2.221; served centre or end 5.821; served loop, per leg 3.851 |
| EA, kN | **170.2** (121.6–206.7) |

| seat | strands there | contact R | D/d | bend eff | realised strength N | SF static / shot / dry EA hi / dry EA 1200 | centreline offset mm |
|---|---|---|---|---|---|---|---|
| bolt nock tang, rear round R1.25 | 10 | 1.25 | 1.32 | 0.565 | 2,355 | 11.0 / **2.95** / – / – | 1.336 |
| NutV2 groove r2.25, R0.5 claw roll-out | 10 | 0.5 | 0.53 | 0.50 | 2,085 | 9.77 / – / – / – | 1.336 (from the r2.25 face) |
| carriage hook notch R1.5, sharp edge at \|y\| 10 | 10 | 0 | 0 | 0.50 | 2,085 | 9.77 / – / – / – | 1.336 |
| cam primary track (R8, R6, R33, R10) | 10 | 4.5 (R6 bottom) | 4.75 | 0.771 | 3,213 | 15.1 / 4.03 / 3.33 / 1.39 | 1.336 |
| cam R4.0 post (groove bottom R2.5) | 5 per leg at Tp/2 | 2.5 | 3.73 | 0.741 | 3,091 | 14.5 / 3.88 / **3.20** / 1.33 | 1.059 |

### Cable (two, identical; +y and −y)

| quantity | value |
|---|---|
| strands | **14** (endless, 7 turns) |
| loads, N | static rear stop E40 **640**; 154 gr E40 **1,541**; dry fire E40 at EA 222 / 270 / 1200: 1,657 / **1,866** / 4,432 |
| governing | dry fire at EA hi, at the CableKnob eye (SF 2.56); the shot is 3.10 |
| raw strand sum | 7,784 N; held static load **8.2 %** of it (≤ 10 %) |
| bare bundle Ø (body) | **2.243** (2.141–2.345) |
| served Ø, cam eye leg / knob eye leg | **2.363** (2.21–2.52) Halo .017 / **2.957** (2.73–3.18) Halo .030 |
| mass, g/m | bare 3.110; served cam eye, per leg 4.676; served knob eye, per leg 6.609 |
| EA, kN | **238.3** (170.2–289.3) |

| seat | strands there | contact R | D/d | bend eff | realised strength N | SF static / shot / dry EA hi / dry EA 1200 | centreline offset mm |
|---|---|---|---|---|---|---|---|
| cam R11 cable disc (bottom R9.5), bare | 14 | 9.5 | 8.47 | 0.828 | 4,835 | 7.56 / 3.14 / 2.59 / 1.09 | 1.121 |
| cam H1 boss (bottom R6.5), Ø6.97 hole inside | 7 per leg | 6.5 | 8.20 | 0.825 | 4,819 | 7.53 / 3.13 / 2.58 / 1.09 | 1.182 |
| CableKnob groove (floor R6, 4.0 wide) | 7 per leg | 6.0 | 7.57 | 0.818 | 4,777 | 7.46 / 3.10 / **2.56** / 1.08 | 1.479 |

No other run: PX2 has the primary and the two cables (CAD-STR's six parts are these three cords in two poses).

**Sensitivity (one input at a time, `scratch`, from the script):**

| input | change | cable SF (shot / dry) | primary SF (shot / dry) | twin EA |
|---|---|---|---|---|
| nominal | | 3.10 / 2.56 | 2.95 / 3.20 | 222.5 |
| strand break | −19 % (450 N) | 2.51 / 2.07 | **2.39** / 2.59 | – |
| assembly factor | 0.75 → 0.65 | 2.69 / 2.22 | 2.56 / 2.78 | – |
| cord modulus | +25 % | 3.04 / 2.24 | 2.89 / 2.80 | 278 |
| bend rule | 0.5 → 0.6/√(D/d) | 2.96 / 2.45 | 2.50 / 2.98 | – |
| 12-strand cable instead | | 2.75 / 2.38 | 3.03 / 3.46 | 197.2 (141–240) |

The strand break is the input that moves the result most (−19 %). Only the primary's nock factor falls below 2.5 with
it, to 2.39. The fits depend only on packing and serving compaction, and their bands are carried in every diameter above.

## 3. Fit checks

| check | cord there | seat | worst margin | result |
|---|---|---|---|---|
| **Bolt nock** (flat tang 2.5 × 4.0, rear end full round R1.25, no groove; bolt.md §2) | centre serving Ø2.67 (≤ 2.85) | tang height 4.0 less 2 × 0.2 edge break = 3.6 | 0.76 on height. The string centre lies ≥ 1.17 inside the tang edges over the stroke (bolt.md `bolt_string_on_tang`, 0.97 + 0.2), so the cord bears on ≥ 91 % of its width at the worst station | **PASS** |
| **NutV2 string seat** (frozen; concave groove r2.25 about B(−184.105, 25.083), \|y\| 0.99–2.9, R0.5 roll-out; TRIG-NUT §6) | centre serving Ø2.67 (≤ 2.85) | Ø4.5 channel | 1.65. The cord seats on the groove floor. The contact normal passes through the groove axis, so the line of action on the nut does not change. The cord centre lies 0.913 from the axis (Ø3: 0.75), so the string moves 0.16 mm forward at the latch (negligible). Clearance to the nut, 0.188 with Ø3 (CAD-STR), grows to ≥ 0.26 | **PASS**, nut untouched |
| Carriage hook notch (two R1.5 arcs, 3.0 wide; cam_grooves_hooks §2) | centre serving | 3.0 | **0.155** | **PASS** |
| **Cam primary groove** 3.0 × 1.5, R1.49 bottom | end serving Ø2.67 (≤ 2.85) | 3.0 | **0.155** | **PASS** |
| **Cam R4.0 primary post** groove 3.0, bottom R2.5 (AS-SIZE) | loop leg Ø2.12 (≤ 2.27) | 3.0 | 0.735. It clears the R0.25 post root, which was sized for a Ø3 eye (AS-SIZE: 0.05 left) | **PASS** |
| **Cam R11 cable groove** 3.0 | bare body Ø2.24 (≤ 2.35) | 3.0 | 0.655 | **PASS** |
| **Cam H1 boss** groove 3.0 (Ø6.97 fixture hole inside) | eye leg Ø2.36 (≤ 2.52) | 3.0 | 0.478 | **PASS** |
| **CableKnob groove** (floor R6, z 18–22) | knob eye leg Ø2.96 (≤ 3.18), Halo .030 | 4.0 | 0.818. The cord over the Tensioner ear keeps 0.66–0.88 (CAD-10's 0.75 for Ø3) | **PASS** |
| Served body in the cam grooves (rejected alternative) | 14-strand cable + .017 = 3.02 (≤ 3.12) | 3.0 | −0.12 | FAIL, so the cable body stays bare |
| Halo .030 at the centre (rejected alternative) | 10 strands + .030 = 3.27 | hook notch 3.0 | −0.27 (worst −0.50) | FAIL, so the centre uses .017 |

**Centreline offset per seat** (contact surface → cord centre, half the local diameter): primary 1.336 at the nock,
nut, hooks and cam track and 1.059 at the R4.0 post; cable 1.121 on R11, 1.182 at H1 and 1.479 at the knob. The twin and
the CAD use 1.5 everywhere (Ø3 cord on the groove outline). The biggest effect is on the R11 cable disc. Its effective
radius drops from 11.0 to **10.62 (−3.5 %)**, which changes the cam ratio. The primary track radii drop by 0.16 mm.
STR-MODEL should take the offsets from `data/string_spec.json`.

## 4. Build notes for Gabriel (one page)

**Primary string: 10 strands of Dynaflight 97, endless, 5 turns round the jig posts.**
- Lengths are measured on the cord centreline at brace tension (Tp 32 N). They are STR-03 §8's lengths corrected for
  this thinner cord, which sits 0.16 mm deeper in the cam groove (−0.79 mm per half):
  - centre plane → eye throat: **264.6 mm** per half;
  - throat to throat: **529.3 mm**;
  - each eye loop round the R4.0 post: **36.2 mm** (throat 12.0 from the post centre);
  - with both eyes: **601.8 mm**.
- **Build 0 to +2 mm long per half, never short**, and twist it to length (STR-03).
- Servings, all Halo .017:
  - **centre: 100 mm**, ±50 mm about the middle. It covers the nock, the nut claws and the carriage hooks;
  - **ends: 139 mm** each, from the eye throat over the tail and the whole cam track, to 10 mm past where the string
    leaves the cam at brace;
  - **eye loops: about 36 mm** each, legs served before closing the throat;
  - that leaves about 77 mm bare per half.
- Measure the served centre with calipers. It must be **≤ 2.9 mm** to drop into the hook notch. The expected value is
  2.67 mm. If it is bigger, re-serve with less tension or take out 2 strands.

**Cables: two, 14 strands each, endless, 7 turns.**
- **CableKnob centre → cam eye throat: 165.3 mm** at brace (Ts 81 N). STR-03/TENS-OPT give 165.58 for a Ø3 cord. This
  cord sits 0.38 mm deeper on the R11 disc, so the length is 0.26 mm shorter at brace and 0.85 mm shorter at full draw.
- Eye loops: cam (H1) **53.2 mm**, CableKnob **55.6 mm**.
- **Build 0 to +2 mm long** and take up the excess on the Tensioner dial (0.77 mm of cable per mm of slot at (b)).
- Servings:
  - **H1 eye: Halo .017** over the whole loop (about 53 mm);
  - **CableKnob eye: Halo .030** over the whole loop (about 56 mm). It is the heavier serving for the eye that sits in
    the widest groove and passes over the Tensioner ear;
  - **5 mm Halo .017** binding each throat;
  - the body between the eyes stays **bare**: it rides the 3.0 mm R11 groove at 2.24 mm.

**Both:**
- Pre-stretch each cord on the jig before serving: about 300 N on the primary and 600 N per cable, for 30 min (or
  overnight at 150 / 300 N). That is about 5 % of the strand sum, so the cord settles before the lengths are set.
  Wax it, then serve with firm, even tension.
- Re-check brace, cam timing and the served centre diameter after the first 20 shots and every 200 after that. Take up
  creep with twists (primary) or the Tensioner (cable).
- Don't leave PX2 cocked for long. The cable holds 8 % of its strand sum while cocked, and SK75 creeps under a sustained load.
- **Measure, when you can:** pull one finished cable between two pins and read its stretch from 80 to 640 N. That gives
  the real EA, and the twin's dry-fire and efficiency numbers hang on it (§5).

## 5. What this changes for the rest of the twin

- **Twin EA 222.5 kN (158.9–270.2)** replaces the 300 kN nominal and its 75–1200 band, for the chosen cords (`assumed`).
  The shot runs barely move: BAL-04 is flat within 2 % from 300 kN up and loses about 6 % of Tp at 223 kN (interpolated). Bolt energy
  falls by about 3–4 % against 300 kN (log-interpolated from BAL-02's frozen-build speeds, 56.17 / 58.39 m/s at
  150 / 300 kN, 154 gr, `simulated`): STR-MODEL should rerun the energy at 222.5 kN.
- **Cam dry-fire limit:** the cam roots hold a dry fire without yield up to EA 266 kN (TENS-OPT, E 35; AS-SIZE 320).
  The nominal 222.5 is under it, but the top of this cord's band (270.2) is **1.6 % over**. Within the band, measuring
  EA decides it. If the measured twin EA comes out above 266 kN, a 12-strand cable brings it to ≤ 240 kN at a shot
  factor of 2.75 (decision 2).
- Centreline offsets per seat: §3 and `data/string_spec.json` (`runs[].centreline_offset_mm`).

## Decisions

1. **Primary 10 strands, not BCY's 26–32 crossbow count.** PX2's primary carries only 213 N static and 797 N in a shot.
   The governing constraint is fit: the served centre has to drop into the 3.0 mm hook notch, and the end serving into
   the 3.0 mm cam groove. 12 strands give 2.95 nominal and up to 3.10, which fails the notch at the band's top. 10 strands
   give ≤ 2.85 and still have factors ≥ 2.95 on the shot and ≥ 3.2 on the dry fire. Alternative: 12 strands with an
   unserved hook zone. Rejected: a bare cord over the sharp hook edge wears.
2. **Cable 14 strands, not 12.** Fourteen keeps the shot factor ≥ 2.5 even with a strand 19 % weaker than the retail
   figure (2.51; 12 strands give 2.23), and the held load at 8.2 % of the strand sum (12: 9.6 %). The cost is that the
   top of the assumed EA band (270 kN) sits 1.6 % over the cam's dry-fire limit (266 kN), while 12 strands stay under it
   (240). A cable failure in a shot, at every shot, outranks local yield of a cam post root in a rare dry fire. That
   choice adds margin on the part that fails worst, so it is mine under section 0. Gabriel can reverse it. The measured
   EA settles it (§5).
3. **Safety factor targets on the realised strength** (strand sum × 0.75 assembly × bend efficiency): ≥ 2.5 for the
   154 gr shot at E 40 (repeated; about 4–5 on the raw strand sum, in line with compound cable practice); ≥ 1.5 for a
   dry fire at the cord's own upper EA (one event, DESIGN_LOCK §21: no break, with room for the strand-data scatter);
   held static ≤ 10 % of the strand sum (creep). The lock's EA 1200 kN is reported (both runs ≥ 1.08) but is not a
   target: these cords cannot reach it (top 289 kN).
4. **Halo .017 for every zone that sits in a 3.0 mm seat; Halo .030 only on the CableKnob eye**, which sits in the
   4.0 mm knob groove. A .030 centre serving is the crossbow habit, but it fails the hook notch (3.27 mm).
5. **Cable body bare.** A served 14-strand body is 3.02 mm (up to 3.12) and does not fit the 3.0 mm R11 groove. The body
   rolls on and off a smooth 7075 groove with no edge, which is the case where bowyers leave a cord bare.
6. **Loads taken as BAL-04's lumped figures**, interpolated to this cord's EA and scaled to E 40 and to the (b) energy
   (× 1.201, conservative). BAL-11's distributed cable peaks (to 4.3 kN at 250 gr) are unconverged and BAL-04 calls them
   indication only, so they are not used. If they turned out real, the cable factor would fall towards 1.1.
7. **Each eye loop leg carries half the tension on half the strands** (endless construction). Its bend check uses the
   leg's diameter, and the post and boss checks use the groove-bottom radius as the bend radius.
8. **Lengths corrected for this cord's centreline offset** (−0.79 mm per primary half, −0.26 mm on the cable at brace)
   rather than the CAD's Ø3 pitch. The CAD parts (CAD-STR) are not redrawn: no SolidWorks in this task, and the
   correction is inside the 0 to +2 mm build band.
