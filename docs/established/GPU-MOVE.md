# GPU-MOVE: established (audit round 1 passed, 2026-12-09)

- The twin draws the mid plates' moving-load field on the graphics card with max |u_card - u_server| = 2.38e-7 at five draw samples, full and lite (measured, docs/handoffs/GPU-MOVE.md)
- Moving field frame cost on SwiftShader: 1.009 x the plain baked field, same run (measured, docs/handoffs/GPU-MOVE.md)
- Moving textures on the card, shared by plate and mirror: full 32.46 + 9.70 MB, lite 8.11 + 2.42 MB; lite download 24.96 % of full (measured, docs/handoffs/GPU-MOVE.md)

## Superseded: do not use any more

- fe_moving_reference.js single fine window per vertex -> a loop over up to 16 chunk rows per vertex (n_win in texel 1 alpha), matching FE-MOVE's export (px2_twin/web/3d/fe_moving.js)
