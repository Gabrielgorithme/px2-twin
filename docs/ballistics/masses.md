# PX2 moving masses (BAL-01)

Date 2026-12-01. Lane BAL. Preset `frozen_2026_11_29` (20 × 5 mm limbs, E 35 GPa, primary +20 mm/half; 517 N, 19.76 J, 145.6 mm stroke from `draw_force`). CAD export `data/cad_exports/2026-11-30_v1` (CAD-01).

- Inputs (handoff values and estimates): `px2_twin/sims/shot_energy/moving_masses_v1.json`. Each has value, unit, provenance, source, range.
- Resolved values after the CAD swap, with sources: `docs/ballistics/moving_masses_resolved_frozen_2026_11_29.json`.
- Code: `px2_twin/sims/shot_energy/masses.py` (`load_mass_model`, `virtual_mass`, `sensitivity`).
- Virtual mass along the draw: `docs/ballistics/virtual_mass_frozen_2026_11_29.csv`.
- Regenerate all of it and every table below: `python -m px2_twin.sims.shot_energy.masses frozen_2026_11_29 docs/ballistics/virtual_mass_frozen_2026_11_29.csv docs/ballistics/moving_masses_resolved_frozen_2026_11_29.json`.

**Provenance.** Nothing has been weighed. The CAD-01 masses are CAD volume × a material-database density, with the material the CAD assigns; the export itself labels them `assumed` (its `manifest.json → source.provenance`), so they stay `assumed` here. What the CAD adds is real geometry: part volumes, centres of mass and inertias of the parts as drawn. **Every mass below is `assumed`. The virtual masses are `simulated` (draw_force kinematics) on those assumed masses.**

## 1. What moves in the shot

From sear release to limbs settling, per side (mirror ×2; `MirrorA. Cam-3` is the mirror image of `A. Cam-1`, 63.0607 against 63.0608 g):

| Group | What it is | CAD group (groups.json) | Moves as |
|---|---|---|---|
| limb_free | 2 stacked limbs, 182 mm free length each | `limbs_Load` (part of each limb) | distributed, elastica shape from draw_force |
| limb_clamped | the 50 mm of each limb inside the tip clamp | `limbs_Load` (part of each limb) | rigid with the limb tip |
| tip_rest | 2 ExtLimbClamp, 2 LimbClamp, 2 LimbClampSpacer, 6X25 axle pin, 4 M4x12 + nuts + washers, 4 M3x8 CSK (23 parts) | `limb_tip_left` | rigid with the limb tip |
| cam | LeftCam / MirrorLeftCam, turns on the axle | `cam_left` | translation with the axle + rotation φ |
| string_primary | one Ø3 string, nock to both cams | `strings_Load` | free span + piece wrapped on the cam |
| string_secondary | one Ø3 cable per side, anchor post to cam | `strings_Load` | free span + piece wrapped on the cam |
| bolt | 154 gr in the handoff, heavier one decided | not in the CAD | with the nock until separation |

Not moving in the shot: riser, limb holders, body plates, carriage (already stowed below the string), lever. The nut swings open at release; its inertia belongs to TRIG's model and is not counted here.

## 2. Inputs

| Item | Value | Band for sensitivity | Prov. | Source |
|---|---|---|---|---|
| Tip assembly, per side | **63.061 g** | ±10 % | assumed | CAD-01, `cam_left` + `limb_tip_left` (24 parts). Matches fix list #21 "63 g", which confirms that #21 means the A. Cam subassembly without limbs. |
| of which cam | **19.168 g** | 7075 case +4.1 % | assumed | CAD-01 `A. Cam-1/LeftCam-1`, 7099 mm³ × 2.70 g/cm³ (6061-T6 as assigned in the CAD) |
| of which tip rest | **43.893 g** (24.147 g 6061, 19.746 g alloy steel) | | assumed | CAD-01 `limb_tip_left` |
| Cam I about the axle | **7 710 g·mm²** (k = 20.06 mm) | k ±10 % | assumed | CAD-01: Izz about CoM 7 596.7 g·mm² + m·|c|² |
| Cam CoM, cam frame | **(−2.39, 0.43) mm** from the axle | on the axle | assumed | CAD-01 CoM (−70.097, 45.035) B, Load pose of the cam part (origin = axle, x axis = φ 79.921°) |
| Tip rest CoM, tip frame | **(40.00, 2.58) mm** (axle at (40, 7.76)) | 3 mm toward the clamp middle; 3 mm outboard | assumed | CAD-01 CoM of `limb_tip_left` in the tip frame at the CAD Load tip angle −25.00° |
| Tip rest radius of gyration (CoM) | **7.86 mm** | ±30 % | assumed | CAD-01, parallel-axis sum of the 23 parts' Izz |
| Limb density | 1.90 g/cm³ | 1.80–2.05 | assumed | typical pultruded E-glass strip. The CAD assigns the same 1.90 (database value, not independent). |
| Limb section | 95.7 mm² | (94.6 stadium, 100 rectangle) | assumed | 119.6 mm² for the 25 × 5 stadium × 20/25 (same width scaling draw_force uses for I). CAD-01 limb volume 34 674.9 mm³ / 290 mm sweep = 119.57 mm²: confirms the 25 mm section to 0.03 %. |
| Free length | 182 mm | | assumed | CAD snapshot `limb.free_length_mm` |
| Limb length in tip clamp | 50 mm | 40–60 | assumed | CAD-01 Load limb mesh: the last straight segment is 50.00 mm (test). The band covers where the clamp grip really starts. |
| Primary string | 5.0 g/m | 4.0–6.9 | assumed | Ø3 UHMWPE: 6.89 g/m solid × packing 0.6–0.85. The CAD models it solid (0.975 g/cm³ → 6.89 g/m), the upper end of the band. |
| Secondary cable | 5.0 g/m | 4.0–6.9 | assumed | same cord |
| Bolt | 9.979 g (154 gr) | sweep 154, 200, 250, 300, 350, 400 gr | assumed | fix list #20; no bolt in the CAD |
| Whole crossbow | 1 889.3 g | | assumed | CAD-01 `__assembly__` (hidden HandleStock excluded); fix list #10 said ~1.88 kg. Recoil only. |

Physical moving mass, both sides: limbs free 132.3 g, limbs in clamps 36.4 g, tip rest 87.8 g, cams 38.3 g, strings about 3.5 g (model lengths at 5 g/m). **About 298 g of bow moves to launch a 10 g bolt.**

What changed from the handoff-only estimate (the previous version of this file): the cam is lighter than estimated (19.2 against 25 g; the real outline has more relief than the hull estimate), so the tip rest is heavier (43.9 against 38 g) and sits level with the axle along the limb, 10 mm further from the clamp middle than assumed (40.0 against 30 mm). The two shifts nearly cancel: −2.1 % on the bow virtual mass at full draw.

## 3. Masses referred to the nock

For a draw rate v, KE of the moving bow = ½ m_eq(draw) v². m_eq is computed from the quasi-static draw_force solution: every point's velocity per unit draw is the derivative of its position along the solved draw points (local quadratic fit over ±4 samples of 0.5 mm, which smooths the 0.01 mm rounding of `limb_xy`).

- Limbs: 31 stations along the free length, trapezoid weights.
- Rigid bodies: m |v_CoM|² + I_CoM ω², with ω the tip angle rate (limb_clamped, tip_rest) or the absolute cam angle rate (cam). The CAD CoMs are fixed in the body frames, so they follow the draw_force poses of the preset.
- Strings: straight spans, material fixed at the nock (primary) or anchor post (secondary): μ(L|v₀|² + L² v₀·ė + L³/3 |ė|²); the wrapped piece moves with the axle plus ω × r at the tangent radius; the primary piece between the centreline and the hook pin moves with the nock.

Bow m_eq, both sides, g (`simulated` on `assumed` CAD-01 masses):

| term | draw 2.1 | 25 | 50 | 75 | 100 | 125 | 145.6 (full) |
|---|---|---|---|---|---|---|---|
| limb_free | 0.01 | 0.26 | 1.22 | 3.20 | 6.28 | 9.90 | 12.79 |
| limb_clamped | 0.00 | 0.47 | 2.23 | 5.90 | 11.75 | 19.14 | 25.87 |
| tip_rest | 0.01 | 1.39 | 6.56 | 17.40 | 34.77 | 56.90 | 77.38 |
| cam | 0.01 | 0.80 | 3.77 | 9.95 | 19.73 | 31.60 | 41.62 |
| string_primary | 0.46 | 0.48 | 0.60 | 0.88 | 1.33 | 1.85 | 2.20 |
| string_secondary | 0.00 | 0.01 | 0.04 | 0.12 | 0.26 | 0.48 | 0.71 |
| **bow total** | **0.49** | **3.42** | **14.41** | **37.44** | **74.13** | **119.87** | **160.57** |

Handoff-only values, same kinematics (for comparison): bow total 0.49 / 3.38 / 14.33 / 37.51 / 75.04 / 122.35 / **164.00** g.

What it says:

- At full draw the bow is **16.1 × the 154 gr bolt** referred to the nock. 90 % of it is the tip: tip rest 48 %, cam 26 %, clamped limb 16 %. The free limbs are 8 %, strings 1.8 %.
- The reason is the reverse-draw geometry: the axle moves 0.94 mm per mm of draw at full draw (axle travel 64 mm laterally over the 145.6 mm stroke), and the cam turns 0.0213 rad/mm. Near brace both fall to zero, because the string length changes only to second order there.
- The tip assembly (fix list #21, parked "lighten once it works") is the largest lever on launch efficiency the masses offer. In it, 19.7 g per side is steel: the 6X25 pin (5.4 g) and the four M4x12 with nuts and washers (12.4 g). The M4 screw heads sit 8 mm and the nuts 16 mm from the axle, so swapping them for aluminium or titanium cuts tip mass almost one for one. The 50 mm of limb in the clamp counts as tip mass too (18.2 g per side).

Convergence of the derivative (half-window 2 / 4 / 8 samples, stencil halved twice): bow total at full draw 160.60 / 160.57 / 160.69 g, at 50 mm 14.41 / 14.41 / 14.42 g. Change ≤ 0.07 %.

Limiting-case checks (tests in `test_masses.py`): a uniform cantilever in its static shape through the same derivative and station weights gives 0.2357 × m (Rayleigh 33/140 = 0.2357) within 0.2 %; a string span in pure translation gives μL, in pure rotation about its anchor μL³/3. Near brace (2.1 mm) only the primary string is left: 0.49 g, of which 2 × 0.005 × 121/3 = 0.40 g is the classic μL/3 per span.

## 4. Sensitivity

Bow m_eq with each assumed input at the end of its band, others at the CAD-01 nominal:

| case | at 50 mm | at 100 mm | at full draw | change at full draw |
|---|---|---|---|---|
| nominal | 14.41 | 74.13 | 160.57 | 0 |
| limb density 1.80 / 2.05 g/cm³ | 14.23 / 14.68 | 73.18 / 75.55 | 158.54 / 163.62 | −1.3 / +1.9 % |
| tip assembly −10 / +10 % (cam fixed) | 13.75 / 15.07 | 70.65 / 77.60 | 152.83 / 168.31 | −4.8 / +4.8 % |
| cam and clamps in 7075, not 6061 | 14.71 | 75.71 | 164.00 | +2.1 % |
| cam k −10 / +10 % | 14.30 / 14.54 | 73.50 / 74.82 | 159.24 / 162.04 | −0.8 / +0.9 % |
| cam CoM on the axle | 14.11 | 72.90 | 159.93 | −0.4 % |
| tip rest CoM 3 mm toward clamp middle / 3 mm outboard | 14.16 / 14.42 | 72.76 / 74.22 | 157.39 / 160.93 | −2.0 / +0.2 % |
| tip rest k −30 / +30 % | 14.40 / 14.42 | 74.08 / 74.19 | 160.45 / 160.73 | −0.1 / +0.1 % |
| strings 4.0 / 6.9 g/m | 14.28 / 14.65 | 73.81 / 74.73 | 159.99 / 161.68 | −0.4 / +0.7 % |
| limb in clamp 40 / 60 mm | 13.83 / 15.06 | 71.06 / 77.59 | 153.75 / 168.34 | −4.2 / +4.8 % |

Why these bands: ±10 % on the tip covers machining, the real bearing/bushing in the cam (not in the CAD), thread-locker and the screw lengths actually fitted. 7075 vs 6061: the North Star says 7075/6061 sandwich and the CAD assigns 6061 to the cam and clamps; which one is built is not recorded. The CoM and k bands are wider than the CAD warrants on purpose; they show these inputs barely matter. With the CAD in, the band is about ±5 % on the bow virtual mass, down from ±10 % with handoff estimates. The two inputs that still matter are the tip mass (weigh one A. Cam) and how much limb rides rigidly with the tip.

## 5. A finding for BAL-02 (preliminary, scratch, `simulated`)

A one-degree-of-freedom launch with the handoff masses (164 g, within 2 % of the CAD-01 value), a rigid string and quasi-static limbs (Lagrange: (m_b + m_eq) ẍ + ½ m_eq′ ẋ² + F(x) = 0, bolt free when ẍ changes sign) returns 95 % efficiency at 154 gr (61.5 m/s, 202 fps), 97 % at 250 gr, 98 % at 400 gr. That is not credible: pistol crossbows run around 60–75 %. Because m_eq falls to 0.5 g at brace, the rigid-string model hands all the tip kinetic energy back to the bolt. Losses come from what that model leaves out: string and cable stretch (the cam can't stop the tips through a string with finite stiffness when the geometric ratio goes to zero), limb vibration modes beyond the static shape, and friction. BAL-02 must carry at least string elasticity, or it will report a number above the truth. This run is not a deliverable; it was used only to check that the m_eq magnitudes give a sane trajectory (7.9 ms launch at 154 gr).

## 6. The CAD swap and how it was checked

- `load_mass_model(design, cad, cad_export="auto")` takes the newest `data/cad_exports/<id>/` holding `mass_properties.json`. With `groups.json` it uses the export's own groups (`cam_left`, `limb_tip_left`); without, every component under `A. Cam-1`. With `transforms.json` the cam frame and the tip angle come from the CAD Load pose; without, from the snapshot and a caller-given tip angle. `cad_export=None` gives the handoff-only model.
- **Cam frame.** The LeftCam part frame in Load has its origin at (−69.259, 47.317) and its x axis at 79.921°: the snapshot's Load axle and φ to 0.0004 mm and 0.00002°. So the CAD CoM goes straight into the draw_force cam frame. The difference is kept as `cad_pose_vs_snapshot` so a later export that drifts from the snapshot shows it.
- **Tip frame.** The CAD Load pose is the pre-derating design, not the preset's full draw (axle (−69.26, 47.32) against draw_force (−65.78, 64.98)), so the tip angle is read from the CAD, not from draw_force: x axis of `LimbClamp-1` at 155.00°, reversed: −25.00°. Checked on the Load limb mesh: its last straight segment, 50.00 mm long, runs at −25.00°, and the axle sits at (40.00, 7.75) from the segment start in that frame, against the snapshot's axle offset (40, 7.76) (`test_cad01_tip_frame_matches_limb_mesh`). The earlier code placed CAD CoMs with the draw_force full-draw angle (−13.12°); that would have rotated the tip-rest CoM by 12°.
- **Inertia.** Izz about each part's CoM from `inertia_com_B_gmm2[2][2]`; the cam and clamp z axes are parallel to B z in Load (rotation rows checked), so Izz is the plan-view inertia. Parts are combined with the parallel-axis rule. Suppressed parts (mass `null`) and subassembly rows are skipped.
- Limb density, string density and the bolt stay hand-set: the CAD has no trustworthy density for pultruded glass or Dyneema (it uses 1.90 and solid 0.975 database values), and no bolt.
- **Measurements.** `overrides={"cam_mass": {"value": .., "provenance": "measured", "source": ".."}}` replaces any input. Derived values keep the weakest label among their inputs. The cheap weighings that settle most of the band: one A. Cam assembly (±5 %), one limb strip of known length, 1 m of string, the bolt.
- **One chronograph reading** (bolt speed at a known bolt mass) does not calibrate these masses. It calibrates the efficiency of BAL-02/03, i.e. the losses in section 5, once the masses are weighed.

## 7. Limits of this model and open points

- Plan view only, like draw_force. The z offsets of the two string tracks (25.51 and 21.29) and of the stacked limbs (z 42.5 and 4.3) do not enter the kinetic energy of in-plane motion. Out-of-plane motion is not modelled.
- Quasi-static shapes: the limb shape at each draw is the static elastica. Limb modes are BAL-03's.
- The first solved point is 2.1 mm behind brace. There the bow m_eq is 0.49 g, almost all primary string.
- **String lengths disagree with the CAD.** The CAD Load string parts are 461 mm (primary, 3 260.6 mm³ / 7.069 mm²) and 579 mm (secondary, both cables); draw_force carries 2 × 186.5 = 373 mm and 2 × 165 = 330 mm. Probably loops, servings and wraps around posts that the CAD string bodies include and the draw_force lengths do not. Mass effect: at most +0.7 % on the bow m_eq (the 6.9 g/m case brackets it). The lengths themselves belong to the string lane; not chased here.
- The cam bearing or bushing is not in the CAD (the cam bore runs on the 6X25 pin), and neither are thread-locker or the real screw lengths fitted.
- CAD material assignments are not confirmed (the export says so). The cam and clamps are 6061-T6 in the CAD; the 7075 case is in the sensitivity table.
