# VIS-07 Show the layers of the 2.5D trigger parts
Branch `task/VIS-07`, 3 commits on top of `origin/main` (plus one merge of `origin/main`), 2026-12-01. Lane VIS on WINDER.

## Result

The latch card of the 2D app has a **Motion | Layers** toggle. Layers zooms the card over the panel grid and shows, for a chosen source:

- a side view (x, z, frame B, seen from +y, +y layers on top) of every visible layer's outline, with contact markers that name the carrying layers and their y width;
- a stack view (y horizontal, z vertical, y scale stretched) where each layer is its y band × z extent, labelled with its thickness, with every layer boundary on a y ruler and a red bar across the y width that carries each contact;
- a table: one row per layer with show/hide checkbox, **solo** (isolate) button, kind, y from, y to, thickness, z min/max, area and provenance (source key in the tooltip);
- lists: which layer carries which contact, each pivot or screw's bearing length in each layer, local cuts without a y face, notes.

Two sources, both built from files by `python -m px2_twin.web.latch_layers` into `px2_twin/web/data/latch_layers.json` (713 kB):

| Source | Layers | From |
|---|---|---|
| **CAD as built** (saved Load pose, not a solved latched pose) | NutV2-1 y ±3.40 (6.80) with the head slot \|y\| < 1.50 as a void; Sear-1 y ±5.25 (10.50, one plate); TriggerLeft-1 y 0..3.75 from the **y 0 face** (z min **−42.93**) and 3.75..5.25 from the **y 5.25 face** (z min **−17.67**); TriggerRight-1 the same mirrored, plus two counterbore voids (y −5.25..−2.25, −3.75..−0.75); pins: the three M3x35 pivot screws and the M3x6 / M3x4 screws joining the halves, each in its y sections (thread r 1.35, shank r 1.45, head r 2.75). 27 layers; all 14 y faces of the four latch parts also drawable (dashed). | CAD-02 merged snapshot `2026-12-01_asbuilt.json` (`latch_polygons.parts.*.layers` and `.stack.bands`), envelope export `2026-11-30_trigger_zone_envelope.json` (`neighbours[].side_faces_B`) |
| **v3 spec** (not built, badged "NOT BUILT · not validated"; latched pose) | Nut 7075 y ±3.30 + SK5 catch insert ±3.30; sear centre plate ±3.45, two cheeks \|y\| 3.55..5.30, nose dowel Ø3×10, tail dowel Ø2×6, lock pin Ø1.5×10.6; trigger halves (0..3.75 whole outline, 3.75..5.25 lobe) + SK5 blade insert ±3.25; three Ø3 pivot pins. 16 layers | `trigger_v3_spec_B.json`: per-plate polygons regenerated with `trigger_v3` internals and the spec parameters (their union reproduces the spec profiles, mean deviation < 0.003 mm), y ranges parsed from the `handoff` text |

Contacts, found from the outlines (nearest approach of every y-overlapping layer pair of two parts, minus voids at the point), all `derived`:

| View | Contact | Carried by | y width | Least gap |
|---|---|---|---|---|
| CAD | nut–sear, B(−190.21, 16.94) | NutV2 y ±3.40 × Sear y ±5.25 | **6.80 mm** | 0.000; outlines overlap 0.001 mm², 0.014 mm deep |
| CAD | sear–trigger, B(−206.95, 8.11) | Sear ±5.25 × both bands of both trigger halves | **10.50 mm** | 0.042 mm |
| spec | nut–sear, B(−192.04, 13.69) | nut catch insert ±3.30 × sear nose dowel ±5.00 | **6.60 mm** | 0.000 (spec point (−192.072, 13.692)) |
| spec | sear–trigger, B(−198.97, −0.14) | sear tail dowel ±3.00 × trigger blade insert ±3.25 | **6.00 mm** | 0.000 (spec point (−198.971, −0.144)) |

**Noticed and reported (not mine to fix):**
1. CAD snapshot `nut_sear_contact.min_gap_mm_in_saved_pose = 0.0949` is not the least distance: sear vertex B(−190.2231, 16.9307) is **0.0140 mm inside** the NutV2 top line in the saved pose (exact arithmetic on the snapshot's own segments). Request CAD-1796096124.
2. In the CAD the pivots are M3x35 screws whose thread (r 1.35, 0.15 radial clearance) sits under part of each bore: NutV2 0.90 mm (y −3.40..−2.50), Sear-1 2.75 mm, TriggerRight-1 2.75 mm. Shown in the bearings list; in the same request. The v3 spec replaces them with Ø3 h6 pins.
3. Spec text inconsistencies: sear centre "7.0 (y ±3.45)" is 6.90; generator docstring cheeks ±3.5..5.25 vs handoff 3.55..5.30; v3 nut 6.6 vs NutV2 6.8 with a 3.0 slot that the spec does not mention; pin length not given; dowel y positions not given. Flagged ⚠ in the view, request TRIG-1796096128.

## Acceptance

| Line | Verdict | Number | Command |
|---|---|---|---|
| Each trigger-group part shows its stack along y: nut, sear centre plate and two cheeks, the two trigger halves, inserts, dowels and pins, with thickness and y-range | **PASS** | CAD 27 layers, spec 16 layers, each with y from/to and thickness in the table and the stack view. Sear cheeks, inserts and dowels exist only in the spec (the CAD sear is one 10.5 plate); the view says so in its notes | `python -m pytest -q px2_twin/web/test_latch_layers.py`; `docs/show/checks/vis07_01_cad_all_layers.png`, `vis07_08_spec_all_layers.png`, `vis07_09_spec_sear_and_nut.png` |
| A layer can be isolated or hidden; the side view makes clear which layer carries which contact | **PASS** | real-click checks: solo → only that layer drawn in both views (steps 02–05); hide Sear-1 → not drawn and both its contacts disappear (06); contact labels on the side view name the carrying layers and the y width (01, 08) | `python px2_twin/web/checks/latch_layers_checks.py` → 10/10 PASS, `docs/show/checks/vis07_layer_checks.json`; pytest `test_layer_view_in_headless_browser` |
| Geometry and y-ranges come from the spec and the CAD envelope export, not drawn by hand | **PASS** | committed JSON equals a fresh build; every CAD y face exported (14/14) with drawn area within max(0.05 mm², 0.2 %) of the exact SolidWorks face area (worst −0.053 on the 119.1 mm² blade flat); band y ranges equal `stack.bands`; spec plate union equals the spec profiles to < 0.003 mm mean deviation | `python -m px2_twin.web.latch_layers --check`; tests `test_committed_json_is_a_fresh_build`, `test_every_y_face_…`, `test_band_outlines_…`, `test_spec_plates_reproduce_the_spec_profiles` |
| SUP 02:00: outlines from the per-face outlines of the merged CAD-02 snapshot; each trigger half shows the upper lobe at y ±5.25 (lowest z −17.67) and the full part at y 0 (tip z −42.94) | **PASS** | TriggerLeft-1 lobe y 3.75..5.25 from face y 5.25, z min −17.6706; full y 0..3.75 from face y 0, z min −42.9348; TriggerRight-1 −17.6705 / −42.9348 | test `test_trigger_halves_are_drawn_from_two_faces_sup_check_case[...]`; `vis07_02…05_solo_*.png` |
| Output 2: the same information in the 3D viewer when VIS-03 exists | **not started** | VIS-03 does not exist yet (VIS-01 is in audit). The JSON carries rings + y band per layer, which is what an extrusion in the 3D viewer needs | — |

Full suite after merging `origin/main`: `python -m pytest -q` → 187 passed, 0 failed, exit 0 (WINDER, 2026-12-01). Own file: `python -m pytest -q px2_twin/web/test_latch_layers.py` → 14 passed (headless Edge test included).

## Assumptions

- Spec dowels and lock pin centred on y 0 (`assumed`: the spec gives lengths only).
- Spec pivot pins span y −10.50..+15.40, the CAD M3x35 screw's range (`assumed`: the spec gives no pin length).
- Spec trigger blade insert 6.50 wide, the spec minimum ("≥ 6.5").
- Spec trigger lobe band = generated trigger outline ∩ CAD lobe face y 5.25 (`derived`: the spec keeps the 5.25/3.75 step without redrawing it).
- CAD counterbore depth = from the floor face to the outer face of the band holding its centre (`derived`); matches the M3x6/M3x4 head y ranges exactly.
- Contact threshold for the red marker: gap ≤ 0.25 mm. A display choice, not a check; the gap is always printed.
- Arcs tessellated at 1.5° (chord error < 0.001 mm at R 10).

## Alternatives considered

None needed: no check failed. Layout choice: the layer view zooms the latch card over the grid instead of adding a seventh card, to keep the 2D grid and `index.html` unchanged (VIS-01 rewrites `index.html`; this branch touches only two lines of `app.js`).

## What I did not do or check

- The 3D-viewer half of the task (needs VIS-03).
- The layers are static (CAD saved pose, spec latched pose). They do not follow the cycle timeline: the latch simulator's nut is not NutV2 (CAD-02 finding 5), so rotating CAD layers by sim angles would mix two geometries.
- Rounded blade surfaces (VarFillet1, Fillet7, chamfers) are not in the snapshot; the y 0 band is the mid-plane section. The 3.75 blade flat (119.1 mm²) is visible with "every y face".
- The trigger spot face and the sear blind hole have no y face; listed with y band and position, not drawn.
- Neighbours (mid plates, spring support) are not in the layer view, so the P2/P3 plate reliefs of the handoff cannot be judged here.
- Browser path verified with headless Edge only (no headed browser). In Motion mode the latch card title is truncated by the toggle at 1600 px.

## For the next lane

- Data: `px2_twin/web/data/latch_layers.json`, `views.{cad,spec}.layers[]`: `id, part, group, kind (plate|void|pin|insert|dowel), y_from, y_to, thickness, rings[{outer, holes}] in (x, z) B, extent, source, provenance`; `contacts[]`, `contact_summary[]`. Rebuild with `python -m px2_twin.web.latch_layers` after any change to the snapshot, envelope or spec; a test fails if it is stale.
- VIS-03: extrude each ring between `y_from` and `y_to` for the 3D layer view.
- Page API for checks: `window.__latchLayers` (`setMode`, `setSource`, `solo`, `hide`, `show`, `showAll`, `select`, `state`); URL `/?latch=layers&src=spec&solo=<id>`.
- No package installed.
