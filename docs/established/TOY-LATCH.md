# TOY-LATCH: established (audit round 1 passed, 2026-12-17)

- Play's lever table sets (free and latched) have one V8 object shape; a second shape through leverStep made test_toy_lever's held frame slower (0.315-0.444 ms measured by the orchestrator before the fix, 0.174 ms after, simulated on a busy PC); px2_twin/web/3d/toy/tables.js, latch.js, docs/handoffs/TOY-LATCH.md Decision 17
