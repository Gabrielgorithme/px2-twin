# BOW-CAD: established (audit round 1 passed, 2026-12-15)

- LimbClamp blind-bore corner R0.5: max tension 189.4 MPa at 1985 N shot (h0.10, +2.9% vs h0.12), margin 1.90 vs 25k-cycle Goodman 358.9 MPa, simulated, docs/bow_cad/clamp_r05_fe.json
- Tip assembly with HK0608 in the CAD: 72.89 g per side (73.08 with POM spacers), CAD-measured, data/cad_snapshots/2026-12-14_BOW-CAD.json
- Tensioner T6 (Boss-Extrude5 7.5, Sketch10 R10.45) in Gabriel's CAD: 55.56 g, 0 rebuild errors, CAD-measured, docs/handoffs/BOW-CAD.md

## Superseded: do not use any more

- FE-BOW's LimbClamp sharp blind corner 628->818 MPa (not converged), replaced by the R0.5 corner at 184->189 MPa tension (converged)
