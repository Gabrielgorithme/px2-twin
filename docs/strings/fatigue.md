# PX2 limb fatigue: how far past 1.0 % strain is defensible for 10⁵ cycles

STR-05, reworked 2026-12-01 after audits STR-05.1, STR-05.2 and STR-05.3. All material numbers are **assumed (literature)**. The twin's strain demand and moment profile are **simulated**. The root-clamp geometry is **nominal CAD geometry** read from the export pack. Nothing here has been measured on PX2 strips.

Reproduce every number:
- `python docs/strings/fatigue_calc.py --twin` (literature tables, limit, twin demand)
- `python docs/strings/fatigue_clamp_zone.py` (what the CAD has at the limb root)

Earlier versions: `docs/strings/_archive/fatigue_v1_2026-11-30.md`, `fatigue_v2_2026-12-01.md`, `fatigue_v3_2026-12-01.md` (with the figure and script of that version).

## Answer

**No strain above 1.0 % is defensible for 10⁵ cycles, and 1.0 % itself is not.** The limit below is a gauge-section value. At the limb root the compression face bears on the 6061 retainer (a shallow crown of about R 100 mm with R 1 mm end blends) next to the peak-strain section, and no source quantifies what that costs. Until a coupon is tested in the real root stack, every number here is an **upper bound** at the root.

| Quantity | Value | Provenance |
|---|---|---|
| **Strain limit for 10⁵ cycles, free span**, factor 10 on life | **0.77 %**, range **0.40 to 1.23 %** | assumed (literature) |
| Same, the five pultruded materials only | 0.71 % (0.49 to 0.80 %) | assumed (literature) [S97] |
| Same limit at the root support | not quantified; lower than the free-span value by an unknown amount | open unknown, governs |
| Mean life at 1.0 %, five pultruded [M/±45/0] blade skins (epoxy, polyester, three vinyl ester), raw coupons | 1.4·10³ to 7.0·10⁴ cycles | assumed (literature) [S97] |
| Mean life at 1.2 %, same | 1.6·10² (extrapolated) to 1.2·10⁴ cycles | assumed (literature) [S97] |
| Mean life at 1.0 %, unidirectional hand-layup polyester, V_f 50 %, E 35.8 GPa (material L) | 1.5·10⁴ cycles | assumed (literature) [S97] |
| Mean life at 1.0 %, aligned-strand UD, epoxy / vinyl ester / polyester | 1.3·10⁷ / 1.1·10⁷ / 1.5·10⁵ cycles | assumed (literature) [A12] |
| Bending fatigue strength at 10⁵ cycles, fraction of static flexural strength | 0.34 [B21] and 0.47 [L99] | assumed (literature) |
| Same, axial tension coupons, fraction of static strain | 0.31 to 0.51 | assumed (literature) [S97] |
| PX2 demand, target build `frozen_2026_11_29` | 0.135 % brace → 1.000 % full draw, R = 0.135, peak at the root | simulated |

How the 0.77 % is built: one row per material, strain on the mean curve at 10⁶ cycles (which is 10⁵ cycles with a factor 10 on life). Nine rows: 0.49, 0.63, 0.69, 0.71, 0.77, 0.79, 0.80, 1.20 and 1.23 %. The median is 0.77 %. It is not rounded.

| Choice of rows | Rows | Median ε(10⁶), % |
|---|---|---|
| Five pultruded + three aligned-strand + L (headline) | 9 | 0.77 |
| Without L | 8 | 0.78 |
| With the two V_f 30 % unidirectional laminates A and B added | 11 | 0.79 |
| Pultruded only | 5 | 0.71 |
| The selection of the previous version (no EE, no L) | 7 | 0.79 |

The two bending sources, converted with an assumed static flexural failure strain of 2.0 to 2.5 %, give 0.40 to 0.50 % [B21] and 0.78 to 0.98 % [L99]. They set the lower end of the range. The lower end of the axial rows alone is 0.49 %.

What moves the number, in order of weight:

1. **The root support.** Unquantified. See the next section.
2. **The fibre architecture of the strips**, unknown. Laminates of straight aligned strands with no mat sit at 1.20 to 1.23 % with epoxy or vinyl ester and at 0.79 % with polyester. Everything with mat, ±45° plies or woven fabric sits at 0.49 to 0.80 %, whatever the resin.
3. **The resin**, unknown. It does not decide alone: the lowest row in the whole table (0.49 %) is an epoxy pultrusion, and the highest (1.20 %) is also an epoxy.
4. **The static flexural failure strain of the strips**, unknown. It can be measured in an hour (see the test plan) and it scales the bending-basis limit directly.

Conditions under which more than 0.77 % becomes defensible:

- **(a) The strips are shown to be unidirectional rovings with no mat or off-axis layers, in epoxy or vinyl ester, and a coupon survives in the real root stack.** The aligned-strand rows give 1.20 % at 10⁶ cycles. This is the labelled alternative: **1.2 %, free span, only for such strips**. A resin identification alone does not open it. No source obtained shows that a pultruded roving strip behaves like the aligned-strand laminates.
- **(b) A coupon test on Gabriel's own strips in the real root stack.** That turns the label into `measured`.

The North Star default of 1.0 % has no life margin against the pultruded-coupon data: all five pultruded materials fail before 10⁵ cycles at 1.0 % on the mean curve. That is a finding against the default, not a change to it. It was reported to CORE for CORE-02 and is not edited here.

## Where the peak strain is, and what the CAD has there

### In the twin
The 1.000 % is at s = 0, the twin's clamp point B(−286.43, 72.74), where the twin holds the limb rigidly at 15°. Moment profile at full draw (simulated, `--twin`):

| s from the clamp point, mm | 0 | 18 | 36 | 55 | 73 | 91 | 137 | 182 |
|---|---|---|---|---|---|---|---|---|
| M / M_max | 1.00 | 0.97 | 0.93 | 0.87 | 0.80 | 0.71 | 0.47 | 0.19 |

- 45 mm of the 182 mm free length (25 %) is above 0.90 of the peak; 72 mm (40 %) is above 0.80. No stress-gradient or small-volume credit is available.
- Peak moment 26 780 N·mm per limb (simulated, E 35 GPa; scales with E).
- Axle force 618 N per cam, almost purely axial at the root: −615 N axial, −66 N shear per cam, shared by two limbs. Axial strain 0.0096 %, negligible.

### In the CAD (audit 2, finding 2)
The previous version called the root "a bare aluminium edge" without reading the CAD. That was wrong. Read from the export pack `data/cad_exports/2026-11-30_v1` (Load pose, lower left limb, slice at mid-width; `fatigue_clamp_zone.py`):

![limb root, CAD slice](fatigue_clamp_zone.png)

Frame: taken from the limb's flat faces in the slice (audit 3, finding 2). s along the straight limb from the twin's clamp point toward the tip, n normal to the limb, n = 0 on the mid-plane. The CAD limb is straight from s = −58.0 to 0 and drawn curving toward −n from s = 0. So the −n face is the concave, **compression** face and the +n face is the **tension** face.

| Part | CAD material | Where it meets the limb (nominal) |
|---|---|---|
| RearLimbHolder | 6061-T6 | A pocket around the root end. Its flat lies on the **tension** face from s −56.3 to about −43, then a relief curves away from the limb (1 mm clear at s = −33; part ends at s = −28). |
| LimbCushion | TPU 95A | On the **tension** face, contact s 6.2 to 17.6, 15 mm wide on the 25 mm CAD limb. Nominal overlap with the limb 0.50 mm. Held by an M3x6 steel screw in a hole that is open toward the limb. |
| M3x6 screw | alloy steel | Inside the cushion, s 9.2 to 14.7, z over 5.5 mm of the width. Its nearest point is **0.50 mm from the limb's tension face**, with no cushion material in between. |
| FrontLimbHolder | 6061-T6 | Backs the cushion (n 8.5 to 12.5). Does not touch the limb. |
| Top/BottomCylLimbRetainer | 6061-T6 | On the **compression** face, nominal contact s 10.1 to 20.6, 22.5 mm wide. The face toward the limb is **not flat: a cylindrical crown of about R 100 mm** (circle fits through the slice points here 102 to 103 mm; the auditor's fits on other vertex sets 85 to 105 mm), s 10.7 to 20.0, apex at s 15.3, convex by 0.10 mm over ±4.6 mm, with end blends of about R 1.0 mm (front blend s 20.0 to 20.8). Nominal overlap of the apex with the straight limb 0.34 to 0.35 mm. The retainer is fixed (M5x50 through it, two M3x16 through its flange). |

- Opening between the retainer's crown apex and the cushion face: 4.15 mm (4.15 to 4.16), for a limb 5.000 mm thick. The nominal squeeze of 0.85 mm (0.84 to 0.85) has to go into the TPU.
- The straight part of the CAD limb is 5.000 mm thick with its axis at 15.000° in B, and its mid-plane passes through the twin's clamp point to 0.002 mm. CAD and twin agree here. (The previous version reported 14.90° and 5.10 mm; both came from a badly fitted frame and are withdrawn.)
- Tessellation caveat: these are readings of the export's display mesh. The retainer face has three facets across it, so the crown radius is good to perhaps ±20 mm; that the face is convex by 0.10 mm is not in doubt. The blend radii rest on 14 to 15 slice points each. CAD-09 reads the true dimensions.
- The CAD assigns the limb "GFRP UD glass-epoxy (bow limb)". That is a material assignment, not an identification of the strips.
- The CAD limb is 25 mm wide; the target build uses 20 mm.

What this means for the limb (my reading; the statics are a hand estimate, **assumed**):

- Under draw the limb bends toward −n. The support on the concave side nearest the tip is the retainer's crowned face. The root couple is closed by the RearLimbHolder flat at the root end. **The physical peak-moment section is at the retainer, s ≈ 10 to 21 mm ahead of the twin's clamp point, and the part touching the limb there is 6061 on the compression face.** The TPU is on the tension face.
- **Where on the retainer face the limb bears is not determined here; STR-10 computes it against root rotation.** What the geometry says: the crown's tangent reaches only 2.6° where the R 1 blend starts. The hand estimate of the root rotation (below) is 0.6 to 0.7° at brace and 4.2 to 5.5° at full draw. On that estimate the contact starts on the crown and may run onto the front blend (s 20.0 to 20.8) before full draw. That is possible, not established.
- Root reactions: peak moment over the distance between the two supports. With an arm of 60 to 78 mm, 343 to 446 N per limb on each support at E 35 GPa (scales with E). Over 20 to 22.5 mm of width that is 15 to 22 N per mm of width, wherever the contact sits. Whether it is carried on the R 100 crown or on the R 1 blend is the undetermined point above.
- Fix #16 reads "Fretting at limb clamp edges: 2-3 mm edge radius or crowned face; TPU overhanging 1-2 mm; optional sacrificial layer". Its TPU clause concerns the cushion, which is on the tension face. Its first clause is already partly in the CAD: the retainer has a crowned face, and R 1 end blends where the fix asks for 2 to 3 mm. Whether the R 1 blend and the R 100 crown are enough is the open question.
- After release the load reverses for part of each ringing cycle and the tension face is pushed into the cushion. The steel screw is 0.50 mm from the limb's tension face, in an open hole, at the peak-strain section. With the nominal 0.50 mm overlap of the cushion and TPU creep (fix #17) the margin between that screw and the tension face is not established.
- The twin's rigid clamp at s = 0 is not what the CAD has. Two effects, of opposite sign: the free span starts where the limb leaves the retainer, up to about 21 mm later (161 mm against 182 if that is at the front blend), and the limb between the two supports bends as well, which rotates the root by M·a/(3·E·I) = 4.2 to 5.5° at full draw and is equivalent to an extra cantilever length of a/3 = 20 to 26 mm. On this estimate the stiffness is about right and the strain peak sits 10 to 21 mm further out than modelled. This needs a two-support root in `draw_force`; filed as a request, not done here.

What the literature says about a metal contact on load-carrying fibres:

| Source | What it says | Use here |
|---|---|---|
| Baschnagel et al. 2018 [F18], reporting Schulte, Friedrich and co-workers on carbon/epoxy | "reductions up to three orders of magnitude in the fatigue life of laminates that were exposed to fretting on their 0° (load carrying) fibre plies, compared to those tested under plain fatigue"; small effect when the contacting ply was ±45° | Direction and possible size only. Carbon, not glass; axial tension, not the compression face of a bent strip. Read second-hand. |
| Same [F18] | "a glass fibre reinforcement significantly reduces the fretting wear resistance of the composite laminates" | Glass is not expected to be better than carbon in this respect. |
| [B21], [N85] (bending fatigue, below) | Damage in bending starts on the compression face: fibre microbuckling, then delamination | A line load on the compression face at the peak-moment section sits on the initiation site. |
| US 4,519,590 (Ford, composite leaf-spring clamp) | A resilient pad between spring and clamp, thick enough to protect the spring from clamp edges. No number. | Industry practice puts the pad on the loaded contact. |

No source found gives a knock-down for a metal support on unidirectional glass in bending. So:

- The limits in this document are gauge-section values. At the root they are an upper bound.
- The root support is the open unknown that governs the limb's life. It is closed by a design change plus a test, not by reading.
- A crowned support face keeps the limb off its end blend only if two things hold: its radius is below the limb's own radius of curvature at the root, t/(2ε) = 250 mm at 1.0 %, and the crown is long enough to span the root rotation from brace to full draw. The retainer as drawn (about R 100) meets the first. Whether it meets the second is not determined here; STR-10 computes the contact position against root rotation. Audit STR-05.3 puts the need at roughly R ≤ 60 mm on the 10.9 mm long face for a rotation of 5° (the auditor's estimate, assumed). A larger end blend alone softens the edge but leaves the peak-strain section on the contact. A compliant liner on the retainer face does both jobs partly. This is my inference, labelled assumed.

Requests filed: CAD (the contact that governs is the retainer's crowned face on the compression face; the screw clearance; a corrected request after audit 3 that withdraws the 14.90° and 5.10 mm items), CORE (updated numbers), STR (root support model in `draw_force`).

## Strain-life data, axial coupons

### [S97] EE series: pultruded blade skins, not unidirectional strip
Mandell & Samborsky, SAND97-3002. The EE materials were cut from pultruded wind-turbine blades; "EE was from an early run", EEA, EEB and EEC from the blade positions shown in its Fig. 44. The source gives the layup: **[M/±45/0]ₛ**, mat on the outside, and the shares by fabric weight (pdf p.143). These five are the only pultruded materials in that database. None is a match for a unidirectional strip: 29 to 43 % of the reinforcement is mat and ±45°.

| Material | Resin | V_f % | 0° / ±45° / mat, % | E, GPa | static ε_t, % | static ε_c, % | Coupon |
|---|---|---|---|---|---|---|---|
| EE | **epoxy** | 54 | 65 / 18 / 17 | 31.4 (28.8 to 34.5) | 1.92 | 1.71 | 13 mm, tabbed |
| EEAP | polyester | 49 | 70 / 19 / 11 | 29.2 | 1.83 | 2.50 | 25 mm, untabbed |
| EEAV | vinyl ester | 48 | 71 / 18 / 11 | 27.3 | 2.15 | 2.37 | 25 mm, untabbed |
| EEB | vinyl ester | 43 | 57 / 26 / 17 | 27.6 | 1.87 | 1.51 | 25 mm, untabbed |
| EEC | vinyl ester | 49 | 65 / 20 / 15 | 28.4 | 1.87 | 1.48 | 25 mm, untabbed |

Values are means of the static coupons per material in the appendix (pdf pp.157–158). ε_c is compressive strength divided by modulus (my arithmetic; the source records no compressive strain). EE sits inside PX2's assumed modulus range (35 GPa, 30 to 40); the other four are just below it. The p.116 summary table swaps the V_f of EEAP and EEAV and has no EE row; the appendix values are used.

Caveat on EE, from the source: its coupons are narrow and tabbed, and the report says early tests on tabbed coupons had gripping problems (it says so for the unidirectional materials; failure locations of the EE coupons are not given). The row may be pessimistic for that reason. It is shown and counted all the same.

Raw coupon rows, R = 0.1, read from the page images. Each entry is one stress level: strain, geometric-mean life (number of coupons; shortest to longest life). For EE the strain is stress over mean modulus, because the initial strain was recorded on one coupon per level only (1.14 / 1.07 / 0.93 / 0.653 / 0.43 % at 345 / 310 / 276 / 207 / 138 MPa). For the other four it is the mean measured initial strain.

| Material | Levels |
|---|---|
| EE | 1.10 %: 479 (2; 402 to 570) · 0.99 %: 1.6·10³ (3; 1 085 to 2 033) · 0.88 %: 3.05·10³ (3; 2 377 to 4 076) · 0.77 %: 9.4·10³ (2; 8 786 to 10 021) · 0.66 %: 1.84·10⁴ (3; 4 583 to 58 110) · 0.55 %: 3.17·10⁵ (3; 224 138 to 496 094) · 0.44 %: 3.2·10⁶ (3; 1.86 to 4.62·10⁶) |
| EEAP | 1.20 %: 1.0·10³ (3; 573 to 1 958) · 0.99 %: 1.39·10⁴ (3; 9 912 to 17 575) · 0.73 %: 1.99·10⁶ (2; 1.60 to 2.48·10⁶) |
| EEAV | 1.30 %: 2.56·10³ (3; 1 836 to 3 260) · 1.01 %: 3.47·10⁴ (3; 27 047 to 43 424) · 0.77 %: 1.82·10⁶ (2; 1.37 to 2.41·10⁶) |
| EEB | 1.42 %: 425 (2; 358 to 504) · 1.21 %: 1.05·10⁴ (3; 8 392 to 12 141) · 0.81 %: 4.11·10⁵ (2; 365 195 to 462 172) |
| EEC | 1.42 %: 149 (3; 86 to 257) · 1.06 %: 3.39·10³ (3; 2 474 to 5 070) · 0.77 %: 1.86·10⁵ (3; 141 150 to 285 157) · 0.68 %: 1.29·10⁶ (1) |

Scatter: within one stress level the longest life is 1.1 to 3.4 times the shortest, except one EE level (0.66 %) where it is 12.7. The unidirectional laminates below scatter by a factor 3.3 to 4.7 on life at one standard deviation (3.4 for L). **The factor 10 on life therefore does not cover the scatter with room**: it is about one and a half to two standard deviations of the unidirectional data and less than the spread of the worst EE level. The samples are too small for 95/95 statistics.

Strain at 10⁵ and 10⁶ cycles is interpolated on straight lines in (log N, strain) between the level means. The published fit constants (p.116, S/S₀ = 1 − b log N; no EE row) are shown next to it. Seven of the eight fit estimates overstate the life of the coupons at 1.0 %, by a factor of 1.2 to 13.

| Material | ε(10⁵) raw | ε(10⁵) fit, two anchors | ε(10⁶) raw | N at 1.0 % raw | N at 1.0 % fit, two anchors | N at 1.2 % raw |
|---|---|---|---|---|---|---|
| EE | 0.59 | not published | 0.49 | 1.4·10³ | not published | 1.6·10² (extrapolated) |
| EEAP | 0.89 | 1.03 / 0.94 | 0.77 | 1.2·10⁴ | 1.4·10⁵ / 4.9·10⁴ | 9.6·10² (extrapolated) |
| EEAV | 0.94 | 0.94 / 1.05 | 0.80 | 3.9·10⁴ | 4.6·10⁴ / 1.7·10⁵ | 6.2·10³ |
| EEB | 0.96 | 0.94 / 1.10 | 0.71 (extrapolated 0.4 decade) | 7.0·10⁴ | 4.6·10⁴ / 2.9·10⁵ | 1.2·10⁴ |
| EEC | 0.81 | 0.88 / 1.00 | 0.69 | 8.0·10³ | 1.9·10⁴ / 1.0·10⁵ | 1.0·10³ |

### [S97] Unidirectional hand-layup laminates L, A, B: unidirectional, not pultruded
Same report, pdf pp.151–153 (appendix pp.17–20). Industry laminates, hand layup, [0]ₙ of unidirectional fabric. 25 mm tabbed coupons. The source says early tabbed tests on unidirectional material "gave testing problems" and that retests with tapered coupons "yielded similar results". Evaluated by a least-squares line of log N on measured initial strain over all coupons with a recorded strain; run-outs counted as failures.

| Material | Resin | V_f % | Fabric | E, GPa | static ε_t, % | static ε_c, % | coupons | ε(10⁵) | ε(10⁶) | N at 1.0 % | N at 1.2 % | scatter, 1 sd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L | polyester | 50 | [0]₃, A260 woven warp UD | 35.8 (29.0 to 43.3) | 2.20 | **1.02** (0.91 to 1.24) | 12 | 0.83 | 0.63 (extrapolated 0.35 decade) | 1.5·10⁴ | 1.5·10³ | ×3.4 |
| A | polyester | 30 | [0]₅, 407 g/m² UD | 22.9 | 2.56 | 1.37 | 11 | 1.09 | 0.86 | 2.5·10⁵ | 3.2·10⁴ | ×3.3 |
| B | vinyl ester | 30 | [0]₅, 407 g/m² UD | 21.0 | 2.68 | 1.37 | 17 | 1.24 | 0.98 | 8.5·10⁵ | 1.4·10⁵ | ×4.7 |

- B now holds all 17 coupons with a recorded strain. The previous version had 14: 111B (387 MPa, 2 %, 7 cycles) and the run-outs 129B (154 MPa, 0.76 %, 4.0·10⁷) and 133B (152 MPa, 0.70 %, 3.79·10⁷) were missing (audit 3, finding 3). B is not in the headline; the 11-row sensitivity median stays 0.79 %.
- L is the only unidirectional material in the report at PX2's assumed modulus and fibre content. It is in the headline. A and B (V_f 30 %, 21 to 23 GPa) are far below PX2's modulus range and are shown for context and in the sensitivity row only.
- L's static compressive strain is about 1.0 %, the same as PX2's demand on the compression face. The source attributes it to the woven A-series fabric (the strands are woven over a bead). A pultruded strip has straight rovings, so this is not expected to carry over, but it is the reason the static bend test in the plan below comes before any fatigue test.

### [A12] Aligned-strand laminates: unidirectional, but stiffer and denser than PX2's strips
Samborsky, Mandell & Miller, AIAA SDM 2012, Table 7(a). Infused laminates of aligned PPG strands, the same strands in three resins. Power fit S = A·N^B. The source states "Fiber contents are about 64-68% by volume for the AS laminates". The modulus implied by the fit is 47 to 50 GPa (stress at 10⁶ divided by strain at 10⁶, my arithmetic), well above PX2's 30 to 40 GPa range. These rows show what the resin does when the fibres are straight and everything else is equal.

| Laminate | Resin | UTS, MPa | A, MPa | B | ε(10⁶), % | ε(10⁵), % | implied E, GPa | N at 1.0 % | N at 1.2 % |
|---|---|---|---|---|---|---|---|---|---|
| AS EP5 | epoxy | 1369 | 1573 | −0.072 | 1.20 | 1.42 | 48.5 | 1.3·10⁷ | 1.0·10⁶ |
| AS VE4 | vinyl ester | 1340 | 1952 | −0.088 | 1.23 | 1.51 | 47.1 | 1.1·10⁷ | 1.3·10⁶ |
| AS UP5 | polyester | 1382 | 2153 | −0.123 | 0.79 | 1.05 | 49.8 | 1.5·10⁵ | 3.3·10⁴ |

EE (31.4 GPa) and L (35.8 GPa) sit in PX2's modulus range; they give 0.49 and 0.63 %. The aligned-strand rows are above it; the other four EE materials are just below it. The strips (unidirectional, about 35 GPa, so V_f around 45 to 50 % by rule of mixtures, my estimate) are not matched by any row in architecture and modulus together. That is why the limit is a median with a wide range and not a row.

### Trends from [S97] pp.29–31
- Fibre-dominated "best" behaviour is b ≈ 0.10; matrix-dominated "worst" is b ≈ 0.14. The source gives b = 0.11 for A and 0.135 for L.
- Stranded-fabric laminates drift from best to worst as V_f rises past about 42 to 44 %; the million-cycle strain falls from 1.0–1.2 % to 0.6–0.7 %. L (V_f 50 %, 0.63 %) and A, B (V_f 30 %, 0.86 to 0.98 %) follow that trend.
- Prepreg with uniformly dispersed fibres keeps b ≈ 0.10 at 50 to 60 % V_f.
- Whether a pure roving strip behaves like the aligned-strand rows or like L is not shown by any source obtained.

## Strain-life data in bending

| Source | Material and test | Result | Limits of use |
|---|---|---|---|
| [L99] Liao, Schultheisz, Hunston 1999 | Pultruded E-glass/vinyl ester plate (EXTREN 625), UD roving plus chopped-strand mat, V_f 34 %. Bars 127 × 13 × 6.4 mm, four-point bending, 10 Hz, load control, maximum load 85 / 65 / 45 / 30 % of mean static flexural strength. | Dry: median life 10^2.8 at 85 %, 10^2.9 at 65 %, 10^5.2 at 45 % (five coupons, 10^4.4 to 10^6.4). At 30 % "all dry specimens survived beyond 10⁷ cycles". Interpolated: **0.47 of static at 10⁵, 0.39 at 10⁶**. Failure starts with transverse cracks at the cut edge of the tension face and ends in delamination between roving and mat. Load-displacement stays linear to failure, so the stress fraction is also the strain fraction. | Lives read by me from Fig. 12 at 400 dpi. I estimate ±0.15 decade; the second auditor could not confirm that precision from the figure, only that 0.47 is plausible. Contains mat. No modulus in the text, so no absolute strain. Wet coupons at 30 % failed between 10⁶ and 10⁷ cycles. |
| [B21] Barcikowski et al. 2021 | Pultruded glass/epoxy rebar Ø10 with over-wrap, fibre content 65–70 %, four-point bending, R = 0.1, 1–1.5 Hz, failure = 40 % stiffness drop. | σ_max = 4692·N^−0.231 MPa above 10⁴ cycles, static 973 MPa. **0.34 of static at 10⁵ (328 MPa), 0.20 at 10⁶ (193 MPa)** (the two stresses are my arithmetic). Fibre fracture is most evident on the compression side: the damage "may be ascribed to fiber microbuckling" and "this fiber buckling subsequently causes delamination". | Round bar with a wrap, not a flat strip. The paper's flexural modulus (76.2 GPa) is not credible for glass/epoxy, so nothing is converted to strain from it. |
| [N85] Newaz 1985, ASTM STP 864 (abstract only) | UD E-glass/epoxy, 48 % V_f, deflection-controlled bending, 3 Hz. | Qualitative: at high deflection, matrix cracks and fibre breaks on the tension side and out-of-plane fibre buckling with local delamination on the compression side; at low deflection, matrix cracking and debonding on the tension face. | No numbers in the abstract. |

Reading:

- In bending the compression face is an initiation site as often as the tension face. Axial tension data are not conservative for bending.
- As a fraction of static strength, bending is no better than axial tension (0.34 to 0.47 against 0.31 to 0.51 at 10⁵; 0.20 to 0.39 against 0.26 to 0.42 at 10⁶).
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

- For these two materials compression lasts 10⁵ cycles at about 1.36 to 1.43 % and 10⁶ at about 1.24 %, that is 0.54 to 0.61 and about 0.50 of the static compressive strain. The lower fractions, 0.55 and 0.50, are used below. For EEAP and EEAV tension governs.
- The other materials have no R = 10 rows. With the same fractions applied to their static compressive strain: EE (1.71 %) 0.94 % at 10⁵ and 0.86 % at 10⁶; EEB and EEC (1.5 %) 0.81 to 0.83 % and 0.74 to 0.76 %, the same level as their tension face; L (1.02 %) 0.56 % and 0.51 %.
- So the limit of 0.77 % holds on the compression face only if the strip's static compressive strain is at least about 1.55 %. That is a free-span statement; at the root the compression face also carries the retainer contact.
- A strip that buckles its compression face early in a static bend test (ε_f below 2 %) should be rejected or derated by the table above.

### Reversal and time under load
- Fully reversed, R = −1, EEAV raw rows, all seven coupons:

| Stress, MPa | Strain, % | Cycles |
|---|---|---|
| 276 | 1.01 | 1 866 / 3 412 / 2 875 |
| 207 | 0.76 | 145 367 / 231 003 / 92 539 |
| 190 | 0.70 | 74 105 |

  The two three-coupon levels interpolate to 0.78 % at 10⁵. The single coupon at 0.70 % failed at 7.4·10⁴ cycles, below 10⁵ and below every coupon at 0.76 %. So the reversed-loading strain for 10⁵ cycles is **0.70 to 0.78 %, and the upper end is not supported**: two of the four coupons at or below 0.76 % failed before 10⁵ (92 539 and 74 105). It applies only to the reversed part of each cycle (dry fire, ringing after the shot). The amplitude is a ballistics output; requested from BAL, not quantified here.
- Time under load [S02] §7.4: 0°-dominated E-glass loses about 4 % of tensile strength per decade of time (up to 9 % with ±45° plies; Table 18: 4.6 to 7.4 %/decade). Held cocked 1 h: about −14 %. Held 1 day: about −20 %. This does not govern on its own at 1.0 %, but it eats into the fatigue margin. The interaction with cycling is not quantified.

## How PX2's loading maps onto the data

| Point | Value | Effect on the limit |
|---|---|---|
| Stress ratio | R = 0.135 / 1.000 = 0.135 (simulated) | Matches the R = 0.1 data. |
| Location of the peak | The root; 25 % of the free length above 0.90 of the peak (simulated). In the CAD the support there is the crowned face of the 6061 retainer on the compression face. | Literature limits are gauge-section values. Upper bound at the root. |
| Bending against axial data | The twin's strain is the bending surface strain M·c/(E·I) | No credit and no proven conservatism. Bending data set the lower end of the range. |
| Axial load | −615 N per cam at the root, 0.0096 % | Negligible. Independent of E. |
| Edges | Strips ripped from 25 to 20 mm: one sawn edge. [L99] saw cracks start at the cut edge of the tension face. | The MSU and NIST coupons are also saw-cut, so the data include a cut edge. Sand the ripped edge and break its corners. |
| E range 30 to 40 GPa | The strain demand is geometry only. The allowables are strains. | The limit does not move with E. Forces and the root reactions do (343 to 446 N at 35 GPa; ×0.86 at 30, ×1.14 at 40). |

## Why a factor 10 on life
[S02] p.21 found Miner's rule unconservative for these materials under spectrum loading and recommends taking failure at a Miner sum of 0.1. PX2's loading is constant amplitude, so this is a judgement borrowed from that recommendation, not a derivation. It is Claude's choice, labelled assumed. It is not a statistical bound: see "Scatter" above. With a factor of 1 the free-span value is the mean curve: 0.59 to 0.96 % for the five pultruded blade skins, 0.83 % for L, 1.05 to 1.51 % for the aligned-strand laminates.

## How to turn this into a measurement

1. **Look at the architecture, then the resin.** Burn off an offcut (600 °C, or a torch outdoors): the glass that remains shows whether there are mat, veil or off-axis layers or only straight rovings, and weighing before and after gives the fibre content. Then the supplier datasheet or a solvent rub for the resin. Neither result decides the limit alone; together they say whether condition (a) is open at all.
2. **Static bend to failure, three offcuts.** Three-point bend over a 100 mm span, record the deflection at the first crack or kink and which face failed. ε_f = 6·t·δ/L². Below 2 % on the compression face: reject or derate.
3. **Fatigue jig: the real root stack, not a plain clamp and not a three-point bend.** Hold the strip as the CAD does: RearLimbHolder flat on one face at the root end, the 6061 retainer with its as-drawn face (crown of about R 100 mm, R 1 end blends) on the other face 60 to 78 mm further out, the TPU 95A cushion with its M3 screw opposite the retainer, squeezed to the 4.15 mm opening (0.85 mm on a 5.00 mm strip). Drive the tip at constant deflection so that the retainer face is the compression face. Small-deflection estimate ε = 3·t·δ/(2·L²) with L measured from the front end of the retainer face (s ≈ 20.6): with t = 5 mm and L = 120 mm, δ = 15.4 / 19.2 / 23.0 mm for 0.8 / 1.0 / 1.2 %. At these deflections the linear formula is a few per cent off and the root rotates; set the deflection with a strain gauge or by measuring the curvature just beyond the retainer (radius 250 mm at 1.0 %).
4. **Two root variants side by side:** the stack as drawn (retainer crown about R 100 mm, R 1 end blends), and a modified retainer on which the limb cannot reach an end blend: a crown tight and long enough to span the whole root rotation from brace to full draw with margin (radius and length from STR-08, using the rotation STR-10 computes), or the as-drawn retainer with a compliant liner on its face. "Crowned below R 250 mm" is not a modification: the part as drawn already is. The difference between the two variants is the knock-down that no source provides.
5. **Plan:** three strips per variant at 1.0 %, then 0.8 % or 1.2 % depending on the result. A crank at 2 Hz gives 10⁵ cycles in 14 h.
6. **Record:** cycles to visible whitening or cracking at the retainer line on either face, the stiffness drop, the cushion thickness before and after (fix #17), and any witness mark of the screw on the tension face. A limb is finished when its draw weight has fallen, long before it separates.

Entering the result relabels the limit `measured`.

## Sources
- [S97] J.F. Mandell, D.D. Samborsky, *DOE/MSU Composite Material Fatigue Database: Test Methods, Materials, and Analysis*, SAND97-3002, Sandia National Laboratories, Dec 1997. Pdf pp.29–31 (fibre-content trends), report pp.36–37, section "Industry Supplied Laminates" (EE "early run"; A, B, L), p.116 (EE fit table), p.143 (layups), pp.151–153 (raw rows of A, B, L; appendix pp.17–20), pp.157–158 (raw rows of the EE series; appendix pp.28–30).
- [A12] D.D. Samborsky, J.F. Mandell, D. Miller, *The SNL/MSU/DOE Fatigue of Composite Materials Database: Recent Trends*, AIAA SDM conference 2012, Table 7(a). https://www.montana.edu/composites/documents/AIAA%202012%20fatigue%20of%20composite%20materials.pdf
- [S02] J.F. Mandell, D.D. Samborsky, D.S. Cairns, *Fatigue of Composite Materials and Substructures for Wind Turbine Blades*, SAND2002-0771, 2002. p.21 (Miner 0.1), §7 and Table 18 (time under load).
- [L99] K. Liao, C.R. Schultheisz, D.L. Hunston, *Long-term environmental fatigue of pultruded glass-fiber-reinforced composites under flexural loading*, Int. J. Fatigue 21 (1999) 485–495. https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=853705 (§2, §3.3, §3.4, Fig. 12).
- [B21] M. Barcikowski et al., *Static and Flexural Fatigue Behavior of GFRP Pultruded Rebars*, Materials 14(2):297, 2021. https://pmc.ncbi.nlm.nih.gov/articles/PMC7827852/ (Tables 3, 4, 7; §3.3).
- [F18] F. Baschnagel et al., Polymers 10(2):169, 2018. https://www.mdpi.com/2073-4360/10/2/169 (introduction, citing Schulte, Friedrich et al. on fretting fatigue of carbon/epoxy laminates). The primary papers were not read.
- [N85] G.M. Newaz, *Analysis of Flexural Fatigue Damage in Unidirectional Composites*, ASTM STP 864, 1985, pp.51–64. Abstract only. https://store.astm.org/stp34014s.html
- US patent 4,519,590 (Ford Motor Co., 1985), composite leaf-spring clamp. Reported by a search pass; not read in full by me.
- CAD export pack `data/cad_exports/2026-11-30_v1` (task CAD-01): meshes, transforms, material assignments.
- HANDOFF 2026-11-29 §3.1 and fix list items 16 (limb clamp, fretting) and 17 (TPU cushion creep).

Not obtained (paywall or access refused; nothing used from them):
- Alajarmeh et al. 2023, *Fatigue behavior of unidirectional fiber-reinforced pultruded composites with high volume fiber fraction*, Fatigue Fract. Eng. Mater. Struct. 46(6) 2034–2048. UD pultruded glass, V_f 65 %, tension, with a gripping study. The most relevant source still unread.
- Abd Allah, Abdin, Selmy, Khashaba, constant-deflection bending fatigue of pultruded glass/polyester rods: Composites Part A 28 (1997) 87–91 and Compos. Sci. Technol. 56 (1996) 23–29.
- Salvia, Fiore, Fournier, Vincent, *Flexural fatigue behaviour of UDGFRP: experimental approach*, Int. J. Fatigue 19(3) (1997) 253–262. Gives ε_max = A − B·log N for UD glass/epoxy in bending; the constants could not be reached.
- Newaz 1985 full text; Shih & Ebert, Compos. Sci. Technol. 28 (1987).
