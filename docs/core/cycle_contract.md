# PX2 cycle timeline contract, v1.0.0

Published 2026-12-01 by CORE (task CORE-04). This is the interface between the simulations and the 3D viewer (VIS) and the shot models (BAL). VIS and BAL build against it and file a request to CORE for any field they miss (`px2ops.py request CORE "..."`). Missing fields become later CORE tasks; they are added without breaking v1 (section 9).

Code: `px2_twin/core/cycle.py` (schema), `px2_twin/core/cycle_adapters.py` (one adapter per sim and the composition). Tests: `tests/test_cycle_contract.py`. JSON Schema for non-Python readers: `docs/core/cycle_contract.schema.json` (regenerate with `python -m px2_twin.core.cycle_schema_dump`; a test fails if it is stale).

## 1. What it gives

For any point u in [0, 1] of the full cycle, one `CycleSample` with:

- the pose of every moving part in frame B (lever, midarm, carriage, nut, sear, trigger, both cams);
- the shape of every flexible part (four limbs, primary string, two secondary cables);
- every force and contact a sim computes at that point, with where it acts;
- what is not known at that point and which lane owns it (`missing`);
- the phase, the segment and the native sim coordinate behind u.

Every value carries its `source` (the sim) and `provenance`. All values are `simulated` today: they are sim outputs on assumed inputs (E 35 GPa assumed, friction assumed). No value is `measured`.

Nothing is invented. Where no sim covers a point, the value is absent and a `missing` entry says why. Where two sims disagree at a hand-over, the jump is kept and listed as a `seam` (section 7); it is not smoothed.

## 2. How to get it

```python
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.cycle_adapters import CycleModel
eng = TwinEngine(); res = eng.run(load_preset("frozen_2026_11_29"))
cm = CycleModel.from_result(res, engine=eng)
cm.sample(0.43)              # CycleSample
cm.timeline(n=241)           # CycleTimeline, 241 samples uniform in u (2.3 MB JSON, 1.4 MB without shapes)
cm.timeline()                # every native sim sample (1504 on the frozen preset, about 15 MB)
```

- HTTP (`px2-twin serve`): `POST /api/cycle` with `{"preset", "overrides", "cad_snapshot", "u"}` returns `{"contract_version", "sample"}`; with `"n"` (default 241, `null` = native) and `"include_shapes"` it returns the timeline. `GET /api/cycle/schema` returns the JSON Schemas.
- CLI: `python -m px2_twin.cli cycle [--preset P] [--set k=v] [--u U | --n N] [--no-shapes] [--out file.json]`. Without `--u` it prints the segment table and the seams.

Cost: the twin run (about 25 s on Winder, cached by the engine), then about 0.4 ms per sample.

## 3. Phases and segments

u is a presentation scale for a scrubber. The contract is defined by each segment's native coordinate; the u spans below are defaults (`DEFAULT_SPANS`) and may change without a version bump. Within a segment, u maps linearly onto the native coordinate.

| Phase | Segment | Default u | Native coordinate | Driven by | What happens |
|---|---|---|---|---|---|
| return | rest | 0.000–0.020 | dwell 0→1 | stow_kinematics (stowed), draw_force (brace), latch_contact (first frame) | Lever stowed forward, carriage stowed, string at brace |
| catch | unstow | 0.020–0.120 | stow_progress 1→0 | stow_kinematics, backwards | Carriage leaves the stowed pose; hooks rise to the string at brace |
| draw | draw | 0.120–0.380 | rear_pin_x_B −35.247 → −143.520 mm | carriage_statics, draw_force | Carriage drags the string rearward to the start of the latch window |
| latch | close | 0.380–0.500 | latch_frame 0→125 | latch_contact (approach, rear_stop), draw_force, carriage_statics | Last 40 mm to the rear stop; bushing closes the nut; sear drops in |
| latch | pull_away | 0.500–0.600 | latch_frame 0→127 | latch_contact (rear_stop, pull_away), draw_force | Carriage moves off the stop; string transfers to the nut |
| stow | return_cocked | 0.600–0.680 | rear_pin_x_B −143.520 → −35.247 mm | straight rear slot (z = carriage.zR, tilt 0), latch_contact (last pull_away frame) | Carriage returns forward to the catch position; nut holds the string |
| stow | tilt | 0.680–0.780 | stow_progress 0→1 | stow_kinematics, latch_contact | Carriage slides on and tilts nose-down below the string path |
| trigger_pull | trigger_pull | 0.780–0.860 | latch_frame 0→30 | latch_contact (trigger_pull), stow_kinematics, draw_force | Trigger pulled in 0.25° steps to 7.5° |
| release | release | 0.860–0.900 | latch_frame 0→51 | latch_contact (last trigger_pull frame + fire), stow_kinematics, draw_force | Sear breaks, nut opens, string leaves the nut. Quasi-static |
| launch | launch | 0.900–0.950 | progress 0→1 | **not simulated** (BAL-03) | String free of the nut to bolt departure |
| after_shot | after_shot | 0.950–1.000 | progress 0→1 | **not simulated** (BAL-04) | Limbs, cams, strings settle |

Values are for the frozen preset; `CycleTimeline.segments` gives them for any run. `latch_frame` is the index into the latch_contact frame sequence of that segment: the sim's frames are its only strictly ordered coordinate (its `t_mm` repeats while the nut closes at the stop and stays at 120 during trigger pull and release). The physical values are in the sample scalars (`latch_t_mm`) and poses (trigger angle).

At every native sim sample the contract returns that sample's values exactly (bit for bit; tested). Between samples it interpolates linearly; categorical values (holder, contact on/off, contact point) take the nearer sample.

## 4. Composition rules

1. **Carriage pose.** catch and stow.tilt: stow_kinematics. draw: rear pin on the slot line z = carriage.zR, tilt 0 (carriage_statics' model). latch: latch_contact's rear pin and tilt. stow.return_cocked: straight slot, tilt 0. trigger_pull onward: stowed pose from stow_kinematics. latch_contact parks its own carriage at rear pin x −63.52 during trigger pull and release; that position is not used.
2. **Lever and midarm.** Joint from the sim that gives it (carriage_statics, stow_kinematics), otherwise from the crank/midarm closure `cycle_adapters.lever_joint`, which uses the same formula and branch (lower z) as both sims and reproduces their joints to < 1e-9 mm (tested).
3. **String nock point (XZ).** draw: carriage seat, rear pin + carriage.hx, z = carriage.zs. latch, trigger_pull, release: latch_contact `string_B`. stow: last pull_away frame. return and catch: brace from draw_force.
4. **Cams, limbs, string legs, string force.** draw_force looked up at the nock x. Outside draw_force's range (string x −183.643 to −38.047 on the frozen preset) they are `missing`, not clamped or extrapolated.
5. **Carriage forces** (slot normals N1 front pin / N2 rear pin, midarm tension, hand force, flank pressures, pin bending). carriage_statics at the rear-pin x, only while the hooks hold the string. When latch_contact says the nut holds it, they are not attached: carriage_statics assumes the string on the hooks.
6. **Trigger group.** latch_contact angles and contact forces. In launch and after_shot it is held at the last fire frame.
7. **slider_beam** evaluates one pose only (full draw, 145.596 mm). It is a `point_result` placed at u 0.447 (nearest latch frame by rear-pin x).

## 5. Conventions

- Frame B, mm, N, MPa, deg, J. +X forward, +Y LeftCam/Limb-1 side, +Z up. Every coordinate in a sample is B; the adapters convert N-frame angles (latch_contact) here and nowhere else.
- **Rigid pose.** A part point given in the part's reference geometry is placed at `origin_B + R(axis_B, angle_deg) · p_ref` (right-handed rotation). Reference implementation: `cycle.place_rigid(pose, pts_ref, plane)`.
- **XZ parts** (lever, midarm, carriage, nut, sear, trigger): `axis_B = (0, −1, 0)`. A positive angle is counter-clockwise in a side view drawn with +X right and +Z up (the view from −Y). Same sign as the carriage tilt (nose-up positive; stowed −55.1°) and `frames.c_to_b`. `origin_B.y = 0`: no sim models y; each part keeps its CAD y.
- **XY parts** (cams): `axis_B = (0, 0, 1)`, counter-clockwise seen from above, equal to `frames.cam_to_b`. `origin_B.z` = CAD cam axle z 23.279.
- **Right side** (cam_right, limb_right_*, cable_secondary_right): the left side mirrored y → −y; cam_right angle = −phi, its reference profile is the mirrored LeftCam profile. Left/right symmetry is assumed, not simulated; the `source` says so.

| Part | Reference point and angle 0 | Reference geometry (`parts[].geometry_ref`) |
|---|---|---|
| lever | pivot (−229.89, 6.0); angle 0 = crank line pivot→midarm joint along +X | pivot, crank radius, grip radius |
| midarm | lever joint; angle 0 = joint→rear pin along +X | length |
| carriage | rear pin; angle 0 = upright (frame C) | front pin, closer rod, string seat in C; slider polygon; plate outline |
| nut | sim pivot (−185.99, 17.0); angle 0 = `nut_poly_rel_B` as exported | polygon; CAD pivot (−185.99, 16.0) also listed (open item, CAD-02) |
| sear, trigger | their pivots; angle 0 = their `poly_rel_B` | polygons |
| cam_left | axle (x, y, 23.279); angle = draw_force `phi_deg` | primary and secondary local profiles, track z |

Contract angle for nut, sear, trigger = − latch_contact's `nut_deg`, `sear_deg`, `trigger_deg` (the sim turns them in frame N, x rearward).

Not in v1: the transform from these references to the CAD meshes in the Load configuration. VIS-03 needs it to drive meshes; the reference points above are CAD points, so the delta is a rotation about the same pivots. File a request if the contract should carry the Load-pose angles.

## 6. Sample fields

| Field | Content |
|---|---|
| `u`, `phase`, `segment`, `phase_progress` | where in the cycle |
| `coord_name`, `coord_value`, `coord_unit` | native sim coordinate behind u |
| `simulated` | false in launch and after_shot |
| `string_holder` | `brace`, `carriage`, `nut`, `free` (latch_contact's `slider` is `carriage`), null where not simulated |
| `poses` | `lever`, `midarm`, `carriage`, `nut`, `sear`, `trigger`, `cam_left`, `cam_right` |
| `shapes` | `limb_left_upper`, `limb_left_lower`, `limb_right_upper`, `limb_right_lower` (31-point elastica centrelines at the CAD limb z 42.5 and 4.3); `string_primary` (right tangent point → right hook pin y → left hook pin y → left tangent point; straight legs, cam wrap not drawn); `cable_secondary_left/right` (post → secondary tangent point) |
| `scalars` | `draw_mm`, `string_force_N`, `Tp_N`, `Ts_N`, `limb_sigma_MPa`, `limb_strain_pct`, `limb_energy_J`, `limb_tip_deg`, `cam_phi_deg`, `string_x_B`, `string_z_B`, `string_holder`, `lever_joint_x_B`, `lever_joint_z_B`, `latch_t_mm`, `trigger_finger_force_N`, `carriage_to_string_clearance_mm`, `front_pin_x_B`, `front_pin_z_B`, `closer_rod_x_B`, `closer_rod_z_B` (catch, stow, and the stowed phases; from stow_kinematics), `carriage_<hand_N, C_N, N1_N, N2_N, p1_MPa, p2_MPa, sb1_MPa, sb2_MPa, lever_angle_deg, jam>`, `bolt` (null) |
| `forces` | `string_on_hooks` (on carriage), `string_on_nut`, `strings_on_axle_left/right` (resultant on each axle = load on the limb tips), `midarm_on_carriage`, `front_pin_slot_normal`, `rear_pin_slot_normal`, `hand_on_lever` (value only), `trigger_finger` (value only) |
| `contacts` | `hook_string`, `nut_string`, `nut_sear`, `sear_trigger`, `front_pin_slot`, `rear_pin_slot`: active flag, point, normal, normal force |
| `missing` | item, reason, owning sim or task |
| `notes` | composition notes for that sample |

Timeline-level: `parts`, `segments`, `seams`, `events` (segment starts, string holder changes), `point_results`, `sim_versions`.

Known limits of v1, each a candidate request: friction forces are not listed separately (μ is in the note); the hand-force point and direction and the trigger finger direction are not exported by their sims; `string_on_nut` uses draw_force's force at the nock x while latch_contact applies its own constant `F_string_N` (517.0 N), both are given; no physical time anywhere (all modelled phases are quasi-static).

## 7. Seams on the frozen preset (findings)

From `python -m px2_twin.cli cycle`. A seam is a jump where two sources meet. All `simulated`.

| u | Between | Quantity | Before | After | Jump |
|---|---|---|---|---|---|
| 0.380 | draw → latch.close | string_x_B | −146.320 (carriage seat, hx −2.8) | −145.441 (latch_contact) | +0.879 mm |
| 0.380 | draw → latch.close | string_z_B | 25.500 (carriage.zs) | 24.813 (latch_contact) | −0.687 mm |
| 0.380 | draw → latch.close | cam_left angle / axle y | 144.946° / 95.486 | 145.748° / 96.088 | +0.802° / +0.602 mm (follows the string x jump) |
| 0.780 | stow.tilt → trigger_pull | string_x_B, string_z_B | −183.126, 24.928 | −183.124, 24.935 | +0.002, +0.007 mm (latch_contact re-solves between its pull_away and trigger_pull runs) |
| 0.000 (wrap) | after_shot → return | nut angle | −41.718° (open after the shot) | −46.000° (latch_contact's start state) | −4.282° |

The first is a real disagreement between the sims' carriage geometry: carriage_statics and draw_force put the string seat at rear pin + (−2.8, 19.5); latch_contact, which uses the CAD bushing outline, has it at rear pin + (−1.921, 18.813). The wrap seam is expected: the nut stays open after the shot (handoff §1) at the angle where the string left it; latch_contact starts its approach from its upper nut limit 46°.

**Coverage gaps (values `missing`, not extrapolated):**
- draw_force ends at string x −183.643 (draw 145.596 mm). latch_contact takes the string to −185.440 at the rear stop, 1.797 mm further. String force, cams and limbs are missing over the last 1.8 mm, where the hand force and the string force peak.
- carriage_statics ends at rear pin x −180.843; the rear stop is −183.520. Carriage forces are missing over the last 2.677 mm.
- The latched string sits at −183.126 (latch_contact), 0.517 mm forward of draw_force's full draw: draw_force gives 511.6 N and limb energy 19.78 J there, against 517.0 N and 20.05 J at its own full draw. The shot starts from the latched position.

## 8. Adding a sim (BAL-03, BAL-04)

A new sim gets an adapter in `cycle_adapters.py` (`adapt_<sim>`, registered in `ADAPTERS`) and a segment in `_build_segments`, by request to CORE. BAL-03's launch segment should use physical time `time_s` as its native coordinate and provide, per time step, the nock point, string and cable tensions, cam angle and axle, limb shapes and the bolt position, so the launch and after_shot segments flip to `simulated: true` and drop their `missing` entries. The fields already exist in the sample; a `bolt` pose and `time_s` scalar will be added as the first minor version.

## 9. Versioning

`CONTRACT_VERSION` is semver. A minor version adds fields, parts, segments or scalars; v1 readers keep working if they ignore unknown keys. A major version renames or removes a field or changes a convention in section 5. The default u spans are not part of the contract.
