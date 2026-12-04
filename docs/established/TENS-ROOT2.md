# TENS-ROOT2: established (audit round 1 passed, 2026-12-04)

- Redesigned Tensioner (WL wing + N4 root fixed, 7075-T6) at a 154 gr shot E40: worst 445 MPa, margin 1.13 (wing, knob 2 mm down the take-up leg at (c)); (b) 1.56; converged FE, simulated; docs/handoffs/TENS-ROOT2.md section 3, docs/tens_root/report2.json
- Tensioner dry fire without yield up to EA 361 kN in 7075-T6 (above the cam's 266-271 kN), simulated; docs/handoffs/TENS-ROOT2.md section 3
- N4's front-corner singularity was a modelling knife edge (r_in fillet toe 0.15 mm past the plate's front edge); with the lower block's front at x -203.5 the front peak converges at 289 MPa per kN (rear stop margin 2.16), simulated; docs/handoffs/TENS-ROOT2.md section 1

## Superseded: do not use any more

- TENS-ROOT's wing peak at the leg end 534 MPa at (c), margin 0.94 (7075) -> 440 MPa at C / 445 MPa with the knob 2 mm down the leg, margin 1.14 / 1.13, with the nose grown to R9.45 about L; docs/handoffs/TENS-ROOT2.md section 3
- TENS-OPT's wing outline T2' (R7.45 about F, C, L; rear edge 70.65 deg) -> T2'' (R9.45 about L, rear edge 75.394 deg), mass 45.1 g for the whole part in 7075; docs/handoffs/TENS-ROOT2.md section 6
- AS-SIZE's Tensioner dry-fire capability EA 720 kN (flat ear-root hand check) -> EA 361 kN in 7075-T6 for the redesigned part (FE); docs/handoffs/TENS-ROOT2.md section 7
