# BOLT-GUIDE-REAL: the bolt stays in its guide on today's shape; 0.2 mm more wall gives the margin asked for

## Result (session 1, 2026-12-23)
Status: ready. CAD untouched (his file's hash is the mesh's: 4c4dbd6b...).
- **Today, design case (p2_sized, limb E 37):** least wall beside the lifted bolt **1.48 mm** against 1.35 needed: margin
  **0.13 mm, 0.08 after 0.05 of machining** (simulated). Worst place: x -20.14, the rear end of the full-height wall.
  With the string 0.055 lower at the latch: 0.09, 0.04 after machining. The bolt is held in every case run.
- **1.35 mm is a guideline**, not a real limit: it is BOLT-G's own check (`lateral_escape`; trough as wide as the bolt at
  the wall's top, 1.342 exact) and has no row in `0_rules_and_sources.md`. Physically the hold falls smoothly: side force
  over downward force to roll out is 2.25 seated, 2.13 at worst lifted (design), 2.06 (old 11-29 build).
- **Under 0.2 mm after machining, so the CAD change is: wall top 1.78 -> 1.98 mm above the trough bottom.** One dimension,
  `D4@Sketch1` of `BoltGuide.SLDPRT`; slopes and R5 rounds stay. Margin after machining becomes 0.24 (design), 0.21 (all).
- **1.41 or 1.37 (SHOT-REGISTRY-REAUDIT)?** 1.41, at x -20.14: reproduced. 1.37 subtracts a lift found at x -12.75, where
  the wall is gone; no section has it.
- The rail model now cuts its guide from the 12-22 CAD export. **Not changed:** the `bolt` plugin's nock checks still read
  the 11-30 guide, kept there as the old CAD's record (TWIN-REVIEW-FIX) and pinned by its tests; the twin's look is unchanged.

Auditor first: `guide_real.roll_out` and `test_guide_real.py`, then `docs/bolt/guide_real/results.json`.

## Numbers
| Guide (cad_read from export) | 11-30 (old sim) | today |
|---|---|---|
| floor z | 23.554 + 0.00304 x | 23.615 + 0.00320 x (SolidWorks: 23.614 + 0.00320 x) |
| floor x | -172.1 to -16.0 | -171.2 to -12.8 |
| trough radius / wall top, mm | 3.57 / 1.83 | 2.99 / 1.78 |
| wall 1.35 or more | whole length | x -22.20 to -16.18 |

| Shot, mu 0.1 (0.2 and 0.3 within 0.002 mm), simulated | nose lift | exit angle | wall left | margin | after 0.05 |
|---|---|---|---|---|---|
| 190 gr, 7075, 225 mm long (assumed bolt) | 0.178 | +0.30 | 1.62 | 0.27 | 0.22 |
| 190 gr, 183 mm long, heavier rod (assumed bolt) | 0.340 | +0.57 | 1.48 | **0.13** | **0.08** |
| 250 gr | 0.274 | +0.46 | 1.53 | 0.18 | 0.13 |
| 400 gr | 0.322 | +0.53 | 1.49 | 0.14 | 0.09 |
| 154 gr (regression row) | 0.350 | +0.59 | 1.47 | 0.12 | 0.07 |
| 183 mm 190 gr, string at z 24.93 at the latch | 0.381 | +0.64 | 1.44 | 0.09 | 0.04 |
| same, string on the nock groove's axis | 0.266 | +0.46 | 1.54 | 0.19 | 0.14 |
| same, string EA 159 / 270 kN | 0.335 / 0.353 | +0.56 / +0.59 | 1.48 / 1.46 | 0.13 / 0.11 | 0.08 / 0.06 |
| frozen 11-29 build, 154 gr, mu 0.2 (17.0 J at the bolt) | 0.412 | +0.74 | 1.41 | 0.06 | 0.01 |

| Along the trough, worst design case (greatest lift at each x) | wall | lift | left | side / down force, lifted |
|---|---|---|---|---|
| x -100 / -30 (rear strip, not meant to hold) | 0.23 / 0.15 | 0.05 / 0.26 | 0.17 / none | 0.39 / 0 |
| x -22 (rear slope) | 1.43 | 0.29 | 1.13 | 1.53 |
| x -20.3 / -18.1 (full wall) | 1.77 / 1.77 | 0.30 / 0.31 | 1.47 / 1.46 | 2.20 / 2.18 |
| x -17 / -15 / -13 (front slope) | 1.63 / 0.93 / 0.20 | 0.32 / 0.33 / 0.34 | 1.31 / 0.60 / none | 1.84 / 0.85 / 0 |

A stiff bolt is held by the best place it covers, so the full wall decides, not the slopes. Instants count until the shaft's
rear end reaches the full wall; after that the bolt is off the string and leaving.

| The 1.98 wall, clearances | value | label |
|---|---|---|
| carriage spacer through its stow swing | 0.69 mm (today 0.76, vertical) | today's meshes on the twin's stow path |
| carriage plates, sideways | 0.50 mm, unchanged | CAR-W |
| fletch over the walls | about 1.5 mm (1.716 less 0.2) | BOLT-VANES |
| bolt-hold arm | not above the cradle (ends at x -154.8) | mesh |
| string in a shot / cocking | never reaches the cradle (stops at x -32.65 at 190 gr) | BOLTGUIDE-WALLS, E 35 |
| string in a dry fire | **must rise 1.54 mm instead of 1.34**, same 20 deg slopes | simulated height |

Picture: `docs/cards/BOLT-GUIDE-REAL_wall.png`.

## Decisions
- 2026-12-23 Decided: raise the wall; alternatives a longer or shifted wall (lift changes only 0.006 per mm), steeper slopes
  (no added height); why: only height adds margin. Cost: the dry-fire string climbs 0.2 more. It adds metal, so before milling.
- 2026-12-23 Decided: keep 1.35 as the judging line, reported as a guideline; the force ratio is given beside it.
- 2026-12-23 Decided: two assumed 190 gr bolts, since none is drawn; the shorter one governs.
- 2026-12-23 Decided: old studies (`rail_study`, `guide_g_study`) ask for the 11-30 guide by name, so their records reproduce.
- 2026-12-23 The full study run peaked at 5.4 GB (over the 3 GB limit; the coordinator flagged it). The script now keeps only
  the cradle's arrays: 1.2 GB peak on two re-run cases (measured), same margins. The full run was not repeated, so its new peak
  is an estimate (about 1.5 GB).

## Next steps
CAD task (SolidWorks, with backup): `D4@Sketch1` 1.78 -> 1.98. `Sketch_ZoneA` already runs to 2.2, so it should still cut both
slopes; check that zone A stays 0.30 to 0.15 above the trough, that both slopes stay 20 deg from X 147.6, that `Fillet1` R5
rebuilds on the four edges, and that the flat top is about 1.4 mm long (B x -19.9 to -18.5). Then resync and set `MESH_SET`.
