# BAL-04: after-shot loads on the STR-03 pick (cam D, 30 x 5 mm limbs), dry fire included

Frame B, N, mm, %. Everything is `simulated` on `assumed` inputs (E 35 GPa, EA 300 kN, bolt and bow masses of BAL-01,
damping, rail and axle friction, hysteresis of BAL-11). Nothing is measured.

Reproduce (about 4 min, 4 processes): `python -m px2_twin.sims.shot_dynamics.after_shot_pick out.json --workers 4`
(`px2_twin/sims/shot_dynamics/after_shot_pick.py`; raw results `docs/ballistics/after_shot_pick.json`).
It runs BAL-03's shot model (lumped string; loads to the end of the stop) and BAL-11's loss model (limb modes, 8 string
segments, axle friction, hysteresis; ring-down strain) on the pick's own family: draw_force with cam D passed as
`cam_polylines`, string on the CAD Load path (164.81 + 65.763 mm, length kink 3.5236), nock kink 1.25, start latched at
x -183.135 with **E = 15.068 J above brace** (nut-held, the pick's latched energy; family max 15.62 J).

## 1. Answer

- On the pick the 154 gr shot peaks at **Tp 679 N per string half, Ts 1311 N per cable, 1702 N on the cam axle, 1407 N
  tip-on-limb** (BAL-03 lumped model): 3.8 / 2.6 / 2.5 / 2.1 times the static full-draw values the parts were sized for.
  The "known peak" of **1151 N per half on today's build** (BAL-08, frozen preset, 19.57 J) falls to 679 N here: the pick
  stores 23 % less (15.07 J) and the cam D track loads the string differently. Heavier bolts cut it fast (§2).
- Who sees the half-string peak (679 N; 1151 N on today's build): the served string and its eyes, the cam's R4.0
  primary eye post and lug, the dead-end groove, and the nut/hook wrap. **They hold** for the 154 gr case (§3). Dry fire
  is the case that does not close (§3).
- **Limb strain after departure** never exceeds the full-draw strain: the largest strain of the same sign after
  departure is 0.30 % (154 gr), against 0.770 % at full draw. The **peak reversed strain is 0.049 / 0.042 / 0.019 % with
  a bolt (154 / 250 / 400 gr) and 0.147 % in dry fire**, 2 to 19 % of STR-05's fully reversed allowable of **0.78 %**
  (`assumed`, literature). It is a small ringing on top of the draw cycle (§4).
- **Open, not closed:** the string-distributed model (BAL-11) gives far higher run-maximum pin, clamp and cable loads
  (§2, last block) and BAL-11 already showed they do not converge with the segment count. They are listed as indications
  only; they are not loads. The dry-fire loads also swing 5x over the EA band. Neither is settled without a measured
  string EA and a 3-DOF tip model (BAL-11 §8).

## 2. Peak loads after departure, as ratio to the static value

Static values on the pick (draw_force, E 35): full draw Tp 179.8, Ts 501.5 N, axle resultant 680.0 N, tip clamp axial
663.8 N, strain 0.770 %. Rear stop (over-travel 1.8 mm): Tp 186.8, Ts 518.4, axle 703.8, clamp 688.7 N, strain 0.788 %.
Ratios are against full draw (against the rear stop they are 4 % lower). Loads per side; run maxima (the larger of the
stroke, including the release snap, and the stop peak); BAL-03 model, EA 300 kN, nominal.

| case | v m/s | Tp N/half (ratio) | Ts N/cable (ratio) | axle N (ratio) | tip clamp N (ratio) | peak at |
|---|---|---|---|---|---|---|
| 154 gr | 50.2 | **679.0 (3.78)** | 1310.9 (2.61) | 1702.0 (2.50) | 1407.1 (2.12) | stop, all four |
| 250 gr | 41.2 | 447.1 (2.49) | 869.2 (1.73) | 1128.6 (1.66) | 937.0 (1.41) | stop, all four |
| 400 gr | 33.3 | 270.2 (1.50) | 547.8 (1.09) | 713.1 (1.05) | 643.7 (0.97) | Tp, stop; Ts, axle, clamp: release snap |
| dry fire (nock stopped at brace) | 123.0 | 858.4 (4.77) | 1657.2 (3.30) | 2146.0 (3.16) | 1774.8 (2.67) | stop, all four |

(v is BAL-03's speed, no limb modes or losses, so 2 % above BAL-11's 49.25 / 40.27 / 32.64 m/s; the dry-fire "speed" is
the nock's at brace.) Energy residual <= 0.4 mJ with a bolt, against the 15 mJ tolerance (0.1 % of E).

**Sensitivity (EA, `assumed` 75-1200 kN, BAL-03 band; nominal 300 kN).** It moves the dry fire by more than 5 %, so
the band is carried:

| case | EA 75 kN | EA 300 kN | EA 1200 kN |
|---|---|---|---|
| 154 gr Tp / Ts / axle N | 500 / 985 / 1279 | 679 / 1311 / 1702 | 666 / 1281 / 1663 |
| dry fire Tp / Ts / axle N | 359 / 708 / 913 | 858 / 1657 / 2146 | **1929 / 3690 / 4785** |

With a bolt the loads are flat within 2 % from 300 kN up (a stiffer string only reaches the same stop); a soft string
(75 kN) lowers them by 26 %. Dry fire at EA 1200 kN is 11 x the static Tp. E (limb modulus 30-40 GPa, assumed): stored
energy and all static forces scale with E (STR-03); the family is solved at E 35 only, so the dynamic loads are not
rerun at E 30 / 40: scale them by about E/35 (linear, assumed), i.e. -14 % / +14 %. Time step: 154 gr
strain 0.048 % at 0.5 us against 0.049 % at 0.25 us (negligible); the dry-fire ring-down only holds at 0.25 us
and finer (0.5 us trips the energy guard at 6.7 ms, 22 mJ), so every ring-down run here uses 0.25 us.

**Indication only, not loads: BAL-11's string-distributed runs** (8 segments, limb modes, losses; dt 0.25 us):

| case | Tp | Ts | axle | clamp |
|---|---|---|---|---|
| 154 gr | 622 | 1735 | 7513 | 15499 |
| 250 gr | 399 | 4262 | 5779 | 10732 |
| 400 gr | 267 | 2506 | 3386 | 5966 |
| dry fire (runs on past brace) | 1663 | 3497 | 13133 | 26246 |

The axle and clamp peaks come in the first milliseconds, before the bow has moved, from the string waves reaching a cam
that is slaved to the family; BAL-11 §8 says they do not converge with the segment count (4 / 8 / 16 segments: clamp
4096 / 7002 / 8863 N at 154 gr on the frozen build) and calls the cause unproved. They are **not** a basis for sizing.
The string tension Tp at 154 and 400 gr agrees within 8 % with the lumped model, so Tp is the robust figure. Ts at 250
and 400 gr (4262 / 2506 N) is 5 x the lumped value and is the same unconverged effect. The pin and clamp loads of
BAL-03 (1702 / 1407 N at 154 gr) are likewise "neither confirmed nor bounded" (BAL-11 §8). **The honest statement
is a band: axle 1.7 kN (lumped) to something above 7 kN if the stiff-cam wave effect is real.** A 3-DOF tip model decides it.

## 3. Which parts see the peaks, and do they hold

Strength of each part is as found in STR-03 / STR-14 (hand formulas, linear scaling, `assumed`). The cord material is not
chosen (shot_energy.md: Dyneema-class, ~5 mm^2 of fibre assumed): a Dyneema-class cord of that area breaks at several
kN (literature class, ~12 kN fibre, half of it left at a tight bend, cad_grooves.md); that is `assumed` and needs the
string test Gabriel plans.

| part | sees | static / sized for | after-shot load | holds? |
|---|---|---|---|---|
| Primary string half, eyes, dead end | Tp | 180 N (232 N rear stop) | 679 N (154 gr); **1151 N on today's build**; 858 N dry fire (EA 300), 1929 N (EA 1200) | Yes at 154 gr: well under a Dyneema-class cord (assumed, several kN). Dry fire at EA 1200 kN is a third or more of the assumed cord strength: not shown safe |
| Cam R4.0 primary eye post and lug | Tp | 330.5 N: 65.4 MPa, 24 % of 276 MPa (STR-14) | 679 N: 134 MPa (49 %); 858 N: 170 MPa (62 %); 1151 N: 228 MPa (83 %); 1929 N: 382 MPa | **Holds** at 154 gr and at dry fire EA 300. **Fails dry fire at EA 1200 kN** (382 > 276). Scaled, linear |
| Cable, cam H1 boss (cable anchor) | Ts | checked at 745 N: 4.0 MPa bending | 1311 N: 7 MPa; dry fire 1657 N: 9 MPa; 3690 N: 20 MPa | Holds (hand formula) |
| **CableKnob post, screw, Tensioner slot and plate** | Ts | **not sized** (STR-03 §6: 501 N full draw, 640 N rear stop at E 40) | 1311 N at 154 gr (2.6 x static, 2.0 x the rear-stop value); about 1500 N at E 40; dry fire 1657-3690 N | **Not shown to hold.** It needs sizing for at least 1.5 kN, and for dry fire if dry fire is allowed |
| Cam axle (Ø6 pin) and its bores | axle | not checked in STR-03 | 1702 N (154 gr), 2146 N dry fire | Single-shear mean stress 60 / 76 MPa on the Ø6 pin (hand estimate): fine for steel, to be checked in the bore walls. The kN-scale band of §2 is open |
| Tip clamp on the limb | clamp | 664 N | 1407 N (154 gr), 1775 N dry fire | **Not checked.** It is the limb's tip, and STR-10 sized the root for 0.742 % at full draw; the tip clamp under 2.1 x its static load is for STR-08/a clamp check |
| Nut, hooks, latch | none after departure | - | - | unloaded after the shot (the string is off them) |
| Carriage pin, plates | none after departure | - | - | the loads act on the bow and the string, not on the carriage hooks |

Alternatives if a part does not hold (nothing is re-sized here): a heavier bolt (250 gr: Tp -34 %, axle -34 %; 400 gr:
-60 % / -58 %); a softer string (EA 75 kN: -26 % on 154 gr, -58 % in dry fire); and a dry-fire stop or a "no dry fire"
label, since dry fire is the case that is 2 to 4 x the 154 gr loads. Dry fire's worst case (EA 1200 kN, the stiffest
cord) is also where the eye post fails.

## 4. Fatigue summary: reversed limb strain per shot against STR-05's fully reversed allowable

Surface strain on the limb after departure (BAL-11 model, ring-down run until no node reversed by more than a quarter of
the running peak for 15 ms; dt 0.25 us; residual <= 2.2 mJ). "Reversed" = the opposite sign to the full-draw strain on
the same face. Allowable: **0.78 % fully reversed (R = -1) for 1e5 cycles, `assumed`, literature (STR-05)**; the full-draw
cycle itself is 0 to 0.770 % per shot (DESIGN_LOCK, factor 10 on life).

| case | peak reversed strain % | as fraction of full-draw strain | as fraction of 0.78 % | largest same-sign strain after departure % | range at the peak node % | reversals above half the peak, per shot | ringing over after |
|---|---|---|---|---|---|---|---|
| 154 gr | **0.049** | 6.4 % | **6.3 %** | 0.296 | 0.148 | 31 | last big one at 18.5 ms |
| 250 gr | 0.042 | 5.5 % | 5.4 % | 0.244 | 0.120 | 6 | 12.5 ms |
| 400 gr | 0.019 | 2.5 % | 2.4 % | 0.214 | 0.078 | 10 | 17.3 ms |
| dry fire | **0.147** | 19.1 % | **18.8 %** | 0.659 | 0.366 | 47 | 13.1 ms |

The peak sits at node 40, mid-limb (x 182 mm); the same-sign maximum is at the root. With a bolt the reversed strain is
at most 6.3 % of the allowable; dry fire is 18.8 %, still 5.3 x under. Per-cycle amplitude (half the range): 0.074 %
(154 gr) and 0.183 % (dry fire), 9.5 % and 23 % of 0.78 %.

Fatigue damage of the ringing, against the draw cycle's (1e-5 per shot at 1e5 life): counting every reversal above
half the peak at the full range of the peak node, with a strain-life exponent m of 3 to 5 (`assumed`; STR-05 gives
only the 1e5 point): **154 gr 2.6e-7 (m 3) to 4e-9 (m 5) per shot, 2.6 % to 0.04 % of the draw cycle's damage; dry
fire 6.1e-6 (m 3) to 3e-7 (m 5), 61 % to 3 % of one draw cycle's, per dry fire**. So the ringing is negligible with a
bolt and adds up to about one extra draw cycle per dry fire at the harshest assumption (m 3). Dry fire is not ruled on in DESIGN_LOCK; if it stays rare,
and one extra draw's worth per event does not touch the 1e5-shot life. The limb strain a dry fire adds is far under the
0.77 % rule.

## 5. Limits of this result

- Cam D's own mass and inertia are the frozen cam's (BAL-01's mass model); only the string track changed. A different
  cam mass moves the axle and clamp loads in proportion to the inertia terms.
- E 35 GPa only; the dynamic loads at E 30 / 40 are scaled, not rerun (the draw-force family is solved at E 35).
- The ring-down strain comes from BAL-11's modes: 4 limb modes, curvature under-reads the static strain by 6 %
  (BAL-11 §7); the reversed strain is barely affected. Counts drift with dt; the peaks do not.
- EA of the cord and the bolt-mass-to-load relation are `assumed` until the chronograph and string pull test of BAL-11 §6.

## Decisions

- **Which numbers are "the load".** Chose BAL-03's lumped-string run maxima as the nominal loads and BAL-11's
  string-distributed pin / clamp / cable peaks as indication only. Alternative: quote the larger. Why: BAL-11 shows the
  distributed peaks do not converge with the segment count; a non-converged number cannot size a part. Tp agrees
  between the two, so it is the one carried to the parts.
- **Ratio denominator.** Static full-draw value (the value the part was sized for in STR-03); the rear-stop ratios are
  4 % lower. Alternative: the rear stop. Why: the acceptance says "sized for".
- **dt 0.25 us for every ring-down run** (dry fire trips the energy guard at 0.5 us). No threshold changed; the guard
  stays at 0.1 % of E.
- **E 30 / 40 not rerun**: the family does not extend past 15.62 J (the model refuses energies outside it); scaled
  linearly and labelled.
- **Merge-suite failures in `tests/test_px2ops_identity.py` are environmental, not this branch.** The branch adds three
  files and touches neither `ops/` nor `tests/`. The 8 tests fail because the session sets
  `GIT_CONFIG_PARAMETERS='safe.bareRepository=explicit'`, so the test's `git rev-parse` inside the bare `origin.git`
  is refused. With that variable unset, all 21 tests pass on this branch. Nothing changed for it (tests and `ops/` are
  read-only).
