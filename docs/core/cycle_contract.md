# PX2 cycle timeline contract, v1.2.0

Published 2026-12-01 by CORE (task CORE-04). This is the interface between the simulations and the 3D viewer (VIS) and the shot models (BAL). VIS and BAL build against it and file a request to CORE for any field they miss (`px2ops.py request CORE "..."`). Missing fields become later CORE tasks; they are added without breaking v1 (section 9).

Code: `px2_twin/core/cycle.py` (schema), `px2_twin/core/cycle_adapters.py` (one adapter per sim and the composition). Tests: `tests/test_cycle_contract.py`. JSON Schema for non-Python readers: `docs/core/cycle_contract.schema.json` (regenerate with `python -m px2_twin.core.cycle_schema_dump`; a test fails if it is stale).

## 1. What it gives

For any point u in [0, 1] of the full cycle, one `CycleSample` with:

- the pose of every moving part in frame B (lever, midarm, carriage, nut, sear, trigger, both cams, both limb-tip clamp assemblies);
- the shape of every flexible part (four limbs, primary string in two halves, two secondary cables), and in the latch window the outlines of the carriage bushings as latch_contact places them;
- every force that acts and every contact a sim computes at that point, with where it acts;
- what is not known at that point and which lane owns it (`missing`);
- the phase, the segment and the native sim coordinate behind u.

Every value carries its `source` (the sim), its `provenance` and its `basis` (section 5.1). A value is `simulated` only where its sim solved that point of the cycle: a sim output on assumed inputs (E 35 GPa assumed, friction assumed). A sim state shown outside its sim's window, a right-side value obtained by mirroring and a motion written by the adapter are `assumed`. No value is `measured`. In the timeline of a calibrated run (`docs/core/calibration.md`) the values are still `simulated`; the note of the slot friction forces states the provenance in force of the friction coefficient (`measured input` when it was measured, `assumed input` otherwise).

Nothing is invented silently. Where no sim covers a point, the value is absent and a `missing` entry says why, or it is a held state flagged `basis: "held"`. Where two sims disagree at a hand-over, the jump is kept and listed as a `seam` (section 7); it is not smoothed.

## 2. How to get it

```python
from px2_twin.core.engine import TwinEngine, load_preset
from px2_twin.core.cycle_adapters import CycleModel
eng = TwinEngine(); res = eng.run(load_preset("frozen_2026_11_29"))
cm = CycleModel.from_result(res, engine=eng)
cm.sample(0.43)              # CycleSample
cm.timeline(n=241)           # CycleTimeline, 241 samples uniform in u (3.1 MB JSON, 1.9 MB without shapes)
cm.timeline()                # every native sim sample (1504 on the frozen preset, about 20 MB)
cm = CycleModel.from_result(res, engine=eng, shot="timeline")   # 1.2.0: launch and after_shot from shot_dynamics
cm = CycleModel.from_result(res, engine=eng, shot="dry_fire")   # 1.2.0: the dry fire, no bolt
```

`shot` (1.2.0, TWIN-5) is `None` by default: launch and after_shot stay unsimulated, exactly as in 1.1.0. `"timeline"` fills them from shot_dynamics' `timeline` (its timeline bolt, 250 gr); `"dry_fire"` fills launch from its `dry_fire_timeline`. Everything before launch is the same in every mode (tested sample for sample).

- HTTP (`px2-twin serve`): `POST /api/cycle` with `{"preset", "overrides", "cad_snapshot", "u"}` (and optionally `"shot": "timeline" | "dry_fire"`, 1.2.0; absent = as before) returns `{"contract_version", "sample"}`; with `"n"` (default 241, `null` = native) and `"include_shapes"` it returns the timeline. `GET /api/cycle/schema` returns the JSON Schemas.
- CLI: `python -m px2_twin.cli cycle [--preset P] [--set k=v] [--u U | --n N] [--no-shapes] [--out file.json]`. Without `--u` it prints the segment table and the seams.

Cost: the twin run (about 25 s on Winder, cached by the engine), then about 0.4 ms per sample.

## 3. Phases and segments

u is a presentation scale for a scrubber. The contract is defined by each segment's native coordinate; the u spans below are defaults (`DEFAULT_SPANS`) and may change without a version bump. Within a segment, u maps linearly onto the native coordinate.

| Phase | Segment | Default u | Native coordinate | Driven by | What happens |
|---|---|---|---|---|---|
| return | rest | 0.000–0.020 | dwell 0→1 | stow_kinematics (stowed), draw_force (brace), latch_contact (first frame) | Lever stowed forward, carriage stowed, string at brace |
| catch | unstow | 0.020–0.120 | stow_progress 1→0 | stow_kinematics, backwards | Carriage leaves the stowed pose; hooks rise to the string at brace |
| draw | draw | 0.120–0.380 | rear_pin_x_B −35.247 → −143.520 mm | carriage_statics, draw_force | Carriage drags the string rearward to the start of the latch window |
| latch | close | 0.380–0.500 | latch_frame 0→125 | latch_contact (approach, rear_stop), draw_force, carriage_statics | Last 40 mm to the rear stop; the carriage's closer bushing (shape `carriage_bushing_0`) closes the nut; sear drops in |
| latch | pull_away | 0.500–0.600 | latch_frame 0→127 | latch_contact (rear_stop, pull_away), draw_force | Carriage moves off the stop; string transfers to the nut |
| stow | return_cocked | 0.600–0.680 | rear_pin_x_B −143.520 → −35.247 mm | **not simulated**: carriage path written by the adapter (straight rear slot z = carriage.zR, tilt 0); latched state held from the last pull_away frame | Carriage returns forward to the catch position; nut holds the string |
| stow | tilt | 0.680–0.780 | stow_progress 0→1 | stow_kinematics, latch_contact | Carriage slides on and tilts nose-down below the string path |
| trigger_pull | trigger_pull | 0.780–0.860 | latch_frame 0→30 | latch_contact (trigger_pull), stow_kinematics, draw_force | Trigger pulled in 0.25° steps to 7.5° |
| release | release | 0.860–0.900 | latch_frame 0→51 | latch_contact (last trigger_pull frame + fire), stow_kinematics, draw_force | Sear breaks, nut opens, string leaves the nut. Quasi-static |
| launch | launch | 0.900–0.950 | progress 0→1; with `shot`: `time_s` 0 → last sample ≤ t_exit | **not simulated** by default; with `shot`: shot_dynamics timeline | String free of the nut to bolt departure (dry fire: to the nock's brace crossing) |
| after_shot | after_shot | 0.950–1.000 | progress 0→1; with `shot="timeline"`: `time_s` last launch sample → t_end | **not simulated** by default and in dry fire; with `shot="timeline"`: shot_dynamics timeline | Departure to the end of shot_dynamics' run (the stop included); ring-down past t_end not simulated |

Values are for the frozen preset; `CycleTimeline.segments` gives them for any run. `latch_frame` is the index into the latch_contact frame sequence of that segment: the sim's frames are its only strictly ordered coordinate (its `t_mm` repeats while the nut closes at the stop and stays at 120 during trigger pull and release). The physical values are in the sample scalars (`latch_t_mm`) and poses (trigger angle).

Phase names. `return` is the rest state before the cycle starts (a dwell). The motion stow_kinematics calls the return (stowed pose back up to the catch position, its `min_return_clearance_mm`) is the segment `catch.unstow`; the unloaded carriage stroke forward after latching is `stow.return_cocked`.

At every native sim sample the contract returns that sample's values exactly (bit for bit; tested). Between samples it interpolates linearly, contact points and normals included when both neighbours have one; categorical values (holder, latch_contact frame phase, a contact that exists in one neighbour only) take the nearer sample.

## 4. Composition rules

0. **The shot (1.2.0).** With `shot`, launch and after_shot are shot_dynamics' timeline samples (one 10 µs record in five: 50 µs apart, plus the last record), keyed by their own `time_s` and never recomputed: at a native sample every value is the sim's (tested for equality), between two samples linear. Launch holds the samples with `time_s` ≤ the row's `t_exit_ms` (the last separation of bolt and string); after_shot the rest, to the end of the sim's run. A dry fire stops at the nock's brace crossing (simulate() breaks inside the step that crosses): its last sample is the last record before the crossing (frozen preset 3 µs, `p2_pick` 8 µs before it) and after_shot stays unsimulated. The carriage, lever, midarm and trigger group keep their held state (stowed pose, last fire frame), `basis: "held"`. The run maxima and the brace-crossing loads, which a 50 µs sample can miss, are given exactly in a `point_results` entry `sim: "shot_dynamics"` (rule 7).

1. **Carriage pose.** catch and stow.tilt: stow_kinematics. draw: rear pin on the slot line z = carriage.zR, tilt 0 (carriage_statics' model). latch: latch_contact's rear pin and tilt. stow.return_cocked: straight slot, tilt 0. trigger_pull onward: stowed pose from stow_kinematics. latch_contact parks its own carriage at rear pin x −63.52 during trigger pull and release; that position is not used.
2. **Lever and midarm.** Joint from the sim that gives it (carriage_statics, stow_kinematics), otherwise from the crank/midarm closure `cycle_adapters.lever_joint`, which uses the same formula and branch (lower z) as both sims and reproduces their joints to < 1e-9 mm (tested).
3. **String nock point (XZ).** draw: carriage seat, rear pin + carriage.hx, z = carriage.zs. latch, trigger_pull, release: latch_contact `string_B`. stow: last pull_away frame. return and catch: brace from draw_force.
4. **Cams, limbs, string legs, string force.** draw_force looked up at the nock x. Outside draw_force's range (string x −183.643 to −38.047 on the frozen preset) they are `missing`, not clamped or extrapolated.
5. **Carriage forces.** carriage_statics at the rear-pin x, only while the hooks hold the string. The whole set it solves is listed, so the forces with `on: "carriage"` balance (ΣFx, ΣFz and the moment about the rear pin are zero at its samples, < 1e-9 of the string force; tested): `string_on_hooks` (its own `F_N` along +X at its seat, rear pin + carriage.hx, z = carriage.zs), `midarm_on_carriage`, and at each pin a slot normal along ±Z and Coulomb friction μ·|N| along +X, both applied on the slot flank the slider bears on, z = pin z − sign(N)·slot_width/2 (frozen preset: 14.9 front, 8.1 or 3.9 rear). When latch_contact says the nut holds the string they are not attached: carriage_statics assumes the string on the hooks. Outside carriage_statics' range `string_on_hooks` falls back to draw_force at the nock and the rest is `missing`.
   The set is carriage_statics' solve for a carriage at tilt 0 with both pins on the slot lines. Where the pose shown comes from latch_contact and is tilted, the force and contact points stay on the untilted pins and do not sit on the carriage drawn; every such sample says so in `notes` with the tilt and the front-pin offset. Frozen preset: 0 samples (tilt 0 wherever the set is attached). `cad_baseline`: 67 samples in latch.close, tilt up to 2.276°, front pin of the pose shown 0.441 mm in x and 0.203 mm in z from carriage_statics' pin. No sim solves the forces on the tilted carriage.
   Two string forces can coexist in one sample: scalar `string_force_N` is draw_force at the contract's nock x; scalar `carriage_F_N` is what carriage_statics solved with at its own seat x (`carriage_string_x_B`). In latch.close they differ over the whole segment (214.24 against 219.31 N at frame 0, 496.19 against 505.26 N at frame 60) because latch_contact's seat is 0.879 mm forward of carriage_statics' (section 7). Every sample where they differ by more than 0.05 N says so in `notes`.
6. **Trigger group.** latch_contact angles and contact forces. It evaluates the nut → sear → trigger force equilibrium only once its nut is latched (sear engaged) and in its trigger_pull frames. A frame it did not evaluate holds placeholders (no contact point, 0 N), and that, not the frame's phase name, is how the adapter recognises it: such a sample has `nut_sear` and `sear_trigger` with `evaluated: false`, no `trigger_breakaway_force_N`, and a `missing` entry. This covers the approach, rear_stop and fire frames and the first pull_away frames, up to the frame where the sear has taken the load (frozen preset: 46 of the 128 samples of latch.pull_away, that is the rear_stop frame and the first 45 pull_away frames, u 0.500–0.5354; in the last 15 of them, u 0.5244–0.5354, latch_contact already has the string on the nut, `nut_string` is active at 517.0 N, and the reaction at the sear is not computed: the `missing` entry says so). Between two frames the contacts are evaluated only if both frames are; nothing is interpolated from a placeholder toward a value. The finger force is a `Force` on the trigger (`trigger_finger`, scalar `trigger_finger_force_N`) only in trigger_pull frames, when the finger is on the trigger (17.67 → 0.95 N over the pull). While the bow is latched and nobody touches the trigger (the evaluated part of latch.pull_away, and stow) the same sim output is the scalar `trigger_breakaway_force_N` (17.65 N): the pull that would start to move the trigger, not a load. Outside latch_contact's window the trigger group is a held frame: its first frame during return, catch and draw, the last pull_away frame during stow, the last fire frame in launch and after_shot.
7. **slider_beam** evaluates one pose only (full draw, 145.596 mm). It is a `point_result` placed at u 0.447 (nearest latch frame by rear-pin x). `values` holds the loads it solved with (`evaluated_F_N`, `_C_N`, `_N1_N`, `_N2_N`, taken from carriage_statics), per dowel `D1_`/`D2_` `total_normal_N`, `M_max_Nmm`, `sigma_bend_MPa`, and the worst flank, bore and bending values. `line_contacts` holds its 8 flank contacts, the only loads any sim resolves along y: per flank the pin (`on_pin`: D1 = `front_pin`, D2 = `rear_pin`), `y_range_B`, `load_N`, `p_mean_MPa`, `p_peak_MPa`, `p_bore_peak_MPa`, and the CAD part name (frozen preset: D1 136.58, 140.24, 140.24, 136.58 N at y −12.5…−10.5, −7.5…−3.5, 3.5…7.5, 10.5…12.5; D2 163.22, 116.94, 116.94, 163.22 N; peak 27.44 MPa). Its y profiles (`y_mm`, `w_mm`, `q_Nmm`, `M_Nmm`, about 240 points per dowel) are not copied; read them from the sim output. The contract's own `string_force_N` at that u is 507.54 N against slider_beam's 517.01 N: the seat seam of section 7.

## 5. Conventions

- Frame B, mm, N, MPa, deg, J. +X forward, +Y LeftCam/Limb-1 side, +Z up. Every coordinate in a sample is B; the adapters convert N-frame angles (latch_contact) here and nowhere else.
- **Rigid pose.** A part point given in the part's reference geometry is placed at `origin_B + R(axis_B, angle_deg) · p_ref` (right-handed rotation). Reference implementation: `cycle.place_rigid(pose, pts_ref, plane)`.
- **XZ parts** (lever, midarm, carriage, nut, sear, trigger): `axis_B = (0, −1, 0)`. A positive angle is counter-clockwise in a side view drawn with +X right and +Z up (the view from −Y). Same sign as the carriage tilt (nose-up positive; stowed −55.1°) and `frames.c_to_b`. `origin_B.y = 0`: no sim models y; each part keeps its CAD y.
- **XY parts** (cams, limb tips): `axis_B = (0, 0, 1)`, counter-clockwise seen from above, equal to `frames.cam_to_b`. `origin_B.z` = CAD cam axle z 23.279.
- **Limb tips** (`limb_tip_left/right`): origin = last point of the limb centreline, angle = draw_force `tip_deg` (direction of the tip in XY, 0 = along +X). Everything clamped on the limb tips rides this pose and not the cam pose: `A. Cam-1/LimbClamp-*`, `ExtLimbClamp-*`, `LimbClampSpacer-*`, the `6X25` axle, their screws, and the mirror assembly. Only `LeftCam-1` (and `MirrorLeftCam-1`) turns with `cam_left` (`cam_right`). The cam axle is at `limb.axle_offset_local` (40.0, 7.76) in the tip frame; tip pose + offset reproduces the cam axle within 0.007 mm (limb points are rounded to 0.01 mm). `parts[].cad_components` names the CAD components for the cams and limb tips.
- **Right side** (cam_right, limb_tip_right, limb_right_*, string_primary_right, cable_secondary_right, strings_on_axle_right): the left side mirrored y → −y; angles change sign, the cam reference profile is the mirrored LeftCam profile. Left/right symmetry is assumed, not simulated: `basis: "mirrored"`, `provenance: "assumed"`.
- **Contacts.** `normal_B` (and `friction_direction_B`) is the direction of the force on the body named in `normal_on`: the carriage for `hook_string` and the slot contacts; the sear for `nut_sear` and the trigger for `sear_trigger` (latch_contact's `fn_ns_B`, `fn_st_B` as exported).

### 5.1 Provenance and basis

`provenance` is the North Star label (`assumed`, `simulated`, `measured`). `basis` says how the value got to this point of the cycle and is what a reader filters on:

| `basis` | Meaning | `provenance` |
|---|---|---|
| `sim` | the named sim's own output at this point (exact at its samples, linear between them) | `simulated` |
| `derived` | rigid geometry computed here from values at the same point: crank/midarm closure, the pin-wrap polyline of the left string half | that of its inputs |
| `held` | a sim output shown where that sim did not solve: outside its window, or draw_force's static state while the string is free | `assumed` |
| `mirrored` | the left-side result mirrored y → −y | `assumed` |
| `adapter` | written by the cycle adapter, no sim computes it (the carriage path in stow.return_cocked) | `assumed` |

Who is `sim` where (frozen preset, tested):

| Group | `sim` in | elsewhere |
|---|---|---|
| carriage | return, catch, draw, latch, stow.tilt | `adapter` in stow.return_cocked; `held` (stowed pose) from trigger_pull on |
| lever, midarm | as the carriage where stow_kinematics or carriage_statics gives the joint; `derived` by closure in latch (and at the draw samples outside carriage_statics' range) | `derived`/`assumed` in stow.return_cocked; `held` from trigger_pull on |
| nut, sear, trigger, their contacts | latch, trigger_pull, release (poses; the contact forces only where `evaluated`, rule 6) | `held` |
| carriage bushing outlines | latch (latch_contact `bushings_B`) | absent; use `bushings_C` with the carriage pose |
| string nock, holder | return to latch (brace, then the seat, then latch_contact), trigger_pull, release | `held` in stow |
| cams, limb tips, limbs, cables, string force (left side) | wherever the nock is `sim` and something holds the string | `held` in stow and once the string is `free` in release |
| shot (`shot` set): nock, bolt, cams, limb tips, limbs, Tp, Ts, loads (left side) | launch, after_shot (shot_dynamics) | limb shapes, tangent points and limb stress `held` past brace (beta < 0: the sim keeps the brace shape); the limb-tip origin there is `derived` from the axle and the tip angle; string legs `derived` |

A sample that contains a held value says which and why in `notes`. Segment and sample `simulated` is false when the motion that drives the segment is not a sim output: stow.return_cocked, launch, after_shot; no value in those segments is `simulated`. On the frozen preset's 1504 native samples: 46 499 values `simulated` (44 445 `sim`, 2 054 `derived`), 28 144 `assumed` (16 641 `held`, 9 989 `mirrored`, 1 514 `adapter` or derived from it).

| Part | Reference point and angle 0 | Reference geometry (`parts[].geometry_ref`) |
|---|---|---|
| lever | pivot (−229.89, 6.0); angle 0 = crank line pivot→midarm joint along +X | pivot, crank radius, grip radius |
| midarm | lever joint; angle 0 = joint→rear pin along +X | length |
| carriage | rear pin; angle 0 = upright (frame C) | front pin, closer rod, string seat in C; slider polygon; plate outline; `bushings_C` |
| nut | sim pivot (−185.99, 17.0); angle 0 = `nut_poly_rel_B` as exported | polygon; CAD pivot (−185.99, 16.0) also listed (open item, CAD-02) |
| sear, trigger | their pivots; angle 0 = their `poly_rel_B` | polygons |
| cam_left | axle (x, y, 23.279); angle = draw_force `phi_deg` | primary and secondary local profiles, track z |

**Carriage bushings.** `parts[carriage].geometry_ref.bushings_C` lists latch_contact's bushing outlines in frame C (closed polygons in XZ), in the sim's order. On the frozen preset: 0 = the closer bushing, the trimmed, non-round one that turns the nut (centroid C (5.730, 10.281), 0.83 mm from `closer_rod_C`); 1 = the Ø6 rear bushing on the rear pin. They are rigid with the carriage: place them with the carriage pose in every phase. `bushings_C_max_dev_mm` is the largest distance between that placement and the sim's own per-frame outline over its approach, rear_stop and pull_away frames: 0.001 mm on the frozen preset (the sim's rounding). In the latch segments the sim's own outlines are also given per sample as shapes `carriage_bushing_<i>` (frame B, `basis: sim`), and those are what the nut was closed with. On `cad_baseline` the two differ by up to 0.644 mm: that preset's latch_contact lets each bushing follow its slot separately instead of the carriage tilt; draw the per-sample shapes there. The slider outline `slider_poly_C` overlaps the nut in a side view because it lies in another y layer; no sim gives the y layers.

Contract angle for nut, sear, trigger = − latch_contact's `nut_deg`, `sear_deg`, `trigger_deg` (the sim turns them in frame N, x rearward).

Not in v1: the transform from these references to the CAD meshes in the Load configuration. VIS-03 needs it to drive meshes; the reference points above are CAD points, so the delta is a rotation about the same pivots. File a request if the contract should carry the Load-pose angles.

## 6. Sample fields

| Field | Content |
|---|---|
| `u`, `phase`, `segment`, `phase_progress` | where in the cycle |
| `coord_name`, `coord_value`, `coord_unit` | native sim coordinate behind u |
| `simulated` | false in stow.return_cocked, launch and after_shot (section 5.1) |
| `string_holder` | `brace`, `carriage`, `nut`, `free` (latch_contact's `slider` is `carriage`), null where not simulated |
| `poses` | `lever`, `midarm`, `carriage`, `nut`, `sear`, `trigger`, `cam_left`, `cam_right`, `limb_tip_left`, `limb_tip_right` |
| `shapes` | `limb_left_upper`, `limb_left_lower`, `limb_right_upper`, `limb_right_lower` (31-point elastica centrelines at the CAD limb z 42.5 and 4.3); `carriage_bushing_0`, `carriage_bushing_1` (latch segments only: latch_contact's bushing outlines, closed polygons in XZ at y = 0); `string_primary_left/right` (nock centre at y = 0 → cam tangent point; while the carriage holds the string: centre run to the hook pin, a 6-step arc on the Ø3 pin centred at (string x + 1.5, ±5.352) as draw_force models it, then the straight leg; cam wrap not drawn. While the nut holds the string the leg is kinked at y ±5.352 because draw_force models hook pins at every draw; the shape near the nock is then not modelled and the shape's `note` says so); `cable_secondary_left/right` (post → secondary tangent point) |
| `scalars` | `draw_mm`, `string_force_N`, `Tp_N`, `Ts_N`, `limb_sigma_MPa`, `limb_strain_pct`, `limb_energy_J`, `limb_tip_deg`, `cam_phi_deg`, `string_x_B`, `string_z_B`, `string_holder`, `lever_joint_x_B`, `lever_joint_z_B`, `latch_t_mm`, `trigger_finger_force_N` (trigger_pull only), `trigger_breakaway_force_N` (latched and evaluated, not applied), `carriage_to_string_clearance_mm`, `front_pin_x_B`, `front_pin_z_B`, `closer_rod_x_B`, `closer_rod_z_B` (catch, stow, and the stowed phases; from stow_kinematics), `carriage_<F_N, hand_N, C_N, N1_N, N2_N, p1_MPa, p2_MPa, sb1_MPa, sb2_MPa, lever_angle_deg, jam>`, `carriage_string_x_B`, `bolt` (null; 1.2.0 in the shot with a bolt: `"rigid"`). Shot only (1.2.0): `time_s`, `Tp_N`, `Ts_N`, `beta_mm` (string paid out per half from brace, the bow's coordinate), `cam_phi_deg`, `limb_tip_deg`, `limb_sigma_MPa`, `limb_strain_pct` (the static family's at that beta), `bolt_x_B` (nock end of the bolt, carried after departure), `bolt_gr`, `v_bolt_mps`, `bolt_on_string`; dry fire: `v_nock_mps` instead of the bolt values |
| `poses` (1.2.0) | `bolt` in the shot with a bolt: origin (`bolt_x_B`, 0, the nock's z), `axis_B` −Y, angle 0 = the bolt along +X; `parts[bolt].kind` becomes `rigid_xz` |
| `forces` (1.2.0) | wherever the cams are shown, per side (`_left` from the sim, `_right` mirrored): `string_tension_<side>` and `cable_tension_<side>` (on the cam at its tangent point, plan view; loading: draw_force's Tp / Ts along the leg of the shape, `basis: "derived"`; shot: Tp / Ts along the `u_primary` / `u_secondary` shot_dynamics applies them, `basis: "sim"`), `pin_load_<side>` (the cam on its axle pin, on `limb_tip_<side>` at the axle; loading: draw_force's Fx, Fy, equal to `strings_on_axle_<side>`; shot: `pin_load_xy_N`, the strings less the cam's inertia), `tip_on_limb_<side>` (the tip assembly on the limb at the limb-tip origin, on `limbs`; loading: the same Fx, Fy, quasi-static; shot: `clamp_load_xy_N`). `strings_on_axle_<side>` is not given in the shot (the strings on the cam are not the pin load there) |
| `forces` | only forces that act at this point. `string_on_hooks`, `midarm_on_carriage`, `front_pin_slot_normal`, `front_pin_slot_friction`, `rear_pin_slot_normal`, `rear_pin_slot_friction` (on carriage; a balanced set, rule 5), `string_on_nut`, `strings_on_axle_left/right` (resultant on each axle = load on the limb tips), `hand_on_lever` (value only), `trigger_finger` (value only, trigger_pull only) |
| `contacts` | `hook_string`, `nut_string`, `nut_sear`, `sear_trigger`, `front_pin_slot`, `rear_pin_slot`: `active`, `evaluated`, point, normal, `normal_on`, normal force, friction force and direction (slot contacts) |
| `missing` | item, reason, owning sim or task |
| `notes` | composition notes for that sample |

Every pose, shape, scalar, force and contact has `source`, `provenance` and `basis`. Timeline-level: `parts` (with `geometry_ref` and `cad_components`), `segments`, `seams`, `events` (segment starts, string holder changes), `point_results` (with `values` and `line_contacts`, rule 7), `sim_versions`.

Known limits of v1, each a candidate request:
- latch_contact uses friction at the nut/sear and sear/trigger contacts and exports the normals only; the friction vectors there are not in the contract. The slot friction of carriage_statics is.
- latch_contact does not evaluate the trigger-group forces between the rear stop and the frame where the sear has taken the load, including the frames where its nut already holds the string (rule 6), nor in its fire frames, where the finger is still on the trigger until the break: the finger arrow disappears at the first fire frame. Those samples have `evaluated: false` and a `missing` entry. A request to TRIG is filed.
- latch_contact does not export the bushing-to-nut contact (point, normal, force) that closes the nut; only the bushing outlines are in the contract. The y layers of the carriage parts are not modelled by any sim.
- Carriage forces exist for a carriage at tilt 0 only (rule 5).
- The top view is empty around the rear stop (frozen preset u 0.465 to 0.528, 73 native samples): draw_force stops 1.797 mm short of it (section 7). It is the peak-load point.
- If latch_contact reports the string back on its own carriage in a fire frame (its code allows it; not seen in the five presets), `string_holder` is `carriage` while the contract shows the carriage stowed: `hook_string` is then not active, no carriage force is listed, and a note says so.
- The hand-force point and direction and the trigger finger direction are not exported by their sims (value only).
- `string_on_nut` uses draw_force's force at the nock x while latch_contact applies its own constant `F_string_N` (517.0 N); both are given.
- No physical time before launch: those phases are quasi-static. In release the order of events is latch_contact's, the speeds are not; once the string is `free`, cams and limbs are draw_force's static state at latch_contact's string x (`held`), with the axle load of that static state and nothing holding the nock. With `shot` (1.2.0) launch and after_shot are in physical time (shot_dynamics); the jump at release → launch is a seam (section 7).
- Shot (1.2.0): the force of the string on the nock / bolt and the energy partition are per shot only (shot_dynamics rows), not per sample (a `missing` entry says so). The string legs are drawn to the static family's tangent point at that beta (the stretch is in Tp, not in the shape). Past t_end, and past the brace crossing in a dry fire, nothing is simulated.
- The lever, midarm and carriage have reference points and (carriage) outlines but no `cad_components` list; only cams and limb tips name their CAD components. The handle side of the lever is not described.
- carriage_statics takes its string force by interpolating draw_force's points without the brace row, so it reports 0.65 N at the catch position where draw_force has 0; the first 4 draw samples carry the two-forces note for that reason. Upstream, not changed here.

## 7. Seams on the frozen preset (findings)

From `python -m px2_twin.cli cycle`. A seam is a jump where two sources meet. All `simulated`.

| u | Between | Quantity | Before | After | Jump |
|---|---|---|---|---|---|
| 0.380 | draw → latch.close | string_x_B | −146.320 (carriage seat, hx −2.8) | −145.441 (latch_contact) | +0.879 mm |
| 0.380 | draw → latch.close | string_z_B | 25.500 (carriage.zs) | 24.813 (latch_contact) | −0.687 mm |
| 0.380 | draw → latch.close | cam_left angle / axle y | 144.946° / 95.486 | 145.748° / 96.088 | +0.802° / +0.602 mm (follows the string x jump) |
| 0.780 | stow.tilt → trigger_pull | string_x_B, string_z_B | −183.126, 24.928 | −183.124, 24.935 | +0.002, +0.007 mm (latch_contact re-solves between its pull_away and trigger_pull runs) |
| 0.380 | draw → latch.close | limb_tip_left angle / origin y | −1.233° / 88.591 | −1.002° / 89.031 | +0.231° / +0.440 mm (same cause) |
| 0.000 (wrap) | after_shot → return | nut angle | −41.718° (open after the shot) | −46.000° (latch_contact's start state) | −4.282° |
| 0.000 (wrap) | after_shot → return | sear angle | 19.692° | 20.068° | +0.376° |
| 0.000 (wrap) | after_shot → return | trigger angle | −23.984° | −23.733° | +0.251° |

**Release → launch (1.2.0, with `shot`).** latch_contact's fire frames move the string forward quasi-statically after the nut lets go (to −167.763 on the frozen preset, −168.547 on `p2_pick`), and release ends with draw_force's static state there; the shot starts from the nut-held latched x. Listed as seams: `string_x_B` (`p2_pick`: −168.547 → −183.135, −14.588 mm), the cam and limb-tip poses that follow it, and `bow_energy_above_brace_J` (`p2_pick`: 10.774 → 15.068 J; at the same x draw_force gives 15.068 J, so on the pick the whole jump is the string x, none of it the kink basis; the seam's note splits the two on any run).

Right-side seams mirror the left ones. The table is the frozen preset; other presets have others, always in `CycleTimeline.seams`. `cad_baseline` adds a carriage tilt seam: its latch_contact enters the latch window with the carriage tilted 2.276°, the draw segment (carriage_statics) has tilt 0, and so has the adapter's return stroke: +2.276° at draw → latch.close and −2.276° at latch.pull_away → stow.return_cocked.

The first is a real disagreement between the sims' carriage geometry: carriage_statics and draw_force put the string seat at rear pin + (−2.8, 19.5); latch_contact, which uses the CAD bushing outline, has it at rear pin + (−1.921, 18.813). The wrap seam is expected: the nut stays open after the shot (handoff §1) at the angle where the string left it; latch_contact starts its approach from its upper nut limit 46°.

**Coverage gaps (values `missing`, not extrapolated):**
- draw_force ends at string x −183.643 (draw 145.596 mm). latch_contact takes the string to −185.440 at the rear stop, 1.797 mm further. String force, cams and limbs are missing over the last 1.8 mm, where the hand force and the string force peak.
- carriage_statics ends at rear pin x −180.843; the rear stop is −183.520. Carriage forces are missing over the last 2.677 mm.
- The latched string sits at −183.126 (latch_contact), 0.517 mm forward of draw_force's full draw: draw_force gives 511.6 N and limb energy 19.78 J there, against 517.0 N and 20.05 J at its own full draw. The shot starts from the latched position.

## 8. Adding a sim (BAL-03, BAL-04)

Done for shot_dynamics in 1.2.0 (TWIN-5): `adapt_shot_dynamics`, selected by `shot`. A new sim gets an adapter in `cycle_adapters.py` (`adapt_<sim>`, registered in `ADAPTERS`) and a segment in `_build_segments`, by request to CORE. BAL-03's launch segment should use physical time `time_s` as its native coordinate and provide, per time step, the nock point, string and cable tensions, cam angle and axle, limb shapes and the bolt position, so the launch and after_shot segments flip to `simulated: true`, their values to `basis: "sim"`, and drop their `missing` entries. The fields already exist in the sample; a `bolt` pose and `time_s` scalar will be added as the first minor version.

## 9. Versioning

`CONTRACT_VERSION` is semver. 1.0.0 is the first version on `main`; the draft audited on 2026-12-01 (audit CORE-04 #1) was never merged and differs from it (basis flag, friction forces, `string_primary_left/right`, limb-tip poses, `trigger_breakaway_force_N`), and so does the second draft (audit CORE-04 #2: `evaluated` decided from the frame data, bushing outlines, `line_contacts`). A minor version adds fields, parts, segments or scalars; v1 readers keep working if they ignore unknown keys. A major version renames or removes a field or changes a convention in section 5. The default u spans are not part of the contract.

### 1.1.0 (CORE-05, 2026-12-01)

Added `CycleTimeline.validation` (default `null`): the audit status of every sim and the aggregation gate, the `ValidationReport` of `px2_twin.core.validation` as a dict (`sims.<name>.status` = `audited` / `changed` / `unaudited`, `audit_current`, `chain_current`, `reasons`, `audits` (newest merge first), `imported_code`, `upstream_not_current`; `gate.open`, `gate.blocking`). `POST /api/cycle` fills it; with `u` the response is `{"contract_version", "sample", "validation"}`. A timeline built in Python with `CycleModel.timeline()` leaves it `null`; call `engine.validation(cad)` for it. The viewer badges a sim whose `chain_current` is false. These are audit flags, not physical validation (NORTH_STAR section 2). See `docs/core/validation.md`.

### 1.2.0 (TWIN-5, 2026-12-04)

Additive. `CycleModel.from_result(..., shot=None | "timeline" | "dry_fire")` and `POST /api/cycle` `"shot"`: launch and after_shot from shot_dynamics' timeline (rule 0, `time_s`), the bolt pose and scalars, the dry-fire mode; forces `string_tension_`, `cable_tension_`, `pin_load_`, `tip_on_limb_<side>` in loading and in the shot; the release → launch seams; a `point_results` entry for the shot's exact run maxima. shot_dynamics 1.2.0 exports, additively, what its loads already used per timeline sample (`u_primary_xy`, `u_secondary_xy`, tangent points, limb stress and strain) and `dry_fire_timeline`; with those fields removed its output is byte-identical to 1.1.0 (tested). Default `shot=None`: the timeline before launch is unchanged sample for sample (tested against a hash of the 1.1.0 code's samples, the new force ids removed), launch and after_shot as in 1.1.0.

### TWIN-RING (2026-12-05, opt-in, version kept at 1.2.0)

Only when asked (`POST /api/twin/timeline` with `"ringdown": true`; in Python, a shot_dynamics output carrying
`ringdown` / `dry_fire_ringdown` from `px2_twin.sims.shot_dynamics.ringdown`): a segment **`after_shot.ring_down`**
(`time_s`, simulated, sources `shot_dynamics`) at the end of the cycle, after BAL-03's after_shot (bolt) or in place of
the unsimulated after_shot placeholder (dry fire). Its samples are the shot run on past BAL-03's audited end (its
`t_end`, or the dry fire's brace crossing) with BAL-03's equations, until the limb tip and the nock settle or the model
leaves its valid range (`shot.ringdown.stop_reason`). Every such sample carries the scalar **`past_audited_end`**
(`true`, with the audited end in its `source`) and a note; it has no bolt pose (the bolt is in free flight). A sample whose `beta_mm` is below -1.6 mm (the past-brace poses BAL-03.1 audited) also carries **`extrapolated_geometry`** (`true`, the beta in its `source`); the dry fire's also carry the open-finding note (DRY-PAST, `shot.ringdown.open_finding`). The segment
takes its u from after_shot's span only (`RING_SHARE` 0.8 of it with a bolt, all of it in a dry fire), so every sample
before it keeps its u; at n 241 that is about 10 samples, the native answer (`n: null`) has them all. Without the request nothing changes, byte for byte, so the version stays 1.2.0 as for TWIN-CHK and
SLIDE-CHK's optional additions: a v1 reader that ignores unknown segment names and scalars reads it unchanged.
See `docs/handoffs/TWIN-RING.md`.

### TWIN-SMOOTH (2026-12-05, opt-in, version kept at 1.2.0)

Only when asked (`POST /api/twin/timeline` with `"smooth": true`; in Python `CycleModel(..., shot=..., smooth=True)`;
needs a shot): a display layer, `px2_twin/core/cycle_smooth.py`, so the cycle plays without jumps between stages. No
physics is added; every drawn item it writes has basis `held` or `adapter` (provenance `assumed`) and says so in its
`source`:

- **release**: latch_contact's nut, sear and trigger frames as before; the string, cams, limbs, their scalars and forces
  held at the latched state (the first release frame), since latch_contact's quasi-static string travel is the stroke
  shot_dynamics plays from rest in launch. From latch_contact's frame where the string is free to the end of release,
  the drawing (poses, shapes) is blended to shot_dynamics' t = 0 state. Those samples carry the scalar
  **`blend_window`** (weight 0..1) and a note; the values shown stay the sample's own (held).
- **the bolt**: a pose `bolt` (nock end at the string point, along +X) from the first stow.tilt sample whose
  carriage is clear of the bolt (`px2_twin/core/bolt_carriage.py`, lever at 10.4° or less; Play follows the same rule)
  through trigger_pull and release
  (basis adapter / held); in `after_shot.ring_down` the ring-down run's own `bolt_x_B` (basis sim) instead of
  `missing: bolt`.
- **loop back**: return.rest is blended from the last shot sample (u 1) to the rest state over its dwell
  (`blend_window` on its samples), so the cycle closes without a snap.
- **dense shot**: with `n`, shot_dynamics' own samples are added inside launch, after_shot and ring_down, thinned so that
  a straight line between kept samples stays within 1 mm of every native sample (`cycle_smooth.thin_keys`): about 370
  samples instead of 241 with a bolt (the ring-down is otherwise about 10 samples 17 ms apart, aliased).
- **seams**: release → launch and the loop back (into return.rest) get `kind: "blended"` with a note; the replayed-travel
  marking is not used (the travel is no longer drawn twice).

Without the request nothing changes, byte for byte. The viewer (`cycle.js` frameAtV1) also blends the drawing across
segment boundaries now (drawing only; numbers stay the nearest sample's). Check: `python -m tools.twin_motion_check`.
See `docs/handoffs/TWIN-SMOOTH.md`.
