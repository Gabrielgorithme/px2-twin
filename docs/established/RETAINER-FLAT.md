# RETAINER-FLAT: established (audit round 1 passed, 2026-12-28)

- Limb post, new shape (flat foot, two 5 mm pins per side in holes 4.6 deep, back 3 mm thicker): worst dry fire 1540 N gives foot 205 MPa u 0.74, pin hole mouth 213 MPa u 0.77, tension 219 MPa u 0.83 on 264 (simulated) - docs/handoffs/RETAINER-FLAT.md
- Pin's end presses a strip under 0.1 mm deep into the 6061 post: 0.09 to 0.11 % permanent strain at 1540 N, a second load adds under 0.001 % (simulated, yield curve assumed); accepted by Gabriel 12-28 - docs/retainer_flat/edge_results.json
- Today's post foot: 415 MPa in an ordinary shot (1015 N) against 276 yield; flange slip 1.27 in a shot, 1.69 in a dry fire (simulated; slip by hand calculation at friction 0.10) - docs/handoffs/RETAINER-FLAT.md

## Superseded: do not use any more

- Work ahead's pick of two 3 mm pins per side, worst u 0.53 (hand calculation): the hole reads 566 MPa (simulated, coarse mesh); replaced by two 5 mm pins under the post
- Post root u 0.90 in a dry fire (scaled, not solved): 499 MPa on today's part (simulated)
