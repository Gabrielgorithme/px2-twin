# FIX-TWIN11: established (audit round 1 passed, 2026-12-12)

- The twin's bolt group matrix is the payload bolt pose (origin_B, string centre); BOLT-NOCK's display_pose is the inner group 'bolt_drawn' (matrix = payload^-1 x drawn), drawn pose identical to 6ce335e9 within 1.1e-13 mm (simulated), px2_twin/web/3d/shot.js updateBolt, docs/handoffs/FIX-TWIN11.md
