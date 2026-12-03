# CAD-TOOLS: established (audit round 2 passed, 2026-12-03)

- LimbClamp has no single flat-end-mill set-up and already had none before Run 2: flat_mill_check FAILs x 1 / y 3 / z 2 identical on the pre-Run-2 and current copies; x + z (two set-ups) covers every concave round (measured; docs/cad/toolbox/defects_found.md s2)
- CAD-B EndWall faces: one plane (normal +x) plus one convex R2.55 half-cylinder along x, no concave face (measured; docs/cad/toolbox/defects_found.md s2)

## Superseded: do not use any more

- 'CAD-B's EndWall made the LimbClamp U-bottom uncuttable in one set-up' -> the FAILs are pre-Run-2 (half-bore, U-bottom, Fillet1); the cause of the end-cap defect is not identified by flat_mill_check
