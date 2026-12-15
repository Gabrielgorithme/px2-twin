# PERF-FLAKE: test_perf's FE on/off speed ratio: cause found, fix not yet made (session 1, 12-15)

Gate: `same_run_ratios.fe_on_vs_off <= 1.15` (`docs/handoffs/perf_baseline.json` `ratio_fe_on_vs_off_max`). Not
changed, nor any other limit there; the test is not skipped or marked flaky. Everything below was measured with test_perf's own
desktop page (`?perfcheck=1`, SwiftShader, 800 x 500 timed steps), with main's code (`fec3d4a7`), on this PC (MSI,
12 logical CPUs) with the run's other workers running.

## Result: it is not noise. FE-on costs more only while the slider plates show a moving-load field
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

## Changes in this session
- `px2_twin/web/3d/ws_v/a/perf_check.js`: `same_run_ratios.raw_ms` gives the 30 timed steps per condition in
  measuring order. They are reported only and gate nothing, and the gated numbers are computed exactly as before. With
  them a merge log shows the two clusters directly.
- `px2_twin/web/3d/test_fe_tex.py`: the `va-fe-check` page wait is now 1200 s instead of 600 s (spec, added 12-15: a
  wait for the page may be set from measured load). It is harness time only, and every assertion is unchanged. The
  numbers it rests on: page load to result 834 s on main and 827 s on PERF-5 at 100 % CPU (PERF-5 handoff, 12-10), and
  715-732 s on TWIN-FE-TIME and > 712 s on clean main with four workers (TWIN-FE-TIME handoff item 15). 1200 s is the
  slowest of these (834 s) x 1.44. This session did not time that page itself.

## Decisions
1. **Real cost, not noise, so the estimator stays as it is.** I tried a finer interleave (6 rounds x 5 steps, the six
   orders, median of the per-round paired ratios), one run only. I did not keep it. With a cost that depends on the
   phase, every median over the timeline still sits on the edge between the two clusters (three of the six rounds are
   slow), so it would only move where the gate flips. Making the gate "steadier" that way would hide a real cost of
   about 25 % for half the cycle. The alternatives were the spec's other noise remedies: discard blocks or pin threads.
   Neither applies to a cost that follows the sample.
2. **No change to the moving shader in this session.** The fix belongs to the moving-load FE program (FE_MODE 3). It
   needs a picture-identical check (DESIGN_LOCK: speed work must leave the picture unchanged) and before/after runs,
   which did not fit the time left.

## Next steps
1. **Fix the slowdown in FE_MODE 3**, keeping the picture the same. Start in `fe_moving.js` / `fe_stress.js`:
   `bindMoving`, `setPins`, the mode-3 vertex shader's row scan per pin. Candidates, in order:
   (a) the mode-3 program (`fe_moving.js` `feMoving`) does, per vertex and per pin, 4 coarse `texelFetch`es plus a
   fine-row scan (2+ fetches per row), on the plates' *detail* meshes, so test the cost per plate on the plain mesh
   and on the detail mesh;
   (b) skip the scan for vertices outside every pin's window (early out on a per-vertex q bound);
   (c) fewer texel fetches per row.
   Measure with `scratch/perfflake/probe.js`: the per-sample ratio for the moving samples should drop from 1.23-1.52
   to about the 1.02 of the other samples. Check the picture with GPU-MOVE's section 9 self-check (`?fecheck=1`) and
   a pixel hash at a draw sample.
2. If the shader cannot get cheaper without changing the picture, write it up for the coordinator. The 1.15 gate
   then honestly reads the moving plates' cost, and the limit is Gabriel's to decide.
3. Acceptance still open: >= 5 main runs for the distribution (3 so far, above, plus the merge readings 1.0904-1.2999
   in the spec); and after the fix, the before/after.
4. Tools (git-ignored, in this worktree): `scratch/perfflake/runs.py N out.jsonl tag` (own server, one browser per
   run, CPU and outside processes logged). Set `PF_PLAN="mainraw:0,new:0.2,..."` to alternate code variants
   `scratch/perfflake/perf_check_<v>.js` and inject a FE-on slowdown fraction: a spin of F x the step time after
   readPixels while `S.feStressOn`. `PF_FINAL=<v>` restores a variant at the end. Also `analyse.py`, `probe.py` /
   `probe.js` and `stop_ab.py <outfile>` (stops only that run's own PIDs). The first server warm of p2_pick in a cold
   worktree took ~45 min at 100 % CPU. Later starts warm from `scratch/twin_cache` in ~5 min. Run the 250 gr timeline
   pre-warm first (as test_perf does), or the page never reports.
