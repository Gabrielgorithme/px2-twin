# Audit VIS-01 #3 — PASS

Branch `task/VIS-01`, commit `4c4e956`, base `37d0406`. Audited 2026-12-01 12:41–13:10 on WINDER by AUD-W2.
Scratch: `C:\PX2work\run\AUD-W2.scratch\` (`S` below). Nothing committed, branch untouched. `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.

Audit #2 passed this task at `50f1519`. SUP sent it back at 09:46 because the tests failed on the MSI after the merge (`ModuleNotFoundError: networkx`). The rework is one merge of `origin/main` at `37d0406`, plus a report. Every lane file is byte-identical to the commit that audit #2 passed. The trial merge with today's main is clean and the full suite passes on it. No finding.

## What it has to do (A.1, my words)

This round: the branch has to merge into current main, and the suite has to pass on any PC that installs `ops/run/requirements.extra.txt`, which is what the merge step does (`px2ops.py:631`). Nothing it shows may change from what audit #2 passed. For the viewer itself (the real STEP, served offline in frame B, orbit and pick, two looks, overlays, a truthfully labelled timeline, no "validated"), see audits #1 and #2. Neither applies here, because no lane file changed.

## Assumptions: mine vs the builder's

| Item | Mine | Builder | Difference |
|---|---|---|---|
| Cause of the 09:46 failure | trimesh needs networkx for `Trimesh.section()` in STR-02's `px2_twin/sims/string_opt/test_track.py::test_track_file_reproduces_from_the_mesh`. That test skips only when trimesh is missing, so the trimesh this lane added to `requirements.extra.txt` makes it run on the MSI. SUP's log (10:00) agrees. | same | none |
| VIS's own trimesh test | does not need networkx | same (191 nodes, networkx blocked) | none: it passes with networkx blocked (below) |
| Fix | union of both `requirements.extra.txt` lines; merge installs it | same | none |
| Lane code changed | must not change, or audit #2 no longer covers it | "no code or test changed" | none: `git diff 50f1519 HEAD -- px2_twin/web tools data/meshes docs/show` is empty |

## Findings

None.

## Earlier findings

- **Audit #1 (11 findings):** audit #2 found each one fixed. None of the files involved has changed since then (empty diff, above), so they stay fixed.
- **SUP 09:46 (networkx):** fixed. The file now reads `cascadio==0.1.1`, `networkx`, `trimesh==5.2.2`, `websocket-client==1.9.2`. It is LF, `-text`. `PY -m pip install --dry-run --no-index -r ops/run/requirements.extra.txt` resolves everything from the Winder venv, and `pip check` reports no broken requirements.

## Checked and fine

- **Trial merge with current main.** Main is at `95dfc63`, 43 commits ahead of the branch base. `git clone --local` into `S\merged3`, checkout `4c4e956`, `git merge 95dfc63`: no conflict. `requirements.extra.txt` keeps all 4 lines.
- **Full suite on that merge.** `cd S\merged3; PY -m pytest -q -rs -p no:cacheprovider > S\suite3.txt`: **379 passed, 0 failed, 0 skipped, exit 0**, 12:42:22–13:00:53 (18.5 min). Two other lanes' pytest runs were going at the same time; CPU was 6 % at the start. The count was taken from the progress characters (pyproject `-q` plus `-q` prints no summary line). It matches the builder's 379.
- **Cause, reproduced.** In `S\merged3`: `PY -c "import sys; sys.modules['networkx']=None; import pytest; pytest.main(['-q','px2_twin/web/3d/test_viewer3d.py','px2_twin/sims/string_opt/test_track.py','-rA','-k','trimesh or mesh or glb'])"`. `test_glb_matches_manifest_mm_with_normals` (VIS) PASSED. `test_track_file_reproduces_from_the_mesh` (STR-02) FAILED with `ModuleNotFoundError: import of networkx halted`, raised in `trimesh\exceptions.py:35`. So the failure belongs to another lane's test, and the dependency line is the right fix.
- **Lane files unchanged since audit #2.** The diff since `50f1519` contains only other lanes' merged files, `ops/reports/VIS-01.md`, `ops/reports/_archive/VIS-01_v2_2026-12-01.md` and the networkx line. The archived report is byte-identical to the report at `50f1519` (`diff` empty).
- **Gaming (F).** The task diff against base `37d0406` touches nothing outside the lane's paths except `ops/run/requirements.extra.txt` (+3 lines) and the lane's reports. No test, threshold or check definition is changed.
- **Commit identities.** All commits in `37d0406..HEAD` are `px2-winder@users.noreply.github.com` (author and committer). No personal data in the diff.

## Out of scope, no effect on the verdict

- **networkx is unpinned.** The other three lines are pinned. The line came from main (SUP, 10:00); CORE pinned it `==3.7` on its own branch, which was not merged (`ops/decisions/CORE.md`, 10:24). If a future networkx release breaks trimesh 5.2.2, the merge step would install that release. For SUP: pin `networkx==3.7`, the version on both venvs.
- **Merge gate timeout.** `px2ops.py` gives the suite `test_timeout_s` 1800 s by default. The suite took 18.5 min here, 22.7 min in the builder's run, and 1214 s on the MSI with 314 tests (audit #2). At 379 tests a loaded MSI could get close to 30 min. For SUP/operator.
- The uvicorn process on port 8765 from 2026-11-30 21:18 is still running on Winder, as the report says.

## Not checked, and why

- **Render run.** Not rerun: no file under `px2_twin/web/`, `tools/` or `data/meshes/` changed since audit #2's 14/14 default run (274.8 s on the MSI), and the merged main changes nothing the viewer reads except through `/api/run`. Indirect cover: the suite includes the viewer's browser test (`test_viewer3d.py`), which passed on the merge.
- **The MSI.** I am on Winder. That the merge step installs networkx there is read from `px2ops.py:631-636`, not run. That pip install is wrapped in `try/except: pass` with its output discarded, so a failed install would show only as the same test failure.
- **A real install from an empty venv.** The `--dry-run --no-index` check used packages already installed; nothing was downloaded.
- **A headed browser, the GPU backend, geometry against the B-rep, the vendored three.js hash:** not checked, for the reasons given in audits #1 and #2. Nothing changed that would reopen them.
