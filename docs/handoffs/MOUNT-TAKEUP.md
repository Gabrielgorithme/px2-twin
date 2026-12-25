# MOUNT-TAKEUP: the cable mount holds a dry fire at every knob place, with one straight slot

## Result (session 1, 2026-12-25)
Status: continue. Not saved in his CAD: one solve is missing.
- **New slot, drawn on a copy, 0 rebuild errors:** one straight slot along the cable's pull (42 deg, 3.5 mm) in place of the 12 mm bent one. Same outline, same knob place. It takes up 2.9 mm of cable where 2.7 is needed.
- **Dry fire, 5050 N (simulated):** pocket u 0.78 to 0.81 at the front end, CAD place, middle and rear end (old slot: over yield from 2.4 mm back). The slot edge at the front end reads 225 MPa, u 0.49 (old 362).
- **The mark is gone at the front end, by solve:** the wall there reads at most 225 MPa. Held at the rear end, no wall stands across the load, but **that is not solved yet** (`rear_holds`).
- **Closest number:** pocket 391 MPa, u 0.85, at the front end with the coarse solve's 30 N down. With the cable's real pull it is 370, u 0.80 (scaled).
- **String sheet rewritten:** 178.6 to 180.6 mm on the knob and a D12 cam pin (his CAD: 178.61), 3.0 mm back and 0.5 forward, past that make the cable again; M8 screw 10 N m (assumed friction).
- **The coordinator gave the go to save** (12-25, about 20:05), on condition that front, CAD place and rear show no yield and u 0.85 or less. That condition is not met until `rear_holds` is read, so nothing was saved.

Check first: `takeup.json` (`front`, `sub`, `places`); `cable_length.py`; pocket real pull is scaled, not solved with the finer cut-out.

## Numbers
All at 5050 N of cable, 7075-T6, target 391 MPa (u 0.85), yield 460. "Arm alone" = linear, load applied at the knob's place, cable's real pull (9 N up).
| Quantity | Value | Limit / target | u | Label | Source |
|---|---|---|---|---|---|
| Pocket corner, arm alone: front / CAD place / middle / rear | 346 / 343 / 349 / 337 MPa | 391 | 0.76 | simulated, one density | `docs/dryfire/parts/takeup.json` places |
| Rear corner, same places | 328 / 330 / 333 / 325 MPa | 391 | 0.72 | simulated | same |
| Front end, whole contact, 30 N down: pocket, finer cut-outs | 382, 391 MPa | 391 | 0.85 | simulated, two densities 2.4 % apart | same, `sub` |
| Same with the real pull (scaled by the arm alone, 346/366) | 370 MPa | 391 | 0.80 | simulated, scaled | same |
| Front end: rear corner / front edge, finer cut-outs | 358 / 273 MPa | 391 | 0.78 / 0.59 | simulated, two densities | same, `sub` |
| Slot edge under the shoulder, front end (old slot: 362) | 225 MPa | 391 | 0.49 | simulated, one density | same, `front` |
| Faces under the knob, front end | 226 MPa | 391 | 0.49 | simulated, one density | same |
| Screw thread core, front end | 387 MPa | 1080 | 0.36 | simulated, one density | same |
| Rear end, knob held (slot edge, faces under the knob) | **not solved yet** | 391 | - | - | `rear_holds` |
| Slot: length, angle, back, forward | 3.5 mm, 42 deg, 3.0, 0.5 | needs 2.8 back | - | measured in CAD | `docs/cad/MOUNT-TAKEUP/CHANGE_LOG.md` |
| Cable's pull at the dry-fire peak / in a shot / cocked | 41-42 / 40.5-42 / 25 deg | - | - | simulated | `docs/dryfire/parts/README.md` 9 |
| Knob centre to closed cam eye | 165.25 mm (165.23-165.26) | sheet within 0.1 | - | measured in CAD, cord radii assumed | `docs/strings/cable_length.json` |
| Sheet's aim, knob pin / Ø12 cam pin | 178.6 to 180.6 mm | CAD 178.61 | - | computed | `docs/strings/BUILD_STRINGS.md` 4 |
| M8 screw torque; clamp it gives | 10 N m; 5.2-7.8 kN | 25 N m (catalogue) | - | assumed (nut factor 0.16-0.24, friction 0.15) | same, 6 |
| Mass; arm outline against before | 79.6 g; 0.03 mm (mesh scatter) | - | - | measured in CAD | change log |

`sketch_quality`, `edit_test` and `patch_audit` tables: `docs/cad/MOUNT-TAKEUP/CHANGE_LOG.md`.

## Decisions
- 2026-12-25 Decided: one straight slot along the cable's pull, 3.5 mm; alternatives a shorter bent slot (still loads its wall and the pocket), metal in the pocket (the sear passes 1.0 to 1.5 mm away), flats on the shoulder; why: the pull line stays put, so every place is as strong, and no wall is loaded. Same outline, no new cutter.
- 2026-12-25 Decided: take-up need 2.7 mm of cable = 2.0 window + 0.1 bedding + 0.4 growth + 0.2 tolerance; growth and tolerance are assumed.
- 2026-12-25 Decided: the CAD knob stays 0.5 mm from the front end (moved 0.016 mm); why: it can give 0.5 back to a short cable, and the wall mark is gone at every place.
- 2026-12-25 Decided: the pocket is judged on the cable's real pull (9 N up, measured in CAD, as DRYFIRE-PARTS-CAD did); the 30 N down of the coarse contact mesh is shown beside it.
- 2026-12-25 Decided: 10 N m on the M8 nut; why: grips a normal shot (1416 N) at friction 0.15, and a dry fire may slide the knob to the front end, which lowers the peak and marks nothing. Friction and nut factor are assumed; the sheet has him check a pen line.
- 2026-12-25 Decided: measure the cable on the CableKnob itself (Ø15 groove floor); why: the reading then does not depend on where the throat is tied. Knob eye 67 mm of serving, throat at 17.

## Limits of this
- A dry fire can leave the knob up to 3 mm further forward, the cable slack by that much: the sheet says how to see it and put it back.
- The drawn cables in `A. Strings` still follow the old knob (CAD-RESYNC-MOUNT). `docs/procurement/SHOPPING_LIST.md` still lists the old M6 knob screw and its 5.4-6.0 N m.

## Next steps
`PYTHONPATH=.` from the worktree; Python as in CLAUDE.md; main is merged in.
1. `python -m docs.dryfire.parts.takeup solve rear_holds` (key 9c5189937a150560, 153 000 nodes, over 80 min on Winder; if Winder finished it the answer is not in the local cache and it runs again). Then `sub rear/+9 front/+9` for the pocket (rear corner done). Meshing waits while Bambu Studio is open (coordinator); `front_fine` is not needed, `sub` is the second density.
2. If the front, the CAD place and the rear are all at u 0.85 or less: check no document is open in SolidWorks, then `apply.py` with `ROOT="C:/Users/gabri/OneDrive/PX2"`, `STAGE="part"`, then `"assemblies"` (nothing open between). Point its `ZIP` at the fresh MOUNT-TAKEUP zip first and check the files against it. Between 0.85 and yield: do not save, message COORDINATOR the numbers.
3. Before `"assemblies"`, take the places of PX2 on disk, Load then Preload (`poses` in `apply.py`), again after the save; write both as `docs/cad/MOUNT-TAKEUP/places.json`, limit 0.001 mm for all but the knobs and their screws (0.016). The free sear needles turn when the order of configurations differs.
4. Saved STEP against `Tensioner_drawn.step` with `DRYFIRE-PARTS-CAD/compare.py` (rehearsed: 0.025 mm at most; the drawn file is the edit before one leg length was rounded by 0.01). Snapshot in `data/cad_snapshots/`.
5. `docs/cad/CLOSER-IN-SIM/latch_places.py`, then `--stamp`, with its basis text naming MOUNT-TAKEUP and the places JSON: that is the PX2 row of `data/cad_sync/derived.json` the coordinator wants current. `px2_twin.cad_stale.merge_problems` must be empty. List here the `cad_sync` accepts that need the coordinator's signature (Tensioner, CableKnob, M8 set).
6. Replace "not saved" in the change log, README section 9 and here; `old_new.png` is ready for Gabriel.
