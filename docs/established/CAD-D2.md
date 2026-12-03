# CAD-D2: established (audit round 1 passed, 2026-12-03)

- Sear in CAD = 3 bodies: centre plate 7.0 (B y ±3.5, with the 5.2 roller fork, floor 3.3 from the axle) + cheeks 1.75 (B |y| 3.5-5.25); union vs CAD-D table 0.0058 mm, volume 708.67 mm3 (from CAD); docs/cad/CAD-D2.md, data/cad_snapshots/2026-12-03_CAD-D2_sear.json
- Sear part frame = TRIG-FIX rest pose: B x = Sx + sketch v, B z = Sz - sketch u; axle hole at sketch (8.938993, -6.431552) = B(-201.8642, 0.6512) (from CAD); docs/cad/CAD-D2.md section 1
- New parts Components/SearRoller (77.828 mm3), SearRollerAxle (21.991 mm3), SearNeedle (3.770 mm3, 9 per roller), Alloy Steel card, part z = axis (from CAD); docs/cad/CAD-D2.md section 2

## Superseded: do not use any more

- Run 1 single 10.5 mm sear plate (1282.93 mm3, Ø1.6 spring hole) -> three-plate v3 sear (708.67 mm3); the spring hole is suppressed and its seat goes to CAD-D4
- Generator centre plate trimmed flat through the axle centre (tail_trim_mm 0) -> full R2.0 lug ring around the Ø2 axle in the CAD (inside the roller's outline)
