# DRY-FIX: established (audit round 1 passed, 2026-12-13)

- Tensioner wing +2.5 mm + leg-end R10.45 (T6): wing 147.7 MPa/kN at knob C, 494 MPa, margin 1.02 at C E40 EA 270.2; L0->L1 -1.7 % (simulated; docs/dryfire/dry_fix_tens.jsonl, docs/handoffs/DRY-FIX.md 4.2)
- Wing +2.5 mm in Gabriel's Tensioner.SLDPRT is one dimension (Boss-Extrude5 D1 5.0->7.5): 0 rebuild errors, 53.49 g against 43.82 g (scratch-copy CAD; docs/handoffs/DRY-FIX.md 4.1)
- Knob hardware under the z 10.4 wing: M6x20 countersunk, 5.0 mm nut engagement, no part within 3 mm at F/C/C+2/L (simulated geometry; docs/dryfire/dry_fix_tens_knobfit.json)

## Superseded: do not use any more

- T2 wing 486 MPa / 1.04 at C E40 EA 270 (L0, with nose R11.45, which does not build in Gabriel's Sketch10) -> T6 494 MPa / 1.02 on two meshes (buildable R10.45)
