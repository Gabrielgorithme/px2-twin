# FE-TRIG2: release-block twin model vs the field check's 20 coinciding points

**Outcome.** Coordinator 01:50 (DESIGN_LOCK section 0) chose to leave the block's "approximate" tag as is: no check
change, no re-run (Gabriel 12-09 "hobby project, don't overcomplicate"; TRIG-NOBLOCK, queued, may remove the release
block altogether). This file is the task's result; nothing else in the repository changed.

**Plain summary (for Gabriel).** The release block's field check still fails at its unchanged limit, so the field
keeps its "approximate" tag and nothing in the twin changed. A finer twin model cannot fix it. Drawing the block 25 times
more finely still gives only 14 of the 20 check points the check needs. The check counts twin points that sit exactly
(within 1 micron) on a node of the FE mesh. On this block those are only the CAD corners, and a finer drawing adds points
along edges and arcs, not new corners. Every number below is `simulated` (cached FE solve `42b850cdc6ae98d2`, no new
solve).

## Result: the check fails, stated plainly

Script `docs/fe/trig/block_tess_study.py` re-tessellates the twin's own CAD export (`PX2_2026-12-07_b.STEP`, the source
of mesh set `px2_2026-12-07_final`) with the twin pipeline's library (cascadio, as `tools/mesh_pipeline.py`). It takes the
block (NAUO203) in frame B and counts what `tools/fe/twin.py` check 2 counts: vertices within 0.001 mm of a block FE node
whose value is above 20 % of the 164.6 MPa FE peak (32.9 MPa).

| Tessellation (linear mm / angular rad) | Vertices (unique) | On an FE node | On an FE node and > 32.9 MPa (limit >= 20) | Vertices > 32.9 MPa | Highest vertex | Nearest vertex to the FE peak |
|---|---|---|---|---|---|---|
| 0.05 / 0.5 (the twin today) | 242 (110) | 58 | **10** | 80 | 117.6 MPa | 1.979 mm |
| 0.01 / 0.2 | 502 (240) | 60 | **10** | 204 | 119.3 MPa | 1.978 mm |
| 0.002 / 0.05 | 1810 (894) | 88 | **14** | 780 | 119.9 MPa | 1.978 mm |

The first row reproduces the registered field exactly (242 vertices, 10 matching points), which validates the script.
The FE peak (164.6 MPa at B(−197.954, 1.522, −0.345)) sits inside the Ø1.05 dowel bore, 2 mm from its ends. A tessellated
cylinder has vertices only on its end circles, so no tessellation puts a twin vertex near it either. The peak check still
passes through the surface-point branch (twin 160.8 MPa, −2.3 %, limit 5 %), as in FE-TRIG.

## Decisions

- **D1. The spec's route (a finer twin model of the block) was tested before being built, and it cannot pass.** The
  coinciding count rises 10 → 10 → 14 while the tessellation gets 25 times finer. Building a new mesh set for this would
  also change the GLB hash of every exported field (`export-all` would rewrite all of them), which breaks the acceptance
  line "other trigger fields byte-identical". So I did not build one.
- **D2. Routes that would pass, and why I did not take them on my own.**
  (a) Re-solve the block with FE nodes placed at the twin's 110 vertex positions (embedded points or split edges in
  gmsh; a `tools/fe/mesh.py` feature that does not exist yet, plus one Winder solve and a new two-density check). The
  count would pass, but the twin would show exactly what it shows now: the tag would go without any gain in accuracy. That
  is passing the check rather than meeting what it guards.
  (b) Turn on the block's display mesh (the FE surface itself, 1394 corner nodes, 1064 of them above 32.9 MPa) so the twin
  draws the real field, peak included. That is a real accuracy gain, but `twin.py` check 2 counts the GLB vertices, so the
  check would have to count display-mesh vertices for this field. That redefines the check, which the frozen acceptance
  does not authorise, and FE-EXPORT turned the trigger display meshes off for the FE-TEX frame-time limit (ratio 1.51
  against 1.15 with 13 of them on), which would need rechecking.
  The acceptance says a fail stops with needs_human, so I stopped here.
- **D4. Coordinator 01:50: leave the tag, no check change, no re-run.** The finding stands as the result. What it
  means for the twin: the block's colours top out at about 118 MPa on the drawn vertices (117.6 MPa today) while the FE
  peak is 164.6 MPa inside the dowel bore, so the twin under-shows the block's peak by about 28 %. The peak itself is
  correct in the field's metadata and passes the peak check (160.8 MPa surface point, −2.3 %). Route (b) below is kept
  written up in case TRIG-NOBLOCK keeps the block.
- **D3. Nothing in the twin, the manifest or the tests changed.** `manifest.d/FE-TRIG.json` keeps the
  `accuracy: approximate` entry and `tests/test_fe_trig.py` keeps asserting it (10 points).

## Next steps (only if TRIG-NOBLOCK keeps the release block)

Route (b), display mesh, is the one worth doing: it shows the real 165 MPa peak instead of ~118 MPa.
- Set `"display_mesh": true` on the `TriggerReleaseBlock#1` entry of `data/fe_fields/manifest.d/FE-TRIG.json`.
- Let `tools/fe/twin.py` check 2 count display-mesh vertices for a field that has one (a check change Gabriel approves
  by name; 1064 of 1394 corner nodes are above 32.9 MPa, so it passes).
- `python -m tools.fe export-all`, then re-run the FE-TEX self-test (sample-step ratio <= 1.15; FE-EXPORT measured 1.51
  with 13 trigger display meshes on, so one mesh should be checked, not assumed).
- Drop the tag and update `tests/test_fe_trig.py` to expect >= 20 points and no tag.
- Route (a), embedded FE nodes at the twin's vertices, would pass the count without showing anything new: not
  recommended.
