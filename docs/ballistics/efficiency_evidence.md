# Launch efficiency: what the 65 % assumption rests on

Task BAL-06, 2026-12-01, revised after audits BAL-06.1 and BAL-06.2 (answers in §9 and §10). Documents only. No file under `px2_twin/sims/` is touched. Every number in this file is `assumed`: advertised figures, literature figures, or the measurements of a third-party test report, which are the source's measurements and not PX2's. PX2 numbers quoted for comparison carry their own label. Nothing here is `measured` by PX2 and nothing is validated.

Efficiency η = bolt kinetic energy at separation / energy stored from brace to the draw the shot was taken from (ASTM F1832/F1544 definition, Kooi 1983 §1.9). Table: `efficiency_evidence.csv`. Generator: `python docs/ballistics/efficiency_evidence_build.py` (rewrites the CSV, prints every row and every statistic quoted here). First submission: `_archive/efficiency_evidence.audit1.*`; second: `_archive/efficiency_evidence.audit2.md` (the CSV and generator did not change in the second rework).

PX2 reference: 517.01 N peak, 19.762 J stored, 145.6 mm stroke, fill 0.263 (`simulated`, STR-01 / draw_force); bolt 154 gr = 9.98 g (`assumed`, fix list #20), so **1.32 gr per lbf of peak force** and 0.505 g per J stored.

## 1. Result

- **Pistol-class evidence (bolt under 3 gr/lbf), three bows:** Firefield FF78000 **0.34–0.41** (1.25–1.5 gr/lbf), Ek Cobra R9 **0.63** (1.83), Ek Cobra RX **0.75** (2.00), all with a linear curve (f 0.50). With the measured recurve fill (f 0.543) they are 0.31–0.38, 0.58, 0.69. η rises steeply with bolt mass per unit force. **PX2 at 1.32 gr/lbf sits at the FF78000, not at the Cobras.**
- **Heavy-bolt evidence (6.0–28 gr/lbf), 36 rows, 25 bows:** η 0.53–0.82, median 0.71. Adam recurve sheets corrected to the 31 in shot draw: 0.70–0.75 (0.61–0.63 for the hand-shot sheets). These bows carry 4.5 to 21 times PX2's bolt per unit force and do not answer "for a bow of this size".
- **Compound hand bows**: 78–86 % stated (magazine test, no method), with arrows near 5 gr/lbf. No usable compound row.
- **Where 65 % sits:** above both pistol rows at or below 1.83 gr/lbf, below the RX at 2.00, and above Kooi's model placed at PX2's own mass ratio and tip-heavy mass distribution (0.54–0.58, §3). On this evidence **65 % is optimistic for PX2 at 154 gr**; the nearest bow by bolt ratio implies about 0.35–0.40. It is reachable only if PX2's cam (referred mass 0.49 g near brace, BAL-01) recovers what a recurve prod loses with a light bolt. No published pistol figure shows that.
- **Bounds proposed for BAL-02 at 154 gr: low 0.35, mid 0.54, high 0.86** (6.9 / 10.7 / 17.0 J at 19.762 J). At a 230–260 gr bolt (RX ratio): **0.55 / 0.70 / 0.86** (10.9 / 13.8 / 17.0 J) (§6). The 11 J floor needs η ≥ 0.557 at 19.762 J. At 154 gr the evidence mid is 0.3 J below it, and the floor lies inside the spread of the mid's own source (0.54–0.58): **the evidence cannot say that PX2 at 154 gr reaches 11 J.** At 230–260 gr the mid clears it by 2.8 J and the low is 0.1 J under it.
- **BAL-02's position (a result, not a reason for any bound):** its 0.846 at 154 gr (branch `task/BAL-02`, not audited) is inside the band, 0.31 above the evidence mid; its 2-DOF reference 0.870 is above the evidence ceiling 0.86.

## 2. Evidence table

Columns of the CSV: `bolt_class` (pistol-class under 3 gr/lbf or heavy over 5; there is nothing in between), peak force F, power stroke L, fill factor f = E/(F·L), stored energy E, bolt mass m, speed v, bolt KE, η, an alternative η (`eta_alt`, what it is is in `eta_alt_how`), bolt mass per joule stored, bolt grains per lbf, the effective (virtual) mass where the source allows it, `usable`, and `distinct_bow` (a second bolt through the same bow, or a second claim for the same bow, is not a second bow).

The stored energy comes from a measured curve (group A), or from peak force and stroke with the curve shape stated (groups B and C). A compound's curve is not published, so its stored energy cannot be established and the row is unusable.

**Curve shape where no curve is published.** Linear from zero at brace, f = 0.50. Alternative: the fill measured on the 14 Adam recurve curves at the 31 in shot draw, **f = 0.543 (0.535–0.549)**, which lowers η by 8 %. A reflex prod is preloaded at brace and stores more than a linear one (f above 0.5, η lower than the f 0.50 column). A straight prod is closest to linear. A recurved prod is the Adam case.

### A. Recurve hand bows, measured force-draw curve (S4, S5)

Each sheet prints brace height 8.00 in, draw length 31 in, arrow mass and speed, the curve tabulated at every inch from 13 to 32 in, a stored energy and an efficiency. **The printed stored energy is the area to 32 in, the last tabulated point; the arrow was shot from 31 in.** The generator carries the 14 tabulated curves and integrates them (linear from zero at 8 in to the 13 in point, trapezoid after). Its area to 32 in matches the printed one within +0.17 to +0.88 % on all 14 sheets, which confirms the convention. The area to 31 in is 3.6–6.5 ft·lb smaller. η here is KE over the area to 31 in. The sheet's own number is kept as `eta_alt`.

| rows | peak force at 31 in | stored to 31 in | arrow | η at 31 in (sheet's printed η) | gr/lbf | g/J |
|---|---|---|---|---|---|---|
| 8 sheets, limbs 35–50 lb | 190–261 N | 59.3–82.7 J | 462 gr (29.94 g), 54.6–63.4 m/s | **0.697–0.754** (0.646–0.700) | 7.9–10.9 | 0.36–0.51 |
| 6 sheets, limbs 55–65 lb | 298–340 N | 95.1–108.0 J | 460–462 gr, 63.4–67.1 m/s | **0.610–0.633** (0.568–0.588) | 6.0–6.9 | 0.28–0.31 |

The 55–65 lb sheets carry the note "To get the arrow speed I shot it myself through the chronograph, to draw a 55lbs bow to 31" is about 69 lbs, I am not sure if I came to full draw or how accurate I was with the reading on the chronograph". They are flagged for that reason. The note is printed on those sheets only; the 35–50 lb sheets print a speed without saying how it was obtained.

### B. Crossbows, measured peak force, stroke and speed (S6)

Eleven SCA combat crossbows from Faust's test of 2003-04-12, published by Prescott. Peak force measured with a bow scale, power stroke with a ruler (published as in-lb = stroke × force), speed chronographed at point-blank range, about 12 shots per bolt. Bolts "about" 77.96 g (egg Baldar) and 62.38 g (UHMW), very heavy for the bow. Prod material, style and brace height are from Prescott's appendix (p. 24–25): three recurved, five straight, three reflex.

| bow | prod | brace in | F N | L mm | E J (f 0.50) | η Baldar | η UHMW | M_eff g, here (Prescott Table 1) |
|---|---|---|---|---|---|---|---|---|
| A | steel, recurved | 2.19 | 338 | 240 | 40.5 | 0.571 | 0.530 | 34.9 (35) |
| B | steel, reflex | 3.25 | 325 | 208 | 33.8 | 0.691 | 0.645 | 31.2 (31) |
| C | fibreglass, recurved | 3.56 | 409 | 162 | 33.1 | 0.785 | 0.773 | 5.3 (4) |
| D | fibreglass, straight | 3.69 | 191 | 205 | 19.6 | 0.658 | 0.616 | 30.1 (30) |
| E | fibreglass, straight | 2.94 | 289 | 205 | 29.6 | 0.772 | 0.749 | 10.5 (10) |
| F | fibreglass, straight | 3.00 | 285 | 222 | 31.6 | 0.664 | 0.650 | 7.4 (3) |
| G | fibreglass, straight | 3.63 | 214 | 210 | 22.4 | 0.631 | 0.589 | 31.1 (31) |
| H | fibreglass, straight | 4.00 | 205 | 351 | 35.9 | 0.774 | 0.724 | 30.1 (30) |
| J | steel, reflex | 3.56 | 338 | 195 | 33.0 | 0.759 | 0.747 | 5.3 (5) |
| K | aluminium, reflex | 3.13 | 316 | 235 | 37.1 | 0.823 | 0.790 | 15.7 (15) |
| L | aluminium, recurved | 3.13 | 285 | 227 | 32.3 | 0.752 | 0.728 | 12.1 (12) |

By prod style, f 0.50 (f 0.543): recurved 0.53–0.79, median 0.74 (0.68); straight 0.59–0.77, median 0.66 (0.61); reflex 0.65–0.82, median 0.75 (0.69). The reflex medians are the most overstated by the linear assumption, since a preloaded prod stores more than f 0.50 says. The heavier bolt is more efficient on all 11 bows, by 1.2 to 5.0 points for 25 % more mass. Crossbow C: the source corrected its poundage from 92 to 102 lb, but the table still prints 92. At 102 lb, η falls by a factor 92/102 (C: 0.708 / 0.697).

**Effective mass, C and F.** Prescott excluded two velocities as outliers (P < 0.001) before his Table 1, without naming them. The appendix shot list has one F UHMW shot at 78 fps among 84–86 and one C egg-Baldar shot at 87 fps among 84–85. Without them: F 2.5 g, C 3.6 g, which is his 3 and 4 g. The CSV uses the appendix averages (all shots) for η and gives both effective masses in its notes.

**Prescott's own efficiency differs from this one.** He solves ½mv² = m/(m+M)·W once per bolt for the effective mass M and the energy W, and calls m/(m+M) the efficiency (64–97 % in his Table 1). W is the energy released, back-solved from the speeds, not the stored energy. Every loss that does not scale with bolt mass (hysteresis, friction, a fill below 0.5) is inside it. For A his number is 0.69 against 0.57 here. Two bolt masses through one chronograph separate the two kinds of loss (§7).

### C. Pistol crossbows, advertised (S1–S3, S7–S10)

| row | type | F N | L mm | speed, bolt | bolt KE J | E J (f 0.50) | η (f 0.50 / 0.543) | gr/lbf | usable |
|---|---|---|---|---|---|---|---|---|---|
| Firefield Stinger FF78000 (S7) = NORTH_STAR "classic 80 lb" | recurve, fibreglass composite limbs | 356 | 152.4 | 175 fps, 100–120 gr | 9.2–11.1 | 27.1 | **0.340–0.408 / 0.313–0.376** | 1.25–1.50 | yes, curve shape assumed; bolt mass a range (row at 110 gr: 0.374) |
| Ek Cobra R9, manufacturer (S1) | recurve | 400 | 190.5 | 220 fps, 165 gr | 24.04 | 38.1 | **0.630 / 0.580** | 1.83 | yes, curve shape assumed |
| Cobra R9 as in NORTH_STAR §3 (S2) | recurve | 400 | 190.5 | 240 fps, 155 gr | 26.87 | 38.1 | 0.705 / 0.649 | 1.72 | yes, flagged: same bow, retailer figure contradicting the manufacturer; not a second bow |
| Ek Cobra RX, manufacturer (S1) | recurve | 578 | 190.5 | 230 fps, 260 gr | 41.40 | 55.1 | **0.752 / 0.692** | 2.00 | yes, curve shape assumed |
| Man Kung MK-80A4 (S8) | recurve | 356 | 172.7 | 160 fps, mass not published | – | 30.7 | – | – | **no**: bolt mass unknown |
| Ballista BAT (S9) | compound | 578 | 171.5 | 330 fps, 149 gr implied | 48.81 | not established | f·η = 0.492 | 1.15 | **no**: cam curve not published |
| Ballista BAT Reverse (S10) | compound, reverse draw | 667 | 209.6 | 420 fps, 140 gr implied | 74.57 | not established | f·η = 0.533 | 0.94 | **no**: cam curve not published |

FF78000: the spec sheet gives draw weight 80 lbs, arrow speed 175 fps, power stroke 6 in, recommended arrow 6.5 in, 100–120 grain, limbs fibreglass composite (the PDF's text layer shifts each value one line below its label; read against the order of the labels). It does not say which bolt gave 175 fps; the range is carried. Advertised, `assumed`, same status as the Ek rows.

Ballista prints speed and kinetic energy, so the bolt mass is implied: m = 2·KE/v². For the compounds the only computable number is f·η = KE/(F·L). At η 0.65 the BAT needs f = 0.76 and the Reverse f = 0.82; at η 0.80, 0.62 and 0.67. "Up to" speeds are maxima; these rows say nothing firm about efficiency.

### D. Compound bows: literature range only, no usable rows

- Field & Stream annual bow test (L4, D. Hurteau, 2026-01-23): bows near the bottom of the rankings "had efficiencies between 78 and 80 percent", those near the top 80 to 86 %. Method, arrow mass and stored energy per bow not published.
- bowhunting.com (L5, 2020): "The most efficient bows on the market today have efficiency ratings in the range of 80% to 85%", same definition, no data, 350 gr from a 70 lb bow given as typical (5 gr/lbf, 3.8 times PX2's ratio).
- An engineer quoted by Outside magazine claims 87 to 89 %. The page was behind a login and was not read; the claim is not used.

### E. Model results from the literature (`simulated` by the source, not measurements)

Kooi 1983 (L1), the straight-limbed "H" bow after Hickman. Kooi scales every mass by the mass of one limb.
- Inextensible massless string: η 0.89 in Kooi's continuum model; Hickman's rigid-limb, elastic-hinge model gives 1.00 (§1.10).
- String with mass, inextensible: 0.836. Elastic string with mass (12 strands): **0.807** (Tables 4.2, 4.5). Marlow's model gives 0.74 for the same bow. Marlow is quoted as having measured about 80 % "for more popular bows" (§4.6).
- Efficiency against arrow mass, inextensible string, at half arrow mass over limb mass m_a = 0.0192 / 0.0384 / 0.0769 / 0.1538 / 0.3077: **η 0.48 / 0.69 / 0.89 / 0.98 / 0.98** (Table 3.10). Kooi notes that below the smallest of these his theory may no longer hold, because the string force on the arrow reaches zero before the string is straight.
- Tip masses m_t = 0 / 0.077 / 0.154 / 0.231 (inextensible string): η 0.89 / 0.87 / 0.84 / 0.82 (Table 3.11). Hickman's experiment, quoted there: 400 gr added to the arrow cost 25 % of speed; the same 400 gr at the tips about 1 %. Kooi (§1.11, ch. 4): "Concentrated masses at the tips or heavier limbs near the tips in combination with an elastic string, appear to be disadvantageous".

## 3. Where the 65 % sits, and what is specific to PX2

| evidence set | rows (bows) | η range, f 0.50 | median | 65 % is |
|---|---|---|---|---|
| **pistol-class, < 3 gr/lbf** | 3 (3) | **0.34–0.75** (0.31–0.69 at f 0.543) | 0.63 (0.58) | above FF78000 and R9, below RX |
| heavy bolts, > 5 gr/lbf | 36 (25) | 0.53–0.82 | 0.71 | below the median (12 of 36 rows below 0.65) |
| of which Adam recurves at 31 in | 14 (14) | 0.61–0.75 | 0.70 | between the hand-shot sheets (0.61–0.63) and the others (0.70–0.75) |
| of which SCA crossbows | 22 (11) | 0.53–0.82 | 0.73 | below the median |
| all usable, one row per bow | 28 | 0.37–0.82 | 0.70 (p10 0.615, p90 0.773, linear interpolation) | not the question: 25 of 28 bows are at 4.5–21 × PX2's bolt ratio |
| compound bows, stated (no rows) | – | 0.78–0.86 | – | below the whole range |
| Kooi's model with PX2's masses at 154 gr (`assumed`, extrapolated) | – | 0.54–0.58 (tip concentrated); 0.61 (tip spread along the limb, upper estimate) | – | above it |

**Bolt mass relative to the bow.** No source publishes the moving mass of a pistol crossbow. The ratios available:
- **Bolt mass per lbf of peak force:** PX2 1.32 gr/lbf at 154 gr. FF78000 1.25–1.50, R9 1.83, RX 2.00 (BAT about 1.15, unusable). Recurve hand bows 6.0–10.9, SCA crossbows 10.5–28. Along the three pistols η goes 0.34–0.41 → 0.63 → 0.75 as the ratio goes 1.4 → 1.83 → 2.00. The step is steeper than bolt mass alone explains (the three bows differ in prod, stock and maker, and all three are advertised), but its direction matches every source that varies bolt mass: Prescott on all 11 bows, Kooi Table 3.10.
- **Bolt mass per joule stored:** PX2 0.505 g/J against 0.26 (FF78000, 110 gr), 0.28 (R9), 0.31 (RX). On this measure PX2 looks heavier than the pistols, but only because its fill factor is 0.263: it stores little energy for its peak force and its limbs are lightly used. This ratio flatters PX2.
- **Effective mass, two-bolt method (Prescott only):** 3–35 g against 62–78 g bolts, M/m = 0.04–0.56.
- **PX2 moving mass** (BAL-01, audited and merged on main; `simulated` on `assumed` CAD-01 masses): physical moving mass about 298 g, i.e. 149 g per side (limb 84.4 g, tip assembly 63.1 g, strings). Referred to the nock: **160.57 g at full draw, 74.13 g at 100 mm, 14.41 g at 50 mm, 0.49 g near brace** (`docs/ballistics/masses.md` §3 on main). 16.1 times the 154 gr bolt at full draw; 90 % of it is the tip assembly.
- **PX2 placed on Kooi Tables 3.10 and 3.11** (rough, `assumed`: Kooi's H bow is a straight bow without cams, Tables 3.10 and 3.11 use an inextensible string, and PX2 lies outside both tables). Two placements:
  - *Whole moving mass per side taken as distributed limb* (149 g): m_a = 4.99 / 149 = 0.034, between 0.0192 (η 0.48) and 0.0384 (0.69): **0.64** by linear interpolation, 0.61 after the 3 points the elastic string costs (Table 4.2, 0.836 → 0.807). This treats PX2's 63.1 g per side of tip, cam and pulley as if it were spread along the limb. Kooi says concentrated tip mass is worse (§1.11, Table 3.11), so this is an **upper estimate** for PX2.
  - *Limb (84.4 g) plus a concentrated tip (63.1 g), the way Kooi models it:* m_a = 4.99 / 84.4 = 0.059 gives 0.798 from Table 3.10. The tip mass m_t = 63.1 / 84.4 = 0.75 is 3.2 times the largest in Table 3.11 (0.231, which costs 7 points at m_a 0.0769), so the table has to be extrapolated. Linear in η (−0.303 per unit m_t): 0.571, then **0.542** with the elastic string. Linear in Kooi's virtual mass K = m_a(1 − η)/η (Table 3.11 gives K 0.0095 → 0.0169, +0.032 per unit m_t, nearly linear over the table): 0.604, then **0.575** with the elastic string. The virtual-mass form cannot go below zero as m_t grows, so it is the more physical extrapolation; the linear-in-η one is the more conservative. Neither is evidence beyond Kooi's range. **Placement with PX2's mass distribution: 0.54–0.58.**
  - Same placement at 232 gr (m_a 0.089): 0.65–0.70; at 260 gr (m_a 0.100): 0.66–0.72. Distributed: 0.73 and 0.76.
  
  Either way PX2 at 154 gr sits where Table 3.10 is steep and where Kooi warns his theory starts to fail. The generator prints these placements (block "Kooi placement of PX2", function `kooi_placement`).

**What could make PX2 different.** In a recurve the limbs still move when the string straightens, and that kinetic energy is what a light bolt leaves behind. In PX2 the cam ratio falls to zero at brace, so the referred mass falls to 0.49 g: kinematically, the bow can hand almost all its kinetic energy to the bolt, as a compound cam does. The cost moves to the string, which has to stop 62 g of bow in the last millimetres (BAL-02 on its branch: 981 N per half to do it at 154 gr, 1.96 J left in string stretch). No published figure shows a pistol-scale cam bow with a 1.3 gr/lbf bolt, so this advantage is a model result, not evidence.

**Finding for the supervisor (numbers, not a rule change).**
1. On the published evidence, **65 % is optimistic for PX2 at 154 gr.** The only bow at PX2's bolt-to-force ratio (FF78000, 1.25–1.50 gr/lbf) implies 0.34–0.41; Kooi's model with PX2's mass ratio and concentrated tip mass 0.54–0.58; the R9 at 1.83 gr/lbf 0.58–0.63, and Kooi with the tip mass spread along the limb 0.61–0.64, both upper estimates for PX2. 65 % at 154 gr is supported only by a model (BAL-02) and by the compound-bow analogy at arrows four times heavier per lbf. The evidence mid (0.54) gives 10.7 J, under the 11 J floor.
2. **The two routes disagree by a factor of two at 154 gr**: 0.35 by analogy with the nearest recurve pistol (0.54 by Kooi with PX2's masses), 0.846 in BAL-02's upper estimate (closure; 0.870 in its 2-DOF reference; EA band 0.747–0.903; not audited, branch `task/BAL-02`, limb modes, hysteresis and friction not included). That gap is the question BAL-03 must answer term by term: how much of the bow's kinetic energy at brace reaches the bolt and how much goes into limb vibration and string stretch.
3. **A heavier bolt (Gabriel's decision) moves PX2 onto the evidence.** At 232 gr PX2 is at the RX's 2.00 gr/lbf, where the pistol rows give 0.69–0.75 and Kooi with PX2's masses 0.65–0.70, and 65 % is no longer optimistic.

**Second finding: the Cobra R9 benchmark row in NORTH_STAR §3 does not match the manufacturer.** NORTH_STAR has 240 fps, 155 gr, 27 J. Ek's own R9 page (S1) gives **220 fps with a 165 gr bolt, 24.05 J printed** (24.04 J recomputed). The source NORTH_STAR names (tenringarchery.com) returns 404. Retailers differ among themselves: power stroke 7.5 or 8 in, bolt 50, 123 or 130 gr. At the manufacturer's figure, the "Cobra R9 class" aim is about 24 J at the bolt, which needs **37 J stored at 65 %** instead of 41 J. NORTH_STAR is not edited by this task. NORTH_STAR's "classic 80 lb pistol" row is the FF78000 and matches its sheet (9.2–11.1 J).

## 4. Loss terms

| loss term | order of magnitude in a source | source | BAL-02 (energy balance) | BAL-03 (time domain) |
|---|---|---|---|---|
| KE left in limbs and tips at separation | 7.3 % of stored, elastic string; 1.6 % KE plus 9.9 % extra potential energy, inextensible string, both for Kooi's straight-limbed H bow | Kooi 1983 Tables 4.5, 4.6 | **computed**, from BAL-01's referred mass at the separation point | **computed** |
| KE left in the string | 8.4 % (12-strand model string). Hickman's rule: the string acts as 1/3 of its mass added to the arrow | Kooi 1983 §4.7, Table 4.4; Hickman 1947 via Kooi | **computed**, with BAL-01 string mass (1.8 % of m_eq) | **computed** |
| Extra potential energy left in limbs and string at separation | 3.6 % (elastic string) | Kooi 1983 §4.8 | **computed** if the string's stiffness is carried | **computed** |
| String and cable stretch, as a loss of η | inextensible → elastic string: 0.836 → 0.807 (−3 points) in Kooi's model; Marlow's model attributes much more (0.74) | Kooi 1983 Table 4.2 | **must be computed**: a rigid string gives a non-credible 95 % for PX2 (BAL-01 §5; BAL-02's rigid bound 0.954) | **computed** |
| Limb material hysteresis | loss factor of pultruded unidirectional E-glass/epoxy (74 % fibre, Ø5 mm rod): η_loss = 4.86e-3 + 4.92e-5·f, 0.0083 at 70 Hz, 0.021 at 320 Hz. The source calls the material linear viscoelastic with quadratic damping (loop area ∝ amplitude²) and defines η_loss = D/(2πW) for a fully reversed cycle. A draw and release is 0 → max → 0, a cycle of amplitude max/2, so its loop as a fraction of the energy at full draw is **(π/2)·η_loss: 0.76 % at 0 Hz (extrapolated), 1.15 % at 50 Hz, 1.30 % at 70 Hz, 3.24 % at 320 Hz** (the top of the tested range). The first two submissions used 2π·η_loss (3.1–5.2 %), the fully reversed cycle, four times too much (audit BAL-06.2 finding 1). **Caveats:** measured at strain amplitudes of 120 to ±420 µε, where the paper finds it amplitude-independent; PX2's limbs reach 10 000 µε (1.00 %), 24 times more, so the figure is extrapolated in amplitude as well as frequency. The same paper's loss factor is 9–69 % below Gibson and Plunkett's and 452–1023 % above Mazza et al.'s for the same class of material: laboratories differ by up to a factor 10. Order of the launch share: **about 1 %, band 0.75 to 3.3 %, weakly founded.** Nominal 1.2 % is the 50–70 Hz value; the band runs over the source's own frequency range (0 to 320 Hz) because the frequency that represents PX2's release is BAL-03's to compute. The amplitude extrapolation and the inter-laboratory spread are not quantified by any source and are not added to the number; they are why it stays `assumed` | Jamaludin 1992 (L3), eq. 5 and its damping definition; ASTM F1832 defines hysteresis as the area between the draw and let-down curves (L7); generator block "Hysteresis" | **assumed**, nominal 1.2 %, band 0.75–3.3 % | **assumed**: a loss force proportional to the limb's elastic force, fraction 0 in the nominal, 0.02 and 0.05 shown (not fitted to η_loss; BAL-03 rework); not a substitute for a let-down curve on PX2's own limbs |
| Bolt on rail friction | no controlled source found. A reviewer reported 321 and 322 fps with and without rail lube: 1 fps is 0.31 % in speed, 0.62 % in energy, about the resolution of a chronograph, so it says "no detectable difference" rather than measuring a friction loss. Search summary of bestcrossbowsource.com only, not read | L6 (weak) | **assumed**, 0–1.5 % (wider than the 0.62 % because the source is unread and lubrication reduces friction without removing it) | **computed** with an `assumed` μ 0.2 on the bolt's weight only (about 0.02 N); the string-on-rail normal force from the nock geometry is not modelled (BAL-03 rework) |
| Axle and pin friction (cams, idlers) | no published figure for bows. Compounds reach 78–86 %, which bounds it at a few percent | – | **assumed** (0–3 %) | **estimated, first order** (BAL-03 rework): μ·\|pin load\|·r·ω_rel integrated on BAL-03's pin-load history, Ø6 pin, μ 0.05 / 0.15 / 0.30 `assumed`: 0.4 / 1.1 / 2.2 % of E at 154 gr (`docs/ballistics/shot_dynamics.md` §8); not fed back into the dynamics |
| Vibration and settling after separation | everything not in the bolt: (1 − η)·E, dissipated by damping and stops (Kooi eq. 4.101). For PX2: 6.9 J of 19.76 J at 65 %, 12.8 J at the 0.35 low bound | Kooi 1983 §4.8 | **computed** as the residual (the after-shot load input) | **computed** for the static-shape bow (time history, energy left at exit); limb vibration modes are in neither BAL-02 nor BAL-03 and go to BAL-11 (SUP 2026-12-01 15:47; BAL-11 hands the after-shot ringing to BAL-04) |
| Losses that do not scale with bolt mass (hysteresis, friction, fill) together | for the SCA crossbows, m/(m+M) over KE/E_lin is 0.69/0.57 on bow A, about 17 % of E if the curve is linear | S6, computed here | cross-check of the sum of the assumed terms | same |

Sum of the assumed terms (hysteresis 0.75–3.3, rail 0–1.5, axles 0–3): **about 1 to 8 % of stored energy, nominal about 3.5 %** (1.2 + 0.75 + 1.5), which BAL-02 subtracts from its computed η. The second submission said 2 to 9 % with a 3 % hysteresis nominal; the correction is +1.8 points of η at nominal. The computed terms (limb, tip, cam and string KE, string stretch) are where PX2's design shows: 160.57 g referred at full draw, tip-heavy, a no-let-off cam whose ratio runs down to zero at brace.

## 5. What is not available

- No published draw-force curve for any pistol or compound crossbow; no compound row is usable. Three US patents (6,155,243 "Crossbow having a no let-off cam", 7,891,348 "Compact crossbow with improved efficiency", 7,047,958 "Compact archery compound bow with improved efficiency features") were downloaded as scans without a text layer and not read. They may contain curves.
- No moving mass is published for any pistol crossbow, so the pistol rows can be placed against PX2 by bolt per force or per joule, not by bolt per moving mass.
- No measured hysteresis exists for the 5 mm pultruded strips PX2 uses, at any strain near 1 %.

## 6. Bounds proposed for BAL-02

To be carried next to the model's own η. They are not a check and change no limit; the North Star's 65 % stays as written.

**At the 154 gr bolt (1.32 gr/lbf):**

| bound | η | bolt KE at 19.762 J (`simulated` E) | reason |
|---|---|---|---|
| low | **0.35** | 6.9 J | The FF78000, the only usable bow at PX2's bolt-to-force ratio: 0.34–0.41 at f 0.50, 0.31–0.38 at the measured recurve fill. This is what PX2 gives if the cam's advantage at brace is lost to string stretch and limb vibration. |
| mid | **0.54** | 10.7 J | Kooi's model with PX2's own mass ratio and mass distribution (limb 84.4 g plus a concentrated 63.1 g tip per side, elastic string): 0.54 extrapolating Table 3.11 linearly in η, 0.58 linearly in virtual mass (§3). It is the only estimate that uses PX2's masses. Every other source points at or below it once its bias is stated: the R9 (0.58–0.63) is at 1.83 gr/lbf, a heavier bolt ratio than PX2's 1.32, and Kooi with the tip spread along the limb (0.61–0.64) ignores the tip-mass penalty, so both are upper estimates; the FF78000 at PX2's ratio is lower (0.31–0.41). Of Kooi's two extrapolations the lower one is taken because the one bow at PX2's ratio lies below both. Rule: the source with PX2's masses, at the end of its spread toward the bow at PX2's bolt ratio. |
| high | **0.86** | 17.0 J | An evidence ceiling: the top of the compound-bow range (78–86 %), reached with arrows about 4 times heavier per lbf than PX2's bolt. Every source that varies bolt mass (Prescott on all 11 bows, Kooi Table 3.10) shows η falling with a lighter bolt, so no published figure supports more than 0.86 for PX2. It is reached only if the cam hands almost all the bow's kinetic energy to the bolt. No published pistol figure exceeds 0.75. |

**At a 230–260 gr bolt (2.0–2.2 gr/lbf, the RX's ratio):** low **0.55** (R9 with the measured recurve fill, 0.58, at the lighter ratio 1.83), mid **0.70** (same rule as at 154 gr: Kooi with PX2's masses gives 0.65–0.70 at 232 gr and 0.66–0.72 at 260 gr; the bow at this ratio, the RX, is at 0.69–0.75, above both, so the upper end of Kooi's spread at 232 gr is taken), high **0.86** (same ceiling). Bolt KE at 19.762 J: 10.9 / 13.8 / 17.0 J.

None of these bounds uses BAL-02. If BAL-02's computed η falls outside its band, that is a finding to explain term by term, not a number to adjust. **BAL-02 against the band (result):** at 154 gr its 0.846 (upper estimate, not audited, no hysteresis or friction) is inside the band, 0.01 under the ceiling and 0.31 above the evidence mid; its 2-DOF reference 0.870 is 0.01 above the ceiling. After the nominal 3.5 % of assumed losses (§4) 0.846 becomes about 0.81, still 0.27 above the mid. The low-to-high spread (0.35–0.86) is the measure of how little the evidence constrains a cam pistol with a light bolt.

**The 11 J floor (η ≥ 0.557 at 19.762 J).** It lies between the low and the mid at 154 gr, and inside the spread of the mid's own source (0.54–0.58). The evidence alone cannot say PX2 reaches 11 J at 154 gr. At 230–260 gr the mid gives 13.8 J; the low (10.9 J) is just under the floor.

## 7. What one chronograph reading would calibrate

- **One shot, one bolt mass:** η directly, once the draw-force curve is measured (a scale and a ruler at ten draw points). That fixes the stored energy as `measured` instead of `simulated`. η inherits every error in E.
- **Two bolt masses (154 gr and the heavy bolt), same session:** Prescott's two-bolt method gives the effective mass M and the released energy W. The losses split into the part that scales with bolt mass (moving mass of limbs, cams and string: BAL-01/BAL-02 territory) and the part that does not (hysteresis and friction: the `assumed` terms of §4). It is the cheapest test that checks BAL-01's referred mass and decides between the literature route (0.35 by analogy, 0.54 by Kooi with PX2's masses) and BAL-02's 0.846 (§3).
- **A let-down curve** (force on the way back from full draw) gives PX2's own hysteresis and replaces the extrapolated Jamaludin figure.
- **Accuracy needed:** ±1 % on speed is ±2 % on KE, about ±1.3 points of η. Prescott's M is far more sensitive: one outlier shot moves F's effective mass from 7.4 to 2.5 g (§2.B).

## 8. Sources

Read 2026-12-01 unless stated. Retail and manufacturer pages are advertisements: `assumed`.

- S1 Ek Archery, Cobra System R9 and RX product pages: https://www.ek-archery.com/products-detail/cobra_system_r9__1/ , https://www.ek-archery.com/products-detail/cobra_system_rx/
- S2 tenringarchery.com, Cobra R9 (NORTH_STAR's source). Product and search URLs return 404.
- S3 Merlin Archery, Cobra R9 (240 fps, 90 lb, 8 in stroke) and Cobra bolts (50 gr): https://www.merlinarchery.co.uk/ek-archery-cobra-r9-crossbow.html , https://www.merlinarchery.co.uk/ek-archery-cobra-r9-crossbow-bolts.html . Marine Deals (240 fps, 90 lb, 7.5 in, no bolt mass): https://marine-deals.co.nz/ek-archery-cobra-r9-crossbow-90lbs
- S4, S5 Adam Archery force-draw sheets, ILF 17 in and 21 in risers: https://www.3riversarchery.com/pdf/Adam-Archery-Draw-Curve-17-inch.pdf , https://www.3riversarchery.com/pdf/Adam-Archery-Draw-Curve-21-inch.pdf
- S6 J. Prescott, "An analysis of crossbow data", 2003, rev. 2005-11-02, with the appendix of S. S. Faust's test of 2003-04-12: http://jpnet.ca/data/archery/crossbow.pdf
- S7 Firefield, FF78000 Stinger Pistol Crossbow spec sheet: https://cdn.shopify.com/s/files/1/0982/3962/files/FF78000_Pistol_Crossbow_Spec_Sheet_web_1.pdf (first submission said "not re-found"; found again for the rework).
- S8 Man Kung MK-80A4AL/PL retail listings seen in search results (80 lb, 160 fps; one retailer gives a 6.8 in stroke; 6.5 in aluminium bolts, mass not given). Not fetched.
- S9 Pyramyd Air, Ballista BAT: https://www.pyramydair.com/product/ballista-bat-compound-crossbow?m=4023
- S10 Pyramyd Air, Ballista BAT Reverse: https://pyramydair.com/product/ballista-bat-reverse-compound-crossbow?m=4104
- S11 PX2: NORTH_STAR §3 and STR-01 (517.01 N, 19.762 J, 145.6 mm, `simulated`); BAL-01 `docs/ballistics/masses.md` on main (audited, done 2026-12-01 04:51); BAL-02 `ops/reports/BAL-02.md` on branch `task/BAL-02` (not audited).
- L1 B. W. Kooi, *On the Mechanics of the Bow and Arrow*, PhD thesis, Groningen, 1983: https://www.bio.vu.nl/thb/users/kooi/thesis.pdf . Cites Hickman, Nagler and Klopsteg, *Archery: the technical side*, 1947, and Marlow.
- L3 N. Jamaludin, "Measurement of damping capacity of pultruded glass fibre-reinforced composite by forced vibration technique", *Jurnal Kejuruteraan* 4 (1992) 3–12: https://www.ukm.my/jkukm/wp-content/uploads/2016/04/3-12.pdf
- L4 D. Hurteau, "How to buy the perfect compound bow for hunting", Field & Stream, 2026-01-23: https://www.fieldandstream.com/gear/how-to-buy-the-perfect-compound-bow-for-hunting
- L5 Hunting Network, "Understanding Compound Bows", bowhunting.com, 2020-06-15: https://bowhunting.com/?p=9511
- L6 bestcrossbowsource.com rail-lube reviews (https://www.bestcrossbowsource.com/?p=8478). Search summary only, not read.
- L7 ASTM F1832-07, force-draw and let-down curves. Abstract only: https://store.astm.org/f1832-07.html

## 9. Answers to audit BAL-06.1

| # | Finding | Answer |
|---|---|---|
| 1 | FF78000 row unusable for "source not re-found"; the sheet is public | Fixed. Sheet fetched and read (S7); row `FF78000` usable, curve shape assumed, bolt mass a range: η 0.340–0.408 (f 0.50), 0.313–0.376 (f 0.543). It now sets the low bound (0.35). The 0.55 low bound is withdrawn. |
| 2 | Adam rows divide 31 in KE by the area to 32 in | Fixed. The 14 curves are in the generator; area to 32 in reproduces the printed values within +0.17 to +0.88 %; η is now KE over the area to 31 in: 0.697–0.754 unflagged, 0.610–0.633 flagged (auditor, printed area minus the last segment: 0.699–0.759 / 0.614–0.636; the difference is the 0.2–0.9 % integration offset). The sheet's η is kept as `eta_alt`. Recurve fill restated at the shot draw: 0.543 (was 0.532 at 32 in). |
| 3 | SCA prod types are stated | Fixed. `bow_type` carries material, style and brace height for all 22 rows; §2.B gives medians by style and what the linear fill means for each. Table 1 effective masses reproduced for C and F by removing one outlier shot each. |
| 4 | Pooled statistics do not answer "for a bow of this size" | Fixed. Evidence split into pistol-class (< 3 gr/lbf, 3 bows) and heavy (> 5 gr/lbf, 25 bows); `bolt_class` and `distinct_bow` columns; where 65 % sits is said against the pistol class; bounds re-reasoned on it and on Kooi Table 3.10 with PX2 placed (m_a 0.034 → about 0.61–0.64). |
| 5 | Hysteresis: strain range of the source not stated | Fixed in §4: 120–420 µε tested against PX2's 10 000 µε (24 ×), inter-laboratory spread up to a factor 10; band kept `assumed` and called weakly founded; let-down curve named as the measurement that settles it (§7). |
| 6 | BAL-01 label stale | Fixed: quoted from main, audited, done 04:51; numbers unchanged. |
| 7 | Small errors | (a) usable gr/lbf range restated (pistol 1.25–2.00, heavy 6.0–28). (b) Kooi's H bow called straight-limbed. (c) unused constant removed; the generator was rewritten. (d) percentiles by linear interpolation, function in the generator. |

## 10. Answers to audit BAL-06.2

| # | Finding | Answer |
|---|---|---|
| 1 | Hysteresis converted with 2π·η_loss (fully reversed cycle); a draw and release is 0 → max → 0 | Accepted and fixed. With the source's quadratic damping the loop of a 0 → max → 0 cycle is (π/2)·η_loss of the energy at full draw: 0.76 % (0 Hz), 1.15 % (50 Hz), 1.30 % (70 Hz), 3.24 % (320 Hz). §4 now carries nominal 1.2 %, band 0.75–3.3 % (the source's frequency range); the amplitude extrapolation stays a stated caveat, not a multiplier. Assumed-term sum 2–9 % → 1–8 %, nominal 3.5 %. Generator block "Hysteresis". |
| 2 | Mid 0.60 sits 0.043 above the 11 J floor and both its reasons are upper estimates for PX2 | Accepted. The mid is now argued from the one source that carries PX2's own masses, Kooi with a concentrated tip: 0.54 (linear in η, the auditor's extrapolation, reproduced) to 0.58 (linear in Kooi's virtual mass). R9 and the distributed-mass Kooi figure are named as upper estimates and no longer set the mid. Mid **0.54** (10.7 J), 0.3 J under the floor; the floor sits inside the source's spread, and §1, §6 and the report now say the evidence cannot show 11 J at 154 gr. The same rule gives 0.70 at 230–260 gr (was 0.68). Generator block "Kooi placement of PX2". |
| 3 | High 0.85 cites BAL-02's 0.846 | Accepted. High is now **0.86** at both bolt masses, from evidence only (top of the compound range at heavier arrows; lighter bolts only lower η). BAL-02 is placed against the band as a result in §1 and §6: 0.846 inside, 0.870 0.01 above the ceiling. |
| 4 | Rail lube: "under 0.6 % in speed, 1.3 % in energy" does not follow from 321 vs 322 fps | Fixed: 1 fps is 0.31 % in speed, 0.62 % in energy; stated as a resolution-level "no detectable difference". The assumed band 0–1.5 % is kept, with its reason given. |
