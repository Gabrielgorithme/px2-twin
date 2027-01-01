# TENS-TIP-CONFIG: both arm tips are in his SolidWorks, as configurations of the cable bar

## Result (session 1, 2027-01-01)
Status: ready.

**To swap:** in the bow, right-click the cable bar (Tensioner), pick `Tip B clean` or `Tip B Fusion` in the small toolbar's list, tick. If you then change the handle's configuration (down / folded), check the bar and pick again if needed.
**To go back:** the same, pick `Default`, tick, before you save the bow.

- `Components/Tensioner.SLDPRT` has two more configurations and opens as `Default`, today's bar: 212 of 212 faces, volume, area and features the same as in the backup. It is the only CAD file changed; no mate touched, no assembly saved.
- On the bow (Load and Preload, handle down and folded) all three swap with 0 errors and 0 warnings. Every part stays in place (largest move 0.00001 mm). **No new clash:** the same 10 overlaps as today.
- One gap gets smaller: with `Tip B clean` the screw M3x8-1 is 0.50 mm from the bar (1.52 today).
- **Strength of both new tips is not checked:** to look at, not to machine.
- Picture: `docs/cards/TENS-TIP-CONFIG_three.png`.
- The twin's shapes and numbers are unchanged: only the file's hash was re-stamped, 12 entries in 2 files. `cad_stale` exits 0.
- Auditor first: `readback.json`, then the `patch_audit` "yes" row and the first `edit_test` miss, both explained in `CHANGE_LOG.md` (`docs/cad/TENS-TIP-CONFIG/`).

## Numbers
| Quantity | Default | Tip B clean | Tip B Fusion | Label | Source |
|---|---|---|---|---|---|
| Mass, g | 78.7 | 57.9 | 48.4 | simulated (CAD) | `check.json` |
| Volume, mm3 | 28 002 | 20 612 | 17 229 | simulated (CAD) | snapshot JSON |
| Cable to bar, mm | 0.52 | 0.52 | 0.52 | simulated (CAD) | `check.json` |
| Nearest limb, mm | 31.4 | 34.5 | 36.9 | simulated (CAD) | `check.json` |
| Bowstring, mm | 16.9 | 16.9 | 18.1 | simulated (CAD) | `check.json` |
| Stop block, mm | 1.08 | 1.52 | 1.73 | simulated (CAD) | `check.json` |
| Screw M3x8-1, mm | 1.52 | 0.50 | 1.63 | simulated (CAD) | `check.json` |
| Shape against its source, 99 % within, mm | - | 0.02 | 0.23 | sampled | `CHANGE_LOG.md` |

Gaps are for Load, handle down. They were read in the drawn states only, not over the firing cycle.

## Decisions
- 2027-01-01 Decided: his metal kept at the mount and as a thin sleeve at each knob hole, the rest imported and joined, so all 12 mates keep their faces; alternative, mates moved to reference planes, which changes his assembly.
- 2027-01-01 Decided: `A. Handles` and `PX2` not saved; they already ask for `Default`.
- 2027-01-01 Decided: Fusion's tip as one smooth spline skin; its top rim is left sharp where Fusion's mesh is rounded (up to 0.66 mm there).
- 2027-01-01 Decided: TENS-TOPO's clean bar drawn again by its own script with true planes and cylinders; its exported file was all splines.
- 2027-01-01 Decided: hashes re-stamped with a note, as in CAD-HASH-2027, since today's shape is the same.

## Trap for the next CAD task
- **Never `activate()` a part that a failed script left open with a live selection.** SolidWorks hung about 21 min and the coordinator restarted it. The traceback stops in `ActivateDoc3`, on an imported scratch part with a mirror selection still on; the mirror itself had already failed. After a failed script, clear the selection or close that scratch part first. Nothing of his was open.
- `InsertCombineFeature` add: pass every body as a tool and None as main body, or the main one is left out of the join.

## Next steps
None here. Strength belongs to TENS-TOPO once he has compared.
