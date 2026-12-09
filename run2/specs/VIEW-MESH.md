# Spec for VIEW-MESH: show the FE mesh on the twin, the way Ansys or Abaqus shows it

Added 2026-12-09 by the coordinator. Gabriel asked for a visible "mesh display" option that shows the FEA mesh as he
would see it in Ansys or similar.

### What Gabriel should see
- A **"Mesh" toggle** next to the FE controls in the workstation's FE or Inspect drawer, and in the main viewer.
  It is visible and off by default.
- When it's on, every part that has an FE field shows **its own solved mesh's element edges** on its surface: the
  outer faces of the CalculiX tetrahedra (C3D10 corner edges; mid-side nodes are not drawn as separate edges). The
  edges are thin, dark, and stay crisp at any zoom, over the stress colours, the way Ansys "Show Mesh" looks.
- The mesh follows the part as it moves, using the same pose path as the part and its field.
- Optional, if cheap: a lighter mode with the edges only on the part under the cursor or the picked part.
- Parts with no FE show no mesh. Unsimulated parts stay plain grey.
- It works in every theme: on black the edges are light, for example #cfd6de at partial opacity.

### Data
- Take the mesh from the solved case: the CalculiX `.inp` or the cached results behind each `data/fe_fields`
  entry (`tools/fe`, `fe_cache`). Use the exact mesh the field came from, not a remesh.
- For a submodel field, show the submodel mesh where it applies, and say how.
- Export each part's **surface edge set**, once per mesh, in the twin's frame with the same transform the field mapping
  uses. Use a compact binary format next to the fields, deduplicated: several cases share one mesh. Loading is
  **lazy**: nothing is fetched until the toggle is turned on.
- State the total size. With the toggle off, the default page load and the FE self-test budgets must not change.

### Checks (numbers, not pictures)
- For each part, the exported edges sit on the twin part's surface: report the distance from the edge midpoints to the
  twin mesh (p95 and max) against a threshold stated up front, so a pose or transform error shows.
- The edge count per part equals the solved mesh's outer-face edge count.
- With the toggle off: byte-identical default load and unchanged FE self-test budgets (`test_fe_tex`, `test_perf`).
  With it on: frame time stated, within the existing perf budget or reported plainly.
- At most one screenshot, for your own check.

### Acceptance
- The Mesh toggle shows the true FE mesh edges on every part that has an FE field, posed with the part, in every
  theme. It loads lazily.
- The position and edge-count checks pass at the thresholds stated. Default load and the self-test and perf budgets are
  unchanged with the toggle off.
- `docs/handoffs/VIEW-MESH.md` with `## Decisions`.
