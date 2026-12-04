# TWIN-6: twin API (builds, timeline per shot setting, live bolt-mass re-run, warm-up, cache)

Branch `run2/TWIN-6`. Code: `px2_twin/twin/service.py` (new), `px2_twin/api/server.py` (two new routes, GZip
middleware, a lifespan hook that warms the default build), `px2_twin/sims/shot_dynamics/sim.py` (additive:
`family_setup`, `simulate_kwargs`, `rerun_shot`; `run` now calls the first two, same code). Tests:
`tests/test_twin_api.py` (15), `px2_twin/twin/test_service.py` (2).

Tests: `pytest tests/test_line_endings.py tests/test_api.py tests/test_twin_api.py tests/test_cycle_contract.py
px2_twin/twin px2_twin/sims/shot_dynamics`: 85 passed, 2 skipped (the designed TWIN-1 reference skips), 752 s.

## Routes

- `GET /api/twin/builds`: every `data/twin/builds/*.json` definition (the latch spec file excluded) with label,
  notes, the whole definition, its state (`cold` / `warming` / `ready` / `error`) and warm-up progress; the default
  build; the limits.
- `POST /api/twin/timeline {build="p2_pick", bolt_gr=None, dry_fire=false, ea_kN=None, n=241, include_shapes=true}`:
  the cycle timeline (contract 1.2.0, the same body `POST /api/cycle` gives, with `validation`), plus
  `shot` (mode, bolt, EA, the ShotRow, E_shot and its basis, where the shot came from), `build` (definition, notes,
  run_build cache key, provenance), `twin_request` and `cache` (`computed` / `hit (memory)` / `hit (disk)`, seconds,
  key). `bolt_gr` None = shot_dynamics' timeline bolt, 250 gr; `ea_kN` None = the build's EA, 300 kN.
  Limits: whole grains 100 to 600; EA one of 75 / 300 / 1200 kN; otherwise 400 with the reason.
- While the build warms the endpoint answers **202** `{"status": "warming", "progress": "2/3 building the shot's
  static family ..."}`. The server starts warming `p2_pick` in a background thread at start (`PX2_TWIN_WARM=0`
  turns that off). A cold non-default build starts warming on its first request.

## How a shot setting is answered (no physics in the service)

1. Warm-up, once per build per process: `run_build` (TWIN-1 disk cache), then the shot's nock-path family with
   `shot_dynamics.sim.family_setup` and the inputs `run_build` gives the sim (nock kink 1.25, length kink 3.5236,
   cam D polylines), then `Fields` at the run's EA, then the validation report.
2. The run's EA and its timeline bolt (250 gr) or its dry fire: the run's own shot_dynamics output, untouched.
3. Anything else: `shot_dynamics.sim.rerun_shot` = `simulate` on the cached fields with the run's E_shot (nut-held,
   15.068 J), latched x, dt and nominal settings, then the sim's own `_row` and `timeline`; the dry fire is simulated
   once per EA (at 300 kN the run's own dry fire is kept). That output replaces `sims["shot_dynamics"]`; the loading
   sims are the run's, unchanged.
4. `CycleModel.from_result(...).timeline(n)` builds the payload (the adapter).

Answers are cached in memory and on disk (`scratch/twin_cache/answers/p2_pick_<key>.json`), key = run_build's cache
key, contract and shot_dynamics versions, service version and the request. One lock serialises every solve; a
cached answer is served without it.

## What the tests show (simulated numbers, assumed inputs: limb E 35 GPa, EA, masses)

| check | result |
|---|---|
| 250 gr and dry fire at EA 300, n 241 | whole payload equal to `CycleModel.from_result(run_build("p2_pick"))` (every field) |
| 154 and 400 gr | shot row identical to run_build's row (every field, bitwise); payload (native samples) equal to CycleModel on the run with a direct `simulate` output |
| 300 gr | equal to a direct `simulate` call: v 37.993 m/s, between 250 gr (41.177) and 400 gr (33.262) |
| bolt mass 154 / 300 / dry fire | the 200+ samples before launch identical |
| EA 75 / 1200 | loading samples identical to EA 300; 250 gr 42.145 m/s at 1200 kN against 41.177 at 300 |
| 99, 601, 300.5 gr; EA 100; unknown build | 400 |
| cold service | 202 with progress |

## Times (measured on the MSI, FastAPI TestClient, gzip on, 241 samples with shapes, about 4.2 MB of JSON)

| request | time |
|---|---|
| warm-up of `p2_pick` (run_build from its disk cache, family, fields, validation) | 14.2 to 15.0 s (72 s with a cold run_build, TWIN-1) |
| cached mass (memory) | 0.12 to 0.14 s (0.33 s including the client parsing 4.2 MB) |
| cached mass (disk, fresh service, build warm) | 0.006 to 0.034 s in the service (0.12 to 0.20 s with the JSON parse) |
| new mass, EA 300: 154 / 300 / 377 gr | 2.7 / 3.3 / 4.2 s |
| new EA (1200 kN, 250 gr: fields, dry fire, bolt) | 4.0 s |
| dry fire at a new EA (75 kN) | 2.4 s |

Under 1 s cached and under 10 s new: met. Most of a new answer is the adapter's `timeline(n)` (about 3 s: it walks
every native sample for the events), not the shot (`simulate` 1.1 s at 250 gr, 2.2 s at 600 gr).

## Still missing

- Effort per part in the payload (TWIN-8).
- A disk-cached answer is served only once its build is warm (the request key holds run_build's cache key, which
  the warm-up computes). After a restart, the first answers wait for the ~15 s warm-up.
- `n=None` (every native sample) is allowed and is about 1660 samples; with shapes it is large.

## Decisions

1. **The bolt re-run lives in the sim (`shot_dynamics.sim.rerun_shot`), not in the service.** Alternatives: call
   `simulate` from the service and build the row and timeline there (physics and the sim's private helpers in the
   service, against rule 3.2.1), or call `ShotDynamicsSim.run(bolts_gr=(g,))` per request (re-solves the family and
   the nut probe, about 40 s, over the 10 s limit). `rerun_shot` uses the same `simulate`, `_row` and `timeline` as
   `run`; the tests show a reference bolt comes out bitwise equal to the run's row.
2. **`family_setup` is extracted from `ShotDynamicsSim.run` and `run` calls it**, so the service's family is the
   run's by construction, not a copy of the code. Nothing computed changes (sim version kept at 1.2.0; the shot
   tests and the TWIN-5 engine-output hash test pass).
3. **EA 75 / 1200 re-run the whole shot (bolt and dry fire) on fields at that EA; E_shot stays the run's.** The
   nut-held energy is a static solve with a rigid string, independent of EA in shot_dynamics (`run` computes it once
   before any EA enters). Alternative: re-run `run_build` per EA (72 s cold, recomputes the loading sims which do
   not depend on EA): rejected.
4. **A dry-fire answer's shot output has empty `rows` and `timeline` and `timeline_bolt_gr` None** (at a re-run EA);
   a bolt answer carries that one bolt in `rows`. Alternative: always re-run the three reference bolts too (3 extra
   simulate calls, about 4 s, for numbers the answer does not show). The `shot` field states the source.
5. **Payload = the `/api/cycle` timeline body plus `shot`, `build`, `twin_request`, `cache` at the top level**, so the
   viewer's contract reader (TWIN-2 `readV1`) reads it unchanged. Alternative: nest the timeline under a key.
6. **Answers are cached as JSON text and the `cache` field is spliced in at return**: a memory hit costs no
   serialisation (0.002 s in the service). Disk cache under `scratch/twin_cache/answers/`, next to TWIN-1's.
7. **Warm-up through a FastAPI lifespan hook, `PX2_TWIN_WARM=0` to switch it off.** `on_event` is deprecated in this
   FastAPI (0.165). The existing tests use `TestClient(app)` without a context manager, so they never start it.
8. **No sensitivity study:** the task adds no physics and no number; every number is a sim's at the build's inputs.
