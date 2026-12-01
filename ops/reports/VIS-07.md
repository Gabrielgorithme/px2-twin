# VIS-07 Show the layers of the 2.5D trigger parts
Branch `task/VIS-07`, 2026-12-01, lane VIS on WINDER. Third rework, after audit #3 (`ops/audits/VIS-07.3.md`, against 3388fae) and the SUP 14:15 unpark note: four commits on `task/VIS-07` (9e9256e checks, 2bac645 colour/tooltip/voids checks, 71aeb02 wip note, 8802253 regenerated evidence), one clean merge of `origin/main` (408f97e, 42 commits, none in VIS paths), plus this report. **The view is unchanged** (`px2_twin/web/panels/latch_layers.js` has no diff since 3388fae). Only the checks, their mutation runner and new tests changed. Earlier rounds: audit #1 (two rework commits 8b14ba1, bd3b1a9), audit #2 (99db90f, 9900619).

### Audit #3 findings, answered

| # | Finding | Fix (checks only) | Evidence |
|---|---|---|---|
| 1 | Side-view contact markers could be anywhere (C2: both moved 6 mm, 11/11 pass) | `side_marks_check()`. The point each marker must sit on is the contact point of the visible carrier pair with the least gap, taken from `contacts[].point_a_B` in the JSON and mapped by `expected_xf()` (frame B). The marker colour (`--bad` for a contact, `--muted` otherwise) must fill every pixel within 3 px of that point. No pixel of that colour may lie 8.5 to 16 px around it. Both label lines must lie within 16 px of it. Then the `contacts` checkbox is clicked off and on again. Every pixel it changes must lie on an expected marker (7.5 px), an expected pin cross (plus-shaped, 5 px arms) or an expected label box (+5 px). | C2: FAIL (table below). On the unmodified view: core fill 1.000, 0 marker pixels in the ring, 0 stray pixels, in every step |
| 2 | The carrier line named hidden layers (C9: 11/11 pass) | The second label line must equal, character for character, the text `latch_layers_expect.carrier_names()` builds from the JSON. That is the part and y range of each layer of the *visible* carrier pairs, contiguous bands merged, `A  ×  B`. It is checked in every step with a contact (01, 08, 09, 10), not just 08. Step 08 now wants exactly `Sear-1 y −5.25..+5.25  ×  TriggerLeft-1 y +0.00..+3.75`. | C9: FAIL. Data-level test `test_expected_carrier_line_names_only_the_visible_pair` |
| 3 | Thickness labels: neither value nor presence tested (C3 doubled: 11/11 pass; C8 removed: caught only by accident) | `stack_check()`. Every visible non-void layer must have its own label reading `y_to − y_from` from the JSON, inside its box or within 8 px of it (the box from frame B: the outside slots are at 2 to 7 px). Labels are assigned to layers by bipartite matching, so two 6.60 layers need two labels. A layer without a label is allowed only if the page lists it as sent to the table *and* its table row shows the value (`table_check`). Any number above the ruler that matches no layer fails. | C3, C8: FAIL |
| out of scope 2 | `ruler_complete()` ignored labels outside the expected set (C10) | A new check, alongside `ruler_complete()` (which is unchanged): the ruler zone holds exactly the JSON boundaries, once each, plus the axis legend. Ticks are checked in pixels: on the rows 2 to 5 px under the stack, paint only within 1.5 px of an expected X(y), and paint at every expected X(y). | C10, N13: FAIL |

**The auditor's closing note, done: every statement the view makes, with the assertion that checks it.** Each assertion is computed from `latch_layers.json` (`px2_twin/web/checks/latch_layers_expect.py`, which never reads the page) and, for positions, from frame B (`expected_xf`). From the page the checks take only pixels, label texts with their boxes as drawn, and DOM text. Each line names at least one mutation that breaks that statement, and each of those mutations is caught.

| Where | Statement | Assertion | Mutations caught |
|---|---|---|---|
| side | each layer's outline, at its B (x, z) | painted at frame-B probe points, both canvases (`pixel_check`) | M9, M10 |
| side | a hidden or solo'd-out layer is absent | blank wherever no shown layer covers it (`pixel_check`) | M1, M2 |
| side | near (−y) layers on top | draw order recorded inside the draw loop: y centre non-increasing | M3 |
| side | where each contact is | marker colour fills r ≤ 3 px at the visible pair's point; none at 8.5–16 px; contacts toggle changes pixels only at expected marks | C2, N14 |
| side | which y, how wide, gap | first label line = text from the JSON (`y …(w of W mm; other carriers hidden), gap g`) | N4, M4 |
| side | which layers carry the contact | second label line = text from the JSON visible carriers | C9 |
| side | where each pin bears | for each visible bearing pair, at least 2 changed px on each arm of a cross at the pin centre; nothing off the plus | N1, N2 |
| side | scale | the ink run of the 5 mm bar ends in the pixel that holds 14 + 5k, k from frame B | N3 |
| side | every y face (step 07) | the faces toggle changes pixels only within 2.2 px of face outlines of shown parts, and along ≥ 20 % of every ring (measured: 100 %) | N12 |
| side | voids (step 01) | the voids toggle changes pixels only inside void outlines, ≥ 10 % of each void's area (measured 39–47 %); with voids off, every other statement holds for the remaining layers | N18 |
| side, stack | which shape is which table row | the table swatch RGB = the RGB drawn for that layer where it is alone; every non-void layer solo'd in turn (24 CAD, 16 spec) | N15, N16 |
| stack | each layer's y band × z extent | `pixel_check` at frame-B points | M5; the audit #3 auditor's C7 (boxes 5 mm low) was caught by the same check |
| stack | how thick | one label `y_to − y_from` per layer, in or ≤ 8 px from its box; no other number | C3, C8 |
| stack | which y | ruler: the JSON boundaries once each, nothing else, rows in y order; ticks at X(y) only | M6, M11, C10, N13 |
| stack | which z | grid labels `z{z}` at Z(z), no others | N7 |
| stack | which contact, how wide | label = JSON text, its left at X(y_lo) (clamped as the page clamps), its bottom 2–10 px above the bar | N5 |
| stack | the carried y width | bar colour at 10/25/50/75/90 % of each visible interval at the contact z, none 0.6 mm outside, none anywhere else | N6, M4 |
| table | y from, y to, t, z min, z max, area, kind, provenance, tooltip; shown / greyed | every row equal to the JSON and the step's hidden set | N8, N17 |
| lists | carried-by, contact widths and gaps | each item equal to the JSON text, none extra | N9 |
| lists | pin bearing length per layer | same | N10 |
| bar | source badge | spec: "spec · NOT BUILT · not validated", CAD: "CAD geometry · nominal", plus the view's label and pose | N11 |
| labels | no overprint, inside the canvas | `label_overprint` | M7, M8 |

What is still taken from the page as recorded rather than measured: the side draw order (the loop's own list) and the selection outline (step 07, `state.sel`). Both are named under "What I did not do".

**Noticed during this rework, not fixed (view out of scope).** In the default CAD view (step 01) the trigger-pivot cross at B(−215.89, 6.00), canvas px (324.2, 148.8), lies inside the text box of the sear–trigger carrier line and is drawn after it. It overprints the "−" of "Sear-1 y −5.25..+5.25", which then reads "+5.25" (`docs/show/checks/vis07_01_cad_all_layers.png`, x 560–720, y 325–360 of the page). The checked text is right; the paint over it is not. `label_overprint()` compares labels with labels only, so no check covers marks printed over labels. SUP scoped this rework to the checks ("no view change"). A view change would also mean redoing the 34-mutation evidence (44 min) and the suite. Filed as request **VIS-1796135544**, with the fix and the check it needs.

**Noticed and handled.** On WINDER the first render of the layer view differs from later renders of the same state, by a median of 3/255 on every anti-aliased edge (51 478 pixels in step 01). Chrome moves a canvas from GPU to CPU raster after repeated `getImageData` reads, and the two rasterisers differ. The toggle-diff checks therefore cycle the toggle once before they take the reference image (`toggle_diff()`). The view is not affected.

## Result

The latch card of the 2D app has a **Motion | Layers** toggle. Layers zooms the card over the panel grid and shows, for a chosen source (CAD as built, or the v3 spec badged "NOT BUILT · not validated"):

- a **side view** in frame B **seen from −y** (RightCam side): +x forward to the right, z up, near (−y) layers drawn on top. Each contact has a marker with two label lines: the y width the visible carriers give, and the layers that carry it;
- a **stack view** seen from the front (+x): y to the right, z up. Each layer is drawn as its y band × z extent with its thickness. A y ruler labels every layer boundary, and a red bar spans the y width that carries each contact;
- a table with one row per layer: show/hide, **solo**, kind, y from/to, thickness, z min/max, area, provenance. Below it, lists of which layer carries which contact and of each pin's bearing length per layer.

The data has not changed since audit #1. `px2_twin/web/data/latch_layers.json` is built by `python -m px2_twin.web.latch_layers` from the CAD-02 snapshot per-face outlines, the envelope export and the v3 spec; the auditor checked it against an independent export. CAD: 27 layers, 14/14 y faces. Spec: 16 layers. Every number below is geometry, `derived` from CAD nominal or the spec. Nothing is simulated or measured.

| View | Contact | Carried by | y width | Least gap |
|---|---|---|---|---|
| CAD | nut–sear, B(−190.21, 16.94) | NutV2 y ±3.40 × Sear y ±5.25 | 6.80 mm | 0.000 (overlap 0.001 mm², 0.014 mm deep) |
| CAD | sear–trigger, B(−206.95, 8.11) | Sear ±5.25 × both bands of both halves | 10.50 mm | 0.042 mm |
| spec | nut–sear | nut catch insert ±3.30 × sear nose dowel | 6.60 mm | 0.000 |
| spec | sear–trigger | sear tail dowel ±3.00 × trigger blade insert | 6.00 mm | 0.000 |

What this rework adds: the render checks now fail when any statement of the view is wrong (inventory above). 34 mutations of `latch_layers.js` are run, each breaking one statement. All 34 are caught: the earlier M1–M11, the auditor's C2, C3, C8, C9 and C10, and N1–N18, one or more for each new assertion. The unmodified view passes 11/11.

### Audit #2 findings, answered (rework 2, unchanged since)

| # | Finding | Fix | Evidence |
|---|---|---|---|
| 1 | Side view orientation untested: probes were placed with the page's own transform | `expected_xf()` computes the model→pixel map in Python from frame B and the JSON; the page reads its canvas back at those pixels (`probePx`). Page transform vs frame B: 0.000 px in every step | M9 (x mirror), M10 (z flip) |
| 2 | "Every y boundary labelled" checked against the page's own list | `ruler_complete()` takes the boundaries from the JSON | M11 |

### Audit #1 findings, answered (rework 1, unchanged since)

| # | Finding | Fix | Evidence |
|---|---|---|---|
| 1 | `websocket-client` not declared | `checks/cdp_ws.py`, a standard-library WebSocket client; no package added | own tests pass |
| 2 | Render checks read a state variable | pixel probes of both canvases | M1, M2, M5 |
| 3 | Caption "from +y" with +x to the right | seen from −y, near layers on top | M3 |
| 4 | Full width shown with carriers hidden | visible pairs only, "3.75 of 10.50 mm; other carriers hidden" | M4 |
| 5 | Spec ruler and thickness labels overprinted | ruler rows with leaders, label slots | M6, M7 |

### Mutation runs

`python px2_twin/web/checks/latch_layers_mutations.py`. Each run applies one or more exact text substitutions to `panels/latch_layers.js` (each search text must occur exactly once), runs the 11 render steps in quick mode, then restores the file. Results go to `scratch/vis07_mutations/` (git-ignored). The run below used the committed checks of 2bac645, on WINDER, 14:43–15:27 (44 min, quick mode, about 78 s per mutation), with WINDER running other lanes.

| Mutation | What it breaks | Steps that FAIL | Failing statement checks |
|---|---|---|---|
| M1 | side view draws every layer whatever is hidden | 01 02 03 04 05 06 07 08 09 10 | colour, colour_every_layer, voids_toggle |
| M2 | solo ignored | 01 02 03 04 05 09 | colour, colour_every_layer, scale_bar, side_marks, stack, table |
| M3 | +y layers on top | 01 | (pixel, order or label checks) |
| M4 | contact uses the full y interval | 08 | side_marks, stack |
| M5 | stack draws every layer | 01 02 03 04 05 06 07 08 09 10 | colour, colour_every_layer, stack |
| M6 | ruler as 2 fixed rows | 01 09 10 | (pixel, order or label checks) |
| M8 | side label allowed past the left edge | 08 | side_marks |
| M7 | thickness labels ignore other labels | 01 08 09 | (pixel, order or label checks) |
| M9 | side view x mirrored (audit #2 A1) | 01 02 03 04 05 06 07 08 09 10 | colour, colour_every_layer, side_marks, voids_toggle |
| M10 | side view z flipped (audit #2 A5) | 01 02 03 04 05 06 07 08 09 10 | colour, colour_every_layer, side_marks, voids_toggle |
| M11 | ruler drops its first boundary (audit #2 A4) | 01 02 03 04 05 06 07 08 09 10 | stack, voids_toggle |
| C2 | **audit #3 C2**: both side markers moved 6 mm in x and z | 01 08 09 10 | side_marks, voids_toggle |
| C3 | **audit #3 C3**: every thickness label doubled | 01 02 03 04 05 06 07 08 09 10 | stack, voids_toggle |
| C8 | **audit #3 C8**: thickness label not drawn, bookkeeping kept | 01 02 03 04 05 06 07 08 09 10 | colour, stack, voids_toggle |
| C9 | **audit #3 C9**: carrier line built from every carrier, hidden ones included | 08 | side_marks |
| C10 | **audit #3 C10**: invented ruler boundary at y 7.00 | 01 02 03 04 05 06 07 08 09 10 | stack, voids_toggle |
| N1 | pin crosses 3 px right | 01 06 09 | side_marks, voids_toggle |
| N2 | pin crosses drawn for hidden layers | 02 03 04 05 06 07 08 10 | side_marks |
| N3 | scale bar 6 mm long, labelled 5 mm | 01 02 03 04 05 06 07 08 09 10 | scale_bar, voids_toggle |
| N4 | side label gives the full y intervals | 08 | side_marks |
| N5 | stack contact label 10 px higher | 01 08 09 10 | stack, voids_toggle |
| N6 | stack bar over the full interval | 08 | stack |
| N7 | z grid labels off by 10 | 01 02 03 04 05 06 07 08 09 10 | stack, voids_toggle |
| N8 | table thickness column shows y_to | 01 02 03 04 05 06 07 08 09 10 | table, voids_toggle |
| N9 | contact list width halved | 01 02 03 04 05 06 07 08 09 10 | lists, voids_toggle |
| N10 | bearing list length + 1 mm | 01 02 03 04 05 06 07 08 09 10 | lists, voids_toggle |
| N11 | spec badge without 'not validated' | 09 10 | lists |
| N12 | y faces drawn for every part | 07 | (pixel, order or label checks) |
| N13 | ruler ticks 0.5 mm off their labels | 01 02 03 04 05 06 07 08 09 10 | stack, voids_toggle |
| N14 | contact marker grey (muted) instead of red | 01 08 09 10 | side_marks, voids_toggle |
| N15 | table swatch shows the next layer's colour | 01 02 03 04 05 06 07 08 09 10 | colour, colour_every_layer, voids_toggle |
| N16 | pins drawn in the next layer's colour (side) | 01 09 | colour_every_layer |
| N17 | row tooltip without provenance | 01 02 03 04 05 06 07 08 09 10 | table, voids_toggle |
| N18 | voids toggle ignored | 01 | voids_toggle |

34/34 caught

"voids_toggle" shows in many lists for a reason: step 01 repeats every statement check with voids hidden (`voids_off_statements`), so a broken statement also fails there. N12 and the M-mutations without a statement check fail on the faces, pixel, order, ruler or label checks of their step.

## Acceptance

| Line | Verdict | Number | Command |
|---|---|---|---|
| Each trigger-group part shows its stack along y: nut, sear centre plate and two cheeks, the two trigger halves, inserts, dowels and pins, with thickness and y-range | **PASS** | CAD 27 layers, spec 16, each painted on both canvases. Thickness: every non-void layer has its own label equal to y_to − y_from from the JSON, in or next to its box (CAD 24/24 in step 01, spec 16/16 in step 09; 0 sent to the table). y range: the ruler holds exactly the JSON boundaries (19 CAD, 21 spec), its ticks sit at X(y), and every table row equals the JSON. | `python px2_twin/web/checks/latch_layers_checks.py` steps 01, 09 → `docs/show/checks/vis07_layer_checks.json`, `vis07_01_…`, `vis07_09_…`; mutations C3, C8, C10, M6, M11, N8, N13 |
| A layer can be isolated or hidden; the side view makes clear which layer carries which contact | **PASS** | Solo (steps 02–05), hide (06, 07, 08, 10) and the voids toggle (01): pixel probes on both canvases, the table's show box and grey state. Each contact: the marker sits on the visible pair's point (3 px core 100 % marker colour), the first line gives the visible y intervals, width and gap, and the second line names exactly the visible carrier layers. The toggle diff shows nothing else drawn. Which shape is which row: the swatch colour equals the drawn colour for all 40 non-void layers. | same script, steps 01–10; mutations C2, C9, N1, N2, N4, N14–N16, N18 |
| Geometry and y-ranges come from the spec and the CAD envelope export, not drawn by hand | **PASS** | Unchanged since audit #1, where the auditor checked it independently; the committed JSON equals a fresh build. The checks build every expected value from that JSON. | `python -m px2_twin.web.latch_layers --check` → up to date; tests `test_committed_json_is_a_fresh_build`, `test_every_y_face_…`, `test_band_outlines_…`, `test_spec_plates_reproduce_the_spec_profiles` |
| SUP 02:00: per-face outlines of the merged CAD-02 snapshot; each trigger half shows the upper lobe at y ±5.25 (lowest z −17.67) and the full part at y 0 (tip z −42.94) | **PASS** | TriggerLeft-1: lobe y 3.75..5.25 from face y 5.25, z min −17.6706; full y 0..3.75 from face y 0, z min −42.9348. TriggerRight-1: −17.6705 / −42.9348. Each is checked painted alone with every other layer blank. In step 07 the dashed y faces lie on the 20 face rings of the two halves and nowhere else. | test `test_trigger_halves_are_drawn_from_two_faces_sup_check_case[...]`; steps 02–05, 07; mutation N12 |
| Output 2: the same information in the 3D viewer when VIS-03 exists | **not started** | VIS-03 is not merged. The JSON carries rings and a y band per layer, which is what an extrusion needs. SUP's 05:05 line put this half on VIS-05. | — |

## Assumptions

All data assumptions are unchanged from audit #1, where the auditor agreed with each:
- Spec dowels and lock pin centred on y 0 (`assumed`: the spec gives lengths only).
- Spec pivot pins span y −10.50..+15.40, the CAD screw's range (`assumed`: the spec gives no pin length; asked of TRIG).
- Spec trigger blade insert 6.50 wide, the spec minimum.
- Spec trigger lobe band = generated trigger outline ∩ CAD lobe face y 5.25 (`derived`).
- CAD counterbore depth from the floor face to the outer face of its band (`derived`), equal to the M3x6 / M3x4 head ranges.
- Red contact marker at gap ≤ 0.25 mm: a display threshold, not a check; the gap is always printed.

New render-check constants. Each is chosen from the geometry of what is drawn, not from a measured pass margin:
- Marker: core r ≤ 3 px must be 100 % marker colour (the fill is opaque to r 4.25 px, where the 1.5 px ink ring starts). The ring 8.5–16 px must hold 0 marker pixels. Labels must lie within 16 px (drawn 9 px right of or left of the marker; measured 5.3–13.0 px).
- Toggle diff zones: marker r 7.5 px (5 + 0.75 stroke + AA), cross plus 5.1 × 1.6 px (4 px arms, 1 px line), label box + 5 px (the background rectangles extend 2–4 px past the text box).
- Colour match: sum |ΔRGB| ≤ 40 with alpha ≥ 250 for opaque marks; ≤ 40 for swatch against canvas (measured max 5; the closest pair of layer colours differs by far more).
- Thickness label within 8 px of its box (the page's outside slots are 2–7 px away).
- Faces ≥ 20 % and voids ≥ 10 % presence floors: half and a third of what a drawn dash or hatch gives (40 % and about 30 % nominal; measured 100 % with the 2 px dilation, and 39–47 %). A face or void not drawn gives 0.
- Scale bar: the ink run must end in the pixel holding 14 + 5k. This replaces a 1.0 px tolerance I first wrote, which step 10 met at exactly 1.0 (59 against 59.98).

## Alternatives considered

- Marker position: a 5 × 5 patch colour at the point (the auditor's suggestion) against a full read-back of the canvas with a contacts-on/off difference (chosen, with the patch test kept as the core-colour test). The difference also catches a mark drawn where none belongs (N2, a cross for a hidden pin), which a probe at the expected points cannot see.
- Carrier line: substring match (as step 08 did for the width) against exact text from the JSON (chosen). C9 adds names to an otherwise right line, so only exact equality catches it in every case.
- Colour identity: free regions in the full view only (10 of 27 CAD layers reachable) against each layer solo'd through the page API (chosen, 40/40 non-void layers; adds about 20 s per run).
- The reference image for toggle diffs: compare with a tolerance against cycling the toggle once first (chosen). A tolerance would have to be set from the observed GPU/CPU difference, and it would hide one-pixel shifts.

## What I did not do or check

- The 3D-viewer half of the task (needs VIS-03, now on VIS-05).
- The layers are static (CAD saved pose, spec latched pose); they do not follow the cycle timeline (the latch simulator's nut is not NutV2; audit #1).
- Side draw order (near layers on top) is tested from the order recorded inside the draw loop, not from pixels. The fills are translucent (alpha 0.22 to 0.55), and inferring the order from blended colours would need the page's compositing rules repeated in Python. M3 and the auditor's C6 are caught by the recorded order.
- The selection outline (step 07) is tested through `state.sel`, not pixels.
- The two TriggerLeft/Right y-0 bands have identical x–z outlines; on the side view they are told apart only by draw order. Their colour identity is checked one at a time (solo).
- Headless Edge at 1600 × 1000, dark theme, deviceScaleFactor 1 only. The read-back code scales by device pixels per CSS pixel but has not been run at another scale. Tooltips are checked as DOM `title` text, not rendered.
- The mutation runner rewrites `latch_layers.js` in place and restores it. It was run on WINDER only. An earlier run, stopped after 8 of 30 mutations so that the final checks could be run in one pass, was restored with `git checkout` of that file.
- The mutation folders from earlier sessions under `scratch/vis07_mutations/` (git-ignored run output) were cleared before this run.
- The cross printed over the carrier line in step 01 (see "Noticed" above): not fixed, request VIS-1796135544.

## For the next lane

- Data: `px2_twin/web/data/latch_layers.json`, format unchanged (`views.{cad,spec}.layers[]` with rings in (x, z) B and `y_from`/`y_to`; `contacts[]` per pair; `contact_summary[]`).
- `px2_twin/web/checks/latch_layers_expect.py` states, from the JSON alone, what the layer view must show for any visible set: the contacts with both label lines, marker point, stack label and y intervals (`contacts`); pin crosses (`bearing_centres`); thickness, ruler values, z grid; table rows; list items. Its number formats follow JavaScript `toFixed`. VIS-05 can reuse it to check the 3D layer view against the same statements.
- Page API (`window.__latchLayers`): unchanged. The checks take the canvas as drawn with `toDataURL`, not through the page's probes, for every new check.
- Any check that compares two renders of a canvas in headless Chrome or Edge must cycle a re-render once before taking the reference image (GPU-to-CPU raster switch after `getImageData`; see `toggle_diff()`).
- Headless Edge on these PCs: start it with `--inprivate --disable-sync --disable-extensions` (`ISOLATE` in `latch_layers_checks.py`).
- No package installed. The checks newly import Pillow (pinned in `ops/run/requirements.lock.txt`, 13.0.0) and shapely (`pyproject.toml`).

## Last checks before submit (rework 3)

All on WINDER, after the merge of `origin/main` (408f97e), on the committed checks (2bac645 behaviour; 8802253 changes only their docstring):

- `python -m px2_twin.web.latch_layers --check` → "latch_layers.json is up to date".
- `python px2_twin/web/checks/latch_layers_checks.py` (default run, waits for the twin run before step 11) → **11/11 PASS**, exit 0, 65 s. Screenshots and `vis07_layer_checks.json` in `docs/show/checks/`. All 12 files changed in bytes, but not in the layer view. In steps 01–10 the layer card (page y 150–985, x 295–1585) is pixel-identical to the archived screenshots: 0 pixels differ. The differences are in the header, which now carries VIS-01's "2D panels | 3D view" switch from main (15 441 px), plus the run status from step 06, and in the left sidebar from step 06, which the twin run had filled by then in this run (44 692 px). Step 11 is the Motion view, where 1 698 px of the 2D latch panel differ. The previous files are in `docs/show/checks/_archive/vis07_audit3/`. Page transform against frame B: 0.000 px on both canvases in every step.
- `python px2_twin/web/checks/latch_layers_mutations.py` → **34/34 caught**, exit 0, 44 min. `latch_layers.js` restored, working tree clean afterwards.
- `python -m pytest -q -p no:cacheprovider px2_twin/web/test_latch_layers.py` → 17 passed (14 + 3 new: the expectation builder at data level), 72 s.
- Full suite `python -m pytest -q -p no:cacheprovider` → exit 0. The progress lines show **448 tests**, all `.`, no F, E or s. The summary line is not printed in this configuration, as before. Run time 33 min (15:32–16:05) with the other lanes running; one pytest at a time, no sweep.
- Diff since audit #3 (3388fae): `panels/`, `data/` and the existing tests are unchanged. The checks keep every earlier condition and only add to it. No threshold, tolerance or existing test was changed. No package was installed. Every commit of this rework has author and committer px2-winder@users.noreply.github.com.
- The wip note of this rework is moved to `ops/reports/_archive/VIS-07.wip_rework3_2026-12-01.md`.
