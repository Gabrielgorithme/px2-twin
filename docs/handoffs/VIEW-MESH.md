# VIEW-MESH handoff: the solved FE mesh on the twin, like Ansys "Show Mesh"

**Outcome.** A **Mesh** toggle (Off / On, off by default) sits in the workstation's More panel directly under the
Colour row (Effort / FE stress / Materials), and the same switch is the **"FE mesh (solved element edges)"** checkbox
in the overlay list of the Inspect drawer and of the main viewer, right under "FE stress (3D per-vertex)". `?femesh=1`
turns it on from the URL. When on, every part with a 3D FE field draws the outer corner edges of **its own solved
CalculiX C3D10 mesh** (from `fe_cache`, the exact solve behind its `data/fe_fields` entry, no remesh), for the load
case the FE colours use at the current sample, posed with the part.

Labels: the meshes are `simulated` artefacts (the solves as registered); every distance, count, byte and time below is
`measured`.

## How it works

- `tools/fe/mesh_edges.py` (`python -m tools.fe.mesh_edges`, about one minute, no solve): for every manifest target
  (the same `target_list` as `twin.export_all`), the solve's body is read from the FE cache, its boundary faces (owned
  by one tet) found, and the three **corner** edges of each kept (mid-side nodes are not separate edges). Nodes get the
  field mapping's transform: `mirror_y` about `mirror_y0`, `mirror_z`, then `translate_B`; frame B at the export pose,
  the frame of the viewer's part geometry. Each edge is stored once.
- Files, at the top level of `data/fe_fields/` (not in a part folder, so `/api/fe_fields` discovery is untouched):
  `fe_mesh.json` (index: part -> load case -> mesh id, per-mesh counts, the checks) and per mesh
  `fmesh_<id>.pos.f32` (corner nodes, float32) + `fmesh_<id>.edge.u16` (endpoint pairs). The id is a hash of the
  bytes, so a mesh shared by several cases (the retainers' and holders' three cases, the knobs) is written and fetched
  once. **54 meshes for 40 parts, 11.62 MB in total** (largest: a clipped riser, 57,278 edges).
- `px2_twin/web/3d/fe_mesh.js`: on the first toggle it fetches `fe_mesh.json`, then each part's mesh as it is needed.
  Lines are WebGL 1-pixel `LineSegments` (crisp at any zoom), in their own group; before every render their matrix is
  copied from the part mesh's matrix, the same pose path as the TWIN-EDGE outlines (`looks.js syncOutlines`), so the
  mesh follows the part through the cycle. A view-space pull of 0.15 % of the eye distance keeps them in front of the
  part's own faces. No raycast (picking stays on the parts). Colour: **#cfd6de at 0.55 opacity on dark and black
  backgrounds**, #1b2129 at 0.5 on light ones (chosen from the scene background's luminance, so it follows the theme
  and the main viewer's looks).
- Submodel and assembly solves: the mesh drawn is the solve the field came from. Where that solve's body is larger than
  the twin part (Decision 2), only the faces lying on the twin part are drawn.

## Checks (thresholds fixed in `tools/fe/mesh_edges.py` before the first export)

- **Position:** distance from every exported edge midpoint to the twin part's GLB surface, **p95 <= 0.25 mm and
  max <= 1.0 mm** (FE-EXPORT accepted twin-vertex-to-FE distances up to 0.855 mm). The median (p50) must be <= 0.01 mm
  on every part: a missed mirror, shift or pose moves the median by millimetres.
- **Count:** exported edges = (3F + B)/2 for the F drawn boundary faces and B border edges (B = 0 on a closed surface),
  and = the unique edge count read back from the written files; every unclipped part has B = 0 (closed solid).

| Part | Meshes (cases) | Edges | p50 / p95 / max midpoint-to-twin (mm) | Count | Position |
|---|---|---|---|---|---|
| ArmSpacer#1 | 1 (1) | 5985 | 0.0006 / 0.8511 / 2.0850 | ok | FAIL (known: FE body +4.4 % area) |
| BottomCylLimbRetainer#1 | 1 (3) | 22677 | 0.0051 / 0.0240 / 0.0668 | ok | pass |
| BottomCylLimbRetainer#2 | 1 (3) | 22803 | 0.0050 / 0.0238 / 0.0668 | ok | pass |
| CableKnob#1 | 2 (3) | 21354/21378 | 0.0062 / 0.0929 / 0.1914 | ok | pass |
| CableKnob#2 | 2 (3) | 21351/21387 | 0.0061 / 0.0931 / 0.1914 | ok | pass |
| EccentricBush#1 | 1 (1) | 19416 | 0.0000 / 0.0053 / 0.0163 | ok | pass |
| EccentricBush#2 | 1 (1) | 19416 | 0.0000 / 0.0053 / 0.0163 | ok | pass |
| FrontLimbHolder#1 | 1 (3) | 22620 | 0.0000 / 0.0053 / 0.0471 | ok | pass |
| FrontLimbHolder#2 | 1 (3) | 21327 | 0.0000 / 0.0062 / 0.0471 | ok | pass |
| LeftCam#1 | 3 (3) | 21732/19851/21696 | 0.0051 / 0.0783 / 0.4441 | ok | pass |
| LimbClamp#1 (clipped) | 1 (1) | 21630 | 0.0000 / 0.0252 / 0.4045 | ok | pass |
| LimbClamp_Lower#1 (clipped) | 1 (1) | 21630 | 0.0000 / 0.0256 / 0.4045 | ok | pass |
| MirrorLeftCam#1 | 3 (3) | 21696/19851/21732 | 0.0052 / 0.0786 / 0.4441 | ok | pass |
| MirrorLimbClamp#1 (clipped) | 1 (1) | 21630 | 0.0000 / 0.0252 / 0.4045 | ok | pass |
| MirrorLimbClamp1_Lower#1 (clipped) | 1 (1) | 21630 | 0.0000 / 0.0256 / 0.4045 | ok | pass |
| MirrorSliderBody_MidPlateV2#1 | 1 (1) | 33507 | 0.0000 / 0.0144 / 0.3065 | ok | pass |
| MirrorSliderBody_OutPlateV2#1 | 1 (1) | 21735 | 0.0000 / 0.0159 / 1.8060 | ok | FAIL (known: FE corners off the final plate) |
| NutV2#1 | 1 (1) | 10194 | 0.0000 / 0.0218 / 0.1774 | ok | pass |
| PlateArm#1 | 1 (1) | 24441 | 0.0000 / 0.0363 / 0.3317 | ok | pass |
| PlateArm_ M#1 | 1 (1) | 24657 | 0.0000 / 0.0297 / 0.3465 | ok | pass |
| PlateMidarmV2#1 | 1 (1) | 36774 | 0.0001 / 0.0200 / 0.1274 | ok | pass |
| PlateMidarmV2_M#1 | 1 (1) | 36552 | 0.0001 / 0.0198 / 0.1273 | ok | pass |
| PlateSliderV3#1 | 1 (1) | 18969 | 0.0000 / 0.0146 / 0.0542 | ok | pass |
| PlateSliderV3_M#1 | 1 (1) | 18726 | 0.0000 / 0.0139 / 0.0542 | ok | pass |
| RearLimbHolder#1 | 3 (3) | 34071/34791/34461 | 0.0000 / 0.0239 / 0.0858 | ok | pass |
| RearLimbHolder#2 | 3 (3) | 34806/34443/34155 | 0.0000 / 0.0239 / 0.0858 | ok | pass |
| RiserLeft#1 (clipped) | 2 (2) | 56283/57278 | 0.0004 / 0.1350 / 0.4807 | ok | pass |
| RiserRight#1 (clipped) | 2 (2) | 57278/56283 | 0.0004 / 0.1350 / 0.4807 | ok | pass |
| Sear#1 | 1 (1) | 10782 | 0.0005 / 0.1009 / 0.7049 | ok | pass |
| SliderBody_MidPlate2#1 | 1 (1) | 39111 | 0.0000 / 0.0097 / 1.8410 | ok | FAIL (known: FE corners off the final plate) |
| SliderBody_MidPlate2#2 | 1 (1) | 39111 | 0.0000 / 0.0097 / 1.8410 | ok | FAIL (known, as #1) |
| SliderBody_MidPlateV2#1 | 1 (1) | 33507 | 0.0000 / 0.0144 / 0.3065 | ok | pass |
| SliderBody_OutPlateV2#1 | 1 (1) | 21735 | 0.0000 / 0.0159 / 1.8060 | ok | FAIL (known, as the mirror) |
| Tensioner#1 | 3 (3) | 40908/26337/40842 | 0.0002 / 0.5940 / 2.3579 | ok | FAIL (coarse twin, see below) |
| TopCylLimbRetainer#1 | 1 (3) | 23649 | 0.0055 / 0.0219 / 0.0733 | ok | pass |
| TopCylLimbRetainer#2 | 1 (3) | 24066 | 0.0054 / 0.0217 / 0.0733 | ok | pass |
| TopCylLimbRetainer#3 | 1 (3) | 23859 | 0.0055 / 0.0218 / 0.0733 | ok | pass |
| TriggerLeft#1 | 1 (1) | 15741 | 0.0000 / 0.0227 / 0.1988 | ok | pass |
| TriggerReleaseBlock#1 | 1 (1) | 4182 | 0.0002 / 0.0139 / 0.0494 | ok | pass |
| TriggerRight#1 | 1 (1) | 15741 | 0.0000 / 0.1796 / 1.7328 | ok | FAIL (known: FE body +1 % area vs its GLB) |

**Count: 54 of 54 meshes pass. Position: 32 of 40 parts pass; 8 fail on max (6 of them pass p95), with the median
<= 0.0062 mm on all 40**, so no pose, mirror or shift error exists anywhere. The 8 failures are the FE bodies
FE-EXPORT already documents as differing from the twin part (its coverage table, `display_mesh_note`): ArmSpacer
(+4.4 % area), OutPlateV2 x2 (FE corners up to 0.86 mm off the final plate), MidPlate2 x2 (1.62 mm), TriggerRight
(+1 % area vs its GLB), and the Tensioner. The Tensioner's twin is coarse (3,808 triangles on an S-curved part): both
its halves give the same p95 (0.593 / 0.589 mm), so the reflection is right, and FE-EXPORT measured the twin vertices
within 0.446 mm of the FE solid; the midpoints of the fine FE edges sit up to 2.36 mm off the twin's long flat facets.
On those 8 parts a few edges dip into, or float just off, the grey twin surface where the two geometries differ.
Nothing was changed to make them pass; `test_view_mesh.py` reports them by name and still asserts the median.

Not drawn: the four limbs (FE-LIMB beam field, no solved 3D mesh exists, `no_mesh` in the index).

## Default load and budgets with the toggle off

- `/api/fe_fields` (the default catalogue) references no mesh file (`test_default_catalogue_references_no_mesh_file`);
  the new files are top-level, and `discover_fe_fields` only walks part folders, so its response is byte-identical.
- Browser, toggle off: **0 requests** to `fe_mesh.json` or `fmesh_*` (resource timing), the overlay is off by default.
  The draw loop runs `syncFeMesh` only `if (S.feMesh?.on)`: with the toggle off the frame does one property test more.
  The only new default download is `fe_mesh.js` itself (the page's code changed, the data did not).
- `test_fe_tex.py` and `test_perf.py` (the FE self-test and perf budgets) are run unchanged on this branch: results in
  "Checks run".

BROWSER_RESULTS_PLACEHOLDER

## Decisions

1. **Edges from the solve's own boundary faces, corner edges only, transformed exactly as the field mapping**
   (`target_list` and the mirror / shift order copied from `twin.export_all` / `map_to_twin`). Alternatives: the
   display-mesh surfaces (only 16 parts have one; FE-EXPORT Decision 12 turned most off) or remeshing the twin (not the
   solved mesh). The spec asks for the exact solved mesh.
2. **Fused-assembly solves clipped to the twin part.** RiserLeft/RiserRight were solved as the riser fused with its two
   retainers and two holders (FE-RISER), the LimbClamps fused with the LimbClampSpacer (FE-BOW). Drawn whole, the
   riser mesh sat over the retainers and holders, which draw their own meshes (p95 29.6 mm, unclipped first run). Only
   the boundary faces with all three corners within 0.5 mm of the twin part are drawn (riser 37,324-37,978 of
   80,848-81,880 faces; clamp 14,380 of 14,824); the count check then uses border edges. This is the spec's "show the
   submodel mesh where it applies". It is a named list of six parts in `CLIP_TO_TWIN`, each with its reason; every
   other part is drawn whole so its position check still catches a pose error. Alternative: draw the whole assembly
   mesh (wrong part shown) or drop those parts (Gabriel's risers lose the mesh).
3. **Symmetric half model drawn whole** (Tensioner, `sym_y` -0.05): the half and its reflection, without the faces
   on the symmetry plane, as the field mapping reflects the twin across the same plane. Alternative: draw the half
   only (half the part bare).
4. **One mesh per part at a time: the case the FE colours pick** (`FEStressView.pickSummary`, so a case override or a
   dry-fire sample switches the mesh with the colours). The FE colours do not have to be on.
5. **Data at the top level of `data/fe_fields/`**, not in the part folders, so the default catalogue, its tests and
   the FE self-test do not see it. One index file, binary node/edge files deduplicated by content hash (54 files
   pairs instead of one per case).
6. **Theme colour from the scene background's luminance** (< 0.35: light #cfd6de at 0.55; else dark #1b2129 at
   0.5), not from the workstation's CSS class, so the main viewer's looks get it too.
7. **Not remembered across page loads** (unlike the theme): off by default on every load, so a page opened later never
   fetches 11.6 MB unasked. The lighter "picked part only" mode was left out (optional in the spec).

## Checks run

TESTS_PLACEHOLDER
