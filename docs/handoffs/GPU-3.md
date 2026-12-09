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

## Checks (numbers)
Exporter, demo study MID-BR pick (fe_key `a1c13faeb28921f8`, `SliderBody_MidPlateV2#1`), from its deck
`midbr_asdrawn_m130p14.inp` (87 148 nodes = `fields.npz`):
- Held node set FIX0, dofs xyz, 416 nodes, all on the plate body; bounding box B x -229.888..-184.498, y 3.5..7.5,
  z 4.5..17.499 mm (simulated model, measured from the deck).
- Display mesh: 416 held vertices = the 416 nodes, same bounding box (exact).
- Twin (2 684 vertices): 90 held vertices, bounding box x -229.528..-184.498, y 3.5..7.5, z 4.544..17.456 mm (inside
  the node set's box), tolerance 0.161 mm (twice the median twin-to-FE distance).
- Mirror plate: the same counts. A field without `bc_regions` builds with no flag 2 (`legacy_no_flag2`).

Browser (`test_fe_tex.py::test_fe_tex_browser_selftest`, `res.gpu3`): see the run below.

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
- Done and committed: exporter (`held_node_sets`, `held_regions`, `export-bc`), 59 field JSONs patched, viewer
  (flag 2 + fade toggle, legend line, part panel, band-edge smoothing, legend-true option), self-check section 10
  (`gpu3Checks` in `ws_v/a/fe_check.js`) and its assertions in `test_fe_tex.py`. Quick tests: 20 passed.
- Left: the browser runs. On 12-09 the PC sat at 95 % CPU and the first try never started (`p2_pick did not warm`
  within 600 s). Run, from PowerShell, one at a time:
  `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest -q -s px2_twin/web/3d/test_fe_tex.py -k browser`
  (prints `va-fe-check:` JSON; the GPU-3 numbers are under `"gpu3"`), then
  `... -m pytest -q px2_twin/web/3d/ws_v/a/test_va_look.py px2_twin/web/3d/ws_v/a/test_va_edge.py`.
  The page JS has not been run yet (no node on this PC): a syntax error would show as `pass: false` with `error`.
