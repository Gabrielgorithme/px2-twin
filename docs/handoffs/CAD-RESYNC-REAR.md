# CAD-RESYNC-REAR: the handle's new rear, its strip and the sunk screws are in the twin

## Result (session 1, 2027-01-01)
Status: @@STATUS@@
- One read-only read of the bow (135 parts, 209 instances, rebuild clean, the 244 CAD files identical before and after). Every shape change belongs to HANDLE-REAR-CAD, HANDLE-SKIN-CAD, SCREW-HEADS-CAD or KNURL-REAL; no other was found.
- Mass of the bow 2031.19 -> 2045.92 g (CAD, not weighed).
- New mesh set `px2_2027-01-01_rear`. `cad_stale` exits 0: no row behind the CAD, no pending read, no Effort row on an old save.
- The strip (`HandleSeal`, soft printed part) is shown and moves with the lower handle. The fold stays as free as before: nearest 17.9 mm to the lever, 42.9 to the midarms, 139 to the carriage, same as before.
- Limb holders, riser halves and outer body plates: pictures and Effort rows on the saved shapes. Rear holder u 0.67 in shots, 0.57 in a dry fire (0.73, 0.66 before). Riser unchanged, 0.67.
- @@HANDLE@@
- Auditor first: "To judge", then `holder_shape.json` (holder solves taken over), then the accepts (`sync.py accept`).

## Shape changes since the last read (CAD-RESYNC-TRIM)
| Part | Volume mm3, old -> new | From |
|---|---|---|
| HandleSeal | new, 0.44 g | HANDLE-REAR-CAD |
| HandleBoneLeft / Right | 33812.8 -> 34440.4 / 40584.7 -> 41271.8 | same |
| HandleBowPiece | 15950.3 -> 16306.0 | same, and HANDLE-SKIN-CAD |
| HandleWoodLeft / Right | 5532.2 -> 5612.2 / 6335.0 -> 6415.5 | same, and KNURL-REAL |
| HandleStock, HandleLeft, HandleRight | 16146.8 -> 16094.3, 15668.9 -> 15616.4, 14767.6 -> 14715.0 | HANDLE-SKIN-CAD |
| HandleCheekLeft / Right | 1802.6 -> 1826.5 / 1832.9 -> 1826.6 | same |
| FrontLimbHolder, RearLimbHolder | 2816.0 -> 3580.2, 12874.4 -> 14947.2 | SCREW-HEADS-CAD |
| RiserLeft / Right | 34554.6 -> 34598.3 / 34554.8 -> 34598.6 | same (front holes M3) |
| SliderBody_OutPlateV2 / its right twin | 7883.4 -> 7868.5 / 7883.4 -> 7889.7 | same (countersink left, thread right) |
| 10x12 Dowel | 924.9 -> 964.1 | same (12.5 long) |
| Screws | in: M3x10 and M3x25 countersunk, M4x10 low head; out: M3 nut, M4x10, M4x8 | same |

Front holders sit 0.97 mm further out, their pins 0.24. Everything else moved 0.0017 mm at most (solver noise). Table: `docs/cad/CAD-RESYNC-REAR/compare.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source (`docs/cad/CAD-RESYNC-REAR/`) |
|---|---|---|---|---|---|
| Rear holder, shots, 25 000 cycles | - | - | 0.67 (0.73 before) | simulated, two densities | `docs/screws/rear_flush.json` |
| Rear holder, dry fire, nine in ten push less | 264 MPa | 460 | 0.57 (0.66) | simulated, one density | `holder_import.json` |
| Same, ringing dry fire | 332, 327 MPa | 460 | 0.72 (0.76) | simulated, two densities | `docs/screws/rear_flush.json` |
| Front holder, hardest cushion, 844 N | 334 MPa | 460 | 0.73 | simulated, two densities | `holder_import.json` |
| Riser, window corners, dry fire, body / neighbour | 307 (308), 309 (307) MPa; before 307, 309 | 460 | 0.67 (0.67 before), 0.80 ringing | simulated, two densities | `riser_solve.json` |
| Riser, same corners, shots | 107 MPa at 1451 N | 338 | 0.38 (0.38) | simulated, unit solves of the shape before | `effort_src.json` |
| Outer plate, rear stop | 136 MPa | 460 | 0.30 | simulated, three meshes, 1.5 % | `outplate_rearstop.json` |
| Outer plate, moving pins, stations | 150 MPa (150.4) | 460 | 0.33 | simulated; +6.2 % at a held sharp corner, not converged, as before | `outplate_solve.json` |
@@RIGHT@@
@@HROWS@@

## Pins, old -> new
No limit or tolerance changed.
| Where | Old | New |
|---|---|---|
| Rear holder at the design case, `test_effort.py` | 0.73 shot, 0.66 dry fire | 0.67, 0.57 |
| `test_effort.py`, design table and dry fire peak | read from CAD-RESYNC-MOUNT's solves | read from this task's; one check added for the shot |
| Modules and tests that name the mesh set | px2_2027-01-01_trim | px2_2027-01-01_rear |
| `test_field_shape.py` | six older sets | a seventh, and the eight parts solved here added to each older set's list |
| `bolt_carriage.py`, hash of its outline file | c6940a7b | ee0badd6, layers identical |
| `docs/fe/cam/results.json`, by its own check | 68de8b82 | 13f4c960, every geometry value identical |
| `p2_pick_latch_spec.json` | latch_2027-01-01_trim | latch_2027-01-01_rear, file identical |
| Trigger zone outline, body volume | 7879.8 mm3 | 7864.9 (countersink) |
| Play's trigger part version | 1.4.8 | 1.4.9 (Play bakes again once) |
| `partmap_px2_2026-11-15.json`, made by its tool | - | one line in its name table: M3x25 Countersunk |

**To judge:** in `data/cad_sync/derived.json` the "governing" mark moved to the new latch export, as in the last resyncs.

## Tests
@@TESTS@@

## Decisions
- 2027-01-01 Decided: the handle parts get no stress picture, as before; why: the page shows the shot's loads and the hand loads the handle, so a picture would mislead. Their strength is solved again on the saved shape and quoted in the Effort table's handle entry.
- 2027-01-01 Decided: the rear and front holder solves of SCREW-HEADS are used as they are; why: front within 0.002 mm of the saved part, rear 99.6 % of its skin within 0.05, one recess edge 0.41 off where it carries 35 MPa at most.
- 2027-01-01 Decided: the right outer plate gets its own solve for the moving picture; alternative, loosen the picture's 0.1 mm shape check; why: it is no longer the left plate's mirror image (0.91 mm apart at the front screw).
- 2027-01-01 Decided: the riser keeps the cushion push of the solve before (the stiffer holder takes up to 844 N instead of 765 from the hardest pad), so old and new compare.
- 2027-01-01 Decided: the riser's shot row keeps its earlier unit solves; why: in the shot the governing corner reads 36.7 MPa for 36.5 on the saved part, the other 33.9 for 32.9. With that whole 3 % the row would read 0.39 instead of 0.38.
- 2027-01-01 Decided: the latched picture of the rear holder uses the design shot's solve, an upper estimate.
- 2027-01-01 Decided: in the fold rule the strip rides with the left grip half, where its pegs sit.
@@DEC@@
- 2027-01-01 Decided: the read is recorded as `wholebow_rear`; why: `cad_sync` takes the last name as the newest read, and "resyncrear" sorts before "resynctrim".

## Session facts
- No CAD edited, nothing saved in SolidWorks.
- Cut list: one line added for the first M3 countersunk screws (measure the head before cutting the front holders or the left plate's countersink).
- Press test limit left at 765 N, SCREW-HEADS' decision.
