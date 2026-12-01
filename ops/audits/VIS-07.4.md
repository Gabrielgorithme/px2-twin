# Audit VIS-07 #4 — REWORK

Branch `task/VIS-07`, commit `ff8ed62`, base `bef4ca6`, 2026-12-01. Auditor AUD-M on the MSI.

All three findings of audit #3 are fixed. I reran my own C2, C3, C8 and C9 on this commit, and each now fails steps (table below). The view is unchanged since audit #3, and as committed it is right.

It goes back for one finding, on a statement no earlier round attacked: **where each layer's outline is drawn**. The checks only test that paint exists *inside* each outline (probes eroded 2.5 px from the edge, median ≥ 0.9). Nothing tests that paint stops at the outline. So one part can be drawn 1 mm away from its CAD position and every step still passes:
- the nut plate 1 mm forward: a visible 1 mm gap opens at the nut–sear contact, which the label gives as gap 0.000. Its outline also leaves its own void hatch;
- the sear 1 mm up: its bore sits visibly off its pivot pin cross;
- the sear's stack box 1 mm high.

All three pass 11/11. The report's inventory claims "each layer's outline, at its B (x, z)". What is actually checked is "each layer has paint near the middle of where it should be".

Everything here is geometry: CAD nominal or v3 spec. Nothing is simulated or measured.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `S` = `C:\PX2work\run\AUD-M.scratch\vis07r4`. `S\copy` is `git archive ff8ed62` unpacked, and every mutation ran there, never in the clone. My runner is `S\tools\mut4.py COPY OUT [prefixes]`. Each entry applies text substitutions, with a stated occurrence count, to `px2_twin/web/panels/latch_layers.js`, runs `latch_layers_checks.py --quick --out S\mut\<name>`, and restores the file. Afterwards `git show HEAD:… | diff` reported no difference. Results are in `S\mut_run.txt` and `S\mut_run2.txt`. Nothing was installed. SolidWorks was not opened.

## What it has to do (A.1, my words)

Same as audits #1–#3; I re-derived it and agree. For each trigger-group part, show every y layer with its y band and thickness, each drawn from the CAD face (or spec plate) valid in that band:
- CAD as built: nut, the one-piece sear, two trigger halves with their counterbores, the screws;
- v3 spec: centre plate, cheeks, inserts, dowels.

One layer can be shown alone or hidden. The side view is frame B to scale, seen from −y, with the near layers on top. Each contact is marked where it is, naming the carrying layers and the y width they carry. Nothing is drawn by hand. The checks fail when any of this is broken (standard, "Software": "Geometry drawn comes from the files, to scale, in frame B" and "Tests exist and fail when the feature is broken"). The view exists to show which layer meets which at a contact. Where each part's outline sits relative to its neighbours is therefore the view's main statement.

## Assumptions: mine vs the builder's

The data, the generator and the data assumptions are unchanged since audit #1, where I checked them against an independent triangle export. `PY -m px2_twin.web.latch_layers --check` reports "latch_layers.json is up to date". `git diff 3388fae HEAD -- px2_twin/web/panels px2_twin/web/data px2_twin/web/latch_layers.py` is empty.

The expectation module `checks/latch_layers_expect.py` (new) reads only the JSON. I read it in full. Its marker point is the `point_a_B` of the visible carrier pair with the least gap. That is a display convention, the same one the page uses, and it is stated. Its text formats follow `toFixed` and the page's signed format. No differences.

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **A layer's outline can be drawn up to at least 1 mm off its frame-B position without any check failing.** `pixel_check` probes drawn layers at points 2.5 px *inside* their outline and asks for a median fill ≥ 0.9. Blank probes exist only for hidden layers' regions, 4 px inside those regions. `colour_check` also samples interiors. No probe sits just outside a drawn outline, and none tests the edge. So a whole part translated by about one side-view probe margin survives. That is about 1 mm at the step-01 scale of 5.17 px/mm. Where the shift happens to run into a hidden neighbour it is caught, but only by chance (D2, D7). The step-01 inventory line "side: each layer's outline, at its B (x, z)", evidenced by M9/M10, holds only for whole-view mirrors and flips. Suggested check: in `colour_every_layer_check`, which already solos each of the 40 non-void layers, require blank on a band 3–6 px *outside* the layer's frame-B outline, minus grid lines and the scale bar. Require paint on a band 1–2 px *inside* it. Do the same for the stack box edges. Add D6, D8 and D9 to `latch_layers_mutations.py`. | **D6** nut plate (`NutV2-1#band0` only) drawn 1 mm +x: 11/11 PASS. **D8** sear drawn 1 mm +z: 11/11 PASS. **D9** sear stack box 1 mm high: 11/11 PASS. **D4** sear 0.5 mm −z: 11/11 PASS. Caught only by chance: **D7** nut plate 1 mm −x (into the sear), failed by 1 of 19 blank probes in step 06 only (`hidden_painted [['side','Sear-1#band0',1,19,0.6]]`). **D2** whole nut 1 mm +x, failed only by the voids toggle, because the nut's void moved with it (69 stray px). Visual: `S\crops\D0_D6_D8_contact_zone.png` (top: as committed; middle: D6, nut outline off its void hatch and off the contact marker; bottom: D8, sear bore off its pin cross, sear overlapping the nut) | `cd S\copy` then `PY S\tools\mut4.py S\copy S\mut D6 D8 D9 D4 D7 D2`. D6 replaces both occurrences (fill and outline pass) of `tracePath(ctx, vp, r.outer);⏎      for (const hRing of r.holes) tracePath(ctx, vp, hRing);⏎    }` with the same through `vq = l.id === 'NutV2-1#band0' ? {...vp, toX: (x) => vp.toX(x + 1)} : vp`. D8: `l.id === 'Sear-1#band0' ? {...vp, toY: (z) => vp.toY(z + 1)} : vp`. D9: `const ry = Z(l.extent.z[1])` → `Z(l.extent.z[1] + (l.id === 'Sear-1#band0' ? 1 : 0))` in `renderStack` |

Why this is not a preference. The view's job is to show which layer meets which at a 0.000 mm and a 0.042 mm contact. In D6 it draws a 5 px gap at a contact it labels "gap 0.000", and every check is green. The likeliest future regression is exactly this kind: a per-part offset or pose, once the layers follow the cycle timeline (the report's "not done" list). Today's checks would not see it. Gabriel has nothing to decide. The fix is confined to `latch_layers_checks.py` and the mutation runner, and the view needs no change.

## Earlier findings, re-checked

| Audit / # | Status | Evidence (MSI, this commit, my runs) |
|---|---|---|
| #3 / 1 contact markers anywhere | **fixed** | C2: exit 1, steps 01 08 09 10 fail |
| #3 / 2 carrier line names hidden layers | **fixed** | C9: exit 1, step 08 fails |
| #3 / 3 thickness labels untested | **fixed** | C3: steps 01–10 fail. C8: steps 01–10 fail (no longer by accident) |
| #3 out of scope 2, invented ruler label | fixed | builder's C10, N13. Not rerun by me |
| #2 / 1, 2 | fixed, still | builder's M9–M11; my D1 (every outline +0.5 mm in x and z) fails 8 steps, D3 (every outline 4 % larger) fails 02–05 and 07 |
| #1 / 1–5 | fixed, still | baseline screenshots, own tests |

## Checked and fine

- **Regeneration (C).** `latch_layers --check` reports up to date.
- **Unmodified render checks.** 11/11 PASS on the MSI (`S\mut\D0_none`). Page transform against frame B is 0.000 px. I looked at the committed `vis07_01` and `vis07_08` myself. In 08 the side label reads "y +0.00..+3.75 (3.75 of 10.50 mm; other carriers hidden), gap 0.042" with carriers "Sear-1 y −5.25..+5.25 × TriggerLeft-1 y +0.00..+3.75", and the stack bar spans 0..3.75 only.
- **Own tests.** `PY -m pytest -q -p no:cacheprovider px2_twin/web/test_latch_layers.py`: 17 passed, 68 s. The first attempt failed in `test_layer_view_in_headless_browser` with `TimeoutError('http://127.0.0.1:52476/json/version')`. My mutation run was driving a second headless Edge at that moment. Run alone, it passes. Not a finding, but the test is not safe to run alongside another Edge session on this PC.
- **Mutations caught, new this round.** D1 every outline shifted 0.5 mm (8 steps), D3 every outline dilated 4 % (5 steps), D5 every stack box 0.25 mm wider each side (6 steps).
- **Gaming (F).** Since audit #3, `test_latch_layers.py` only gains lines: `git diff 3388fae HEAD -- px2_twin/web/test_latch_layers.py` has no `-` line. In `latch_layers_checks.py` every removed step condition reappears in its new step expression (I compared steps 01–10). No existing constant changed. The only new constant is `COLOUR_TOL = 40`. Its measured worst case is 5, and it is not tuned. The builder replaced a 1.0 px scale-bar tolerance that sat exactly at its limit with an exact-pixel rule, which is the right direction. The old evidence was moved to `docs/show/checks/_archive/vis07_audit3/`.
- **Repository rules.** `git log bef4ca6..HEAD --format='%ae %ce'`: all 21 commits are `px2-winder@users.noreply.github.com` for both author and committer. Every changed file is in `px2_twin/web/`, `docs/show/` or `ops/reports/`. No package was added.
- **Provenance (H).** Unchanged. Layers are labelled CAD, derived, spec or assumed. The spec is badged "NOT BUILT · not validated", and the badge is now checked (N11).

## Not checked, and why

- **Full suite.** See the line appended at the end of this report.
- **The builder's 34 mutations.** Not rerun as a set: 44 min on WINDER. I reran the four of audit #3 (C2, C3, C8, C9) and ran 10 of my own (D1–D9 and the baseline).
- **Spec view under per-part shifts.** D6–D9 were run on the CAD source only. The spec side view uses the same draw code (`tracePath` through the same loops), so I expect the same result, but I did not run it.
- **CAD.** Not opened; this is not a CAD task. The data has not changed since audit #1.
- **Headed browser, other window sizes and device scale, light theme, rendered tooltips.** Headless Edge at 1600 × 1000, dark theme, as the builder.
- **Side draw order and selection outline.** Still taken from the page's recorded state, as the builder says. Not attacked again: C6 and M3 are caught by it.

## Out of scope (does not change the verdict)

1. The pivot cross overprints the "−" of the sear–trigger carrier line in step 01. This is tracked as VIS-09 per the task note, so it is not counted here.
2. Audit #1's out-of-scope notes 2, 3 and 5 remain with TRIG and CAD: spec trigger tip at −43.02 against −42.93; spec pivot pin length assumed; 1.80 mm cheek wall and 1.00 mm seat in 7075.
3. The concurrency fragility of `test_layer_view_in_headless_browser` (above). Worth a retry or a longer DevTools wait, in VIS's own time.

## Full suite (appended after the run)

`PY -m pytest -q -p no:cacheprovider` in `S\copy` on the MSI exited 0 at 16:55, about 23 min. The progress lines show 448 tests: 447 `.` and 1 `s`, no F or E. The builder reports 448, all `.`, on WINDER. The one skip is likely environment-dependent. I did not rerun with `-rs` to name it. Output: `S\fullsuite.txt`.
