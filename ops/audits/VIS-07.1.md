# Audit VIS-07 #1 — REWORK

Branch `task/VIS-07`, commit `bb3a4f3`, base `4c79128`, 2026-12-01. Auditor AUD-M on the MSI.

Five findings. The data behind the view is right: I recomputed it from the snapshot, from an independent triangle export and from the handoff numbers, and it holds. What sends it back is around the data: one of its tests fails on this PC, its render checks pass with isolation visibly broken, and three things the view says about the layers are wrong or unreadable.

All numbers below are geometry (CAD nominal or v3 spec), recomputed by me unless labelled otherwise. Nothing is simulated and nothing is measured.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Commands run from the clone root. My scripts and screenshots are in `C:\PX2work\run\AUD-M.scratch\vis07\` (`S` below). `websocket-client` is not installed on the MSI; I put a copy in `S\pkgs` with `pip install --target` and reached it through `PYTHONPATH` (`WS` below = `set PYTHONPATH=C:\PX2work\run\AUD-M.scratch\vis07\pkgs`). Nothing was installed in the venv. SolidWorks was not opened.

## What it has to do (A.1, my words)

The trigger group is a set of stacks along y, and a side outline of one face is not the part. The view must let Gabriel see, without opening the CAD:

- every layer of every part, with its y range and thickness, drawn from the face that is valid in that y range;
- which layers exist today in the CAD and which exist only in the v3 spec, without mixing them;
- one layer alone, or the stack without one layer;
- for each contact, which layers carry it and over what y width;
- no number or outline that was typed in by hand, and an assumption shown as an assumption.

It makes no part, so section E applies only as what the view lets one see.

## Assumptions: mine vs the builder's

Mine come from `2026-12-01_asbuilt.json` (`latch_polygons.parts.*.layers`, `.stack`), `2026-11-30_trigger_zone_envelope.json`, `2026-11-30_latch_parts_side_faces_B.json` and `docs/trigger_v2/04_handoff.md`, read before the builder's report.

| Subject | Mine | Builder | Result |
|---|---|---|---|
| CAD nut | y ±3.40 (6.80), slot \|y\| < 1.50 through the head | same, slot as a void | agrees |
| CAD sear | one plate y ±5.25 (10.50); no cheeks, inserts or dowels in the CAD | same, said in the view's notes | agrees |
| CAD trigger halves | y 0..±3.75 from the y 0 face (z min −42.93), ±3.75..±5.25 from the y ±5.25 face (z min −17.67); TriggerRight counterbores at y −2.25 and −0.75 | same; counterbore depth derived, equals the M3x6 / M3x4 head ranges | agrees |
| CAD pins | three M3x35 pivot screws, M3x6 and M3x4 joining the halves | same, sections from the envelope y faces | agrees |
| Spec nut | 6.6 (y ±3.30), SK5 insert 0.65 × 3.05 × 6.6 | same | agrees |
| Spec sear | centre "7.0 (y ±3.45)", which is 6.90; cheeks \|y\| 3.55..5.30; dowels Ø3×10, Ø2×6, Ø1.5×10.6, y position not given | drawn ±3.45, flagged ⚠ with the 0.10 difference, request to TRIG; dowels centred on y 0, labelled assumed | agrees, and correctly flagged |
| Spec trigger | today's halves with the 3.75 step, insert ≥ 6.5 wide on y 0 | same; lobe band = spec outline ∩ CAD lobe face, labelled derived; insert at the 6.5 minimum, labelled | agrees |
| Spec pivot pins | Ø3 h6, length not given | y −10.50..+15.40 copied from the CAD screw, labelled assumed | see out-of-scope note 3 |
| Contacts, spec | nut insert on the nose dowel, 6.6 wide; tail dowel on the trigger insert, 6.0 wide | same | agrees |
| View direction | x right, z up is the view from −y | caption says "from +y", +y drawn on top | **differs: finding 3** |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **A test of this branch fails on the MSI: `websocket-client` is not declared.** `px2_twin/web/checks/latch_layers_checks.py:26` imports `websocket`. It is not in `pyproject.toml`, not in `ops/run/requirements.lock.txt`, and `ops/run/requirements.extra.txt` does not exist. The report says "No package installed", so the package was already on Winder. On merge the suite goes red on this PC for every lane. The test also hides the cause: it reads the result file before it looks at the return code, so the message is `FileNotFoundError`, not the import error (`test_latch_layers.py:170`). | own file: 13 passed, 1 failed (`test_layer_view_in_headless_browser`). With the package supplied from `S\pkgs` the script gives 10/10 | `PY -m pytest -q px2_twin/web/test_latch_layers.py` ; `PY px2_twin/web/checks/latch_layers_checks.py` → `ModuleNotFoundError: No module named 'websocket'` |
| 2 | **The render checks do not look at what is drawn.** Steps 02 to 09 assert on `window.__latchLayers.state.drawnSide`, which `renderSide` fills from the visibility filter before it draws anything (`latch_layers.js:122`). I changed one line so that the side view draws every layer whatever is hidden or isolated (line 130, `[...vis]` → `[...v.layers]`). The picture is then wrong (screenshot `S\m2\vis07_02_solo_TriggerLeft-1_band1.png`: sear, nut, screws and the y 0 band all drawn under "solo") and the checks still report 10/10 PASS. The control mutation (solo ignored in `isVisible`) is caught: 02 to 05 FAIL. So "a layer can be isolated or hidden" is tested as a state variable, not as a view. The standard asks for tests that fail when the feature is broken. | broken drawing: 10/10 PASS. Broken filter: 4 FAIL | in a scratch copy (`git archive HEAD \| tar -x -C S\copy`): `sed -i 's\|const order = \[...vis\].sort((a, b) => a.y_from + a.y_to\|const order = [...v.layers].sort((a, b) => a.y_from + a.y_to\|' px2_twin/web/panels/latch_layers.js` then `WS` and `PY px2_twin/web/checks/latch_layers_checks.py --quick --out S\m2` |
| 3 | **The side view's caption contradicts its picture.** Caption: "Side view (x, z), frame B, from +y. Visible layers, +y on top" (`latch_layers.js:438`, draw order line 130). The picture has x forward to the right and z up. In frame B (right-handed, +y = LeftCam side) a viewer on the +y side sees +x to the left; x to the right is the view from −y, where the −y layers are the near ones. So the view shows the −y side of the mechanism and puts the far (+y) layers on top: TriggerRight's counterbores and screw heads, which face the viewer, are drawn under TriggerLeft. In a view whose purpose is to say which layer is where, this is the statement that must be right. Either caption it "from −y" and put −y on top, or mirror x. | viewer at +y, up z: screen-right = (−y) × z = −x. Viewer at −y: (+y) × z = +x | `PY -c "import numpy as np; x,y,z=np.eye(3); print(np.cross(-y,z), np.cross(y,z))"` → `[-1 0 0] [1 0 0]`; screenshot `S\shots\vis07_01_cad_all_layers.png` (nut at x −186 right of trigger at x −216) |
| 4 | **With some carriers hidden, the contact marker states a y width that the visible layers do not carry.** `renderSide` filters `carried_by` to visible pairs for the second label line but prints `c.y_intervals` and `c.y_width_mm` of the whole summary (`latch_layers.js:200-201`); `renderStack` draws the red bar over the whole interval (lines 324-326). CAD view with only TriggerLeft y 0..3.75 left of the trigger: the marker reads "sear–trigger: y −5.25..+5.25 (10.50 mm)", the line under it reads "Sear-1 y −5.25..+5.25 × TriggerLeft-1 y +0.00..+3.75", and the red bar runs across 6.75 mm of y where no trigger layer is shown. The visible pair carries 3.75 mm (`contacts[]` has it per pair: `[[0.0, 3.75]]`). This is acceptance line 2, "the side view makes clear which layer carries which contact", in exactly the state the hide control produces. | shown 10.50 mm, visible pair 3.75 mm | `WS` and `PY S\shot_partial.py S\extra` → `S\extra\partial_carriers.png` (crop `partial_crop.png`) |
| 5 | **Spec source, all layers: the y ruler of the stack view is unreadable.** 12 boundaries between y −5.30 and +5.30 fall on about 170 px because the three pivot pins stretch the axis to −10.50..+15.40 (an assumed length, note 3). Four label rows are not enough and the labels print over each other: "−5.30" and "−3.55" and "−3.00" merge into "−5.30 −3.5500", "+3.30/+3.55" into "3.3055", "−3.75/−3.25" into "−3.3725". The thickness labels do the same ("10.60" over "10.00", "6.90" under the contact label). The table has the numbers, but acceptance line 1 asks for thickness and y-range on the stack, and this is the default spec view at the builder's own 1600 × 1000. It is readable once the pins are hidden (`vis07_09`). | 12 labels in ≈ 170 px, 4 rows | `S\shots\vis07_08_spec_all_layers.png`; 2× crop `S\extra\spec_ruler_crop.png` (same script as finding 4) |

Nothing in the list needs Gabriel. Findings 1 and 2 are about whether the checks can be trusted on both PCs; 3 to 5 are what he would see in the view.

## Checked and fine

- **Regeneration (C).** `PY -m px2_twin.web.latch_layers --check` → "up to date": the committed JSON is byte-identical to a fresh build on the MSI.
- **CAD faces.** All 14 y faces of the four latch parts are in the JSON. My own shoelace area of the JSON rings against the exact SolidWorks face area: worst −0.053 mm² (TriggerLeft y 3.75, 119.092 against 119.145), all others within 0.02. Lowest z per face equals the snapshot to 0.0001. `PY S\indep.py`.
- **SUP check case.** TriggerLeft-1: band y 3.75..5.25 from face y 5.25, z min −17.6706; band y 0..3.75 from face y 0, z min −42.9348. TriggerRight-1: −17.6705 and −42.9348. Each band's y range equals `stack.bands`. Seen in my own screenshots `S\shots\vis07_02..05`.
- **Voids.** Nut head slot \|y\| < 1.50 (11.2 mm², z ≥ 24.05, clear of the nut–sear point at z 16.94). Counterbores y −5.25..−2.25 and −3.75..−0.75, equal to the M3x6 and M3x4 head ranges read from the envelope faces.
- **Fastener sections.** From the envelope `side_faces_B` levels: M3x35 thread d 2.70 over y −10.5..−2.5, shank d 2.90 over −2.5..12.5, head d 5.50 over 12.5..15.4. Bearing lengths follow: nut 0.90 mm on the thread and 5.90 on the shank, sear 2.75 and 7.75, TriggerRight 2.75 on the thread.
- **CAD contacts against an independent export.** From the triangles of `2026-11-30_latch_parts_side_faces_B.json` (not used by the builder): nut and sear outlines overlap 0.00098 mm², 0.0140 mm deep, at (−190.21, 16.94); sear to trigger 0.038 mm at (−206.95, 8.11), same for the y 0 and y 5.25 faces. Builder: 0.001 mm², 0.014 mm, 0.042 mm. The 0.004 mm difference is the chord error of the triangle export. The builder's remark that the snapshot's `min_gap_mm_in_saved_pose` 0.0949 is not the least distance is correct. `PY S\indep2.py`.
- **Spec layers against the handoff.** Nose dowel (−192.137, 15.191) Ø3.00, tail dowel (−199.935, 0.122) Ø2.00, lock pin (−199.477, 11.061) Ø1.50, pivots as `handoff.pivots_B`, nut insert 0.65 × 3.05, trigger insert 0.65 × 2.58. Union of the drawn layers against `profiles_rel_B`: symmetric difference 0.03 (nut), 0.03 (sear), 0.11 mm² (trigger, on 777 mm²).
- **Spec contacts.** Nut insert × nose dowel, gap 0.0003, y ±3.30 = 6.60 mm. Tail dowel × trigger insert, gap 0.000, y ±3.00 = 6.00 mm. The centre plate stays 0.37 mm from the nut and is not named as a carrier.
- **Tessellation step (D).** Arc step 1.5° → 0.75° → 0.375°: every contact gap, y width and overlap unchanged to 4 decimals; the sear–trigger point moves 0.004 mm; the worst face area goes 119.092 → 119.136 → 119.147 (exact 119.145). `PYTHONPATH=<clone> PY S\arcstep.py`.
- **Real clicks (with the package supplied).** 10/10 on the MSI, headless Edge, and I looked at each screenshot: solo, hide, every-face, source switch and return to Motion do what the report says in the unmodified code.
- **Gaming (F).** The diff adds 18 files and two lines of `app.js`. No existing test, threshold, check or tolerance is touched. The 0.25 mm contact threshold is new, is called a display threshold, and the gap is always printed.
- **Provenance (H).** Layers carry CAD, derived, spec or assumed, and the labels match what the code does. The spec source is badged "NOT BUILT · not validated" and its status names review 05. The CAD pose is stated as the saved pose, not a latched pose.
- **Repository rules.** Commits carry only `px2-winder@users.noreply.github.com`. All files are under `px2_twin/web/` and `docs/show/` (lane VIS) plus the report. Largest file 713 kB. No personal path or address in the committed JSON. No file deleted.
- **Output 2** (3D viewer) is conditional on VIS-03, which is not started on the board. Not counted against the task.

## Not checked, and why

- **Full suite on the MSI: pass count not captured.** `PY -m pytest -q -p no:cacheprovider`, one run, about 8 min with three other pytest runs and 32 python processes on the PC. Its short summary lists one failure, `px2_twin/web/test_latch_layers.py::test_layer_view_in_headless_browser` (finding 1), and no other. I piped the output through `tail -6` and lost the line with the counts, so the builder's "187 passed" on Winder is neither confirmed nor contradicted as a number. I did not run the suite a second time because of the load.
- **The CAD itself.** Not a CAD task, SolidWorks not opened. I trusted `2026-12-01_asbuilt.json` as audited in CAD-02.
- **Edge treatments at the CAD sear–trigger point.** The 10.50 mm width is the overlap of the outlines. The snapshot says the trigger is not prismatic (variable fillet, R20, 0.5 chamfers) and locates them on the blade; whether any reaches (−206.95, 8.11) on the lobe is not in the snapshot and I did not read it. The view labels the width "derived from the outlines".
- **A headed browser, other window sizes, the light theme.** Headless Edge at 1600 × 1000 only, as the builder.
- **Tooltips.** The provenance column is cut off in the table ("derived from CA…", "spec position; y range…"); the full text is in the row tooltip, which a screenshot cannot show. I read it in the JSON instead.
- **The Motion panel after the toggle** beyond its presence: the latch simulation is not this task.

## Out of scope (does not change the verdict)

1. In Layers mode the card head still shows the Motion status text ("nut=−0.4° sear=−0.8° …"), next to static layers that do not move.
2. The spec trigger outline reaches z −43.02; the CAD y 0 face reaches −42.93. The spec was generated from the older baseline outline. 0.09 mm at the finger tip, for TRIG if it matters.
3. The spec pivot pins are drawn y −10.50..+15.40 (25.90), which is the CAD screw including its 2.90 head, so the "pin" is not symmetric about y 0. It is labelled assumed. A pin length belongs in the spec; the builder's TRIG request already asks for it.
4. The CAD screws named M3x35 measure 23.0 mm under the head in the envelope export (y −10.5..12.5). Either the name or my reading of it is off; for CAD.
5. What the spec view makes visible, from the handoff radii: the cheek wall around the Ø3 nose dowel is 3.30 − 1.50 = 1.80 mm in a 1.75 mm plate, and the centre-plate seat around the Ø2 tail dowel is 2.00 − 1.00 = 1.00 mm. Both are loaded 7075 sections under 2.0 mm. They are TRIG's to justify; the view did its job by showing them.
