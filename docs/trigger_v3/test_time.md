# Latch test time after TRIG-01, and how it was brought back (TRIG-18, audit TRIG-01.1 N3)

2026-12-01, PC Winder (i7-8750H, 6 cores, 16 GB). Timings are wall-clock readings of this PC, taken with pytest's
`--durations`; they are not results of the twin. Every twin number quoted here is `simulated`.

## 1. Result

The contact searches of the pull statics were made cheaper. No lattice, step, tolerance, check or test was
changed, and every output of `latch_contact` on every shipped preset is identical to the last bit (section 4).

The four tests named in the audit, base tree (`d2976cb`, `origin/main` before TRIG-01) and this branch **run at
the same time**, one pytest process each, so that both see the same load (07:08:56 to 07:13:35; CPU load 41 % at
the start, 29 % at the end; five single-core Python processes of other lanes running throughout, section 2):

| test | audit night, base → TRIG-01, s | base `d2976cb`, s | this branch, s | **branch / base** | within 1.5 × base |
|---|---|---|---|---|---|
| `test_latch_geometry_frame_b_alignment_and_phase_continuity` | 89 → 292 | 88.8 | 118.5 | **1.34** | PASS |
| `test_latch_contact_baseline_vs_frozen` | 52 → 188 | 55.0 | 62.4 | **1.13** | PASS |
| `test_end_to_end_golden_presets` | 58 → 178 | 49.5 | 65.5 | **1.32** | PASS |
| `test_cycle_trajectory_continuity` | 30 → 88 | 25.4 | 28.7 | **1.13** | PASS |
| sum of the four | 229 → 746 | 218.8 | 275.0 | **1.26** | |

The base process finished 56 s before the other, so the last test of the branch ran with one process fewer.

The same four tests, three trees **one after the other** (base 06:49:41 to 06:52:35 (CPU load 6 % at its start); main 06:52:35 to 07:02:05 (CPU load 33 % at its start); branch 07:02:05 to 07:08:23 (CPU load 100 % at its start)). The load was not the same for the three: the
PC was nearly idle for the first and saturated by other lanes for the third, so the columns cannot be divided
across that boundary. Kept because it is the only run with main in it:

| test | base `d2976cb`, s | main `7fdbe3a`, s | this branch, s | main / base | branch / base (unequal load) | main / branch |
|---|---|---|---|---|---|---|
| `test_latch_geometry_frame_b_alignment_and_phase_continuity` | 74.5 | 187.7 | 141.2 | 2.52 | 1.90 | 1.33 |
| `test_latch_contact_baseline_vs_frozen` | 37.1 | 121.5 | 95.4 | 3.27 | 2.57 | 1.27 |
| `test_end_to_end_golden_presets` | 38.7 | 174.5 | 90.8 | 4.51 | 2.35 | 1.92 |
| `test_cycle_trajectory_continuity` | 20.1 | 81.3 | 38.8 | 4.04 | 1.93 | 2.09 |
| sum of the four | 170.4 | 565.0 | 366.2 | 3.32 | 2.15 | 1.54 |

Command, in a `git archive` tree of each commit:

    python -m pytest -q -p no:cacheprovider --durations=6 px2_twin/sims/latch_contact/test_sim.py::test_latch_geometry_frame_b_alignment_and_phase_continuity px2_twin/sims/latch_contact/test_sim.py::test_latch_contact_baseline_vs_frozen tests/test_golden.py::test_end_to_end_golden_presets tests/test_trajectory_continuity.py::test_cycle_trajectory_continuity

One run of `frozen_2026_11_29` (`latch_contact` with its half-step convergence run), main then this branch, back
to back at 06:38: 64.2 s → 27.1 s, of which the pull statics 50.3 s → 10.9 s.

Full suite, `python -m pytest -q -p no:cacheprovider --durations=25`:

| | tests | wall time | clock | load of this lane during the run |
|---|---|---|---|---|
| main `7fdbe3a` (after the merge of TRIG-01) | 219 passed, 0 failed | **38 min 38 s** | 06:05:00 → 06:43:38 | 2 to 4 other Python processes of this lane the whole time (reference dumps, profiles, the latching study) |
| this branch `a87b21e` | 229 passed, 0 failed | **18 min 25 s** | 07:14:06 → 07:32:31 | 2 to 6 other Python processes of this lane for the first 9 of the 18 min (the N1 command 07:14 to 07:19, the as-built identity runs 07:17 to 07:22), none after |

The two suite runs are the same PC and the same session, 31 min apart, each with runs of this lane beside it and
with other lanes' work on the PC, so their ratio (2.1) is an indication, not a like-for-like figure; the
side-by-side table above is. The branch has 10 more tests than main (`test_trig18.py`). The suite has
219 tests on main today, not the 60 of the audit night: other lanes merged since. `pyproject.toml` already passes
`-q`, so `-q` on the command line gives `-qq` and pytest prints no "passed in" line: the counts are the progress
dots (no F, no E in either run) and the wall times are clock readings before and after the command.

## 2. Start: the suite on main, and what else was running

Ten slowest on main (`7fdbe3a`), whole run 38 min 38 s:

| time | phase | test |
|---|---|---|
| 261.46s | call | `px2_twin/sims/latch_contact/test_sim.py::test_latch_geometry_frame_b_alignment_and_phase_continuity` |
| 248.57s | call | `px2_twin/sims/latch_contact/test_sim.py::test_latch_contact_baseline_vs_frozen` |
| 158.22s | call | `tests/test_golden.py::test_end_to_end_golden_presets` |
| 117.10s | call | `px2_twin/sims/latch_contact/test_twin_fixes.py::test_trigger_step_is_a_solver_parameter` |
| 114.58s | call | `tests/test_api.py::test_api_routes` |
| 106.29s | setup | `tests/test_cycle_contract.py::test_another_preset_builds_and_round_trips` |
| 96.46s | call | `px2_twin/sims/latch_contact/test_sim.py::test_latch_contact_cad_nut_z16_discrepancy` |
| 94.60s | setup | `tests/test_cycle_contract.py::test_phases_cover_the_cycle_in_order` |
| 94.60s | call | `px2_twin/sims/latch_contact/test_twin_fixes.py::test_convergence_check_runs_at_half_step` |
| 84.24s | call | `px2_twin/sims/latch_contact/test_trig01.py::test_more_friction_never_breaks_earlier` |

What else was running on the PC during that run: CPU load 79 % when it started (06:04). Eight lane loops and two
local twin servers (idle between sessions), and work of other lanes that this lane cannot see in detail. From this
lane: two reference dumps of the presets (06:08 to 06:33), profiling runs of one preset (06:10 to 06:20 and 06:30
to 06:36), the latching study on two processes (06:24 to 06:36), two more dumps (06:36 to 06:41). So this
figure is a loaded one, like the audit's 34 min.

During the four-test runs this lane ran nothing else. Other lanes did: at 07:08 five Python processes of other
lanes each held a full core (two other pytest runs, an auditor's tracking script, a `px2_twin.cli cycle` run, a
viewer test), which is why the sequential run of the branch at 07:02 (CPU 100 % at its start) cannot be compared
with the base tree's at 06:49 (6 %).

Ten slowest on this branch, whole run 18 min 25 s:

| time | phase | test |
|---|---|---|
| 108.31s | call | `px2_twin/sims/latch_contact/test_sim.py::test_latch_geometry_frame_b_alignment_and_phase_continuity` |
| 69.29s | call | `px2_twin/sims/latch_contact/test_sim.py::test_latch_contact_baseline_vs_frozen` |
| 57.26s | call | `px2_twin/sims/latch_contact/test_trig01.py::test_more_friction_never_breaks_earlier` |
| 53.25s | call | `px2_twin/sims/latch_contact/test_trig01.py::test_break_and_latch_are_step_independent[0.05]` |
| 52.27s | call | `px2_twin/sims/latch_contact/test_trig01.py::test_break_and_latch_are_step_independent[0.3]` |
| 49.04s | call | `tests/test_golden.py::test_end_to_end_golden_presets` |
| 47.33s | call | `px2_twin/sims/latch_contact/test_trig01.py::test_break_is_independent_of_the_hold_lattice[0.3]` |
| 46.65s | call | `px2_twin/sims/latch_contact/test_trig01.py::test_break_is_independent_of_the_hold_lattice[0.15]` |
| 35.57s | call | `tests/test_golden.py::test_finer_steps_and_string_continuity` |
| 35.46s | setup | `tests/test_cycle_contract.py::test_phases_cover_the_cycle_in_order` |

The same tests in both suite runs (the 14 slowest of main; different load, see above):

| test | main, s | branch, s | ratio |
|---|---|---|---|
| `test_latch_geometry_frame_b_alignment_and_phase_continuity` | 261.5 | 108.3 | 0.41 |
| `test_latch_contact_baseline_vs_frozen` | 248.6 | 69.3 | 0.28 |
| `test_end_to_end_golden_presets` | 158.2 | 49.0 | 0.31 |
| `test_trigger_step_is_a_solver_parameter` | 117.1 | 25.8 | 0.22 |
| `test_api_routes` | 114.6 | 28.1 | 0.25 |
| `test_latch_contact_cad_nut_z16_discrepancy` | 96.5 | 28.0 | 0.29 |
| `test_convergence_check_runs_at_half_step` | 94.6 | 28.3 | 0.30 |
| `test_more_friction_never_breaks_earlier` | 84.2 | 57.3 | 0.68 |
| `test_finer_steps_and_string_continuity` | 78.9 | 35.6 | 0.45 |
| `test_cycle_trajectory_continuity` | 75.2 | 28.5 | 0.38 |
| `test_break_is_independent_of_the_hold_lattice[0.3]` | 72.0 | 47.3 | 0.66 |
| `test_break_and_latch_are_step_independent[0.05]` | 70.5 | 53.2 | 0.76 |
| `test_break_and_latch_are_step_independent[0.3]` | 70.0 | 52.3 | 0.75 |
| `test_dag_cache_hits_and_mu_sensitivity` | 66.9 | 34.4 | 0.51 |

## 3. Where the time went, and what was changed

Profile of one run of `frozen_2026_11_29` on main (`cProfile`, loaded PC, 143 s under the profiler): 116 s in the
pull statics, of which 98 s in 91 737 overlap tests made by the two contact searches of each pose
(`_first_contact`: sear on trigger, nut on sear; 22 tests per search, 2 084 poses for the run and its half-step
convergence run), and about 11 s in 87 528 point-to-outline distances of the string bisection (42 per pose).

Each overlap test called `_deepest`, which transforms every sample point of both bodies (204 to 735 points) with
about 190 small array operations, to return a depth of which the search only reads the sign. On this PC the cost
is the number of array calls, not the arithmetic.

Two changes, in `px2_twin/sims/latch_contact/sim.py`:

1. **`_overlap(A, B)`: the sign of the depth, from a few points.** A set of candidate points is kept per pair of
   bodies: the sample points within one cell (0.25 mm) of a `near` cell of the other body at a reference pose,
   typically 10 to 40 points instead of several hundred. It is reused while the two bodies have turned so little that no
   point can have moved 0.2 mm (the sum of the two rotations times the largest lever), so no other point can have
   reached a `near` cell; then it is rebuilt. For each candidate the same expressions as in `_deepest` are
   evaluated in the same order on the same floats (coordinates in the other body's axes, box test, cell index,
   `near` flag, crossing count), so each decision is the same decision. The crossing count runs over the edges
   whose y range can contain the point (an edge outside it contributes nothing to the count in `_deepest`
   either). Two guards return the answer of `_deepest` itself: a point outside the y band its edges were chosen
   for, and a point that is inside and within 1e-10 mm of an edge (where `_deepest` gives a zero, not negative,
   distance). `_first_contact` is otherwise unchanged: same back-off, same scan, same bisection, same end angle.
2. **`edges_within` for the string bisection.** The 42 queries of one pose are all within 0.5 mm of one point.
   The edges that can be the nearest for any of them (closer than the nearest distance at that point plus 1 mm)
   and the edges a horizontal ray can cross (y range within 0.5 mm) are picked once, 9 to 30 of the 85 to 215
   edges of the nut, and `sd_single` runs its unchanged loop over them in the original order.

`_deepest` itself, `relax()`, the hold lattice (2^-6 deg), the break lattice (2^-12 deg), every step and every
tolerance are untouched. The two rejection tests at the top of `_deepest` were moved into a helper (`_apart`)
that both functions call: same lines, same arithmetic.

Profile of the same run on this branch (`cProfile`, 29 s under the profiler): pull statics 11.7 s (`_overlap`
5.6 s, the string distances about 2 s, the eight `_deepest` probes per pose that read contact points and normals
about 3 s); the latching and firing phases through `relax()` 16 s, the same code and cost as before TRIG-01.

## 4. Same results, to the last bit

**Whole runs.** `docs/trigger_v3/preset_results.py dump` runs `latch_contact` of a preset with the code of a given
tree and writes the whole output model, every check and a full-precision trace of the solver (`float.hex`): the
pose (nut, sear, trigger angles, string position, travel) at every frame, every hold test of the pull statics
with its angle, its result and the pose it left, and every evaluation of the trigger forces. `compare` walks the
two files leaf by leaf with exact equality.

    git archive 7fdbe3a | tar -x -C <base>                      (main after the merge of TRIG-01)
    python docs/trigger_v3/preset_results.py dump <base> <ref>
    python docs/trigger_v3/preset_results.py dump <base> <ref> frozen_2026_11_29@0.05,frozen_2026_11_29@0.30,trigger_v3_candidate@0.05,trigger_v3_candidate@0.30,cad_baseline@0.30,frozen_cad_nut_z16@0.05
    python docs/trigger_v3/preset_results.py dump . <new>       (same two lists)
    python docs/trigger_v3/preset_results.py compare <ref> <new>

| run | output leaves | check leaves | trace leaves | differences |
|---|---|---|---|---|
| `asbuilt_2026_11_30` | 89 372 | 132 | 22 184 | 0 |
| `cad_baseline` | 89 036 | 132 | 21 488 | 0 |
| `frozen_2026_11_29` | 89 372 | 132 | 22 184 | 0 |
| `frozen_cad_nut_z16` | 89 588 | 132 | 22 514 | 0 |
| `trigger_v3_candidate` | 90 221 | 132 | 14 078 | 0 |
| `frozen_2026_11_29`, mu 0.05 | 82 300 | 132 | 8 960 | 0 |
| `frozen_2026_11_29`, mu 0.30 | 92 100 | 132 | 27 242 | 0 |
| `frozen_cad_nut_z16`, mu 0.05 | 82 508 | 132 | 9 168 | 0 |
| `cad_baseline`, mu 0.30 | 92 036 | 132 | 27 050 | 0 |
| `trigger_v3_candidate`, mu 0.05 | 89 405 | 132 | 13 286 | 0 |
| `trigger_v3_candidate`, mu 0.30 | 91 573 | 132 | 15 252 | 0 |

The first five are the shipped presets as shipped. The six others (friction overridden) are there because they
take the pull through other parts of the outlines: breaks from 1.43 to 10.50 deg. Each run includes its
half-step convergence run, so 22 solver runs in all. The preset files themselves are untouched
(`git diff 7fdbe3a -- data` is empty).

Checked again on the committed code (`a87b21e`, the commit the full suite ran on): the five shipped presets as
dumped by the `n1` command (`audit_out/trig18/n1/after`) against the same reference of main, 0 differences in each
(`... compare <ref> audit_out/trig18/n1/after`; the six friction variants are not in that folder and are listed
as missing).

**As-built instances.** Two instances of the reviewer's set whose trigger body is milled oversize (mc777_55,
mc777_95), at mu 0.05, 0.15, 0.30 and at step, 1/2, 1/4 (18 runs through `gate3_tolerance.run_case`), on main
and on this branch: all 38 result leaves of each run equal (684 leaves, 0 differences; break, R1, R3, R4, hold
angle, pull, forces, push angle, the status and value of every check, the contact-model counters).

    python docs/trigger_v3/convergence_study.py <out.json> 2 step mc777_55,mc777_95        (in each tree)

**The pieces, in the test suite** (`px2_twin/sims/latch_contact/test_trig18.py`, 10 tests, on the frozen preset
and on the candidate):

- `_overlap` equals the sign of the depth of `_deepest` on 3 000 poses per preset: random walks around the
  touching pose with steps of the size of a scan step and of the last bisection steps, far jumps, five pairs of
  bodies in both orders; between 20 and 80 % of the poses overlap.
- With the reuse limit removed, the same comparison goes wrong (more than 100 of 400 poses): the test can fail.
- `_first_contact` stops at the same angle (`float.hex`) as the same search written with `_deepest`, for the sear
  on the trigger and the nut on the sear, along a pull.
- `sd_single` over `edges_within` returns the same three floats as over all edges on 1 440 points per outline,
  four outlines per preset.
- The string position of a pull pose equals the 40-step bisection made with all edges.

**Why it holds.** Python floats and NumPy float64 element operations are the same IEEE operations; the candidate
points and the edge tuples are the array elements themselves; each expression is written with the same grouping
as in `_deepest` and `inside_batch`. What is skipped is only what cannot change the answer: points that cannot be
in a `near` cell (a bound on rigid motion with a 0.05 mm margin on a 0.25 mm cell), edges that a ray at the
point's height cannot cross, and edges farther than the nearest by at least 0.001 mm.


## 5. Changes not made, and what they would have saved

Each of these would change a float somewhere, so none was made:

| change | why it is not bit-identical | estimated saving per run of a frozen preset (27 s) |
|---|---|---|
| start each contact search from the previous pose's slope (bracket of 0.002 deg instead of a 0.1 deg back-off and a 0.02 deg scan) | the bisection would end on a different pair of angles within its 1e-6 deg tolerance | about 3 s (14 of the 22 overlap tests per search) |
| reuse the poses of the step run in the half-step convergence run | the two runs start their pull from two different latched poses (their `relax()` paths differ), so their polygon poses differ at the 1e-6 deg level | about 5 s (half of the pull) |
| read contact point and normal for the hold test and for the force evaluation from one probe instead of two (0.01 and 0.05 deg) | different probe overlap, different vertex in some poses | about 1.5 s |
| vectorised point-to-outline distance (`sd_single` with arrays) for `relax()` | tried, bit-identical on 50 000 points, but only 1.3 × faster on this PC and it touches the latching phase, outside "the polygon contact path": dropped | about 2 s |

The first three belong with TRIG-11 (exact nut-sear contact), where the polygon searches go away.

If the suite is still too slow for the other lanes: nothing is marked or skipped here. The remaining cost of the
four tests is the `relax()` phases, which predate TRIG-01. Marking tests is CORE's decision (owner of `tests/`).

## 6. Not checked

- The MSI: not timed there.
- Bit-identity was checked on the runs listed in section 4, not on the 900 tolerance instances.
- Timings on an idle PC: Winder was never idle tonight; the like-for-like table is three runs in a row with
  nothing else from this lane.
