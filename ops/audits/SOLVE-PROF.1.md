# Audit SOLVE-PROF #1 — PASS-WITH-NOTES
Run 2, 2026-12-06T23:23:41+01:00, branch `run2/SOLVE-PROF`.

Waiting for the independent timing and cache-integrity sanity check to complete.
### Audit of `run2/SOLVE-PROF` (Tier 2, round 1)

#### 1. Diff & Hygiene
- `git diff --stat main...HEAD` adds only four new files and modifies zero existing files:
  - [SOLVE-PROF.md](file:///C:/PX2work/wt2/w1/docs/handoffs/SOLVE-PROF.md)
  - [solve_profile.json](file:///C:/PX2work/wt2/w1/docs/handoffs/solve_profile.json)
  - [__init__.py](file:///C:/PX2work/wt2/w1/px2_twin/twin/checks/__init__.py)
  - [profile_new_setting.py](file:///C:/PX2work/wt2/w1/px2_twin/twin/checks/profile_new_setting.py)
- No edits to the solver, service, API, page, tests, `run2/`, `CLAUDE.md`, `.gitattributes`, or `ops/`.
- Units (Frame B: `mm`, `N`, `MPa`, `deg`, `s`) and provenance labels (`measured`, `estimated from measured stages`, `assumed`) are used consistently.

#### 2. Acceptance Verification
- **Profile script & cache safety:** [profile_new_setting.py](file:///C:/PX2work/wt2/w1/px2_twin/twin/checks/profile_new_setting.py) creates a private `TwinService(answer_dir=Path(tmp_dir), disk_cache=False)`, warms `p2_pick`, solves three never-cached settings in Pass A (`287, 288, 383 gr` at EA `300 kN`) and three under `cProfile` in Pass B (`291, 292, 385 gr`), asserts `cache_status == "computed"`, and verifies `scratch/twin_cache/answers` is unchanged (`28 -> 28` files by relative path, byte size, and `mtime_ns`).
- **Stage breakdown, PC load, answer size & time:** [SOLVE-PROF.md](file:///C:/PX2work/wt2/w1/docs/handoffs/SOLVE-PROF.md) reports 21 exclusive wall stages with `module:function` names summing within `0.002 %–2.107 %` of wall time (requirement: `<= 10 %`), top `cProfile` functions (`>= 3 %`), PC load before/mid/after (`82.3–100 %` CPU, `10.39–11.24 / 15.83 GB` RAM, `cpu/wall` per run), full payload breakdown by top-level key/phase/field/shape/effort, and 9 flag/request ablations.
- **Options, recommendation, follow-up scope, `## Decisions`:** Sections 4–5 list 9 options with estimated seconds saved on both laptop (`12.8 s`) and desktop (`~9.5 s`) baselines, recommend **Option 1 (1a + 1b + 1c) + Option 6**, name the exact follow-up files and acceptance checks, build nothing, and record 5 choices under `## Decisions` that comply with `run2/DESIGN_LOCK.md` section 0.

#### 3. Code & Fact Verification + Independent Sanity Check
- **Source-code claims confirmed:**
  - `CycleModel.timeline()` ([cycle_adapters.py](file:///C:/PX2work/wt2/w1/px2_twin/core/cycle_adapters.py#L1862-L1867)) builds `self.native_samples()` solely to detect `string_holder` transitions and discards them, and strips `shapes` only at the end ([cycle_adapters.py](file:///C:/PX2work/wt2/w1/px2_twin/core/cycle_adapters.py#L1880-L1881)).
  - `simulate_losses()` ([losses.py](file:///C:/PX2work/wt2/w1/px2_twin/sims/shot_dynamics/losses.py#L762-L769), [losses.py](file:///C:/PX2work/wt2/w1/px2_twin/sims/shot_dynamics/losses.py#L895-L897)) builds `limb_modes(setup, 1, 40)` and calls `strain_now` every `5 us` (every step post-launch), while `ringdown()` ([ringdown.py](file:///C:/PX2work/wt2/w1/px2_twin/sims/shot_dynamics/ringdown.py#L120-L196)) never reads `r.strain`.
  - [workstation.js](file:///C:/PX2work/wt2/w1/px2_twin/web/3d/ws/workstation.js#L379-L383) issues a second `POST /api/twin/timeline` with `n: null, include_shapes: false, ringdown: !!req.ringdown` and immediately discards `W.D.samples = null`.
  - All measured numbers in the three recorded facts match [solve_profile.json](file:///C:/PX2work/wt2/w1/docs/handoffs/solve_profile.json).
- **Independent sanity check:** Ran a private `TwinService` (temp `answer_dir`, verified both `scratch/twin_cache` and `scratch/twin_cache/answers` unchanged) on two fresh settings (`289 gr` first-EA and `293 gr` warm-EA, EA `300 kN`):
  - `289 gr`: `13.85 s` wall / `12.34 s` CPU (`cpu/wall = 0.891`, unaccounted `1.33 %`), `ring_fields_init = 0.406 s`, top 3 stages (`ring_simulate 5.150 s`, `timeline_native_events 2.924 s`, `shot_simulate 2.749 s`) = `78.2 %` (`80.5 %` excluding one-time `ring_fields_init`).
  - `293 gr`: `15.16 s` wall / `13.64 s` CPU (`cpu/wall = 0.900`, unaccounted `0.002 %`), top 3 stages (`ring_simulate 6.587 s`, `timeline_native_events 3.908 s`, `shot_simulate 1.887 s`) = `81.7 %`; `342` samples, `9.24 MB` raw; `native_samples()` built `2,477` `CycleSample` objects for just `3` `string_holder` transitions; `limb_modes(1, 40)` measured `0.262 s`.

#### 4. Non-Blocking Notes
1. **Option 1 savings on the `311 gr` (`12.80 s`) baseline (~1 s optimistic):** Subtracting cross-bolt upper bounds (`3.0 s` + `3.8 s` from `383/288 gr`) from `311 gr`'s `12.80 s` yields the reported `~6.0–6.5 s` (`~50 %`) in [SOLVE-PROF.md](file:///C:/PX2work/wt2/w1/docs/handoffs/SOLVE-PROF.md#L184) and Fact 3. Strictly on `311 gr` (`timeline_native_events 2.36 s`, `shot_simulate 1.55 s`, `ring_simulate 7.14 s` with `~0.69 s` `strain_now` + `~0.26 s` `limb_modes`, `effort_json_loads 0.13 s`), Option 1 saves **~5.0–5.6 s (39–44 %)** (`12.8 s -> ~7.2–7.8 s`, desktop `~9.5 s -> ~5.3–5.8 s`), while heavier/longer-launch bolts (`383 gr` ~49 %, independent `293 gr` ~47 %) do approach 50 %. Properly labelled `estimated from measured stages` and does not change the recommendation or follow-up scope.
2. **`fe_scale_extra_req` timing includes minor harness overhead (~0.23 s):** In [profile_new_setting.py](file:///C:/PX2work/wt2/w1/px2_twin/twin/checks/profile_new_setting.py#L489-L499), `fe_wall` (`9.466 s`) wraps `_solve_timed()`, which runs post-solve `gzip.compress` (`0.148 s`) and an extra `json.loads` on the `4.88 MB` internal timeline before `compute_fe_scales`; `cpu_wall_ratio` (`0.716`) and `unaccounted_pct` (`0.006`) were left from before `wall_s`/`cpu_s` were overwritten (`6.906 / 9.466 = 0.730`). Impact is ~2.4 % and `FE-LIVE` eliminates this request.
3. **Minor table typo:** In [SOLVE-PROF.md](file:///C:/PX2work/wt2/w1/docs/handoffs/SOLVE-PROF.md#L130), `string_primary_* + cable_secondary_*` raw bytes are written `578,706` vs `578,718` in [solve_profile.json](file:///C:/PX2work/wt2/w1/docs/handoffs/solve_profile.json#L3018-L3067) (12 B difference).

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Option 1 savings on the 311 gr (12.80 s) baseline are ~39-44% (12.8 s -> ~7.2-7.8 s; desktop ~9.5 s -> ~5.3-5.8 s) rather than ~50% (12.8 s -> ~6.0-6.5 s) in SOLVE-PROF.md §5 and Fact 3, because cross-bolt upper bounds (from 383/288 gr) were subtracted from 311 gr; across bolts the real range is ~39-49% (383 gr ~49%, independent 293 gr ~47%), so the recommendation and follow-up scope are unchanged.",
    "In px2_twin/twin/checks/profile_new_setting.py:489-499, fe_scale_extra_req wall_s (9.466 s) includes _solve_timed's post-solve gzip (0.148 s) and extra json.loads (~0.08 s), and cpu_wall_ratio/unaccounted_pct were not recomputed after overwriting wall_s/cpu_s (~2.4% effect; FE-LIVE removes this request).",
    "Minor 12 B sum typo in docs/handoffs/SOLVE-PROF.md:130: string_primary_* + cable_secondary_* raw bytes sum to 578,718 B in solve_profile.json (printed as 578,706)."
  ],
  "summary": "Verified diff (4 new files only, zero solver/service/API/page/protected-path edits), all acceptance lines, JSON-to-handoff arithmetic, source-code claims (cycle_adapters.py, losses.py, ringdown.py, workstation.js), and ran an independent private-service check on 289/293 gr confirming stage shares, 2,477 discarded native samples for 3 holder transitions, 0.26 s limb_modes cost, and unchanged caches. Verdict: PASS-WITH-NOTES (no C1 defects; minor ~1 s optimism in the 311 gr Option 1 projection noted)."
}
```
