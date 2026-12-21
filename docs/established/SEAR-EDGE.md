# SEAR-EDGE: established (audit round 1 passed, 2026-12-21)

- Sear layer steps: all 28 rounded R0.75 in Components/Sear.SLDPRT (SHA-256 adea466f..., 952.420 mm3, measured), no outline changed, 0 mm3 interference over -50..+50 deg swing (measured): docs/handoffs/SEAR-EDGE.md
- Rounded Sear latched 600 N mu 0.30: whole-body max 275.0 MPa at the roller-axle bore, u 0.598 vs 460 MPa (simulated, converged -0.04 %, key 79b21b56fb5a4a75): docs/fe/sear_edge/latched.json
- All 22 FE-SEAR-1219 not_converged spots converge on the rounded Sear (<= 1.2 % from h 0.1 to 0.05); nose-dowel bore 270.2 MPa u 0.587, former steps 62.6-229.1 MPa (simulated): docs/fe/sear_edge/latched.json

## Superseded: do not use any more

- FE-SEAR-1219's 22 not_converged Sear spheres (sharp steps 233-401 MPa rising, load holes unconverged) -> converged values in docs/fe/sear_edge/latched.json, max 275.0 MPa
- SEAR-CAD F3 nose-dowel hole edge hand estimate u 0.87-0.89 (fatigue) -> FE bore 270.2 MPa, u_f 0.497 (0.745 with fretting 1.5), simulated
- SEAR-EDGE session 1: '21 of 28 steps too narrow for r0.5/r0.75 without a knife edge' -> all 28 take R0.75 with no knife edge (docs/handoffs/SEAR-EDGE.md Decision 1)
