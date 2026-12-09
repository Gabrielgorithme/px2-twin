# GPU-3: FE picture polish (held faces faded, smooth band edges, legend-true option)

## How to switch each one
- **Fade support artefacts** (default **on**, remembered in `px2.va.feheld`): More menu,
  row "Fade support artefacts" On / Off (`ws_v/a/va_look.js setFeHeld`). On: the FE model's held faces (exporter
  `bc_regions`) are mixed 70 % toward grey (`uFeHeldDim` 0.7); off: full colour (0). Never hidden: the values stay, the
  part panel lists each region by name (`Held faces ...`, with part max vs governing), and the legend gets one muted
  line "faded: held faces (model artefact)" when a shown field has held regions and the fade is on. The legend's peak is
  still `governing_peak` (`uBaked = governing_peak.twin_u`).
- **Band-edge smoothing** (on, except on a `*check=1` page): uniform `uFeEdgeAA` (1/0) in `fe_stress.js`; only with the
  12 bands on. Optional darker band-edge line: `uFeEdgeLine` (0 = off, the default; e.g. 0.35 darkens edges by 35 %).
- **Legend-true colours** (default **off**, remembered in `px2.va.fetrue`): More menu, row "Legend-true colours".
  On: the FE colour is drawn unlit (`uFeTrue`, chunk `FE_TRUE_CHUNK` before `opaque_fragment`) and the FE materials get
  `toneMapped = false`, so a pixel is its legend swatch in both looks. A look choice for Gabriel: built, left off.
- Existing fields: `python -m tools.fe export-bc` added `bc_regions` to the exported JSONs from the cached solves
  (59 written, 9 unchanged = no held face on that part's body, 0 refused; 1 min 38 s). New exports get them from
  `map_to_twin`. Format in `docs/fe/CALCULIX.md`.

## Merge with main (12-09 20:13)
- Main re-exported ten of the fields (new MID-BR solve `0be9d9e03202f3f8`, new display mesh) and turned the
  not-converged mark from magenta to dark grey `#3a3a3a`. Resolved: main's field JSONs taken as they are, then
  `python -m tools.fe export-bc` re-run (28 written, 42 unchanged, 0 refused, 4 min 11 s); `export_bc` now applies an
  entry's `translate_B` (main's FE-EXPORT addition) as `map_to_twin` does. The held-face code is unchanged; flag 1
  wins over flag 2 and draws `NOT_CONVERGED_COLOUR`, whatever its value.
- Demo study after the merge (simulated model, measured from the exported JSON): held node set FIX0, dofs xyz, 496
  nodes; display mesh 496 held vertices; twin (3 018 vertices) 104 held vertices; part max 252.9 MPa on the held face
  vs governing 115.26 MPa. The numbers below are the pre-merge solve's.

## Checks (numbers)
Exporter, demo study MID-BR pick (fe_key `a1c13faeb28921f8`, `SliderBody_MidPlateV2#1`), from its deck
`midbr_asdrawn_m130p14.inp` (87 148 nodes = `fields.npz`):
- Held node set FIX0, dofs xyz, 416 nodes, all on the plate body; bounding box B x -229.888..-184.498, y 3.5..7.5,
  z 4.5..17.499 mm (simulated model, measured from the deck).
- Display mesh: 416 held vertices = the 416 nodes, same bounding box (exact).
- Twin (2 684 vertices): 90 held vertices, bounding box x -229.528..-184.498, y 3.5..7.5, z 4.544..17.456 mm (inside
  the node set's box), tolerance 0.161 mm (twice the median twin-to-FE distance).
- Mirror plate: the same counts. A field without `bc_regions` builds with no flag 2 (`legacy_no_flag2`).

Browser, self-check section 10 (`gpu3Checks`, run alone with `?fecheck=1&fegpu3only=1`, headless Edge SwiftShader,
12-09 19:00, all measured, pass true, no console error):
- Ramp probe flag 2 at u 0.2 / 0.5 / 0.8: fade on = expected faded colour, worst diff 0/255; fade off = plain colour,
  worst 1/255; flags 1 + 2 = the not-converged mark, diff 0. Mid plate: 144 flag-2 vertices (the lite display mesh's share of the 416),
  all listed in `dmesh_bc_regions`; the governing-peak vertex is not held; `uFeHeldDim` 0.7.
- A field without `bc_regions` builds with no flag 2. Legend line and part panel present; line gone with the fade off.
  Legend peak u 0.2374 = `governing_peak.twin_u` (part max 221.37 MPa on the held face vs governing 108.03 MPa).
- Edge smoothing (12 bands, 83.33 px per band): 8 pixels change, 0 further than 1 px from an edge, 0 outside the two
  band colours; smoothing off: 0 pixels off the legend; on the check page `uFeEdgeAA` = 0.
- Legend-true on, pixel at the projected governing-peak vertex vs swatch (0, 185, 255): engineering 0/255, realistic
  0/255 (off: 93 and 53/255, the lit look). Off -> on -> off: identical pixel hash of the view in both looks
  (engineering 83074033 = 83074033).
- 60 sample steps with legend-true and fade on: 0 compileShader, 0 texture uploads, bufferData 198 (<= the FE-off
  baseline of the same run); 2 programs compiled once on the switch.
- The full `test_fe_tex.py` browser test timed out twice on 12-09 (PC at 95 % CPU: first `p2_pick did not warm` in
  600 s, then the whole check past 600 s); the GPU-3 section alone took 521 s. Quick tests: 20 passed (1 700 s;
  `test_export_all` 1 292 s, of which about 100 s is the held-face pass, ~1.5 s per field).

## Decisions
- **bc_regions from the CalculiX deck, not from the case.** The result cache keeps the deck it ran (`<name>.inp`) with
  `*NSET, NSET=FIX<i>`; `case.json` exists only for background solves. Reading the deck is the solve's own node set,
  with no re-meshing. Alternative (rebuild the mesh and re-run `fix_nodes_or_fail` on the case's selectors) needs the
  case, which most cache folders do not keep.
- **Which fixes are "held":** a clamp (2-3 dofs, the solver's own `clamp_skip` rule in `api._peak`) or a cylindrical
  pin. A one-dof plane is a symmetry plane or a slide, not a support artefact, so it is not faded.
- **Separate `dmesh_bc_regions` key**, like `dmesh_not_converged`, rather than a second vertex list inside each entry:
  the viewer code path for display meshes already reads the `dmesh_` keys.
- **Existing fields patched in place (`export-bc`)** instead of `export-all --force`: only the JSON gains keys; no
  `.f16`, display mesh or moving file is rewritten. `_is_up_to_date` is unchanged, so `export-all` does not re-run.
- **Region names:** the fix's `label` when the case gave one, else `held face FIX<i>` (no study in the cache labels
  its fixes yet).
- **Edge smoothing on by default** (it only touches pixels whose centre is within half a pixel of a band edge), off on
  any page whose query has a `...check` key (`fecheck`, `lookcheck`, `edgecheck`, ...), so every exact-pixel test reads
  hard edges. The spec's "check flag" taken as all of them, the safest reading.
- **Legend-true = unlit output plus toneMapped false** rather than "ambient only": ambient light times colour equals
  the swatch only when the ambient is exactly 1, which no look has. Replacing `outgoingLight` by the FE colour (plus the
  selection glow) is exact in both looks. `toneMapped` is part of three's program key, so switching compiles each FE
  material once on the switch; no compile and no upload per sample (counted over 60 steps).
- **Status badge (spec's 12-08 addition) not done:** it is not in the frozen acceptance lines; left for a later task.

## Next steps
Done: merge with main (commits 07de05b9, e3c3ad96, dc21885a, e1eb4a86), `bc_regions` re-added to every field
(export-bc 0 refused), `test_demo_field_bc_regions_are_its_held_node_set` follows the new solve (496 nodes, passes).
Targeted run 12-09 20:42-21:32 (PC loaded, 50 min): 121 passed, 2 failed: the demo test (fixed since, re-run 2 passed)
and `test_fe_tex_browser_selftest`, which timed out at its 600 s wait for `#va-fe-check`.
Left: the browser self-check does not finish inside its 600 s. Base check ~250-320 s plus the GPU-3 section (521 s
alone on a loaded PC on 12-09) is over the wait, so this is structural, not only load. Do not raise the wait (not
authorised); make section 10 (`gpu3Checks` in `ws_v/a/fe_check.js`) cheaper instead: render each ramp probe once at
a small size, reuse one probe for fade on/off/both via the uniform only, read the edge-smoothing ramp at a narrow
height, cut the 60-step legend-true counting to the steps the upload counter needs. Time it alone with
`?fecheck=1&fegpu3only=1` (target < 120 s), then run
`python -m pytest px2_twin/web/3d/test_fe_tex.py -k browser_selftest` on its own.
