# FASTMERGE 2 (`coord/fastmerge2`)

Fast, practical merge pipeline for PX2 Run 2 without letting obvious breakages or stale caches slip onto `main`.

## 1. What changed (Options A + B + C-build-cache + D + E)

| Area | Change | Files |
|---|---|---|
| **A1. Restore sharding** | Lowered commit budget from 6.0 GB reserve / 2.0 GB per shard to **4.0 GB reserve / 1.2 GB per shard** (matching `mem_guard.py` and observed ~1.0 GB/shard). Keeps **2–4 shards** running instead of collapsing to 1 shard at 7.4–8.0 GB free commit. | `run2/QUEUE.json` |
| **A2. Fix `suite_twin_cache` bug** | Fixed `node_cache.shareable()` to detect class-level `Sim.run` replacement (the bug that broke `test_trig14.py`), plus `PATCH_WORDS` support for `docs/` study helpers. Re-enabled `suite_twin_cache: true`. | `px2_twin/core/node_cache.py`, `tests/test_node_cache.py`, `run2/QUEUE.json` |
| **A3. Parallel targeted tests** | Added `TARGETED_LOCK` so small non-browser targeted test runs (≤5 `.py` files, free commit ≥ 5.0 GB) no longer stall 40–86 min behind a merge suite holding `TEST_LOCK`. | `run2/run2.py`, `run2/QUEUE.json` |
| **B. Broader light merge** | Expanded `light_merge_paths` to `docs/**`, `new:data/fe_fields/**`, and `new:data/cad_exports/**`, plus `data/cad_exports/**` readers in `LIGHT_MERGE_READERS`. | `run2/run2.py`, `run2/QUEUE.json` |
| **C. Persistent build cache** | Added `_code_fingerprint()` (SHA-256 of `px2_twin/{core,twin,sims,effort}/**/*.py`) to `build.py:cache_key()` and PID-safe atomic writes + claim release on error. `run2.py` persists `PX2_TWIN_CACHE_DIR` in `run2_state/twin_build_cache` across merges (pruned to 20 newest JSON files). | `px2_twin/twin/build.py`, `run2/run2.py`, `tests/test_build_cache_key.py`, `run2/QUEUE.json` |
| **D. Affected-tests merge + periodic full suite** | `affected_merge_tests()` builds an AST reverse-import graph + dynamic folder rules + filename scan to run only impacted test files at merge (`merge_affected_only: true`, `tier3_always_full: false`). Core infrastructure (`conftest.py`, `pyproject.toml`, `engine.py`, `registry.py`, `schema.py`, `paths.py`, `data/presets/**`, edited snapshots) falls back to the full suite. Every `full_suite_every: 5` non-light merges runs the complete full suite and updates `green_sha`. Partial runs pass `prune=False` to `record_suite_times()` so `suite_durations.json` keeps timings for skipped files. | `run2/run2.py`, `run2/QUEUE.json` |
| **E. Browser gate, single shard & flake retry** | `browser_gate: true` skips `px2_twin/web/3d/**` unless UI/API/twin/effort/`cycle*` files changed (still runs on every 5th-merge full suite). `suite_browser_one_shard: true` keeps all `web/3d` files on one shard (one `uvicorn` server, serial Edge). `browser_flake_retries: 1` retries once serially if only `web/3d` files failed with a known load-timeout marker (`"did not run"`, `"viewer failed to load"`, `"TimeoutExpired"`, `"timed out"`). | `run2/run2.py`, `run2/QUEUE.json` |

---

## 2. Before and after

### Baseline measured from Dec 5–6 (`suite_durations.json`, `night_run.log`, `state.json`)
- **Full suite sequential CPU total:** 95 files, **3963.0 s (66.0 min)**.
- **Overnight merge runs:** collapsed to **1 shard** (`7.4 GB` free commit -> `(7.4 - 6.0) / 2.0 = 0 -> 1`), taking **51.5–55.4 min** per merge (`MID-BR` 55.4 m, `BOLT-G` 51.5 m, `TWIN-SMOOTH` 54.0 m) and **96 min** on failed 2-task trains.
- **Light merges triggered overnight:** **0 / 5**.
- **Builder -> Auditor wait behind `TEST_LOCK`:** **33–86 min** (`TWIN-EDGE` 86 m, `CAD-CARW` 54 m, `MID-BR` 52 m).
- **Shard count with new commit settings:** `pick_shards` gives **4 shards** at 10.4 GB commit / 5.3 GB RAM, and **2 shards** even under heavy 7.4 GB commit / 3.5 GB RAM load (vs. 1 shard previously).

### Simulated per-branch merge test workload (against true `main...branch` diffs)

| Task | Before (Dec 5–6) | After (FASTMERGE 2) | Mode |
|---|---:|---:|---|
| `MID-BR` (23 `docs/` files) | 55.4 min (95 files) | **0.2 min CPU (11.2 s)**, 2 files | Light merge |
| `CAR-W` (18 `docs/` files) | 28.5 min (95 files) | **0.2 min CPU (11.2 s)**, 2 files | Light merge |
| `CAD-CARW` (4 snapshot/doc files) | 39.3 min (95 files) | **3.5 min CPU (209.0 s)**, 6 files | Light merge |
| `FE-CCX` (26 files, `tools/` + `data/fe_fields/`) | ~55 min (95 files) | **2.1 min CPU (125.9 s)**, 6 files | Affected (browser gated) |
| `BOLT-G` (14 files, `sims/bolt/`) | 51.5 min (95 files) | **4.8 min CPU (287.8 s)**, 4 files | Affected (browser gated) |
| `DRY-PAST` (5 files, `sims/shot_dynamics/`) | 23.1 min (train) | **5.4 min CPU (325.4 s)**, 6 files | Affected (browser gated) |
| `CAD-SYNC` (22 files, `tools/` + `cad_exports/` + `tests/`) | ~55 min (95 files) | **10.4 min CPU (621.5 s)**, 13 files | Affected (browser gated) |
| `TWIN-EDGE` (14 files, `web/3d/`) | ~55 min (95 files) | **15.1 min CPU (906.4 s)**, 12 files | Affected (browser on 1 shard) |
| `TWIN-SMOOTH` (13 files, `api/` + `twin/` + `web/3d/`) | 54.0 min (95 files) | **27.8 min CPU (1665.0 s)**, 28 files | Affected (~10–15 min wall) |
| `TWIN-RING` (19 files, `shot_dynamics/` + `api/` + `web/3d/`) | 40.4 min (95 files) | **33.0 min CPU (1979.2 s)**, 32 files | Affected (~11–15 min wall) |
| `STR-MODEL` (20 files, `sims/` + `core/` + `api/` + `web/3d/`) | ~55 min (95 files) | **62.6 min CPU** (~16–22 min wall on 3–4 shards) | Affected (cross-cutting) |

- **Builder -> Auditor targeted test wait:** drops from **33–86 min** to **~0–2 min** via `TARGETED_LOCK`.
- **`test_trig14.py` with `PX2_TWIN_NODE_CACHE` enabled:** verified **7/7 passing** on both cold and warm runs (fixed class-patch sharing bug).

---

## 3. How to switch it off

Every feature is controlled in `run2/QUEUE.json` under `settings` (remember: `settings` changes take effect after restarting `run2.py`, while `DEFAULTS` in `run2/run2.py` stays backward-compatible):

- **Turn off affected-tests mode** (always run full suite on non-light merges):
  `"merge_affected_only": false`, `"tier3_always_full": true`, `"full_suite_every": 1`
- **Turn off browser gating / flake retry / single-shard grouping**:
  `"browser_gate": false`, `"browser_flake_retries": 0`, `"suite_browser_one_shard": false`
- **Turn off persistent build cache / node cache**:
  `"suite_persist_builds": false`, `"suite_twin_cache": false`
- **Turn off parallel targeted tests**:
  `"targeted_allow_parallel": false`
- **Restore original light-merge paths**:
  `"light_merge_paths": ["docs/**/*.md", "data/cad_snapshots/classification.json", "new:data/cad_snapshots/**"]`
- **Restore original shard commit budget**:
  `"suite_commit_reserve_gb": 6.0`, `"suite_shard_commit_gb": 2.0`
