# Spec for FE-DMESH: FE parts drawn on the FE mesh's own surface, so the stress picture is true

Added 2026-12-06 by the coordinator. Part of the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, read sections 1 (F2), 2,
4 (FE-DMESH), 6 and 9). Needs GPU-1 and FE-LIVE merged, and FE-CAM and FE-TRIG finished (they write fields and may
edit the exporter). Amended 2026-12-06 evening for Gabriel's goal of about 15 FE parts shown live: one mesh per FE
mesh shared by its load cases, small files, picking kept cheap (the amended items are marked **[15]**).

### Why
The twin's part meshes come from CAD tessellation: points on edges and holes only. On the demo plate
(`SliderBody_MidPlateV2#1`, 2,684 vertices) 80 % of the surface is in triangles with an edge over 10 mm, the longest
233 mm (measured). The colour on a flat face is stretched between far-apart edge points: the stress shown mid-face is
invented. The FE solve has a fine surface mesh with a real value at every node. Draw that.

### The method is decided, and the core is written
`docs/fe/twin_gpu/fe_backend_reference.py`, function `fe_surface(tets, full)`: run on the demo study, it gives 39,768
vertices and 79,584 triangles at `full`, 9,924 and 19,896 at `lite`, closed, area within 0.04 % of the twin mesh.
Splitting the twin mesh's triangles was tried and rejected (numbers in that file's header). Do not redo that choice.

`docs/fe/twin_gpu/fe_live_reference.js` **[15]**: `pickOnTwinGeometry`, `restorePick` and `scaleTest15`, run on
the live page with 15 parts of 40,000 vertices and three load cases each: after each case was shown once, 300 case
switches and scale changes made zero uploads; a frame took about 2 ms; a click took 26 to 39 ms on the fine
surfaces and 1 to 2 ms with the pick override, same hit point. Copy them.

### Work
1. Exporter (`tools/fe/twin.py`, used by `python -m tools.fe export-all`): for each registered study and part, from
   the FE cache (`fields.npz`: `nodes`, `tets`, `body`, `vm`, `stress`): keep the tets of the entry's `body`, call
   `fe_surface` at both levels, renumber the used nodes so the corner nodes come first (then `lite` uses a prefix of
   the vertex list), mirror in y for `mirror_parts` (and flip the triangle winding there). The renumbering is
   fixed: corner nodes by rising FE node number, then mid-side nodes by rising FE node number, so the same FE mesh
   always gives the same bytes. Write next to the field, all additive:
   - **[15] the mesh, once per FE mesh, named by its content:** `key` = first 12 hex digits of the SHA-256 of the
     position bytes followed by the `full` triangle bytes. `dmesh_<key>.json` (`format: "px2.fe_dmesh"`, `version`,
     `key`, `glb_sha256`, `n_lite`, `n_full`, triangle counts, file names), `dmesh_<key>.pos.f32` (positions,
     frame B), `dmesh_<key>.lite.u16`, `dmesh_<key>.full.u16` (triangles; `.u32` instead when that level has more
     than 65,535 vertices). A mesh file whose key already exists is not written again. Load cases solved on the
     same FE mesh (latched, shot peak, dry fire of one part) therefore share one set of mesh files;
   - per case, the values only: `<case>.dmesh.u.f16`: `vm / allowable` **at the nodes themselves**, no
     interpolation; `<case>.dmesh.vm.f16`; for each basis `<case>_basis_<i>.dmesh.stress.f16` when the field has
     tensors;
   - in the field's own `.json`: `"display_mesh": "dmesh_<key>.json"` and the not-converged and (later) held
     vertex lists resolved on the display vertices with the existing `_resolve_not_converged`.
   Sizes for the demo part: mesh 477 kB of positions + 477 kB of triangles at `full` (the 32-bit triangles of the
   first draft were 955 kB), 80 kB per load case.
   The v1.1 files on the twin vertices are still written unchanged. `export-all` stays incremental: nothing is
   rewritten when `fe_key` and `glb_sha256` are unchanged.
2. Export self-checks (fail the export, with a plain message): the display surface is closed (every edge used by
   exactly two triangles); its area is within 0.5 % of the twin part's; every display vertex lies within 0.1 mm of
   the twin part's surface (catches a wrong frame or a wrong body).
3. Catalogue and endpoint (`px2_twin/twin/fe_fields.py`, `api/server.py`): each field summary lists the display-mesh
   URLs when they exist, with FE-LIVE's `?k=` (so nothing is downloaded twice); the read-only file endpoint serves
   the new extensions; the path guard is unchanged.
4. Viewer (`fe_stress.js`): when a field has a display mesh, fetch it with the field. **[15]** Build one
   `BufferGeometry` per (part, mesh key, level), shared by all load cases of that mesh: positions and index only,
   typed arrays laid directly over the downloaded buffers (no copy), kept indexed (so `gl_VertexID` is the
   display vertex number and `feU`, `feFlag` and the tensors attach as they are). A load case owns only its value
   attributes (and its basis texture). Changing the case shown (the phase moves from latched to shot) is
   `geometry.setAttribute("feU", record.attrU)` and the same for `feFlag`: no new geometry, and no upload once
   the case has been shown (measured). Lighting: the display materials
   set `flatShading = true`, which takes the surface direction from the triangle itself and needs no normals. Do
   not use `toCreasedNormals`: it un-indexes the geometry, six times the vertices. (Curved faces then show the FE
   facets, about 1 mm wide; say in the handoff how it looks in numbers of facets across the smallest fillet.)
   While FE colours are on, that part's mesh uses the display geometry; when FE
   colours go off, or the case has no display mesh, it gets its twin geometry back. Outline lines keep the twin
   geometry always. Level: `full`, or `lite` when `isSmallScreen()` or `isSoftwareRenderer()` (`polish.js`), and a
   URL flag `fedetail=lite|full` to force it.
   **[15] `lite` downloads a prefix.** The corner nodes come first, so at `lite` ask for only the first `n_lite`
   entries of each per-vertex file with a `Range` header (`bytes=0-<12 * n_lite - 1>` for positions,
   `2 * n_lite` bytes for a `.f16` value file, `12 * n_lite` for a basis tensor file). The file endpoint already
   answers 206 with the requested bytes (checked on the live server). On the phone that is a quarter of the data.
   **[15] Picking.** While the display geometry is on a mesh, call `pickOnTwinGeometry(THREE, mesh, twinGeometry)`;
   call `restorePick(mesh)` when the twin geometry comes back. A click then tests the CAD triangles as before.
   **[15] Loading order.** When FE colours are on: first the files of the load case of the current phase, for all
   parts at once (the browser runs about six downloads side by side); each part switches to its FE picture when
   its own files have arrived, without waiting for the others. Then the other load cases, one part at a time, when
   the page is idle. A part whose case for the current phase has not arrived shows what a loading field shows
   today, never another case's values.
5. A part that `animate.js` deforms (limbs) is refused: status "display mesh not used: this part bends in the
   animation". A part that only moves rigidly works as is (the pose is on the mesh object).
6. `docs/fe/CALCULIX.md`: the display-mesh files and the three export self-checks.

### Do not
- Touch `viewer.js`, `looks.js`, `effort.js`, `workstation.js`, `overlays.js` (the viewer line owns them).
- Interpolate anything onto the display mesh. Its values are node values.
- Change the legend's peak: it stays `governing_peak` from the field.

### Checks (numbers only)
- Demo part after export: longest display edge under 2.5 mm (1.98 measured); closed; area and distance checks pass.
- Display values equal the FE node values after float16 rounding, at every display vertex (backend test).
- The largest display value inside the solve's peak window equals `governing_peak.fe_vm_MPa` within 0.1 % if that
  node is on the surface; if it is not, the handoff says where it is.
- `export-all` twice: the second run writes nothing (test).
- Vertex probe (GPU-1's) passes on the display geometry at both levels; FE off gives the twin geometry back (vertex
  count read from the mesh); the outline of the part is unchanged (`ws_v/a/test_va_edge.py`).
- Same-run ratio: sample step with the display mesh at most 1.15 x the step without it.
- **[15]** `scaleTest15` (moved into `ws_v/a/fe_check.js`, run with the real FE materials through
  `opts.makeMaterial`, 12 single-load and 3 multi-load parts) passes in the headless browser: zero uploads and zero
  shader compiles in the 300 steady frames, the picture follows the case and the scale, pick difference 0.
- **[15]** Two load cases of one part exported from the same FE mesh give one set of `dmesh_<key>` files on disk
  (generated two-case export, backend test) and one geometry in the page (count of distinct geometries).
- **[15]** At `lite` the bytes downloaded for the demo part are at most 30 % of those at `full` (sum of the
  response sizes).
- **[15]** A click on a part that shows its display mesh selects the same part as with FE colours off, and the
  override ran (call counter).
- A v1.1 field folder without display-mesh files still loads and draws as before.

### Output
`docs/handoffs/FE-DMESH.md`: per exported part the vertex and triangle counts at both levels and the three
self-check numbers; before/after of the demo part; `## Decisions`.
