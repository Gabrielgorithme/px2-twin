# CAD-STR handoff: strings and cables as external parts built from numbers

Change log: `docs/cad/CAD-STR.md`. Tool and how-to: `docs/cad/CAD-STR/` (`string_geometry.py`, `sw_build_strings.py`,
`HOWTO.md`). Snapshot: `data/cad_snapshots/2026-12-04_CAD-STR_string_parts.json`. Backup:
`OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-STR_run2.zip`.

## 1. State

- **Six external parts** in `OneDrive\PX2\Components\Strings\`, each built in its own window from `string_paths.py`'s
  numbers:
  - `Load/PreloadPrimaryString_ext`, `Load/PreloadCableP_ext` (+y), `Load/PreloadCableM_ext` (−y);
  - true lines and arcs, tangent at every joint, fully defined, Ø3.0 circular-profile sweeps;
  - no external reference;
  - `part_check` clean.
- **Lengths** read back from the sketches:
  - primary Lp 230.655 (Load) and 230.566 (Preload) against STR-03 §8's 230.573: +0.082 / −0.007 mm;
  - fixed point → throat 34.847 (34.85), eye loops 37.912 (37.91) and 54.697 (54.70);
  - cable at the knob convention STR-03 used, (a): 160.861 (160.87);
  - cable as drawn with the knobs at (b), on CAD-A2's poses: 157.94 (Load) and 155.33 (Preload), as CAD-A3 measured (section 3).
- **PX2** (saved 13:44:10, the only assembly file saved):
  - each part is fixed at the origin in its configuration and suppressed in the other;
  - the four virtual strings are suppressed, not deleted, in both configurations;
  - Load and Preload rebuild with only the pre-existing `MirrorA. Cam-3` warning;
  - all 225 other components are where they were (1e-7 m).
- **Grooves and clearances as CAD-A3 measured:**
  - the primary touches the cam only in its groove: 0.19 / 0.16 mm³ in Load (CAD-A3 0.15), touching in Preload;
  - each cable lies in its knob's toroidal groove (≤ 0.04 mm³, coincident surfaces);
  - the Preload primary still meets the BoltGuide walls with 2.022 mm³ per side (identical to CAD-A3, BAL-05's cut);
  - nothing else touches;
  - smallest clearances: NutV2 0.188 (Load), Tensioner wing 0.5, knob screw head 0.763, slider plates 0.92, LimbClamp 1.0 mm.
- **The builder is a tool.** `rebuild_string_part(name)` redraws an existing part in place: planes, sketches, define,
  rebuild, save. It keeps the sweeps and the PX2 component. It was tested on a scratch copy with the knobs at (a): span
  151.941 → 154.859 mm, clean, fully defined.

## 2. What the next CAD tasks get

PX2 no longer holds any in-context string. Opening it, switching configurations or rebuilding no longer touches the
in-context references that hung SolidWorks in CAD-A3. Nothing in the string parts updates by itself. After a cam, limb,
knob or pose change, run `docs/cad/CAD-STR/HOWTO.md` (update `string_paths.py`, run `string_geometry.py`, run
`rebuild_string_part` for each part, rebuild and save PX2).

## 3. The pose change the knob at (b) needs (not applied: CAD-A3 decision 2)

The twin gives the (b) poses (TENS-OPT `slot_dial.json`, row (b), `simulated`):
- **Load (full draw):** cam axle (−65.0865, 84.9630) → (−65.0747, 84.2725), φ 174.6085° → 175.0747°.
- **Preload (brace):** cam axle (−70.5048, 125.4277) → (−71.1819, 128.0828), φ 278.7414° → 273.3892°.

With them, the cable closes on 157.573 / 157.574 mm in both configurations (TENS-OPT 157.58). The limbs and cams
re-posed to these values (a limb-mate edit), followed by a rerun of this tool, close the 2.6 mm Load−Preload gap.

## Decisions

1. **Six parts (one per string and one per cable, per configuration), not four.** The spec named "as the four virtual
   parts today"; the frozen acceptance says "one external part per string and cable". The two cables are separate
   physical cords, and the −y cable runs to its own knob. Alternative: one part per configuration holding both cables,
   as the old `SecondaryString` did. Six parts match the acceptance wording and make a per-cable change a one-part rerun.
2. **2D sketches on offset planes, not one 3D sketch.** Every path lies in a cord plane (primary groove, cable groove,
   knob groove). A 2D sketch holds true lines and arcs with tangent relations and design-intent radii, and
   `sketch_define` can fully define it; a 3D sketch arc cannot be dimensioned the same way. The cable's 1.2 mm step
   between the cam's cable plane and the knob groove is taken at the knob throat, as CAD-A3 did (+0.006 mm, negligible).
3. **One sketch and one sweep per path, bodies not merged.** A sweep path must be one chain, and the eye legs meet the
   span at the throat as a splice does. The eye is one closed sweep, legs plus wrap, and SolidWorks accepted it.
   Alternative: merge everything into one body. Refused at the throat overlap, and nothing is gained.
4. **Cam outline made exactly tangent, and the R10 centre put at exactly 23.000 mm from R33** (moved 4.5e-5 mm).
   SolidWorks refuses an arc whose ends are off its radius, and `string_paths.py`'s 4-decimal reads are 1e-5 off.
   Effect on lengths ≤ 6e-5 mm. Alternative: leave the points free of tangency. Rejected: not fully definable, and the
   R10 arc is refused.
5. **Part origin = PX2 world in its own configuration**, so Preload parts carry PX2's −231.72384 x shift (read live:
   LeftCam-1 x −302.22864 against the brace axle −70.5048). Alternative: build every part in B and insert the Preload
   ones with a translation. Rejected: the spec asks for identity insertion.
6. **Fixed at identity rather than mated origin to origin.** A fix has no mate that can break, and PX2's origin is the
   reference either way.
7. **Strings drawn on CAD-A2's poses with the knobs at (b), as CAD-A3 left them; the limbs are not re-posed** (spec).
   The pose change is listed in section 3.
8. **Only PX2 saved.** 112 loaded documents read "modified" after the configuration switches (rebuild only, no
   geometry change). Same reasoning as CAD-A3 decision 11. The mtimes of every other SolidWorks file were checked unchanged.
9. **Positions read per configuration by hand, not with `snapshot_all` / `asm_check`.** Both stop on the virtual
   strings' InPlace mates (no `IMate2` interface). A toolbox fix is in the ideas.
10. **No material on the string parts.** The virtual strings had none, and assigning one would change PX2's mass
    properties, which this task should not move. Cord material is a later choice (idea).
