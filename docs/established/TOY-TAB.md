# TOY-TAB: established (audit round 1 passed, 2026-12-15)

- Cocking hand force at mu 0.2 (assumed), string on the hooks, p2_sized: peak 88.41 N pulling, 72.42 N frictionless, 56.87 N returning (draw ~116 mm); the returning force is >= 0.53 of the pulling one everywhere, so no self-locking; simulated, scratch/twin_cache/p2_sized_*_toy_cocking_1.0.0.json via px2_twin/twin/toy_pack.py
- Toy cocking tables at 0.5 mm (hooks) / 0.25 mm (stow) rear-pin spacing meet T-grid for every column on p2_sized and p2_pick, worst 0.40 of the bound (stow lever angle/joint); simulated, docs/handoffs/TOY-TAB.md
- Frictionless lever torque = string force x d(xR)/d(lever angle) to 1e-6 (virtual work), and the pulling sense of return_stroke.solve_point_sense equals carriage_statics._solve_point bit for bit; simulated, px2_twin/sims/carriage_statics/test_return_stroke.py

## Superseded: do not use any more

- TOY_PLAN prototype's return-stroke friction 'assumed equal to the pulling friction' -> the returning-sense statics solved (return_stroke.solve_point_sense), served as return_* columns
