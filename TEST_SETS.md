# Test sets (markers), why each test is where it is

Written 2026-12-21 (Run 3 audit, package P-E). The lists sit beside `tests/slow_tests.txt` and the root `conftest.py`
reads them. Moving a test back is a one-line edit of its list; no test was deleted and no threshold, wait budget or
pinned number changed. Seconds are serial, from `run2_state/test_durations.json` (12-21).

| Marker | List | What it does |
|---|---|---|
| `nightly` | `tests/nightly_tests.txt` | Skipped unless `PX2_RUN_NIGHTLY=1`, `-m` names nightly, or the test is named on the command line (`file::test`). The nightly full run sets `PX2_RUN_NIGHTLY=1`. |
| `smoke_browser` | `tests/smoke_browser_tests.txt` | The browser smoke set the merge runs for branches touching the twin UI, the toy or browser paths: affected ones in list order, up to about 600 s. |
| `load_sensitive` | `tests/load_sensitive_tests.txt` | Timing tests that fail more often on a busy PC: a failure is rerun once alone before it counts. |
| `slow` | `tests/slow_tests.txt` | Unchanged: dropped by the merge's quick runs. |
| `cad_pin` | none: read from the test's own text (`derived.json`, `load_manifest(`) or its marker | Never marked slow (12-30): a test that ties a part to the CAD by hash runs in every merge that takes its file, and a CAD resync always does (`tests/test_slow_list.py`). |

## `nightly` (7,991 s of the 21,419 s suite)

- `test_perf` harness and `test_toy_perf::test_play_frame_counters`: Gabriel 2026-12-21, answer 8, "idle PC or
  nightly only". The 1.15 limit and every other limit in `docs/handoffs/perf_baseline.json` are unchanged. Since 2026-12-25 (Gabriel, "Okay"), on a
  graphics card the stress colours' cost is judged as 6 ms per frame (`fe_extra_ms_on_gpu_max`), not 1.15x. Their
  fast static tests stay in every run.
- Phone-size duplicates of desktop self-tests (audit a02 F6): `test_twin11` viewer, shot and effort `_at_390`, and
  `test_toy_polish::test_play_selftest[390x844]`. `test_twin11::test_polish_selftest[390x844]` stays in every run:
  it checks the small-screen layout, which no desktop test covers.
- Heavy tests that never turned main red in Run 3 (a02 F6): `test_va_edge` (the outline look guard, still run every
  night), the six slow `test_trig01` convergence tests (their sub-10 s tests stay), `test_toy_trigger::test_play_trigger`,
  the three `web/3d/test_effort` tests, `test_string_wrap_browser`.
- To undo one: delete its line. To run them now on an idle PC: `PX2_RUN_NIGHTLY=1 python -m pytest <files>`.

## `smoke_browser` (1,773 s in all; a merge takes the affected ones in this order up to about 600 s)

Ranked by how often the file turned main red in Run 3 (a02 F3, `main_red.py`), then by seconds:
`test_toy_lever::test_play_lever` (500 s, 4 reds), `test_toy_shell` first use from an empty toy cache (217 s) and
default-unchanged-and-Play (164 s) (3 reds), `test_fe_tex_browser_selftest` (648 s, 3 reds),
`test_twin11::test_polish_selftest[desktop]` (about 75 s), `test_viewer3d` self-test (36 s). These files hold 11 of
the 20 browser red intervals of the run outside `test_perf`, which is left out on purpose (its reds were mostly load).
The other nine were one each in nine files; add a file here when it turns main red twice.

## `load_sensitive`

From `run2_state/load_sensitive.jsonl` and a02 F7: `test_perf` harness (14 retry records), `test_toy_trigger` (6),
`test_fe_tex` browser self-test (3), `test_toy_lever::test_play_lever` (3), `test_twin11`. One noise-level change
came with it: `test_toy_lever` and `test_toy_latch` wait up to 600 s (was 300 s) for the page to boot into Play,
as `test_toy_trigger`, `test_toy_loads` and `test_toy_shot` already did for the same page (12-17: 300 s was too
short at 97 % CPU). A boot wait is harness time, not a gate; no assertion moved.

## FE and perf data checks without a browser

`test_fe_tex.py` gained Python tests of the FE display files (lite prefix at most 0.30 of the full bytes, the
moving-load files' sizes and lite prefixes), over every field in `data/fe_fields`, so a data change is caught at
every merge; the browser self-test keeps its own checks (it also tests the Range requests). `test_perf.py` gained a
Python check that the baseline holds every limit the harness reads.

## WebGL backend (`px2_twin/web/3d/checks/browser_flags.py`)

`PX2_WEBGL=auto|d3d11|swiftshader` (default auto: d3d11 on the GPU when Windows lists one, else SwiftShader).
Used by `test_viewer3d`, `test_perf`, `test_toy_perf` and the files in the table below; every other browser test
keeps SwiftShader. The pages pick lite detail and no shadows on a software renderer (`polish.js isSoftwareRenderer`),
so the backend can change what a test exercises, and the twin's look is locked: a file moves to the helper only after
the comparison below. The graphics card is found through DXGI, which also works for programs started over SSH.

Moved 2026-12-22, after a pass on d3d11 on Winder (over SSH). Seconds the browser lock was held, both PCs busy:

| Test | SwiftShader, the suite's own runs 12-22 (median) | d3d11 | Report values, SwiftShader against d3d11 |
|---|---|---|---|
| `test_toy_lever::test_play_lever` | 336 (290-431) | 30, 31, 41 | equal but timings |
| `test_toy_latch::test_play_latch` | 114 (79-146) | 58, 60, 66 | all 582 equal |
| `test_toy_2d::test_toy_2d` | 163 (118-252) | 14 | equal but one time-driven frame count (206, 204) |
| `test_toy_polish::test_play_selftest[desktop]` | 490 (383-534) | 20 | writes no report: same assertions pass |
| `test_toy_accuracy::test_play_accuracy` | 392 (239-813) | 135 | writes no report: same assertions pass |
| `test_toy_shot::test_play_shot` | 168 (80-472) | 115 | all equal but download times |
| `test_toy_shell` default page and Play | 117 (90-135) | 12 | writes no report: same assertions pass |
| `test_toy_shell` first use, empty cache | 100 (85-214) | 74 | writes no report: same assertions pass |
| `test_view_mesh::test_view_mesh_browser` | 150 (135-190) | 16 | equal but timings |
| `test_limb_root_twin::test_limb_root_twin_browser` | 255 (222-307) | 15 | equal but timings |
| `test_toy_loads::test_toy_loads` | 173 (75-276) | 57 | all 634 equal |
| `test_shot::test_shot_selftest_in_headless_browser` | 181 | 75 | all 124 equal |
| `test_ws2d::test_ws2d_browser_selftest` | 83 | 32 | equal but timings (hook time cut 65 % on both, limit 40 %) |
| `test_motion` workstation, smooth | 44, 21 | 19, 8 | all 108 equal |
| `test_va_look::test_dark_cue_materials_and_remembered`, two browsers | 24 each | 9, 6 | all 38 equal |
| `test_ws_v_a` desktop, phone | 29, 15 | 6, 6 | equal but three inked-pixel counts by 1 of 3,500-7,000 (asserted: above 0) |
| `test_animate`, the one browser of the file | 28 | 15 | all 5,512 equal |
| `test_twin11::test_polish_selftest` desktop, phone | 22, 12 | 8, 8 | all 194 equal but rounding (1e-11) |
| `test_twin11` shot, effort, viewer at 390 (nightly) | 82, -, - * | 78, 10, 17 | shot: all 124 equal; the other two were run on the card only |
| `test_string_wrap` (nightly) | 103 * | 20 | equal but timings |
| `test_toy_trigger` (nightly) | 437 * | 77 | equal but the hand-timed drag (touch 1.97, 2.19 deg: the last move waits for a slow frame) and a step count |
| `test_effort` strbal, p2_pick (nightly) | 36, - * | 87, 55 | strbal: all 122 equal; p2_pick was run on the card only |

\* Nightly tests: no suite runs on Winder, so one run of 12-22 there. `test_effort`'s seconds are mostly the server's
first solve, done before the 36 s run; its browser used 21 s of processor time on the card, 208 s on SwiftShader.
`test_effort_selftest_p2_pick_strbal` fails with both on the figure 0.75: the page shows 0.82, which
`test_as_size_post_root_at_the_154_gr_stop_peak` in the same file expects since the 7075 yield became 460 MPa.

`test_view_mesh` and `test_limb_root_twin` open their page with `&fedetail=lite`, the page's own switch
(`fe_stress.js detailLevel`): the light stress detail SwiftShader picks by itself stays what they test on a graphics
card. `test_toy_loads` shows no stress colours. That the page picks light detail by itself on a software renderer is
checked by `test_va_black::test_accuracy_tag`, without the switch: that file stays on SwiftShader.
`test_shot`, `test_animate`, `test_effort` and `test_twin11` open theirs with `&shadows=0`, the page's own switch: SwiftShader draws none by itself.

Compared, not moved: `test_toy_fe` (39 s on the card, 237 s on SwiftShader). It is red on main with both, and the card
only changes which assertion is reached first: the model-against-model part, the live peaks and the counters are equal;
in Play the parts' second files land later on SwiftShader. Move it, with `&fedetail=lite`, once it is green.

Compared, stay on SwiftShader (the card, Winder 12-22):
- `test_fe_tex` (63-70 s, SwiftShader 516 s): on the card one of two runs broke `dmesh.sample_step_ratio <= 1.15`
  (1.031, then 1.304). A step takes 30 ms there instead of 650 ms, so the ratio follows the PC's load, not the shader.
- `test_va_boot`: the dark background's middle pixel is `#1e2228` on the card, the test's reference is `#1e2227`.
- `test_va_theme`: passes (8 s, SwiftShader 34 s), but the plots' measured paper colours and shares differ.
- `test_outline_merge`: passes (25 s, SwiftShader 91 s), but the pixel counts of the two outline paths differ a little
  (289 against 292 pixels of 1.4 million): rule 4 below asks for identical numbers.
- `test_va_edge`: a pixel test, not run on the card. `test_va_black`: see above.

`test_perf` and `test_toy_perf` pass on the card on Winder (114 s, and 25 + 8 s). Their counters (uploads, compiles,
page changes, draw calls) mean the same there. The millisecond limits: the paired cuts (94 % and 87 %, limits 60 % and
70 %) and the overlay stage against the PERF-0 medians (0.2 ms, limit about 1.2 ms) time the page's own script and
keep their meaning. The two step ratios (0.92, limit 1.15; 1.12, limit 1.30) do not say what a shader costs there:
a step is 36-40 ms, 26-34 ms of it script, and single steps spread from 23 to 58 ms, so they can fail by load alone.

Browsers at once: one, machine-wide (`browser_lock.py`), unless run2 sets `PX2_BROWSER_SLOTS` on a larger PC
(`run2/machine.py`, 12-30). `test_perf` and `test_toy_perf` take every slot, so they still run without another browser.

Stage-2 comparison (idle PC, one pytest at a time, warm build cache, same commit):
1. For each pilot test, run it twice per backend, alternating: `PX2_WEBGL=swiftshader`, `d3d11`, `swiftshader`, `d3d11`,
   with `PX2_RUN_NIGHTLY=1` and `--durations=0`; record wall seconds and pass/fail. Pilot tests:
   `test_viewer3d.py::test_viewer_selftest_in_headless_browser`, `test_perf.py::test_perf_harness_desktop_and_phone`,
   `test_toy_perf.py::test_play_frame_counters`.
2. Compare the printed result JSON (`va-perf-check`, `scratch/test_toy_perf_report.json`, the self-test block):
   every asserted counter equal, every pass flag equal; timing ratios inside the unchanged limits on both.
3. Keep d3d11 for a file only if it passes the same on both and is faster. Otherwise set the pilot back to
   `PX2_WEBGL=swiftshader` for that file (one line) and record why here.
4. Pixel-level look guards (`test_va_edge`, `test_outline_merge`, `test_fe_tex` pixel and histogram probes) stay on
   SwiftShader until the same comparison shows their pixel numbers identical on d3d11.

## Short test output for agents (`tools/pytest_terse.py`)

`PX2_TEST_TERSE=1` (run2 sets it for worker sessions): one line per test file, failures with their assertion and
first frames (`--tb=short`), long reports cut to 80 lines, captured output cut to 2,000 characters, the untrimmed
reports in `scratch/pytest_full/<pid>.log`.
