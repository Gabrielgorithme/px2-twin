# Spec for FE-DMESH: FE parts drawn on the FE mesh's own surface, so the stress picture is true

Added 2026-12-06 by the coordinator. Part of the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, read sections 1 (F2), 2,
4 (FE-DMESH) and 6). Needs GPU-1 merged, and FE-CAM and FE-TRIG finished (they write fields and may edit the
exporter).

### Why
The twin's part meshes come from CAD tessellation: points on edges and holes only. On the demo plate
(`SliderBody_MidPlateV2#1`, 2,684 vertices) 80 % of the surface is in triangles with an edge over 10 mm, the longest
233 mm (measured). The colour on a flat face is stretched between far-apart edge points: the stress shown mid-face is
invented. The FE solve has a fine surface mesh with a real value at every node. Draw that.

### The method is decided, and the core is written
`docs/fe/twin_gpu/fe_backend_reference.py`, function `fe_surface(tets, full)`: run on the demo study, it gives 39,768
vertices and 79,584 triangles at `full`, 9,924 and 19,896 at `lite`, closed, area within 0.04 % of the twin mesh.
Splitting the twin mesh's triangles was tried and rejected (numbers in that file's header). Do not redo that choice.

### Work
1. Exporter (`tools/fe/twin.py`, used by `python -m tools.fe export-all`): for each registered study and part, from
   the FE cache (`fields.npz`: `nodes`, `tets`, `body`, `vm`, `stress`): keep the tets of the entry's `body`, call
   `fe_surface` at both levels, renumber the used nodes so the corner nodes come first (then `lite` uses a prefix of
   the vertex list), mirror in y for `mirror_parts` (and flip the triangle winding there). Write next to the field,
   all additive:
   - `<case>.dmesh.json`: `format: "px2.fe_dmesh"`, `version`, `fe_key`, `glb_sha256`, `n_lite`, `n_full`, triangle
     counts, file names, hashes;
   - `<case>.dmesh.pos.f32` (positions, frame B), `<case>.dmesh.lite.u32`, `<case>.dmesh.full.u32` (triangles);
   - `<case>.dmesh.u.f16`: `vm / allowable` **at the nodes themselves**, no interpolation;
     `<case>.dmesh.vm.f16`; for each basis `<case>_basis_<i>.dmesh.stress.f16` when the field has tensors;
   - in the field's own `.json`: `"display_mesh": "<case>.dmesh.json"` and the not-converged and (later) held
     vertex lists resolved on the display vertices with the existing `_resolve_not_converged`.
   The v1.1 files on the twin vertices are still written unchanged. `export-all` stays incremental: nothing is
   rewritten when `fe_key` and `glb_sha256` are unchanged.
2. Export self-checks (fail the export, with a plain message): the display surface is closed (every edge used by
   exactly two triangles); its area is within 0.5 % of the twin part's; every display vertex lies within 0.1 mm of
   the twin part's surface (catches a wrong frame or a wrong body).
3. Catalogue and endpoint (`px2_twin/twin/fe_fields.py`, `api/server.py`): each field summary lists the display-mesh
   URLs when they exist; the read-only file endpoint serves the new extensions; the path guard is unchanged.
4. Viewer (`fe_stress.js`): when a field has a display mesh, fetch it with the field. Build one
   `BufferGeometry` per (part, case, level): positions and index only, kept indexed (so `gl_VertexID` is the
   display vertex number and `feU`, `feFlag` and the tensors attach as they are). Lighting: the display materials
   set `flatShading = true`, which takes the surface direction from the triangle itself and needs no normals. Do
   not use `toCreasedNormals`: it un-indexes the geometry, six times the vertices. (Curved faces then show the FE
   facets, about 1 mm wide; say in the handoff how it looks in numbers of facets across the smallest fillet.)
   While FE colours are on, that part's mesh uses the display geometry; when FE
   colours go off, or the case has no display mesh, it gets its twin geometry back. Outline lines keep the twin
   geometry always. Level: `full`, or `lite` when `isSmallScreen()` or `isSoftwareRenderer()` (`polish.js`), and a
   URL flag `fedetail=lite|full` to force it.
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
- A v1.1 field folder without display-mesh files still loads and draws as before.

### Output
`docs/handoffs/FE-DMESH.md`: per exported part the vertex and triangle counts at both levels and the three
self-check numbers; before/after of the demo part; `## Decisions`.
