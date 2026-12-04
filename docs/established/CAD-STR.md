# CAD-STR: established (audit round 1 passed, 2026-12-04)

- PX2 strings are six external parts (OneDrive PX2/Components/Strings/*_ext.SLDPRT) fixed at the origin per configuration, virtual strings suppressed; drawn lengths Lp 230.655 (Load) / 230.566 (Preload) mm, cable knob->fixed point 157.943 / 155.331 mm at (b) (cad_read); docs/cad/CAD-STR.md
- Poses that close Load and Preload on one cable at knob (b): full draw axle B(-65.0747, 84.2725) phi 175.0747 deg, brace axle B(-71.1819, 128.0828) phi 273.3892 deg give 157.573 / 157.574 mm (simulated, TENS-OPT slot_dial.json); docs/handoffs/CAD-STR.md section 3
- Regenerate the strings with docs/cad/CAD-STR/HOWTO.md (string_geometry.py then rebuild_string_part per part, in place, sweeps and PX2 components kept); tested on a scratch copy (cad_read)

## Superseded: do not use any more

- In-context virtual strings LoadPrimaryString^PX2, LoadSecondaryString^PX2, PreloadPrimaryString^PX2, PreloadSecondaryString^PX2 (live references to cams, nut, knobs) -> suppressed; replaced by the six *_ext parts with no references
