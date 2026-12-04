# TWIN-10: established (audit round 1 passed, 2026-12-04)

- Twin answer effort block v1.1.0 carries effort.sample_rows[i] = {u, stress, load_value} of every row valid at sample i (same row_value as utilisation), about +1.2 MB raw, 0.51 MB gzipped per answer (measured); px2_twin/twin/effort_timeline.py
- At the 154 gr stop peak on p2_pick_strbal the cam's AS-SIZE R0.25 post-root row reads u 0.752 (378.4 MPa at Tp 679.0 N) while the as-drawn R0.2 row governs at u 0.814 (409.5 MPa); simulated loads, assumed FE model; docs/handoffs/TWIN-10.md
- In a dry fire the 241-sample timeline never shows the cam above u 0.30 (max 0.295, latch): the brace-crossing peak (u 2.32 at EA 1200, assumed EA) is only in the shot's run maxima; derived from payload; docs/handoffs/TWIN-10.md

## Superseded: do not use any more

- TWIN-PLAN 7 TWIN-10 'at the 154 gr stop peak the cam shows the AS-SIZE post-root utilisation (0.75)' -> the cam colour shows the governing as-drawn R0.2 row (0.81 strbal / 0.80 p2_pick); 0.75 is the R0.25 reference row in the cam panel on p2_pick_strbal
