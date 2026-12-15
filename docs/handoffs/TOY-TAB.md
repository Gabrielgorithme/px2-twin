# TOY-TAB: the cocking tables Play mode runs on

## In plain words
The server can now hand the browser everything it needs to move the bow under the lever without running a sim:
one small file per build (`GET /api/twin/toy_pack?build=p2_sized&part=cocking`, also `p2_pick`). It covers the whole
lever stroke, from the stowed lever to the rear stop, with no hole: the string force, the cable tensions, the loads
on the limb tips and clamps, the limb strain and energy, the cam angle, the limb, string and cable shapes, the
carriage pose, the lever angle, and the hand force on the lever in three versions: pulling the lever back, letting it
come forward, and with no friction at all (the part that goes into the limbs).

Every number in it comes from the build's own sims, solved at each table point. Between table points the browser
interpolates; how far that is from the sim was measured at the points halfway between, where the error is largest,
by solving the sims there too. Every quantity is within the plan's error budget (0.1 % of its peak, floors 0.02 mm,
0.02 deg, 0.1 N), most by a factor 10 to 100. If a future build ever misses that budget, the server refuses to serve
the pack and says which quantity, its budget and its measured error; a test checks that refusal with a deliberately
coarse table.

What it gives on p2_sized (simulated, mu 0.2 assumed): hand force peak 88.41 N pulling (draw 116.2 mm), 72.42 N
without friction, 56.87 N letting the lever come back; at full draw 62.90 / 48.96 / 35.67 N; string 380.64 N at full
draw and 399.17 N at the rear stop. The lever comes back by itself everywhere: the returning hand force never
reaches zero (at least 0.53 of the pulling one), so friction does not hold the lever anywhere on the hooks.

No browser work in this task; no existing endpoint, sim output or check changed.

## What was built
- `px2_twin/twin/toy_pack.py`: the bake (`solve_cocking` -> `build_cocking`), the error measurement (`make_table`),
  the refusal (`refusals`, `assert_servable`, `ToyPackRefused`), the cache (`pack_path`, `get_pack`) and the lever
  closure (`lever_closure`, `lever_joint`) written as the browser will run it. `BAKERS` takes the later parts
  (`latch`, `trigger`, `shot`) in the same format.
- `px2_twin/sims/carriage_statics/return_stroke.py`: `solve_point_sense(design, xR, F, sense)`, the same 3x3 statics
  as `_solve_point` with mu times sense (+1 pulling, -1 returning, 0 frictionless), plus the signed lever torque.
  `_solve_point` is untouched; the pulling sense equals it bit for bit (test).
- `px2_twin/api/server.py`: `GET /api/twin/toy_pack?build=&part=` (200 pack; 409 refusal naming column, bound,
  measured; 400 unknown build or part).
- Tests: `px2_twin/twin/test_toy_pack.py` (10), `px2_twin/sims/carriage_statics/test_return_stroke.py` (4).

## The pack
Format as the spec: `{manifest, tables: {hooks, stow}}`, each table `{x, columns, interp: "linear", valid, error}`.
- `hooks`: rear-pin x from the rear stop (-183.52) to the catch (-39.904 on p2_sized, draw 0 = brace), uniform,
  289 nodes at 0.4987 mm. Bow state from draw_force solved with the string on the carriage hooks (the build's
  hook-held seat, y 4.4 / r of the sliders seat on p2_sized), exactly at each node (`solve_at_string_x` probes with
  `points_seat` = `hook_seat` = that seat), so the brace gap (draw 0 to 2.6 mm: 5 nodes, 6 midpoints) and the
  over-travel (5 nodes and 5 midpoints instead of the sim's 7 points) are solved like the rest of the stroke. The
  draw 0 node is draw_force's brace state with string force 0. Carriage statics in the three senses at each node
  with the string force of the same solve.
- `stow`: rear-pin x from the catch to stowed (-19.178), uniform, 84 nodes at 0.2497 mm. Carriage pose from
  stow_kinematics' own equations solved at each node (`stow_pose`; it reproduces all 361 stow_kinematics samples to
  8.5e-14 mm/deg), bow state = draw_force's brace (constant: the string is off the hooks), statics zero (F = 0).
- The two tables share the catch node: no gap. String force, Tp, energy, tilt and lever angle are continuous there
  (test).
- Manifest `lever`: pivot (-229.89, 6.0), crank 86.4, midarm 125.4, grip 216.77, qx, qz, zR, hx, the closure in
  words, and the angles stowed 7.0026, catch 32.0218, full draw 134.0219, rear stop 139.6885 deg (p2_sized). The
  closure reproduces lever joint and angle of every carriage_statics sample (points, hook_points,
  overtravel_points: 607 samples) within 1e-9 (test).
- Columns: 41 in `hooks`, 41 in `stow`; each has unit, kind (load / pose / shape), provenance "simulated", basis,
  source sim with version (`draw_force 1.5.0`, `carriage_statics 1.2.0 (return_stroke.solve_point_sense)`,
  `stow_kinematics 1.1.0 ...`). The 4 limbs: `limb_left_xy` (31 points) at each limb z, right side mirrored (as the
  timeline). The string: 9 points at every draw (centre run, the timeline's 6-step seat arc, leg to the tangent point):
  fixed count, no arc-length resampling needed. Cable: post and tangent point.
- Size (p2_sized): 621 kB JSON, 201 kB gzipped. Bake time: 13 s on a loaded PC (draw_force with 577 probes: 12 s),
  once per build after the build itself, cached as `scratch/twin_cache/<build>_<key24>_toy_cocking_1.0.0.json`
  beside the build cache (same key: a build change re-bakes).
- Consistency: the bake's own draw_force call reproduces the build's cached `hook_points` to 1.5e-10 N.

## T-grid error per column (p2_sized, measured at the 288 / 83 midpoints)
Against: hooks = draw_force 1.5.0 solved exactly at the midpoints between nodes (hook-held seat), carriage statics
solved there with that force; stow = stow_kinematics' equations at the midpoints. Bound = max(0.1 % of peak, floor).
Peak = max |v| for loads, travel (max - min) for positions and angles, largest point travel for shapes.

| column (hooks) | measured | bound | unit |
|---|---|---|---|
| string_force_N | 0.0049 | 0.399 | N |
| Tp_N / Ts_N | 0.0026 / 0.0028 | 0.212 / 0.607 | N |
| axle_load_x_N / axle_load_y_N (= tip load) | 0.0047 / 0.0024 | 0.754 / 0.321 | N |
| clamp_axial_N | 0.0039 | 0.811 | N |
| limb_sigma_MPa | 0.00078 | 0.272 | MPa |
| limb_strain_pct / limb_strain_total_pct | 2.2e-6 / 2.3e-6 | 7.8e-4 / 7.8e-4 | % |
| limb_energy_J | 0.00023 | 0.0174 | J |
| cam_phi_deg / limb_tip_deg | 0.00036 / 0.000064 | 0.104 / 0.02 | deg |
| axle_x_mm / axle_y_mm | 0.00007 / 0.00016 | 0.02 / 0.045 | mm |
| limb_left_xy (31 pts) | 0.0071 | 0.0333 | mm |
| primary / secondary tangent, string_primary_left_xy, cable | 0.00034 / 0.00016 / 0.00034 / 0.00016 | 0.086 / 0.044 / 0.144 / 0.044 | mm |
| lever_joint_xz / lever_deg | 0.0106 / 0.0063 | 0.145 / 0.108 | mm / deg |
| front pin, closer rod, seat, tilt, draw_mm | < 1e-13 | 0.02 - 0.144 | mm / deg |
| pull C / N1 / N2 / hand / tau | 0.019 / 0.0067 / 0.063 / 0.0093 / 2.03 | 0.581 / 0.431 / 0.172 / 0.1 / 19.2 | N, N*mm |
| return C / N1 / N2 / hand / tau | 0.010 / 0.0038 / 0.035 / 0.0046 / 1.00 | 0.320 / 0.353 / 0.211 / 0.1 / 12.3 | N, N*mm |
| frictionless C / N1 / N2 / hand / tau | 0.0068 / 0.0048 / 0.048 / 0.0069 / 1.50 | 0.446 / 0.389 / 0.190 / 0.1 / 15.7 | N, N*mm |

| column (stow) | measured | bound | unit |
|---|---|---|---|
| carriage_tilt_deg | 0.0142 | 0.0551 | deg |
| front_pin_xz / closer_rod_xz / string_seat_xz | 0.0088 / 0.0047 / 0.0076 | 0.030 / 0.029 / 0.038 | mm |
| lever_joint_xz / lever_deg | 0.0149 / 0.0098 | 0.037 / 0.025 | mm / deg |
| bow state, statics (constant / zero) | 0 | floors | |

Tightest: stow lever_deg (39 % of its bound), pull_N2_N (37 %), limb_left_xy (21 %). Every value is in the pack's
`error` entries with the x where it is largest; the test recomputes each one with numpy's own interpolation.

p2_pick (catch -39.851, same 289 / 84 nodes): every column within its bound as well; tightest stow lever_joint_xz
0.0148 of 0.0374 mm (40 %), stow lever_deg 0.0097 of 0.025 deg (39 %), hooks pull_N2_N 0.060 of 0.167 N (36 %).
622 kB. Its bake: 609 s, of which 596 s were the p2_pick build itself (not cached on this PC under load) and 12 s
the draw_force probes. Its draw_force call reproduces the build's hook_points to 2.3e-10 N.

## Cross-checks
- Returning sense by virtual work: at every node and midpoint pull hand >= frictionless >= return (test). The
  frictionless lever torque equals string force x d(rear-pin x)/d(lever angle) from the closure to 1e-6 (tests in
  both files): the slot normal forces do no work on a carriage that slides along x.
- The pack's string force reproduces the build's own `hook_points` and `overtravel_points` within the column's bound
  (test), so it is the hooks curve (380.64 N at full draw, 399.17 N at the rear stop), not the nut-seat `points`
  curve the timeline plays (366.85 N). The manifest says so (`curve`).

## Decisions
- **Two tables meeting at the catch** (`hooks` rear stop -> catch, `stow` catch -> stowed), not one table across
  both. The stow range has no string load and its own geometry (tilting carriage); one uniform table across the catch
  would interpolate across the brace kink. Shared node = no gap. Alternative (one table) rejected: same coverage,
  worse error at the catch.
- **Solve every node exactly instead of resampling the sim's 0.5 mm lists.** One draw_force call with probes at all
  nodes and midpoints on the hook-held seat costs 12 s and gives exact values in the brace gap and the over-travel
  too, so no hole is inherited and no interpolation of sim samples enters the table. Alternative (interpolate
  hook_points, fill the gap by a line) rejected: it would have stacked two interpolations and left the gap's error
  as a statement instead of a solve.
- **Node spacing 0.5 mm (hooks), 0.25 mm (stow)**: the plan's 512-node display table needed no more; measured
  margins above are 2.5x or better on every column. The stow table is finer because the carriage tilt bends sharply
  at the top of the stow curve.
- **Peak definition**: max |v| for loads; travel (max - min) for positions and angles (a coordinate's size depends
  on the origin, its travel does not); for shapes the largest point travel. This is the stricter reading for every
  pose column (e.g. the hooks lever angle travel 107.7 deg instead of its 139.7 deg peak). Units without a floor (MPa, %, J, N*mm) use the
  0.1 % alone.
- **Return-sense statics as a new function in a new file** (`return_stroke.py`) instead of a parameter on
  `_solve_point`: `_solve_point` stays byte-identical, and a test asserts the pulling sense equals it exactly.
- **Signed hand force and torque** in all three senses (`*_hand_N`, `*_tau_Nmm`, + = the pulling hand's sense)
  instead of carriage_statics' |tau|: a self-locking return would show as a negative value. None occurs on p2_sized.
- **String polyline at the brace**: draw_force has no tangent direction at the brace; the brace node uses the
  straight string (tangent point -> nock line), and the seat arc's end angle is taken the short way round from pi.
  The timeline's formula (`cycle_adapters._draw_state`) would wrap a full circle for a perfectly straight string
  (atan2 branch cut); without this the column failed T-grid at the brace by 2.8 mm (the bake refused it, as
  designed). Timeline code unchanged.
- **Refusal is per pack**: a column over its bound stops the whole part from being served (409 naming every
  failing column with bound and measured value). Serving the other columns of a pack with a hole was rejected: the
  browser model needs all of them.
- **Assumed** (listed in the manifest too): mu = design.plates_sliders.mu (0.2) in both friction senses; no slot
  force or friction without string load over the stow range (gravity and unloaded drag not modelled); right side
  mirrored from the left.

## Tests
`python -m pytest tests/test_line_endings.py px2_twin/twin/test_toy_pack.py tests/test_twin_api.py
px2_twin/sims/carriage_statics/test_return_stroke.py`: 32 passed, 1 failed on fresh builds (16 min, PC loaded by
other agents): `test_twin_api.py::test_cache_memory_disk_and_timings`, its wall-clock guard (cached timeline 2.06 s
against 1.0 s). Re-run alone: passed, cached 0.212 s. That test reads only the timeline path, which this task does
not touch; the merge suite skips the timing under PX2_TWIN_CACHE_DIR. `px2_twin/sims/carriage_statics/`: all pass.
