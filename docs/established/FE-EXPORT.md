# FE-EXPORT: established (audit round 1 passed, 2026-12-09)

- live_u_peaks on the moving_midplate_v3 field: 0.48 s CPU per compute_fe_scales call (was 1.09 s), output bit-identical, measured; docs/handoffs/FE-EXPORT.md Decision 14
- FE-TEX browser self-test on this branch: sample_step_ratio 1.065 and fe_live old-path /scale median 1602 ms (wait 2 s), pass, measured on a loaded PC; docs/handoffs/FE-EXPORT.md Checks run

## Superseded: do not use any more

- live_u_peaks 0.95 s on the v3 field and FE-TEX fe_live.fallback_ok failing (handoff Next steps of continuation 1) -> 0.48 s CPU and fallback_ok true (Decision 14)
