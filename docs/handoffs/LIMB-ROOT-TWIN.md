# LIMB-ROOT-TWIN: LIMB-ROOT's solved root and tip on the twin's limbs; limbs in the mesh view

Branch `run2/LIMB-ROOT-TWIN`. Spec `run2/specs/LIMB-ROOT-TWIN.md`. No CAD, no solve. Labels: the fields are LIMB-ROOT's
(`simulated` loads on p2_sized, `assumed` nominal material, CAD geometry); every distance, count and time below is
`measured` in the twin page.

## Plain summary
- In FE stress, the four limbs now show LIMB-ROOT's solved strain at the root (inside the holder and over the
  retainer crown, s −58 to +30 mm from the clamp point) and at the tip (inside the LimbClamp, from the exit zone to the
  limb end), in place of the dark-grey mask (it was magenta before 12-09). The free length between keeps FE-LIMB's beam
  field. The patches move with the limb at every frame.
- The colours use TWIN-GAB4's limb scale (|strain| / 0.78 %, display only; every check still judges 0.77 %). Under the
  crown at full draw the compression face is 0.843 % on LIMB-ROOT's base mesh (converged −0.99 %): over the scale,
  dark red either way. The FE panel of a selected limb says what the root and tip are: a 2D section result, the same
  across the width, its loads, its material range and its peaks, including the converged crown value and its flag.
- In the mesh view, the limbs now show LIMB-ROOT's real 2D element edges at the root and tip (column lines across the
  flats and round the rounded edges, layer lines along the edges) and FE-LIMB's beam element stations along the free
  length as section rings, with the same toggle and line colours as the other parts.

## What is drawn, and from where
- `tools/fe/limb_root_twin.py` (`python -m tools.fe.limb_root_twin`, a few seconds, no solve) packs
  `data/fe_fields/limb_root/<root|tip>_<state>.json` (LIMB-ROOT, px2.fe_field2d) into
  `data/fe_fields/limb_root/twin_limb_root.json` (px2.limb_root_twin v1, 267 kB): per state the fibre strain on
  LIMB-ROOT's 0.25 mm × 11-level grid, the limb element columns of LIMB-ROOT's base 2D decks (read from the deck
  builders `root2d.root_case` / `tip2d.tip_case`, never solved), FE-LIMB's 61 beam stations, and the source files'
  hashes (a test refuses a stale pack).
- `px2_twin/web/3d/fe_limb_root.js` (`LimbRootView`): per limb rig of the animator, one root patch and one tip patch
  round the 30 × 5 stadium (25 mm flats + R 2.5 rounds, 18 points per ring, 0.012 mm outside the face, polygon offset)
  at the grid columns that carry the field (decision 9), all eight patches in one mesh drawn with the FE view's own
  material (decision 8); each vertex has a station on the CAD limb centreline and an offset, and goes through the limb's
  own rule (`Animator.poseLimbPoints`, the code `deformLimb` now uses for the limb mesh itself), re-posed whenever the
  limb is. The 2D value at the vertex's n is used on the flats and the rounds (constant across the width).
- Which state: the one beside the FE-LIMB case the FE view picks for that limb at the sample (`case_map`):
  latched_E35 → full, latched_E40 → full_E40, shot_peak_154gr_E35 → shot, brace_E35 → brace. Dry fire has no LIMB-ROOT
  state: the root and tip stay masked (dark grey) and the panel says why. rear_stop / rear_stop_E40 are in the pack
  (and in the panel numbers via the case selector if a rear-stop limb case is ever added) but no FE-LIMB case maps to
  them today.
- Viewer: `viewer.js` builds `S.limbRoot`, syncs it in `drawNow` only while FE stress or the mesh is on (nothing at all
  otherwise), adds its lines to the limb's FE panel, and exposes `PX2V.limbRoot()` (state, drawn peaks, positions).

## Numbers

### Drawn peak vs LIMB-ROOT's tables (fibre strain, %)
Root: tension face max / compression face min over s −58..30 (LIMB-ROOT table 2b). Tip: exit-zone tension max /
compression min (table "Tip in the LimbClamp", a ≥ −3). The drawn field is LIMB-ROOT's grid plus the tables' two face
extrema inserted at their own s (FE node values; the grid columns fall up to 0.125 mm beside them and read up to
0.010 points less, e.g. rear stop −0.8662 on the grid against −0.8766 at the node).

| State | Root drawn max / table | Root drawn min / table | Tip drawn max / table | Tip drawn min / table |
|---|---|---|---|---|
| brace | 0.1811 / 0.1811 | −0.2245 / −0.2245 | 0.0317 / 0.0317 | −0.0459 / −0.0459 |
| full | 0.6880 / 0.6880 | −0.8427 / −0.8427 | 0.1253 / 0.1253 | −0.1767 / −0.1767 |
| rear_stop | 0.7150 / 0.7150 | −0.8766 / −0.8766 | 0.1314 / 0.1314 | −0.1851 / −0.1851 |
| shot | 0.1591 / 0.1591 | −0.1969 / −0.1969 | 0.0278 / 0.0278 | −0.0403 / −0.0403 |
| full_E40 | 0.6890 / 0.6890 | −0.8462 / −0.8462 | 0.1253 / 0.1253 | −0.1756 / −0.1756 |
| rear_stop_E40 | 0.7161 / 0.7161 | −0.8803 / −0.8803 | 0.1454 / 0.1454 | −0.2111 / −0.2111 |

Equal to 1e-6 points in the pack (`test_twin_file_is_current_and_peaks_equal_tables`) and to 1e-9 in the page
(the browser check reads the peaks the page computed from the vertices it coloured). The compression face under the
crown converges to −0.9919 % (full) / −1.0218 % (rear stop) on LIMB-ROOT's third mesh: the panel quotes it beside the
base-mesh value and its flag against 0.77 %. The colour is the same either way (u 1.08 or 1.27 on the 0.78 % scale:
the over-limit colour).

### In the page (p2_pick, `audit_out/limb_root_twin_browser.json`, headless SwiftShader, measured)
Every limb at three samples: state picked, drawn peaks (computed by the page from the vertices it coloured), and the
distance from the patch vertices (every 37th, root and tip) to the limb's own posed GLB surface.

| Sample (phase) | FE-LIMB case → state | Root max / min, % | Tip max / min, % | Distance to the posed limb p50 / p95 / max, mm (Limb#1,#2 / #3,#4) |
|---|---|---|---|---|
| 0 (return; the tip 62.9 mm from its CAD pose) | latched_E35 → full | 0.687981 / −0.842679 | 0.125255 / −0.176728 | 0.022 / 0.060 / 0.849 · 0.028 / 0.088 / 0.860 |
| 206 (latched, trigger pull) | latched_E35 → full | 0.687981 / −0.842679 | 0.125255 / −0.176728 | 0.021 / 0.056 / 0.849 · 0.028 / 0.089 / 0.860 |
| 216 (launch) | shot_peak_154gr_E35 → shot | 0.159095 / −0.196878 | 0.027759 / −0.040331 | 0.021 / 0.056 / 0.849 · 0.028 / 0.089 / 0.860 |

- The distance limits are VIEW-MESH's (p95 ≤ 0.25, max ≤ 1.0 mm, median ~0). The max sits where the GLB's faceted
  R 2.5 rounds and end corners meet the patch's 9-point rounds; the 0.012 mm lift is in the median. A pose error would
  move the median by millimetres. The right limbs carry the mirrored n (sign −1, checked: the tension face is the
  cushion side on all four).
- Peak positions (Limb#2, full): root tension max at s 17.40 (B frame −270.11, 79.39), compression min at s 16.50
  on the crown side; tip at a −2.66 / +1.48. They are LIMB-ROOT's positions.
- Mesh view: 15,548 line segments per limb (root 186 element columns and 16 layers, tip 97 columns, 50 beam rings),
  visible with the toggle, hidden when it is off.

### Frame time (`V.frameTime(20, true)`, the cursor stepping one sample per frame; PC shared with other agents, so only the ratio in one run means anything)
| Run | FE stress, without → with the patches (median ms) | FE stress + mesh, without → with the limb lines (median ms) |
|---|---|---|
| run A | 2737.5 → 2793.3 (×1.020) | 3807.0 → 3928.9 (×1.032) |
| run B | 4871.3 (p95 7462: a load spike on the PC) → 2789.7 | 3942.9 → 4119.2 (×1.045) |

Re-posing the four limbs' patches and lines when the limb moves takes 59–94 ms (`lastPoseMs`, SwiftShader), the
same order as the limb mesh's own deformation. Nothing is synced while FE stress and the mesh view are both off
(the default Effort view). No budget was edited; `test_perf.py` is not in the targeted list and was not run.

## Decisions
1. **Overlay patches posed by the limb's own rule, not a colour change on the GLB limb.** The limb GLB has a vertex
   station only every ~12 mm along the limb (FE-LIMB), so its vertex colours cannot show a 0.5 mm crown contact or
   reach the tables' peaks. Alternatives: a per-fragment shader on the limb mesh keyed by (s, n) (one more FE material
   mode in fe_stress.js, more code in a shared shader for the same picture); a FE display mesh for the limb (fe_stress
   refuses display meshes on bending parts). The patches reuse `poseLimbPoints`, so they cannot drift from the limb.
2. **Hand-over to FE-LIMB's beam at root s 30 mm and tip a −2.663 mm.** Root: s 30 is LIMB-ROOT's beam check station
   (−0.5 to −2.2 % against the twin beam), clear of the crown contact (s 15–19) and of the 2D model's loaded cut
   (s > 39). Tip: −2.663 is the first node column of LIMB-ROOT's exit zone (a ≥ −3, tip2d.py); starting there makes
   the drawn tip peak the table's exit-zone peak exactly (starting at −3.0 put an interpolated column 0.0003 points
   above it at brace). The 2D root field replaces the beam over s 0..30 too, because it is the better model there
   (real crown instead of the rigid clamp) and holds the root's peak (s 16–17.4). Alternative: replace only the masked
   s < 0: rejected, the root's tabled peaks sit at s > 0 and would not be drawn. The seam steps by the two models'
   difference (≈ 2 % at s 30; FE-LIMB is p2_pick, LIMB-ROOT p2_sized).
3. **Tables' face extrema inserted at their own s** (FE node values) rather than showing only the 0.25 mm grid, which
   misses the rear-stop compression peak by 0.010 points. Alternative: re-export a finer grid from the cached decks:
   rejected, the decks are in another worktree's scratch and re-solving 12 cases is out of proportion.
4. **Base-mesh field drawn, converged crown value quoted, not painted.** The tables (and the field files) are base mesh;
   the converged −0.99 / −1.02 % exists only as a point value from the third mesh. Painting it would invent a field
   shape; quoting it (with "over 0.77 % if the rule applies") keeps LIMB-ROOT's open question visible. The colour is the
   over-limit colour in both cases.
5. **State follows the FE-LIMB case of the limb (case_map); dry fire keeps the mask.** No LIMB-ROOT dry-fire state;
   scaling the shot state would not be "drawn from LIMB-ROOT's data".
6. **FE-LIMB's manifest and fields untouched.** Its root and tip vertices stay `not_converged` in the beam field (the
   beam has nothing there), so FE-LIMB's numbers, keys and `export-all` stay as they are; the patches cover them. The
   FE panel still lists FE-LIMB's masked regions, with LIMB-ROOT's line below saying what is drawn over them.
7. **No budget touched.** The perf budgets (`test_perf.py`) and every threshold are unchanged; the patches are synced
   only while FE stress or the mesh view is on, and re-posed only when the limb is.
8. **The patches use the FE view's own baked-mode material (continuation, pre-audit failure).** The first version
   coloured the patches through their own vertex-colour Lambert material. The FE self-check (`test_fe_tex` browser,
   `?fecheck=1`) then counted 5 FE shader programs against its limit of 4 (`programs_ok`). Now
   `FEStressView.overlayMaterial(look)` gives a mode-1 FE material made by the same code as the parts' (`_newMat`),
   with the shading of a mode-1 material the parts already use in that look, so three.js reuses that program; the
   patch carries `feU` = |eps| / 0.78 % and `feFlag` 0, `uFeScale` stays 1. The colours, bands, edge smoothing and
   legend-true switch are now the FE view's by construction. Measured: 4 programs, limit 4. Alternatives: pre-compile
   the old material at load (hides the cost from the gate without removing it); unlit colours (still a new program).
9. **Fewer columns and one draw call (same failure, `dmesh.sample_ratio_ok`).** With the patches on, the check's
   FE-on / FE-off sample step was 812 / 699 ms = 1.162 against 1.15. A run with the overlay switched off (local stub,
   not committed) gave 773 / 696 = 1.112, so the patches cost ~35 ms a step in SwiftShader. Thinning the columns
   (`thinColumns`: drop a column where every state's field is linear to 0.001 % strain at every n level, spans ≤ 2 mm so
   the chord sags < 0.01 mm under the 0.012 mm lift, each state's max and min column always kept, so the drawn peaks
   stay the tables') cut the columns from 442 to 100 per limb (root 361 → 76, tip 81 → 24) but the step only to 806 ms (1.156). The eight patches are now one mesh (one draw; its index holds the shown
   patches only) and drawn before the parts (renderOrder −1); neither moved the ratio beyond the run-to-run noise
   (1.195, 1.181). So the cost is not vertices, draw calls or overdraw as tried: **open, see Next steps.** The 0.001 % tolerance is 0.13 % of the 0.78 % colour scale (a band is 1/12 of it). Alternatives:
   hiding the patches in the self-check pages like TWIN-GAB4 did for the mesh (rejected: the patches are part of the FE
   colours that budget measures); loosening 1.15 (not authorised).

## Tests
Continuation (decisions 8-9; PC shared with other agents throughout, SwiftShader):
- `px2_twin/web/3d/test_limb_root_twin.py -k browser` on commit "eight patches in one mesh": **passed** (20 min,
  9 min of it waiting for the browser lock). Drawn peaks equal the tables (1e-9) at samples 0 / 206 / 216; patch to
  posed limb p50 0.022-0.028, p95 0.068-0.099, max 0.849-0.860 mm (limits 0.05 / 0.25 / 1.0). Re-posing the four limbs'
  patches and lines: 13.6 ms (was 59-94 ms: no normals to compute with the FE view's flat-shaded material). Frame time
  (`V.frameTime`, one run): FE stress 4058 → 4298 ms with the patches (×1.059); mesh on 3807 → 4308 ms with the limb
  lines (×1.13; the mesh view has its own budget in `test_view_mesh.py`, not in the FE colour gates).
- `test_fe_tex_browser_selftest`, the gates this continuation fixes:

  | Code | FE programs (limit 4) | FE-on / FE-off sample step, ms (limit 1.15) |
  |---|---|---|
  | first version (own Lambert material, full grid, 8 meshes) | 5 (fail) | 812 / 699 = 1.162 (fail) |
  | overlay switched off (local stub, reference) | 4 | 773 / 696 = 1.112 |
  | FE material + thinned columns | 4 | 806 / 697 = 1.156 (fail) |
  | + one mesh (a queued browser test was warming its server meanwhile) | 4 | 824 / 690 = 1.195 (fail) |
  | + patches drawn first (renderOrder −1) | 4 | 779 / 660 = 1.181 (fail) |

- `px2_twin/web/3d/test_limb_root_twin.py`: 3 data tests pass. Its browser test was run through the same JS
  (`JS_RUN`) by a driver with stage logging (`scratch/lr_drive.py`; the pytest run hit its 25 min timeout on a first
  version whose FE toggle could land before the FE catalogue). Its assertions, checked on the saved result, pass.
- Targeted (non-browser parts): `tests/test_line_endings.py` 4 passed, `tests/test_fe_limb.py` 14 passed,
  `tests/test_twin_ui.py` passed, `px2_twin/web/3d/test_view_mesh.py` passed, `px2_twin/web/3d/test_fe_tex.py`: one
  failure, `test_export_all_idempotent_and_never_solves`. That test re-exports every registered FE field and asserts a
  re-run under 2 s. This task changes no manifest, no `tools/fe/twin.py` / `export_all` and no field. A re-run alone
  hit a 15 min timeout on the loaded PC, so the failure message was not captured. It is not attributed to this task,
  but it is not verified either.
- The browser tests of test_view_mesh / test_fe_tex were not run (each 5–10 min of shared browser time).

## Reproduce
```
PYTHONPATH=. python -m tools.fe.limb_root_twin         # data/fe_fields/limb_root/twin_limb_root.json (no solve)
python -m pytest px2_twin/web/3d/test_limb_root_twin.py  # data checks + browser check (audit_out/limb_root_twin_browser.json)
```

## Next steps
Done: everything in the acceptance except one gate. `test_fe_tex_browser_selftest` still fails on
`dmesh.sample_ratio_ok` (FE-on / FE-off sample step 1.156-1.195 with the patches; 1.112 with the overlay stubbed off;
limit 1.15, not to be loosened). `programs_ok` is fixed (4 / 4). Every other gate passes. `test_limb_root_twin.py`
passes (data and browser) and the non-browser targeted tests pass (30).

Left: find what the patches add to a sample step in `fe_check.js` 8c (`measureSteps`: `V.setSample` then a direct
`renderer.render` at 320 × 200, no `drawNow`, so `LimbRootView.sync` does not run inside the step). Tried and ruled
out as the main cost: vertex count (442 → 100 columns), draw calls (8 → 1), overdraw (renderOrder −1). Still to check:
1. Profile the step with and without the overlay (TWIN-GAB4's profiling driver pattern: the test's page URL
   `ws_v/a/index.html?build=p2_pick&nodense=1&shadows=0&fecheck=1`, CPU profile through CDP), or read `perf` timings:
   per step `setU.refreshEffort` → `applyAppearance` now calls `LimbRootView.applyLook` →
   `FEStressView.overlayMaterial` (sets five uniforms, scans `this.mats`), cheap in theory but per step.
2. Whether the overlay's FE material forces three.js to re-upload or re-validate something each render (the patch
   mesh's material is shared in program but not in object with the parts; uniforms upload per object).
3. Run the stub comparison twice more to see the noise: the reference 1.112 is a single run.
   The stub is one line in `viewer.js` `drawNow`: `if (false && S.limbRoot && (S.feStressOn ...` (do not commit it).
Command: `C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe -m pytest px2_twin/web/3d/test_fe_tex.py -k browser -x -s`
(10-20 min on the shared PC; grep its log for `sample_step_` and `false flags`). Do not run a second browser test at
the same time: its server warm-up loads the CPU during the measurement.
