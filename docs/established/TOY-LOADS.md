# TOY-LOADS: established (audit round 1 passed, 2026-12-18)

- Page-side effort evaluation (toy/loads.js) equals the server's effort block at every timeline sample of p2_sized, p2_pick_strbal and p2_sized dry fire: worst relative difference 0 on u, stress, load and display u (simulated; px2_twin/web/3d/test_toy_loads.py, docs/handoffs/TOY-LOADS.md)
- Contact-state row gating (loads.js applies/stateOfSample, latch window W = latch_contact travel window 40 mm on both builds) selects the server's phase-gated rows at every timeline sample, 0 differences (simulated; docs/handoffs/TOY-LOADS.md)
- During Play's lever free flight the 1-DOF lever model feeds no midarm, slot or hand load (rows show no value); bow loads are the statics at the draw, marked ≈ (reduced model; toy/loads.js PLAY_LOADS)
