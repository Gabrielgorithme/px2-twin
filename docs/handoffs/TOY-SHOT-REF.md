# TOY-SHOT-REF: the shot, baked for Play

## In plain words
When the nut slips off the sear in Play, the twin no longer computes anything: it plays back the shot sim's own run
for the bolt you loaded, from release through the bolt leaving, the string stopping the limbs, and the ringing dying
out. Each run is the audited shot sim (BAL-03) followed by the twin's ring-down sim, called exactly as the twin's
timeline calls them; the bake's numbers are bit for bit the build's own rows (checked for 154 gr and the dry fire,
and against `rerun_shot` for 154 gr). Nothing about the shot sim was changed.

The server keeps a thinned copy of each run: 1 700 to 4 000 time points for a bolt (154 gr: 3 658 of 14 245 records every 10
microseconds, release to settled at about 142 ms) and about 280 for the dry fire. Played back between the kept points,
it gives back every recorded point of the full run within the limits: nock, bolt and bow coordinate within 0.01 mm,
speeds within 0.01 m/s, every force within 0.1 % of its peak. Each force's peak is stored at the sim's exact time
and plays back exactly. The limbs, cams, strings and tips are looked up from a table on the bow coordinate built
from the same family the shot sim uses, within half the agreed tolerance of the timeline's own pictures.

The price is size. The planner expected about 30 kB per bolt; a bolt is 1.3-1.7 MB of JSON (about 0.55 MB gzipped
on the wire). Almost all of it is the 140 ms ring-down: the nock rings on the taut string with a period of about
0.2 ms, and the 0.01 m/s speed limit and the 0.1 % force limit need a point every few records to follow it. The
launch alone (to about 8 ms) needs about 360 points. Baking a bolt takes about 10 s on a quiet PC (the ring-down is 4-6 of
them); the whole grid of 53 settings took 18 minutes in the background while other work shared the PC (78.6 MB on
disk, 28.6 MB gzipped). Nothing was loosened to get there.

## What was built
- `px2_twin/twin/toy_shot_pack.py` (new): `run_setting` (the sims' calls), `full_series` (the 10 us records),
  `choose_samples` (the measured sample choice), `replay` (portable) and `replay_many` (vectorised, same arithmetic),
  `bow_table` / `attach_bow` / `bow_at` / `check_bow` (shapes on beta), `build_pack` / `bake`, `ShotPacks` (disk
  cache, background grid, progress), `stop_background`.
- `px2_twin/api/server.py`: `GET /api/twin/toy_pack?build=&part=shot&bolt_gr=<100..600|dry>[&ea_kN=]` (202 while the
  build warms, 400 on a bad bolt, header `X-Toy-Shot-Cache: hit|baked`); the lifespan stops the grid with the server.
  The other parts of the endpoint are unchanged.
- `px2_twin/twin/test_toy_shot_pack.py` (7 tests, 8 cases). No sim, preset, pinned reference or frozen file changed.

## The pack (one bolt, one EA)
- `manifest`: build, build hash, bolt, mode, EA, sim versions, source and provenance, `accuracy_card` (BAL-03 is
  "lumped, upper estimate" with SHOT-FLEX's terms: limb modes -0.0017, distributed string -0.0085, axle friction
  -0.0177, hysteresis -0.0036, assumed unmodelled -0.045 of efficiency; instant release; past-brace poses),
  `not_modelled_after_end` (dry fire: the bow coming to rest, the string leaving the cams, parts hitting, anything
  breaking: no sim, TOY-DRYREST), `settle_note` (settle time step-dependent, not sharp), `seam` (BAL-03 -> ring-down
  run at BAL-03's end, measured by ringdown.py), `sampling` (rule, chosen k, trials), `replay_error` (measured,
  per column, with its bound and where), bake times, and `grid` (the background bake's progress for that build and EA:
  state, done / total, current bolt, elapsed, per-bolt bake times and sizes).
- `headline`: the sim's own ShotRow and ringdown's summary, copied.
- `events`: release, taut, every separation / re-contact (bracketed by the two records), exit (exact), nock at brace
  (exact, with every load), stop peaks per load (exact), BAL-03's end, the run's end with its stop reason.
- `series`: `t` (s, float64) and the columns of the timeline's shot sample: `s_mm`, `bolt_s_mm`, `beta_mm` (cubic
  Hermite on `v_nock_mps`, `v_bolt_mps`, `beta_dot_mps`), the speeds, `Tp_N`, `Ts_N`, cam / pin / clamp loads (x, y,
  magnitude), `delta_mm`, `bow_PE_J`, `E_residual_J` (linear), `contact` (step). Peaks as per-column knots
  `[t, value, 0]`.
- `bow`: `poses` (the sim's `Fields.tab` columns, each on its own uniform sub-axis of the sim's nodes) and `shapes`
  (limb centreline, tangent points, limb stress and strain on a uniform beta grid from brace; below brace the brace
  value, `held_below_beta: 0`, `bow_at(...)["past_brace_held"]` marks it), `check_vs_timeline`, `chosen`.

## Replay error (154 gr and dry fire at the build's EA 222.5 kN, measured at every 10 us record)
Simulated (shot_dynamics 1.4.0 + ringdown 1.1.0, p2_sized, dt 0.5 us). Bound = the acceptance tolerance.

| column | 154 gr measured | dry measured | bound (154 gr / dry) |
|---|---|---|---|
| s_mm (nock) | 0.00066 mm | 0.00026 mm | 0.01 mm |
| bolt_s_mm | 0.00005 mm | 0.00003 mm | 0.01 mm |
| beta_mm | 0.00013 mm | 0.00005 mm | 0.01 mm |
| v_nock_mps | 0.00999 m/s | 0.00984 m/s | 0.01 m/s |
| v_bolt_mps | 0.00951 m/s | 0 | 0.01 m/s |
| beta_dot_mps (derived) | 0.0098 m/s | 0.0034 m/s | 0.01 m/s |
| Tp_N | 0.620 N | 0.348 N | 0.652 / 1.248 N (0.1 % of peak) |
| Ts_N | 1.306 N | 0.934 N | 1.404 / 2.679 N |
| cam_N | 1.775 N | 1.269 N | 1.896 / 3.622 N |
| pin_N (axle) | 1.672 N | 1.098 N | 1.798 / 3.427 N |
| clamp_N | 1.402 N | 1.564 N | 1.543 / 2.933 N |
| cam x / y | 1.048 / 1.477 N | 1.185 / 0.559 N | 1.060 / 1.572; 2.023 / 3.004 N |
| pin x / y | 1.113 / 1.262 N | 1.174 / 0.751 N | 1.171 / 1.365; 2.241 / 2.593 N |
| clamp x / y | 1.217 / 0.847 N | 1.182 / 1.558 N | 1.289 / 0.847; 2.473 / 1.577 N |
| delta_mm (string stretch) | 0.0117 mm | 0.0060 mm | 0.0121 / 0.0074 mm |
| bow_PE_J | 0.0046 J | 0.0088 J | 0.0152 J (0.1 % of E_shot) |
| E_residual_J | 0.00005 J | 0.00003 J | 0.0152 J |
| contact | 0 | 0 | exact |
| every peak at its time | exact (knot) | exact | exact |

The errors sit just under the bounds by construction: the sample choice adds points until every record is inside.
That they are inside, at every record, is checked again in the test with the portable `replay` (every 3rd record)
and the vectorised one (every record).

Bow table against the timeline's shot samples (sim.timeline at 50 us and the ring-down's samples; 863 for 154 gr):
T-state is 0.1 % of the excursion, floors 0.02 mm / 0.02 deg; the table is chosen at half of it.

| quantity | 154 gr measured | bound |
|---|---|---|
| axle xy | 0.00034 mm | 0.201 mm |
| cam phi | 0.00075 deg | 0.102 deg |
| tip angle | 0.00031 deg | 0.02 deg |
| limb centreline | 0.0035 mm | 0.399 mm |
| primary tangent point | 0.0077 mm | 0.193 mm |
| secondary tangent point | 0.00005 mm | 0.214 mm |
| limb stress / strain | 0.0002 MPa / 5e-7 % | 0.207 MPa / 0.0006 % |
| u_primary / u_secondary | 4e-16 / 2e-6 | 0.001 / 0.00048 |

## Sizes and bake times
Measured on p2_sized at its EA 222.5 kN, the full grid (every 10 gr 100-600, 154 gr, dry fire: 53 settings) baked by
`ShotPacks.start_grid` in one thread of one process (`scratch/tsr/grid.py`), while three other agents shared the PC.

| | per bolt | grid (53) |
|---|---|---|
| bake time (sim + ring-down + sample choice + bow table) | 7.1-51.7 s (dry 3.8 s), mean 20.3 s (8.8 s for 154 gr; about 10 s on a quiet PC, slower ones coincide with load from other work) | 1 074 s (17.9 min) |
| of which shot sim / ring-down (154 gr) | 0.9-1.5 s / 4.1-6.3 s | |
| points stored (of the 10 us records) | 1 685-4 024 (bolts), 276 (dry) | |
| pack JSON | 1.32-1.72 MB (bolts), 0.30 MB (dry); mean 1.48 MB | 78.6 MB on disk |
| gzipped (what the endpoint sends) | 0.54 MB mean, 0.62 MB largest | 28.6 MB |
| of the 154 gr pack: series / bow table | 0.63 MB / 1.03 MB | |
| peak memory of the baking process | 309 MB (the whole warmed build included) | |
| another EA (300 kN, 154 gr, first bolt at that EA) | 11.3 s, its Fields built on the way | |

Every one of the 53 packs meets every replay bound (worst column 0.994-1.000 of its bound, by construction) and its
bow table is within 0.218-0.386 of T-state. Every bolt run settled by ringdown.py's rule (69-189 ms); the dry fire
ends at 6.67 ms, where the state leaves the ring-down's tables (beta below -6 mm), 0.16 ms after the brace crossing.

Planner's estimate: 1-2 s and about 30 kB per bolt, 5 minutes and 1.5 MB per build. Measured: the shot sim is 0.9-1.5
s as planned; the ring-down adds 4-6 s and is the size. The launch alone (release to BAL-03's end, about 8 ms) needs
361 of the 154 gr run's 3 658 points.

## Decisions
- **The full rate is the sim's 10 us record** (`record_every_us` default). Its step is 0.5 us; the peaks between
  records are stored as knots at their exact step time, so peaks are exact without a finer history.
- **The ring-down's history without running it twice.** `ringdown.ringdown` does not return its 10 us records. I
  run the function itself, unchanged, through a copy of its globals in which `simulate_losses` keeps the run it
  returns (`_ringdown_with_history`): thread-safe (no module is patched), the sim's own code, and the test checks its
  summary and samples equal the service's `ring_output`. Alternatives: change ringdown.py to return the history (a
  sim change, forbidden), or call `simulate_losses` a second time (twice the cost, and a second wiring to keep equal).
- **The shot call mirrors `rerun_shot`.** `rerun_shot` drops the ShotResult (the full history); `run_setting` makes the
  same `simulate` call and assembles the output dict the same way. The test checks row and timeline equal
  `rerun_shot`'s and the build run's own rows (154 gr, dry fire).
- **Sample choice by measurement**: every k-th record + forced records (ends, both sides of each contact change and
  of the seam, the ring-down's peaks, peaks that fall on a record) + refinement (in every interval where a dropped
  record misses a tolerance, its worst record is added). k from {5, 10, 20, 50}, the one giving the smallest series;
  k = 50 wins (154 gr: 4 777 / 3 947 / 3 666 / 3 658 points). The planner's "every 4th record" uniform rule only holds
  on the launch's positions; the speeds and loads during the ring-down set the count.
- **Loads linear, not Hermite.** Measured on 154 gr: a Hermite on a central-difference rate cut the points only from
  3 666 to 3 684 (k 20; no gain) and made the series 1.5x larger (the rate columns). v_nock alone needs 2 640 points
  (linear at 0.01 m/s); each load alone 970-1 880.
- **Stored precision**: each column rounded to a decimal step at most its tolerance / 20 (column `decimals`), t as
  float64. The rounding is inside the measured error. (The spec's "float32 where it keeps the error inside": every
  column but t is coarser than float32 and inside.)
- **beta's rate is derived** (`beta_dot_mps`: central difference of the 10 us beta records, per run segment): the sim
  does not record beta_dot. Labelled derived in its basis.
- **Bow table resolution by measurement**: per pose group, the coarsest stride of the sim's own table nodes (64 down
  to 1, brace kept a node) and the coarsest shape spacing (2 mm down to the family's own) whose error against every
  timeline sample of the run is at most half of T-state. u_primary needs the sim's full table on the 154 gr run
  (stride 1, 15 544 nodes): the string's direction turns fast near the end of the ring-down's swings; the other poses
  pass at stride 64. Past brace: poses follow the sim's extrapolation, shapes held at brace and marked.
- **limb_end_N not served per sample**: the ring-down's history does not record it and the timeline sample does not
  carry it; its peak is in the headline row.
- **One process, a thread**: the grid bakes in a daemon thread of the server (one at a time, a lock shared with
  request-time bakes), on the service's warmed family; it stops between bolts when the server's lifespan ends. A
  separate process would need its own 5-10 minute warm of the build. Peak memory of a baking process: 309 MB.
- **EA**: the grid is baked at the build's EA only. Another allowed EA (`ea_kN=`) bakes per bolt on request: the
  service builds that EA's Fields and ring Fields once (measured: the first 154 gr bake at 300 kN took 11.3 s, Fields included), then each bolt is a normal bake. No new family.
- **The bake waits for the build's warm** (202 while warming), like every twin endpoint.

## Not done / ideas
- The bow table does not depend on the bolt but is repeated in every pack (about 1 MB of the 1.6 MB): serving it
  once per build (`part=shot_bow`) would cut the grid by about two thirds. Not done: the acceptance asks the pack
  per bolt and the range and resolution are checked per run.
- The ring-down dominates the size: Play could load the launch first and the ring-down after.

## Merge-train recheck (12-16)
The merge train sent the branch back with `test_motion.py::test_swivel_rule_is_a_stated_display_rule`,
`test_view_mesh.py::test_fe_mesh_index_covers_every_target_and_files_match`,
`test_fe_cam.py::test_geometry_and_mirror_verified` and `test_fe_limb.py::test_fields_on_all_four_limbs` failing.
This branch changes only `toy_shot_pack.py`, its test, this handoff and the `part=shot` route plus a shutdown hook in
`server.py`. None of those touch the CAD meshes, the FE fields or the swivel rule. I merged this branch with main
(a2fb9dda) on a throwaway branch and ran the files: test_fe_cam passed 6/6, test_fe_limb 14/14 and test_view_mesh 4/4,
all with `-m "not slow"`, and the swivel test passed. In the same run, test_motion's
`test_default_answer_is_unchanged_without_smooth` hit an error in setup (the server warm-up timed out while the PC was at
88 % CPU). Run again alone, it passed, with 449 s of setup. The targeted list also passed on the merged tree:
4 + 8 + 11 + 15. The reported failures most likely come from the other branches in that merge (HW-LIST4, TWIN-MESH) or
from the merge machine's cache state, not from this branch. No code was changed.
