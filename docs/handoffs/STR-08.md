# STR-08 handoff to CAD-B: limb root at the retainer crown, limb tip in the LimbClamp

Build: STR-03's pick, cam D with 30 × 5 mm full-width stadium limbs (preset `str03_pick_camD_30x5`, solved with
cam D as `cam_polylines`, string length at the CAD Load kink 3.5236). Units mm, N, MPa, deg.
- Every force, strain, contact position and contact pressure is `simulated`: draw_force with STR-10's two-support
  root and the CAD tip grip, then the 2D line-contact solver on the solved limb.
- Tip-clamp stresses are `assumed`: hand statics on the simulated exit loads.
- E is `assumed` 35 GPa (40 GPa solved as the worst case). Limb transverse modulus E2 is `assumed` 12 GPa (range 8 to 16).
  TPU cushion modulus is `assumed` 0 to 100 MPa.
- Nothing here is measured or validated.

Source: `docs/strings/clamp_edge.md` section 0 (tables P1 to P8), `docs/strings/clamp_edge_pick_results.json`.
Reproduce: `python -m px2_twin.sims.string_opt.clamp_edge run --build pick` and then
`python -m px2_twin.sims.string_opt.clamp_edge tables docs/strings/clamp_edge_pick_results.json`.

This file replaces the CAD requirement in `docs/strings/clamp_edge.md` §4 (Run 1, frozen build, not audited as a pass).
It also replaces the SUP 2026-12-02 03:35 line in `run2/specs/CAD-B.md`, where the two differ:
- no polyimide tape anywhere;
- the crown apex is not lowered;
- the tip slot is not widened for tape;
- the tip gets a positive axial stop.

## Decisions

- **Crown R 40** (alternatives R 80, R 60, R 50; clamp_edge.md table P2). R 80 still bears on the R 1 blend (124 / 176 MPa);
  R 60 and R 50 stay on the crown with 0.62 / 1.34 mm to spare at the rear stop. R 40 leaves 2.04 mm (3.43°) at 43.5 MPa,
  covers the frozen build's larger 4.60° rotation too, and costs 4.5 N / 0.20 J against as drawn. Chosen for the margin.
- **Tip axial path: positive end stop (blind slot, limb 3.0 shorter)** (alternatives: friction by interference, a PSA tape on
  the grip). A clearance fit grips with 0 N; friction alone needs 0.20 to 0.23 mm interference that bends the 2.0 mm walls to
  210 to 244 MPa (yield 276, `assumed`); a PSA creeps (audit F1). The stop carries 367 N worst at 3.7 MPa and moves nothing else.
- **Exit edges R 1.5** (alternatives sharp, R 1.0): 159 / 195 / 865 MPa, an `assumed` hand-statics upper bound (rigid slot,
  line contact) on the `simulated` exit loads, worst case (clamp_edge.md table P8); R 1.5 fits the 2.0 mm wall.
- **No root tape, apex not lowered** (alternative: Run 1's 0.08 mm polyimide, −14 % pressure). Its PSA under a sliding line
  contact is unproven; it moves to the coupon test (section 6) as an option.
- **M3x8 (CAD-13) unchanged**: the head seats on 6061 and the tip stays ≥ 1.305 mm from the tension face in every case.

## 1. Why, in four lines

1. **As drawn, the limb bears on the retainer's R 1.0 front blend at full draw and at the rear stop.** Contact
   pressure there is 224 / 247 MPa (E 35), and up to 284 MPa with a stiff cushion at E 40. The R 100 crown covers only 2.65° of root
   rotation. On this build the root turns 3.28° at full draw and 3.51° at the rear stop (table P2).
2. **An R 40 crown keeps the contact on the crown to the rear stop, with 3.43° and 2.04 mm of crown to spare.**
   Pressure is 43.5 MPa (E 35), 46.5 MPa (E 40) and 65.8 MPa with the stiffest cushion at E 40.
   Peak strain at full draw is 0.7340 %, or 0.7509 % with the stiffest cushion, both ≤ 0.77 %.
   It costs 4.5 N at the nut and 0.20 J of stored energy (tables P1 to P3).
3. **The tip's axial force has nowhere to go today.** It is 315 N per limb at the rear stop at E 35, and 367 N at E 40 with the
   cushion stiff. It always pushes the clamp toward the root, so the limb's end face is pushed toward the clamp's a = 0 end.
   - Nothing bears there.
   - With the clearance fit Gabriel asked for, the slot faces carry no friction force.
   - Friction alone would need 0.20 to 0.23 mm of interference (μ 0.15). That bends the 2.0 mm walls to 210 to 244 MPa against a 276 MPa yield.
   - A positive end stop carries the same force at 3.7 MPa on the limb's end face (table P8).
4. **The M3x8 (CAD-13) stays clear.** The head seats on 6061 and the tip stays at least 1.376 mm from the tension face with R 40
   (1.305 mm as drawn), in every case.

## 2. Retainer crown: CylLimbRetainerStock (master), Top/Bottom ×4 follow

Limb-root frame of CAD-09 (`data/cad_snapshots/2026-12-01_asbuilt_2.json`, `limb_root.limbs.*.limb_frame`):
- s runs along the straight root axis from the clamp point;
- +n points toward the tension face, the cushion and the holder;
- B = clamp_point_B + s · axis_B + n · n_B, using the snapshot's own unit vectors (a rigid placement, no unit change).

| # | Feature | Now | Required |
|---|---|---|---|
| R1 | crown radius, D1@Sketch4 | R 100.0 | **R 40.0**. The centre lies on the line through the post axis, normal to the limb |
| R2 | crown apex | s 15.3429, n −2.150 | **unchanged: s 15.3429, n −2.150** (0.35 mm overlap on the 5.000 limb + 0.50 TPU = the 0.85 mm intended preload). CAD-B picks the feature that holds it. Do not change the Ø9.7 post |
| R3 | end blends, D1@Fillet2 | R 1.0 | **R 1.0, unchanged**. Blend tangent points s 10.656 / 20.030, n −2.4255 (front tangent 6.73°) |
| R4 | crown width (along w) | bears on 22.4 mm (CAD-09) | **covers the full 30.0 mm limb** (STR-03 L5: grow 5.0 mm outward), z_B 30.0…60.0 on the upper limbs and −13.2…16.8 on the lower limbs. **R 0.5 break on both width-end edges of the crown face**, so both edges sit beyond the 25 mm flat |
| R5 | liner | none | **none in the CAD.** A tape is a coupon-test option only (§6) |
| R6 | crown-to-flange fillet R 2.6 | – | unchanged. It is an inside floor fillet: cut it with a corner-radius or ball cutter, not the side of a flat end mill |

Frame-B points (Load pose, the snapshot's placement; the right-hand limbs mirror y):

| Point (s, n) | upper left | lower left | upper right | lower right |
|---|---|---|---|---|
| crown apex (15.3429, −2.150) | (−271.058, 74.635, 42.500) | (−271.058, 74.635, 4.300) | (−271.058, −74.735, 42.500) | (−271.058, −74.735, 4.300) |
| R 40 arc centre (15.3429, −42.150) | (−260.705, 35.998, 42.500) | (−260.705, 35.998, 4.300) | (−260.705, −36.098, 42.500) | (−260.705, −36.098, 4.300) |
| rear blend tangent (10.656, −2.4255) | (−275.514, 73.156, 42.500) | (−275.514, 73.156, 4.300) | (−275.514, −73.256, 42.500) | (−275.514, −73.256, 4.300) |
| front blend tangent (20.030, −2.4255) | (−266.460, 75.582, 42.500) | (−266.459, 75.582, 4.300) | (−266.460, −75.682, 42.500) | (−266.459, −75.682, 4.300) |

The z values are the snapshot's 25 mm limb centres. The arc lies in the s–n plane and is extruded along w over R4's width.

**Checks for CAD-B after the edit:**
- (a) Front tangent ≥ 5.0°, i.e. front blend tangent at s ≥ 18.83. The nominal value is 6.73° (s 20.03). The real 20° side lines may move it.
  The rear-stop contact ends at s 17.99 at E 35 and 17.95 with a stiff cushion.
- (b) Sagitta at apex ± 4.0 along s: 0.2005 for R 40 (0.0800 for R 100), so the R 40 face sits 0.12 below the old R 100 face there.
- (c) Squeeze is still 0.35 at the apex.

**Machining** (Genmitsu 3030):
- The crown is a 2.5D profile in the s–n plane. Hold the retainer by its post, post axis vertical.
- Side-mill the R 40 arc and the R 1.0 blends with a Ø6 end mill (nothing needs less than Ø2).
- Rough, leaving 0.3 mm, then finish with a 0.1 mm climb pass.
- Check against an R 40 template held up to the light.

## 3. Tip clamp: LimbClamp, LimbClampSpacer, limb tip ×4 (and mirrors)

Tip frame of CAD-09 (`limb_tip_clamp`):
- a runs along the limb's straight tip, 0 at today's limb end face and negative toward the root;
- m runs across the thickness, + toward the tension face;
- w runs across the width.

The clamp moves with the limb, so these are part dimensions in that frame. STR-03 already sets the slot depth across w to 30.0 (L2), the
spacer 5 mm outward (L3), and M4x16/18 screws (L4).

| # | Part, feature | Now | Required | Why (numbers in table P8, per limb) |
|---|---|---|---|---|
| T1 | LimbClamp D2@Sketch1, slot width | 5.00 (no clearance) | **measured strip thickness + 0.05 … 0.10**. For a 5.00 strip: **5.10 +0 / −0.05** | Sliding fit (Gabriel 2026-12-01). The grip turns at most 0.10 / 17 = 0.34°, about ±0.1 N at the nut (STR-10 table 8) |
| T2 | LimbClampSpacer D2@Sketch1, thickness | 5.0 | **equal to T1's slot width, same tolerance** | The two M4 screws then seat the walls flat on the spacer, metal on metal. The walls stay parallel, and no clamp force goes into the limb's edge |
| T3 | LimbClamp: **blind slot (positive axial stop)** | slot through, a −20…0; nothing at the limb's end | **Slot 17.0 deep from the exit face (a −20.0 … −3.0). End wall 3.0 thick (a −3.0 … 0) across the full slot.** The floor is flat and square to the walls within 0.05, with square corners (square end mill) | It carries the axial force in compression: 367 N max (E 40, rear stop, cushion stiff), end-face pressure 3.7 MPa, end-wall bending 4.2 MPa (margin 66 to 276 MPa yield). A clearance fit gives 0 N of friction grip |
| T4 | Limb (new 30 × 5 part, STR-03 L1), straight tip D5@Sketch1 | 50.0 | **47.0** (3.0 shorter). End face square to the axis (±0.5°), edges broken 0.5 × 45° | The limb's end bears on T3's floor. The exit face (a −20), the axle bore (a −10, m 7.75) and the clamp's place on the limb do not move, so the twin's free length 182 / axle offset 40 and TipGrip 212 are unchanged |
| T5 | LimbClamp, edge between each slot wall (m ±2.55) and the exit face a = −20.0 | sharp | **R 1.5 on both walls, along the full slot width** | Edge pressure upper bound (rigid slot, line contact on the 25 mm flat) at E 40, rear stop, cushion stiff: sharp 865 MPa (as drawn), and with the 17 mm grip R 1.0 195 MPa, **R 1.5 159 MPa**. The outer 0.5 chamfers may stay: the wall end becomes a full round-over, and nothing bears on its outer side |
| T6 | LimbClamp D3@Sketch1, wall | 2.0 | **≥ 2.0** (more if the cam allows) | Wall bending at the exit edge, 2.0 mm wall clamped over the 32 mm span: 106 MPa on a 10 mm strip, 53 MPa on 20 mm (margin 2.6 to 276 MPa yield, hand) |
| T7 | grip faces | – | **no tape, no adhesive layer, no film on the slot faces** | Audit STR-08.1 F1: a PSA in the axial path would creep. The axial force now goes to T3, not to friction |

**Assembly:** re-mate each LimbClamp so the slot floor (T3) is coincident with the limb's end face. The exit face then stays 20.0
from today's end face, which is 17.0 from the new one.

**Machining LimbClamp** (one setup, exit face up):
- Pocket the slot 17.0 deep with a Ø4 square end mill, open on the spacer side. Use 2 to 3 depth steps and finish the walls at 5.10.
- Then cut the two R 1.5 exit edges from the same face, with a corner-rounding cutter whose tip fits the 5.1 slot.
  If the cutter does not fit, use a file and an R 1.5 gauge.

**Spacer:** grind or mill the spacer to the measured slot width.

## 4. Root screw: FrontLimbHolder M3x8 (CAD-13)

| # | Item | Required |
|---|---|---|
| S1 | M3x8 from the FrontLimbHolder outer face, head on 6061 at n 12.5, tip at n 4.5 | **no change.** Least gap from the limb's tension face to the tip on this build: 1.376 mm with R 40 and 1.305 mm as drawn (rear stop, cushion crept, the worst case). With a stiff cushion the gap is 1.41 mm |

## 5. What the build carries after the change (R 40, simulated)

| Quantity | E 35 | E 40 | E 40, cushion 100 MPa (worst) |
|---|---|---|---|
| Peak at the nut, N | 330.1 (as drawn 334.6) | 377.2 | 384.5 |
| Stored energy, J | 15.35 (as drawn 15.55) | 17.55 | 17.99 |
| Strain at full draw, bending + membrane, % (limit 0.77) | **0.7340** | 0.7340 | **0.7489** (0.7509 at E 35) |
| Strain at the rear stop, % (the lock judges 0.77 at full draw; STR-03 rigid clamp gives 0.819 here) | 0.7834 | 0.7834 | 0.7986 |
| Peak-strain section | s 17.5, over the R 40 contact; the contact ends 2.0 mm before the front blend | same | s 17.5 |
| Retainer contact pressure, full / rear stop, MPa | 42.7 / 43.5 | 45.6 / 46.5 | 65.2 / 65.8 |
| Rear holder pressure (on its blend), MPa | 36.3 / 37.3 | – | – |
| Tip axial force per limb, full / rear stop, N | 281 / 315 | 321 / 361 | 327 / 367 |
| Tip exit-edge force per limb (R 1.5), rear stop, N | 228 | – | 265 |

Brace and both faces (R 40, E 35, bare / cushion 100 MPa; clamp_edge.md tables P2, P5):

| State | Tension face max, % | Compression face min, % | Peak-strain section s | Crown pressure (bare), MPa |
|---|---|---|---|---|
| brace | 0.1970 / 0.2097 | −0.1987 / −0.2115 | 15.74 / 15.62, on the crown | 24.7 |
| full draw | 0.7210 / 0.7376 | −0.7340 / −0.7509 | 17.60 / 17.35, on the crown | 42.7 |
| rear stop | 0.7688 / 0.7857 | −0.7834 / −0.8006 | 17.78 / 17.51, on the crown | 43.5 |

## 6. Not settled here, and what settles it

- **No fatigue allowable exists for glass/epoxy under a 44 to 66 MPa line contact at 0.73 to 0.80 % surface strain.**
  The peak-strain section is the contact (strain at the last contact / peak = 0.999), as it must be under a fulcrum.
  Coupon test:
  - four-point bend on Gabriel's strip;
  - inner roller = the real R 40 retainer, bare and with a 0.08 mm polyimide tape;
  - control = the as-drawn R 100 + R 1 retainer;
  - cycle to 0.80 % at the contact, R ≈ 0.1, 10⁵ cycles, 3 coupons per retainer;
  - inspect every 10⁴ cycles. The tape's silicone PSA under a sliding line contact is part of what this test watches;
  - the same rig with a LimbClamp exit (R 1.5) as the support tests the tip edge.
- **Tip edge pressure:** the true value lies between an elastic-grip estimate (Run 1, frozen build: 6.6 to 7.9 MPa, `assumed`) and the 159 MPa rigid-slot bound above.
- **The sign of the tip's axial force during the shot and at a dry fire is not modelled here** (BAL's scope). From brace to the rear stop it
  always points into the stop: −79 N at brace, −733 N at the E 40 rear stop (both limbs of a cam). If it reverses, only the
  edge seats and the cam's strings hold the clamp on the limb.
