# Regenerating PX2's strings and cables (CAD-STR tool)

The six string parts in `OneDrive\PX2\Components\Strings\` are built from numbers only: no sketch in them refers to
any other part. They don't follow a cam, limb, knob or pose change on their own. After any such change, rerun the tool.

| Part | Used in | What it holds |
|---|---|---|
| `LoadPrimaryString_ext` / `PreloadPrimaryString_ext` | Load / Preload | the primary string: main path throat to throat through the nut (Load) or straight across (Preload), and both R4.0 post eyes |
| `LoadCableP_ext` / `PreloadCableP_ext` | Load / Preload | +y cable: knob eye (R7.5, knob groove z 20), span, R11 wrap, lead, H1 eye (R8) |
| `LoadCableM_ext` / `PreloadCableM_ext` | Load / Preload | -y cable, to CableKnob-2 and MirrorLeftCam |

Each part: one plane per cord plane (offset from the part's XY plane), one 2D sketch per path (`Path_*`: true lines and
arcs, tangent at every joint, fully defined), and one sweep per path (`Cord_*`: SolidWorks circular profile at the zone's
diameter, bodies not merged). **STR-MODEL (12-06):** the cords are STR-SIZE's sized cords (`string_paths.SIZED`): every
path radius is the seat's groove bottom plus the cord's centreline offset (`data/string_spec.json`), the Load nut bend is
the served cord round the NutV2 R0.5 roll-out, and the primary's main path is cut into its build zones (`Path_EndMinus`
139 served Ø2.673, `Path_BareMinus` bare Ø1.895, `Path_Main` centre 100 served Ø2.673, `Path_BarePlus`, `Path_EndPlus`;
eyes Ø2.117); cables: body Ø2.243 bare, H1 eye Ø2.363, knob eye Ø2.957. `resize_string_part(name)` redraws a part in
place and adds a zone sketch and sweep the part does not have yet. The part origin is PX2's origin, which is frame B
in both configurations since CAD-GND (12-04): `PRELOAD_DX = 0` (was −231.72384 while PX2's Preload world was shifted). **Where they live (CAD-GAB2C, 12-05):** in the
subassembly `Assemblies\A. Strings.SLDASM` (configurations Load and Preload), not at the PX2 top level. In A. Strings each
part is fixed at the identity transform, resolved in its own configuration and suppressed in the other; PX2 holds one
component `A. Strings-1`, fixed at the origin, using A. Strings' Load configuration in PX2 Load and Preload in Preload.
The old in-context virtual strings (`*String^PX2`) were removed from PX2 (they were virtual parts, no file).

## 1. Update the inputs (Python, no SolidWorks)

1. Edit `docs/cad/CAD-A3/string_paths.py`, which holds all the inputs:
   - `POSES`: cam axle (B x, y), cam angle `phi`, and the groove planes `z_primary`, `z_cable`, `z_knob`, for Load (full draw) and Preload (brace); the Load nut kink (`string_x`, `kink_y`, `bend_r`);
   - `KNOBS`: CableKnob centres;
   - the cam pitch outline (`_LOAD_OUTLINE`, `R8_C`, `POST_C`) and the throats and tail.

   Read poses from the CAD (component transform of LeftCam-1: translation = axle, x-axis angle = `phi`; the cam groove
   centres are 2.1 mm from the cam faces) or take them from the twin (e.g. `docs/tens_opt/slot_dial.json` `full` / `brace`).
   If the Preload world shift changes, update `PRELOAD_DX` in `string_geometry.py` (LeftCam-1's x in Preload minus the brace axle x).
2. Run `python docs/cad/CAD-STR/string_geometry.py [knob_key]` (default `b`). It writes `string_geometry.json` and prints
   the lengths in STR-03 §8's conventions. It refuses (assertion) if a chain doesn't join, a joint isn't tangent, an arc
   end is off its radius, or a length differs from `string_paths.py` by more than 0.005 mm.

## 2. Redraw the parts (SolidWorks, through GG-SolidWorks-MCP `sw_run_script`)

Follow the CAD toolbox recipe (`docs/cad/toolbox/CAD_TOOLBOX.md`): `dialogs()` empty, backup zip first. Then, one part per call:

```python
exec(open(r"C:\PX2work\<worktree>\docs\cad\CAD-STR\sw_build_strings.py", encoding="utf-8").read(), globals())
r = rebuild_string_part("LoadPrimaryString_ext")      # opens the part, moves its planes, clears and redraws each
print(r["check"], r["saved"], r["define"]["ok"])      # Path_* sketch, sketch_define, rebuild, save_verified
```

- `check`: each `Path_*` length read back from the sketch against the JSON (`diff_mm` must be 0.0000), `part_check` clean,
  3 bodies, nothing under-defined.
- The sweeps and the A. Strings components are kept, so nothing needs a new insertion or mate. Open PX2, rebuild Load and Preload, and save A. Strings and PX2.
- If the number of cord planes changes (it doesn't for a pose, knob or cam change), build a new part with
  `build_string_part(name)` (it refuses to overwrite an existing file). Then replace the component in A. Strings.
- Paths: `OUT_DIR` and `GEOM_JSON` at the top of `sw_build_strings.py`. Set `GEOM_JSON` to try a different geometry
  on a copy (`rebuild_string_part(name, path=copy)`). CAD-STR tested this on a scratch copy of `LoadCableP_ext`
  with the knobs at (a): the span redrew from 151.941 to 154.859 mm, and the part was clean and fully defined.

## 3. Check in PX2 (read-only)

- Configuration states: `A. Strings-1/<Pose>*_ext-1` resolved and fixed in their configuration and suppressed in the
  other; no `*String^PX2` virtual part left in PX2.
- Interference of the three strings against the leaf parts within 2 mm (CAD-STR's numbers, snapshot
  `data/cad_snapshots/2026-12-04_CAD-STR_string_parts.json`):
  - primary on each cam 0.16–0.19 mm³: the cord on the groove bottom along the wrap, z 24.4–26.4;
  - cable on its CableKnob 0–0.04 mm³: the cord lies in the R7.5 × R1.5 toroidal groove;
  - Preload primary on the BoltGuide walls 2.02 mm³ per side: BAL-05's cut, not yet done;
  - nothing else.
- Positions of every other component unchanged (1e-7 m). Note: `MirrorA. Cam-3`'s mirror regenerates its four mirrored
  M4x12 under new instance numbers on a forced rebuild, at the same place.
- With the virtual strings and their InPlace mates gone, `asm_check` runs on PX2 (it did before CAD-GAB2C only by
  reading transforms per configuration). Switching to Preload re-solves the left `A. Cam` in memory (under-defined in
  Preload): don't save PX2 after a check that only switched configurations.
