# CAD-A3: established (audit round 1 passed, 2026-12-04)

- CableKnob centres in CAD at TENS-OPT (b): B(-190.496, +38.499 / -38.599, 18.0) mm, cad_read; data/cad_snapshots/2026-12-04_CAD-A3_strings_tensioner.json
- CAD cable (knob centre to cam fixed point) at (b) on CAD-A2's poses: 157.94 mm full draw, 155.33 mm brace, vs TENS-OPT 157.58 (cad_read via string_paths.py, checked against the solid volumes); docs/cad/CAD-A3.md
- Tensioner per TENS-ROOT2 in CAD: 15746.918 mm3, 44.25 g 7075-T6, STEP/Tensioner.step (cad_read); docs/cad/CAD-A3.md section 2

## Superseded: do not use any more

- CableKnob centres B(-188.187, +27.677/-27.777) (STR-03 A1 'no move') -> TENS-OPT (b) B(-190.496, +38.499/-38.599)
- Load primary kink following a NutV2 vertex -> virtual corner 1.5 mm off the NutV2 side face (y 3.3125), R2.0 bend; Lp 230.655 mm (Load) / 230.565 mm (Preload), vs 230.573
