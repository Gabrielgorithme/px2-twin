# Audit VIS-07 #3 — REWORK

Branch `task/VIS-07`, commit `3388fae` (code `9900619`), base `c53021e`, 2026-12-01. Auditor AUD-M on the MSI.

Both findings from audit #2 are fixed, and the view as committed is correct: I looked at it in my own screenshots. It goes back for the same class of defect as the first two rounds, on three features the earlier audits did not try to break: the checks still do not fail when the view is broken. I broke three things the acceptance lines name, one at a time, and all 11 render steps still passed:
- the contact markers on the side view moved 6 mm away from the contact (C2);
- the carrier line under the contact naming layers that are hidden (C9), which is the subject of acceptance line 2;
- every thickness label on the stack view doubled (C3), which is acceptance line 1.

This is the third rework, so the task parks. Gabriel has nothing to decide: the fix is three assertions in `latch_layers_checks.py`, the same kind of work as rework 2, and the view itself needs no change.

Everything here is geometry: CAD nominal or v3 spec. Nothing is simulated or measured.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `S` = `C:\PX2work\run\AUD-M.scratch\vis07r3`. `S\copy` and `S\copy2` are `git archive 3388fae` unpacked. Every mutation ran there, never in the clone. My runner is `S\tools\mut3.py COPY OUT [C1 C2 …]`. It applies one text substitution to `px2_twin/web/panels/latch_layers.js`, runs `latch_layers_checks.py --quick --out S\mut\<name>`, and restores the file. Restoring was checked with `git show HEAD:… | diff`. Nothing was installed. SolidWorks was not opened.

## What it has to do (A.1, my words)

Same as audits #1 and #2; I re-derived it and agree with both. For each trigger-group part, show every y layer with its y band and thickness, each drawn from the CAD face (or spec plate) that is valid in that band: CAD as built (nut, the one-piece sear, two trigger halves with their counterbores, the screws) and the v3 spec (centre plate, cheeks, inserts, dowels). Let one layer be shown alone or hidden. On the side view, mark each contact where it is and name the layers that carry it and the y width they carry. The side view is frame B to scale, seen from −y with the near layers on top. Nothing is drawn by hand. The checks must fail when any of this is broken (standard, "Software": "Tests exist and fail when the feature is broken").

## Assumptions: mine vs the builder's

The data, the generator and the assumptions are unchanged since audit #1, where I checked them against an independent triangle export. `PY -m px2_twin.web.latch_layers --check` gives "up to date".

Rework 2 made one change to the view: `radial_clearance_mm` with magnitude under 5e-4 now prints as 0.000. Everything else is in the checks.

I checked the checks' new frame-B mapping (`expected_xf`):
- Side view, seen from −y with up = +z: screen-right = (+y) × (+z) = +x. The code has screen x = w/2 + (x − cx)·k (rising with x) and screen y = h/2 − (z − cz)·k. Correct.
- Stack view, seen from +x: screen-right = (−x) × (+z) = +y. The code has screen x = padL + (y − y0)·ky. Correct.

On the unmodified view the page's transform equals this mapping to 0.000 px on both canvases in every step (`page_xf_dev_px` in `S\mut\C0_none\vis07_layer_checks.json`). No differences.

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The side view's contact markers can be put anywhere.** No step checks where the marker is drawn. The marker point is excluded from the blank probes (`st.sideMarks`), and steps 01, 06 and 08 check only the contact names in `drawnContacts` and the label text. C2 moves both markers 6 mm in x and 6 mm in z. The nut–sear marker then sits in the empty space above the nut's catch face, and the sear–trigger marker sits on the sear arm near the nut contact. The labels follow the markers. Every step passes. The marker is the only thing on the side view that says *where* each contact is, which is half of acceptance line 2. Suggested check: probe the bad colour at `vc.point`, mapped through `expected_xf`, and blank at a ring of about 8 px around it. | C2: exit 0, failed steps []. Screenshot `S\mut\C2_side_marker_offset_6mm\vis07_01_cad_all_layers.png` against `S\mut\C0_none\vis07_01_…png` | `PY S\tools\mut3.py S\copy S\mut C2`. Substitution: `const [px, pz] = vc.point;` → `const [px, pz] = [vc.point[0] + 6, vc.point[1] + 6];` |
| 2 | **The line that names the carrying layers is untested.** Step 08 hides all carriers but Sear-1 and TriggerLeft-1 y 0..3.75. It asserts the width string ("3.75 of 10.50 mm") and the stack bar, not the second line under the marker, which names the carriers. C9 builds that line from every carrier (`c.carried_by`) instead of the visible ones. The view then reads "Sear-1 y −5.25..+5.25 × TriggerLeft-1 y +0.00..+5.25 + TriggerRight-1 y −5.25..+0.00". It names two hidden layers as carrying the contact, next to a width line that says they are hidden. All 11 steps pass. Acceptance line 2 is "the side view makes clear which layer carries which contact", and this line is where the side view says it. Audit #1 finding 4 was about this marker in this state; only the width half of it is now tested. Suggested check: in step 08, the side labels contain exactly the visible pair's names and y ranges, built in Python from the JSON (`compactLayers` logic or the layer labels). | C9: exit 0, failed steps []. Screenshot `S\mut\C9_carrier_line_names_hidden_layers\vis07_08_cad_partial_carriers.png` | `PY S\tools\mut3.py S\copy S\mut C9`. Substitution: `compactLayers(carried.map(…))` → `compactLayers(c.carried_by.map(…))` for both sides |
| 3 | **Thickness labels: neither their value nor their presence is tested.** The report's acceptance line 1 says "every spec layer's thickness is on the stack view (0 relegated to the table)". The only evidence is `st.stackSkipped`, the page's own list of labels it gave up on. That is the pattern audit #2 finding 2 rejected for the ruler. C3 prints 2 × the thickness on every stack label (the nut reads 13.60, the sear 21.00): 11/11 pass. C8 removes the thickness `label()` call and keeps the box bookkeeping: steps 01 and 09, the steps that make the claim, still pass. It fails only step 06, by accident: with no label exclusion zones, a blank probe of the hidden sear lands on paint (8 probes painted). Suggested check: for each visible non-void layer, the stack text contains `f"{y_to − y_from:.2f}"` from the JSON with its box inside (or tabbed against) the layer's box computed by `expected_xf`, unless the layer is in `stackSkipped` *and* the table row shows it. | C3: exit 0, failed steps []. C8: exit 1, failed ['06'] only, `hidden_painted [['stack','Sear-1#band0',8,8,1]]`. Screenshots `S\mut\C3_thickness_label_doubled\vis07_01_…png`, `…\vis07_09_…png` | `PY S\tools\mut3.py S\copy S\mut C3 C8`. C3: `const t = l.thickness.toFixed(2);` → `const t = (l.thickness * 2).toFixed(2);` |

Nothing needs Gabriel. All three fixes are in `latch_layers_checks.py`, with C2, C3 and C9 added to `latch_layers_mutations.py`. The view code needs no change.

A note for the next round, so the parked task does not come back a fourth time on the same theme: list each statement the view makes (where, which, how wide, how thick, which y), and check that each one has an assertion computed from the JSON and frame B, not from the page.

## Earlier findings, re-checked

| Audit / # | Status | Evidence |
|---|---|---|
| #2 / 1 side view mirrored or flipped passes | **fixed** | Builder's M9 and M10 on the MSI: steps 01–07, 09, 10 FAIL in both. My own C1, the side view framed with 60 px margins instead of 20 (consistent scale change): steps 01–07, 09, 10 FAIL |
| #2 / 2 ruler checked against the page's own list | **fixed** | Builder's M11: steps 01, 09 FAIL. My C6 (+y on top, by area) fails 01 |
| #2 out of scope 1, "−0.000" | fixed | `latch_layers.js:526` |
| #1 / 1 websocket-client | fixed, still | own test file 14 passed on the MSI, 38 s |
| #1 / 2–5 | fixed, still | Builder's M1–M8 not rerun by me (see "Not checked"). Covered by my C0 baseline screenshots and the mutations above, which hit the same code paths |

## Checked and fine

- **Regeneration (C).** `PY -m px2_twin.web.latch_layers --check` in `S\copy`: "latch_layers.json is up to date".
- **Own tests.** `PY -m pytest -q -p no:cacheprovider px2_twin/web/test_latch_layers.py`: 14 passed, 38 s, MSI.
- **Unmodified render checks.** 11/11 PASS (`S\mut\C0_none`). I looked at `vis07_01` myself: side view from −y with the nut to the right of the trigger, both markers on their contacts, ruler 19 labels in two rows, no overprint.
- **Mutations caught**, besides the builder's: C1 side scale (9 steps), C4 stack contact bar 10 mm too high (08), C5 ruler ticks mirrored (04, 10), C6 side draw order by area (01), C7 stack boxes 5 mm low (01, 06, 08, 09, 10). C10, an invented ruler boundary at y 7.00, is caught (04, 10), but by the blank probes, not by `ruler_complete`, which ignores labels that are not in the JSON set. Not a finding: it is caught.
- **Gaming (F).** Rework 2 (`99db90f..9900619`) changes `latch_layers_checks.py`, the mutation runner, one format in `latch_layers.js`, and screenshots. `test_latch_layers.py` is unchanged. No existing threshold or test is touched. `XF_TOL_PX = 1.0` is new; the measured deviation is 0.000 px, so it is not tuned to a pass. The old screenshots and JSON were moved to `docs/show/checks/_archive/vis07_audit2/`, not deleted.
- **Repository rules.** Every commit from `c53021e` to `HEAD` has author and committer `px2-winder@users.noreply.github.com`. All changed files are in lane VIS (`px2_twin/web/`, `docs/show/`) plus `ops/reports/VIS-07.md`. No dependency is added.
- **Provenance (H).** Unchanged. Layers are labelled CAD, derived, spec or assumed. The spec is badged "NOT BUILT · not validated".

## Not checked, and why

- **Full suite: checked, moved here for completeness.** `PY -m pytest -q -p no:cacheprovider` in `S\copy` on the MSI exited 0. The progress lines show 379 tests (5 × 72 + 19), all `.`, no F or E. That agrees with the builder's 379. The summary count line is not printed in this configuration, same as on WINDER. Output: `S\fullsuite.txt`.
- **Builder's M1–M8 on the MSI.** Not rerun: about 5 min of headless Edge each run on a PC with 30+ python processes. Audit #2 reproduced the same class. I ran M9–M11, the ones new in this round.
- **CAD.** Not opened; not a CAD task. The data was checked against an independent export in audit #1 and has not changed.
- **Spec geometry.** Unchanged since audit #1, not redone.
- **Headed browser, other window sizes, light theme, tooltips.** Headless Edge at 1600 × 1000, dark theme only, as the builder.
- **Colour per layer.** The probes test paint against blank, not which layer's colour is where. The builder says so in the report. Two layers with identical x–z outlines (the two TriggerLeft/Right y 0 bands) are told apart only on the stack. I did not try a mutation that swaps colours.

## Out of scope (does not change the verdict)

1. Audit #1's out-of-scope notes 2, 3 and 5 are still open with TRIG and CAD: spec trigger tip at −43.02 against −42.93; spec pivot pin length assumed; 1.80 mm cheek wall and 1.00 mm seat in 7075. The view shows all three correctly.
2. `ruler_complete()` keeps only labels whose text is in the expected set, so an extra, invented ruler label is invisible to it (C10). The blank probes catch it today. A one-line extension (no ruler-zone label outside the set) would make it explicit. Fold it into finding 3's work if convenient.
