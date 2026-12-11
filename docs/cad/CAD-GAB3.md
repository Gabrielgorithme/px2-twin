# CAD-GAB3 change log (2026-12-11): left cam tilt, cable at the knob, release block in 7075

Frame B (PX2 world), mm, deg. Numbers are `cad_read` (SolidWorks 33.5.0) unless labelled. Backup before the first edit:
`OneDrive\PX2\_backups\PX2_backup_2026-12-11_CAD-GAB3_run2.zip` (335 entries, `testzip` OK). Record:
`data/cad_snapshots/2026-12-11_CAD-GAB3_cam_strings_block.json`.

Files changed (mtime check against the whole PX2 tree at the start): `Assemblies/PX2.SLDASM`,
`Components/TriggerReleaseBlock.SLDPRT`, `Components/Strings/{Load,Preload}Cable{P,M}_ext.SLDPRT`, plus
`STEP/TriggerReleaseBlock.step` re-exported. Nothing else. `NutV2.SLDPRT` SHA-256 `9614f194cbad90b3...` before and after.

The four GAB-RELIEFS reliefs (spec item 3) are **not drawn in this session**: see `docs/handoffs/CAD-GAB3.md`, Next steps.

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
