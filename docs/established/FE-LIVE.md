# FE-LIVE: established (audit round 1 passed, 2026-12-07)

- Compact fe_scales block for 2 real FE fields x 355 samples (p2_pick, 300 gr): 17,355 B plain and 1,633 B gzip-6 vs 126,184 B old /api/fe_fields/scale JSON (measured, docs/handoffs/FE-LIVE.md).
- Kept gzip-6 shot timeline payload (effort: true, fe: true): 806,679 B vs 9,548,443 B plain, served in 28.1 ms vs 330.3 ms TestClient wire median (measured, docs/handoffs/FE-LIVE.md).
- End-to-end revisited-setting browser round trip (300 gr, headless Edge SwiftShader, median of 6): 149.4 ms vs 769.6 ms old two-request path, 5.15x faster (measured, docs/handoffs/FE-LIVE.md).
