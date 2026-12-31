# CalculiX through tools/fe: the project's FE solver (FE-CCX, 12-05)

**When:** every new FE study (stress, contact, plasticity). In-house Python FE only for quick estimates.
CalculiX 2.22 (C3D10, real surface-to-surface contact with friction, elastic-plastic), meshed with gmsh on the PC that
runs the script and solved on the solve PC: a second PC (Winder) over the network, or **this PC when it solves for
itself** (since 12-31; "Which PC solves" below). Units mm, N, MPa. Checks that pass on both
machines, msi and Winder (`tools/fe/test_fe.py`): cantilever tip −0.76 % vs Timoshenko, Kirsch Kt 3.047 (3.03 finite width, +0.5 %),
Hertz line contact peak pressure −3.6 %, two tied bars sharing a load (`fe.tie`) within 2 %.

## The calls (read this, not the code)

**1. Solve: one call from a case to results.** Prints about ten lines (peak von Mises and where, u, convergence,
reactions, contact, time, memory), keeps the logs in a file it names, caches by input hash (an unchanged case returns at once).
```python
from tools import fe
case = dict(name="clamp_brace",                                    # letters, digits, _ and - only
            geometry={"part": "SliderBody_MidPlateV2#1"},           # or "x.step", {"box": [...]}, {"py": "mod:fn"}
            material="7075-T6",                                     # or a list per body, or {"E":..,"nu":..,"Sy":..}
            fix=[fe.fix(fe.cyl([-229.9, 0, 6.0], [0, 1, 0], 1.513, tol=0.03))],            # held hole
            loads=[fe.force({"box": [[-110, 3, 14], [-106, 8, 16]], "normal": [0, 0, 1], "centroid": True},
                            [-17.0, 0, -91.5])],                    # N, spread over the faces
            peak_in={"box": [[-26, 3, 6], [8, 8, 23.6]]})           # where to read the peak (optional)
r = fe.solve(case)                       # where="winder" (default) or "local"; background=True for long solves
r.peak_vm, r.u, r.peak_at, r.converged   # numbers; r.fields() for arrays (nodes, tets, disp, stress, vm, cpress)
r.reaction_audit, r.warnings             # per-fix [Fx,Fy,Fz], mag_N, pct_of_applied, equilibrium_ok + loud warnings
```
Selectors: `fe.plane("x", 0)`, `fe.box(lo, hi)`, `fe.cyl(point, axis, r)`, `fe.ball(c, r)`, `fe.point([x, y, z])`
(single nearest boundary node — never a multi-node ball patch); keys `body=`, `normal=`, `tol=`, `centroid=True`
(patch smaller than the elements); keys in one dict are ANDed, a list is ORed.
Loads: `fe.force`, `fe.pressure`, `fe.bearing` (compressive Winkler cosine law; auto-balances pin approach vector on
asymmetric partial arcs so nodal resultant matches `F` within `< 1 %` / `< 1°`, or fails loudly with `FEError` if `F`
lies outside the selected faces' compressive normal cone). Contact: `contacts=[fe.contact(slave, master, mu=0.2)]`.
Two parts: `geometry={"part": A, "also": [{"part": B}]}` (bodies 0, 1; select with `body=`); a screw between them:
`ties=[fe.tie(fe.cyl(c, ax, r, body=0), fe.cyl(c, ax, r, body=1))]` (mean displacement equal: force, no moment). Add `by_area=True` when the mesh is finer on one side of a tied face: the default node mean loads the finer side more.
Plasticity: material `{"E":..., "nu":..., "Sy":..., "plastic": [[stress, plastic strain], ...]}`. Supports a displacement:
`fe.fix(sel, "y", value=-0.01)`. Holds in cylindrical axes: `fe.fix(bore, "x", cyl=[point, axis])` ("x" radial, "y"
tangential, "z" axial): a rigid frictionless **two-way** pin. Where such a bore meets a mirror plane, just hold both: the
shared nodes get axes of their own (since 12-27; before, they clamped the turn: `docs/fe/CYL_PLANE.md`). A tie may not
touch a hold whose axes turn its directions: the tool refuses it. One-way contact with a real pin is the honest model, but
then check `max |disp|` and `r.reaction_audit`: use single-node kinematic stabilizers `fe.stabilize([x, y, z], "z", body=0)`
or `fe.stabilize_321(p1, p2, p3, body=0)` (1 boundary node per restraint, marked `stabilizer=True`) — never a multi-mm
`fe.ball` clamp that shorts 20–50 % of the load to ground (`fe.solve` warns loudly if total reaction deviates from
applied load by `> 2 %` or any stabilizer/auxiliary restraint carries `> 2 %` of applied load).
A finished solve by its key, without re-solving: `fe.load("df934c7a4909dbdc")` (`fe.case_key(case)` returns the key,
`fe.is_cached(case)` checks the cache; pass `"cache_tag": "geo_v1"` in `{"py": "mod:fn", "cache_tag": "geo_v1"}` so
editing post-processing code in the same script never invalidates finished Winder solves).

**2. CLI, the same:** `python -m tools.fe solve case.json` (or `module:function` returning the case);
`--where local`, `--background`, `--no-cache`. Errors are one line on stderr, exit 2.

**3. Look up a twin part:** `python -m tools.fe describe` (all node names), `describe SliderBody_MidPlateV2#1`
(frame-B box, closed or not). Twin parts are meshed from the twin's GLB (frame B, export pose); `"minus": [stl]` cuts a solid
out (a groove not in the CAD yet). Faceted, so mid-nodes are straight and curvature sizing is off.

**4. Stress onto the twin (for the stress-texture view):**
`fe.map_to_twin(r, "SliderBody_MidPlateV2#1", load_case="L1_cocking_MID_BR_pick_7075", load="...", source="MID-BR")`
→ `data/fe_fields/<part>/<case>.vm.f16`, `.u.f16` (one float16 per GLB vertex, GLB order) and `.json` (`px2.fe_field` v1.1).
CLI: `python -m tools.fe map case.json --part NODE --load-case NAME --load "TEXT" --source STUDY`.

**5. Repeatable manifest export (`export-all`):**
Register studies in `data/fe_fields/manifest.json` (`format: "px2.fe_manifest"`, `entries: [{part, mirror_parts, fe_key, body, load_case, case_group, load, allowable_MPa, allowable_name, source, scaling, not_converged}]`) and run:
`python -m tools.fe export-all [--mesh-set NAME] [--manifest PATH] [--force]`
**A new study goes in its own file, `data/fe_fields/manifest.d/<TASK-ID>.json`** (`{"entries": [...]}`, same entry format), never in `manifest.json`: several FE tasks run at once and would otherwise all edit one file and collide at merge (Run 3). `export-all` reads `manifest.json` and then every `manifest.d/*.json` in name order, and refuses a `(part, load_case)` registered twice: to replace an older study, remove its entry from the file that holds it in the same commit.
Maps every registered study (and any `mirror_parts` mirrored across `y = 0`) from `C:\PX2work\fe_cache\<key>` onto the active twin mesh set without invoking `fe.solve()`. Incremental and idempotent: skips fields whose `version == "1.1"`, `glb_sha256`, `fe_key`, allowable, and `scaling` already match.

A study of a superseded shape is retired from there too, without editing the file that lists it: `"supersedes": [{"part", "load_case", "why"}]` in your `manifest.d` file takes it out of the list; move its field files to `data/fe_fields/_archive/`. When a solve has several bodies and its own peak sits on another one (a steel screw), the exporter reads the peak of the exported body inside the case's `peak_in`.

**Shape of each field (`data/fe_fields/field_shapes.json`, TRIGGER-FIELD).** Every registered field has a row with the shape it was solved
on; `tests/test_field_shape.py` compares it with the part the twin shows. After registering a new solve:
`python -m tools.fe.field_shape confirm PART LOAD_CASE --step <solved STEP>` (or `--mesh-set <ID>` for a solve of a twin mesh); it refuses a
STEP that is not the CAD's current part. After a CAD resync, `python -m tools.fe.field_shape check` names the fields to re-solve. One that
must wait gets `"older": {"note", "until": <task>}` in its row, and the page's quiet marker then says "older shape".

### Field format `px2.fe_field` v1.1 (backward-compatible with v1.0)
Additive fields on top of v1.0 (`part`, `mesh_set`, `glb_sha256`, `n_vertices`, `allowable_MPa`, `scales_linearly`, `governing_peak`, `part_max`, `check`, `label: "simulated"`):
- `case_group`: `"latched" | "shot_peak" | "dry_fire"` so the viewer auto-selects the case for the active twin phase.
- `allowable_name`: e.g. `"7075-T6 Sy 460 MPa (rows.json)"`; the 7075-T6 value itself is `px2_twin/core/allowables.py`.
- `not_converged`: list of singular/mesh-divergent regions `[{"where": ..., "at_B": [x,y,z], "radius_mm": r, "vertices": [i,...], "values_MPa": [...], "note": ...}]`; if `vertices` is omitted (or `mirror_y=True`), `map_to_twin` / `fe.mask_not_converged` resolves vertex indices within `radius_mm` of `at_B` (mirroring `y -> -y` automatically). Masked vertices are excluded from `governing_peak` and `check` (strict `peak_within_one_element`, zero fallback hacks); if `result["peak_at"]` sat inside a `not_converged` region, `map_to_twin` recomputes the unmasked FE governing peak on that body. You may also pass `not_converged=[...]` directly in `case` to `fe.solve()` so two-density refinement targets the real governing fillet instead of a sharp CAD singularity. The viewer marks these vertices in magenta (`#ff00ff`) and never colours them as a stress value.
- `bc_regions` (GPU-3, additive; absent = as before): the solve's own held faces, read from the `*NSET, NSET=FIX<i>`
  blocks of the CalculiX deck kept in its cache folder (the deck whose node count matches `fields.npz`; dofs from its
  `*BOUNDARY` lines, a pin from `*TRANSFORM ... TYPE=C`), never guessed from stress values:
  `[{"kind": "held", "where": "<fix label, or held face FIX<i>>", "fix": "FIX<i>", "dofs": "xyz", "at_B": [x,y,z],
  "radius_mm": r, "n_fe_nodes": n, "note": ..., "vertices": [twin vertex indices]}]`. Held = a clamp (2-3 dofs, the
  rule `_peak`'s `clamp_skip` uses) or a cylindrical pin; a one-dof plane (symmetry, slide) is not a held face. A twin
  vertex is held when it lies within 0.1 mm (or twice the median twin-to-FE distance, if larger) of a held boundary face
  of the FE mesh on the target body. `dmesh_bc_regions` (same entries) lists display-mesh vertices: exactly the held FE
  nodes on the surface. The viewer gives them flag 2 and fades them toward grey (`uFeHeldDim` 0.7, toggle "Fade support
  artefacts", on by default); a not-converged vertex keeps flag 1 (magenta). Values are kept and `governing_peak` stays
  the legend's peak; `part_max` may sit on a held face. `map_to_twin` writes them on every new export; for fields
  already exported, `python -m tools.fe export-bc [--manifest PATH]` adds them to the JSONs from the cached solves
  without re-mapping (the `.f16` files and the display mesh are untouched; a field whose vertex count or display mesh
  no longer matches is refused). Demo (MID-BR pick, fe_key a1c13faeb28921f8): FIX0 xyz, 416 FE nodes on the plate =
  416 display vertices, 90 twin vertices.
- `scaling`:
  - `{"mode": "linear", "channel": "<load key>", "ref_load_N": float, "ref_source": str, "ratio_check": {"other_channel": str, "ref_ratio": float, "tol": float} | null, "valid_u_max": float, "note": str}`
  - `{"mode": "superposition", "basis": [{"channel": str, "ref_load_N": float, "fe_key": str, "tensor_f16": str, "signed": bool}], ...}` (see "Multi-load fields" below)
  - `{"mode": "none", "note": "nonlinear contact/plastic — baked at ref load"}` (enforced automatically whenever `result["linear"]` is false).
- Staleness: if `glb_sha256` does not match the active `px2.glb`, the API marks `stale: true` and the viewer refuses to paint it onto the mesh.

### Multi-load fields (`mode: "superposition"`, GPU-2)
A part loaded by several forces whose ratio changes (a cam: string and cable). One stress tensor set per basis load;
the live stress is `sum_k w_k * s_k`, `w_k = live load / ref_load_N`.
- **Basis entry:** `{"channel", "ref_load_N", "fe_key", "tensor_f16", "dmesh_tensor_f16", "signed": bool, "ref_weight": float}`.
  `"signed": true`: the weight keeps the load's sign (a load that really reverses, solved as such). Without it the
  weight is the magnitude, and a negative live load on that basis answers `status: "ratio_drift"`,
  `reason: "load direction reversed: field not valid for this sample"`, `u_peak_live: null`. `ref_weight` (default 1):
  the weight of that basis in the exported reference field (`.u.f16` / `.vm.f16`); the default means each basis was
  solved at its `ref_load_N` and the reference field is their sum.
- **Tensor files:** `<case>_basis_<k>.stress.f16` (twin vertices) and `<case>_basis_<k>.dmesh.stress.f16` (display
  mesh nodes), float16 little-endian, 6 per vertex. Additive metadata in `<case>.json`:
  `"tensor_order": ["xx","yy","zz","xy","yz","zx"]`, `"tensor_units": "MPa"` (CalculiX order). Mirror parts flip the
  shear terms with one mirrored index (y: xy, yz; z: yz, zx), on both tensor sets.
- **Export self-check** (`superposition_selfcheck`, result in `scaling.selfcheck`): vM of the reference combination of
  the written tensors vs the written vm at every vertex, within 0.5 % of `max(vm, 1 % of the field's largest vm)`
  (display mesh: against `.dmesh.vm.f16`, node values; twin vertices: against vM of the main solve's tensors
  interpolated the same way, since `.vm.f16` there is interpolated nodal vM). Fails the export on a wrong component
  grouping or a mirror on some bases only.
- **Live peak (backend, `fe_fields.py`):** `u_peak_live` is exact: `gram()` (K x K von Mises products per vertex, built
  once per field and cached by file path/size/mtime, allowable and mask) and `peak_u()` (one matrix product for all
  samples, one call per field per setting, cached). Display-mesh tensors when the field has a display mesh, else twin
  tensors; `not_converged` vertices and `held_vertices` / `dmesh_held_vertices` (plain index lists, when the field
  has them) are left out. `past_yield` comes from that number. `scale` stays in the answer for old readers: it is the
  largest weight, **not a peak factor**. `no_load` sends the reference weights. A field without tensor files (v1.1)
  answers `not_scalable`, `"multi-load field without basis tensors: shown at its baked load"`.
- **Catalogue:** `urls.basis` (twin tensors) and `display_mesh.urls.basis` (with `?k=`), `superposition_inv_allow`
  (the shader's 1 / allowable: the page divides by nothing), `tensor_order`.
- **Compact answer:** unchanged format (`px2.fe_scales`, above): a multi-load field's `weights` travel as a column of
  `samples_t.cols`, `u_peak_live` as another; `POST /api/fe_fields/scale` with `"compact": true` returns the same
  numbers as the default form.
- **Viewer:** live mode draws mode 2 (`FE_MODE 2`, weighted basis texture packed once from the raw f16 bits, uniforms
  only per sample); "Baked (1.0x)" and a field whose basis is not loaded (or has none) draw mode 1 with `.u.f16`.

### Live scale transport (`fe_scales`) and field file caching (`?k=`) (FE-LIVE)
- **Where `fe_scales` travels:** `POST /api/twin/timeline` accepts `fe: bool = False` (sent `true` by the 3D viewer's `loadTwinTimeline`). When `fe` is `true`, the server evaluates `compact_scales(compute_fe_scales(parsed, build=build))` once per `(request_key, fields_signature)` from the same parsed answer as `effort`, caches it in memory (dropping it whenever `fields_signature` changes on `.json` add/remove/rewrite or mesh-set change, cached for 1 s), and splices it into the shot answer as `"fe_scales"`. On memory/disk cache hits with `Accept-Encoding: gzip`, `TwinService.timeline_gz` serves pre-compressed gzip level-6 bytes (`self._gz`) directly without re-compressing.
- **Format (`px2.fe_scales` v1.0):** lossless column-oriented transpose of `compute_fe_scales` (`POST /api/fe_fields/scale` also returns this form when `compact: true`):
  - `{"format": "px2.fe_scales", "version": "1.0", "mesh_set": ..., "glb_sha256": ..., "n_samples": int, "fields": {<fid>: {"peak": {...}, "samples_t": {"n": int, "keys": [...], "const": {...}, "cols": {...}, "dict": {...}}}}}`.
  - Constant columns go in `"const"`, string columns are dictionary-indexed into `"dict"` + `"cols"`, and absent keys use the `"\u0000missing"` sentinel so `None` vs missing key and key order survive round-tripping through `expandScales` / `expand_scales`.
  - If an older server omits `fe_scales`, `FEStressView.loadScales(req, block)` falls back to `POST /api/fe_fields/scale`.
- **Immutable field file URLs (`?k=`):** `discover_fe_fields` (`GET /api/fe_fields`) appends `?k=<size_hex>-<mtime_ns_hex>` (file size and `mtime_ns` in hex) to each listed `meta`, `vm`, and `u` URL under `/api/fe_fields/{path}`. When `?k=` is present, `GET /api/fe_fields/{path}` responds with `Cache-Control: public, max-age=31536000, immutable`; requests without `k` omit `Cache-Control`. Rewritten files automatically receive a new `?k=` URL.

### Display mesh format `px2.fe_dmesh` v1.0 (FE-DMESH, additive)
`map_to_twin` and `export-all` also extract the FE body's outer boundary surface (`fe_surface(tets, full)` in `tools/fe/twin.py`) at two detail levels (`full`: 4 flat triangles per C3D10 face; `lite`: 1 corner triangle per face) with deterministic node numbering (corner nodes `0..n_lite-1` in rising FE node order, then mid-side nodes `n_lite..n_full-1`) and outward triangle winding (`signed_volume > 0`).
- **Content-addressed mesh files (shared across load cases of the same FE mesh):** `key` = first 12 hex digits of SHA-256 of `pos.f32` bytes + `full` triangle bytes; skipped if already on disk with matching `glb_sha256`:
  - `dmesh_<key>.json` (`format: "px2.fe_dmesh"`, `version: "1.0"`, `key`, `part`, `mesh_set`, `glb_sha256`, `mirror_y`, `n_lite`, `n_full`, `n_tri_lite`, `n_tri_full`, `index_dtype_lite`, `index_dtype_full`, `files`, `check`).
  - `dmesh_<key>.pos.f32`: float32 `[x, y, z]` positions in frame B (mirrored in `y` for `mirror_parts`).
  - `dmesh_<key>.lite.<u16|u32>` and `dmesh_<key>.full.<u16|u32>`: triangle indices (`.u32` when vertex count `> 65535`).
- **Per-case exact FE node value files (no interpolation):** `<case>.dmesh.vm.f16`, `<case>.dmesh.u.f16`, and (for superposition) `<case>_basis_<i>.dmesh.stress.f16`; additive keys in `<case>.json`: `"display_mesh"`, `"files": {"dmesh_vm", "dmesh_u", ...}`, and `"dmesh_not_converged"`.
- **`lite` prefix downloads:** because corner nodes come first, the viewer fetches only the first `n_lite` entries of `.pos.f32` and `.dmesh.u.f16` via HTTP `Range` (`206 Partial Content`) when `isSmallScreen()` or `isSoftwareRenderer()` (overridable via `?fedetail=lite|full`).
- **Three export self-checks (fail loudly with `FEError`):**
  1. Surface closed: every undirected edge in both `full` and `lite` is shared by exactly 2 triangles (`open_edges == 0`).
  2. Area match: both `full` and `lite` surface areas lie within `0.5 %` of the twin part's GLB area.
  3. Surface proximity: every corner vertex lies within `0.1 mm` of the twin part's surface, and every mid-side vertex lies within `1e-3 mm` of its straight C3D10 corner-edge midpoint (or within `0.1 mm` of the twin surface if displaced).

### Moving-load fields (`mode: "moving"`, FE-MOVE)
For parts where a load travels along a surface (slotted plates, or the cam groove under the string):
1. **Contact patch sizing & linearity check:** Solve a real 3D contact model (cylinder/slider vs wall with design friction) at the smallest, middle, and largest live force of the timeline. Verify far-field linearity (`max |u_scaled - u_max| / u_far_peak <= 0.03` outside `1 D` of contact) and take the patch length and pressure profile from the largest-force contact zone.
2. **Paths & stations:** Declare every load through draw, latch, and return as a path of positions (a fixed load is a path of one position with `ratio + 1` identical stations). Space stations `<= patch_length / 3` apart with `n = 8 * m + 1` (`ratio = 8`), covering the full travel plus one patch length at each end, and ensure the loaded wall mesh has `>= 2` element edges across the patch. Factorise the reference mesh once (`px2_twin/sims/carriage_statics/fe_tet10.py` / MKL PARDISO SPD), solve all unit-load RHS, cross-check 3 stations against plain CalculiX (`< 1 %`), and validate 5 midpoints between stations (`<= 0.02` of family peak `u` outside the patch). Keep raw station tensors (`stations.npz` + `meta.json`) in `C:\PX2work\fe_cache\<station_cache>`, never in git.
3. **Manifest entry (`data/fe_fields/manifest.d/<TASK-ID>.json`, step 5 above; never `manifest.json`):** Set `scaling` to `{"mode": "moving", "station_cache": "<name>", "ratio": 8, "w_chunk": 32, "max_live_force_N": float, "ref_load_N": float, "ref_pins": [{"id": str, "p_mm": float, "force_N": float}, ...], "valid_u_max": 1.0, "note": str}` and run `python -m tools.fe export-all`.
4. **Shared content-addressed textures & two export self-checks:** `export-all` encodes `(V, 6, nf)` surface tensors into `mv_<key>.coarse.rgba16f`, `mv_<key>.fine.rgba16f`, and `mv_<key>.row.f32` at `data/fe_fields/` (shared by `mirror_parts`), keeping existing `.u.f16`/`.vm.f16`/`.dmesh.*` reference files untouched and failing loudly (`FEError`) unless:
   - Decoded tensors match every station within `2 * eps` (`eps = 0.005 * allowable / (1.5 * max_live_force_N)`), both componentwise and in von Mises.
   - `live_u` at `ref_pins` matches the existing governing peak within `2 %`.

## Adaptive refinement (FE-AUTOREF, 12-13): no hand-placed tubes
`r = fe.solve(case, adapt=True)` (or `adapt={...}`; off by default, so no existing case or key changes) refines the mesh
by itself: solve, estimate the error per element, write a gmsh background size field, re-solve, until the peak inside
`peak_in` changes by **3 % or less between two rounds at the same place, with the mesh there at least 10 % finer** (that
is the two-density check). "Same place": within 3 h of the last peak, or on the last round's ridge (that mesh already had
at least 97 % of its peak within its own h of the new peak; a fillet-root peak walks along the root as h shrinks). Give the case `h` (the global size) and `peak_in`; leave out `refine`, `h_peak` and the hot-spot
`fields` (any you keep still apply, through gmsh's Min). `converge` is ignored (the loop is the check).
- **Estimate:** per element, the change of nodal von Mises across its 10 nodes. Elements that can hold the peak
  (inside `peak_in`, away from clamps and registered `not_converged` spots, max vM >= `frac` x peak) shrink as
  `sqrt(tau x peak / change)` (at most 4x per round); the elements around the current peak are always halved; nothing
  goes below `h_min` (default h/100); sizes grow by at most `grade` mm per mm from a fine spot.
- **Focus (too heavy):** when the next round would need more than `max_nodes`, it refines instead only elements at
  >= `focus_frac` (0.75) x peak, by at most `focus_cut` (a half), and the loop stops only if even that is too big.
  FE-CAM on this PC: the plain round 3 asked for ~217 000 nodes, the focused one took 70 721.
- **Singular corners:** a peak that rises by more than `tol_pct` in two rounds running at the same place, the second rise
  at least `singular_ratio` (0.6) of the first, is a sharp corner: it is put in `r["not_converged"]`
  (`at_B`, `radius_mm`, rising `values_MPa`, `h_mm`), masked, the same round's peak is read again without it, and the
  loop goes on refining around that peak. If the final peak sits just outside such a spot, the convergence line says
  so: that value is the singularity's tail, not a fillet value.
- **Unresolved at h_min:** a peak that still moves by more than `tol_pct` while the mesh there is at `h_min` (default
  1 % of the global h) is put in `r["not_converged"]` with `kind: "unresolved_at_h_min"` and masked; the mask starts at
  the spread of the streak's peaks + 3 h and doubles (up to 2 mm) while the peak read again sits on its rim (the next
  node along the same sharp edge); then the loop goes on around the new peak (needs 2 rounds left, else it stops not
  converged as before). A sharp edge at h_min gives values that jump with node placement instead of rising, so the
  singular rule above cannot fire there. FE-1212 trial 13 STEP edge 211 (270 deg, no round): 443.9 -> 371.6 -> 351.3 MPa
  at h 0.032 -> 0.035 -> 0.029 mm, masked r 0.74 mm at round 5, then the H1 root converged (332.2 MPa, -1.03 %).
- **Slivers:** when a round's mesh has flat elements, the loop scales its sizes there slightly (x0.8, 1.6, 0.6, 1.25,
  0.5 per attempt) and meshes again. A peak near such a patch is masked as a mesh artifact (`kind: "sliver"`) **only
  when it sits on a flat element** (tet quality 6 sqrt(2) V / l_rms^3 < 0.1 among its own elements or within 2 local h),
  is within 1 mm of the patch and is new there (the round before had < (1 - `tol_pct`) x it). A well-shaped peak near a
  patch is an ordinary peak: it converges or is found singular. FE-1212 round 3: 443.9 MPa near a patch, on elements of
  quality >= 0.29 (flat ones 0.64 mm away), was **not** an artifact: it sits on a sharp 270 deg CAD edge (trial 13 STEP
  edge 211, part (-1.45, 16.46, 0)), rising 287.5 -> 443.9 MPa as h 0.075 -> 0.031 mm (~h^-0.49; a 270 deg notch
  gives r^-0.456).
- **Cache:** every round is an ordinary cached solve (its case = yours + `size_field`: the sha of
  `<cache>/_sizefields/<sha>.npz`); the loop's record is `<cache>/_adapt/<key>/adapt.json`, so a rerun replays at once.
- **Settings** (`tools/fe/adapt.py` `DEFAULT_ADAPT`): `tol_pct` 3, `max_rounds` 7, `h_min`, `frac` 0.6, `tau` 0.03,
  `grade` 0.8, `max_nodes` 700 000 (the loop stops, not converged, before a round that would need more: on this PC
  keep it near 140 000 for 3 GB; on Winder 420 000 is about 15 GB), `min_cut`, `peak_halo`, `singular_ratio`, `focus_frac`, `focus_cut`.
- **Result:** the last round's Result, plus `r["adapt"]` (`status`, `reason`, `rounds` with key, nodes, peak, place, h at
  the peak, change, time, memory each) and `r["converged"]`, `r["convergence"]`. The summary prints an `adaptive` line.
- **Round 0 too coarse for a small load or support patch** ("matches no face"): the loop halves `h` once and retries;
  a selector written against a hand mesh (a support ball off the part that only a coarse face reaches) may need its
  ~1 mm load-zone sizing balls kept in `fields` (FE-AUTOREF did that for FE-CAM and FE-1212).
- Not with `background=True`: run the script itself in the background, one line per round is printed (`[adapt] ...`).
- Checks (`tools/fe/test_fe.py`, `tools/fe/adapt_cases.py`): Kirsch with no hand ball, Kt 3.061 vs 3.03 (+1.0 %),
  3 rounds; stepped bar shoulder fillet r 5, 214.6 MPa = Kt 2.146 vs Peterson 2.09 (+2.7 %) and vs the hand mesh at
  h 0.06 -0.04 %; sharp step: 167.5 -> 327.6 -> 567.1 MPa flagged singular. Real cases (`docs/fe/autoref/results.json`): FE-CAM
  497.1 MPa vs hand 498.3 (-0.24 %), FE-1212 332.2 MPa vs hand 334.3 (-0.6 %, 0.50 mm away on the same H1 root; 9 rounds on Winder, 295 s, 90 421 nodes, 1.67 GB; edge 211 masked as unresolved at h_min), both at the hand peak's place.

## Defaults, settings and what to report
- Mesh: h = diagonal/25 unless given; `refine=[{"at", "r", "h"}]` local sizes; `fields=["gmsh MathEval expr"]`.
  **Two-density check built in** (`converge=True`): after the first solve it refines a ball at the peak (h/4 there,
  then half again) and reports the change; over 5 % = "NOT converged" (a sharp corner is singular: register it in
  `not_converged`, never quote it as a finite stress). `h_peak=` sets the finest size (must be strictly smaller than any
  covering `refine`/`fields` lock: `fe.solve` verifies local tet/node growth and edge-length reduction near `peak_at`
  and flags fake unrefined `< 5 %` checks as `NOT converged`). When comparing two separate `converge=False` runs across
  multiple spots, call `fe.check_convergence(r_coarse, r_fine, at=spot_B, tol_pct=5.0)` — it rejects identical keys or
  unrefined local meshes with `FEError`.
- The peak is read away from clamped faces (one element) and inside `peak_in`. Whenever `peak_in` is used, `fe.solve`
  also computes and prints `r.unmasked_peak` on the same body (`vm`, `at`, `dist_to_clamp_mm`, `dist_to_contact_mm`) and
  emits a loud `WARNING` if an unmasked interior peak outside `peak_in` exceeds the `peak_in` value. Allowable:
  `allowable=` or the material's Sy.
- Contact: slave = the convex/finer side; penalty k = 20 × E (printed penetration should be ≪ the contact width); limit
  contact surfaces to where they can touch (whole-part contact surfaces cost 10× in time). Nonlinear cases are flagged
  "NOT linear": re-run per load, never scale.
- Multi-part / multi-load scripts (5+ solves, 90 min session cap, ≤ 2.8 GB MSI RAM): run Winder solves sequentially
  (Winder already uses 6 OpenMP threads per CalculiX job) wrapped in `fe.checkpoint_solve("docs/fe/<study>/ckpt.json",
  slot_name, case, post_fn=extract_spots)`. Each finished solve writes its `fe_key` and spot numbers atomically and
  frees arrays (`gc.collect()`), so reruns or post-processing edits resume in milliseconds without re-meshing.
- Report: peak, where, u and margin, the convergence line, `r.reaction_audit` equilibrium & stabilizer shares, the
  supports and loads you assumed, `simulated`.
- Meshing failures it catches (one line, then a retry): a body left without elements, a flat element ("near (x, y, z)": a
  sliver facet of a cut twin part; add `refine=[{"at": that point, "r": 3, "h": 0.3}]`).
- Memory: meshing stops itself past 2.8 GB (`PX2_FE_MEM_GB`); ccx memory is printed. Cache: `C:\PX2work\fe_cache\<key>`.
- Winder's queue has two lanes (12-21; a PC that solves for itself: see "Which PC solves"): a short solve (about 5 min or less, a few GB) runs beside a long one instead
  of waiting behind it. `fe.solve` sends the node count and whether the case is nonlinear; nothing to do in a script.
- In-house Python FE (PARDISO station caches and the like) that peaks above 3 GB (`mem_class: heavy` in the queue): run it with
  `tools/fe/pyjob.py` (`python -m tools.fe.pyjob <script> --peak-gb <GB> --in <file> --out <path> --code <dir>`).
  It runs the committed code on Winder and brings the outputs back, checksummed, to the paths a local run writes;
  when Winder is away or the code is uncommitted it runs here behind `tools/fe/memgate.py`, which starts a job from
  its own peak (free commit >= 1.2 x peak + 4 GB, available RAM >= 0.5 x peak + 1 GB), not an "8 GB free" window.
  Scripts must reach the cache through `settings()["cache"]`, never a hard-coded path.


## Which PC solves (SOLVE-HOST, 12-28)
`where="winder"` means "the solve PC". Which one that is stands in `C:/PX2work/run2_state/solve_host.json` (not in git):
`{"host": "<alias in the ssh config>", "ssh_config": "<path>", "threads": 8, "ram_gb": 32}`, all four required.
- Order per value: environment (`PX2_FE_SSH_HOST`, `PX2_FE_SSH_CONFIG`, `PX2_FE_THREADS_WINDER`, `PX2_WINDER_RAM_GB`), then the
  file, then Winder (6 threads, 16 GB). No file = Winder. A file that is there but unusable stops every call with one line.
- Read once per process: a change counts from the runner's next start.
- `r["pc"]` (and the runner's log line, `pc=NAME`) is the computer that solved; results from before have no `pc`. The PC is
  not in the cache key, so a stored result is found whichever PC solved it. To force a solve, set `PX2_FE_CACHE` to an
  empty folder: the runner's queue is in the cache folder too, so such a solve goes straight over ssh, past the runner.

**A PC that solves for itself (12-31).** The switch is `winder_away.json` in `<cache>/_winder_queue/`: `{"from": "<local time>", "note": "..."}`.
- From that time the runner (`run2/coord/winder_runner.py`) runs every solve here. Scripts keep `where="winder"`: same queue, same
  cache key. `where="local"` skips the queue and has a key of its own. The runner must be up: without it a solve still tries ssh.
- In order (priority, then age), no short lane. **A second solve runs beside the first when the PC has the room**
  (`room_beside`), else it waits and nothing behind it overtakes; never three. Room means all of these:
  - the two careful peaks add up to at most installed RAM less 20 GB (`PC_RESERVE_GB` in `memgate.py`: about 8 for SolidWorks
    at work, 6 for Windows and the sessions, 6 for the tests): 11.7 GB on a 32 GB PC, nothing on a 16 GB PC (one at a time);
  - free commit >= 1.2 x p + 4 GB and available RAM >= 0.5 x p + 1 GB, p = what both may still ask for;
  - twice the threads of one solve are within the PC's.
  Careful peak = the expected one x 1.6 (declared), 1.7 (last run), 1.8 (guessed by size, linear) or 2.7 (nonlinear), at least 1.5 and at most 12 GB.
- **A solve here looks at the free memory first** (`where="local"` and the runner's, SOLVE-GUARD) and starts once it fits (`memgate.wait_for_room`):
  the same two conditions, p = its careful peak + what every CalculiX already running here may still take (careful peak
  less what it holds; one that gave no careful peak counts at what it holds). The peak is guessed as for the queue
  (`ccx.predict`, `careful_peak`), at least 1.5 GB. One process at a time looks and starts, so two that start together count each other.
  - It says so: "solve <name> waits for memory: needs ..., free ...", again every 5 min. A cached result never waits.
  - Never for good: after 15 min with nothing else solving, its expected peak is enough; after 60 min it ends with an error.
- Threads, for each solve: `PX2_FE_THREADS`, else `solve_threads` in `C:/PX2work/local.json`, else 4.
- A solve past 12 GB of committed memory is stopped (`WINDER_MAX_GB`, the same on either PC): "the solve grew past 12 GB on
  <PC> and was stopped so Windows does not run out: fewer nodes, less contact, or a smaller cut-out".
- `tools.fe.pyjob` jobs run here too, behind `memgate.py`; a peak above installed RAM
  less the same 20 GB, never under 6 GB (`local_max_gb()`: 11.7 GB on a 32 GB PC, 6 on 16), is refused: make the job smaller.

## Winder safety (incident 12-05)
An unescaped `"\f"` in a hand-typed Python string (`"...C:\PX2work\fe_jobs\dbg1"`) became a form feed, which cmd
reads as a space: `rmdir /s /q C:\PX2work<FF>e_jobs\dbg1` deleted **all of C:\PX2work on Winder** (the coordinator
reinstalled the solver). Since then every remote delete goes through `tools/fe/ccx.py: remote_rmdir`, which refuses
anything but `C:\PX2work\fe_jobs\<letters, digits, _ ->` before a command is built (tested with the `\f` path). **Never
send your own delete or `cmd /c cd X && ...` to Winder** (`&&` runs in the outer shell, in the home folder); use
`fe.solve(where="winder")`, which copies in, runs, copies back and cleans up its own job folder.
