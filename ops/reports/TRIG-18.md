# TRIG-18 Latch test time back down without touching a test, and the report follow-ups of audit TRIG-01.1 (N1, N2, N3, O4)

Branch `task/TRIG-18`, 6 commits on top of `7fdbe3a` (`origin/main` when the session started), 2026-12-01, PC Winder.
Every number of the twin below is `simulated` (2D latch twin, rigid parts, Coulomb friction, quasi-static).
Run times are wall-clock readings of this PC (pytest `--durations`), not twin results. Nothing here comes from a
physical test. Frame B, mm, N, deg.

## Result

The contact searches of the pull statics are cheaper and return the same floats. One run of `frozen_2026_11_29`
goes 64.2 s → 27.1 s back to back (pull statics 50.3 → 10.9 s). The four tests the audit named are back to
1.13 to 1.34 × their time before TRIG-01, timed side by side under the same load. No lattice, step, tolerance,
check or test was touched; 11 full runs and 18 as-built runs are identical leaf by leaf.

| | before | after |
|---|---|---|
| four named tests, base `d2976cb` and branch run at the same time, sum | 218.8 s (base) | 275.0 s (branch), ratio 1.26; per test 1.34 / 1.13 / 1.32 / 1.13 |
| same four on main, run alone (sequential, load not equal) | 565.0 s (main), 3.32 × base | 366.2 s (branch, PC saturated by other lanes at that moment) |
| full suite, `python -m pytest -q --durations=25` | **38 min 38 s**, 219 passed (main, 06:05) | **18 min 25 s**, 229 passed, 0 failed (branch `a87b21e`, 07:14) |
| outputs of `latch_contact`, 5 shipped presets + 6 friction variants | reference of main | 0 differences in 1 182 369 leaves (output, checks, full-precision solver trace) |
| as-built instances mc777_55, mc777_95 × 3 mu × 3 step levels | reference of main | 0 differences in 684 leaves |

What exists now:

- `px2_twin/sims/latch_contact/sim.py`: `_overlap` (sign of the overlap from a few tens of candidate points, same
  arithmetic as `_deepest`, two guards that fall back to `_deepest`), `_PolyPrep.edges_within` (nearby edges for
  the string bisection), `_apart` (the two rejection tests of `_deepest`, moved, same lines).
  `test_trig18.py`: 10 tests that compare each piece with the code it replaces, one of them a mutation.
- `docs/trigger_v3/test_time.md`: timings, load, profiles before and after, the method, the identity runs, and
  three changes that were not made because they move a float, with their estimated saving.
- `docs/trigger_v3/presets_before_after.md` (N1), written by one command.
- `docs/trigger_v3/latching_step.md` (O4) and its driver `latching_step_study.py`.
- `ops/reports/TRIG-01.md` line 94 corrected (N2).

Noticed while doing it (reported, small or not mine):

- **O4 is worse than the audit saw.** The minimum push angle has not settled at 1/8 step and is not monotone
  (nominal 26.153 / 26.146 / 25.979 / 25.896 at step to 1/8, then 25.937 / 25.896 / 25.885 at 1/16 to 1/64), and
  in mc777_95 one sample at 1/8 step reads 22.36 deg between neighbours at 26.00 and 29.39. The number carries
  about ±1.7 deg from the faceted nut outline alone. It stays 10 deg above R12's limit. Request SUP-1796104343.
- The solver counts a push-angle sample only if the nut turned more than 0.02 deg during that travel step: a
  threshold per step. It starts dropping samples at 1/16 step (894 of about 1790). In the request above.
- `asbuilt_2026_11_30` is a fifth shipped preset since the audit; it is in the identity runs and in the N1 table
  (no 'before': it did not exist on the base).
- `pyproject.toml` has `addopts = "-q"`, so `python -m pytest -q` runs at `-qq` and prints no "N passed in T"
  line: the suite wall time has to be taken from the clock. CORE owns the file; not changed (request CORE-1796106830). Counted here from the
  progress dots.
- The suite on main is 219 tests today, not the 60 of the audit night.

## Acceptance

| line | result | number | command |
|---|---|---|---|
| start: suite on main once, wall time, ten slowest, what else was running | PASS | 38 min 38 s (06:05:00 to 06:43:38), 219 passed; slowest 261 / 249 / 158 / 117 / 115 / 106 / 96 / 95 / 95 / 84 s; CPU 79 % at the start, 2 to 4 processes of this lane throughout | `python -m pytest -q -p no:cacheprovider --durations=25` in a `git archive 7fdbe3a` tree; `docs/trigger_v3/test_time.md` section 2 |
| polygon contact path cheaper, lattice / steps / tolerances untouched, every output bit-identical, frozen presets untouched | PASS | 11 runs: 0 differences in 977 511 output + 1 452 check + 203 406 trace leaves; again on `a87b21e` for the 5 shipped presets: 0; `git diff origin/main -- data` empty | `python docs/trigger_v3/preset_results.py dump <tree> <dir>` on both trees, then `... compare <ref> <new>`; `test_time.md` section 4 |
| a change that cannot stay bit-identical is not made; what it would have saved | PASS | three not made: about 3 s, 5 s and 1.5 s of a 27 s run (estimates from the profile, not timed) | `test_time.md` section 5 |
| no test removed, skipped, marked, loosened; none of TRIG-01's 14 weakened | PASS | `git diff origin/main --stat -- tests px2_twin/sims/latch_contact/test_sim.py px2_twin/sims/latch_contact/test_trig01.py px2_twin/sims/latch_contact/test_twin_fixes.py` is empty; one test file added | that command |
| the four named tests each within 1.5 × their base time, same PC, stated load | PASS | 88.8 → 118.5 s (1.34), 55.0 → 62.4 (1.13), 49.5 → 65.5 (1.32), 25.4 → 28.7 (1.13); base and branch at the same time, CPU 41 % → 29 %, five single-core processes of other lanes running | `bash time_par.sh pre new` = the pytest command of `test_time.md` section 1 in two trees at once |
| or a profile that shows where the rest goes | given as well | branch, one frozen run under `cProfile`, 29 s: `relax()` phases 16 s (as before TRIG-01), pull 11.7 s (`_overlap` 5.6, probes 3, string 2) | `test_time.md` section 3 |
| suite wall time before and after, same PC, back to back | PASS with a caveat | 38 min 38 s → 18 min 25 s. Same session, 31 min apart, both with processes of this lane beside them (before: 2 to 4 the whole time; after: 2 to 6 for the first 9 min, the N1 command and the as-built identity runs), plus other lanes | `test_time.md` section 1 |
| N1: table reproduced with one command, written into `docs/trigger_v3/`, candidate's 'before' is `origin/main` | PASS | break 7.75 → 7.9976, 7.75 → 8.2520, 7.75 → 7.7441, 3.375 → 3.7571; R4 0.409 → 0.320; every other column of the audit's table equal to the last printed digit | `python docs/trigger_v3/preset_results.py n1` (about 5 min) → `docs/trigger_v3/presets_before_after.md` |
| N2: line 94 says "simulated earlier", dated note; no other use in `docs/trigger_v3/` | PASS | 0 matches | `git grep -n -i "measured\|validated" -- docs/trigger_v3/ ops/reports/TRIG-01.md` (exit 1, no line) |
| O4: min push at step, 1/2, 1/4, 1/8 on the ten geometries, cause, numbered proposal; check not edited; `frozen_cad_nut_z16` keeps its FAIL | PASS (report only) | moves 0.16 to 0.50 deg step to 1/4 in ten of ten; mc777_131 26.511 / 26.180 / 26.013 / 25.930; four causes with numbers; six-point proposal; `latch_convergence` FAIL on `frozen_cad_nut_z16` in the N1 table, before and after | `docs/trigger_v3/latching_step.md`; `python docs/trigger_v3/latching_step_study.py <out.json> 2` |
| provenance on every number; pytest green, full suite once | PASS | 229 passed, 0 failed, on `a87b21e`; the commits after it add documents, one sentence of the text template in `docs/trigger_v3/preset_results.py`, and this report | `python -m pytest -q -p no:cacheprovider --durations=25` |

## Assumptions

| input | value | label |
|---|---|---|
| Python float and NumPy float64 element operations give the same IEEE results on the same operands | holds on this PC (Python 3.13.14, NumPy 2.5.5); the identity runs are the evidence | assumed for other PCs (not run on the MSI) |
| No point of a body moves more than (sum of the two rotations) × (pivot distance + both radii) | rigid rotation about fixed pivots; margin 0.05 mm on a 0.25 mm cell | derived |
| Savings of the three changes not made | 3 s, 5 s, 1.5 s per 27 s run | assumed (read from the profile's call counts) |
| ±1.7 deg on the minimum push angle from faceting | half the 3.3 deg tooth of the sampled curve | simulated tooth, assumed centring |
| Base of the audit | `d2976cb52ef7`, as named in `ops/audits/TRIG-01.1.md` | from the audit |

## Alternatives considered

For the overlap test, three versions were built and timed on one frozen run (pull statics, same PC, loaded):

| version | pull statics | kept |
|---|---|---|
| main: `_deepest` per test (about 190 array calls) | 50 to 67 s | |
| arrays on a candidate subset (about 95 array calls) | 54 s | no: the cost is the number of array calls |
| scalar loop, candidates within 2 cells, one shared edge list | 40 s | no |
| scalar loop, candidates within 2 cells, edges per point, crossing count before distances | 15.5 s | no |
| same, candidates within 1 cell (rebuilt more often) | **10.9 s** | yes |

Each new version was compared with `_deepest` on 3 000 to 12 000 poses per preset: no disagreement. A vectorised `sd_single` was also
built (bit-identical on 50 000 points, 1.3 × faster) and dropped: it touches `relax()`, outside the task's scope.

## What I did not do or check

- No 1.5 × figure on an idle PC: Winder was never idle. The side-by-side run gives 1.13 to 1.34; the heaviest
  test has the least margin.
- The three-tree sequential run mixes loads (6 %, 33 %, 100 % CPU at the three starts). Its branch column is not
  comparable with its base column; said in the document, kept because it is the only run with main in it.
- The two suite runs were not under equal load either. I did not rerun main's suite a second time (38 min).
- Bit-identity on 11 preset runs and 18 as-built runs, not on the 900-run tolerance set, and not at 600 N.
- Not run on the MSI.
- `_deepest` and `relax()` are not faster: the latching and firing phases cost what they cost before TRIG-01
  (about 16 of the 27 s of a frozen run).
- No request to CORE to mark the slow preset tests: the four tests are inside the 1.5 × the task asks for. If
  the suite is still judged too slow, the numbers for that request are in `test_time.md` sections 1 and 2.
- O4: report only. Old presets not run at four step levels; the ±1.7 deg is not a comparison with a true-arc
  solve.
- The self-audit section E (part sanity) has no part to look at: no geometry changed (`data/` untouched).

## For the next lane

- TRIG-11: `_overlap` and `edges_within` only serve the polygon searches (`_first_contact`, the string bisection
  of `_pull_pose`). When the nut-sear contact becomes exact they are no longer on the path of the candidate and
  stay for the presets without generator features. The three faster changes of `test_time.md` section 5 can be
  made there, since TRIG-11 changes results anyway.
- Anyone comparing two versions of the solver: `python docs/trigger_v3/preset_results.py dump <tree> <dir>` then
  `compare`. The trace holds the pose at every frame and every hold test in `float.hex`.
- Latching-side convergence (O4): `docs/trigger_v3/latching_step.md` section 3 is the proposal; request
  SUP-1796104343 asks for the task and the two decisions it needs.
- CAD-05 / TRIG-10: nothing geometric changed.
- Winder: five single-core processes of other lanes ran during the timings (two other pytest runs among them).
  No tool failure. One note for whoever times things here: a run alone at 06:50 and the same run at 07:02
  differed by a factor of about 2 from load alone.
