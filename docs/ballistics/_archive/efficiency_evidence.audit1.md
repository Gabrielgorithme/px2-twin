# Launch efficiency: what the 65 % assumption rests on

Task BAL-06, 2026-12-01. Documents only. No file under `px2_twin/sims/` is touched. Every number in this file is `assumed`: advertised figures, literature figures, or the measurements of a third-party test report, which are the source's measurements and not PX2's. PX2 numbers quoted for comparison are labelled where they appear. Nothing here is `measured` by PX2 and nothing is validated.

Efficiency η = bolt kinetic energy at separation / energy stored from brace to full draw (ASTM F1832/F1544 definition, Kooi 1983 §1.9). Table: `efficiency_evidence.csv`. Generator: `python docs/ballistics/efficiency_evidence_build.py` (rewrites the CSV, prints every row).

## 1. Result in one paragraph

38 usable rows from four sources give η = **0.53 to 0.82, median 0.67** (10th percentile 0.575, 90th 0.775). The two pistol crossbows with manufacturer figures give **0.63 (Cobra R9, 165 gr) and 0.75 (Cobra RX, 260 gr)** with a linear curve, 0.59 and 0.71 with a measured recurve curve shape. Measured recurve hand bows with 462 gr arrows give 0.65 to 0.70 (0.57 to 0.59 for the hand-shot heavy limbs). Compound bows are quoted at 78 to 86 % by a 2026 magazine test, with no method published. **The North Star's 65 % sits at the median of the evidence**: it is neither optimistic nor pessimistic for a bow class taken as a whole. It is optimistic for PX2's 154 gr bolt in one respect. At 1.33 gr per lbf of peak force, PX2's bolt is lighter than in every usable row (1.7 to 28 gr/lbf). The bolt-mass effect is visible in every source that varies it. Proposed bounds for BAL-02: **low 0.55, mid 0.65, high 0.80** (§6).

## 2. Evidence table

Columns of the CSV: peak force F, power stroke L, fill factor f = E/(F·L), stored energy E, bolt mass m, speed v, bolt KE, η, an alternative η with the measured recurve fill, bolt mass per joule stored, bolt grains per lbf, and the effective (virtual) mass where the source allows it. The stored energy comes from a measured curve (group A), or from peak force and stroke with the curve shape stated (groups B, C). For a compound, the curve shape is not published, so the row is listed as unusable.

**Curve shape used where no curve is published.** A recurve crossbow is taken as linear from zero at brace (f = 0.50). The alternative is the fill measured on the 14 Adam Archery recurve curves: **f = 0.532 (0.523 to 0.539)**, from brace at 8 in to the last tabulated point at 32 in. This lowers η by 6 %. The prod type of the SCA crossbows is not stated, so the same two values are used for them.

### A. Recurve hand bows, measured force-draw curve (S4, S5)

| rows | peak force | stored | arrow | η | gr/lbf | g/J |
|---|---|---|---|---|---|---|
| 8 sheets, limbs 35–50 lb | 199–275 N | 64.1–88.9 J | 462 gr (29.94 g), 54.6–63.4 m/s | **0.646–0.700** | 7.5–10.3 | 0.34–0.47 |
| 6 sheets, limbs 55–65 lb | 313–359 N | 102–116 J | 460–462 gr, 63.4–67.1 m/s | **0.568–0.588** | 5.7–6.6 | 0.26–0.29 |

Read from the sheets: peak force, stored energy (ft·lb), arrow KE, efficiency, arrow mass. Computed: SI units, speed from KE and mass, f. The sheet's own note on the 55 lb sheet reads: "To get the arrow speed I shot it myself through the chronograph … I am not sure if I came to full draw or how accurate I was with the reading on the chronograph." The low group is flagged for that reason. Its stored energy is also 15–20 % higher, at a lower gr/lbf.

### B. Crossbows, measured peak force, stroke and speed (S6)

These are eleven SCA combat crossbows from Faust's test of 2003-04-12, as published by Prescott. The peak force was measured with a bow scale and the power stroke with a ruler (published as in-lb = stroke × force). Speeds were chronographed, averaging about 12 shots per bolt. Bolts were "about" 77.96 g (egg Baldar) and 62.38 g (UHMW), both very heavy for the bow.

| bow | F N | L mm | E J (f 0.50) | η Baldar | η UHMW | M_eff g (two-bolt) |
|---|---|---|---|---|---|---|
| A | 338 | 240 | 40.5 | 0.571 | 0.530 | 34.9 |
| B | 325 | 208 | 33.8 | 0.691 | 0.645 | 31.2 |
| C | 409 | 162 | 33.1 | 0.785 | 0.773 | 5.3 |
| D | 191 | 205 | 19.6 | 0.658 | 0.616 | 30.1 |
| E | 289 | 205 | 29.6 | 0.772 | 0.749 | 10.5 |
| F | 285 | 222 | 31.6 | 0.664 | 0.650 | 7.4 |
| G | 214 | 210 | 22.4 | 0.631 | 0.589 | 31.1 |
| H | 205 | 351 | 35.9 | 0.774 | 0.724 | 30.1 |
| J | 338 | 195 | 33.0 | 0.759 | 0.747 | 5.3 |
| K | 316 | 235 | 37.1 | 0.823 | 0.790 | 15.7 |
| L | 285 | 227 | 32.3 | 0.752 | 0.728 | 12.1 |

Range 0.53–0.82 at f 0.50, and 0.50–0.77 at f 0.532. The heavier bolt is more efficient on all 11 bows, by 1.2 to 5.0 points for 25 % more mass. Crossbow C: the source corrected its poundage from 92 to 102 lb, but the table still prints 92. At 102 lb, η falls by a factor 92/102 (C: 0.708 / 0.697).

**Prescott's own efficiency differs from this one.** Prescott solves two equations, ½mv² = m/(m+M)·W, one per bolt, for the effective mass M and the energy W. He then calls m/(m+M) the efficiency: about 64–97 % in his Table 1, and 0.94 to 0.95 for C and J from the M values above. This W is the energy released, back-solved from the speeds, and not the stored energy. Every loss that does not scale with bolt mass (hysteresis, friction, a curve fill below 0.5) is hidden inside it. The gap between his number and the one here measures those losses. For A it is 0.69 against 0.57, a factor 0.83. Two bolt masses through one chronograph separate the two kinds of loss (§7).

### C. Pistol crossbows, advertised (S1, S2, S3, S7–S10)

| row | type | F N | L mm | speed, bolt | bolt KE J | E J | η (f 0.50 / 0.532) | gr/lbf | usable |
|---|---|---|---|---|---|---|---|---|---|
| Ek Cobra R9, manufacturer (S1) | recurve | 400 | 190.5 | 220 fps, 165 gr | 24.04 | 38.1 | **0.630 / 0.593** | 1.83 | yes, curve shape assumed |
| Ek Cobra RX, manufacturer (S1) | recurve | 578 | 190.5 | 230 fps, 260 gr | 41.40 | 55.1 | **0.752 / 0.707** | 2.00 | yes, curve shape assumed |
| Cobra R9 as in NORTH_STAR §3 (S2) | recurve | 400 | 190.5 | 240 fps, 155 gr | 26.87 | 38.1 | 0.705 / 0.663 | 1.72 | **no**: source not re-found, contradicts S1 |
| Classic 80 lb pistol, NORTH_STAR §3 (S7) | recurve | 356 | 152.4 | 175 fps, 100–120 gr | 9.2–11.1 | 27.1 | 0.340–0.408 | 1.25–1.5 | **no**: FF78000 sheet not re-found |
| Man Kung MK-80A4 (S8) | recurve | 356 | 172.7 | 160 fps, mass not published | – | 30.7 | – | – | **no**: bolt mass unknown |
| Ballista BAT (S9) | compound | 578 | 171.5 | 330 fps, 149 gr implied | 48.81 | not established | f·η = 0.492 | 1.15 | **no**: cam curve not published |
| Ballista BAT Reverse (S10) | compound, reverse draw | 667 | 209.6 | 420 fps, 140 gr implied | 74.57 | not established | f·η = 0.533 | 0.94 | **no**: cam curve not published |

Ballista prints both speed and kinetic energy, so the bolt mass is implied: m = 2·KE/v². For the compounds the only computable number is f·η = KE/(F·L). At η 0.65 the BAT needs f = 0.76 and the Reverse f = 0.82; at η 0.80, 0.62 and 0.67. Those are high but possible fills for a let-off cam. "Up to" speeds are maxima, so these rows say nothing firm about efficiency. They are kept for completeness. PX2's own fill is 0.263 (`simulated`, STR-01).

### D. Compound bows: literature range only, no usable rows

- Field & Stream annual bow test (L4, D. Hurteau, 2026-01-23): bows near the bottom of the rankings "had efficiencies between 78 and 80 percent", those near the top between 80 and 86 %. The method, arrow mass and stored energy per bow are not published, so these are not rows.
- bowhunting.com (L5, 2020): "The most efficient bows on the market today have efficiency ratings in the range of 80% to 85%". The definition is the one used here. No data.
- A manufacturer engineer quoted by Outside magazine claims 87 to 89 %. The page was behind a login and was not read, so the claim is not used.
- Context: these are hand-held compounds shooting IBO-class arrows of about 5 gr/lbf (350 gr at 70 lb, L5). That is 3.8 times PX2's 1.33 gr/lbf.

### E. Model results from the literature (`simulated` by the source, not measurements)

Kooi 1983 (L1), straight-limbed "H" bow after Hickman:
- Inextensible massless string: η 0.89 in Kooi's continuum model. Hickman's rigid-limb, elastic-hinge model gives 1.00 for the same bow (§1.10).
- String with mass, inextensible: 0.836. Elastic string with mass (12 strands): **0.807** (Tables 4.2, 4.5). Marlow's rigid-limb model gives 0.74 for the same bow. Marlow is quoted as having measured about 80 % "for more popular bows" (§4.6).
- Efficiency against arrow mass, inextensible string, at a dimensionless half arrow mass m_a (arrow half-mass over limb mass) of 0.0192 / 0.0384 / 0.0769 / 0.1538 / 0.3077: **η 0.48 / 0.69 / 0.89 / 0.98 / 0.98** (Table 3.10). Efficiency collapses for light arrows.
- Concentrated tip masses m_t = 0 to 0.23 (inextensible string): η 0.89 → 0.82 (Table 3.11). Hickman's experiment, quoted there: 400 gr added to the arrow cost 25 % of speed; the same 400 gr at the tips cost about 1 %. Kooi adds (§1.11, ch. 4): "Concentrated masses at the tips or heavier limbs near the tips in combination with an elastic string, appear to be disadvantageous". The tip mass is cheap only while the string is stiff.

## 3. Where the 65 % sits, and what is specific to PX2

| evidence set | η range | median | 65 % is |
|---|---|---|---|
| all 38 usable rows | 0.53–0.82 | 0.67 | at the median (14 of 38 rows below it) |
| pistol crossbows, manufacturer (2) | 0.59–0.75 | – | between R9 (0.59–0.63) and RX (0.71–0.75) |
| measured recurve curves (14) | 0.57–0.70 | 0.65 | at the median |
| SCA crossbows, heavy bolts (22) | 0.50–0.82 | 0.73 (f 0.50) / 0.68 (f 0.532) | below the median |
| compound bows, stated (no rows) | 0.78–0.86 | – | below the whole range |

**Bolt mass relative to the bow.** No source publishes the moving mass of a pistol crossbow. The ratios available are these:
- **Bolt mass per lbf of peak force:** PX2 1.33 gr/lbf at 154 gr. The R9 has 1.83, the RX 2.00, the unusable classic 80 lb 1.25–1.5 and the BAT about 1.15. Recurve bows have 5.7–10.3 and the SCA crossbows 10.5–28. PX2 is the lightest of any usable row.
- **Bolt mass per joule stored:** PX2 0.50 g/J, against 0.28 for the R9 and 0.31 for the RX. On this measure PX2 is heavier than the pistols, but only because its fill factor is low (0.263): it stores little energy for its peak force.
- **Effective mass, two-bolt method (Prescott only):** 5–35 g against 62–78 g bolts, ratio M/m = 0.07–0.56.
- **PX2 referred mass** (BAL-01, `simulated` on `assumed` masses, **not audited**: BAL-01 waits for its third audit and is not merged on main): **160.57 g at full draw, 74.13 g at 100 mm, 14.41 g at 50 mm**, about 0.5 g near brace. That is 16.1 times the 154 gr bolt at full draw. 90 % of it is the tip assembly: tip rest 48 %, cam 26 %, the 50 mm limb tip straight 16 %.

**Finding for the supervisor (numbers, not a rule change).** The North Star's 65 % is the median of the published evidence and needs no change as a planning number. For PX2 it is on the optimistic side of the middle, for two reasons:
- PX2's bolt is lighter per unit of force than in any usable row. Every source that varies bolt mass shows η falling as the bolt gets lighter: Prescott on all 11 bows, Kooi Table 3.10, the R9 → RX step.
- 90 % of PX2's referred mass sits at the tips, which Kooi names as disadvantageous with an elastic string.

A heavier bolt, which Gabriel has already chosen, pushes the other way. At 260 gr PX2 would be at 2.24 gr/lbf, above both Cobras.

**Second finding: the Cobra R9 benchmark row in NORTH_STAR §3 does not match the manufacturer.** NORTH_STAR has 240 fps, 155 gr, 27 J. Ek's own R9 page (S1) gives **220 fps with a 165 gr bolt, 24.05 J printed** (24.04 J recomputed). The source NORTH_STAR names (tenringarchery.com) returns 404 today. Retailers differ among themselves: power stroke 7.5 or 8 in, bolt 50, 123 or 130 gr. At the manufacturer's figure, the "Cobra R9 class" aim is about 24 J at the bolt, which needs **37 J stored at 65 %** instead of 41 J. NORTH_STAR is not edited by this task. The "classic 80 lb pistol" row (9–11 J) could not be traced to its spec sheet either. Taken as printed, that row implies η 0.34–0.41 with a linear curve, far below 65 %.

## 4. Loss terms

| loss term | order of magnitude in a source | source | BAL-02 (energy balance) | BAL-03 (time domain) |
|---|---|---|---|---|
| KE left in limbs and tips at separation | 7.3 % of stored, elastic string; 1.6 % KE plus 9.9 % extra potential energy, inextensible string (recurve model) | Kooi 1983 Tables 4.5, 4.6 | **computed**, from BAL-01's referred mass at the separation point | **computed** |
| KE left in the string | 8.4 % (12-strand model string). Hickman's rule: the string acts as 1/3 of its mass added to the arrow | Kooi 1983 §4.7, Table 4.4; Hickman 1947 via Kooi | **computed**, with BAL-01 string mass (1.8 % of m_eq) and the 1/3 rule | **computed** |
| Extra potential energy left in limbs and string at separation | 3.6 % (elastic string) | Kooi 1983 §4.8 | **computed** if the string's stiffness is carried | **computed** |
| String and cable stretch, as a loss of η | inextensible → elastic string: 0.836 → 0.807 (−3 points) in Kooi's model; Marlow's model attributes much more (0.74) | Kooi 1983 Table 4.2 | **must be computed**. BAL-01 §5 shows that a rigid string gives a non-credible 95 % for PX2 | **computed** |
| Limb material hysteresis | loss factor of pultruded unidirectional E-glass/epoxy (74 % fibre, Ø5 mm rod): η_loss = 4.86e-3 + 4.92e-5·f, so 0.0083 at 70 Hz and 0.021 at 320 Hz. Energy per full cycle 2π·η_loss = 3.1 % (extrapolated to 0 Hz) to 5.2 % (70 Hz). The draw is slow and the release fast, so the launch carries part of it: **order 1.5 to 5 %** | Jamaludin 1992 (L3), eq. 5; ASTM F1832 defines the hysteresis as the area between the draw and let-down curves (L7) | **assumed**, as a fixed fraction (nominal 3 %, band 1.5–5 %) | **assumed** (proportional damping fitted to η_loss); not a substitute for a let-down curve |
| Bolt on rail friction | no controlled source found. A reviewer measured 321–322 fps with and without rail lube (no detectable change, so under 0.6 % in speed and 1.3 % in energy). Seen only in a search summary of bestcrossbowsource.com, not read | L6 (weak) | **assumed**, 0–1.5 % | **computed** with an `assumed` μ and the string-on-rail normal force from the nock geometry |
| Axle and pin friction (cams, idlers) | no published figure found for bows. Compounds reach 78–86 %, which bounds it at a few percent | – | **assumed** (0–3 %) | **computed** from the draw_force axle reactions with an `assumed` μ and the CAD pin radii |
| Vibration and settling after separation | everything not in the bolt: (1 − η)·E, dissipated by damping and stops (Kooi eq. 4.101). For PX2 at 65 %, 6.9 J of 19.8 J | Kooi 1983 §4.8 | **computed** as the residual (the after-shot load input) | **computed** (time history) |
| Losses that do not scale with bolt mass (hysteresis, friction, fill) together | for the SCA crossbows, m/(m+M) over KE/E_lin is 0.69/0.57 on bow A, i.e. about 17 % of E if the curve is linear | S6, computed here | used as a cross-check of the sum of the assumed terms | same |

Sum of the assumed terms (hysteresis, rail, axles): **about 2 to 9 % of stored energy**, which BAL-02 subtracts from its computed η. The computed terms (limb, tip, cam and string KE, string stretch) are where PX2's design shows: 160 g referred at full draw, tip-heavy, a no-let-off cam whose ratio runs down to zero at brace.

## 5. What is not available

- No published draw-force curve was found for any pistol or compound crossbow, so no compound row is usable. Three US patents (6,155,243 "Crossbow having a no let-off cam", 7,891,348 "Compact crossbow with improved efficiency", 7,047,958 "Compact archery compound bow with improved efficiency features") were downloaded. They are scanned images without a text layer and were not read. They may contain curves and should be OCR'd if a compound curve becomes the deciding input.
- No moving mass is published for any pistol crossbow.
- No measured hysteresis exists for the 5 mm pultruded strips PX2 uses. The Jamaludin rods are the closest material and the wrong shape.

## 6. Bounds proposed for BAL-02

To be carried next to the model's own η, at the 154 gr bolt. They move up with bolt mass; the sweep should report them at each mass.

| bound | η | bolt KE at 19.8 J stored (`simulated` E) | reason |
|---|---|---|---|
| low | **0.55** | 10.9 J | Below the 10th percentile of the usable rows (0.567–0.575). PX2's bolt is lighter per lbf than any of them. The R9 with a measured recurve fill gives 0.59, and the hand-shot heavy recurves 0.57–0.59. Kooi's tip-mass and elastic-string penalty applies to a tip-heavy bow. |
| mid | **0.65** | 12.9 J | The North Star value, unchanged; the median of the evidence (0.664–0.668); between R9 and RX. |
| high | **0.80** | 15.8 J | Kooi's elastic-string recurve model (0.807), Marlow's measured 80 %, the stated compound range (78–86 %, with arrows four times heavier per lbf). No pistol-crossbow row exceeds 0.75. |

If BAL-02's computed η falls outside 0.55–0.80 at 154 gr, that is a finding to explain term by term, not a number to adjust.

## 7. What one chronograph reading would calibrate

- **One shot, one bolt mass:** η directly, once the draw-force curve is measured (a scale and a ruler at ten draw points). That fixes the stored energy as `measured` instead of `simulated`. The draw-force measurement is worth as much as the chronograph: η inherits every error in E.
- **Two bolt masses (154 gr and the heavy bolt), same session:** Prescott's two-bolt method gives the effective mass M and the released energy W. The losses split into the part that scales with bolt mass (moving mass of limbs, cams and string: BAL-01/BAL-02 territory) and the part that does not (hysteresis and friction: the `assumed` terms of §4). It is the cheapest test that checks BAL-01's referred mass.
- **Accuracy needed:** a ±1 % speed error is ±2 % on KE, about ±1.3 points of η. A ±5 % error on the bolt mass moves Prescott's M by much more, as his own A-bow example shows (0.64–0.76).

## Sources

Read 2026-12-01 unless stated. Retail and manufacturer pages are advertisements: `assumed`.

- S1 Ek Archery, Cobra System R9 and RX product pages: https://www.ek-archery.com/products-detail/cobra_system_r9__1/ , https://www.ek-archery.com/products-detail/cobra_system_rx/
- S2 tenringarchery.com, Cobra R9 (NORTH_STAR's source). Product and search URLs return 404.
- S3 Merlin Archery, Cobra R9 (240 fps, 90 lb, 8 in stroke) and Cobra bolts (50 gr): https://www.merlinarchery.co.uk/ek-archery-cobra-r9-crossbow.html , https://www.merlinarchery.co.uk/ek-archery-cobra-r9-crossbow-bolts.html . Marine Deals (240 fps, 90 lb, 7.5 in, no bolt mass): https://marine-deals.co.nz/ek-archery-cobra-r9-crossbow-90lbs
- S4, S5 Adam Archery force-draw sheets, ILF 17 in and 21 in risers: https://www.3riversarchery.com/pdf/Adam-Archery-Draw-Curve-17-inch.pdf , https://www.3riversarchery.com/pdf/Adam-Archery-Draw-Curve-21-inch.pdf
- S6 J. Prescott, "An analysis of crossbow data", 2003, rev. 2005-11-02, with the appendix of S. S. Faust's test of 2003-04-12: http://jpnet.ca/data/archery/crossbow.pdf
- S7 NORTH_STAR §3 "classic 80 lb pistol" (marine-deals.co.nz and an FF78000 spec sheet). Neither was found again; the marine-deals search returns no listing.
- S8 Man Kung MK-80A4AL/PL retail listings seen in search results (80 lb, 160 fps; one New Zealand retailer gives a 6.8 in stroke; 6.5 in aluminium bolts, mass not given). Not fetched.
- S9 Pyramyd Air, Ballista BAT compound crossbow: https://www.pyramydair.com/product/ballista-bat-compound-crossbow?m=4023
- S10 Pyramyd Air, Ballista BAT Reverse: https://pyramydair.com/product/ballista-bat-reverse-compound-crossbow?m=4104
- S11 PX2: NORTH_STAR §3 and STR-01 (517 N, 19.8 J, 145.6 mm, `simulated`); BAL-01 `docs/ballistics/masses.md` on branch `task/BAL-01` (not audited).
- L1 B. W. Kooi, *On the Mechanics of the Bow and Arrow*, PhD thesis, Groningen, 1983: https://www.bio.vu.nl/thb/users/kooi/thesis.pdf . Cites Hickman, Nagler and Klopsteg, *Archery: the technical side*, 1947, and Marlow.
- L3 N. Jamaludin, "Measurement of damping capacity of pultruded glass fibre-reinforced composite by forced vibration technique", *Jurnal Kejuruteraan* 4 (1992) 3–12: https://www.ukm.my/jkukm/wp-content/uploads/2016/04/3-12.pdf
- L4 D. Hurteau, "How to buy the perfect compound bow for hunting", Field & Stream, 2026-01-23: https://www.fieldandstream.com/gear/how-to-buy-the-perfect-compound-bow-for-hunting
- L5 Hunting Network, "Understanding Compound Bows", bowhunting.com, 2020-06-15: https://bowhunting.com/?p=9511
- L6 bestcrossbowsource.com rail-lube reviews (https://www.bestcrossbowsource.com/?p=8478). Search summary only, not read.
- L7 ASTM F1832-07, force-draw and let-down curves (definition of stored energy and hysteresis). Abstract only: https://store.astm.org/f1832-07.html
