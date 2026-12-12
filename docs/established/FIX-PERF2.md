# FIX-PERF2: established (audit round 1 passed, 2026-12-12)

- test_perf red since 12-12 was LIMB-ROOT-TWIN's patch buffers: fe_uploads_per_step_vs_off[bufferSubData] 2.1 (budget 0), 0 after the fix, simulated (SwiftShader counter), docs/handoffs/FIX-PERF2.md
- FE-on draw calls in test_perf's fe_stress scenario: 517, exactly at draw_calls_playback_max 517 (513 + 4 limb patch draws), simulated, docs/handoffs/FIX-PERF2.md
- Repainting the limb patches every step would cost 4 bufferSubData per step (one per limb) against a budget of 0; a per-draw uFeScale uniform or a state offset costs nothing, assumed from the code, docs/handoffs/FIX-PERF2.md

## Superseded: do not use any more

- LIMB-ROOT-TWIN decision 9 (all eight patches in one mesh, one draw call): now one mesh per limb, 4 draws, so the patches add no per-step upload
