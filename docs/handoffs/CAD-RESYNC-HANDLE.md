# CAD-RESYNC-HANDLE: the folding handle is in the twin; merges through CAD-RESYNC-BOW

## Result (session 1, 2026-12-29)
Status: continue. Complete on this branch except one open check (frame time); merges through CAD-RESYNC-BOW (coordinator, option c: no exemption, no stamping).
- The twin's front page (p2_sized) shows the folding handle: down at rest and in the shot, folded while cocking, in the timeline and in Play. The fold is a **display rule, not a simulation**, marked so in the page.
- `cad_stale` lists no part file of the handle. It still lists `A. Handles.SLDASM`, which POSTS-SCREWS-CAD saved again without moving any handle part.
- Draw force, latched force and bolt energy are identical to main (table).
- The arm clears the folding handle by at least 18.6 mm over the whole cocking stroke. Left down, the handle would be hit.
- All drawn parts weigh 94 g less.
- **Open: frame time within 5 % is not shown.** Moving frames read +13.6 % (95 % range -6 to +27) in the last run and +1.6 % (-20 to +23) in the one before; draw calls are up 11 %. Load time shows no increase.
- The handle's shapes and places come from saved exports and reads of 12-28 (SolidWorks was not opened here). Every other part is the 12-27 read, so this branch does not show the bow edits made since.
- Audit first: `test_handle_fold.py`, the test edit in `test_motion.py`, `data/cad_sync/records/2026-12-28_resynchandle.json`.

## Numbers
| Quantity | Main | This branch | Label | Source |
|---|---|---|---|---|
| Peak draw force | 364.30 N | 364.30 N | simulated | `docs/cad/CAD-RESYNC-HANDLE/bow_old_new.json` |
| Latched force | 364.22 N | 364.22 N | simulated | same |
| Bolt energy, 190 gr (154 / 250 / 400) | 12.47 J (11.77 / 13.23 / 14.16) | the same | simulated | same |
| Mass, all drawn parts | 2131.9 g | 2038.0 g | CAD volume x density, not weighed | `mass.json` |
| Mass, handle | 644.0 g | 550.2 g | same | same |
| Centre of gravity x / z, handle down | -228.29 / 3.39 mm | -224.12 / 6.54 mm | same | same |
| Centre of gravity x / z, folded | none | -239.90 / 15.20 mm | same | same |
| Least gap arm to folding handle | none | 18.6 mm (lever at -23.7 deg) | simulated, geometry | `fold_clear.json` |
| Least gap grip to the bow's fixed parts | none | 0.23 mm down (outer plate), 8.59 mm folded | simulated, geometry | same |
| Folded end place against the CAD | none | within 0.0001 mm | computed against the CAD read | `fold_rule_px2_2026-12-27.json` |
| Mesh file | 8.74 MB, 288 854 faces | 9.68 MB, 313 294 faces | counted | `mesh_set.json` |
| Draw calls / triangles | 317 / 311 156 | 353 / 335 596 | counted | `speed.json` |
| Page load, wall time, 24 pairs | 2.99 s | 2.64 s; paired -8.4 % (-14.0 to +0.4) | measured, busy PC | same |
| Moving frame, 24 pairs | 28.1 ms | 32.5 ms; paired +13.6 % (-6.2 to +26.5) | measured, busy PC | same |
| Still frame, 24 pairs | 5.95 ms | 6.60 ms; paired +5.0 % (-7.7 to +28.1) | measured, busy PC | same |

Speed, all runs: a first 6-turn run (its file was overwritten) read page load +9.4 %, load to ready +2.6 %. 16 turns: load +5.8 % (-25 to +16), moving +1.6 %, still +10.2 %. 24 turns, loads only: +1.2 % (-9 to +19). By mistake one run compared the new page with itself: it read -6 % moving (wall) and -8 to -10 % (CPU), so this PC cannot resolve 5 % at these counts.
Not in the arm check: strings and cables. Assumed: Alloy Steel for the new screws; HandleSpring has no CAD material (density 1.0 stands in); the woods weigh as Teak, the CAD's material (walnut is planned).

## Decisions
- 12-29 Decided: mesh set `px2_2026-12-27` updated in place, not a new set; the 224 other nodes keep vertices, faces, matrices and normals (under 1e-6).
- 12-29 Decided: the fold is driven by the drawn lever angle, between 12 and 62 deg from rest (assumed: you fold it by hand before the arm comes near); alternative a button, not allowed by the spec.
- 12-29 Decided: woods drawn in a walnut look. HandleMiddle keeps its 6061 shade although the CAD says 7075, so p2_pick's look does not change.
- 12-29 Decided: the 96 stress pictures and the cam check re-keyed with their own tools (`export_all`, `export-bc`, `cam_geom`); only the mesh hash differs from main.
- 12-29 Decided: old swivel rule of this set moved to `_archive/px2_twin/web/3d/twin/`; p2_pick keeps its swivel handle and rule.
- 12-29 **Test edit proposed to the coordinator:** `test_motion.py`'s swivel test ran on every served mesh and asks for HandleSwivel, which left the CAD. It now runs on sets that have that part; a new test demands exactly one of swivel or folding handle, with its rule file, on every served set; `test_handle_fold.py` holds the folding one to the CAD, the arm gap and the page. No threshold changed.

## For CAD-RESYNC-BOW
- **A. Handles hash.** Places here come from `2f9f9930febbd11096934b5826f32f373d7e333a8e3c79969de422680babcaf3`. POSTS-SCREWS-CAD saved `020ffe5763da440caf3c91fffe118df089ec15847eca37343c3ce8b30ac77ff7`; its whole-bow check (`docs/cad/POSTS-SCREWS-CAD/px2_compare.txt`, from that same 2f9f9930) lists no handle part among those moved over 0.001 mm, in both configurations. HANDLE-LOOK-CAD saves A. Handles and PX2 once more: **record the final hash after it**, and read the handle parts it changes again.
- **Rows still behind, and why:** `data/cad_sync/reference.json`, `data/meshes/px2_2026-12-27`, `docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-27.json`: bow files saved by BOW-EDITS-CAD, OTHER-EDGES-CAD and POSTS-SCREWS-CAD. Five sources are gone for good: MirrorExtLimbClamp, MirrorLimbClampSpacer, MirrorM3x8 Countersunk, MirrorM4 Nut, MirrorM4 Washer. The other stale rows are bow parts.
- **Run again after the read, in this order:** the mesh set (`docs/cad/CAD-RESYNC-HANDLE/mesh_set.py` shows how the handle was put in); `twin_partmap --build p2_sized --cam-faces data/cad_exports/2026-12-04_TWIN-13_raw/twin13_cams_allfaces.json`; `twin_cushions`; `checks/small_movers.py`; `checks/bolt_carriage.py`; `checks/handle_fold.py --mesh <set>`, then `payload.py` and `handle_fold.py --clear <payload> --out <json>`; the fields: `twin.export_all()` **then** `python -m tools.fe export-bc` (without it 20 fields lose a few support marks); `cam_geom.check_geometry_and_mirror()` into `docs/fe/cam/results.json`; `mass.py`; `bow_summary.py`; `speed.py C:/PX2work/main 24`.
- `sync.py` here is for this record only; do not run it again.

## Next steps
Complete, merges through CAD-RESYNC-BOW, which also settles the frame time: measure on the final mesh with the PC quiet; if over 5 %, draw the handle's small screws and pins with fewer parts or a coarser mesh.
