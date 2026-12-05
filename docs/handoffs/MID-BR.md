# MID-BR: MidPlateV2 front bridge with the stow groove (no SolidWorks)

## For Gabriel
- The carriage can fold away: the groove for your longer tooth can be cut into the middle plate.
- The earlier alarm (279 MPa, bridge too weak) came from a load that never happens: the front pin always pushes
  down on the slot's lower edge while cocking, never up on the top strip. What really loads the bridge is the whole
  plate stack bending a little, and with the groove that gives about 114 MPa (148 MPa with a margin for the sharp
  groove edge).
- I chose to make the two middle plates (MidPlateV2 and its mirror) in **7075 instead of 6061**. Same shape, same
  machining. 6061 would pass normal use, but not a hard thumb push on the carriage while folding it; 7075 passes
  everything with a factor of at least 1.5.
- Three small extra cuts come with the groove: the groove ends square where it meets the curved slot instead of
  leaving a knife edge, a ≤ 1 mm enlargement of the existing front pocket in two corners, and a notch in each
  FrontSpacer. All are cut lying flat from one side. CAD-STOW draws them from `docs/cad/MID-BR_design.md`.

## 1. MidPlateV2: what it does (all kept)
| function | where (frame B) | after MID-BR |
|---|---|---|
| guides the front pin (straight slot, then the R17 stow arc about (−15.19, 0)) | flanks z 14.9 / 19.1, arc outer flank R19.1 | kept; over 10–60° of the arc the inner 2.7 mm of the outer flank is grooved: the pin's slider bears on the 1.3 web and OutPlateV2's 2.0 flank there (stowing only, hand loads) |
| guides the rear pin | rear slot z 2.9–9.1 | unchanged |
| body top z 23.0 under the string/bolt, BoltGuide side wall | top strip z 19.1–23.0 | unchanged (groove is below the top face only as a pocket from the inner face) |
| front block tied to FrontSpacer / FrontLock / OutPlateV2 (2 × M3x25) | holes (10.3, 18.0), (9.5, 1.0) | unchanged |
| rear: trigger pin (−186.0, 16.0), lever pivot and trigger pins in the outer layer | x < −186 | unchanged |
| MidPocket: clearance for the carriage head at the front and in the swing | x −9.0…4.0, z 11…23 | kept; it is fully swept by the new head (free ≤ 2.2 mm² per layer, `pocket_fill.py`, section 4b) |
| stowing (new): groove for the tooth, outer-layer relief for the head | section 2 of the design | added |

## 2. Load cases on the bridge (E 40, one side, coupled stack model unless stated)
Model (`bridge_study.py`): MidPlateV2 (layered plane-stress LST, the 2.7 mm groove as thinner elements) and OutPlateV2
tied at the two front screws, rear holes held; front and rear pin forces from the twin's carriage statics over the
stroke (p2_pick, CAR-W's draw at kink 5.05, hook × 40/35). 3D TET10 submodel (`bridge_fe3d.py`) of the front, driven
by the 2D field, for the groove's out-of-plane effect.

| case | load (label) | bridge peak, as drawn | bridge peak, groove 66.1 |
|---|---|---|---|
| L1 cocking | front pin N1 on the **lower** flank at all 284 stroke points: 1.5 … 441 N total (simulated); front pin x −163.5 … −22.3, never in the arc; governing point string x −130.1, F 140.7 N | 2D 39.5 MPa; 3D 37.8 (coarse) | 2D 105.0; **3D 95.7 (h 0.40) → 113.8 vm / 120.7 p1 (h 0.30)** |
| L1 let-down (friction reversed) | N1 still on the lower flank | 2D 29.1 | 2D 77.2 |
| L2 strip pushed up by the front pin (CAR-W's case) | **does not occur** (N1 > 0 everywhere); per N if it did: 1.79 MPa/N at the arc start | 1.29 MPa/N | 1.79 MPa/N |
| dry fire | string stops at x ≥ −36.3 (brace −42.65, 6.32 mm past brace, DRY-PAST, simulated): 12 mm behind the groove (x ≥ −24.3) and nothing of the carriage on the string | 0 | 0 |
| L3 handling, carriage stowed | bow 2.6 kg (CAD volumes, all body parts as aluminium: upper bound, assumed) at 2 g on the stack front: 25.5 N per side | 1.34 MPa/N → 34 | 3.84 MPa/N (2D) → **138 MPa** design |
| L4 hand stowing | front pin pressing outward on the arc flank: 4.19 MPa/N (2D, 25°); 20 N total normal, 100 N abuse (assumed); MidPlateV2 share 0.53 (lever, pin across the 1.3 web and OutPlateV2) or 1.0 (bound) | 1.56 MPa/N | normal 31; abuse 155 (share 0.53), **295 (bound)** design |

"Design" values = fine 3D peak (or 2D × the L1 3D/2D factor 1.084 vm / 1.146 p1, same peak point) × **1.3 notch
allowance**: the 3D peak sits on the groove's sharp floor-to-wall edge where it meets the slot flank and grew 19 %
from h 0.40 to 0.30 (a 90° re-entrant edge grows as (0.40/0.30)^0.456 = 1.14 per step: it does not converge without a
real cutter radius). 1.3 = one more step at the observed rate + 10 % (assumed).

## 3. Options compared (groove 66.1, design values; targets: static ≥ 1.5 at E 40 and ≥ 1.0 on the bounds, fatigue ≥ 1.0 at 10⁵ shots R 0 machined)
| | (a) 7075-T6, shape unchanged + fin trim | 6061-T6 as is + groove + fin trim | (b) re-shaped bridge | (c) better load share | (d) tooth outboard (CAR-W fallback) |
|---|---|---|---|---|---|
| L1 cocking E 40 (148 vm) | **SF 3.08** (Sy 455) | 1.62 | no room (4b) | share moves the stress < 1.3 % (4c) | not needed |
| L1 at 600 N (× 600/517, 172 vm) | **2.65** | 1.40 | | | |
| L3 handling 2 g (138) | **3.30** | 1.74 | | | |
| L4 abuse, share 0.53 (155) | **2.93** | 1.54 | | | |
| L4 abuse, bound share 1 (295) | **1.54** | **0.81 (fails)** | | | |
| fatigue L1, p1 157, 10⁵, R 0, machined | **SWT 1.93 / Goodman 1.99** (2.51 without the allowance) | Goodman 1.44 / SWT 1.66 | | | |
| machining | unchanged (7075 cuts better than 6061) | unchanged | | | |
| drawn work undone | none (a material property) | none | | | CAR-W's tooth, CAD-CARW's plate |

6061 fatigue: Basquin through 0.9 Su at 10³ and 96.5 MPa at 5·10⁸ (MatWeb), σ_ar(10⁵) 184 MPa, ka 1.0 (assumed).
7075: `plate_notch_fe.fatigue_7075` (Dowling, ka 0.838), as STR-16 and CAR-W. Numbers: `docs/carriage/MID-BR/mid_br_compare.json`.

4b. **(b) Re-shaped bridge: no room.** The bridge is the band between the stow arc's outer flank (the pin's path) and
the MidPocket. The MidPocket is swept by the new carriage head at every |y| of the plate (free area ≤ 0.68 mm² at
|y| 3.95–6.3 and ≤ 2.16 mm² at 6.6–7.45, slivers ≤ 0.2 mm wide); the top z 23.0 is the body top; the thickness is
set by the tooth (|y| 3.9–5.9) and the carriage lane / IgliCoating (7.5–8.1). The one re-shape that helps is the
**fin trim**: the groove left a full-depth fin between groove and slot tapering to a knife edge at (−7.9, 17.7), the
3D peak point. Removing it where under 1.0 mm (1.83 mm², `fin_trim.py`) lowers the 2D peak 15 % (105.0 → 88.9 MPa at
h 0.2, 90.3 → 76.9 at h 0.35) and moves it off the edge. It is in the design; the 3D design values above are the
untrimmed ones (conservative).

4c. **(c) Load share.** With the plates tied at the front, the bridge stress is 105.0 / 105.7 / 106.3 MPa for
MidPlateV2 shares 1.0 / 0.67 / 0.41 (2D, groove): the bridge is the shear tie between the stack's top strip and its
lower chord, loaded by the stack's bending, whatever plate the pin pushes. The support bounds bracket it: MidPlateV2
alone with its front free 297.9 MPa, front held rigid 23.5 MPa; the real front (screwed to OutPlateV2 through
FrontSpacer/FrontLock, nothing else in front of x 14) is the coupled model. CAR-W's 279 MPa came from a strip
reaction applied straight to the bridge with the front block clamped, a load that does not occur.

## 4. Sensitivity (rule 2)
| input | range | bridge effect |
|---|---|---|
| mesh 2D | h0 0.35 → 0.20 | 90.3 → 105.0 (+16 %); 3D used instead |
| mesh 3D | h 0.40 → 0.30 | 95.7 → 113.8 vm (+19 %), 105.3 → 120.7 p1: notch allowance 1.3 |
| MidPlateV2 share | 0.41 – 1.0 | < 1.3 %: negligible, checked |
| friction | μ +0.2 / −0.2 (cocking / let-down) | 105.0 / 77.2 |
| stroke sampling | 17 points, 8.5 mm apart | neighbours of the peak 105.0 / 104.4: < 2 % |
| string stiffness | E 35 → 40 | linear, × 1.143 (E 40 used) |
| fin trim | as cut / trimmed | −15 % (2D), not credited |
| groove clearance | 0.3 → 0.1 mm | groove 66.1 → 61.8 mm²; 0.3 kept (CAD-CARW) |
Governing margins with (a): static 1.54 on the stacked stowing-abuse bound, fatigue 1.93.

## 5. Machinability (rule 22a, lying flat, tool along y)
- MidPlateV2 inner face up: the groove is a 2.70-deep pocket with a flat floor, Ø2 reaches all of it (R1.1 rounds at
  the MidPocket's lower-front corner, 0.44 mm² extra); the rear step is from the same face; the two outer-layer
  pieces are through-cuts adjacent to the MidPocket (0.52 mm² extra for R1.1). No second set-up, no undercut.
- FrontSpacer: a through profile notch open at its rear face, R1.1 internal corners. Walls 1.10 / 1.32 mm to its M3
  clearance holes: flagged under 2.0 (compression-clamped spacer, CAR-W had 1.15/1.33).
- MidPlateV2 outer-layer bridge width ≥ 1.83 mm at 50–61° (as drawn 1.98; CAD-S flagged 1.966): flagged under 2.0;
  the FE includes it, the peak is elsewhere (22°).

## Decisions
- **D1. MidPlateV2 and mirror in 7075-T6, bridge shape unchanged, groove cut (option a).** Alternatives: keep 6061
  and just cut the groove (passes the realistic cases at SF 1.40–1.74 and fatigue 1.44, fails the stacked
  stowing-abuse bound at 0.81, and its fatigue margin is within the unconverged notch trend); (b) no room; (c) does
  not change the stress; (d) undoes CAR-W's tooth and CAD-CARW's plate. Why: (a) passes every case with margin,
  changes one material property and no drawn geometry, and Gabriel already machines 7075 (PlateSliderV3, cams). A
  choice that adds margin (DESIGN_LOCK 0). If 6061 MidPlateV2s are already cut, they work for normal use.
- **D2. CAR-W's bridge load case is replaced.** The front pin bears on the lower flank over the whole stroke
  (N1 1.5–441 N > 0, 284 points), so the top-strip reaction CAR-W applied (15.5 N share, 279 MPa) does not occur. The
  bridge is checked on the stack-bending case L1, handling L3 and hand stowing L4 instead.
- **D3. Fin trim added to the groove.** Alternative: the sweep outline as is. Why: it leaves a knife-edge fin (not
  machinable cleanly, and the stress peak sits on its tip); trimming it costs 1.83 mm² and lowers the 2D peak 15 %.
- **D4. Notch allowance 1.3 on the 3D peak.** Alternatives: a finer 3D mesh (the sharp edge would still not
  converge; memory rule) or a gmsh model with a modelled floor radius (a session of its own). Why: bounds the
  unconverged peak at one more step of its observed growth + 10 %; with (a) every margin stays ≥ 1.5 under it.
- **D5. FrontSpacer notch cut through its thickness.** The sweep only occupies |y| 8.1–10.0 of the 7.5–10.5 spacer;
  a partial pocket would leave a 0.5 mm skin and need a second set-up. Same notch as CAR-W (34.6 vs 34.1 mm²).
- **D6. Corrections to CAD-CARW's groove numbers** (established file): its bounds "x −24.31…+10.04, z 4.61…23.0" have
  min-z and max-x swapped: the groove spans x −24.31…+4.61, z 10.04…23.0; the outer-layer part is 2.31 mm² at 0.3
  clearance (2.07 was at fewer sections), in two pieces (section 3 of the design).

## Files
`docs/carriage/MID-BR/`: `geom.py` (groove, ligaments), `fe2d.py`, `bridge_study.py` (L1/L2/L3, shares, supports, two
meshes), `bridge_fe3d.py` (3D submodel, two meshes), `bridge_stow_cases.py` (L3, L4 per N), `fin_trim.py`,
`frontspacer_pocket.py`, `groove_outline.py` (drawable outlines, Ø2 check), `mid_br_compare.py` (table). Peak memory
1.66 GB (3D fine).
