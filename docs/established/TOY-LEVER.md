# TOY-LEVER: established (audit round 1 passed, 2026-12-16)

- Play's browser lever step (toy/lever.js) equals lever_model.simulate_lever bit for bit: worst relative difference 0.0 on every state after every step, 4 scripts of 5 000-46 000 steps, p2_sized; simulated; px2_twin/web/3d/test_toy_lever.py
- Lever let go from half draw (73.1 deg, p2_sized, mu 0.2 assumed) reaches the stow stop with 1.34 J after 58 ms; from 100 deg held still, 5.70 J; simulated (reduced model); docs/handoffs/TOY-LEVER.md
- Physics time per held 60 Hz frame in Play: 0.082 ms (333 substeps, 246 ns each), best of 3 batches on this PC under load (SwiftShader Edge); measured; docs/handoffs/TOY-LEVER.md
