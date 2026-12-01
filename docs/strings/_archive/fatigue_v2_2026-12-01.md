# PX2 limb fatigue: how far past 1.0 % strain is defensible for 10⁵ cycles

STR-05, reworked 2026-12-01 after audit STR-05.1. All material numbers are **assumed (literature)**. The twin's strain demand and moment profile are **simulated**. Nothing here has been measured on PX2 strips.
Reproduce every number: `python docs/strings/fatigue_calc.py --twin` from the repository root.
The first version is kept in `docs/strings/_archive/fatigue_v1_2026-11-30.md`.

## Answer

**No strain above 1.0 % is defensible for 10⁵ cycles, and 1.0 % itself is not.** The limit below applies to the free span of the limb only. The limb's peak strain is at the edge of a metal clamp, and no source quantifies what that edge costs. Until a clamped coupon is tested, every number here is an **upper bound** at the clamp.

| Quantity | Value | Provenance |
|---|---|---|
| **Strain limit for 10⁵ cycles, free span**, factor 10 on life | **0.80 %**, range **0.40 to 1.23 %** | assumed (literature) |
| Same limit at the clamp edge | not quantified; lower than the free-span value by an unknown amount | open unknown, governs |
| Mean life at 1.0 %, four pultruded [M/±45/0] polyester and vinyl-ester blade skins, raw coupons | 8.0·10³ to 7.0·10⁴ cycles | assumed (literature) [S97] |
| Mean life at 1.2 %, same | 1.0·10³ to 1.2·10⁴ cycles | assumed (literature) [S97] |
| Mean life at 1.0 %, aligned-strand UD, epoxy / vinyl ester / polyester | 1.3·10⁷ / 1.1·10⁷ / 1.5·10⁵ cycles | assumed (literature) [A12] |
| Bending fatigue strength at 10⁵ cycles, fraction of static flexural strength | 0.34 [B21] and 0.47 [L99] | assumed (literature) |
| Same, axial tension coupons, fraction of static strain | 0.44 to 0.51 | assumed (literature) [S97] |
| PX2 demand, target build `frozen_2026_11_29` | 0.135 % brace → 1.000 % full draw, R = 0.135, peak at the clamp edge | simulated |

How the 0.80 % is built: one row per material, strain on the mean curve at 10⁶ cycles (which is 10⁵ cycles with a factor 10 on life). Seven rows give 0.69, 0.71, 0.77, 0.79, 0.80, 1.20 and 1.23 %; the median is 0.79 %. The two bending sources, converted with an assumed static flexural failure strain of 2.0 to 2.5 %, give 0.40 to 0.50 % [B21] and 0.78 to 0.98 % [L99]. They leave the median where it is and pull the lower end of the range from 0.69 down to 0.40 %.

What moves the number, in order of weight:

1. **The clamp edge.** Unquantified. See "Where the peak strain is".
2. **The resin and fibre architecture of the strips**, both unknown. Epoxy or vinyl-ester strips with well-aligned fibres sit at 1.20 to 1.23 %. Polyester, or anything with mat or off-axis content, sits at 0.69 to 0.80 %.
3. **The static flexural failure strain of the strips**, unknown. It can be measured in an hour (see the test plan) and it scales the bending-basis limit directly.

Conditions under which more than 0.80 % becomes defensible:

- **(a) The strips are epoxy or vinyl ester, unidirectional, and a clamped coupon survives.** The aligned-strand rows give 1.20 % at 10⁶ cycles. This is the labelled alternative: **1.2 %, free span, only for such strips**. It is not usable at the clamp edge without the test.
- **(b) A clamped-cantilever coupon test on Gabriel's own strips.** That turns the label into `measured`.

The North Star default of 1.0 % has no life margin for polyester or vinyl-ester strips of the blade-skin kind, and none at a bare clamp edge for any strip. That is a finding against the default, not a change to it. It was reported to CORE for CORE-02 and is not edited here.

## Where the peak strain is (audit finding 1)

The 1.000 % is at s = 0, the section where the limb leaves FrontLimbHolder, B(−286.43, 72.74). Moment profile at full draw (simulated, `--twin`):

| s from the clamp edge, mm | 0 | 18 | 36 | 55 | 73 | 91 | 137 | 182 |
|---|---|---|---|---|---|---|---|---|
| M / M_max | 1.00 | 0.97 | 0.93 | 0.87 | 0.80 | 0.71 | 0.47 | 0.19 |

- 45 mm of the 182 mm free length (25 %) is above 0.90 of the peak; 72 mm (40 %) is above 0.80. The limb is close to uniformly stressed over its inner third. The first version's argument that "only one station reaches the peak" was wrong and is withdrawn. No stress-gradient or small-volume credit is available.
- At the clamp the axle force (618 N per cam) is almost purely axial: −615 N axial, −66 N shear per cam, shared by two limbs. Axial strain is 0.0096 %, which adds to the compression face. It is negligible next to 1.0 %.
- HANDOFF fix #16 already lists "fretting at limb clamp edges" as open, with a proposed fix: a 2 to 3 mm edge radius or crowned face, a TPU liner overhanging 1 to 2 mm, an optional sacrificial layer.

What the literature says about a metal edge on load-carrying fibres:

| Source | What it says | Use here |
|---|---|---|
| Baschnagel et al. 2018 [F18], reporting Schulte, Friedrich and co-workers on carbon/epoxy | "reductions up to three orders of magnitude in the fatigue life of laminates that were exposed to fretting on their 0° (load carrying) fibre plies, compared to those tested under plain fatigue"; small effect when the contacting ply was ±45° | Direction and possible size only. Carbon, not glass; axial, not bending. Read second-hand. |
| Same [F18] | "a glass fibre reinforcement significantly reduces the fretting wear resistance of the composite laminates" | Glass is not expected to be better than carbon in this respect. |
| US 4,519,590 (Ford, composite leaf-spring clamp) | A resilient pad between spring and clamp, thick enough to protect the spring from clamp edges. No number. | Industry practice agrees with fix #16. |

No source found gives a knock-down for a metal clamp on unidirectional glass in bending. The three-orders figure cannot be turned into a strain factor. So:

- The limits in this document are gauge-section values. At a bare aluminium edge they are an upper bound.
- The clamp edge is the open unknown that governs the limb's life. It is closed by a design change plus a test, not by reading.
- A crowned clamp face only keeps the limb off the edge if its radius is below the limb's own radius of curvature at the root, which is t/(2ε) = 250 mm at 1.0 %. A 2 to 3 mm edge radius removes the knife edge but does not move the peak-strain section away from the contact. A compliant liner does both jobs partly. This is my inference, labelled assumed.

Requests filed: CAD (fix #16 should be treated as governing limb life, with the 250 mm figure) and CORE (updated numbers).

## Strain-life data, axial coupons

### [S97] EE series: pultruded blade skins, not unidirectional strip
Mandell & Samborsky, SAND97-3002. The EE materials were cut from pultruded wind-turbine blades. The source gives the layup: **[M/±45/0]ₛ**, mat on the outside, and the shares by fabric weight (pdf p.143). They are the only pultruded material in that database, but they are not a match for a unidirectional strip: 26 to 43 % of the reinforcement is mat and ±45°, and the modulus is 27 to 29 GPa against PX2's assumed 35 GPa (30 to 40).

| Material | Resin | V_f % | 0° / ±45° / mat, % | E, GPa | static ε_t, % | static ε_c, % |
|---|---|---|---|---|---|---|
| EEAP | polyester | 49 | 70 / 19 / 11 | 29.2 | 1.83 | 2.50 |
| EEAV | vinyl ester | 48 | 71 / 18 / 11 | 27.3 | 2.15 | 2.37 |
| EEB | vinyl ester | 43 | 57 / 26 / 17 | 27.6 | 1.87 | 1.51 |
| EEC | vinyl ester | 49 | 65 / 20 / 15 | 28.4 | 1.87 | 1.48 |

Values are means of the three static coupons per material in the appendix (pdf pp.157–158). ε_c is compressive strength divided by modulus (my arithmetic; the source records no compressive strain). The p.116 summary table swaps the V_f of EEAP and EEAV (48 and 49); the appendix values are used.

Raw coupon rows, R = 0.1, read from the page images. Each line is one stress level: mean measured initial strain, geometric-mean life, number of coupons, shortest to longest life.

| Material | Level 1 | Level 2 | Level 3 | Level 4 |
|---|---|---|---|---|
| EEAP | 1.20 %: 1.0·10³ (3; 573 to 1 958) | 0.99 %: 1.39·10⁴ (3; 9 912 to 17 575) | 0.73 %: 1.99·10⁶ (2; 1.60 to 2.48·10⁶) | |
| EEAV | 1.30 %: 2.56·10³ (3; 1 836 to 3 260) | 1.01 %: 3.47·10⁴ (3; 27 047 to 43 424) | 0.77 %: 1.82·10⁶ (2; 1.37 to 2.41·10⁶) | |
| EEB | 1.42 %: 425 (2; 358 to 504) | 1.21 %: 1.05·10⁴ (3; 8 392 to 12 141) | 0.81 %: 4.11·10⁵ (2; 365 195 to 462 172) | |
| EEC | 1.42 %: 149 (3; 86 to 257) | 1.06 %: 3.39·10³ (3; 2 474 to 5 070) | 0.77 %: 1.86·10⁵ (3; 141 150 to 285 157) | 0.68 %: 1.29·10⁶ (1) |

Scatter: within one stress level the longest life is 1.3 to 3.4 times the shortest (two or three coupons per level). The factor 10 on life covers that with room. The samples are too small for 95/95 statistics.

Strain at 10⁵ and 10⁶ cycles is interpolated on straight lines in (log N, strain) between the level means. The published fit constants (p.116, S/S₀ = 1 − b log N) are shown next to it. Seven of the eight fit estimates overstate the life of the coupons at 1.0 %, by a factor of 1.2 to 13 (the eighth, EEB with the 10⁶ anchor, is 0.66 of the raw value). That is why the first version's lives were too long (audit finding 4).

| Material | ε(10⁵) raw | ε(10⁵) fit, two anchors | ε(10⁶) raw | N at 1.0 % raw | N at 1.0 % fit, two anchors | N at 1.2 % raw |
|---|---|---|---|---|---|---|
| EEAP | 0.89 | 1.03 / 0.94 | 0.77 | 1.2·10⁴ | 1.4·10⁵ / 4.9·10⁴ | 9.6·10² (extrapolated) |
| EEAV | 0.94 | 0.94 / 1.05 | 0.80 | 3.9·10⁴ | 4.6·10⁴ / 1.7·10⁵ | 6.2·10³ |
| EEB | 0.96 | 0.94 / 1.10 | 0.71 (extrapolated 0.4 decade) | 7.0·10⁴ | 4.6·10⁴ / 2.9·10⁵ | 1.2·10⁴ |
| EEC | 0.81 | 0.88 / 1.00 | 0.69 | 8.0·10³ | 1.9·10⁴ / 1.0·10⁵ | 1.0·10³ |

### [A12] Aligned-strand laminates: unidirectional, but stiffer and denser than PX2's strips
Samborsky, Mandell & Miller, AIAA SDM 2012, Table 7(a). Infused laminates of aligned PPG strands, the same strands in three resins. Power fit S = A·N^B. The source states "Fiber contents are about 64-68% by volume for the AS laminates". The modulus implied by the fit is 47 to 50 GPa (stress at 10⁶ divided by strain at 10⁶, my arithmetic), well above PX2's 30 to 40 GPa range. These rows show what the resin does when everything else is equal. They are not a match for the strips either.

| Laminate | Resin | UTS, MPa | A, MPa | B | ε(10⁶), % | ε(10⁵), % | implied E, GPa | N at 1.0 % | N at 1.2 % |
|---|---|---|---|---|---|---|---|---|---|
| AS EP5 | epoxy | 1369 | 1573 | −0.072 | 1.20 | 1.42 | 48.5 | 1.3·10⁷ | 1.0·10⁶ |
| AS VE4 | vinyl ester | 1340 | 1952 | −0.088 | 1.23 | 1.51 | 47.1 | 1.1·10⁷ | 1.3·10⁶ |
| AS UP5 | polyester | 1382 | 2153 | −0.123 | 0.79 | 1.05 | 49.8 | 1.5·10⁵ | 3.3·10⁴ |

Neither dataset sits in PX2's modulus range. The strips (UD, about 35 GPa, so V_f around 45 to 50 % by rule of mixtures, my estimate) lie between them in fibre content and probably in behaviour. That is why the limit is a median with a wide range and not a row.

### Trends from [S97] pp.29–31
- Fibre-dominated "best" behaviour is b ≈ 0.10; matrix-dominated "worst" is b ≈ 0.14.
- Stranded-fabric laminates drift from best to worst as V_f rises past about 42 to 44 %; the million-cycle strain falls from 1.0–1.2 % to 0.6–0.7 %.
- Prepreg with uniformly dispersed fibres keeps b ≈ 0.10 at 50 to 60 % V_f.
- The first version argued from this that pultrusion "has neither fabrics nor stitching" and belongs in the upper half of the band. The EE pultrusions contain mat and ±45° fabric, so the argument does not follow from this dataset and is withdrawn. Whether a pure UD roving strip behaves like the aligned-strand rows is not shown by any source obtained.

## Strain-life data in bending (audit finding 2)

| Source | Material and test | Result | Limits of use |
|---|---|---|---|
| [L99] Liao, Schultheisz, Hunston 1999 | Pultruded E-glass/vinyl ester plate (EXTREN 625), UD roving plus chopped-strand mat, V_f 34 %. Bars 127 × 13 × 6.4 mm, four-point bending, 10 Hz, load control, maximum load 85 / 65 / 45 / 30 % of mean static flexural strength. | Dry: median life 10^2.8 at 85 %, 10^2.9 at 65 %, 10^5.2 at 45 % (five coupons, 10^4.4 to 10^6.4). At 30 % "all dry specimens survived beyond 10⁷ cycles". Interpolated: **0.47 of static at 10⁵, 0.39 at 10⁶**. Failure starts with transverse cracks at the cut edge of the tension face and ends in delamination between roving and mat. Load-displacement stays linear to failure, so the stress fraction is also the strain fraction. | Lives read by me from Fig. 12 at 400 dpi, about ±0.15 decade. Contains mat. No modulus in the text, so no absolute strain. Wet coupons at 30 % failed between 10⁶ and 10⁷ cycles. |
| [B21] Barcikowski et al. 2021 | Pultruded glass/epoxy rebar Ø10 with over-wrap, fibre content 65–70 %, four-point bending, R = 0.1, 1–1.5 Hz, failure = 40 % stiffness drop. | σ_max = 4692·N^−0.231 MPa above 10⁴ cycles, static 973 MPa. **0.34 of static at 10⁵ (328 MPa), 0.20 at 10⁶ (193 MPa)** (the two stresses are my arithmetic). Fibre fracture is most evident on the compression side: the damage "may be ascribed to fiber microbuckling" and "this fiber buckling subsequently causes delamination". | Round bar with a wrap, not a flat strip. The paper's flexural modulus (76.2 GPa) is not credible for glass/epoxy, so nothing is converted to strain from it. |
| Newaz 1985, ASTM STP 864 (abstract only) | UD E-glass/epoxy, 48 % V_f, deflection-controlled bending, 3 Hz. | Qualitative: at high deflection, matrix cracks and fibre breaks on the tension side and out-of-plane fibre buckling with local delamination on the compression side; at low deflection, matrix cracking and debonding on the tension face. | No numbers in the abstract. |

Reading:

- In bending the compression face is an initiation site as often as the tension face. The first version treated axial tension data as conservative for bending. That is **not supported and is withdrawn**.
- As a fraction of static strength, bending is no better than axial tension (0.34 to 0.47 against 0.44 to 0.51 at 10⁵; 0.20 to 0.39 against 0.37 to 0.42 at 10⁶). One of the two bending datasets is clearly worse.
- An absolute strain from the bending data needs the static flexural failure strain ε_f of the actual strip, which is unknown:

| ε_f of the strip (assumed) | Mean at 10⁵, [B21] .. [L99] | Limit with factor 10 (10⁶), [B21] .. [L99] |
|---|---|---|
| 2.0 % | 0.67 .. 0.94 % | 0.40 .. 0.78 % |
| 2.5 % | 0.84 .. 1.17 % | 0.50 .. 0.98 % |
| 3.0 % | 1.01 .. 1.40 % | 0.59 .. 1.17 % |

[L99] is the closer match (flat pultruded bar, failure by actual breakage) and agrees with the tension-coupon limit. [B21] sets the lower end of the range.

### Compression face on the same footing as tension
Axial compression coupons, R = 10 [S97] raw rows. Strain is stress over mean modulus (my arithmetic).

| Material | Level 1 | Level 2 | Level 3 | static ε_c |
|---|---|---|---|---|
| EEAP | 1.54 %: 1.25·10⁴ (3) | 1.36 %: 9.7·10⁴ (3) | 1.24 %: 1.0·10⁶ (2) | 2.50 % |
| EEAV | 1.64 %: 5.1·10³ (3) | 1.45 %: 6.4·10⁴ (3) | 1.26 %: run-out at 5·10⁶ (1) | 2.37 % |

- For these two materials compression lasts 10⁵ cycles at about 1.36 to 1.43 % and 10⁶ at about 1.24 %, that is 0.54 to 0.61 and about 0.50 of the static compressive strain. The lower fractions, 0.55 and 0.50, are used below. Tension governs (0.89 to 0.94 % and 0.77 to 0.80 %).
- EEB and EEC have a static compressive strain of only 1.5 % and no R = 10 data. With the same fractions they give 0.81 to 0.83 % at 10⁵ and 0.74 to 0.76 % at 10⁶: **the same level as their tension face**. So the limit of 0.80 % holds on both faces only if the strip's static compressive strain is at least about 1.6 %.
- A strip that buckles its compression face early in a static bend test (ε_f below 2 %) should be rejected or derated by the table above.

### Reversal and time under load
- Fully reversed, R = −1, EEAV raw rows: 1.01 % → 2.6·10³, 0.76 % → 1.5·10⁵ (three coupons each). About 0.78 % at 10⁵. It applies only to the reversed part of each cycle (dry fire, ringing after the shot). The amplitude is a ballistics output; requested from BAL, not quantified here.
- Time under load [S02] §7.4: 0°-dominated E-glass loses about 4 % of tensile strength per decade of time (up to 9 % with ±45° plies; Table 18: 4.6 to 7.4 %/decade). Held cocked 1 h: about −14 %. Held 1 day: about −20 %. This does not govern on its own at 1.0 %, but it eats into the fatigue margin. The interaction with cycling is not quantified.

## How PX2's loading maps onto the data

| Point | Value | Effect on the limit |
|---|---|---|
| Stress ratio | R = 0.135 / 1.000 = 0.135 (simulated) | Matches the R = 0.1 data. |
| Location of the peak | Clamp edge, s = 0; 25 % of the free length above 0.90 of the peak (simulated) | Literature limits are gauge-section values. Upper bound at the clamp. |
| Bending against axial data | The twin's strain is the bending surface strain M·c/(E·I) | No credit and no proven conservatism. Bending data added; they widen the range downward. |
| Axial load | −615 N per cam at the clamp, 0.0096 % | Negligible. Independent of E. |
| Edges | Strips ripped from 25 to 20 mm: one sawn edge. [L99] saw cracks start at the cut edge of the tension face. | The MSU and NIST coupons are also saw-cut, so the data include a cut edge. Sand the ripped edge and break its corners. |
| E range 30 to 40 GPa | The strain demand is geometry only. The allowables are strains. | The limit does not move with E. Only forces do. |

## Why a factor 10 on life
[S02] p.21 found Miner's rule unconservative for these materials under spectrum loading and recommends taking failure at a Miner sum of 0.1. PX2's loading is constant amplitude, so this is a judgement borrowed from that recommendation, not a derivation. It is Claude's choice, labelled assumed. It also covers the within-batch scatter in life (factor 1.3 to 3.4 between coupons at one level). With a factor of 1 the free-span value is the mean curve: 0.81 to 0.96 % for the blade-skin pultrusions, 1.05 to 1.51 % for the aligned-strand laminates.

## How to turn this into a measurement

1. **Identify the resin.** Supplier datasheet, or a burn-off (fibre content) and a solvent rub. This alone decides between the 0.7–0.8 % and the 1.2 % groups.
2. **Static bend to failure, three offcuts.** Three-point bend over a 100 mm span, record the deflection at the first crack or kink and which face failed. ε_f = 6·t·δ/L². Below 2 % on the compression face: reject or derate.
3. **Fatigue jig: a clamped cantilever, not a three-point bend.** Clamp the strip in a replica of the FrontLimbHolder edge (same alloy, same edge, same screw torque) and drive the tip at constant deflection. Small-deflection estimate ε = 3·t·δ/(2·L²): with t = 5 mm and L = 120 mm, δ = 15.4 / 19.2 / 23.0 mm for 0.8 / 1.0 / 1.2 %. At these deflections the linear formula is a few per cent off; set the deflection with a strain gauge or by measuring the root curvature (radius 250 mm at 1.0 %).
4. **Two clamp variants side by side:** the edge as drawn, and the fix #16 edge (radius plus TPU liner). The difference is the clamp knock-down that no source provides.
5. **Plan:** three strips per variant at 1.0 %, then 0.8 % or 1.2 % depending on the result. A crank at 2 Hz gives 10⁵ cycles in 14 h.
6. **Record:** cycles to visible whitening or cracking at the clamp line, and the stiffness drop. A limb is finished when its draw weight has fallen, long before it separates.

Entering the result relabels the limit `measured`.

## Sources
- [S97] J.F. Mandell, D.D. Samborsky, *DOE/MSU Composite Material Fatigue Database: Test Methods, Materials, and Analysis*, SAND97-3002, Sandia National Laboratories, Dec 1997. Pdf pp.29–31 (fibre-content trends), p.116 (EE fit table), p.143 (layups), pp.157–158 (raw coupon rows, appendix pp.29–30).
- [A12] D.D. Samborsky, J.F. Mandell, D. Miller, *The SNL/MSU/DOE Fatigue of Composite Materials Database: Recent Trends*, AIAA SDM conference 2012, Table 7(a). https://www.montana.edu/composites/documents/AIAA%202012%20fatigue%20of%20composite%20materials.pdf
- [S02] J.F. Mandell, D.D. Samborsky, D.S. Cairns, *Fatigue of Composite Materials and Substructures for Wind Turbine Blades*, SAND2002-0771, 2002. p.21 (Miner 0.1), §7 and Table 18 (time under load).
- [L99] K. Liao, C.R. Schultheisz, D.L. Hunston, *Long-term environmental fatigue of pultruded glass-fiber-reinforced composites under flexural loading*, Int. J. Fatigue 21 (1999) 485–495. https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=853705 (§2, §3.3, §3.4, Fig. 12).
- [B21] M. Barcikowski et al., *Static and Flexural Fatigue Behavior of GFRP Pultruded Rebars*, Materials 14(2):297, 2021. https://pmc.ncbi.nlm.nih.gov/articles/PMC7827852/ (Tables 3, 4, 7; §3.3).
- [F18] F. Baschnagel et al., Polymers 10(2):169, 2018. https://www.mdpi.com/2073-4360/10/2/169 (introduction, citing Schulte, Friedrich et al. on fretting fatigue of carbon/epoxy laminates). The primary papers were not read.
- G.M. Newaz, *Analysis of Flexural Fatigue Damage in Unidirectional Composites*, ASTM STP 864, 1985, pp.51–64. Abstract only. https://store.astm.org/stp34014s.html
- US patent 4,519,590 (Ford Motor Co., 1985), composite leaf-spring clamp. Reported by a search pass; not read in full by me.
- HANDOFF 2026-11-29 §3.1 and fix list item 16 (limb clamp, fretting).

Not obtained (paywall or access refused; nothing used from them):
- Alajarmeh et al. 2023, *Fatigue behavior of unidirectional fiber-reinforced pultruded composites with high volume fiber fraction*, Fatigue Fract. Eng. Mater. Struct. 46(6) 2034–2048. UD pultruded glass, V_f 65 %, tension, with a gripping study. The most relevant source still unread.
- Abd Allah, Abdin, Selmy, Khashaba, constant-deflection bending fatigue of pultruded glass/polyester rods: Composites Part A 28 (1997) 87–91 and Compos. Sci. Technol. 56 (1996) 23–29.
- Salvia, Fiore, Fournier, Vincent, *Flexural fatigue behaviour of UDGFRP: experimental approach*, Int. J. Fatigue 19(3) (1997) 253–262. Gives ε_max = A − B·log N for UD glass/epoxy in bending; the constants could not be reached.
- Newaz 1985 full text; Shih & Ebert, Compos. Sci. Technol. 28 (1987).
