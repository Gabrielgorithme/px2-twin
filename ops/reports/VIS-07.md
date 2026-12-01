# VIS-07 Show the layers of the 2.5D trigger parts
Branch `task/VIS-07`, 2026-12-01, lane VIS on WINDER. Rework after audit #1 (`ops/audits/VIS-07.1.md`): two rework commits (8b14ba1, bd3b1a9) on top of the audited bb3a4f3, two merges of `origin/main` (the second clean, 229 commits), plus this report. Second rework after audit #2 (`ops/audits/VIS-07.2.md`, against 7fc8a24): one commit after a clean merge of `origin/main` (99db90f); the view itself is unchanged apart from one number format.

### Audit #2 findings, answered

| # | Finding | Fix | Evidence |
|---|---|---|---|
| 1 | Side view orientation untested: probes were placed with the page's own transform (`st.sideXf`), so an x mirror (A1) or z flip (A5) passed 11/11 | The checks now place every probe themselves. `expected_xf()` in `latch_layers_checks.py` computes the model→pixel map in Python from frame B and the JSON. Side view: seen from −y, so screen x = w/2 + (x − cx)·k (rises with B x) and screen y = h/2 − (z − cz)·k (falls with B z). k and the centre are fitted to the visible layers' x/z extent from the JSON. Stack view: seen from +x, so screen x rises with B y and screen y falls with B z. The page reads the canvas back at those pixels through a new `probePx()`. It supplies only the canvas size and the ruler height, which depends on text measurement. A second check compares the page's own transform with this one at every drawn probe, with a 1 px tolerance; on the unmodified view the difference is 0.000 px on both canvases in every step. | New mutations M9 (the auditor's A1, x mirror) and M10 (A5, z flip) → steps 01–07, 09 and 10 FAIL in both |
| 2 | "Every y boundary labelled" was checked against the page's own `stackRuler` list | `ruler_complete()` now takes the expected boundaries from the JSON `y_from`/`y_to` of the visible layers. It accepts only labels drawn in the ruler zone under the stack (below `h − padB`), and it also requires each ruler row to read in increasing y from left to right. CAD: 19 boundaries, spec: 21, none missing, none out of order. | New mutation M11 (A4, ruler drops its first boundary −10.50) → steps 01 and 09 FAIL |
| out of scope 1 | "radial clearance -0.000 mm" | A value under 0.0005 in magnitude is printed as 0.000 | `vis07_09_spec_all_layers.png` (bearing list) |

## Result

The latch card of the 2D app has a **Motion | Layers** toggle. Layers zooms the card over the panel grid and shows, for a chosen source (CAD as built, or the v3 spec badged "NOT BUILT · not validated"):

- a **side view** in frame B **seen from −y** (RightCam side): +x forward to the right, z up, near (−y) layers drawn on top. Each contact has a marker that names the carrying layers and the y width they carry;
- a **stack view** seen from the front (+x): y to the right, z up. Each layer is drawn as its y band × z extent with its thickness. A y ruler labels every layer boundary, and a red bar spans the y width that carries each contact;
- a table with one row per layer: show/hide, **solo**, kind, y from/to, thickness, z min/max, area, provenance. Below it, lists of which layer carries which contact and of each pin's bearing length per layer.

The data is unchanged since audit #1: `px2_twin/web/data/latch_layers.json` is built by `python -m px2_twin.web.latch_layers` from the CAD-02 snapshot per-face outlines, the envelope export and the v3 spec. The auditor confirmed it from an independent export. CAD: 27 layers, 14/14 y faces. Spec: 16 layers. Contacts (all `derived` geometry, nothing simulated):

| View | Contact | Carried by | y width | Least gap |
|---|---|---|---|---|
| CAD | nut–sear, B(−190.21, 16.94) | NutV2 y ±3.40 × Sear y ±5.25 | 6.80 mm | 0.000 (overlap 0.001 mm², 0.014 mm deep) |
| CAD | sear–trigger, B(−206.95, 8.11) | Sear ±5.25 × both bands of both halves | 10.50 mm | 0.042 mm |
| spec | nut–sear | nut catch insert ±3.30 × sear nose dowel | 6.60 mm | 0.000 |
| spec | sear–trigger | sear tail dowel ±3.00 × trigger blade insert | 6.00 mm | 0.000 |

### Audit #1 findings, answered

| # | Finding | Fix | Evidence |
|---|---|---|---|
| 1 | Test fails on MSI: `websocket-client` not declared; the test hid the import error behind `FileNotFoundError` | Dependency removed: `px2_twin/web/checks/cdp_ws.py` is a standard-library WebSocket client (RFC 6455, client side). The test now asserts the return code first and prints the script's stdout and stderr. No package added. | `grep -rn "import websocket" px2_twin` → nothing; `python -m pytest -q px2_twin/web/test_latch_layers.py` → 14 passed |
| 2 | Render checks read a state variable, not what is drawn | Every step now reads the canvas pixels back through `window.__latchLayers.probe` (5×5 px patch, painted fraction and RGBA). On both canvases, points inside a drawn layer must be painted (median ≥ 0.90; ≥ 0.10 for hatched voids). Points inside a hidden layer and outside every visible one must be blank (≤ 2/25 px), away from grid lines, labels and markers. The shapes are built from the JSON in Python with shapely. Draw order, label text and label boxes are recorded inside the draw calls. | Mutation runner `python px2_twin/web/checks/latch_layers_mutations.py` → **8/8 mutations caught** at the time (11/11 now, table below), including the auditor's exact mutation |
| 3 | Caption "from +y" contradicts a picture with +x to the right | The view is now captioned **seen from −y (RightCam side)**, and the −y (near) layers are drawn last. Mirroring x instead was rejected because every other 2D panel has +x to the right. Step 01 checks the recorded draw order (y-centre non-increasing) and the caption. | `vis07_01_cad_all_layers.png`; mutation M3 (+y on top) → step 01 FAIL |
| 4 | With carriers hidden, the marker and bar stated the full 10.50 mm | The marker, its label and the stack bar now use only the **visible** carrier pairs, with each pair's own `contacts[].y_intervals`. They show "3.75 of 10.50 mm; other carriers hidden" and the least gap of the visible pairs. The bar covers y 0..3.75 only. | Step 08 (Sear + TriggerLeft y 0 band only): side label "y +0.00..+3.75 (3.75 of 10.50 mm …)". The stack bar is red at y +1.9 (RGBA ≈ 255,107,107) and not red at y −2.6. `vis07_08_cad_partial_carriers.png`. Mutation M4 → step 08 FAIL |
| 5 | Spec stack ruler unreadable: 12 labels in ≈170 px, 4 fixed rows; thickness labels overprinted | The ruler now has one label per boundary, dealt into as many rows as needed, pushed apart and joined to each tick by a leader (2 rows for CAD's 19 boundaries and for the spec's 21). Thickness labels go to the first free slot: inside the box, then centred, then just outside with a colour tab. Contact labels and bars count as obstacles. A label goes to the table only if no slot is free: **0** of 16 spec layers in the default view. Steps 01, 08 and 09 fail on any two labels overlapping by more than 1 px, and on any label leaving its canvas (side or stack). | `vis07_09_spec_all_layers.png`; mutations M6 (old fixed 2-row ruler), M7 (thickness labels ignore others) → FAIL |
| out of scope 1 | Card head showed the Motion status text in Layers mode | Hidden in Layers mode (`#latch-info`, CSS); step 11 checks it is back in Motion | `vis07_11_motion_mode_2d_app.png` |
| out of scope 4 | M3x35 screws measure 23.0 mm under the head | Not mine: request **CAD-1796118163** | — |

Mutation runs, after the audit #2 rework (each run breaks one line of `panels/latch_layers.js`, runs the 11 render steps, then restores the file). `python px2_twin/web/checks/latch_layers_mutations.py` → **11/11 caught**; M1–M8 fail the same steps as before the rework:

| Mutation | Steps that FAIL |
|---|---|
| M1 side view draws every layer whatever is hidden (audit's mutation) | 02 03 04 05 06 07 10 |
| M2 solo ignored (audit's control) | 02 03 04 05 |
| M3 +y layers on top (old order) | 01 |
| M4 contact uses the full y interval (old behaviour) | 08 |
| M5 stack view draws every layer | 02 03 04 05 07 10 |
| M6 ruler as 2 fixed staggered rows | 01 09 10 |
| M7 thickness labels ignore other labels | 01 08 09 |
| M8 side label allowed past the left edge (bug found during this rework) | 08 |
| M9 side view x mirrored (audit #2 A1) | 01 02 03 04 05 06 07 09 10 |
| M10 side view z flipped (audit #2 A5) | 01 02 03 04 05 06 07 09 10 |
| M11 ruler drops its first y boundary (audit #2 A4) | 01 09 |

**Noticed and fixed during the rework.** Headless Edge stalled intermittently on WINDER. Clicks timed out at 5 s each and screenshots waited 20–300 s; the first submission's run also slowed after 14 s. Cause, found with `document.visibilityState` and the DevTools target list: a fresh `--user-data-dir` profile signs in to the PC's Edge account by itself and syncs that account's extensions. About 15 s in, one extension opened a sign-in tab, and the app tab went `hidden` and stopped rendering. That also meant a copy of the user's browser profile data was being synced into `scratch/` (git-ignored, never committed). Fix: the check runs Edge with `--inprivate --disable-sync --disable-extensions …`. `shot()` fails at once if the page is not visible. The throw-away profile is removed after each run. Logged as an event for the other lanes. With the fix, the 11 steps run in 25 s in quick mode (pytest), against several minutes or a timeout before.

## Acceptance

| Line | Verdict | Number | Command |
|---|---|---|---|
| Each trigger-group part shows its stack along y: nut, sear centre plate and two cheeks, the two trigger halves, inserts, dowels and pins, with thickness and y-range | **PASS** | CAD 27 layers, spec 16 layers, each painted on both canvases (pixel probes: 1806 CAD / 960 spec "drawn" probes, no failure). All 19 (CAD) and 21 (spec) y boundaries, taken from the JSON, are labelled on the ruler in y order, and every spec layer's thickness is on the stack view (0 relegated to the table). No label overprinted or outside its canvas. The sear cheeks, inserts and dowels exist only in the spec (the CAD sear is one 10.5 mm plate), and the view's notes say so. | `python px2_twin/web/checks/latch_layers_checks.py` steps 01, 09 → `docs/show/checks/vis07_layer_checks.json`; `vis07_01_…`, `vis07_09_…` |
| A layer can be isolated or hidden; the side view makes clear which layer carries which contact | **PASS** | Solo, steps 02–05: on both canvases the isolated layer is painted and the other 26 are blank (1039–1788 blank probes per step). Hide Sear-1, step 06: sear blank and both its contacts gone. Hide trigger and pins in the spec, step 10. Partial carriers, step 08: the label gives the visible pair's 3.75 of 10.50 mm. Side view seen from −y with the near layers on top. Probe pixels are computed from frame B, not by the page, so a mirrored or flipped view fails. 11/11 mutations caught. | same script; `python px2_twin/web/checks/latch_layers_mutations.py`; pytest `test_layer_view_in_headless_browser` |
| Geometry and y-ranges come from the spec and the CAD envelope export, not drawn by hand | **PASS** | Unchanged since audit #1, where the auditor checked it independently. The committed JSON equals a fresh build. | `python -m px2_twin.web.latch_layers --check` → up to date; tests `test_committed_json_is_a_fresh_build`, `test_every_y_face_…`, `test_band_outlines_…`, `test_spec_plates_reproduce_the_spec_profiles` |
| SUP 02:00: per-face outlines of the merged CAD-02 snapshot; each trigger half shows the upper lobe at y ±5.25 (lowest z −17.67) and the full part at y 0 (tip z −42.94) | **PASS** | TriggerLeft-1: lobe y 3.75..5.25 from face y 5.25, z min −17.6706; full y 0..3.75 from face y 0, z min −42.9348. TriggerRight-1: −17.6705 / −42.9348. Each is now checked painted alone, with every other layer blank. | test `test_trigger_halves_are_drawn_from_two_faces_sup_check_case[...]`; steps 02–05, `vis07_02…05_solo_*.png` |
| Output 2: the same information in the 3D viewer when VIS-03 exists | **not started** | VIS-03 does not exist yet. The JSON carries rings and a y band per layer, which is what a 3D extrusion needs. | — |

Own file: `python -m pytest -q px2_twin/web/test_latch_layers.py` → 14 passed (headless Edge test included, about 30 s). Full suite: see the last section of this report.

## Assumptions

All unchanged from audit #1, where the auditor agreed with each:
- Spec dowels and lock pin centred on y 0 (`assumed`: the spec gives lengths only).
- Spec pivot pins span y −10.50..+15.40, the CAD screw's range (`assumed`: the spec gives no pin length; asked of TRIG).
- Spec trigger blade insert 6.50 wide, the spec minimum.
- Spec trigger lobe band = generated trigger outline ∩ CAD lobe face y 5.25 (`derived`).
- CAD counterbore depth from the floor face to the outer face of its band (`derived`), equal to the M3x6 / M3x4 head ranges.
- Red contact marker at gap ≤ 0.25 mm: a display threshold, not a check; the gap is always printed.

Render-check constants, mine, chosen to separate "painted" from "blank" and not tuned to a pass: probe patch 5×5 px, blank ≤ 2/25 px painted, drawn median ≥ 0.90 (voids ≥ 0.10, sub-5-px inserts ≥ 0.40 at one inner point), probes kept 4 px inside regions and 4 px off grid lines. Every mutation fails by a wide margin. Under M1, for example, hidden layers read fully painted, not borderline.

## Alternatives considered

- Finding 3: caption "from −y" with the −y layers on top (chosen), against mirroring x so that the caption "from +y" holds. Mirroring would make this the only panel with +x to the left, next to a Motion view of the same parts with +x to the right.
- Finding 2: reading canvas pixels (chosen), against recording draw calls only. A draw-call log is again a state variable the drawing code could fill without drawing, which is the auditor's objection. Draw calls are still recorded for order and labels, as a second line.
- Stall: waiting for the twin run, forcing frames (perpetual `requestAnimationFrame`), `--disable-gpu`, CPU-backed canvases and occlusion flags were each tried, and each still stalled about 20 s in. The visibility probe found the real cause, and the isolation flags fix it. None of those first attempts is kept.

## What I did not do or check

- The 3D-viewer half of the task (needs VIS-03).
- The layers are static (CAD saved pose, spec latched pose); they do not follow the cycle timeline (reason in audit #1: the latch simulator's nut is not NutV2).
- The pixel probes check presence and absence of paint per layer region, not the colour of each layer. Two layers with identical x–z outlines (TriggerLeft/Right bands) are told apart only on the stack canvas.
- Headless Edge at 1600 × 1000 only, dark theme only, no headed browser. Tooltips (full provenance text) cannot be screenshotted.
- The step-06 "sear hidden" probe set is small (19 blank probes): most of the sear lies under the nut, trigger or pins in both views. It still catches M1.
- The frame-B mapping in the checks repeats the layout margins of the two canvases (side: 2 mm and 20 px; stack: 1 mm and 3 mm, 34/10/22 px) and takes the stack ruler height from the page. A layout change that moves those margins makes the checks fail until `expected_xf()` follows; it cannot make a wrong view pass. Not covered: the stack ruler height itself.
- The mutation runner was run on WINDER only; it rewrites `latch_layers.js` in place and restores it (working tree clean afterwards).
- The Edge account sign-in effect was seen on WINDER. I did not check whether the MSI's Edge does the same; the flags make it irrelevant.

## For the next lane

- Data: `px2_twin/web/data/latch_layers.json`, unchanged format (see audit #1 report): `views.{cad,spec}.layers[]` with rings in (x, z) B and `y_from`/`y_to`; `contacts[]` per pair; `contact_summary[]`.
- Page API: `window.__latchLayers` (`setMode`, `setSource`, `solo`, `hide`, `show`, `showAll`, `select`, `state`, `probe(canvas, points)` (model points, page transform), `probePx(canvas, cssPoints)` (pixels given by the caller), `canvasSize(canvas)`, `stackPadB()`, `scales()`, `theme()`). The render checks use `probePx` with their own frame-B mapping; keep the margins in `expected_xf()` in step with `renderSide`/`renderStack` if the layout changes; `state.text` holds every canvas label as drawn, with its box.
- Anyone driving headless Edge on these PCs: start it with `--inprivate --disable-sync --disable-extensions` (see `ISOLATE` in `px2_twin/web/checks/latch_layers_checks.py`). Without these flags the page may go hidden about 15 s in. `checks/cdp_ws.py` is a dependency-free DevTools WebSocket client that can be reused.
- No package installed or required.

## Last checks before submit (audit #2 rework, after merging `origin/main` at 99db90f, commit 9900619)

- `python -m px2_twin.web.latch_layers --check` → up to date.
- `python px2_twin/web/checks/latch_layers_checks.py` → 11/11 PASS, exit 0; screenshots in `docs/show/checks/` regenerated (four PNGs changed; their previous versions are in `docs/show/checks/_archive/vis07_audit2/`). The page's transform agrees with the frame-B mapping to 0.000 px on both canvases in every step.
- `python px2_twin/web/checks/latch_layers_mutations.py` → **11/11 caught** (table above), about 7 min; `latch_layers.js` restored, working tree clean.
- `python -m pytest -q -p no:cacheprovider px2_twin/web/test_latch_layers.py` → 14 passed.
- Full suite `python -m pytest -q -p no:cacheprovider` → exit 0, 379 tests, no F or E in the progress lines (the summary line is not printed in this configuration; count from the progress dots, 5 × 72 + 19), about 30 min on a loaded WINDER. One pytest at a time, no sweep.
- No package installed. Commits carry only px2-winder@users.noreply.github.com.
