# TENS-ROOT: established (audit round 1 passed, 2026-12-04)

- Today's Tensioner S root fails: 633 MPa at a 154 gr shot E40 (margin 0.44 6061-T6, 0.80 7075-T6), converged 3D FE (simulated); docs/handoffs/TENS-ROOT.md section 1, docs/tens_root/report.json
- N4 solid root at (c): 373 MPa at a 154 gr shot E40, margin 1.35 in 7075-T6 (0.74 in 6061), converged away from one model corner that is singular (simulated); docs/handoffs/TENS-ROOT.md sections 1-4
- Wing plate at (c), empty end of the take-up leg: 534 MPa at a 154 gr shot E40, margin 0.94 in 7075-T6, converged, in every root option (simulated); docs/handoffs/TENS-ROOT.md section 4

## Superseded: do not use any more

- AS-SIZE's Tensioner ear root 123 MPa at 154 gr (margin 2.25, hand) replaced by the converged FE 633 MPa on the S root (margin 0.44 in 6061); docs/handoffs/TENS-ROOT.md section 1
- TENS-OPT's 82 MPa grown-wing hand value (flat root section, no slot) replaced by the wing's 534 MPa at the take-up leg end at (c); docs/handoffs/TENS-ROOT.md section 4
