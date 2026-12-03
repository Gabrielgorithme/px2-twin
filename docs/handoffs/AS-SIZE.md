# AS-SIZE: after-shot and dry-fire sizing of the parts nobody sized

Frame B units (mm, N, MPa). Loads are BAL-04's (`simulated`, E 35 GPa, string EA 300 kN nominal for the shots); the
dry-fire band is EA 75 / 300 / 1200 kN. Methods, boundary conditions and material allowables are `assumed`. Nothing here
is `measured`.

Files: `docs/as_size/hand_checks.py` → `hand_checks.json` (hand rows, the tip-clamp plate FE, the 10⁵-shot check);
`docs/as_size/cam_post_fe.py` → `cam_post_fe.json` (decided lug) and `cam_post_fe_proposal.json` (proposal lug);
`docs/as_size/cam_h1_fe.py` → `cam_h1_fe.json`; `docs/as_size/fe3d.py` (gmsh → the repo's TET10 solver). The cam
FE peaks are mesh-converged (three meshes, h 0.3 / 0.2 / 0.15: root 557.1 / 555.9 / 557.4 MPa per kN; H1 two meshes,
270.4 / 268.4). The tip-clamp slot wall uses the clamped-edge plate bending stress 6m/t², m from the reaction
moments of the held edges (`docs/as_size/clamp_plate_fe.py` → `clamp_plate_fe.json`): it converges (wall 2.0:
0.669 / 0.589 / 0.593 MPa per N of exit force over three graded meshes; wall 3.0: 0.260 / 0.233 / 0.231), while the
surface von Mises on the fully fixed solid edge is singular and keeps growing (wall 2.0: 0.68 / 0.80 / 0.90), so it
is not used. Scratch files of the previous session are in `docs/as_size/_archive/`.

## 1. Result in one paragraph

Every part takes the three normal shots with a margin of at least 1.3 on yield and at least 1.69 on a 10⁵-shot
fatigue check, once two things change: the **cam lug** is re-laid (lower edge at −2.5°, full depth) and the **tip
clamp** goes to **7075-T6 with a 3.0 mm wall** (as drawn, 6061-T6 with a 2.0 wall, it holds a 154 gr shot at a
margin of only 1.08, 0.94 at E 40, fails the 10⁵-shot check at 0.60 and yields in dry fire above EA 210 kN). In dry fire, PX2 survives with no yield up to a string EA of about
**320 kN** (`simulated`, assumed model); the limit is the root of the solid R4.0 primary post (R0.25 root, the largest
radius the cord eye clears). Every other part reaches at least EA 350 kN, most of them EA 1200 kN. At EA 1200 kN the
cam's post root (1075 MPa), groove (532) and lug (830), and the H1 boss root (990), are above 7075's 503 MPa: no
sensible size inside the validated cam layout fixes that. So the bench test that matters is the **string's EA**.

## 2. Table (margin = allowable / value; ✔ pass, ✘ fail)

Values are "stress MPa / margin". Allowables: yield (7075-T6 503, 6061-T6 276, shear yield 0.577 × these), the
screw and pin yields, and the assumed cord break. "Largest EA" = the stiffest dry fire the part takes with no yield
(log-linear between BAL-04's band points, assumed).

| part, check | load | 154 gr | 250 gr | 400 gr | dry fire EA 300 | dry fire EA 1200 | allowable | largest EA (kN) | tag |
|---|---|---|---|---|---|---|---|---|---|
| **Cam primary post R4.0, as decided** (lug edge −2.5°, lug to −4.2, root R0.25): post root | Tp 679 / 447 / 270 / 858 / 1929 N | 378 / 1.33 ✔ | 249 / 2.02 ✔ | 151 / 3.34 ✔ | 478 / 1.05 ✔ | 1075 / 0.47 ✘ | 503 | **320** (Tp 902 N) | simulated (FE, assumed model) |
| same, groove (its Kt included, bottom R2.5) | Tp | 187 / 2.69 ✔ | 123 / 4.08 | 74 / 6.75 | 237 / 2.13 ✔ | 532 / 0.95 ✘ | 503 | 1050 | simulated |
| same, lug and pillar (R1.5 lug fillet, neck) | Tp | 292 / 1.72 ✔ | 192 / 2.62 | 116 / 4.33 | 369 / 1.36 ✔ | 830 / 0.61 ✘ | 503 | 450 | simulated |
| Cam primary post, **proposal lug** (edge 3.06°, lug to −4.0): post root | Tp | 415 / 1.21 ✔ | 273 / 1.84 | 165 / 3.05 | 525 / 0.96 ✘ | 1179 / 0.43 ✘ | 503 | 270 | simulated |
| **Cam H1 boss R8, Ø6.97 hole kept**: boss root (R0.25) | Ts 1311 / 869 / 548 / 1657 / 3690 N | 352 / 1.43 ✔ | 233 / 2.16 | 147 / 3.42 | 445 / 1.13 ✔ | 990 / 0.51 ✘ | 503 | 350 | simulated |
| same, cable groove | Ts | 127 / 3.97 | 84 / 5.98 | 53 / 9.49 | 160 / 3.14 | 357 / 1.41 ✔ | 503 | 1200 | simulated |
| same, Ø6.97 hole wall | Ts | 112 / 4.49 | 74 / 6.77 | 47 / 10.74 | 142 / 3.55 | 316 / 1.59 ✔ | 503 | 1200 | simulated |
| same, primary lobe at the boss root | Ts | 257 / 1.96 | 170 / 2.95 | 107 / 4.68 | 325 / 1.55 ✔ | 724 / 0.70 ✘ | 503 | 560 | simulated |
| Cam bore Ø10 (7075-T6): sleeve bearing, 10 × 8.4, cos peak | axle 1702 / 1129 / 713 / 2146 / 4785 N | 26 / 19.5 | 17 / 29.4 | 11 / 46.5 | 32 / 15.5 | 72 / 6.94 ✔ | 503 | 1200 | hand |
| Cam bore Ø10: shear-out, wall 4.5 (R5 to the R9.5 groove bottom) × 8.4 | axle | 22 / 12.9 | 15 / 19.4 | 9 / 30.8 | 28 / 10.2 | 63 / 4.59 ✔ | 290 | 1200 | hand |
| Cam bore Ø10: 1.0 wall behind the R7.5 hub groove (upper bound; cam_proposal removes that groove) | axle | 81 / 6.24 | 54 / 9.41 | 34 / 14.9 | 102 / 4.95 | 227 / 2.22 ✔ | 503 | 1200 | hand |
| Bore sleeve 6/10 × 8.4, CuSn8 (Rp0.2 ≈ 200, assumed): pin bearing | axle | 43 / 4.65 | 28 / 7.01 | 18 / 11.1 | 54 / 3.69 | 121 / 1.65 ✔ | 200 | 1200 | hand |
| same, sintered bronze (≈ 100, assumed) | axle | 43 / 2.33 | 28 / 3.51 | 18 / 5.55 | 54 / 1.84 | 121 / 0.83 ✘ | 100 | 780 | hand |
| 6 × 25 axle pin, CAD "alloy steel" (620): bending, span 17.2 | axle | 261 / 2.38 | 173 / 3.59 | 109 / 5.68 | 329 / 1.89 | 733 / 0.85 ✘ | 620 | 810 | hand |
| same, hardened dowel ISO 8734 (≈ 1300) | axle | 261 / 4.98 | 173 / 7.52 | 109 / 11.9 | 329 / 3.95 | 733 / 1.77 ✔ | 1300 | 1200 | hand |
| LimbClamp axle half-bore (6061-T6): bearing F/2 on 6.05 × 8, × 2 edge | axle | 70 / 3.92 | 47 / 5.92 | 30 / 9.37 | 89 / 3.11 | 198 / 1.40 ✔ | 276 | 1200 | hand |
| CableKnob (6061-T6): cable on the groove, p = 2T/(D d) | Ts | 58 / 4.74 | 39 / 7.14 | 24 / 11.3 | 74 / 3.75 | 164 / 1.68 ✔ | 276 | 1200 | hand |
| CableKnob: countersink on the M6 head (35.2 mm², 45° cone, cos peak) | Ts | 67 / 4.12 | 44 / 6.21 | 28 / 9.85 | 85 / 3.26 | 189 / 1.46 ✔ | 276 | 1200 | hand |
| M6 × 16 countersunk 10.9: shear on the minor dia at the ear face, 4/3 peak (clamped) | Ts | 98 / 5.55 | 65 / 8.37 | 41 / 13.3 | 124 / 4.39 | 275 / 1.97 ✔ | 542 | 1200 | hand |
| same, upper bound with no preload: cantilever 2.5 from the ear face, von Mises | Ts | 350 / 2.68 | 232 / 4.04 | 146 / 6.42 | 443 / 2.12 | 987 / 0.95 ✘ | 940 | 1070 | hand |
| Tensioner (6061-T6 as drawn): slot-end bearing of the M6 shank, 6 × 5.1, × 1.5 | Ts | 64 / 4.30 | 43 / 6.48 | 27 / 10.3 | 81 / 3.40 | 181 / 1.53 ✔ | 276 | 1200 | hand |
| Tensioner (6061-T6): ligament shear-out 2 × 4.1 × 4.40 | Ts | 36 / 4.38 | 24 / 6.61 | 15 / 10.5 | 46 / 3.47 | 102 / 1.56 ✔ | 159 | 1200 | hand |
| Tensioner (6061-T6): ear root 15.2 × 5.1, bending + in-plane + torsion, von Mises | Ts | 123 / 2.25 | 81 / 3.39 | 51 / 5.38 | 155 / 1.78 ✔ | 346 / 0.80 ✘ | 276 | 720 | hand |
| **LimbClamp 7075-T6, wall 3.0** (decided): tension-side slot wall, clamped-edge plate bending 6m/t² (mesh-converged) | clamp 1407 / 937 / 644 / 1775 / 3938 N | 99 / 5.06 ✔ | 66 / 7.60 | 46 / 11.1 | 125 / 4.01 ✔ | 278 / 1.81 ✔ | 503 | 1200 | simulated (assumed model) |
| LimbClamp 6061-T6, wall 2.0 **as drawn**: same | clamp | 256 / 1.08 ✔ (0.94 at E 40) | 170 / 1.62 | 117 / 2.36 | 322 / 0.86 ✘ | 715 / 0.39 ✘ | 276 | 210 | simulated |
| LimbClamp 7075-T6, wall 2.0 (material only) | clamp | 256 / 1.97 ✔ | 170 / 2.96 | 117 / 4.30 | 322 / 1.56 ✔ | 715 / 0.70 ✘ | 503 | 570 | simulated |
| LimbClamp 6061-T6, wall 3.0 / 3.5 (3.5: two meshes, 10 % apart) | clamp | 99 / 2.78, 70 / 3.95 | – | – | 125 / 2.20, 88 / 3.13 | 278 / 0.99 ✘, 196 / 1.41 ✔ | 276 | 1180 / 1200 | simulated |
| LimbClamp 7075-T6: R1.5 exit edge, line contact (STR-08 method) | clamp | 203 / 4.14 | 166 / 5.07 | 137 / 6.12 | 228 / 3.68 | 340 / 2.47 ✔ | 840 (1.67 sy) | 1200 | hand |
| LimbClamp: blind-slot end wall T3 bending (STR-08 coefficient) | clamp | 6 / 50 | 4 / 76 | 2 / 110 | 7 / 40 | 15 / 18 ✔ | 276 | 1200 | hand |
| Limb end face on T3: bearing 100 mm² | clamp | 5 / 57 | 3 / 86 | 2 / 125 | 6 / 45 | 14 / 20 ✔ | 276 | 1200 | hand |
| Primary string half (served eye on R4.0): tension vs 6000 N at the eye | Tp | 679 / 8.84 | 447 / 13.4 | 270 / 22.2 | 858 / 6.99 | 1929 / 3.11 ✔ | 6000 N | 1200 | assumed |
| Cable (eyes on R8 and R7.5): tension vs 7200 N at the eye | Ts | 1311 / 5.49 | 869 / 8.28 | 548 / 13.1 | 1657 / 4.34 | 3690 / 1.95 ✔ | 7200 N | 1200 | assumed |

Loads in the "load" column are, in order, 154 gr / 250 gr / 400 gr / dry fire EA 300 / EA 1200 (BAL-04,
`simulated`). At E 40 (×40/35, assumed as BAL-04 does) the EA 300 margins drop by 12.5 %: the decided cam root
goes to 0.92 at EA 300 / E 40, i.e. the E 40 dry-fire limit is about EA 270 (`hand_checks.json`, `margin_E40`).

### 2.1 Normal shots repeated (10⁵ shots at the 154 gr peak, R 0, Goodman)

The shots repeat, so the governing points are also checked for fatigue on the largest tensile principal stress (the FE
peaks include the notch). S-N at 10⁵, fully reversed, unnotched, all `assumed` handbook values rounded down: 7075-T6
240, 6061-T6 130, CAD alloy steel 330 MPa. Values from `hand_checks.json` → `fatigue_154gr`.

| part, point | σ max at 154 gr (MPa) | equivalent reversed (MPa) | S at 10⁵ (MPa) | margin | tag |
|---|---|---|---|---|---|
| Cam primary post (decided): post root | 172.2 | 101.3 | 240 | 2.37 ✔ | simulated, S-N assumed |
| same: groove / lug and pillar | 114.3 / 129.0 | 63.5 / 72.7 | 240 | 3.78 / 3.30 ✔ | simulated, S-N assumed |
| Cam H1 boss: boss root / lobe / hole wall / groove | 100.2 / 142.1 / 55.5 / 50.7 | 54.9 / 81.1 / 29.2 / 26.5 | 240 | 4.37 / 2.96 / 8.23 / 9.06 ✔ | simulated, S-N assumed |
| LimbClamp 7075-T6, wall 3.0 (decided) | 99.4 | 54.4 | 240 | 4.41 ✔ | simulated, S-N assumed |
| LimbClamp 7075-T6, wall 2.0 (not chosen) | 255.6 | 164.5 | 240 | 1.46 ✔ | simulated, S-N assumed |
| LimbClamp 6061-T6, wall 2.0 (as drawn) / wall 3.0 | 255.6 / 99.4 | 217.5 / 59.2 | 130 | 0.60 ✘ / 2.20 ✔ | hand from the simulated σ, S-N assumed |
| Tensioner ear root, 6061-T6 | 123.0 | 76.7 | 130 | 1.69 ✔ | hand, S-N assumed |
| 6 × 25 axle pin, CAD alloy steel | 261.0 | 159.4 | 330 | 2.07 ✔ | hand, S-N assumed |

## 3. Geometry changes

### 3.1 CAD-A: cam, primary post lug (cable layer), LeftCam and its mirror

Cam frame (LeftCam x-y, origin on the axle, z_part as in `docs/strings/cam_proposal.md` §"The primary's end-eye
post", case D). Only the lug's **lower edge and its fillet** move, and the lug goes to the cam's bottom face; the post,
its eye, the groove, the upper edge and everything on the primary layer stay as proposed.

| element | proposal (cam_proposal.md) | **decided (AS-SIZE)** |
|---|---|---|
| lower edge (line), tangent to the R11 disc | (10.9843, 0.5868) → (10.8562, 2.9839), at 3.06° | **(10.9895, −0.4798) → (11.1469, 3.1251), at −2.50°** |
| fillet (arc R1.5, concave, tangent to the edge and to the R4.0 pillar) | centre (12.3541, 3.0640), 183.06° → 87.64° | **centre (12.6455, 3.0597), 177.50° → 90.68°, ends at (12.6277, 4.5596)** |
| pillar arc R4.0 about (12.5805, 8.5594), CCW | from the fillet end to (12.1041, 12.5309) | **from (12.6277, 4.5596) to (12.1041, 12.5309)** |
| upper edge (line) | (12.1041, 12.5309) → (−1.3102, 10.9217) | unchanged |
| lug, pillar and disc depth | z_part −4.0 … +0.3 | **z_part −4.2 (the cam's bottom face) … +0.3** |
| post root (lug top face z 0.3 to the R4.0 post) | sharp | **R0.25 all round** (the largest the Ø3 eye clears: 0.05 mm left where the cord wraps) |
| post | R4.0 solid, groove 3.0 × 1.5 (bottom R2.5) at z 0.6 … 3.6 | unchanged, **solid** (DESIGN_LOCK §2) |

Clearance of the moved lower edge to the last free cable at the disc: R(1 − cos 42.94°) − 1.5 = **1.45 mm** (`hand`,
from the band's last leaving angle −40.44°), against the 1.0 mm check (`FREE_SPAN_CLEAR_MIN`); the proposal laid
it out for 1.5. It is 12.5° past the cable groove end (proposal 18.2°). CAD-A re-runs the cam_report lug check once
the sketch is cut.

**H1 boss:** no change. The Ø6.97 through hole stays (machining fixture); its root to the lobe gets **R0.25** (the
largest the cable eye clears, as on the primary post; `cam_h1_fe.py`). **Bearing bore:** stays **Ø10**, sleeve
6/10 × 8.4; walls 4.5 mm to the R9.5 cable groove bottom (and 1.0 mm behind the R7.5 hub groove if CAD-A keeps it):
all pass at EA 1200. **Material 7075-T6** (DESIGN_LOCK §2).

### 3.2 CAD-A: CableKnob and Tensioner

No geometry change. CableKnob, its M6 × 16 countersunk screw (property class **10.9**, tightened so the joint stays
clamped: the no-preload upper bound is the only row under 1 at EA 1200) and the Tensioner in 6061-T6 as drawn pass the
shots and dry fire to EA 720 kN (Tensioner ear root), above the cam's 320.

### 3.3 Purchased parts (BOM note for CAD-A)

- Axle pin 6 × 25: the CAD's generic alloy steel takes EA 810; a **hardened dowel ISO 8734 (m6)** takes EA 1200 at no
  cost in geometry. Either passes everything the cam can take; the dowel is recommended (it is the standard part).
- Bore sleeve 6/10 × 8.4: **CuSn8** (or CuAl10Ni5Fe4). Not sintered bronze (EA 780 limit, and it is the weakest of
  the three).

### 3.4 CAD-B: LimbClamp (both tip clamps), wall 3.0 and 7075-T6

As drawn (6061-T6, `D3@Sketch1@LimbClamp` wall 2.0) the tension-side slot wall carries 256 MPa at a 154 gr shot
(clamped-edge bending, mesh-converged; margin 1.08 on 276, 0.94 at E 40), fails the 10⁵-shot check (0.60) and yields
in dry fire above EA 210 kN. Changes:

- **Material: 7075-T6.**
- **`D3@Sketch1@LimbClamp`: 2.0 → 3.0.** The slot stays as STR-08 set it (5.0 nominal with its fit clearance, blind,
  17.0 grip, end wall T3 3.0, R1.5 on both exit edges): only the wall's **outer face** moves 1.0 mm outward, to
  m = +5.5 from the slot centre plane (was +4.5), over the wall's full length (a −20 … 0) and width. The R1.5 exit
  round-over and the outer 0.5 chamfer follow the new face.
- Room, checked on the CAD export `data/cad_exports/2026-11-30_v1` (Load and Preload poses, both LimbClamps): beyond
  that face, inside the clamp's outline, there are only the two **M4 washers and nuts** of the wall screws. The cam
  sits beside the clamp's end (0.4 mm gap in w) and does not overlap the wall in w, so it is not affected.
- **The two wall screws M4 × 12 → M4 × 16** (the nut moves out 1.0 mm; today's M4 × 12 already ends at m +7.5, inside
  the nut).

## 4. Bench tests for Gabriel

1. **String EA (the one that decides the dry fire).** Pull a finished string half (the real cord, served, with its
   eyes) on a hanging-weight or a luggage-scale rig: load from 50 N to 600 N in steps and read the stretch over a
   known length (say 150 mm) with a caliper. EA = ΔF × L / ΔL. If EA ≤ 320 kN, PX2 survives a dry fire with no
   yield (`simulated`); between 320 and about 450 kN the primary post root yields locally (no fracture expected,
   but the post should be checked); above that, the cam lug and the H1 boss root follow. BAL-04 assumed 300 kN.
2. **Cord break (optional).** The string rows assume 6000 N at the primary eye and 7200 N at the cable eyes (a
   Dyneema-class cord with about 12 kN of fibre strength, half to 0.6 of it left at the eyes). Buy cord whose
   catalogue break is at least 12 kN for the fibre bundle used, or pull one eye to failure.

## Decisions

1. **Cam lug: lower edge to −2.5° and full depth to −4.2** (CAD-A). The proposal's lug fails the nominal dry fire
   (EA 300: root 525 MPa > 503). Alternatives: a larger post (R4.25; reopens the validated eye and string layout,
   STR-14), a larger root fillet (blocked by the cord: 0.05 mm left at R0.25 where it wraps; a variable fillet off
   the wrap would not build in the mesher and would be a hard CAD feature), a "no dry fire" label (against Gabriel's
   goal). The lug change touches nothing else: it costs 0.05 mm of the 1.5 mm layout clearance to the free cable
   (1.45 left, 1.0 required) and brings the root to 478 MPa at EA 300 (margin 1.05).
2. **Dry-fire capability stated as EA 320 kN (not 1200).** Reaching EA 1200 needs the primary post root, groove and
   lug and the H1 boss root each roughly 2× stronger: that is a bigger post and boss, which reopens the cam layout,
   the string geometry and the machining fixtures Gabriel set. Under the spec's rule (the part takes more than
   EA 300), this is decided here, with the string-EA bench test.
3. **Tip clamp: 7075-T6 and wall 3.0** (CAD-B). As drawn (6061, 2.0) it fails the 10⁵-shot check (0.60), its
   154 gr yield margin is 1.08 (0.94 at E 40) and it yields in dry fire above EA 210. Alternatives (converged
   clamped-edge stress): 7075 at 2.0 (no geometry change; fatigue 1.46, dry fire to EA 570, fails EA 1200 at 0.70);
   6061 at 3.0 (fatigue 2.20, EA 1180, 0.99 at EA 1200); 6061 at 3.5 (passes EA 1200 at 1.41, but a 1.5 mm move).
   Chosen because Gabriel's dry-fire rule asks for EA 1200 where a sensible size allows it, and 7075 at 3.0 is the
   smallest geometry change that passes it (1.81), with fatigue 4.41; cost: a stock change and M4 × 16 screws; the
   slot, edges and stop of STR-08 stay. If CAD-B finds no room for the 1.0 mm, 7075 at 2.0 is the fallback (it
   passes everything the cam can take, EA 320). Rework note: the first pass used the surface von Mises on the fixed
   solid edge (316 MPa for 6061/2.0 at 154 gr), which is singular and not converged; the decision stands on the
   converged numbers above.
4. **CableKnob, Tensioner, axle bores: no change.** All take more dry fire than the cam does (≥ EA 720 kN); making
   the Tensioner 7075 (EA 1200) would buy nothing while the cam limits.
5. **Normal-shot margin rule used:** no yield (margin ≥ 1.0 on yield at the 154 / 250 / 400 gr peaks, as STR-08 and
   STR-16 use for static parts) plus a 10⁵-shot Goodman check (STR-16's method for repeated loads). No rule,
   window or threshold was edited.
6. **BAL-04's cam numbers superseded.** BAL-04 scaled a 6061 hand figure (382 MPa at EA 1200 for the post, 20 MPa for
   the H1 hole). The 3D FE with the real root gives 1075 MPa (post root) and 990 MPa (H1 boss root) at EA 1200; the
   H1 hole wall itself is 316 MPa.
