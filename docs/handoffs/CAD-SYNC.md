# CAD-SYNC handoff: one command to bring a SolidWorks change into the twin (cosmetic / sim)

**Status: tool task done (ready for audit). Open finding: Gabriel's 12-04 reshaped Tensioner fails its re-validation; he decides
(coordinator 12-06 02:10: his part is not edited; recommendation = the fix direction below).**

## What exists

- `tools/cad_sync.py`: `cosmetic` (read-only SolidWorks pass, guard, then mesh set + part map + headless viewer
  check + commit list), `sim <part>|all` (the same plus the registry's recipe), `guard --record`, `registry`,
  `accept`, `replay`. `tools/cad_sync_sw.py`: the SolidWorks side over pywin32 (opens PX2 Load from disk,
  `EditRebuild3`, What's Wrong vs the known list, dated STEP copy, axle, every part read, closed without saving, CAD
  file list compared).
- `data/cad_sim_deps.json`: every CAD part of the 12-06 read (106 parts) is either a registry entry (sims/checks
  that read it, the values, the probes, recipe `auto` / `needs a task` / `none`) or in `no_sim_use`
  (`python -m tools.cad_sync registry` -> none missing). Auto recipes: Tensioner (TENS-ROOT2 FE on the part STEP,
  `docs/tens_root/sync_fe.py`), cams (mass vs TWIN-1C), tip assembly mass (LimbClampSpacer and the A. Cam parts).
- `data/cad_sync/reference.json`: the CAD the sims were validated on (Tensioner as CAD-A3 drew it, IgliCoating and
  MidPlateV2 before Gabriel's 12-04 edits; `docs/cad/CAD-SYNC/bootstrap_reference.py`).
- `docs/cad/CAD_SYNC.md`: the how-to for Gabriel. Tests: `tests/test_cad_sync.py` (guard, registry, box).

## Results (records in `data/cad_sync/records/`)

**CAD read-only**: three SolidWorks passes (12-05 read, 12-05 sim, 12-06 read2): 159 CAD files, size and mtime
identical before/after each (`cad_files.identical_after: true`); What's Wrong: nothing.

**Cosmetic, no change -> set unchanged** (`cad_sync replay`, scratch log): mesh set px2_2026-12-04 and its part map
rebuilt from the same STEP with 0 differences, viewer self-test draws it, badge "matches this build", pose check
0.246 mm (<= 1 mm), 214 parts loaded, 0 missing.

**Cosmetic guard on today's CAD (2026-12-06_read2, measured)**:

| part | what changed | guard |
|---|---|---|
| IgliCoating | mass 1.611 -> 1.597 g (-0.87 %), now 2 bodies, length end 249.9 -> 242.1 mm (part y; frame-B x); y range (carriage_gap) unchanged | cosmetic OK |
| SliderBody_MidPlateV2 / mirror | mass +0.003 %, 15 -> 19 cylindrical faces (fillets), every bore and slot end in place, box unchanged | cosmetic OK |
| LimbClampSpacer (x2) | 6061-T6 1.696 g -> PLA black 0.779 g | REFUSED (material) -> `sim LimbClampSpacer`: tip mass 71.27 -> 69.44 g per side, inside the shot model's 55-70 g band (63 g assumed): PASS; **TO DO** (needs a task): PLA under the M4 clamp preload (~3.7 kN on ~62 mm2 ≈ 60 MPa vs ~50 MPa PLA, assumed): creep/preload loss unchecked |
| Tensioner | mass 44.249 -> 43.690 g (-1.26 %) | REFUSED -> `sim Tensioner` |

**`sim Tensioner` reproduces TENS-ROOT2** (`docs/cad/CAD-SYNC/fe_summary.json`, simulated, linear TET10):
- Pipeline check: TENS-ROOT2's own WL model written as a STEP and sent through the STEP path (import, placement,
  half cut, mesh, solve) gives its L0 peaks within -0.9..+2.3 % (c brace root 213.6 -> 218.4 MPa/kN, wing
  241.2 -> 240.2).
- The part as CAD-A3 drew it (L0-L2, every peak's last halving <= 4.0 %, converged): governing **c leg2 brace wing
  445 MPa, margin 1.13 (TENS-ROOT2: 445 MPa, 1.13)**; all 16 rows pass, worst root 1.10 (c leg2 brace, TENS-ROOT2
  1.21). Wing rows within ±6 % of TENS-ROOT2; root rows 4-15 % lower because the CAD's root is not the model's
  (peak at x -218.9 on the drawn root fillet vs TENS-ROOT2's) - all >= 1.10, so the drawn part was valid.

**Open finding: `sim Tensioner` on Gabriel's 12-04 reshape (Tensioner_2026-12-05_sim.step, today's part, 43.690 g): FAIL**

In short: root peaks 580-623 MPa, margin 0.81-0.87, not converging (+31..36 % per halving) at the chamfer/fillet
edge. That is a sharp re-entrant edge, not a real stress value. CAD-A3's shape gives margin 1.13 (converged).

| case | root MPa (L2) | last halving | margin 7075 | TENS-ROOT2 | wing margin |
|---|---|---|---|---|---|
| c leg2 brace | 623 | +35.5 % | **0.81** | 1.21 | 1.16 |
| c L brace | 580 | +30.7 % | **0.87** | 1.25 | 1.25 |
| c brace | 583 | +35.7 % | **0.86** | 1.30 | 1.20 |
| b brace | 378 | +32.0 % | 1.33 | 2.16 | 1.66 |
| rear stops | 233-311 | +17..26 % | 1.62-2.16 | 2.16-3.06 | 2.46-3.62 |

All root peaks sit at one point, B(-217.67, 10.5, 17.99), and grow 17-36 % per mesh halving: a sharp inside edge,
not a converging stress. The geometry there: the reshape added a ~1 mm chamfer (cone face, z 17.9-18.9) on the
edge that runs into the take-up-leg root fillet (cylinder x -219.8..-217.9, y 10.5..12); the fillet now stops at
z 18.9 and the chamfer meets the y 10.5 face with no radius. Root section at x -217.7 only -4 % (65.7 -> 63.0 mm2):
the section is fine, the notch is the problem. The wing is unchanged (within 2 % of A3). Nothing was accepted; the
twin and the reference keep CAD-A3's Tensioner.

**Fix direction**: at the take-up-leg root, keep CAD-A3's fillet running the full height (remove the new chamfer
where it crosses that fillet, or blend chamfer and fillet with R >= 1 mm), then rerun
`python -m tools.cad_sync sim Tensioner` (~80 min, 3 GB peak). The rest of the reshape can stay.

## Decisions

1. **Part box from `IBody2.GetExtremePoint` (exact), `GetBodyBox` only as fallback.** The 12-05 read refused
   IgliCoating and SliderBody_MidPlateV2 because, inside PX2, `GetBodyBox` read MidPlateV2 as x -60..60 and
   IgliCoating y from -92.6 (volumes unchanged; the same parts opened alone read tight). Alternatives: loosen the
   box tolerance (would hide real moves) or drop the box probe (drift reads plate levels from it). The exact read
   changes no threshold; with it both parts pass and the guard still catches the Tensioner and the spacer.
2. **Reference = the CAD the sims were validated on, not "the last export"**, bootstrapped from the pre-edit STEP
   copies, so Gabriel's 12-04 edits are judged against what TENS-ROOT2 / SLIDE-CHK checked.
3. **`--accept` only for parts no sim reads** (recipe `none`); a sim-read part needs `sim` or `accept --by <task>`.
4. **A non-converging peak is reported as FAIL/NOT CONVERGED, never PASS** (3 levels, < 5 % last halving).
   Audit fix 12-06: `sim Tensioner --levels 1|2` used to count as converged; it now reads NOT CONVERGED (FAIL
   if the margin fails), so a short run can never rewrite `data/cad_sync/reference.json`
   (`tools/cad_sync.py` `tensioner_row`, tests `test_fewer_than_three_fe_levels_is_never_a_pass`,
   `test_short_fe_run_through_the_recipe_does_not_pass`). Alternative: refuse `--levels < 3` outright; kept the
   option because a 1-level run is a useful quick look, and its verdict says it is not one.
5. **LimbClampSpacer**: the mass recipe passes; the material change leaves a TO DO line instead of a verdict (no
   model of PLA under bolt preload exists; inventing one is outside this task).
6. Gabriel called IgliCoating / MidPlate / Slider M edits cosmetic; the guard agrees for IgliCoating and both
   MidPlateV2 plates. "Slider M" (PlateSliderV3_M) reads unchanged (2.566 g, no finding).
7. **Gabriel's Tensioner is not edited; the twin stays on the last validated Tensioner (CAD-A3) until he decides**
   (coordinator 12-06 02:10). `data/cad_sync/reference.json` keeps CAD-A3's Tensioner (44.249 g, 15746.94 mm3), and
   nothing was accepted from the 12-04 reshape. Alternatives: fix the chamfer myself (his experimental part, his call)
   or accept the reshape (it fails). Note for the 3D view: the committed mesh set px2_2026-12-04 (TWIN-13 export,
   12-04 10:28) predates CAD-A3's Tensioner (mesh box y +/-35.2 mm, front end x -180.7, vs CAD-A3 +/-47.5 and
   -182.5). That is a visual difference only (no sim reads the mesh), and it is left as is. The next
   `cad_sync cosmetic` export after Gabriel's decision brings the view up to date. Rebuilding a mesh set now from
   the CAD-A3 STEP copy would mix two dates in one set.
