# PERF-FLAKE: test_perf's FE on/off speed ratio: a real FE-on cost, reduced (sessions 1-2, 12-15)

## Result (session 2)
- **Cause (session 1, below):** a real cost, not noise. FE-on steps are slower only on the samples where the slider
  plates show their moving-load field (FE_MODE 3), so the gate's median of 30 sat on the edge between two clusters.
- **Why that program was slow (session 2):** every `texelFetch` in the mode-3 program split its texel index with
  `i % uFeMvDim.x` and `i / uFeMvDim.x`, an integer division by a uniform. The twin's renderer here is SwiftShader (CPU),
  which has no SIMD integer division and runs it lane by lane, twice per fetch, about 9 fetches per pin, up to 4 pins per
  vertex, on the plates' detail meshes.
- **Fix:** `px2_twin/web/3d/fe_moving.js`: both moving textures are always 2048 texels wide (`movingTextures`, now the
  exported `FE_MV_TEXW = 1 << FE_MV_TEXW_LOG2`), so the shader takes `(i & 2047, i >> 11)`, the same texel. No value,
  file or uniform changes. **Picture identical, measured:** full 800 x 500 frame hashes (FNV-1a of `readPixels`) of all
  30 test_perf samples with FE on are the same before and after (`scratch/perfflake/p_old1.json` vs `p_new1.json`; the
  frames are deterministic between page loads).
- **Before/after, same probe** (`probe2.js`, FE on vs effort, 5 steps per sample, measured 19:42-20:00): FE-on / effort on the
  13 moving samples, median **1.334 -> 1.147**; the 17 others 1.059 -> 1.087 (noise; that program did not change).
- **Gate, test_perf's own page** (`runs.py`, one browser per run, other workers, SolidWorks and 25-35 outside python
  processes running every time):

| code | runs | fe_on_vs_off, sorted | median | over 1.15 | moving-sample median | other samples | CPU mean |
|---|---|---|---|---|---|---|---|
| main (`fec3d4a7` shader) | 5 | 1.0137, 1.0775, 1.1402, 1.1692, 1.2307 | 1.1402 | 2 | 1.242 | 0.976 | 95-100 % |
| fixed | 9 | 0.9569, 0.9972, 0.9979, 1.0270, 1.0434, 1.0678, 1.0947, 1.1240, 1.1286 | 1.0434 | 0 | 1.135 | 0.944 | 87-98 % |
| fixed + injected 20 % FE-on slowdown | 1 | **1.3102, fails** | | | | | 92.7 % |

  Main's 5: 18:55 and 19:25 (the session-1 targeted pytest) plus three of the 20:03-20:29 old/new pairs
  (`ab.jsonl`, `ab_mv.jsonl`). The fixed 9: the three paired runs and the six of `after.jsonl` (20:35-21:01). The paired
  runs alone (old -> new, alternating page loads): 1.2307 -> 1.1240, 1.0137 -> 0.9972, 1.0775 -> 1.1286: the gate's
  run-to-run spread under load (about +-0.08) is as large as the effect, which is why the per-sample numbers are the
  before/after. Per-run excess of the moving samples over the others, median: **0.263 -> 0.131**.
- **Targeted tests with the fix (21:03-21:28):** `tests/test_line_endings.py` 4 passed; `px2_twin/web/3d/test_perf.py`
  5 passed, gate **1.1216** (a 10th fixed run under the limit). Also `test_fe_tex.py::test_fe_tex_browser_selftest`
  passed: the mode-3 values on the card match the server's to 2.7e-7 at most (limit 2e-4), and GPU-MOVE's own moving
  frame ratio reads **1.047** (FE-MOVE3 recorded 1.135-1.171 for it, 12-14).
- **Not done, honestly:** the fix halves the moving plates' cost but does not remove it. On the 4-plate draw samples
  FE-on is still 1.15-1.35 x effort in the probe. The highest fixed run is 1.1286 (2 % under the limit). The injected
  run fails, so the gate still sees a 20 % FE-on slowdown. No limit in `perf_baseline.json` changed, the test is not
  skipped or marked flaky, and the estimator is main's.

## Session 1: how the cause was found
Gate: `same_run_ratios.fe_on_vs_off <= 1.15` (`docs/handoffs/perf_baseline.json` `ratio_fe_on_vs_off_max`). Not
changed, nor any other limit there; the test is not skipped or marked flaky. Everything below was measured with test_perf's own
desktop page (`?perfcheck=1`, SwiftShader, 800 x 500 timed steps), with main's code (`fec3d4a7`), on this PC (MSI,
12 logical CPUs) with the run's other workers running.

### Result: it is not noise. FE-on costs more only while the slider plates show a moving-load field
The gate is the median of 30 FE-on steps over the median of 30 FE-off steps (30 samples spread over the timeline,
3 rounds of 10). The per-sample step times are **bimodal**. The FE-on step is 1.23-1.26 x the FE-off step on the same
sample in the cocking phases (catch end, draw, latch: samples k = 3..16 of the 30). Everywhere else the two are equal
(0.97-1.01). So about half of the 30 FE-on steps are in the slow cluster, the median of 30 lands on the edge between
the two clusters, and a few ms of anything moves the gate between ~1.0 and ~1.25. This is why it read 0.80-1.30 across
merges.

Three page loads, per-sample ratio FE-on / FE-off, measured (`scratch/perfflake/ab.jsonl`, raw steps in the report's
new `raw_ms`):

| run | layout | CPU mean | outside processes | gate | k = 3..16 median | other 16 median |
|---|---|---|---|---|---|---|
| 18:55 | main (3 x 10) | 99.5 % | 35 python, 5 msedge, 13 webview2, ccx, SolidWorks | 1.1402 | 1.258 | 1.010 |
| 19:08 | 6 x 5 trial (not kept) | 97.7 % | 33 python, 5 msedge, 13 webview2, SolidWorks | 1.0681 (pooled 1.1154) | 1.231 | 0.973 |
| 19:25 (the targeted pytest, final committed code = main + `raw_ms`) | main (3 x 10) | 91 % at the end | (not logged) | **1.1692, fails** | 1.274 | 1.063 |

The FE-synthetic condition, measured between the FE-on blocks, is not slowed in the same steps. The slow steps follow
the sample, not the clock, so load bursts do not explain them.

**Which part** (`scratch/perfflake/probe.js`: the normal page, FE on vs effort, 5 timed steps per sample, every FE
part's state read back per sample, measured 19:18-19:22): the slow samples are exactly those where the four slider
body plates (`SliderBody_OutPlateV2#1`, `SliderBody_MidPlateV2#1` and their mirrors) are in **FE_MODE 3, moving-load
field (GPU-MOVE / FE-MOVE3 pins), on their detail meshes**:

| plates in moving mode | samples (phase) | FE-on / effort per sample |
|---|---|---|
| 4 | draw, latch (6 samples) | 1.23, 1.46, 1.23, 1.37, 1.45, 1.52 |
| 2 (OutPlate + mirror) | late latch, stow, trigger_pull (7) | 1.25, 1.14, 1.11, 1.36, 1.31, 1.18, 1.46 |
| 0 | return, catch, launch, after_shot (17) | 0.88-1.13, median 1.02 |

So each moving plate costs about 15-25 ms of a ~220 ms step (simulated: SwiftShader at 800 x 500). The FE-on triangle count
(427k vs 302k effort, detail meshes) is the same in every phase, so it is not what changes. FE-MOVE3 (12-14) already
recorded this shader's cost (`frame_ratio 1.171 -> 1.135`, "re-measure pending"), and TWIN-FE-TIME (12-15) gave the
plates their moving fields through stow and trigger_pull (its table rows 100-101). That is consistent with the gate
failing more often since 12-14, but this session did not measure the commits before those merges.

## Changes, session 2
- `px2_twin/web/3d/fe_moving.js`: texel index split by shift/mask in `feMvC` / `feMvF`; `FE_MV_TEXW_LOG2`,
  `FE_MV_TEXW` exported and used by `movingTextures`. Nothing else.
- Not kept: the same change to the K-basis program (FE_MODE 2, `fe_stress.js`, `t % uFeTexW`). With it, every one of
  the 30 frame hashes changed (`p_new2.json`), so it was not picture-identical as written (cause not found: a failed
  compile would also explain its lower FE-on time). Reverted before the after-series; it is in `ideas`.

## Changes, session 1
- `px2_twin/web/3d/ws_v/a/perf_check.js`: `same_run_ratios.raw_ms` gives the 30 timed steps per condition in
  measuring order. They are reported only and gate nothing, and the gated numbers are computed exactly as before. With
  them a merge log shows the two clusters directly.
- `px2_twin/web/3d/test_fe_tex.py`: the `va-fe-check` page wait is now 1200 s instead of 600 s (spec, added 12-15: a
  wait for the page may be set from measured load). It is harness time only, and every assertion is unchanged. The
  numbers it rests on: page load to result 834 s on main and 827 s on PERF-5 at 100 % CPU (PERF-5 handoff, 12-10), and
  715-732 s on TWIN-FE-TIME and > 712 s on clean main with four workers (TWIN-FE-TIME handoff item 15). 1200 s is the
  slowest of these (834 s) x 1.44. This session did not time that page itself.

## Decisions (1-2 session 1, 3-4 session 2)
3. **(session 2) Fix the program, not the estimator.** The cost was real, so the gate stays main's median of 30 interleaved
   steps. Shift/mask instead of `%` and `/` gives the same texels for any index >= 0 with a 2048-wide texture, so it
   leaves the picture exactly as it was (checked by frame hashes). Alternatives: a per-sample bake pass (u per vertex
   rendered once per record into a float texture, shared by a plate and its mirror) would cut more but is a larger
   change whose bit-identity is not guaranteed; fewer pins or a coarser field would change the picture.
4. **(session 2) Mode-2 change dropped** on the hash evidence above, although it looked equivalent on paper.
5. **(session 3, merge rework) No `established` lines in the result block.** The merge failed only
   `tests/test_twin_ui.py::test_audits_parse_the_established_first_lines` (`PERF-FLAKE`, round 0). PERF-FLAKE is Tier 1,
   so it has no audit round, and the orchestrator writes a facts file `docs/established/PERF-FLAKE.md` ("audit round 0
   passed") at merge whenever the result lists established or superseded lines (`run2/run2.py` `write_facts_file`,
   called with the task's audit count). The test rightly requires round >= 1. The code, the gate numbers and the test
   stay as they are. The facts stay in this handoff, and the result block leaves `established` and `superseded` empty,
   so no facts file is written. Alternatives: let the test accept round 0 (rule 6 forbids it, and round 0 is not an
   audit) or edit `run2/` (read-only). Session 3 targeted run (12-16 03:49-04:02): `tests/test_line_endings.py` plus
   that twin_ui test 5 passed, and `test_perf.py` passed with gate **1.0779** (the 11th fixed run under 1.15).
1. **Real cost, not noise, so the estimator stays as it is.** I tried a finer interleave (6 rounds x 5 steps, the six
   orders, median of the per-round paired ratios), one run only. I did not keep it. With a cost that depends on the
   phase, every median over the timeline still sits on the edge between the two clusters (three of the six rounds are
   slow), so it would only move where the gate flips. Making the gate "steadier" that way would hide a real cost of
   about 25 % for half the cycle. The alternatives were the spec's other noise remedies: discard blocks or pin threads.
   Neither applies to a cost that follows the sample.
2. **No change to the moving shader in this session.** The fix belongs to the moving-load FE program (FE_MODE 3). It
   needs a picture-identical check (DESIGN_LOCK: speed work must leave the picture unchanged) and before/after runs,
   which did not fit the time left.

## Next steps (only if the gate fails again at merge)
1. The remaining moving cost is in the 4-plate draw samples (k = 3..8). The next cut without a picture change is the
   bake pass of decision 3 (plate and mirror share one moving record, so half the work), then the fine-row scan.
   Check with `probe2.js` (frame hashes and per-sample ratios), then `runs.py`.
2. Tools (git-ignored, in this worktree): `scratch/perfflake/runs.py N out.jsonl tag` (own server, one browser per
   run, CPU and outside processes logged). Set `PF_PLAN="mainraw:0,new:0.2,..."` to alternate code variants
   `scratch/perfflake/perf_check_<v>.js` (or `mv<v>` for `fe_moving_<v>.js`) and inject a FE-on slowdown fraction: a spin of F x the step time after
   readPixels while `S.feStressOn`. `PF_FINAL=<v>` restores a variant at the end. Also `analyse.py`, `probe.py` /
   `probe.js` and `stop_ab.py <outfile>` (stops only that run's own PIDs). The first server warm of p2_pick in a cold
   worktree took ~45 min at 100 % CPU. Later starts warm from `scratch/twin_cache` in ~5 min. Run the 250 gr timeline
   pre-warm first (as test_perf does), or the page never reports.
