# TWIN-2: the 3D viewer reads cycle contract v1 and plays it

Branch `run2/TWIN-2`. Spec: `docs/handoffs/TWIN-PLAN.md` section 7 "TWIN-2" (rules 3.2, tests 3.3).

## What was built

- **Reader for contract v1** (`px2_twin/web/3d/cycle.js`): `loadCycle()` sends `POST /api/cycle` with the
  page's preset and overrides (`n` 241, shapes on) and `readV1()` turns the timeline into the structure the
  viewer draws: phases with their segments, one frame per payload sample (poses, shapes, scalars, forces,
  contacts, `missing`, `notes`), seams, events, and audit badges from `validation`. Values are copied, not
  rounded, clamped or interpolated. `V1_READS` lists every field the reader uses; `checkV1Payload()` checks
  them on load (problems listed in the Notes, none on `cad_baseline`).
- **Truth marks kept**: segments with `simulated: false` (stow.return_cocked, launch, after_shot) get a
  hatched "no simulation" zone on the timeline and `no simulation` + `ASSUMED · not simulated` badges in the
  read-out. `basis` mirrored / held / adapter: dashed lines with the reason and an `assumed` chip, amber points
  labelled `held` / `adapter`, amber translucent arrows, and the basis word next to each value.
- **Playback** (`playback.js`, new): Play / Pause (button, space), one sample back or forward (buttons,
  arrow keys), speed 0.25× to 4×, loop, phase chips. 1× = 20 s per cycle (u is a presentation scale; the
  contract has no time). Between two samples of one segment the drawing is blended; across a segment boundary
  it is not, so seams stay jumps (red ticks on the timeline).
- **Numbers = one payload sample** (rule 3.2-2): the read-out, the hover tip and pinned labels show the
  nearest sample's values. `window.PX2V.readouts()` returns them as data, `sampleIndex()` the sample index.
- **3D force arrows** (`overlays.js`): cylinder + cone, length = |F| × one global scale (default 0.02 mm/N,
  panel choice 0.005 to 0.1), a legend arrow next to the 50 mm scale bar with the same scale (1-2-5 value
  nearest 40 mm: 2000 N at 0.02 mm/N), colour by the body the force acts on, hover label, click to pin.
  `hand_on_lever` and `trigger_finger` have no point or direction in the contract: read-out only, "no arrow:
  value only".
- **Tests**: `test_v1_payload_has_every_field_the_reader_reads` (new, in `test_viewer3d.py`) posts the
  viewer's own request and checks every `V1_READS` field on all 241 samples, segment contiguity, that every
  force either has a point and a direction or is a known value-only one, and that unsimulated segments hold
  no value labelled simulated. The in-page self-test gained a `v1` block; results on the headless run
  (cad_baseline + limb width 22 override, as the existing test loads it):
  - read-outs equal a freshly re-fetched payload at samples 60 (draw), 190 (trigger_pull), 145
    (stow.return_cocked): 27, 21, 16 scalars and 9, 4, 3 forces, value, unit, provenance, basis, source and
    the text on screen, 0 differences;
  - at 40 % and 60 % between samples 39 and 40: drawing blended (nock x −55.010 between −54.304 and −56.070),
    the 23 scalars that differ show sample 39's then sample 40's exact values;
  - legend length per N = every arrow's (8 arrows, largest relative deviation 1.7e-16) at 0.02 and at 0.05 mm/N;
  - Play advanced 6 samples in 0.5 s at 1× and 24 at 4×; loop wraps, no-loop stops at the end; keys and chips work.
- Headless console: no error (only SwiftShader "GPU stall due to ReadPixels" performance notes).

## What is still missing

- The CAD meshes do not move (TWIN-7). Overlays move.
- Launch and after-shot have no simulation in contract v1 (TWIN-5 wires BAL-03); they play as held values.
- `checks/render_checks.py` still reads draft fields (`S.run.sims`, `N_nut_sear_N`): its trigger_pull and
  draw steps will fail on the v1 page until it is moved to v1. Not in TWIN-2's file list; left unchanged.
- The contract's force directions between native samples are linear interpolations, 1.3e-5 short of unit
  length (`midarm_on_carriage`, sample 29); the reader normalises them.

## Decisions

- **Draft adapter kept as the fallback, and its checks kept in the self-test.** The existing browser test
  asserts draft facts (`return_basis == "reversed"`, frame count = latch + draw + 2 × stow samples of
  `/api/run`, `draw100_hook_N` equal to `draw_force.points[100]`). Contract v1 has no replayed Return (its
  catch.unstow is stow_kinematics backwards and counts as `sim`), so those facts are not true of v1.
  Options: (a) edit the test (forbidden: acceptance says it passes unchanged), (b) fake v1 values to fit it
  (dishonest), (c) keep the draft as the fallback reader, as the plan allows when something still uses it,
  and run those checks on it through the same UI (`useContract`), with the v1 checks added beside them.
  Chose (c): each assertion still tests what it names, on the reader it was written for. The page shows v1;
  `?contract=draft` or a failing `/api/cycle` shows the draft.
- **Still call `/api/run` before `/api/cycle`.** It supplies the checks panel, the design (limb-width note,
  `design_limb_width_mm` in the test) and the draft; the engine caches the run so the cycle call takes 2.4 to
  3.4 s instead of about 65 s cold. Alternative: v1 only, losing the checks panel and the fallback.
- **Nearest sample for numbers, blend for drawing only, no blend across segments.** Nearest (not the
  previous) sample keeps the cursor and the numbers within half a sample; no blend across a segment boundary
  keeps seams visible as jumps, as the contract requires.
- **Default arrow scale 0.02 mm/N** (VIS-01 had 0.05). On cad_baseline (simulated) the front slot normal is
  2827 N at the end of draw and peaks at 6184 N in latch.close: 141 and 309 mm long at 0.05 mm/N, 57 and
  124 mm at 0.02, while the 483 N string force stays readable (9.7 mm). At 0.01 that string arrow would be
  4.8 mm. The scale is a panel choice; the legend follows it.
- **Force arrows on by default; labels only on hover or pin.** Eight or more always-on labels (8 arrows at the end
  of draw) cover the carriage. The existing click-pick self-test step now picks a pixel where no arrow lies on top, since a
  click on an arrow pins it (arrows are drawn over the parts).
- **Non-sim arrows amber and translucent** instead of body colour, matching the amber points and dashed
  lines (spec: "drawn dashed or amber as today").
- **Right-side pose points not drawn as separate points**: the right cam and limb tip are shown by their
  mirrored, dashed, labelled shapes; drawing their origins too would double the labels.
- **`V1_READS` as a JSON block in `cycle.js`** parsed by the pytest, so the reader and the test check one
  list, without a new file or a JS runtime in the tests (no Node on this PC).
