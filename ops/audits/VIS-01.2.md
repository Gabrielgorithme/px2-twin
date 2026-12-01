# Audit VIS-01 #2 — PASS

Branch `task/VIS-01`, commit `50f1519`, base `4f07fab`. Audited 2026-12-01 08:28–09:30 on the MSI by AUD-M2.
Scratch: `C:\PX2work\run\AUD-M2.scratch\` (`S` below). Nothing committed, branch untouched. `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.

All eleven findings of audit #1 are fixed, and the two SUP lines of 06:55 are met. I ran the default render run on a fresh clone on a second PC: 14 of 14 steps pass in 274.8 s, with no command run first. I also reproduced the cause of the 5 s stall on my own, with a blank page instead of the viewer. No new finding changes the verdict.

## What it has to do (A.1, my words)

The page shows the real PX2 STEP in a browser, served by the existing FastAPI app, offline. The geometry is in frame B mm, at true size, with every part named as in the CAD. It has to work on a fresh clone with no command run first.
- The user can orbit the model and pick a part with the mouse.
- Two looks change appearance only.
- Overlays are registered through one mechanism and can be switched on and off. An overlay with no data says why.
- A timeline covers the whole cycle and shows only raw samples a simulation computed. Each value carries a true `assumed`, `simulated` or `measured` label.
- What no simulation gives is marked as such on screen: the Return phase, the mirrored −Y half and the y = 0 placement. Launch and after-shot say "no simulation".
- No simulation is ever called "validated". A missing audit record reads "not audited".
- The 2D app and the API keep the default preset `frozen_2026_11_29`. The 3D bar names the preset it shows and any overrides.
- When embedded, the 3D view shows the same run as the 2D panels.

## Assumptions: mine vs the builder's

Geometry, frame and scale were checked against primary sources in audit #1 and have not changed. The `px2.glb` sha256 is still `ec824a93…` in both locations (`S\fresh`, `sha256sum`).

| Item | Mine | Builder | Difference |
|---|---|---|---|
| Return phase | not simulated: the stow path played backwards is `assumed` | every chip `assumed`, badge `ASSUMED · not simulated`, band dashed amber | none (screenshot 12a, mutant below) |
| −Y limb and string half | mirror of +Y, `assumed` | dashed, labelled `mirror of +Y (symmetry assumed)` with an `assumed` chip | none (12b) |
| XZ sims at y = 0 | drawing convention, `assumed` | point labels `· y = 0 assumed` and a "Drawn by assumption" line under the readout. Contact labels do not repeat it, but the readout line covers it | none |
| Value provenance | must not be stronger than the weakest check of its sim | weakest `validation_level` per sim (conservative: draw_force and latch_contact values show `assumed`) | none |
| Audit state | fails closed | `auditState()` fails closed. Audited reads `audited · not validated` | none (mutant below) |
| Mesh served on a clone | must work with no command | served copy committed, byte-identical, sync test; request `CORE-1796106214`, now board task CORE-21 | none |

## Findings

None that change the verdict.

## Earlier findings (audit #1), each rechecked

| # | Status | Evidence |
|---|---|---|
| 1 Clone has no meshes | **Fixed** | `git clone --local` at `50f1519` into `S\fresh`, then the render run with no other command: step 01 has 191 tree items. `px2_twin/web/3d/meshes/*` is tracked and not ignored. The sha256 of both copies is identical. `--check-mirror` reports "in sync". The request to CORE is filed and the board has it as CORE-21 (SUP log 08:05). |
| 2 Default run fails; cause unknown | **Fixed, cause confirmed independently** | `cd S\fresh; PY -m px2_twin.web.3d.checks.render_checks --out ..\render_default`: **14/14 PASS, 274.8 s**, 1600×1000, MSAA, SwiftShader, not `--lite`. CPU 62 % at start, 10 % at end (MSI). Every step has `page: visible`, `tabs: 1`. My own probe, `S\tools\tabprobe.py`, uses a blank `data:` page, not the viewer. Without the quiet flags, Edge opened `edge://sync-confirmation-dialog/` at 5 s and a synced extension's page at about 20 s. Our tab then went `hidden` and every CDP `mouseMoved` took 5.01–5.05 s. With `--disable-sync --disable-extensions --disable-features=msImplicitSignin` there was 1 tab, the page stayed `visible` for 40 s, and moves took 0.001–0.046 s. The stall comes from the harness, not the page, as the report says. |
| 3 Return / mirror labelled simulated | **Fixed** | 12a and 12b from my run. A mutant that gives Return the stow sim's own provenance (`S\mutR`) fails the pytest browser test: `assert 361 == 0` (`simulated_in_nonsim_frames`). |
| 4 Embed ignores the sidebar | **Fixed** | My step 13: limb width 20 → 25 gives 2D 646 N and 3D 646 N. The bar reads `preset frozen_2026_11_29 + 1 override`. |
| 5 Badge fails open, says "validated" | **Fixed** | A mutant where `auditState` treats a missing entry as audited (`S\mutV`) fails: `assert (True is False)`. No "validated" claim appears in the UI (`ui_validated_claims 0`). |
| 6 pytest blind to orbit, pick, toggles | **Fixed (read)** | The self-test sends `PointerEvent`s and `click()`s through the page's own listeners, and pytest asserts each result (`viewer.js:600–667`, `test_viewer3d.py`). I did not rerun the builder's three mutants; I ran two truthfulness mutants of my own (above). |
| 7 STEP test on an outside file | **Fixed** | Skips unless the file's sha256 equals `parts.json` `source.sha256`. |
| 8 Scale bar invisible | **Fixed** | `S\render_default\04_look_engineering.png`: dark bar visible. Self-test contrast is ≥ 3 in both looks. |
| 9 Steps 09 and 11 vacuous | **Fixed** | 09 accepts any `n FAIL, m WARN` badge in either order (`app.js:561` writes `0 WARN, 0 FAIL` when green) and checks that the canvases are painted. 11 compares with a Python recomputation: 2.124 and 18.004 mm, both equal. |
| 10 CRLF | **Fixed** | `git ls-files --eol`: every lane text file is `i/lf w/lf`. The only exceptions are the two generated mesh JSONs (CRLF, byte-identical in both places). `.gitattributes` is `* -text`, so `core.autocrlf=true` on this PC does not rewrite them. |
| 11 Slider can't reach samples | **Fixed** | Self-test `slider_unreachable 0` of 1351 (step 10). |

## Supervisor lines (06:55) and 04:20 points

- **3D view on a fresh clone with no command run:** met (finding 1). The mount request went to CORE and is named in the report.
- **Measured cause of the 5 s stall:** stated, measured, and reproduced here on a second PC (finding 2). It is not put down to load.
- **Default preset:** unchanged. `test_default_preset_of_the_app_and_api_unchanged` passes, and step 09's iframe opens on `frozen_2026_11_29`. The 3D bar names the preset in every screenshot I opened.
- **`requirements.extra.txt`:** the full suite passes on the MSI without those three packages: 2 trimesh tests skip, nothing fails.

## Checked and fine

- **Full suite on a trial merge with current `origin/main` (`c82abe5`):** `PY -m pytest -q` in `S\merged` gives 314 passed, 2 skipped (trimesh not installed on the MSI), exit 0, in 1214 s. The merge is clean.
- **Gaming (F):** the diff touches only lane paths (`px2_twin/web/`, `tools/mesh_pipeline.py`, `data/meshes/`, `docs/show/`), plus `ops/run/requirements.extra.txt` (as CLAUDE.md asks) and the reports. No test, threshold or tolerance outside the lane's own new files is changed. The render-check edits tighten criteria (09, 11) or add steps (12, 13); none is loosened.
- **Commit identities:** all 22 commits are `px2-winder@users.noreply.github.com`. No credentials or personal data in the diff. Largest committed file 8.1 MB.
- **Offline:** no external URL; three.js is vendored (`test_no_external_urls`; step 09 `external_urls: []`).
- **Values are raw samples:** step 05 `N_ns 1938.1 = run`; step 06, sample 273: 138.355 mm, 892.825 N, bit-equal to `/api/run`. 1351 frames = 337 + 292 + 2 × 361.
- **Screenshots opened:** builder 12a, 12b, 13; my 04, 05. The model, the labels and the badges are as described.

## Out of scope, no effect on the verdict

- In the embedded view the 3D readout shows `U_J 25.1 J` (total limb energy, brace included) next to the 2D "Stored energy 24.7 J" (net of brace, `draw_force/sim.py:588`). Both are true, but a reader may take them for the same number. For VIS-03: label U_J as "limb energy incl. brace".
- The MSI venv does not have `requirements.extra.txt` installed (`websocket-client`, `trimesh`, `cascadio` missing). The render harness cannot run there as is; I loaded websocket-client from `S\pylib` (`pip --target`, not installed in the venv). This is for the operator.
- The latch-zoom view (step 05) is partly blocked by the limbs. Contact points sit off the static CAD parts because the meshes are not driven by the simulation yet; the Notes say so. That is VIS-03.
- The two `limb_mY` labels overlap in the top view; the builder reported it.

## Not checked, and why

- **A headed browser on a real screen:** I cannot look at a screen. Everything ran in headless Edge on software WebGL.
- **The GPU (d3d11) full run:** not run, to stay within one render run at a time on a shared PC.
- **The builder's three input mutants (orbit, pick, toggles):** read in the code, not rerun. My two mutants cover truthfulness, not input wiring.
- **Geometry against the B-rep, and material per part:** unchanged since audit #1, which covered them to bounding-box level. Not redone.
- **The 3D view after the 2D app's Reset Preset or a preset change:** only "Run Twin" via a knob change was driven (step 13). The other paths rely on the same `px2:run` event, read in `app.js`.
- **The vendored three.js against the npm tarball:** no download.
- **The `%TEMP%` `px2v_*` profiles on Winder that the report mentions:** I am on the MSI, and they are outside `C:\PX2work`. My own probe profiles were in `S` and are removed.
- **Load:** the MSI was slow during the audit. The full suite took 1214 s, against about 5.5 min stated in the SUP log, with several other Python processes busy. Recorded with `event info`.
