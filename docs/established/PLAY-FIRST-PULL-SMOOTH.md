# PLAY-FIRST-PULL-SMOOTH: established (audit round 1 passed, 2026-12-22)

- First lever pull in Play: longest main-thread work in one frame 39.4 to 49.9 ms on six fresh pages, page scripts alone at most 42.5 ms (measured, headless Edge D3D11, no profiler; the batch before had 2 of 6 pages with one frame over 50 ms): docs/handoffs/PLAY-FIRST-PULL-SMOOTH.md
- A byte vertex attribute read as float makes Direct3D build the plate shader again at its first draw, 130 to 170 ms without a picture (measured); FE flags are floats now: px2_twin/web/3d/fe_stress.js _buildRecord
