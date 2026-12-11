# CAD-GAB3 change log (2026-12-11): left cam tilt, cable at the knob, release block in 7075

Frame B (PX2 world), mm, deg. Numbers are `cad_read` (SolidWorks 33.5.0) unless labelled. Backup before the first edit:
`OneDrive\PX2\_backups\PX2_backup_2026-12-11_CAD-GAB3_run2.zip` (335 entries, `testzip` OK). Record:
`data/cad_snapshots/2026-12-11_CAD-GAB3_cam_strings_block.json`.

Files changed (mtime check against the whole PX2 tree at the start): `Assemblies/PX2.SLDASM`,
`Components/TriggerReleaseBlock.SLDPRT`, `Components/Strings/{Load,Preload}Cable{P,M}_ext.SLDPRT`, plus
`STEP/TriggerReleaseBlock.step` re-exported. Nothing else. `NutV2.SLDPRT` SHA-256 `9614f194cbad90b3...` before and after.

Session 2 (backup `OneDrive\PX2\_backups\PX2_backup_2026-12-11_CAD-GAB3_run2_round2.zip`): reliefs 1–3 of spec item 3
drawn in `PlateMidarmV2` (the `_M` mirror follows). Relief 4 (handles, 3x27 dowel) is **not drawn yet**: §3.4 and the
handoff's Next steps. Files changed in session 2: `Components/PlateMidarmV2.SLDPRT`, `Components/PlateMidarmV2_M.SLDPRT`
(rebuilt from the master and saved). `PX2.SLDASM` was opened and checked, not saved (it re-solves M3x8-2 on open).

## 1. Left cam assembly tilted (Preload)

"Left" is `A. Cam-1` (LeftCam, +y). `MirrorA. Cam-3` is the right side.

**Cause.** `A. Cam-1` is a flexible subassembly. In Preload its only PX2 mates were:
- `Concentric10`: LimbClamp-1's R2.55 groove on the limb's R2.5 edge, an axis along the limb;
- `Coincident18`: the clamp's end face;
- `AnglePreloadCam`: the cam to the limb.

That leaves two freedoms for one angle mate: the clamp's roll about the limb axis, and the cam's turn on its axle inside
the flexible subassembly. The solver rolled the clamp by 9.66°. `MirrorA. Cam-3` is rigid, so on the right the angle mate
fixes the roll. CAD-GND onward had already logged the left side as under-defined in Preload (CAD-GAB2B, STR-MODEL-CAD).
No mate was lost or flipped, and the mirror definition was not at fault.

**Fix.** One mate, `ClampRollPreload`, made Preload-only (suppressed in Load):
- Parallel, between LimbClamp-1's inner flat (the face `Coincident24` uses in Load) and the outer side face of
  `25mm Limb Preload-1`.
- This is the clamp's own seating on the limb flats, the Preload counterpart of Load's `Coincident24`. It is not an
  orientation mate to a global plane.
- A Coincident was refused as over-defined: the clamp face is 2.55 from the groove axis and the limb face 2.50, a
  0.05 mm gap.

| | LeftCam z-axis | tilt | LeftCam origin | A. Cam-1 status |
|---|---|---|---|---|
| Preload before | (−0.0298, 0.1651, 0.9858) | **9.66°** | (−70.213, 123.809, 22.180) | under-defined |
| Preload after | (0, 0, 1.000000) | **0.00°** | (−70.5048, 125.4277, 23.3499) | 3 (fully defined) |
| Preload right (reference) | (−0.000165, −0.000912, −1) | 0.053° | (−70.5063, −125.5361, 23.3571) | rigid |
| Load, both, before = after | (∓2e-6, 0, ±1) | 0.0001° | (−65.0912, ±84.9132 / −85.0132, 23.4003) | unchanged |

- The left cam plane is now parallel to the right cam's mirror image within **0.053°** in Preload (the right cam's own
  tilt) and within 0.0001° in Load.
- Each axle is coaxial with its clamp bore (`coaxial(cam, clamp)`) in Load and Preload, on both sides.
- The new Preload left axle equals `string_paths.py`'s Preload axle (−70.5048, 125.4277) to 0.0001 mm.
- What moved (snapshot of every component in both configurations before, compared after): in Preload, only `A. Cam-1`
  and its 26 children. The cam origin moved 1.619 mm and the outer clamp screws up to 8.28 mm: the roll undone.
  Nothing moved in Load.
- `asm_check`: What's Wrong empty and no mate errors in Load and Preload. `cad_sync` reopened PX2 from disk: rebuild OK,
  What's Wrong nothing.

## 2. Cable at the knob

**Cause.** In `string_geometry.py`, a cable's straight span (knob throat → R11 tangent point) was drawn in the cam's
cable plane z_cable, while the knob eye is in the knob groove plane z_knob 20.0. The eye was in its groove, but the span
started **1.217 mm (Load) / 1.250 mm (Preload)** above the eye at the knob throat. Gabriel's screenshot shows that step.
CAD-A3 chose this step and CAD-STR kept it. Neither the knob nor the cam pose had moved.

**Fix.**
- `string_geometry.py`: the straight span is now `Path_SpanFree`, one 3D line from the knob eye throat (z_knob) to the
  R11 tangent point (z_cable). `Path_Span` keeps the R11 wrap and the lead.
- `sw_build_strings.py`: `_draw_3d` draws the line in a 3D sketch whose two ends are coincident with the first points
  of `Path_EyeKnob` and `Path_Span`. That makes it fully defined with no coordinate dimensions. It gets its own sweep
  `Cord_SpanFree` at the cable body Ø2.243.
- `rebuild_string_part`, `resize_string_part` and `build_string_part` handle 3D sketches, so a rerun of the HOWTO keeps
  working.
- Tested on a scratch copy first, then run on the 4 live cable parts. The 2 primaries are unchanged.

| | Load +y | Load −y | Preload +y | Preload −y |
|---|---|---|---|---|
| knob eye centre to groove torus centre, before = after | 0.0002 | 0.0002 | 0.0000 | 0.0000 |
| span-to-eye step at the knob throat, before → after | 1.217 → 0 | 1.217 → 0 | 1.250 → 0 | 1.250 → 0 |
| `Path_SpanFree` (3D) + `Path_Span` (wrap + lead) | 119.324 + 31.777 | 119.289 + 31.770 | 133.795 + 15.282 | 133.736 + 15.277 |
| knob centre → fixed point, unchanged (plan) | 156.894 | 156.852 | 154.870 | 154.806 |

- The cord sits on the groove bottom: centreline R7.479 against the groove R7.5, inner edge 6.0005 against the groove
  bottom 6.000.
- The span is 0.006 mm longer in 3D than in plan. The string lengths that string_paths and the twin use are plan lengths
  and are unchanged (string_geometry's 0.005 check passes).
- Each part check: every `Path_*` length read back with `diff_mm` 0.0000, `part_check` clean, 4 bodies, every sketch
  fully defined (`Path_SpanFree` status 3), saved.
- `inventory_diff`: "solid bodies 3 → 4" and the face-count lines that follow it. The span body is now two bodies
  (`Cord_SpanFree`, `Cord_Span`), so the per-body face counts move; intended.

Clearances (interference in mm³, `InterferenceDetectionManager`, every leaf part whose box is within 2 mm of a cable),
after the change:

| Config | cable | contact | after | before (STR-MODEL-CAD §4) |
|---|---|---|---|---|
| Load | CableP | LeftCam seats | 0.7024 / 0.0085 | (not listed) |
| Load | CableM | MirrorLeftCam seats | 0.6227 / 0.1822 / 0.0366 / 0.0287 | 0.649 / 0.182 / 0.037 |
| Preload | CableP | LeftCam | 0.0002 / 0.0 | (left cam was rolled) |
| Preload | CableM | MirrorLeftCam seats | 1.423 / 0.833 / 0.061 | 1.423 / 0.894 |
| both | Cable | CableKnob-1/-2 | 0 | 0.0002 / 0.0 |
| both | Cable | anything else | 0 | 0 |

- The −y cam seats carry the pre-existing 0.108 mm offset of the right cam from the mirrored pose, which CAD-GAB2B
  chose (right cam on its own limb). The Preload primary has 10.254 / 0.377 mm³ on MirrorLeftCam, the same as before.
  It is listed in the handoff as an idea, not fixed here.

## 3. GAB-RELIEFS reliefs (session 2)

Part frame of `PlateMidarmV2` (= Sketch frame of Sketch6; part −y is frame B up). Rear pin (eye) centre (−54.916, 3.456),
crank pin (70.431, −0.178). Clearances are `simulated` (exact mesh booleans and `manifold3d.min_gap` on SolidWorks STL
exports placed by CAD-Z's linkage closure, `data/cad_exports/tools/cadz_pose_interference.py`, scratch copy of the
2026-12-07_p2 pack with the two midarm meshes and the moved M3x8-2 swapped in).

### 3.1 Sear-boss and nut-closing reliefs (one edit: Sketch6, the rear lobe)

The lobe under the rear eye is `Sketch6` → `Boss-Extrude3` (and `Sketch15` → `Cut-Extrude8`, a 0-offset copy that leaves it
2.5 thick at z 3…5.5). Both clashes are on its bottom edge: the sear's R3.05 pivot boss on the R4 post arc, the nut's
corner on the tangent line next to the eye.

| | before | after |
|---|---|---|
| Sketch6 status | under-defined (D1 8.0 to the eye centre, D2 R4.0) | fully defined: D1 8.0, D2 R4.0, **D3 0.75** (post centre 0.75 from the eye centre, toward the plate interior) |
| R4 post centre `Arc2` | (−47.201, 1.339) | **(−46.951, 4.206)** (same R8 circle about the rear pin) |
| tangent line `Line1` (eye → post) | (−55.738, −1.223) → (−47.893, −2.601), falls 9.96° | (−54.029, −1.211) → (−46.205, 0.276), rises 10.76° |
| `Arc3` (driven, tangent to the post and Arc9) | R6.588 | R6.6475 |
| lowest point of the lobe | y −2.661 | y −1.294 (the eye itself; the lobe no longer hangs below it) |
| sear boss, rear_x −183.0 … −183.52 | 1.0458 mm³/side | **0**, min gap **2.42 mm** |
| frozen NutV2 at true rear stop (−4.58°) | 1.8867 mm³/side, 0.367 deep, closing blocked at +0.84° | **0**, min gap **0.314 mm** over the whole closing sweep 0…4.58° (0.1° steps, both plates: no hit) |
| volume | 8121.641 mm³ | 8067.705 (−53.9) |

- Why the whole lobe bottom and not a 0.7 mm notch: the nut corner comes to 0.46 mm of the R4.75 eye circle at x −53.
  Any edge that clears it by ≥ 0.3 and stays tangent to the eye has to rise from the eye; a notch would put a concave
  corner and a wall < 2.0 mm on the loaded eye ring (Decision D6 in the handoff).
- The eye ring (bore Ø5.1 in R4.75, 2.5 thick) is not cut: **smallest loaded wall 2.20 mm** (eye ring, unchanged; the
  plates' crank eye keeps its 1.95 mm ligament, which CAD-03 recorded and this task does not touch).

### 3.2 Stow relief (Sketch1, the crank-end top edge, 4.0° to the pin line)

The design CAD-03 drew for Gabriel (DESIGN_LOCK §6: 4.0°, ≥ 2.47 mm), in the original sketch:
- `Line21` (top edge): `verticale` and `parallele Line14` removed, length `D6` 28.0 removed, construction `Line24`
  removed; `Arc5`–`Line23` tangent added (keeps the bottom edge tangent to the crank eye); new **`D22` = 176.0°**
  between `Line21` and the pin line `Line30` (the supplement of **4.0°** on the material side; SolidWorks measures it
  that way); `Arc13` held by its own radius **`D6` = 81.72003** (its old value, so the banana outline does not move).
  Sketch1 stays fully defined.
- Tangent point on the crank eye (70.431, −3.678) → (70.086, −3.661); line end (42.431, −3.678) → (38.460, −0.526);
  R17 `Arc12` centre (42.431, 13.322) → (40.137, 16.391). Volume 8067.705 → 7775.004 (−292.7; CAD-03 predicted −288).
- `Fillet7` (R1.5, between the old chamfer faces and the inclined Boss-Extrude1 face) lost both edges and was
  **deleted**. It was the plate's flat-mill FAIL (concave round not along the tool); `Chamfer2`, `Fillet5`, `Fillet10`
  keep their edge and rebuild.
- `MidPlateV2` at stow: 25.9062 / 17.1974 mm³ → **0 / 0**. Min gap in the relief zone (x > 20) **0.817 mm** (nominal);
  STOW-01's worst case adds 0.068 (2.268 − 2.200), so ≥ 0.75 left there.
- The Ø2.5 M3 tap hole of `Sketch10` sits at the midpoint between two model edges (Gabriel's mid-band intent). It moved
  with `Arc12`: (38.44, 2.57) → **(37.07, 4.22)**, walls 3.35 (top edge) / 3.42 (R44 inner edge). `M3x8-2` follows its
  mates: frame B (−112.039, −6.45, −3.664) → (−110.489, −6.45, −5.152), no new clash at any pose.

### 3.3 Checks (midarm pair)

- `part_check`: clean, 0 rebuild errors, 1 body, both parts. Sketch6 and Sketch1 fully defined (Sketch3, Sketch11 stay
  under-defined from before, not edited). Mass 22.822 → **21.848 g** (7075-T6 (SN)); `_M` 7575.706 mm³ after.
- `inventory_diff` (PlateMidarmV2, against the session-2 start): `Fillet7 disappeared` (deleted, above); `plane 14→13,
  cone 1→0, blend 6→3, concave R1.5 2→1` (Fillet7's faces and the chamfer's cone round the R17, which the tilted edge no
  longer carries); `concave R6.588 1→0` (`Arc3` is now R6.6475). `_M`: clean against its state after loading.
- `flat_mill_check(d, "all")`: best axis z on both; **z: 1 FAIL (Fillet10 R0.6), 1 WARN (Fillet_EyeJunction R1.0)**, both
  pre-existing; the Fillet7 FAIL is gone; nothing new.
- PX2 opened, rebuilt: What's Wrong empty, **no mate errors in Load and Preload** (32 mates each), nothing moved on rebuild
  (max 3.3e-8 m, solver noise). M3x8-2 re-solved onto the moved hole at open.
- Pose check (scratch pack, all six poses): `unexpected` empty in every pose; the midarm rows are all 0. What remains is
  only relief 4 (handles, dowel).
- **Open (next session):** at the rear zone, x −46 … −43, z 0 … 3, the plate's +y-side edge moved 9.19 → 8.58 (0.6 mm more
  material, measured on STL exports of the round-2 backup and of the saved part). The stowed MidPlateV2 gap there went
  0.865 → 0.267 mm (no clash). I have not found which feature does it (Sketch15's `Line8` reads unchanged); see the
  handoff.

### 3.4 Handles and 3x27 dowel: not drawn yet (next session)

Clash bodies mapped into each handle's part frame (`scratch`, from CAD-Z's pose tool): HandleLeft vs PlateArm-1 at
rear_stop x 14.94…19.62, y −39.98…−16.05, z −25.91…−4.76 (58.51 mm³; 0.138 at full draw); HandleRight vs PlateArm_M x
20.56…25.26, y −81.50…−57.57, z −13.74…7.41 (58.47); 3x27 Dowel-1 vs HandleLeft 9.11 mm³ at full_draw and rear_stop
(dowel spans frame B y −14.5 … +16.5; HandleLeft starts at y +10.5).

## 4. TriggerReleaseBlock in 7075-T6 (TRIG-NOBLOCK §6, DESIGN_LOCK §3)

| | before | after |
|---|---|---|
| material | 1.2842 (90MnCrV8), DIN library | **7075-T6 (SN)**, SolidWorks library (the trigger halves' card) |
| dowel hole `D1@DowelHoleSketch` | Ø1.05 | **Ø1.10**, same centre (part 17.6209, 7.3304; B −198.0791, −0.8558) |
| width `D1@Block` | 7.0 | 7.0 |
| profile, face R6, release R1.5, 0.65×45° chamfer | – | unchanged (`BlockProfile` untouched) |
| volume / mass | 40.066 mm³ / 0.305 g | 39.475 mm³ / **0.111 g (−63.6 %)** |
| least wall, hole to profile | 0.425 (CAD-D3) | 0.400 (derived: radius +0.025, same centre; the dowel carries 0 N seated, TRIG-NOBLOCK §4) |

- It stays a **separate part**.
- Drawing notes: the block has no `.SLDDRW`. Its notes live in the part's properties, which the CAD-Z pack's BOM reads.
  - `Material spec` = "7075-T6, made by Gabriel, milled flat".
  - `Description` gives: width 7.0 (6.98–7.00), profile ±0.02, Ø1.10 drilled ±0.03 on position, and "push the block
    against the pocket end wall before fitting the dowel".
  - The "hardened 58–62 HRC, wire-EDM, blank ground" note is gone.
- Untouched: trigger halves, `TriggerBlockDowel`, nut, sear, roller, sear pivot.
- Checks:
  - `part_check` clean, 0 rebuild errors, no under-defined sketch.
  - `flat_mill_check(d, "all")`: along z (the thickness), 0 FAIL and 0 WARN. Along x and y, only an INFO for the hole.
  - `inventory_diff`: "concave R0.525 faces 1 → 0" (the hole is now R0.55). STEP re-exported after the save.

## 5. Export into the twin

See `docs/handoffs/CAD-GAB3.md` §Export for the `cad_sync cosmetic` result and the guard's verdicts.
