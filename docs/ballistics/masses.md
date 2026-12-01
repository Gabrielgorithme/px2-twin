# PX2 moving masses (BAL-01)

Date 2026-12-01. Lane BAL. Preset `frozen_2026_11_29` (20 × 5 mm limbs, E 35 GPa, primary +20 mm/half; 517 N, 19.76 J, 145.6 mm stroke from `draw_force`). CAD export `data/cad_exports/2026-11-30_v1` (CAD-01).

- Inputs (handoff values and estimates): `px2_twin/sims/shot_energy/moving_masses_v1.json`. Each has value, unit, provenance and source. A `range` is given for the limb density, tip assembly, cam mass, cam radius of gyration, tip-rest radius of gyration and the two strings. These have none: the 25 mm section (its band is set on the derived `limb_area`, 94.6–100 mm², section 4), the rigid tip length (the grip case of section 4 stands for it), the cam CoM and the tip-rest CoM (cases "on the axle" and ±3 mm in section 4; the tip-rest CoM carries a `range_note`), the bolt (a design variable, swept over `bolt_mass_candidates_gr`) and the whole crossbow (recoil only, not a moving mass). The ranges are documentation: `sensitivity()` does not read them, it runs `SENSITIVITY_CASES` (section 4). When the CAD export replaces an item (tip assembly, cam mass, cam k, tip-rest k) the resolved JSON carries no range for it; the band run on the CAD value is section 4's.
- Resolved values after the CAD swap, with sources: `docs/ballistics/moving_masses_resolved_frozen_2026_11_29.json`.
- Code: `px2_twin/sims/shot_energy/masses.py` (`load_mass_model`, `virtual_mass`, `sensitivity`).
- Virtual mass along the draw: `docs/ballistics/virtual_mass_frozen_2026_11_29.csv`.
- Regenerate all of it and every table below: `python -m px2_twin.sims.shot_energy.masses frozen_2026_11_29 docs/ballistics/virtual_mass_frozen_2026_11_29.csv docs/ballistics/moving_masses_resolved_frozen_2026_11_29.json`. Add `--draw-convergence` for the step-halving lines of section 3 (three more draw_force runs).

Revised 2026-12-01 after audit BAL-01 #1: the 50 mm of limb at the tip is named for what it is (section 2 and the note under it), its sensitivity case now moves the clamp grip (section 4), the override rules are strict (section 6), and the derivative window is fixed in mm of draw (section 3). No nominal number changed. Renamed: item `limb_in_clamp_length` → `limb_tip_rigid_length`, `limb_clamped_mass_per_side` → `limb_tip_rigid_mass_per_side`, term and CSV column `limb_clamped` → `limb_tip_rigid`.

Revised again 2026-12-01 after audit BAL-01 #2, override path only (section 6): a derived item is `measured` only if every input is, the preset width scaling and the snapshot free length included; an override in another unit, with an unknown key, or with a value that is not a usable number is refused. One sensitivity row added (tip clamps drawn for 25 mm limbs, section 4 and 7). No nominal number changed: the CSV and the resolved JSON regenerate byte for byte.

Revised 2026-12-01 under BAL-07 (audit BAL-01 #3, observations 1 to 3): `tip_angle_cad_load` and `tip_rest_aluminium_mass` now refuse an override like the `cad_*` records (section 6); the string range in the data file is the 4.0–6.9 g/m band that was run, not 4.0–6.0; the line above names the inputs without a range; five tests added. No nominal number changed: the CSV regenerates byte for byte, the resolved JSON differs in the two string `range` fields only.

**Provenance.** Nothing has been weighed. The CAD-01 masses are CAD volume × a material-database density, with the material the CAD assigns; the export itself labels them `assumed` (its `manifest.json → source.provenance`), so they stay `assumed` here. What the CAD adds is real geometry: part volumes, centres of mass and inertias of the parts as drawn. **Every mass below is `assumed`. The virtual masses are `simulated` (draw_force kinematics) on those assumed masses.**

## 1. What moves in the shot

From sear release to limbs settling, per side (mirror ×2; `MirrorA. Cam-3` is the mirror image of `A. Cam-1`, 63.0607 against 63.0608 g):

| Group | What it is | CAD group (groups.json) | Moves as |
|---|---|---|---|
| limb_free | 2 stacked limbs, 182 mm free length each | `limbs_Load` (part of each limb) | distributed, elastica shape from draw_force |
| limb_tip_rigid | the 50 mm of each limb, straight, past the free-length end of draw_force. The clamp grips only its last 20 mm (30 to 50) | `limbs_Load` (part of each limb) | rigid with the limb tip, as draw_force carries it |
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
| Tip rest CoM, tip frame | **(40.00, 2.58) mm** (axle at (40, 7.76)) | 3 mm toward the limb root; 3 mm outboard | assumed | CAD-01 CoM of `limb_tip_left` in the tip frame at the CAD Load tip angle −25.00° |
| Tip rest radius of gyration (CoM) | **7.86 mm** | ±30 % | assumed | CAD-01, parallel-axis sum of the 23 parts' Izz |
| Limb density | 1.90 g/cm³ | 1.80–2.05 | assumed | typical pultruded E-glass strip. The CAD assigns the same 1.90 (database value, not independent). |
| Limb section | 95.7 mm² | 94.6 (stadium) to 100 (rectangle) | assumed | 119.6 mm² for the 25 × 5 stadium × 20/25 (same width scaling draw_force uses for I). CAD-01 limb volume 34 674.9 mm³ / 290 mm sweep = 119.57 mm²: confirms the 25 mm section to 0.03 %. |
| Free length | 182 mm | | assumed | CAD snapshot `limb.free_length_mm` |
| Straight limb past the free-length end (`limb_tip_rigid_length`) | 50.00 mm | case: free up to the CAD grip | assumed | CAD-01 Load limb meshes: the limb ends 50.00 mm past the free-length end of draw_force (182 mm free, axle offset (40, 7.76)). draw_force carries it rigid with the tip. This is draw_force's convention, not the clamp grip. |
| Clamp grip on the limb (`cad_tip_clamp_grip`) | 30.00 to 50.00 mm (20 mm) | | assumed | CAD-01 meshes of the 2 LimbClamp, 2 ExtLimbClamp and 2 LimbClampSpacer in the Load pose. Cross-check only; see the note below. |
| Primary string | 5.0 g/m | 4.0–6.9 | assumed | Ø3 UHMWPE: 6.89 g/m solid × packing 0.6–0.85. The CAD models it solid (0.975 g/cm³ → 6.89 g/m), the upper end of the band. |
| Secondary cable | 5.0 g/m | 4.0–6.9 | assumed | same cord |
| Bolt | 9.979 g (154 gr) | sweep 154, 200, 250, 300, 350, 400 gr | assumed | fix list #20; no bolt in the CAD |
| Whole crossbow | 1 889.3 g | | assumed | CAD-01 `__assembly__` (hidden HandleStock excluded); fix list #10 said ~1.88 kg. Recoil only. |

**The 50 mm is not the clamp.** Measured along the limb from the free-length end, every clamp part sits between 30.00 and 50.00 mm (M4 screws at 30.5–37.5 and 42.5–49.5, beside the limb in z); the limb ends at 50.00. Nothing holds the first 30 mm. So the real limb is free for 212 mm and gripped for 20, where draw_force (and this model, which follows it) takes 182 mm free and 50 mm rigid. The effect on the masses is −0.1 % (section 4): that part of the limb moves almost as a rigid body with the tip either way. The effect on the draw curve is draw_force's (517.0 → 514.8 N, 1.000 → 0.996 % strain, `simulated`); AUD-M filed it to STR. With a CAD export the 50 mm is read from the limb mesh relative to the snapshot's free length, so if STR lengthens the free length the rigid length shortens by itself.

Physical moving mass, both sides: limbs free 132.3 g, limb tip straights 36.4 g, tip rest 87.8 g, cams 38.3 g, strings about 3.5 g (model lengths at 5 g/m). **About 298 g of bow moves to launch a 10 g bolt.**

What changed from the handoff-only estimate (the previous version of this file): the cam is lighter than estimated (19.2 against 25 g; the real outline has more relief than the hull estimate), so the tip rest is heavier (43.9 against 38 g) and sits level with the axle along the limb, 40.0 mm from the free-length end against the 30 mm assumed. That is the middle of the real clamp, which covers 30 to 50 mm. The two shifts nearly cancel: −2.1 % on the bow virtual mass at full draw.

## 3. Masses referred to the nock

For a draw rate v, KE of the moving bow = ½ m_eq(draw) v². m_eq is computed from the quasi-static draw_force solution: every point's velocity per unit draw is the derivative of its position along the solved draw points (local quadratic fit over ±2 mm of draw, i.e. ±4 samples at the 0.5 mm step, which smooths the 0.01 mm rounding of `limb_xy`).

- Limbs: 31 stations along the free length, trapezoid weights.
- Rigid bodies: m |v_CoM|² + I_CoM ω², with ω the tip angle rate (limb_tip_rigid, tip_rest) or the absolute cam angle rate (cam). The CAD CoMs are fixed in the body frames, so they follow the draw_force poses of the preset.
- Strings: straight spans, material fixed at the nock (primary) or anchor post (secondary): μ(L|v₀|² + L² v₀·ė + L³/3 |ė|²); the wrapped piece moves with the axle plus ω × r at the tangent radius; the primary piece between the centreline and the hook pin moves with the nock.

Bow m_eq, both sides, g (`simulated` on `assumed` CAD-01 masses):

| term | draw 2.1 | 25 | 50 | 75 | 100 | 125 | 145.6 (full) |
|---|---|---|---|---|---|---|---|
| limb_free | 0.01 | 0.26 | 1.22 | 3.20 | 6.28 | 9.90 | 12.79 |
| limb_tip_rigid | 0.00 | 0.47 | 2.23 | 5.90 | 11.75 | 19.14 | 25.87 |
| tip_rest | 0.01 | 1.39 | 6.56 | 17.40 | 34.77 | 56.90 | 77.38 |
| cam | 0.01 | 0.80 | 3.77 | 9.95 | 19.73 | 31.60 | 41.62 |
| string_primary | 0.46 | 0.48 | 0.60 | 0.88 | 1.33 | 1.85 | 2.20 |
| string_secondary | 0.00 | 0.01 | 0.04 | 0.12 | 0.26 | 0.48 | 0.71 |
| **bow total** | **0.49** | **3.42** | **14.41** | **37.44** | **74.13** | **119.87** | **160.57** |

Handoff-only values, same kinematics (for comparison): bow total 0.49 / 3.38 / 14.33 / 37.51 / 75.04 / 122.35 / **164.00** g.

What it says:

- At full draw the bow is **16.1 × the 154 gr bolt** referred to the nock. 90 % of it is the tip: tip rest 48 %, cam 26 %, the 50 mm limb tip straight 16 %. The free limbs are 8 %, strings 1.8 %.
- The reason is the reverse-draw geometry: the axle moves 0.94 mm per mm of draw at full draw (axle travel 64 mm laterally over the 145.6 mm stroke), and the cam turns 0.0213 rad/mm. Near brace both fall to zero, because the string length changes only to second order there.
- The tip assembly (fix list #21, parked "lighten once it works") is the largest lever on launch efficiency the masses offer. In it, 19.7 g per side is steel: the 6X25 pin (5.4 g) and the four M4x12 with nuts and washers (12.4 g). The M4 screw heads sit 8 mm and the nuts 16 mm from the axle, so swapping them for aluminium or titanium cuts tip mass almost one for one. The last 50 mm of each limb (18.2 g per side) moves almost at tip speed too, whether it is counted rigid or free (section 4, grip case).

Convergence, two separate things:

- Derivative window at the nominal 0.5 mm step (±1 / ±2 / ±4 mm, i.e. 2 / 4 / 8 samples): bow total at full draw 160.60 / 160.57 / 160.69 g, at 50 mm 14.41 / 14.41 / 14.42 g. Change ≤ 0.07 %.
- draw_force itself, draw step halved twice and elastica steps doubled twice (0.5 mm / 60, 0.25 / 120, 0.125 / 240), window kept at ±2 mm: full draw 160.572 / 160.590 / 160.604 g, 100 mm 74.126 / 74.119 / 74.125 g, 50 mm 14.411 / 14.412 / 14.415 g. Change +0.02 % at full draw, all in the free-limb term (12.794 / 12.811 / 12.826 g); the rigid terms do not move. The elastica step count alone changes nothing to 0.001 g.
- Why the window is in mm and not in samples: `limb_xy` is rounded to 0.01 mm. With the window left at ±4 samples the 0.125 mm run gave 13.22 g for the free limbs at full draw (one-sided stencil over 0.5 mm, rounding noise squared into the kinetic energy), and ±2 samples at 0.25 mm gave 13.68 g. The first version of this model had that dependence on the step; the code now sets the sample count from the step. At ±2 mm and wider the full-draw free-limb term stays within 12.79–12.91 g at every step tried (±0.04 % on the total): that scatter is the floor set by the rounding, not by the step.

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
| tip rest CoM 3 mm toward the limb root / 3 mm outboard | 14.16 / 14.42 | 72.76 / 74.22 | 157.39 / 160.93 | −2.0 / +0.2 % |
| tip rest k −30 / +30 % | 14.40 / 14.42 | 74.08 / 74.19 | 160.45 / 160.73 | −0.1 / +0.1 % |
| strings 4.0 / 6.9 g/m | 14.28 / 14.65 | 73.81 / 74.73 | 159.99 / 161.68 | −0.4 / +0.7 % |
| limb section 94.6 (stadium) / 100 mm² (rectangle) | 14.37 / 14.57 | 73.93 / 74.94 | 160.15 / 162.32 | −0.3 / +1.1 % |
| tip clamps 5 mm narrower, for the 20 mm limbs of the preset: tip −2.46 g per side, CoM kept | 14.04 | 72.18 | 156.24 | −2.7 % |
| limb free up to the CAD clamp grip: 212 mm free, 20 mm rigid, axle offset (10, 7.76), draw_force rerun | 14.43 | 74.19 | 160.40 | −0.1 % |

The grip case replaces the "limb in clamp 40 / 60 mm" row of the first version (−4.2 / +4.8 %). That row did not move the grip: it made the limb itself 10 mm shorter or longer past its end, and the CAD limb ends at 50.00 mm. It is withdrawn. Term by term at full draw, as modelled → with the CAD grip: limb_free 12.79 → 25.68 g, limb_tip_rigid 25.87 → 12.76 g, tip_rest 77.38 → 77.40 g, cam 41.62 → 41.66 g. The 30 mm of limb changes column and keeps its speed.

Why these bands: ±10 % on the tip covers machining, the real bearing/bushing in the cam (not in the CAD), thread-locker and the screw lengths actually fitted. 7075 vs 6061: the North Star says 7075/6061 sandwich and the CAD assigns 6061 to the cam and clamps; which one is built is not recorded. The limb section depends on how the strip is ripped from stock (question G-03, open). The CoM and k bands are wider than the CAD warrants on purpose; they show these inputs barely matter.

The clamp row (seen by AUD-W, audit #2): the CAD tip clamps are drawn for 25 mm limbs (limb z 30.00 to 55.00; each LimbClamp 8.506 g, z 27.88 to 62.50, 34.62 mm) and the preset limbs are 20 mm. The limb mass is scaled to 20 mm here; the 43.9 g tip rest is the 25 mm clamp as drawn. If both LimbClamps are shortened by the same 5 mm at constant section the tip loses 2 × 8.506 × 5 / 34.62 = 2.46 g per side (`assumed`, an upper bound: no 20 mm clamp exists in the CAD, and pin, screws and spacers are kept). That is −2.7 % on the bow virtual mass, inside the ±10 % tip band. The nominal stays on the CAD as drawn.

With the CAD in, the band on the bow virtual mass is set by, in order: the tip assembly mass (±4.8 % for ±10 %), the 7075 case (+2.1 %), the limb density (−1.3 / +1.9 %) and the limb section (−0.3 / +1.1 %). About ±5 % in all, down from ±10 % with handoff estimates. Where the clamp grips the limb is not one of them (−0.1 %). One weighing of an A. Cam assembly settles the first two together.

## 5. A finding for BAL-02 (preliminary, scratch, `simulated`)

**Superseded by BAL-02** (`docs/ballistics/shot_energy.md`): the rigid-string figure now has a generator (`energy.py`, `launch(..., ea_n=None)`) and is reported there as an upper bound only (95.4 % at 154 gr from the latched position, 8.13 ms to brace). BAL-02 carries string elasticity as asked below: 84.6 % at 154 gr at EA 300 kN (simulated, EA assumed), still an upper estimate. The text below is kept as written.

A one-degree-of-freedom launch with the handoff masses (164 g, within 2 % of the CAD-01 value), a rigid string and quasi-static limbs (Lagrange: (m_b + m_eq) ẍ + ½ m_eq′ ẋ² + F(x) = 0, bolt free when ẍ changes sign) returns 95 % efficiency at 154 gr (61.5 m/s, 202 fps), 97 % at 250 gr, 98 % at 400 gr. That is not credible: pistol crossbows run around 60–75 %. Because m_eq falls to 0.5 g at brace, the rigid-string model hands all the tip kinetic energy back to the bolt. Losses come from what that model leaves out: string and cable stretch (the cam can't stop the tips through a string with finite stiffness when the geometric ratio goes to zero), limb vibration modes beyond the static shape, and friction. BAL-02 must carry at least string elasticity, or it will report a number above the truth. This run is not a deliverable; it was used only to check that the m_eq magnitudes give a sane trajectory (7.9 ms launch at 154 gr; AUD-M's own integration gives the same efficiencies and speed and 8.2 ms, the difference being how the last 2 mm to brace are extrapolated). It has no generator in the repository; BAL-02 replaces it.

## 6. The CAD swap and how it was checked

- `load_mass_model(design, cad, cad_export="auto")` takes the newest `data/cad_exports/<id>/` holding `mass_properties.json`. With `groups.json` it uses the export's own groups (`cam_left`, `limb_tip_left`); without, every component under `A. Cam-1`. With `transforms.json` the cam frame and the tip angle come from the CAD Load pose; without, from the snapshot and a caller-given tip angle. `cad_export=None` gives the handoff-only model.
- **Cam frame.** The LeftCam part frame in Load has its origin at (−69.259, 47.317) and its x axis at 79.921°: the snapshot's Load axle and φ to 0.0004 mm and 0.00002°. So the CAD CoM goes straight into the draw_force cam frame. The difference is kept as `cad_pose_vs_snapshot` so a later export that drifts from the snapshot shows it.
- **Tip frame.** The CAD Load pose is the pre-derating design, not the preset's full draw (axle (−69.26, 47.32) against draw_force (−65.78, 64.98)), so the tip angle is read from the CAD, not from draw_force: x axis of `LimbClamp-1` at 155.00°, reversed: −25.00°. Checked on the Load limb mesh: its last straight segment (50.00 mm long, of which the clamp grips the last 20) runs at −25.00°, and the axle sits at (40.00, 7.75) from the segment start in that frame, against the snapshot's axle offset (40, 7.76) (`test_cad01_tip_frame_matches_limb_mesh`). The earlier code placed CAD CoMs with the draw_force full-draw angle (−13.12°); that would have rotated the tip-rest CoM by 12°.
- **Inertia.** Izz about each part's CoM from `inertia_com_B_gmm2[2][2]`; the cam and clamp z axes are parallel to B z in Load (rotation rows checked), so Izz is the plan-view inertia. Parts are combined with the parallel-axis rule. Suppressed parts (mass `null`) and subassembly rows are skipped.
- Limb density, string density and the bolt stay hand-set: the CAD has no trustworthy density for pultruded glass or Dyneema (it uses 1.90 and solid 0.975 database values), and no bolt.
- **Limb end and clamp grip.** `limb_tip_rigid_length` and `cad_tip_clamp_grip` are read from the Load meshes of the limbs and of the six clamp parts, projected on the tip tangent from the free-length end (`test_cad01_tip_clamp_grip`).
- **Measurements and what-ifs.** `overrides={"cam_mass": {"value": .., "provenance": "measured", "source": ".."}}` replaces any item. The rules, each with a test:
  - provenance (`assumed`, `simulated` or `measured`) and a source are mandatory; an override without them raises. Nothing is labelled `measured` by default. (The first version defaulted to `measured`; audit finding 2.)
  - an unknown item name raises, so a typo cannot pass silently.
  - an override of a derived item takes effect: `cam_I_axle` (a measured cam inertia; the radius of gyration is reset to √(I/m)), `tip_rest_mass` (the tip total is reset to cam + rest), `limb_area`, `limb_free_mass_per_side`, `limb_tip_rigid_mass_per_side`. (The first version recomputed them and dropped the override without a word.)
  - overriding both members of a pair with values that disagree raises; so does a cam inertia below m·|c|².
  - derived values keep the weakest label among **all** their inputs, including the ones that are not items of the mass file. Two of those exist and both are `assumed`: the width scaling of the section (25 mm stock section × 20/25, or the stadium / rectangle formula, from the DesignSpec) and the free length (CadSnapshot, draw_force's convention; the CAD limb is free for 212 mm, section 2). So `limb_area` and `limb_free_mass_per_side` stay `assumed` even with every mass-file input `measured`, and `limb_tip_rigid_mass_per_side` with them through the section. A measured section of the 20 mm strip is entered as `limb_area`; a weighed limb as `limb_free_mass_per_side` / `limb_tip_rigid_mass_per_side`. (Before audit #2 a measured 25 mm stock section made the 20 mm section and the free limb mass `measured`.)
  - values are in the item's own unit (g, g/cm³, g/m, mm, mm², g·mm²; the bolt in g, not grains). Nothing is converted. A `unit` key is optional; if it differs from the item's unit the override raises. Any key other than `value`, `provenance`, `source`, `unit` raises. (Before audit #2 "300 gr" was stored as typed and computed as 300 g.)
  - a value must be a finite number; masses, densities, lengths, areas and inertias must be > 0; a CoM keeps its two components. The `cad_*` records read from the export are not inputs and cannot be overridden. Nor can `tip_angle_cad_load` and `tip_rest_aluminium_mass` (BAL-07): the angle places `tip_rest_com_local` and the clamp grip inside the CAD swap, before any override is read, and the aluminium mass feeds only the 7075 case. Before, an angle of −13.12° `measured` was shown as such while the CoM stayed at (40.000, 2.576), placed at −25.00°. To move the tip-rest CoM, override `tip_rest_com_local`.
  - `cam_mass` and `tip_assembly_total` are separate inputs. A heavier cam entered alone leaves the total where it is, so the tip rest gets lighter by the same amount. Enter both, or enter `tip_rest_mass` (the total then follows).
- The cheap weighings that settle most of the band: one A. Cam assembly (±5 %), one limb strip of known length, 1 m of string, the bolt.
- **One chronograph reading** (bolt speed at a known bolt mass) does not calibrate these masses. It calibrates the efficiency of BAL-02/03, i.e. the losses in section 5, once the masses are weighed.

## 7. Limits of this model and open points

- Plan view only, like draw_force. The z offsets of the two string tracks (25.51 and 21.29) and of the stacked limbs (z 42.5 and 4.3) do not enter the kinetic energy of in-plane motion. Out-of-plane motion is not modelled.
- Quasi-static shapes: the limb shape at each draw is the static elastica. Limb modes are BAL-03's.
- The first solved point is 2.1 mm behind brace. There the bow m_eq is 0.49 g, almost all primary string.
- The full-draw value is taken with a one-sided derivative on `limb_xy` rounded to 0.01 mm. AUD-W reran draw_force with the rounding switched off (scratch, audit #2): 160.63 g at every step and window, against 160.57 g here (0.04 % low, all in the free-limb term). If draw_force exposes unrounded limb shapes the window question goes away.
- The tip clamps in the CAD are for 25 mm limbs, the preset limbs are 20 mm (section 4, clamp row: at most −2.46 g per side, −2.7 %). Request `CAD-1796091403`.
- **String lengths disagree with the CAD.** The CAD Load string parts are 461 mm (primary, 3 260.6 mm³ / 7.069 mm²) and 579 mm (secondary, both cables); draw_force carries 2 × 186.5 = 373 mm and 2 × 165 = 330 mm. Probably loops, servings and wraps around posts that the CAD string bodies include and the draw_force lengths do not. Mass effect: at most +0.7 % on the bow m_eq (the 6.9 g/m case brackets it). The lengths themselves belong to the string lane; not chased here.
- The cam bearing or bushing is not in the CAD (the cam bore runs on the 6X25 pin), and neither are thread-locker or the real screw lengths fitted.
- The hand-set inputs live in `moving_masses_v1.json` in the sim folder and `overrides` is a function argument. Neither is linked to the twin's `CalibrationData` layer yet, so "one measurement updates everything" does not reach these masses until CORE makes that link (request filed).
- The limb between the free-length end and the clamp (30 mm) is carried rigid, as in draw_force. See section 2; −0.1 % on the masses.
- CAD material assignments are not confirmed (the export says so). The cam and clamps are 6061-T6 in the CAD; the 7075 case is in the sensitivity table.
