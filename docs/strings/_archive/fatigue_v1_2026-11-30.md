# PX2 limb fatigue: how far past 1.0 % strain is defensible for 10⁵ cycles

STR-05, 2026-11-30. All material numbers are **assumed (literature)**. Twin strain demand is **simulated**. Nothing here has been measured on PX2 strips.
Reproduce every number: `python docs/strings/fatigue_calc.py --twin` from the repository root.

## Answer

| Quantity | Value | Provenance |
|---|---|---|
| Mean-curve tension strain at 10⁵ cycles, R = 0.1, pultruded VE/UP E-glass (8 estimates, 4 materials × 2 anchors) | **0.88 to 1.10 %**, median 0.97 % | assumed (literature) [S97] |
| Same, aligned-strand UD E-glass, epoxy / vinyl ester / polyester | 1.42 / 1.51 / 1.05 % | assumed (literature) [A12] |
| **Strain limit for 10⁵ cycles**, with a factor 10 on life (Miner sum 0.1 [S02]) | **0.80 %** (median of the 11 rows), **range 0.70 to 1.23 %** | assumed (literature) |
| Life at 1.0 % (today's target), pultruded VE/UP | 1.9·10⁴ to 2.9·10⁵ cycles (mean curve) | assumed (literature) |
| Life at 1.2 %, pultruded VE/UP | 1.4·10³ to 3.5·10⁴ cycles | assumed (literature) |
| Life at 1.2 %, aligned-strand epoxy | 1.0·10⁶ cycles | assumed (literature) |
| PX2 demand, target build `frozen_2026_11_29` | 0.135 % brace → 1.000 % full draw, R = 0.135 | simulated |

**On present evidence, no strain above 1.0 % is defensible for 10⁵ cycles.** 1.0 % already sits on the mean 10⁵-cycle curve of the pultruded vinyl-ester and polyester data, with zero margin on life. About half of such limbs would fail before 10⁵ cycles.

Going past 1.0 % becomes defensible only under either of these conditions:

- **(a) The strips are epoxy-matrix.** Get this from the supplier datasheet. The aligned-strand epoxy curve [A12] gives 1.20 % at 10⁶ cycles, so **1.2 % holds 10⁵ cycles with a factor 10 on life**. This is the labelled alternative limit.
- **(b) A coupon test on Gabriel's own strips** (see "How to turn this into a measurement" below). That changes the label to `measured`.

The other side of the band also matters: if the strips are polyester or vinyl ester, today's 1.0 % default is not conservative. That is a finding against the North Star default, not a change to it. It is reported to the supervisor and CORE-02 and is not edited here.

The uncertainty band, 0.70 to 1.23 %, is set almost entirely by the **unknown resin and fibre architecture** of the strips. Scatter within any one dataset is smaller. The sources give mean curves only, and no 95/95 statistics were found in them.

## Strain-life data (all R = 0.1 tension-tension unless stated, fibre-dominated E-glass)

### [S97] Pultruded EE blade material: the closest match to pultruded strips
Mandell & Samborsky, SAND97-3002, table on pdf p.116, "Properties of Pultruded EE Blade Materials". Linear fit S/S₀ = 1 − b log N.

| Material | Resin | V_f % | b (R=0.1) | ε at 10⁶, % | static ε_t, % | static ε_c, % | E, GPa |
|---|---|---|---|---|---|---|---|
| EEAP | polyester | 48 | 0.101 | 0.82 | 1.9 | 2.5 | 29.0 |
| EEAV | vinyl ester | 49 | 0.100 | 0.75 | 2.1 | 2.3 | 28.2 |
| EEB | vinyl ester | 43 | 0.100 | 0.75 | 2.2 | 1.6 | 26.6 |
| EEC | vinyl ester | 49 | 0.100 | 0.70 | 2.0 | 1.5 | 28.3 |

Compression-compression (R = 10): EEAP b 0.088, ε(10⁶) 1.25 %. EEAV b 0.077, ε(10⁶) 1.30 %.
Fully reversed (R = −1): EEAV b 0.068, ε(10⁶) 0.70 %.
The EE series were "cut from pultruded blades" (pdf p.36). They are not pure unidirectional material, and the moduli (27 to 29 GPa) are below PX2's assumed 35 GPa, which points to some off-axis content.

ε at 10⁵ is computed two ways: anchored at the published 10⁶ strain, and anchored at the static strain (N = 1). Both use the published b. They differ by up to 0.16 %, and both are kept in the band.

| Material | ε(10⁵), anchor 10⁶ | ε(10⁵), anchor static | ε(10⁶) |
|---|---|---|---|
| EEAP | 1.03 | 0.94 | 0.75 to 0.82 |
| EEAV | 0.94 | 1.05 | 0.75 to 0.84 |
| EEB | 0.94 | 1.10 | 0.75 to 0.88 |
| EEC | 0.88 | 1.00 | 0.70 to 0.80 |

### [A12] Aligned-strand UD laminates: pultrusion-like fibre arrangement, three resins
Samborsky, Mandell & Miller, AIAA SDM 2012, Table 7(a). Power fit S = A N^B. Same strands in all three; only the resin changes.

| Laminate | Resin | UTS, MPa | B | ε at 10⁶, % | ε at 10⁵, % |
|---|---|---|---|---|---|
| AS EP5 | epoxy | 1369 | −0.072 | 1.20 | 1.42 |
| AS VE4 | vinyl ester | 1340 | −0.088 | 1.23 | 1.51 |
| AS UP5 | polyester | 1382 | −0.123 | 0.79 | 1.05 |

### Trends from [S97] pp.29 to 31 that decide which row applies
- Fibre-dominated "best" behaviour is b ≈ 0.10. Matrix-dominated "worst" behaviour is b ≈ 0.14.
- Stranded-fabric laminates drift from best to worst as V_f rises past about 42 to 44 %. The million-cycle strain falls from 1.0–1.2 % to 0.6–0.7 %.
- Prepreg with uniformly dispersed fibres keeps b ≈ 0.10 at 50 to 60 % V_f. The fatigue problem is tied to stranded fabrics and stitching. Pultrusion has neither, which argues for the upper half of the band. Pultruded strips do run at high V_f, though, which argues for caution.
- UD 0° material at low V_f: static strain about 2.8 to 3.0 %. The million-cycle strain is about 0.40 × static.

### Time under load (bow held cocked) [S02] §7.4
0°-dominated E-glass loses about **4 % of tensile strength per decade of time** under sustained load. The loss reaches 9 % if ±45° plies are present (Table 18: 4.6 to 7.4 %/decade).
- Held cocked 1 h (3.6 decades past the 1 s test scale): about −14 %. A 2.0 % static strain falls to about 1.7 %.
- Held cocked 1 day: about −20 %, to about 1.6 %.

This does not govern on its own at 1.0 %. It does mean that leaving the bow cocked for long periods eats into the fatigue margin, and the combined effect is not quantified here.

## How PX2's loading maps onto the data

| Point | Value | Effect on the limit |
|---|---|---|
| Stress ratio | R = ε_brace/ε_full = 0.135/1.000 = 0.135 (simulated) | Matches the R = 0.1 data. No mean-stress credit is taken; the data are slightly conservative. |
| Bending vs axial | The twin's strain is the bending surface strain M·c/(E·I) (`draw_force/sim.py` l.325) | Axial data are used for the bending face. Only the outer fibres at one station reach the peak, so flexural fatigue life is plausibly longer. No flexural strain-life source was obtained, so **no credit is taken**. This is the main conservative assumption. |
| Axial strain from the beam-column load | Axle force 618 N per cam at full draw (simulated). Section from EI_2limbs: 2 limbs × 5 × 18.4 mm. ε_axial = 0.0096 % | Adds to the compression face and relieves the tension face. Less than 1 % of the demand; neglected. Independent of E, as are all strains here. |
| Compression face | [S97] R = 10: ε(10⁵) 1.40 to 1.49 % (EEAP, EEAV). EEB and EEC (static ε_c only 1.5 to 1.6 %), using b 0.077 to 0.088: 0.84 to 0.98 % | Tension governs for most materials. If the strips have a low static compressive strain (≤ 1.6 %), compression governs at the same level as tension. A strip that cannot take about 2 % static compressive strain should be rejected. |
| Reversal (dry fire, ringing after the shot) | R = −1, EEAV: ε(10⁵) 0.78 % | Applies only to the reversed part of each cycle. Ringing amplitude is a ballistics output (BAL) and is not quantified here. |
| E range 30 to 40 GPa | Strain demand is geometry-only, so it does not depend on E. The strain allowables are material strains. | The limit holds across the whole E range. Only the forces scale with E. |

## Why a factor 10 on life
[S02] p.21 found Miner's rule unconservative for these materials under spectrum loading. It recommends taking failure at a Miner sum of 0.1 instead of 1.0. Under constant amplitude, that equals designing 10⁵ cycles on the 10⁶-cycle mean curve. The factor also absorbs the scatter that the sources report only graphically. The choice is Claude's, sourced, and labelled assumed. With a factor of 1 (mean curve), the 10⁵ limit is the 0.88 to 1.51 % band above.

## How to turn this into a measurement
- **Jig:** a constant-deflection three-point bend on 5 mm strip offcuts. Surface strain ε = 6·t·δ/L². For example, t = 5 mm and L = 150 mm gives δ = 7.5 mm at 1.0 % and 9.0 mm at 1.2 %.
- **Speed:** a crank at 2 Hz gives 10⁵ cycles in 14 h.
- **Test plan:** three strips at each of 1.0, 1.2 and 1.4 %.
- **Record:** cycles to visible whitening or cracking, and the stiffness drop. The [S97] failure criterion is complete separation, but a limb is finished long before that, once its draw weight has fallen.
- **Outcome:** entering the result relabels the limit `measured`, which is the North Star's "one measurement updates everything".

## Sources
- [S97] J.F. Mandell, D.D. Samborsky, *DOE/MSU Composite Material Fatigue Database: Test Methods, Materials, and Analysis*, SAND97-3002, Sandia National Laboratories, Dec 1997. Pdf pp.29–31 (fibre-content trends), p.36 (EE series pultruded), p.116 (pultruded EE table).
- [A12] D.D. Samborsky, J.F. Mandell, D. Miller, *The SNL/MSU/DOE Fatigue of Composite Materials Database: Recent Trends*, AIAA SDM conference 2012, Table 7. https://www.montana.edu/composites/documents/AIAA%202012%20fatigue%20of%20composite%20materials.pdf
- [S02] J.F. Mandell, D.D. Samborsky, D.S. Cairns, *Fatigue of Composite Materials and Substructures for Wind Turbine Blades*, SAND2002-0771, Sandia National Laboratories, 2002. p.21 (Miner 0.1), §7 and Table 18 (time under load).
- Consulted, no number used: D.F. McBagonluri-Nuuri, *Simulation of Fatigue Performance & Creep Rupture of Glass-Reinforced Polymeric Composites for Infrastructure Applications*, MSc thesis, Virginia Tech, 1998.
- Not obtained: Alajarmeh et al. 2023, *Fatigue behavior of unidirectional fiber-reinforced pultruded composites*, Fatigue Fract Eng Mater Struct (UD pultruded GFRP, V_f 65 %, tension). The repository download returned HTTP 405. It is the most directly relevant modern source and should be read next.
