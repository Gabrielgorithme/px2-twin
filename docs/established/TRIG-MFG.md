# TRIG-MFG: established (audit round 2 passed, 2026-12-03)

- Trigger halves at the release block: each half y 0-5.25, recess floor |y| 3.50, dowel hole Ø1 H7 x 1.20 flat-bottom from the recess floor, dowel L 9.30 (assumed thickness, drawing values); docs/handoffs/TRIG-MFG.md §5.1-5.2, docs/trigger_mfg/drawing_table.json
- Block dowel backstop at full N_st 385.4 N: governing check is cheek shear-out 256.6 MPa vs 290.4 (12 %) (assumed hand check); docs/trigger_mfg/block_geom.py dowel_check()
- With the glue at zero, the 7075 lip under the catch insert fails in bending: 566 MPa (TRIG-FIX layout) and 1530-1548 MPa (end-mill newD), converged L1 -> L2, vs Sy 503 (assumed FE); docs/trigger_mfg/mfg_nut_lip.json

## Superseded: do not use any more

- CAD-D §3.5-3.6 block lips and ground steps -> one-profile block with a Ø1 dowel and R0.60 pocket fillet (docs/handoffs/TRIG-MFG.md §5.1-5.2)
- TRIG-MFG's first pass: dowel hole 1.55 deep from the inner face, ISO 8734 Ø1 x 10 -> 1.20 flat-bottom from the recess floor |y| 3.50, dowel L 9.30
