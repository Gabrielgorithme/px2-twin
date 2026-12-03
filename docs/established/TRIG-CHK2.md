# TRIG-CHK2: established (audit round 1 passed, 2026-12-03)

- Nut shoulder with glue at zero carries exactly mu*N (300 N/kN at mu 0.30): 198.4 MPa at 600 N on the worst 0.24 flat, 143-200 MPa over the tolerance stack, simulated loads / assumed FE (docs/trigger_chk2/chk2v3_metal_nut.json)
- Heel lift on the 7075 hook with glue at zero: <= 226 N at 600 N mu 0.30 (59.5 MPa average bearing), simulated loads / assumed FE (docs/trigger_chk2/chk2v3_metal_nut.json)
- Insert inboard stop = heel riser (clearance 0-0.02, inboard end 0.04-0.06 clear, slot Ø0.8): 190.4 MPa at 600 N, assumed (docs/handoffs/TRIG-CHK2.md Decision P3-3)

## Superseded: do not use any more

- TRIG-FIX R9b shoulder 236.3 MPa (bonded FE reaction 349.2 N/kN) -> 198.4 MPa dry (mu N, 300 N/kN)
- TRIG-FIX heel lift 454 N on the hook -> <= 226 N (dry whole-nut contact FE)
- TRIG-FIX pocket inboard end R0.5 / Ø1 side mill with a 0.25 bearing flat (190 MPa) -> not cuttable in the 0.85 slot; riser is the stop, slot Ø0.8
