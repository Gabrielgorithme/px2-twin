# STR-02 rework after audit STR-02.1: work in progress

Written 2026-12-01 by the first rework session on WINDER. If you read this, the session ended before submitting. Continue from here; do not start over.

## What the audit asked (ops/audits/STR-02.1.md) and where each point stands

| # | Asked | State |
|---|---|---|
| F1 | refine the anchors next to the boundary, restate best fill and frontier with the resolution | stages `refine_energy` (28 anchors x 4 cables) and `refine_fill` (24 anchors x 7 cables) written in `sweep_stages.py`; raw output `audit_out/str02/refine_*.csv` (git-ignored, on WINDER only) |
| F2 | exclude anchors inside cam radius + post radius of the axle path | done in code: `keep_out_mm()` = 33.57 (largest pitch radius) + 9.0 (CableKnob groove circle R 7.5 + cable 1.5) = 42.57 mm; every solve now records `post_axle_min_mm` over the stroke; `feasible()` requires it |
| F3 | best energy at width <= 25 next to <= 30, z-stack numbers, CAD request for limb spacing | picks `*_w25*` in code; z values re-read from the export meshes (limbs z -8.20..16.80 and 30.00..55.00, LeftCam 19.08..27.48, clamps to 18.68 / from 27.88); **CAD request for the limb spacing not filed yet** |
| F4 | headline the best-energy anchor on its own side | picks `t5_cap1.0_y15_maxenergy`, `..._cady_maxenergy` in code |
| F5 | brace-against-catch flag in the CSV and the feasibility list | done in code: `CATCH_SEAT_X = -38.01`, `catch_ok`, `feasible()` requires it |
| F6 | label the cable-track end, CAD request for both groove ends | request CAD-1796092216 filed. Mesh read (scratch `s02r/groove2.py`): the R28 cable groove bottom (r 26.50) runs to 56.53-56.58 deg, then turns inward: the twin's 56.5 deg is the real end of the arc |
| F7 | two sentences | to correct in map.md from `map_summary.json` keys `suspect` and `corr_eta_fill_status_ok` |

## Found in the rework, not in the audit

**The primary track.** The twin runs the primary R6 corner from 180 to 61.9 deg (cam frame, about (-26.561, 7.372)). In the LeftCam export mesh the R6 groove (bottom r 4.50) exists from 180 to 131.8 deg only. Today's build leaves the cam at 151-177 deg over the stroke (inside). The first submission's max-energy pick is at 142 deg at brace (inside). Its max-fill pick (primary +51) is at 84 deg at brace and 128 deg at full draw: wholly on track geometry the mesh does not show. So every long-primary result (roughly primary > +32) is flagged, not excluded: column `pri_in_mesh_groove`, picks `*_pri*`. It is in request CAD-1796092216.

**The axle path.** The audit took the axle travel as (-68.3, 115.5) to (-69.3, 47.3). In the solved cases it is not: the max-energy pick has the axle at (-69.8, 122.4) at brace and (-65.4, 69.2) at full draw. The keep-out therefore uses the solved path per case.

## What is next, in order

0. Root searches of the first submission accepted cap ± 0.003 %, so some ended just above the cap and gave no valid point. Stages `polish_1.0_5`, `polish_1.0_6`, `polish_0.77_5` redo those aiming just inside the cap (band [cap − 0.003, cap]). A chain `refine_fill → polish ×3 → axle` was started in the background on WINDER (log `C:/PX2work/run/STR.scratch/s02r/chain.log`; it prints POLISH_DONE and AXLE_DONE). If `audit_out/str02/polish_*.csv` or `axle.csv` are missing or short, rerun the stage: polish skips what is already in band, axle is resumable.
1. `python -m px2_twin.sims.string_opt.sweep --stage axle --workers 4` (about 2 300 re-solves, 40 min): adds `post_axle_min_mm` and `pri_leave_*` to the rows of the first sweep. Resumable.
2. `python -m px2_twin.sims.string_opt.map_report`, look at the picks, then `--stage details`, then `map_report --details audit_out/str02/details.json`. `map_report.py` was patched heavily and **has not been run yet**: expect small errors.
3. Rewrite `docs/strings/map.md` and `ops/reports/STR-02.md` from the new `map_summary.json`. Answer F1 to F7 and O1 to O8 one by one in the report.
4. File the CAD request for the limb spacing (F3) with the final width numbers.
5. `python -m pytest -q px2_twin/sims/string_opt`, then the full suite once, then submit.

## Tests
`python -m pytest -q px2_twin/sims/string_opt/test_sweep.py`: 10 passed before the `pri_leave` patch. Not rerun since.

## PC
4 workers give about 56 solves a minute. Nothing abnormal.
