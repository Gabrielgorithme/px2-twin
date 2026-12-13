# PROF-CLEAN: browser tests remove their own Edge profile; the speed test no longer races the moving lines

Branch `run2/PROF-CLEAN`. Spec `run2/specs/PROF-CLEAN.md` (part 1 Gabriel 12-12, part 2 coordinator 12-13). All sizes,
counts and times below are `measured` on the MSI on 12-13 (shared PC, other agents running).

## Part 1: profiles

### What changed
- `px2_twin/web/3d/checks/browser_life.py`
  - `remove_profile(profile, made, root=scratch/)`: removes a profile folder only when it is exactly the folder the
    caller made (`mkdtemp` result), a direct child of `scratch/` (never `scratch/` itself, never deeper), a real folder
    (no symlink, no junction or other reparse point, also checked on `scratch/`), and still resolves under `scratch/`.
    Paths are `Path` objects and `shutil.rmtree` arguments, never a command string. Files still held by Windows: retried
    for 5 s, then the folder is left with one printed line. Never raises. `PX2_KEEP_PROFILE=1` keeps the folder.
  - `Headless.close()`: after Browser.close and the kill, any late process of the profile is killed again, the profile
    is removed, then the browser lock is released (in a `finally`, so a failing test cleans up too).
    `hb.profile_removed` says whether it went.
  - `Headless.__init__`: a launch that fails (browser missing, lock wait interrupted) removes its profile before the
    exception goes on.
- `checks/perf_real.py`, `checks/render_checks.py`: their own `rmtree` loops replaced by `remove_profile`, moved before
  the lock release.
- `tools/cad_sync.py`: its `TemporaryDirectory` (whose cleanup raises on a still-locked file) replaced by `mkdtemp` +
  `remove_profile` in a `finally`.
- `checks/ws_record.py`: the `Headless` start moved to just before its `try`, so a failed `mkdir` cannot skip `close()`.
- Every other `Headless` caller (test_perf, test_fe_tex, test_string_wrap, test_limb_root_twin, test_view_mesh,
  test_ws2d, break_trials, string_look_check, stills_b, probe, the `with` users) already reaches `close()` in a
  `finally`: covered by the change in `close()`. Profiles under pytest's `tmp_path` (dump_dom tests) are pytest's: left.
- New `checks/test_profile_clean.py` (6 tests, no browser): removes its own folder and leaves the neighbour; refuses a
  folder it did not make, a folder outside `scratch/`, `scratch/` itself, a grandchild, a junction (its target is
  intact); `PX2_KEEP_PROFILE=1` keeps; `Headless.close()` and a failed launch remove their profile.

### Numbers
| | before (old code / `PX2_KEEP_PROFILE=1`) | after |
|---|---|---|
| profiles left in `scratch/` by one run of `test_perf.py` | 1 (93 MB; run A 07:31-07:53, kept with the variable) | 0 |
| profiles left by the whole targeted run (test_perf, test_fe_tex, test_string_wrap, 08:00-08:26) | 3 | 0 |
| profiles left by this session's probes (2 x comp, 4 x race) | 6 | 0 (`profile_removed: true` each) |

Test time: test_perf's browser test took 416 s (run A, profile kept) and 401 s (final run, profile removed). The
removal takes well under a second, inside the noise.

The 98 GB of old profiles in the main checkout are the coordinator's (`run2/coord/clean_profiles.py`): not touched.

### Component downloads (spec item 4)
Fresh headless Edge, QUIET_FLAGS + SwiftShader, 60 s on about:blank (`scratch/profclean/comp_probe.py`):

| flags | profile | component_crx_cache | Edge Entity Extraction | ProvenanceData |
|---|---|---|---|---|
| as today | 55.7 MB | 16.4 MB | 20.5 MB | 0 |
| + `--disable-component-update` | 13.7 MB | 0 | 0 | 0 |

In run A's test_perf profile (93 MB) the two folders were 21 + 20 = 41 MB (44 %).
**Not kept** (decision 2): the flag is not added to the launch flags.

## Part 2: the moving lines and the program count

### Cause (TWIN-GAB5 decision 15)
The display meshes (FE-DMESH, flat shading) drew the baked field with `FE_MODE 1` and GPU-MOVE's moving lines with
`FE_MODE 3`: two shader programs per look. The lines (10.6 MB lite) attach in the background after the baked field;
when they landed before test_perf counted the FE programs, the realistic `FE_MODE 3` program made 5 against 4.

### Fix (in the twin, `fe_stress.js`)
`FE_MODE 13`: one program for a display mesh's baked and moving modes. Its vertex text is mode 1's and mode 3's, each
unchanged, in two branches picked by a per-material uniform `uFeMv` (0 baked, 1 moving; set once when the material is
made). The parts keep one material per mode (so the self-check's "material swapped back" still holds and `feMode` still
reads 1 or 3); both materials now share the program `px2-fe-1m`. The smooth (non-display-mesh) parts keep `FE_MODE 1`,
multi-load parts keep `FE_MODE 2`, the check pages' own ShaderMaterials (`fe_check.js`, `perf_check.js` scale15) are
untouched. Program count with the lines in, either way: realistic and engineering x (smooth `1`, flat `1m`) = 4.
The picture is the same: the same expressions give `vFeU` in each branch.

### Proof both ways (`scratch/profclean/race_probe.py`)
test_perf's own desktop page (`?perfcheck=1`), an init script wrapping `FEStressView` in the page only (no harness or
test edit): **early** makes every field load wait for its moving lines, so they are in before the count; **late** holds
the lines until the page's report is written. The report is judged with test_perf's own `_assert_report` and limits.

| run | code | lines landed | FE programs (limit 4) | FE compiles seen | fe_on_vs_off (limit 1.15) | b / c median ms | `_assert_report` |
|---|---|---|---|---|---|---|---|
| early 07:57 | fix | before the first FE compile (t 51.5 s) | 4 | 1, 1m, 1, 1m | 1.037 | 217 / 225 | pass |
| late 08:06 | fix | after the report (t 168 s) | 4 | 1, 1m, 1, 1m | **1.169** | 191 / 223 | **fail on the ratio** (final pytest running beside it) |
| late 08:26 | fix | after the report (t 150 s) | 4 | 1, 1m, 1, 1m | 1.130 | 177 / 200 | pass |
| late 08:33 | pre-fix fe_stress.js (put back after) | after the report | 4 | 1, 1, 1, 1 | 0.922 | 194 / 179 | pass |
| TWIN-GAB5 01:20-02:16 | pre-fix, lines early | before the count | **5** (3 of 3 runs) | + realistic FE_MODE 3 | | | fail on programs |

The two `fe: false` compiles after the report (`px2-fe-1`, `px2-fe-2`) are the scale15 check's own materials.
The program count holds at 4 both ways with the fix. **The frame ratio is not settled**: the late runs with the fix
read 1.169 and 1.130 against 1.15, the one pre-fix late run 0.922, the early run 1.037. The FE-off median alone moved
from 177 to 217 ms between runs, so one run each cannot separate the shared program's cost from the PC's load; but
the FE-on medians with the fix (200-225 ms) sit above the pre-fix one (179 ms). See Next steps.

## Tests
`python -m pytest -q -rA tests/test_line_endings.py px2_twin/web/3d/test_perf.py px2_twin/web/3d/test_fe_tex.py
px2_twin/web/3d/test_string_wrap.py px2_twin/web/3d/checks/test_profile_clean.py px2_twin/web/3d/checks/test_browser_lock.py`
(the px2-twin venv, 08:00-08:26, fix in): **37 passed, 0 failed**; 0 profiles left after it.
Run A (07:31-07:53, `PX2_KEEP_PROFILE=1`, fix in): test_perf.py passed.

## Decisions
1. **One guarded helper, used by every profile maker in `scratch/`** (`remove_profile` in browser_life.py), rather than
   a cleanup per script. Removal comes after a second kill of any late process and before the lock release (spec order).
   Alternatives: a pytest fixture (misses the scripts and failed launches); a cleanup sweep by name (could hit another
   agent's live profile).
2. **`--disable-component-update` measured, not kept.** It cuts a fresh profile from 55.7 to 13.7 MB, but with the
   profile now removed after every run the disk gain is gone, and the flag changes the launch of every browser test
   (QUIET_FLAGS) whose rendered results I could not re-check one by one within the session; its test-time effect was
   not measurable above the noise of a shared PC in one run each. Left as an idea.
3. **Part 2: one shared program (FE_MODE 13) for the display meshes' baked and moving modes**, rather than releasing the
   baked program when the moving one takes over (other display-mesh parts without moving lines still need the baked
   one, and the engineering look would add its own mode-3 program) or loading the lines before the count (not a fix:
   forbidden). Cost: the baked branch carries the moving declarations (two unused samplers bound to three's empty
   texture, one unused attribute). Whether that costs frame time on SwiftShader is still open (table above, Next steps).
4. **Started from the coordinator's message** (12-13, main `23e6630d`, spec part 2 back in this task) after checking
   main's spec text; merged main first.

## Next steps
Part 1 is done. Part 2's program count is fixed and proved both ways. What is left is the frame cost of the fix:
1. Measure it in one page, interleaved as fe_check's 9e does: the display-mesh parts drawn with `px2-fe-1m` (uFeMv 0)
   against plain `FE_MODE 1` flat, same sample, 10 rounds, median frame ms. If it is under about 3 %, the 1.13-1.17
   readings are the PC's noise: write that down with the number.
2. If it costs more: SwiftShader probably runs both branches under lane masks. Make the baked branch cheap inside the
   same program: no texel fetch outside the pin loop (the `nWin` fetch in `feMoving` is the only one), so a baked
   material (`uFeMvPins` 0) leaves the moving code before any fetch.
3. Re-run `scratch/profclean/race_probe.py early|late <server_url>` (server: `python -m uvicorn
   px2_twin.api.server:app --port 8977`, warm-up 2-15 min) and the targeted tests above. The probe results are in
   `scratch/profclean/race_*.json` (git-ignored).
