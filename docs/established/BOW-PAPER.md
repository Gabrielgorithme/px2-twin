# BOW-PAPER: established (audit round 2 passed, 2026-12-14)

- CableKnob M6x20 tightening 5.0-5.6 N·m (aim 5.3) with medium threadlocker, 4.17-5.83 kN, head seated in the C E37 EA 270.2 dry fire (needs 4.07 kN) (assumed K 0.16-0.20, hand model; docs/handoffs/BOW-PAPER.md §2, docs/bow_paper/bow_paper.json knob)
- Loose (lifted) CableKnob head in a dry fire: 2278-2349 MPa in the M6, margin 0.40-0.41 in 10.9, so the head must stay seated in a dry fire (scaled from FE-KNOB 1256 MPa at 1708.44 N; docs/bow_paper/bow_paper.json loose_dry_fire_MPa_and_margin_10.9)

## Superseded: do not use any more

- CableKnob 3.5-4.5 N·m (BOW-PAPER round 1; head lifts in a dry fire at 2.92 kN) -> 5.0-5.6 N·m
- 'a dry fire takes the knob screws to margin 0.70-0.98' -> seated dry fire elastic 0.65-0.70 in 10.9 at arm 3.5, plastic-collapse factor 1.20-1.28; loose case 0.40
