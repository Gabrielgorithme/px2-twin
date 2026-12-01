# BAL-11 The losses the shot models lacked: limb modes, string mass, axle friction, hysteresis

2026-12-01, lane BAL, WINDER. Code: `px2_twin/sims/shot_dynamics/losses.py` (option on BAL-03's model; BAL-03's
default and its outputs are unchanged), study `losses_study.py`, tests `test_losses.py`. Numbers:
`docs/ballistics/losses_study_frozen_2026_11_29.txt` (regenerate:
`python -m px2_twin.sims.shot_dynamics.losses_study out.txt --workers 4`, 260 s on Winder).

**Everything here is an estimate. It is `simulated` on `assumed` inputs (masses BAL-01, EA, ζ, μ, loss factor,
E 35 GPa), and none of it is validated.** Build case is BAL-03's: frozen preset, STR-11 build string, nock kink
1.25, E 19.567 J above brace, EA 300 kN, ζ 0.05, rail μ 0.2, latched x −183.135.

## 1. Answer

At 154 gr the four added terms take the efficiency from BAL-03's **0.869 to 0.850**. With every term at the top
of its band the figure is **0.821**, and with every term at the bottom it is 0.856. BAL-06's evidence gives
0.35 / 0.54 / 0.86 (low / mid / ceiling). The added terms explain **5.8 %** of the gap from BAL-03 to BAL-06's mid
(14.5 % at high loss). **6.1 J (0.31 of E) remains unexplained** by any modelled term. At 250 gr the result is
0.932 → 0.921 (0.887 high) against 0.55 / 0.70 / 0.86, and 4.3 J remains unexplained.

The twin still sits at BAL-06's ceiling. No loss term that can be computed from the CAD and the cited sources
comes close to taking 33 points of efficiency. §5 lists what could, and §6 gives the single chronograph reading
that settles it.

## 2. What was added (module doc of `losses.py` has the equations)

| term | model | inputs (provenance) |
|---|---|---|
| Limb modes | Each side's limb pair is an Euler-Bernoulli beam (Hermite elements) clamped at the root clamp and at the free-length end. Its fixed-interface normal modes are added to BAL-03's static-shape motion (Craig-Bampton). They couple to β through inertia, c = Φᵀ M ψ(β) with ψ = d(static shape)/dβ normal to the limb, and through the limb's axial compression (geometric stiffness). BAL-03's β coordinate is already the bow's fundamental, the static mode that carries the tip assembly. The tip stays slaved to β, so the string geometry and the tip/cam load equations are unchanged | L 182.0 mm and EI 13.38 N·m² for the two limbs of one cam (draw_force, E 35 GPa `assumed`); ρA from BAL-01: 66.17 g per side over 182 mm (`assumed`; BAL-09 not merged); compression P(β) from draw_force `axial_clamp_N` (28 → 611 N, simulated); strip t 5 mm (design) |
| String mass | Each primary half from the nock to the cam tangent point is N segments with N−1 free particles (plan view). Stretch = BAL-03's exact δ(s, β) plus chain length minus chord. Segment tension = BAL-03's mean tension plus k_seg (l_j − l̄), with k_seg = N·EA/l (axial waves), damped at ζ 0.05. The nock carries its share plus the centre and the arcs; μ(β) gains the cam-end share plus the string wrapped on the cam (BAL-01's wrap term). BAL-01's lumped string mass at the nock is then not used | 5.0 g/m (BAL-01, `assumed`); EA 300 kN (`assumed`) |
| Axle friction | Torque μ r \|F_pin\| on each cam, opposing its rotation relative to the tip. F_pin is BAL-03's cam-on-pin load | r 3.0 mm: the 6X25 axle pin in the CAD (masses.md tip_rest; LimbClamp split bore Ø6.05, asbuilt_2), `assumed` that the slip is on that diameter. μ 0.15 nominal (greased steel in aluminium), band 0.05–0.30, `assumed`: the same band as BAL-03, from no PX2 test |
| Hysteresis | On the quasi-static deformation: BAL-03's `limb_loss`, a fraction of the bow's elastic force opposing its motion. The value is (π/4)·η(f) for a release that is half of a 0 → max → 0 cycle, since the elastic curve runs through the middle of a loop of area (π/2)·η·E (BAL-06 §4). On the modes: 2ζ_i = η(f_i) | η(f) = 4.86e-3 + 4.92e-5 f (Jamaludin 1992 eq. 5, via BAL-06, `assumed`, extrapolated ×24 in strain amplitude). f 30 Hz for the launch (an 8 ms launch taken as a quarter period): limb_loss 0.0050 nominal, 0.0038 low (0 Hz), 0.0324 high (BAL-06's top, the full loop at 320 Hz). Modes: η held at its 320 Hz value of 0.0206 above 320 Hz, uncapped in the high-loss case |

Limb modes at zero axial load: **652, 1798, 3525, 5827 Hz**. Clamped-clamped theory matches within 0.2 %
(`test_beam_modes_match_clamped_clamped_theory`). Four modes capture 80 % of the static-shape limb mass (0.80 at
full draw, 0.81 at brace). The rest belongs to the end motion, which β already carries.

## 3. Off reproduces BAL-03 (acceptance line 2)

With all four terms switched off, `simulate_losses` against `model.simulate` at dt 0.5 µs gives bolt speed and
run-maximum Tp, Ts, pin and clamp loads **identical to the last digit** at 154, 250 and 400 gr and in dry fire
(dv 0, Δpeaks 0; study §1). BAL-03's tolerance is 0.1 % of E. Test: `test_off_reproduces_bal03` (rel 1e-9 on
speed, 1e-3 on peaks).

## 4. Where the energy is at bolt departure (J, E = 19.567)

All terms at nominal unless the column says otherwise. "Bow KE" is ½μβ̇² split by BAL-01's terms. "String KE"
covers the nock end, the particles, the wrap and the cam-end share. "Losses" is the sum of string damping, rail
friction in contact, hysteresis, modal damping and axle friction. "Released at release" is BAL-03's slack-start
term, the nut-to-nock kink.

| 154 gr | BAL-03 | + modes 4 | + string 8 seg | + axle 0.15 | + hyst 0.005 | **all nominal** | all high |
|---|---|---|---|---|---|---|---|
| bolt | 17.010 | 16.977 | 16.874 | 16.864 | 16.932 | **16.634** | 16.073 |
| v m/s / η | 58.39 / 0.869 | 58.33 / 0.868 | 58.15 / 0.862 | 58.14 / 0.862 | 58.25 / 0.865 | **57.74 / 0.850** | 56.76 / 0.821 |
| string KE | 0.724 | 0.722 | 0.808 | 0.718 | 0.721 | 0.781 | 0.752 |
| limb vibration (modes) | – | 0.056 | – | – | – | 0.055 | 0.054 |
| bow KE: limb / limb tip / tip rest / cam / cable | 0.005 / 0.009 / 0.026 / 0.015 / 0.000 | | | | | 0.005 / 0.008 / 0.024 / 0.014 / 0.000 | |
| bow PE above brace | −0.059 | | | | | −0.056 | |
| string + cable stretch | 1.622 | 1.604 | 1.557 | 1.571 | 1.606 | 1.470 | 1.345 |
| losses | 0.109 | 0.108 | 0.229 | 0.314 | 0.206 | 0.526 | 1.243 |
| released at release | 0.107 | | | | | 0.107 | |

Each term alone, as a change in bolt energy at 154 gr: modes −0.033 J, string mass −0.136 J, axle friction
−0.146 J, hysteresis −0.078 J. Together −0.376 J. They interact: the stretch energy left at departure falls as the
losses rise.

| other bolts, all nominal (BAL-03) | v m/s | η | string KE | vibration | stretch | losses |
|---|---|---|---|---|---|---|
| 250 gr | 47.18 (47.45) | 0.921 (0.932) | 0.378 | 0.029 | 0.574 | 0.483 |
| 400 gr | 37.74 (38.08) | 0.943 (0.961) | 0.282 | 0.028 | 0.222 | 0.469 |
| 250 gr, high | 46.29 | 0.887 | | | | 1.211 |
| 400 gr, high | 37.01 | 0.907 | | | | 1.209 |

At 250 gr the distributed string *raises* η by 0.003. BAL-01's lumped string mass at the nock overstates the
string's kinetic energy at departure for heavier bolts: 0.376 J against 0.478 J. That is a correction to BAL-03,
in the safe direction for loads and in the unsafe direction for efficiency.

**Dry fire, at the nock's brace crossing (all nominal):** bow KE 7.93 J (limb 0.73, limb tip 1.31, tip rest
3.84, cam 2.22, cable 0.02), string KE 6.56 J, limb vibration 0.33 J, stretch 3.47 J, losses 1.05 J (BAL-03:
bow KE 11.41, string KE 4.77, stretch 2.74, losses 0.61). The distributed string takes about 1.8 J more of the
energy into string motion than the lump at the nock does. All of it must be absorbed by the string, the cams and
the stops. With the string distributed, the nock's own speed at brace (96 m/s against BAL-03's 150) is not a
meaningful quantity: the nock is one point of a string carrying a wave, and its value moves with N (105.7 / 95.8 /
92.8 m/s at 4 / 8 / 16 segments).

## 5. The 154 gr gap, term by term

| | η | bolt J |
|---|---|---|
| BAL-03 (merged) | 0.869 | 17.01 |
| − limb modes | −0.002 | −0.03 |
| − string mass distributed | −0.007 | −0.14 |
| − axle friction μ 0.15 | −0.007 | −0.15 |
| − hysteresis (π/4)η at 30 Hz | −0.004 | −0.08 |
| interaction | +0.001 | +0.02 |
| **BAL-11 nominal** | **0.850** | **16.63** |
| BAL-11 high-loss (μ 0.30, (π/2)η at 320 Hz, modal η uncapped) | 0.821 | 16.07 |
| BAL-06 mid | 0.54 | 10.57 |
| **unexplained (nominal → mid)** | **0.310** | **6.07** |

Explained by the added terms: 5.8 % nominal, 14.5 % high-loss. What the twin still does not contain, with an
order-of-magnitude reason each could or could not matter:

1. **The evidence may not apply.** BAL-06's mid rests on a recurve pistol analogy and on Kooi's recurve model
   with PX2's masses. PX2's cam ratio runs to zero at brace (no let-off; NORTH_STAR §3), so the string decelerates
   the limbs and cams before the bolt leaves. At 154 gr only 0.08 J of bow KE is left at departure, against 11.4 J
   at brace in dry fire. Compound hand bows with the same feature are stated at 0.78–0.86 (BAL-06 table). This is
   the leading candidate and no model can settle it. Only a chronograph can.
2. **The cam's own degree of freedom.** The cam angle is slaved to the static family, so a cam that lags its
   static angle under the 19 g × 7710 g·mm² inertia is absent. It could store energy in the cable, and its size
   is unknown.
3. **Release dynamics of the nut** (instant here). A slower release loses energy to the bolt only through friction
   at the nut. Small unless the nut drags.
4. **Out-of-plane motion** (y and z: limb twist, string vertical wave, bolt bounce on the rail). Not modelled.
5. **String EA.** BAL-02's EA band at 154 gr is 0.747–0.903 (75–1200 kN). EA 75 kN costs about 0.12 of η. A soft string is the largest *modelled* lever, and its value is `assumed`.
6. **Hysteresis amplitude extrapolation** (×24 in strain), inter-laboratory spread up to ×10. To cover the gap
   alone, the release loss would need to be about 30 % of E, which is 10 times BAL-06's top figure.

## 6. One chronograph reading (for Gabriel; no measurement is planned)

**The 154 gr bolt, one shot, speed at the muzzle.** Predicted speeds at E 19.567 J, with the E 30–40 GPa band in
brackets (E 16.77–22.36 J, assuming η does not depend on E):

| hypothesis | η at 154 gr | v m/s (fps) | over E 30–40 GPa |
|---|---|---|---|
| twin, BAL-11 nominal | 0.850 | **57.7 (189)** | 53.5–61.7 |
| twin, high-loss | 0.821 | 56.8 (186) | 52.5–60.7 |
| BAL-06 ceiling | 0.86 | 58.1 (191) | 53.8–62.1 |
| **BAL-06 mid** | 0.54 | **46.0 (151)** | 42.6–49.2 |
| BAL-06 low | 0.35 | 37.0 (122) | 34.3–39.6 |

At 154 gr the twin's and the mid's bands do not overlap, even with the limb modulus unknown. Above 52 m/s says
the twin and the ceiling hold. Under 50 m/s says the twin's efficiency is wrong by more than any term above.
**A 250 gr reading cannot do this:** twin 47.2 (43.7–50.4) against mid 41.1 (38.1–44.0), and the bands overlap.
A second bolt in the same session (Prescott's two-bolt method, BAL-06 §7) would then split the losses into those
that scale with bolt mass and those that do not. A static measurement of limb stiffness or stored energy would
remove the E band and sharpen every number above.

## 7. Limb strain after departure (for BAL-04, request BAL-1796077288)

Surface strain on the two strips of one side. Positive is the tension surface of the drawn bending; *reversed* is
the opposite sign at that surface. The strain is the static strain of the family's shape at β, from the curvature
of `limb_xy`, which gives 0.953 % at full draw against draw_force's 1.015 % maximum (the latter includes axial
strain and is unsmoothed). The modal curvature is added to it. Window: 20 ms past BAL-03's end. Dry fire runs
past brace on BAL-03's extrapolated poses, so it is an **indication**.

| all nominal | peak reversed strain | where (from root) | reversals above half of it, in the window | max + strain after departure | strain range at that node |
|---|---|---|---|---|---|
| 154 gr | **0.096 %** | 182 mm (tip clamp) | 31 | 0.361 % (root) | 0.226 % |
| 250 gr | 0.071 % | 182 mm | 13 | 0.263 % | 0.172 % |
| 400 gr | 0.041 % | 182 mm | 15 | 0.225 % | 0.119 % |
| dry fire (indication) | **0.31 %** (0.30–0.35) | 182 mm | 41 (33–46) | 0.942 % | 0.671 %; the root also reverses to −0.215 % |
| static shapes only, 154 gr / dry | 0.014 % / 0.011 % | 182 mm | – | 0.33 % / 0.79 % | – |

The reversal sits where the limb enters the tip clamp, modelled as fully clamped. It comes from the modes. Without
them the shapes barely reverse (0.014 %). A softer real clamp lowers it, so the figure is an upper estimate for
that node. The counts depend on the modal damping (ζ about 0.01) and are given per 20 ms window. Ringing
continues past it.

## 8. Convergence (acceptance line 5)

All nominal. Study §4.

| refined | 154 gr v m/s | 154 gr bolt / vibration / string KE J | dry fire at brace: vibration / string KE J |
|---|---|---|---|
| modes 2 / 4 / 8 | 57.739 / 57.738 / 57.736 | vib 0.0550 / 0.0553 / 0.0551 | 0.317 / 0.333 / 0.328 |
| elements 20 / 40 / 80 | 57.737 / 57.738 / 57.738 | vib 0.0557 / 0.0553 / 0.0552 | 0.334 / 0.333 / 0.333 |
| string segments 4 / 8 / 16 | 57.687 / 57.738 / 57.763 | strKE 0.814 / 0.781 / 0.793 | 6.81 / 6.56 / 6.44 |
| dt 0.5 / 0.25 / 0.125 µs | 57.7375 / 57.7376 / 57.7376 | bolt 16.6335 / 16.6336 / 16.6336 | 0.333 / 0.332 / 0.332 |

- **Speeds and energies converge.** The 154 gr speed drifts 0.13 % over the segment count and less than 0.01 %
  over the rest. The dry-fire string KE at brace drifts −5 % over the segment count, in one direction.
- **Energy closure.** The residual (energy plus every loss counted, against the start) is at most **4.4 mJ (0.022 %
  of E)** over every run, under BAL-03's 0.1 % of E. Partitions sum to E within 2.4 mJ. Test:
  `test_energy_closes_with_every_loss_on`.
- **Run-maximum loads with the string distributed do not converge and are not loads.** Clamp at 154 gr: 4096 /
  7002 / 8863 N at 4 / 8 / 16 segments. Dry-fire pin: 3066 / 3254 / 5802 N. The tip assembly is slaved to β, so
  every axial-wave impact of the string on the cam accelerates the whole bow at once, and the tip-inertia terms of
  BAL-03's load equations turn that into kilonewtons. In reality the limb's compliance filters it. **BAL-03's
  load peaks stand.** With modes, friction or hysteresis alone (string lumped), the run maxima move −0.4 to
  −1.6 % at 154 gr and 250 gr, but **the 4 limb modes raise them at 400 gr: Tp 436 → 460 N, pin 768 → 812 N
  (+5.7 %), Ts 512 → 541 N** (clamp 591 → 592 N). Modes only, string lumped, dt 0.5 µs. The heavy bolt's peaks
  should carry that. Freeing the tip (and the cam) from the static family would answer the question. See the report.
- Strain: peak reversed at 154 gr 0.101 / 0.096 / 0.099 % (modes 2 / 4 / 8); dry fire 0.301 / 0.308 / 0.346 %
  (+12 % at 8 modes). Reversal counts 26 / 31 / 31 and 46 / 41 / 33. The dry-fire figures are an indication with
  about 15 % drift. Element and dt refinement were not run for the strain.
