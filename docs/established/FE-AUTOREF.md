# FE-AUTOREF: established (audit round 2 passed, 2026-12-13)

- FE-1212 trial 13 shot, adaptive loop with no hand tubes: 332.2 MPa at the H1 root (B -60.19, 71.25, 23.30), -0.6 % vs the hand-tuned 334.3 MPa, simulated, docs/fe/autoref/results.json (key d53a10fee4cfaae6)
- Adaptive loop cost on FE-1212: 9 rounds, 295 s on Winder, max 90 421 nodes, 1.67 GB ccx, against 190 279 nodes / 3.93 GB for the hand mesh, simulated, docs/fe/autoref/results.json

## Superseded: do not use any more

- FE-1212 adaptive record 'not_converged, H1 root 331.7 MPa as a hand-read converged pair' (continuation 1) -> loop verdict converged 332.2 MPa, edge 211 registered unresolved_at_h_min (docs/fe/autoref/results.json)
- Expectation that edge 211 would be registered singular by rising rounds 4-5 -> it does not rise at h_min (443.9 -> 371.6 -> 351.3 MPa); handled by the unresolved-at-h_min rule (handoff Decision 18)
