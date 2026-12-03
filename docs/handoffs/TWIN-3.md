# TWIN-3: part map, CAD mesh nodes to sim bodies, with each moving part's pose in the mesh

## What was built
- `tools/twin_partmap.py`: `python -m tools.twin_partmap --mesh <id> [--preset cad_baseline] [--check]`. It reads
  `data/meshes/<id>/parts.json` and `px2.glb`, the preset, the CAD snapshot named by the manifest's frame check,
  and the CAD-11 cam face export (`--cam-faces`). It writes `px2_twin/web/3d/twin/partmap_<id>.json`. `--check`
  exits 1 when the committed map is missing or differs from a fresh run: numbers must agree within 0.002 mm/deg,
  and the GLB and manifest sha256 must match. A run takes about 10 s.
- `px2_twin/web/3d/twin/partmap_px2_2026-11-15.json`: the map of the 2026-11-15 export (cad_baseline), all 191 nodes.
- `tests/test_twin_partmap.py`: 10 tests (list in Tests below).
- No existing file was edited.

How the viewer uses it (TWIN-7): `cad_pose` is the part's contract pose (RigidPose conventions of
`px2_twin/core/cycle.py`) in the mesh. At sample u the part's nodes move by `pose(u) ∘ cad_pose⁻¹`. XZ parts use
axis (0,−1,0) with the angle measured from +X toward +Z. XY parts use axis (0,0,1) with the angle from +X toward +Y.

## Part / node count / residual (all `derived` from the CAD mesh and snapshot; nothing simulated)

| Part | Nodes | Residual (mm) | cad_pose: origin_B; angle | Features (mesh) |
|---|---|---|---|---|
| lever | 5 | 0.003 | (−229.887, 0, 6.000); −119.643° | lever pivot dowel and joint dowel axes (pivot→joint = 85.000 = crank radius); residual = preset pivot_B vs mesh pivot |
| midarm | 9 | 0.000 | (−271.928, 0, −67.875); 40.075° | joint dowel → carriage rear pin (114.750 = midarm length) |
| carriage | 13 | 0.001 | (−184.121, 0, 6.000); −2.281° | rear pin, front pin, top M3 screw axis vs C-frame points (front pin dx/zF−zR, snapshot top hole) |
| nut | 1 | 0.023 | (−185.987, 0, 17.000); 0.035° | pivot pin axis; contract outline (85 vertices) vs 7 mesh sections |
| sear | 1 | 0.020 | (−195.090, 0, 14.314); 0.035° | same (66 vertices) |
| trigger | 4 | 0.024 | (−215.887, 0, 6.000); 0.010° | same (122 vertices, both halves) |
| cam_left | 1 | 0.0003 | (−69.259, 47.317, 23.279); 79.921° | bearing bore and both Ø7 post holes (CAD-11 part-frame centres) vs the section circles; axle dowel axis; snapshot phi differs by 0.000° |
| cam_right | 1 | 0.0003 | (−69.259, −47.317, 23.279); −79.922° | mirror of the above; snapshot phi differs by 0.001° |
| limb_tip_left | 23 | 0.010 | (−108.791, 57.189, 23.279); −25.000° | angle from the limbs' straight 50.0 mm tip segment; origin = axle − R·(40, 7.76), checked against the start of that segment |
| limb_tip_right | 23 | 0.109 | (−108.791, −57.189, 23.279); 25.000° | same, mirrored (see Decisions 6) |
| limbs | 4 | — | shapes by side and height | `25mm Limb#1` → limb_left_upper, `#2` → limb_left_lower, `#3` → limb_right_upper, `#4` → limb_right_lower |
| string (hidden) | 2 | — | — | `LoadPrimaryString^PX2#1` Ø2.996 mm → string_primary_left/right; `LoadSecondarySpring^PX2#1` Ø2.994 mm → cable_secondary_left/right |
| static | 104 | — | — | riser, handles, slider body plates, BoltGuide, FrontLock, Tensioner, knobs, iglidur coatings, pivot pins, … |
| unassigned | 0 | — | — | — |

Total: 191 of 191 nodes, each listed once. Every rigid part is `animated: true`; the worst residual is 0.109 mm,
against the 0.5 mm acceptance tolerance. **No part is `animated: false`.**

Members: lever = PlateArm, PlateArm_ M, ArmSpacer, M3x25 ×2. Midarm = PlateMidarmV2 (+_M), Tilt1, Tilt2, the joint
dowel, M3x8 ×2, 3x10, 3X11.9. Carriage = PlateSliderV3 (+_M), SliderSpacer, M3x20 countersunk, both 3x27 pins,
7 oblong sliders. Trigger = both halves, M3x6, M3x4. Each limb-tip group = everything in A. Cam (or MirrorA. Cam)
except the cam itself.

Facts the next tasks can use (all `derived` from the CAD):
- The Load pose holds the carriage at the rear stop (rear pin x −184.121) with a tilt of −2.28°. In C the front
  pin sits at (5.755, 10.78), where the preset has (5.32, 11.0). The two points are equally far from the rear pin
  (12.22 mm), so this is a tilt and not a geometry error.
- In this export the nut pivot pin is at z 17.000, the sim's value. The later CAD z 16.0 is not in this export.
- The limb is modelled straight over the last 50.0 mm. The elastica free-length end (the contract's tip origin)
  is where that straight part begins.

## Tests
`python -m pytest tests/test_line_endings.py tests/test_twin_partmap.py px2_twin/web/3d/test_viewer3d.py`: 28 passed.
The 10 part-map tests check:
- the committed map equals a fresh run;
- `--check` exits 1 on a missing map, a stale angle (+0.01°) and a different GLB hash;
- the 191 nodes are covered exactly once;
- the 7 required parts are animated, every point ≤ 0.5 mm;
- independently of the tool's ring fits, the reference points placed with `cad_pose` land within 0.5 mm of the
  pins' `parts.json` bounding-box centres, and the cam angle agrees with the snapshot phi within 0.1°;
- the limbs match their shape ids by side and height, from the bounding boxes;
- the string diameters are 3.0 ± 0.1 mm;
- a renamed synthetic export (assemblies and 16 products renamed, GLB rewritten) gives the same groups, poses and
  residuals after an edit of `NAME_TABLE` only; the old table does not recognise the renamed export;
- the table rows are valid;
- the reference geometry the tool reads equals `CycleModel.parts()` for cad_baseline (an engine run of about 40 s).

## Still missing / for the next tasks
- TWIN-13's new export: run the tool with the matching preset. Pass `--cam-faces` if the cam part changed, and
  edit `NAME_TABLE` if names changed (for example the 30 mm limb's product name). The cam reference needs a z-axis
  bore of r 5.0 and post holes of r 3.5 ± 0.02, which the locked Ø10 bore and Ø6.97 H1 hole satisfy.
- The Tilt1/Tilt2 rotation on the midarm, and the oblong sliders staying aligned with the slot, are not simulated:
  both ride their carrier rigidly (Decisions 1 and 3).

## Decisions
1. **Tilt1, Tilt2 and their pins (3x10, 3X11.9) and the two M3x8 ride the midarm, not the lever** (TWIN-PLAN §4
   listed Tilt1/2 under the lever). Evidence: their pins and screws lie inside the PlateMidarmV2 outline and outside
   the PlateArm outline (section test). Alternative: the lever, as written in the plan. That is physically wrong:
   they would swing away from the midarm. Their own small pivoting on the midarm has no simulation and is not shown.
2. **Pivot pins are static**: the lever pivot dowel 3x33 and the three latch pivots M3x35-23. They are fixed in the
   body and round about the rotation axis, so moving them would change nothing on screen. This also avoids telling
   same-named pins apart by occurrence number, which a new export can reorder. The other pins in moving
   sub-assemblies have roles; the tool picks between them by geometry: the rear carriage pin is the lower one, and
   each latch pivot is the one nearest the preset pivot. The joint dowel rides the midarm and the two 3x27 pins ride
   the carriage.
3. **The oblong iglidur sliders ride the carriage**, tilt included. Alternative: a separate body that only
   translates, which no contract pose provides. The error is at most the carriage tilt (−2.3° in the CAD pose).
4. **The reference geometry is read straight from the preset and the snapshot** (the fields `parts()` publishes)
   instead of building a `CycleModel` (40 s engine run). This keeps `--check` at about 10 s, and a test proves the
   two sources are equal.
5. **The cam angle is fitted from the cam's three through holes**, not copied from the snapshot phi. This is a real
   check: the post holes sit 18–23 mm from the axle, so 1° moves them 0.4 mm. The fit agrees with the snapshot to
   0.000° (left) and 0.001° (right).
6. **The right limb-tip residual of 0.109 mm is kept as is.** The −Y limbs in the CAD sit 0.10 mm further out in y
   than the mirror of the +Y limbs; RiserRight and the −Y riser parts show the same 0.05–0.10 mm offset. The
   Mirror6X25 axle, however, is exactly symmetric. This is a real CAD asymmetry, well inside 0.5 mm, so nothing was
   forced symmetric.
7. **Pins are located by fitting circles to their rings of vertices, not by bounding boxes.** The 3x27 dowel's head
   is off-centre, which puts its bbox centre 0.13 mm off the axis. Rings that are not circles to 0.01 mm (heads,
   flats) are rejected.
8. **`--check` compares numbers within 0.002**, plus the GLB and manifest hashes. Exact byte comparison could fail
   on float noise on another machine; a different export always fails on the hash.
