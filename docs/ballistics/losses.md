# BAL-11 The losses the shot models lacked: limb modes, string mass, axle friction, hysteresis

2026-12-01, lane BAL, WINDER. Code: `px2_twin/sims/shot_dynamics/losses.py` (option on BAL-03's model; BAL-03's
default and its outputs are unchanged), study `losses_study.py`, tests `test_losses.py`. Numbers:
`docs/ballistics/losses_study_frozen_2026_11_29.txt` (regenerate:
`python -m px2_twin.sims.shot_dynamics.losses_study out.txt --workers 4`, 540 s on Winder). Second submission,
after audit BAL-11.1: §6 (EA band), §7 (strain per shot), §8 (convergence; BAL-03's peaks neither confirmed nor
bounded), §9 (segments that push) are rewritten; §2 notes the departure from BAL-06's hysteresis. The first
submission is in `_archive/losses.audit1.md` and `_archive/losses_study_frozen_2026_11_29.audit1.txt`.
Third submission, after audit BAL-11.2: §7 and the strain part of §8 are rewritten. The ring-down now runs on a
stretch table computed everywhere it goes, with a guard on extrapolated cells, and on an energy-consistent string
grid. §1–6 and the study's sections 1–4 and 6–8 are unchanged. The second submission is in
`_archive/losses.audit2.md` and `_archive/losses_study_frozen_2026_11_29.audit2.txt`. The study now takes about
860 s on Winder.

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
that settles it, provided the stored energy and the string EA are measured statically on the same bow (§6).

## 2. What was added (module doc of `losses.py` has the equations)

| term | model | inputs (provenance) |
|---|---|---|
| Limb modes | Each side's limb pair is an Euler-Bernoulli beam (Hermite elements) clamped at the root clamp and at the free-length end. Its fixed-interface normal modes are added to BAL-03's static-shape motion (Craig-Bampton). They couple to β through inertia, c = Φᵀ M ψ(β) with ψ = d(static shape)/dβ normal to the limb, and through the limb's axial compression (geometric stiffness). BAL-03's β coordinate is already the bow's fundamental, the static mode that carries the tip assembly. The tip stays slaved to β, so the string geometry and the tip/cam load equations are unchanged | L 182.0 mm and EI 13.38 N·m² for the two limbs of one cam (draw_force, E 35 GPa `assumed`); ρA from BAL-01: 66.17 g per side over 182 mm (`assumed`; BAL-09 not merged); compression P(β) from draw_force `axial_clamp_N` (28 → 611 N, simulated); strip t 5 mm (design) |
| String mass | Each primary half from the nock to the cam tangent point is N segments with N−1 free particles (plan view). Stretch = BAL-03's exact δ(s, β) plus chain length minus chord. Segment tension = BAL-03's mean tension plus k_seg (l_j − l̄), with k_seg = N·EA/l (axial waves), damped at ζ 0.05. The nock carries its share plus the centre and the arcs; μ(β) gains the cam-end share plus the string wrapped on the cam (BAL-01's wrap term). BAL-01's lumped string mass at the nock is then not used | 5.0 g/m (BAL-01, `assumed`); EA 300 kN (`assumed`) |
| Axle friction | Torque μ r \|F_pin\| on each cam, opposing its rotation relative to the tip. F_pin is BAL-03's cam-on-pin load | r 3.0 mm: the 6X25 axle pin in the CAD (masses.md tip_rest; LimbClamp split bore Ø6.05, asbuilt_2), `assumed` that the slip is on that diameter. μ 0.15 nominal (greased steel in aluminium), band 0.05–0.30, `assumed`: the same band as BAL-03, from no PX2 test |
| Hysteresis | On the quasi-static deformation: BAL-03's `limb_loss`, a fraction of the bow's elastic force opposing its motion. The value is (π/4)·η(f) for a release that is half of a 0 → max → 0 cycle, since the elastic curve runs through the middle of a loop of area (π/2)·η·E (BAL-06 §4). On the modes: 2ζ_i = η(f_i) | η(f) = 4.86e-3 + 4.92e-5 f (Jamaludin 1992 eq. 5, via BAL-06, `assumed`, extrapolated ×24 in strain amplitude). f 30 Hz for the launch (an 8 ms launch taken as a quarter period): limb_loss 0.0050 nominal, 0.0038 low (0 Hz), 0.0324 high (BAL-06's top, the full loop at 320 Hz). Modes: η held at its 320 Hz value of 0.0206 above 320 Hz, uncapped in the high-loss case |

**Hysteresis departs from BAL-06 (audit BAL-11.1 observation 1).** BAL-06 §4 books the full loop, (π/2)η of E,
as the launch loss: 1.2 % nominal, band 0.75–3.3 %. Here the release is the unloading half of the loop, so the
loss against the elastic mid-line is (π/4)η: 0.50 % nominal, which sits under BAL-06's band floor. The high case
keeps BAL-06's top (3.24 %). At BAL-06's own 1.2 % (study row "all, hyst BAL-06 1.2 %") the 154 gr bolt has η
0.8446 instead of 0.8501 (−0.11 J), 250 gr 0.9150 (−0.12 J), 400 gr 0.9364. That changes the 6.07 J unexplained
in §5 by 0.11 J.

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
5. **String EA.** With every loss at nominal, EA 75 / 150 / 300 / 600 / 1200 kN gives η 0.701 / 0.786 / 0.850 /
   0.885 / 0.906 at 154 gr (study §6). A soft string is the largest *modelled* lever, and its value is `assumed`.
   Even at 75 kN it explains 0.15 of the 0.31 gap. §6 says how to measure it.
6. **Hysteresis amplitude extrapolation** (×24 in strain), inter-laboratory spread up to ×10. To cover the gap
   alone, the release loss would need to be about 30 % of E, which is 10 times BAL-06's top figure.

## 6. One chronograph reading (for Gabriel; no measurement is planned)

**The 154 gr bolt, one shot, speed at the muzzle, plus two static measurements taken on the same bow.** Without
the static measurements the reading cannot decide everything, because two `assumed` inputs move the twin's
prediction as much as the losses do: the string's EA (BAL-03's band 75–1200 kN) and the limb modulus (E 30–40 GPa
gives 16.77–22.36 J above brace, draw_force). Audit BAL-11.1 F2; BAL-03 §9 had said the same for EA.

Predicted speeds at 154 gr, every loss at nominal (study §6). Each EA row is a full run. The E columns scale v by
√(E/19.567) at constant η (assumed: η taken as independent of E).

| hypothesis | η at 154 gr | v at E 35 GPa, m/s (fps) | at E 30 GPa | at E 40 GPa |
|---|---|---|---|---|
| twin, EA 1200 kN | 0.906 | 59.6 (196) | 55.2 | 63.7 |
| twin, EA 600 kN | 0.885 | 58.9 (193) | 54.5 | 63.0 |
| **twin, EA 300 kN (build case)** | 0.850 | **57.7 (189)** | 53.5 | 61.7 |
| twin, EA 150 kN | 0.786 | 55.5 (182) | 51.4 | 59.4 |
| twin, EA 75 kN | 0.701 | 52.4 (172) | **48.5** | 56.1 |
| twin, EA 300 kN, high-loss | 0.821 | 56.8 (186) | 52.5 | 60.7 |
| BAL-06 ceiling | 0.86 | 58.1 (191) | 53.8 | 62.1 |
| **BAL-06 mid** | 0.54 | **46.0 (151)** | 42.6 | **49.2** |
| BAL-06 low | 0.35 | 37.0 (122) | 34.3 | 39.6 |

The twin's full band (EA 75–1200 kN, E 30–40 GPa, all losses high) runs from about 47.7 m/s (EA 75, E 30,
high-loss: 48.5 × √(0.821/0.850)) to 63.7 m/s. BAL-06's mid band is 42.6–49.2 m/s. **The two overlap between
47.7 and 49.2 m/s.** So, from the speed alone:

- **under 47.7 m/s (156 fps):** the twin's efficiency is wrong for every assumed input; a loss is missing.
- **over 49.2 m/s (161 fps):** BAL-06's mid does not apply to PX2.
- **47.7–49.2 m/s:** undecided: a soft string on soft limbs, or missing losses.

**What must come with the shot, so that it decides in every case:**

1. **Stored energy**: the draw-force curve, read with a spring or luggage scale at about 10 draw positions from
   brace to the latch, integrated. That measures E above brace directly and removes the E band. Checking the
   curve against draw_force's also tells E (limb modulus) through the peak force.
2. **String EA**: a static pull test of the string (or a sample of the same cord) between about 50 and 500 N
   over a measured length, giving EA from the slope. That removes the EA band.

With both measured, the twin predicts v = √(2 η(EA) E_meas / m) within about ±2 % (the losses' low-high band, η
0.856–0.821 at EA 300 kN). BAL-06's mid predicts about 20 % less. One shot then separates them.

**A 250 gr reading cannot do this:** the twin gives 40.9–51.1 m/s over the EA and E bands, the mid 38.1–44.0, a
wide overlap. A second bolt in the same session (Prescott's two-bolt method, BAL-06 §7) would then split the
losses into those that scale with bolt mass and those that do not.

## 7. Limb strain per shot (for BAL-04 and STR-07, request BAL-1796077288)

Surface strain on the two strips of one side. Positive is the tension surface of the drawn bending. *Reversed* is
the opposite sign at that surface. The strain is the static strain of the family's shape at β, from the curvature
of `limb_xy`, plus the modal curvature. The curvature gives 0.953 % at full draw against draw_force's 1.015 %
(audit observation 2: −6 %, it under-reads the positive strain; the reversed strain comes from the modes and is
barely affected).

**Per shot (audits BAL-11.1 F1 and BAL-11.2 F1; third submission).** The run goes on from departure (or the
brace crossing in dry fire) until no limb node has reversed by more than a quarter of the running peak for 15 ms
("rung down"), capped at 150 ms. It stops, flagged, if:
- the energy residual leaves 0.1 % of E (19.6 mJ);
- the state leaves the stretch table;
- the state enters a grid cell where the wrap routine did not compute the length.

Two things in the second submission were wrong, and both are fixed.

**1. The stretch table it rang down on was extrapolated where the runs went (audit BAL-11.2 F1).**
- BAL-03's table computes the wrap only within a band of −40 / +15 mm of draw around each bow state's static
  draw. It fills the rest by linear extrapolation along s.
- After departure the string re-draws the bow by up to several mm of β while the nock sits forward of brace.
  That is outside the band. There the table showed a slack string where the true one is stretched by up to
  200 mm, and the nock "coasted" 58–316 mm forward.
- With the exact wrap the nock goes no further forward of brace than **18 mm at 154 gr, 38 mm at 250 and
  400 gr, 51 mm in dry fire**.
- The ring-down runs now use a table computed at every grid point to 150 mm forward:
  `build_wrap_table(s_min=-150, band=None, keep_mask=True)`, about 25 s to build.
- The table carries a mask of the cells the wrap routine computed. A run stops on any state in a cell it did
  not compute (no tangent).
- On the old banded table to 400 mm that guard trips (`test_ringdown_stops_on_extrapolated_geometry`).

**2. The residual of the long runs crept up to the tolerance.**
- On the exact table, the nominal 154 and 250 gr runs reached 19.6 mJ at 82 and 88 ms, before they rang down
  (study §5, `strain_oldslopes`).
- A run without string segments closes to 0.015 mJ, so the string grid was the source. Its anchor B(β) and
  added mass were linear in β, but their derivatives came from centred differences. The derivative was not the
  derivative of the interpolant, so the force was not the gradient of the potential counted.
- The ring-down runs now use `seg_hermite`: B and the added mass are cubic Hermites, and their derivatives come
  from the same cubic. Every bolt ring-down then closes within **0.9 mJ** and rings down.
- The runs that stop at BAL-03's end keep the original grid (residual ≤ 4.4 mJ there). Study §1–4 are
  unchanged byte for byte.
- Tried and dropped:
  - plain cell slopes: exact, but they jump at the nodes; dry-fire residual 14.7 / 25.2 / 3.6 mJ at dt 0.5 /
    0.25 / 0.125 µs;
  - a PCHIP B(β): dry fire 1.3 / 21.4 mJ at dt 0.5 / 0.25 µs.

| all nominal | peak reversed strain | as fraction of full-draw strain (0.953 %) | reversals above half of it, per shot | run | max + strain after departure | strain range at that node |
|---|---|---|---|---|---|---|
| 154 gr | **0.098 %** (0.098–0.107) | 0.10 | **49** (40–75) | rung down at 104 ms | 0.361 % (root) | 0.229 % |
| 250 gr | **0.084 %** | 0.088 | **34** | rung down at 105 ms | 0.263 % | 0.190 % |
| 400 gr | **0.033 %** | 0.035 | **36** | rung down at 90 ms | 0.213 % | 0.105 % |
| dry fire (indication) | **0.31 %** (0.28–0.31) | 0.32 | **≥ 26** (lower bound) | stopped 7 ms after brace (extrapolated cell) | 0.907 % | 0.67 %; the root also reverses to −0.215 % |
| static shapes only, 154 gr / dry | 0.014 % / 0.011 % | – | – | – | 0.33 % / 0.60 % | – |

Brackets: the spread over every refinement (§8). Every figure is at the tip clamp node, 182 mm from the root clamp.
The 250 and 400 gr rows were not refined.

**What changed from the second submission:**

| bolt | second submission: peak / count | now: peak / count |
|---|---|---|
| 154 gr | 0.096 % / 69 | 0.098 % / 49 |
| 250 gr | 0.071 % / 13 | 0.084 % / 34 |
| 400 gr | 0.054 % / 25 | **0.033 % / 36** |

The second submission's 400 gr peak came after the nock had entered the extrapolated region. The audit's
band-free reruns, without the string-grid fix, gave 0.0967 / 0.0863 / 0.0332 % at 154 / 250 / 400 gr: the same
peaks within 3 %.

**How the count closes.** Every bolt run rang down: for 15 ms no node reversed by more than a quarter of the peak.
- In the last 10 ms of each run the largest reversal is 0.016 % at 154 and 250 gr and 0.000 % at 400 gr, under a
  fifth of the peak.
- The last reversal above half came 75 / 55 / 59 ms after departure (154 / 250 / 400 gr), at least 15 ms before
  the run's end.
- Nothing feeds the ringing once the bolt has left, so no further reversal above half is coming within this model.

**Against STR-05's allowable** (fully reversed, R = −1, 1e5 cycles, 0.78 %, `assumed`, literature):
- The ringing's own amplitude at the node is half the range: 0.11 % at 154 gr, 0.34 % in dry fire.
- Each shot also carries the 0 → 1.0 % draw cycle.
- Turning this into a life in shots is STR-07's job.

**The count is the weak number.**
- At 154 gr it is 49 at the nominal and spreads over 40–75 across modes, elements, segments and dt.
- It drifts upward as dt shrinks: 49 / 55 / 66 at 0.5 / 0.25 / 0.125 µs, while the peak holds at 0.0980 /
  0.0976 / 0.0976 %.
- The count asks how many slowly decaying cycles stay above a fixed threshold, half the peak. Near that
  threshold a small change in the decay moves many cycles across it.
- It also depends on the modal damping (ζ about 0.01, from Jamaludin's η held above 320 Hz) and on the clamp
  being rigid.
- **For a fatigue count, use the top of the band (75 at 154 gr)**, or let STR-07 take the amplitude history.
- The peak is the robust figure. A softer real clamp would lower the peak at that node, so the peak is an upper
  estimate there.

**Dry fire is not per shot.**
- Past brace the bow runs on BAL-03's extrapolated poses, to β −3.8 mm. Audit BAL-03.1 checked them only to
  −1.6 mm.
- After the brace crossing the string re-draws the bow to **β 69 mm, near full draw**, with the nock 51 mm
  forward of brace.
- At 14.4 ms after release the state reaches cells where the wrap routine finds no tangent, and the run stops.
- Whether a real string gets that far is open. In the plan-view model nothing in front of the string stops it;
  in the CAD the rail front or the cams may be in its way (not checked).
- So the count, 26 in the first 7 ms after brace, is a lower bound. With 4 segments the run stays on computed
  geometry and rings down with 59 reversals.
- **The peak, 0.31 %, comes in the first few ms and is the usable figure.** Over every refinement it lies within
  −8 % / +0.4 % of the nominal.
- The dry-fire residual is step error: 16.5 mJ at dt 0.5 µs (under the 19.6 mJ guard), 1.1 / 1.8 mJ at 0.25 /
  0.125 µs, with the peak unchanged (0.308 / 0.307 / 0.307 %).
- At 16 segments the dry fire trips the residual guard 0.5 ms after brace (22.9 mJ). It gives a peak (0.28 %) and
  no count.

The static-shape runs (no modes) reverse by only 0.01 %. Their counts (6–133) are reversals above half of a
negligible peak and mean nothing.

## 8. Convergence (acceptance line 5)

All nominal. Study §4 (to BAL-03's end) and §5 (strain per shot).

| refined | 154 gr v m/s | 154 gr bolt / vibration / string KE J | dry fire at brace: vibration / string KE J |
|---|---|---|---|
| modes 2 / 4 / 8 | 57.739 / 57.738 / 57.736 | vib 0.0550 / 0.0553 / 0.0551 | 0.317 / 0.333 / 0.328 |
| elements 20 / 40 / 80 | 57.737 / 57.738 / 57.738 | vib 0.0557 / 0.0553 / 0.0552 | 0.334 / 0.333 / 0.333 |
| string segments 4 / 8 / 16 | 57.687 / 57.738 / 57.763 | strKE 0.814 / 0.781 / 0.793 | 6.81 / 6.56 / 6.44 |
| dt 0.5 / 0.25 / 0.125 µs | 57.7375 / 57.7376 / 57.7376 | bolt 16.6335 / 16.6336 / 16.6336 | 0.333 / 0.332 / 0.332 |

| strain per shot, refined (ring-down runs, `seg_hermite`) | 154 gr peak reversed % | 154 gr count | dry fire peak reversed % | dry fire count (lower bound) |
|---|---|---|---|---|
| modes 2 / 4 / 8 | 0.101 / 0.098 / 0.103 | 52 / 49 / 47 | 0.301 / 0.308 / 0.309 | 30 / 26 / 30 |
| elements 20 / 40 / 80 | 0.098 / 0.098 / 0.098 | 49 / 49 / 52 | 0.309 / 0.308 / 0.308 | 27 / 26 / 26 |
| string segments 4 / 8 / 16 | 0.107 / 0.098 / 0.103 | 75 / 49 / 40 | 0.298 / 0.308 / 0.283 | 59 (rung down) / 26 / 1* |
| dt 0.5 / 0.25 / 0.125 µs | 0.0980 / 0.0976 / 0.0976 | 49 / 55 / 66 | 0.308 / 0.307 / 0.307 | 26 / 26 / 26 |

Every 154 gr run rang down, with residual ≤ 0.9 mJ. The dry-fire runs stopped at the first extrapolated cell,
14.3–14.4 ms after release, except the 4-segment run (rang down) and the 16-segment run (\* residual guard,
0.5 ms after brace).

- **Speeds and energies converge.** The 154 gr speed drifts 0.13 % over the segment count and less than 0.01 %
  over the rest. The dry-fire string KE at brace drifts −5 % over the segment count, in one direction.
- **Energy closure.** To BAL-03's end the residual (energy plus every loss counted, against the start) is at most
  **4.4 mJ (0.022 % of E)** over every run, under BAL-03's 0.1 % of E. Partitions sum to E within 2.4 mJ. Test:
  `test_energy_closes_with_every_loss_on`. In the ring-down runs with the Hermite string grid (§7) the bolt runs
  close within 0.9 mJ to their end, 75–123 ms. The dry fire closes within 16.5 mJ at dt 0.5 µs and 1.1–1.8 mJ at
  the finer steps. With the original grid the bolt runs crept to the 19.6 mJ guard by 82–88 ms, and that creep
  did not shrink with dt (second submission).
- **Peak reversed strain converges**: 0.098–0.107 % at 154 gr, within ±0.4 % over dt; 0.28–0.31 % in dry fire.
  The count does not converge (above); use its band.
- **Run-maximum loads with the string distributed do not converge (audit BAL-11.1 F4).** Clamp at 154 gr: 4096 /
  7002 / 8863 N at 4 / 8 / 16 segments; dry-fire pin 3066 / 3254 / 5802 N; segments that cannot push (§9) leave
  this unchanged (154 gr clamp 4057 / 6978 / 8858 N). A plausible cause: the tip assembly and cam are slaved to β,
  so every axial wave of the string reaching the cam accelerates the whole bow at once, and the tip-inertia terms
  of BAL-03's load equations turn that into kilonewtons, where a real limb's compliance would filter it. This is
  not shown. **So BAL-11 could not determine the release-snap or stop loads with a distributed string. BAL-03's
  run maxima (154 gr: pin 1951 N, clamp 1411 N; dry fire: pin 2818 N, clamp 2036 N) are neither confirmed nor bounded by this task.** BAL-03 §4
  left the snap's softness to BAL-11. The question stays open for BAL-04 and fix list #14. Answering it needs the
  tip and cam freed from the static family (a 3-DOF tip per side). Not done here.
- **400 gr peaks with limb modes (observation 4, now refined).** Modes only, string lumped (study §8): Tp 460.1 /
  460.1 / 460.1 N, pin 812.7 / 811.9 / 810.2 N, Ts 540.8 / 540.5 / 539.9 N at 2 / 4 / 8 modes; unchanged at dt
  0.25 and 0.125 µs. Against BAL-03's Tp 435.6, pin 768.3, Ts 511.6 N: **+5.6 % on Tp and pin, +5.6 % on Ts**,
  converged. Clamp 590–593 N against 590.9 (no change). The heavy bolt's run maxima should carry that.

## 9. The segmented string pushes (audit BAL-11.1 F3)

The first submission said the differential segment spring was not clamped at zero and that the differential was
small. That was wrong. The bilateral chain goes into compression:

| all nominal | lowest segment tension to BAL-03's end | largest \|lowest segment tension\| while the mean tension is slack |
|---|---|---|
| 154 gr, 4 / 8 / 16 segments | −41.0 / −58.0 / −47.5 N | 41.0 / 58.0 / 47.5 N |
| 250 gr, 8 segments | **−628.5 N** | 392.4 N |
| 400 gr, 8 segments | −386.9 N | 235.0 N |
| dry fire, 4 / 8 / 16 segments | −7.1 / −15.4 / −22.4 N | 6.7 / 15.4 / 22.4 N |

For scale, the static string at the latch carries 260 N per half. A string cannot push. The new option
`seg_no_push` clips every segment tension at zero. The clip is not a potential force, so its work is integrated
and counted in the energy balance. The residual stays within 0.1 % of E (≤ 5.5 mJ; the clip's work is 0.6 mJ at
154 gr and −140 mJ at 250 gr). Effect:

| | as built (pushing) v / η | no-push v / η | change |
|---|---|---|---|
| 154 gr, 4 / 8 / 16 seg | 57.687 / 57.738 / 57.763 | 57.681 / 57.687 / 57.760 | −0.006 / −0.050 / −0.003 m/s |
| 154 gr η, 8 seg | 0.8501 | 0.8486 | −0.0015 |
| 250 gr, 8 seg | 47.177 / 0.9213 | 47.160 / 0.9207 | −0.0006 |
| 400 gr, 8 seg | 37.736 / 0.9432 | 37.756 / 0.9441 | +0.0009 |
| dry fire nock at brace, 8 seg | 95.76 | 95.72 | −0.04 m/s |
| 154 gr strain per shot (ring-down, third submission) | 0.098 %, 49 reversals | 0.101 %, 62 reversals | +3 %, +27 % |

**Bounded effect:** the push moves η by at most 0.002 at every bolt and the speeds by at most 0.09 %. It does not
change §5's gap. It moves the strain count by a quarter, which is folded into §7's bracket. The headline numbers
keep the bilateral chain, so that they stay comparable with the first submission. The no-push numbers are in
study §7.
