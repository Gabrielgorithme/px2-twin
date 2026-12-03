# AS-SIZE: established (audit round 2 passed, 2026-12-03)

- PX2 dry fire with no yield up to string EA 320 kN (about 270 at E 40), limited by the cam's R4.0 primary post root (R0.25) with the lug re-laid at -2.5 deg full depth: 478 MPa at EA 300 vs 503 (simulated, assumed model; docs/handoffs/AS-SIZE.md, docs/as_size/cam_post_fe.json)
- LimbClamp 7075-T6 wall 3.0: clamped-edge slot-wall bending 99 MPa at 154 gr and 278 MPa at EA 1200 (margin 1.81), 10^5-shot margin 4.41; mesh-converged 0.231 MPa/N of exit force (simulated, assumed model; docs/as_size/clamp_plate_fe.json, hand_checks.json)
- As-drawn LimbClamp 6061-T6 wall 2.0: 256 MPa at 154 gr (yield margin 1.08, 0.94 at E 40), 10^5-shot margin 0.60, dry fire to EA 210 kN only (simulated, assumed model; docs/as_size/hand_checks.json)

## Superseded: do not use any more

- AS-SIZE first pass LimbClamp slot-wall 316 / 164 / 459 MPa (singular surface von Mises on the fixed edge) -> converged clamped-edge bending 256 (6061 or 7075 at 2.0, 154 gr) / 99 (3.0, 154 gr) / 278 MPa (3.0, EA 1200)
- BAL-04 cam stresses scaled from a 6061 hand figure (post 382 MPa, H1 hole 20 MPa at EA 1200) -> 3D FE 1075 MPa post root, 990 MPa H1 boss root, 316 MPa H1 hole wall at EA 1200 (simulated)
