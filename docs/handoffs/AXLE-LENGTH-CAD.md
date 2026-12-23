# AXLE-LENGTH-CAD: both cam axles are 26.1 mm long with R1 ends in his CAD

## Result (session 3, 2026-12-23)
Status: ready.
- `6X25` and `Mirror6X25`: 25 -> **26.1 mm**, end rounds R0.5 -> **R1**, still centred on the cam, diameter 6.00 unchanged. Rehearsed on a local scratch
  copy, then run once on his files. Only these two CAD files differ from the backup (208 compared).
- Read back from his saved files in both cam assemblies: **0.05 mm from each axle end to its bore floor, all four** (0.60 before), 0 rebuild errors.
- **"0 interferences" holds for the axle, not for the whole assembly.** Each cam assembly has 14 modelled overlaps, all screws in their nuts, washers,
  clamps and caps. The same 14 were there before the edit; none involves the axle, none is new.
- The fit-at-assembly note is in `docs/procurement/SHOPPING_LIST.md`, "Assembly notes", "Cam axle length (P17)".
- The old `SDSliderTest/SliderPlatesAssembly.SLDASM` uses the same `6X25` and will show the longer axle. Not opened, so not checked. Never open-and-save it.
- The twin's meshes and `data/cad_sync/reference.json` still hold the 25 mm axle. They were already behind the CAD from other edits; CAD-RESYNC-LAST updates them.

## Numbers
| Quantity | Before | Now | Target | Label | Source |
|---|---|---|---|---|---|
| Axle ends from its middle | +-12.5 mm | +-13.05 | +-13.05 | measured in CAD | `readback_after.json` |
| Clamp bore floors, all four | +-13.1 mm | +-13.1 | - | measured in CAD | same |
| Gap axle end to floor | 0.60 mm | 0.05 | 0.05 | measured in CAD | the two rows above |
| Axle to clamps and caps, radial | 0.025 mm | 0.025 | - | measured in CAD | same |
| Caps' end faces, from the axle's middle | not read | 4.6 and 12.6 mm | - | measured in CAD | the snapshot |
| Axle to nearest limb, PX2 in Preload | not read | 2.25 mm | clear | measured in CAD | the snapshot (PX2 opened read-only) |
| Rebuild errors, `A. Cam` / `MirrorA. Cam` / PX2 | 0 / 0 / not read | 0 / 0 / 0 | 0 | measured in CAD | same |
| Volume / mass, each | 704.911 mm3 / 5.43 g | 730.472 / 5.62 | - | measured in CAD (its "Alloy Steel") | `edit.replay.json` |

The caps can't stop the axle: their bore is open at both ends, so the axle's end passes 0.45 mm beyond them. The limb was read in the Preload pose only
(the Load limbs are suppressed there); AXLE-BEND had computed 2.7 mm, and why it differs from 2.25 was not looked into.
Clamp-to-cam room at a shot (0.25 mm) and in a dry fire (0.10 mm) is AXLE-BEND's, `simulated`, not redone here.

## Decisions
- 2026-12-23 Decided (coordinator): change the shared `6X25` although the old SliderPlatesAssembly uses it.
- 2026-12-23 Decided (coordinator): rehearse on a local copy, Winder is reserved. Done with `docs/cad/AXLE-LENGTH-CAD/local.py`, which keeps `cad_rehearse.py`'s checks.
- 2026-12-23 Decided: the assembly note sits with the other assembly notes in the shopping list, beside the P17 and P30 lines it goes with.
- 2026-12-23 Decided: PX2 read in its saved Preload configuration, not switched to Load; why: no view or configuration change after the 20:27 graphics crash.

## Next steps
None. Change log: `docs/cad/AXLE-LENGTH-CAD/CHANGE_LOG.md`; snapshot: `data/cad_snapshots/2026-12-23_AXLE-LENGTH-CAD.json`. Picture, old against new: `docs/cards/AXLE-LENGTH-CAD_longer.png`.
