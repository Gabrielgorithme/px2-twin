# DRY-PAST: the dry fire past the brace crossing, on the bow's real past-brace geometry

Frame B, mm, N, MPa, ms. Twin build `p2_pick` (cam D drawn mass, 30 x 5 limbs, E 35 GPa), string EA 300 kN unless
stated. Every load is `simulated` on `assumed` inputs (masses, EA, damping, rail friction, limb E); the stress
coefficients are those of the audited sizing tasks named in each row. Nothing is measured. No CAD was changed.

## Plain summary (for Gabriel)

- The worry was that the dry-fire load found by TWIN-RING came from made-up geometry. The bow's real geometry just
  past brace has now been solved from the cam drawing data and the limb model. It differs a little from the guess,
  and nothing physical stops the bow earlier: no groove end, no cable running out, no part in the way. The string
  alone stops the limbs, about 0.2 ms after the string passes its rest position.
- The result stands: in a dry fire each string half sees about 1.7-1.8 kN, about 2x what the cams were sized for.
  It holds at your knob setting (b) and over the whole slot.
- At that load the cam's string post, its cable boss, the Tensioner wing, the limb clamp wall and the cable knob
  would bend permanently in one dry fire, even with the softest string considered. Below is the smallest change per
  part that would make it survive. They are recommendations only: nothing was changed.

## 1. Which geometry was extrapolated past brace, and where it comes from now

"Past brace" = the bow turned beyond its brace pose: the cam takes in more string than at brace (beta < 0, BAL-03's
coordinate). BAL-03's model (`model.Fields`, `model.build_wrap_table`) had, for beta < 0:

| item | before (TWIN-RING) | now (`shot_dynamics/past_brace.py`) |
|---|---|---|
| limb-tip / cam axle pose, cam angle, limb-tip angle | straight-line extrapolation in beta from the family's first points (audited to beta -1.6 mm only, BAL-03.1); stopped at -6 mm | **solved**: each pose is the brace of a primary string lengthened by dL (cable and knob unchanged), with draw_force's own equations: limb elastica (RK4 shooting, tip-grip offset), `_primary_wrap` / `_secondary_wrap` on cam D's tracks, cam moment and force balance, cable of fixed length to its knob. Placed on BAL-03's beta = Lp - L(nock at brace, pose) |
| static string tension Tp | linear with the slope of the first 3 mm of draw: 32 N at brace, **negative from beta -4.3 mm** (-12.5 N at -6) | solved: 32.0 N at brace, 26.0 N at -6.06, 19.4 at -12.2, zero at **-26.8 mm** (limbs free) |
| cable/string ratio Ts/Tp, string spring k | held at brace (2.53, 226 N/mm) | from the pose's lever arms: 2.39 and 248 N/mm at -6 |
| bow mass referred to beta mu | held at brace (46.6 g) | BAL-01's bodies on the solved poses (46.6 g at brace, 46.6 at -6) |
| lever arms, cable direction | held | from the poses |
| string paths on the cam grooves (stretch table) | `_primary_wrap` on the extrapolated poses | `_primary_wrap` on the solved poses, every cell computed (no filled cell) |
| cam rotation range | unbounded | cam D's groove data (cam_proposal.md section 3), below |

Pose check against the extrapolation (case a): axle within 0.016 mm and cam angle within 0.03 deg to beta -4.5 mm;
the extrapolation's error was in the forces (Tp, ratio), not the pose. The solved poses obey virtual work
(dU = 2 Tp dbeta to 1 %, test) and start on the family's brace to 1e-6 mm.

**Where the motion could physically end** (case a, solved poses; dL to 48 mm):

| possible stop | where it happens | reached by the dry fire (bow to beta -5.95, -6.3 at (b), -6.6 at C; nock 14.7-15.2 mm forward of brace)? |
|---|---|---|
| primary string fully wrapped (groove end 108.26 mm from its fixed point) | tangent point 93.87 mm at brace, 94.84 at -6.06, 104.1 at -51.8: never in range | no (13 mm of groove left) |
| cable fully unwound off the R11 circle (lead to the H1 boss takes over) | 8.26 mm wrapped at brace (= cam_proposal.md), 7.07 at -6.06, **0 at beta -37.7** | no |
| limbs free (static Tp and Ts reach zero, cable slack) | beta **-26.8 mm** | no |
| cam stop: cam against the tip assembly | the cam's layer (z 19.1-27.5) holds nothing of the tip assembly (ExtLimbClamps z 10.7-18.7 / 27.9-35.9, limbs and LimbClamps outside it; 12-04 mesh set): the cam turns freely; it turns 6.4-6.6 deg past brace here | no stop exists |
| limb or tip assembly against a static part | nothing static within 40 mm of the tip path or within 6 mm of the free limb span (12-04 meshes, bbox check) | no |
| string against the BoltGuide (string bottom z 24.0) | the guide's side walls (abs y 1.78-3.40) stay below z 24.0 up to x -27.8 and ramp up to 25.34 at x -16 | the string centre reaches x -27.95 at its turning point, at the foot of the ramp, at almost zero speed: **near contact, not a stop** |

No SolidWorks pose was needed. The motion ends when the string stops the bow (first stop of limbs and cams).

## 2. The dry fire re-run (BAL-03's equations; BAL-11's module agrees)

`docs/twin/DRY-PAST/dry_past_study.py` -> `dry_past.json` (3.5 min). Model: BAL-03 (`model.simulate`,
`dry_fire_past_brace`), run to the bow's first stop, on the solved fields. BAL-11's `losses.simulate_losses` with
every term off (TWIN-RING's route) on the same fields: Tp 1790.83 / Ts 3208.33 N, identical; no table exit, no
uncomputed cell, residual 0.10 mJ (tolerance 15 mJ).

| EA 300 kN | (a) twin build, knob B(-188.19, 27.68) | **(b) your setting B(-190.50, 38.50)** | C, (c) end of the slot |
|---|---|---|---|
| E above brace | 15.07 J | 15.82 J | 16.17 J |
| at the brace crossing Tp / Ts | 913 / 1737 | 889 / 1825 | 858 / 1828 |
| **peak Tp** (when; where) | **1791 N** at 6.556 ms | **1757 N** at 6.699 ms | **1705 N** at 6.792 ms |
| **peak Ts** | **3208 N** at 6.552 ms | **3443 N** at 6.696 ms | **3487 N** at 6.789 ms |
| place of the peaks | nock 14.7 mm forward of brace (x -27.95), bow at beta -5.66, cam turned 6.6 deg past brace, axle (-71.13, 127.90) | nock 15.0 mm forward (x -27.34), beta -5.93, cam +6.45 deg, axle (-71.92, 130.77) | nock 15.2 mm forward (x -27.14), beta -6.13, cam +6.40 deg, axle (-72.37, 132.38) |
| axle pin / tip on limb | 4324 / 3510 | 4505 / 3789 | 4501 / 3851 |
| bow's first stop (beta min) | -5.95 | -6.32 | -6.62 |
| the linear extrapolation, same case: Tp / Ts | 1676 / 3303 (TWIN-RING) | 1663 / 3501 | 1623 / 3529 |

All peaks are in the string stop, 0.18-0.19 ms after the crossing, while nock and bow are both still moving forward.
The tip load on the limb end stays a push after the crossing (-1.8 to -3.7 kN along the limb): no reversal, so
TIP-PIN's cross pin is not loaded by it.

**Sensitivity (case a, each once).** Seam width at brace 0.5 / 1 / 2 mm: Tp 1790.9 / 1790.8 / 1790.7. mu held at its
brace value: 1787.4 (-0.2 %). Time step 0.25 us: 1790.83. Stretch-table reach (s -40 vs -120 mm): peaks identical.
All negligible, checked. String EA (assumed band), case (b): 75 kN Tp 890 / Ts 1661; 150: 1201 / 2304;
300: 1757 / 3443; 600: 2539 / 5055; 1200: 3616 / 7284. At EA 75 the peak is the first string stop at 7.28 ms
(nock 23 mm behind brace on the rebound, bow at -11.5, inside the solved poses).

Left out: limb modes, distributed string mass, hysteresis, axle friction (BAL-11 terms). BAL-04 found the
distributed-string dry-fire load does not converge with segment count; TWIN-RING's 1663 N with it is consistent.

## 3. Margins on the load path (EA 300 kN, E 35)

Stress = (MPa per N from the latest audited sizing of that part) x peak load; margin = allowable / stress. Cam rows:
CAD-A's R0.2 FE (`docs/as_size/cam_*_fe_r02.json`, finest mesh); Tensioner: TENS-ROOT2 (7075, new part);
CableKnob lip: AS-SIZE-FE (115 MPa per kN of cable + 33 per kN of M6 preload); LimbClamp: AS-SIZE-FE; the rest
AS-SIZE section 2. Linear scaling with the load (assumed; for contact rows conservative).

| part | (a) | **(b)** | C | needs its own check? |
|---|---|---|---|---|
| Cam primary post R4.0, root R0.2 | **0.47** | **0.47** | **0.49** | yes (FE on the resize) |
| Cam post lug and pillar | **0.63** | **0.64** | **0.66** | yes |
| Cam post groove | 1.02 | 1.04 | 1.07 | |
| Cam H1 boss root R0.2 | **0.53** | **0.49** | **0.49** | yes |
| Cam primary lobe next to H1 | **0.71** | **0.66** | **0.65** | yes |
| Cam H1 cable groove / hole wall | 1.64 / 1.83 | 1.53 / 1.71 | 1.51 / 1.69 | |
| Tensioner 7075 wing / root, knob at (b) | **0.83** / 1.15 | **0.78** / 1.07 | **0.77** / 1.06 | yes |
| Tensioner wing / root, knob at C | 0.65 / 0.74 | 0.61 / 0.69 | **0.60 / 0.68** | yes |
| Tensioner wing, knob 2 mm down the leg | 0.65 | 0.60 | **0.59** | yes |
| Tensioner slot-end bearing | 3.19 | 2.97 | 2.93 | |
| CableKnob 6061 lip (cable alone, no preload) | **0.75** | **0.70** | **0.69** | |
| CableKnob 7075 lip + 5 kN M6 preload | **0.94** | **0.90** | **0.89** | |
| M6x16 at the knob | not scaled: preload + bending, AS-SIZE-FE hand check 1.07-1.31 at 1.83 kN; at 3.4 kN it fails by that check's trend | | | yes |
| Cables (7200 N, assumed) / primary eye (6000 N) | 2.24 / 3.35 | 2.09 / 3.42 | 2.07 / 3.52 | |
| 6x25 hardened axle pin | 1.96 | 1.88 | 1.88 | |
| Cam bore sleeve / shear-out / 1.0 wall / CuSn8 sleeve | 7.8 / 5.1 / 2.45 / 1.84 | 7.5 / 4.9 / 2.35 / 1.76 | 7.5 / 4.9 / 2.35 / 1.77 | |
| LimbClamp axle half-bore bearing (6061 allowable) | 1.54 | 1.48 | 1.48 | |
| LimbClamp 7075 wall 3.0, blind-end corner | **0.82** | **0.76** | **0.75** | yes |
| same, load on half the width | **0.63** | **0.58** | **0.57** | yes |
| LimbClamp R1.5 exit edge | 1.86 | 1.73 | 1.70 | |

**Dry-fire capability (no yield), log-linear in EA as AS-SIZE:** the post root yields at every EA of the band, even
75 kN (Tp 890-919 N against its 834 N first-yield load); the H1 boss root up to 92 kN (a) / 79 kN (b) / below 75 at C.
TENS-OPT's 271 kN (b) / 266 kN (c), judged at the brace crossing, do not hold.

## 4. Verdict on the 1.95x

**It holds.** On the solved geometry, against the dry-fire sizing loads (AS-SIZE / BAL-04: Tp 858 N, Ts 1657 N):
Tp is 2.09x (a) / 2.05x (b) / 1.99x (C), Ts 1.94x / 2.08x / 2.10x. The solved geometry moved Tp up 5-7 % and Ts
down 1-3 % against TWIN-RING's extrapolation. The cause is physical: at the crossing the bow (limbs, cams) carries
about 14 J of kinetic energy and only the string stops it; the past-brace bow still holds 0.9 J and keeps pulling.

## 5. Smallest resize per failing part (recommendation, no CAD change)

Target: no yield in one dry fire at EA 300 kN over the whole slot (worst of (b)..C), each part's function kept
(rule 8a). Factor k = 1 / worst margin. Sizes by the scaling law of the governing stress; each needs its own FE.

| part | k | smallest resize |
|---|---|---|
| Cam primary post (solid, R0.2 root) | 2.11 | post pitch R4.0 -> **R5.2** solid (root bending ~ 1/r^3), lug and pillar grown in proportion (k 1.56 -> x1.16 section); new primary eye on R5.2 (string maker). Keeps the solid post (DESIGN_LOCK 2) and the H1 fixture hole |
| Cam H1 boss root (R0.2) | 2.05 | boss root section modulus x2.05: root linear size x1.27 (larger root fillet first, then a boss web toward the lobe), Ø6.97 hole and R8 pitch kept |
| Cam primary lobe at H1 | 1.54 | lobe x1.24 thicker locally at the boss root (bending ~ 1/t^2) |
| Tensioner wing (7075) | 1.69 | wing plate x1.30 thicker at the take-up leg end (or limit the knob to the (b) end of the slot: k 1.31, x1.14) |
| Tensioner root | 1.46 at C | N4 root section x1.21 (only needed if the knob goes past (b): at (b) margin 1.07) |
| CableKnob | 1.12 (7075, 5 kN) | **7075 knob, M6 tightened to 3 kN** (inside AS-SIZE-FE's 3-5 kN): 115 x 3.49 + 99 = 500 MPa, margin 1.01 at C; M6 to be re-checked at 3 kN |
| LimbClamp wall (7075) | 1.75 (half width) / 1.34 | wall 3.0 -> **4.0 mm** (plate bending ~ 1/t^2; 3.5 if the full-width load case is accepted) |

These are large changes for one accidental dry fire. A different physical fix that shrinks all of them, a stop that
takes the bow's energy past brace, is listed as an idea, not acted on.

## 6. Files

- `px2_twin/sims/shot_dynamics/past_brace.py` (new): `solve_past_brace`, `past_wrap_table`, `fields_past_brace`.
  Nothing existing changed; BAL-03 and the twin are unchanged by default.
- `px2_twin/sims/shot_dynamics/test_past_brace.py` (new, 4 tests).
- `docs/twin/DRY-PAST/dry_past_study.py`, `dry_past.json` (poses, linear vs solved, runs, places, margins, capability,
  sensitivity).

## Decisions

1. **Past-brace poses = braces of a longer primary string**, solved with draw_force's equations. Alternatives: a
   SolidWorks pose sweep (not needed: the cam tracks, the cable and the limb model fully define the 1-DOF bow), or a
   higher-order extrapolation (still a guess). Chosen because it is the same static-shape assumption the family uses
   before brace, and it checks itself (virtual work to 1 %, exact at brace).
2. **beta = Lp - L(nock at brace, pose)**, so delta(beta, 0) = -beta as the model's coordinate requires. Alternative:
   dL itself (differs by 1-2 %; would break the bow potential's consistency).
3. **Seam at brace blended over 1 mm** (mu and pose derivatives). The family's one-sided fit at brace carries a
   sqrt(beta) term the past side does not; an unblended 1 % step in mu gave a 10 kN fictitious spike. Width checked
   0.5 / 2 mm: under 0.01 %.
4. **BAL-03's `simulate` as the main run, BAL-11's module (terms off) as the cross-check**: the main `losses.py` has
   no history for the peak's place; both give the same peaks to 0.01 N. TWIN-RING's losses changes are not merged
   and were not needed.
5. **Cases (a), (b) and C**: (a) to compare with TWIN-RING, (b) because it is your setting and in the CAD (CAD-A3),
   C as the slot's worst end. The twin build itself still sits at (a); not changed here.
6. **Margins from each part's latest audited coefficient** (CAD-A R0.2 cam FE, TENS-ROOT2 Tensioner, AS-SIZE-FE knob
   and clamp), not AS-SIZE's first rows as TWIN-RING used: those were superseded.
7. **No resize applied**: recommendations only, as the task says; whether a sensible size allows a dry fire at
   these loads (DESIGN_LOCK 2) is for Gabriel and the coordinator.
