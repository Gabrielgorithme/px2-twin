# MAGNET-DISC: a bought block magnet takes the steel strip's place

## Result (session 1, 2026-12-28)
Status: ready.
- **No steel to make.** One bought block magnet, 10 x 3 x 2, lies across the gap with its ends in a slot of each middle plate and is trapped when the plates close. Today's 6 x 2 magnet hangs under it, the hand bar keeps its own. Nothing else changes.
- **Pull folded: 2.53 N, today 2.46** (hand calculation, N52). Really N35: 1.75 against 1.71, so a badly mislabelled lot stays under 2.0 N, as it would today. From a shop with stated grades 2.19 N.
- **Gaps at the lever's hard stop as today:** magnets 0.60 mm apart, 0.20 with every error. More room to every moving part than the strip had, 1.22 mm at least with every error.
- **Plates: no worse.** Lever's landing on the whole body: worst spot 413 MPa per 100 N against 416, the new slot 138 (simulated, two densities). LEVER-LAND's verdict on that landing (hand on the lever) stands as it is. Dry fire: unchanged.
- **Weaker than the strip in one point:** the lower 6 x 2 clings less to a magnet 3 wide than to the steel strip, so at the hard stop its epoxy counts. See Decisions.

Auditor first: `block_shape.py`, `room.json`, `fe.json`, then the last decision.

Not the 10 x 2 disc looked at first: with a pocket low enough to pull like today, the landing lever loads the thin wall under it to 355 MPa per 1000 N, against 171 now and 276 at the plate's own worst spot (rear bound, `fe_disc_rejected.json`). An 8 mm disc sits only 0.5 mm deep. A dowel pin was not solved: the magnet would touch it along a line only.

## For BOW-EDITS-CAD
Plate's own frame (inner face at part z 4), `SliderBody_MidPlateV2`; the mirror follows.

| What | Size |
|---|---|
| `Sketch_LugPockets` | take the strip's outline out again (`StripFloor`, `StripRoof`, `StripFront`, `StripRear` and their four `StripPocket_*` dimensions); the two guide pockets and `Pocket_Depth` 1.1 stay |
| new sketch and cut on the same inner face | slot with round ends R1.1: 4.8 long (part y 222.9 to 227.7), 2.2 high (part x -4.6 to -2.4), **1.7 deep**; end centres (-3.5, 224.0) and (-3.5, 226.6). A separate cut because it is deeper than the guide's |
| volume of the plate | 12631.14 now, 12625.46 after, 0.05 allowed, if nothing else changed in it |
| new `Fasteners/Magnet 10x3x2 N52` | block 10 (across) x 3 (along the bow) x 2 (up), 7500 kg/m3 |
| its place, middle | part (-3.5, 225.3, 7.5): halfway up the slot, 0.08 clear of each plate |
| the existing 6 x 2 under it | origin to part (-0.5, 225.8, 7.5), axis up as now: upper face on the block's lower face, 0.5 further to the front than the block's middle |
| read back | magnet to magnet, folded: 2.44 (2.34 once the block lies on its lower wall) |
| goes | `MagnetStrip` out of A. Slider with its three mates, its file to `_archive/`; list line P54 out |
| `ArmSpacer` | no change |

Order list, one line: **Block magnet 10 x 3 x 2 mm, magnetised through the 2 mm, nickel, 44H or N52, 1 needed, buy 5 to 10** ([supermagnete Q-10-03-02-HN](https://www.supermagnete.de/eng/block-magnets-neodymium/block-magnet-10mm-3mm-2mm_Q-10-03-02-HN), 44H, +/- 0.1 mm, sold by 10, 0.44 EUR each on its Hungarian page, seen in search results 12-28). P53, the 6 x 2: 2 needed, 4 with spares, as listed.

For `docs/mfg/MACHINING_NOTES.md`, in place of the strip's lines:
- Block's slot in each inner plate: 2 mm cutter, 1.7 deep, same set-up as the guide's pockets.
- **The block goes in before the inner plates close, with the bolt guide.** It can't come out afterwards. A spot of epoxy stops the rattle.
- **Right way round:** stack all three magnets as they snap together, pen dot on each upper face, fit them in that order with every dot up.
- Glue the upper 6 x 2 under the block with epoxy: 1 mm past the block's rear edge, 2 mm past its front edge, middle of the gap. Glue the other in the hand bar. No pressing, they chip.
- Calipers as before: upper magnet at least 0.3 inside the plates' lower edge, lower one at least 0.15 below the bar's top.

## Numbers
Files in `docs/cad/MAGNET-DISC/`. Picture: `old_new.png`.

| Quantity | Strip now | Block | Limit | Label | File |
|---|---|---|---|---|---|
| Pull folded, all N52 | 2.46 N (LEVER-MAGNET: 2.0 to 2.7) | 2.53 | as today | hand calculation | `pull.json` |
| Same, all really N35 | 1.71 (1.4 to 1.9) | 1.75, **under 2.0 N, as today** | as today | same | same |
| Same, known grades (block 44H, discs N45) | 2.13 (all N45) | 2.19 | as today | same | same |
| Hold in each plate, worst sizes and all play to one side | 1.0 nominal | 1.05 mm (1.3 nominal) | - | computed | `shape.json` |
| Block's play: up / along / across | 0.1 / - / 0.2 | 0.16 / 0.52 / 0.40; always fits at +0.1 | over 0 | computed | same |
| Slot to the curved slot / rear slot | 1.08 / 1.19 mm | 1.10 / 1.24 | 1.0 | computed on the CAD's solid | same |
| Plate left behind the slot | 2.9 mm | 2.3 | - | same | same |
| Magnets apart, folded / at the stop / every error | 2.34 / 0.60 / 0.20 | same | over 0 | computed, rigid | `room.json` |
| Bar's metal to the upper disc, at the stop / every error | 0.40 / 0.15 | 0.41 / 0.16 | over 0 | same | same |
| To the closer's pads / rear pads / mid arm, whole stroke | 1.15 / 0.98 / 1.65 | 1.52 / 1.80 / 2.33; every error 1.22 / 1.51 / 1.71 | 0.2 (guideline) | simulated, rigid | same |
| Magnetism alone: disc on its carrier / bar's pull on it at the stop | about 7 / 5.8 N | **3.9 / 5.8** | see Decisions | hand calculation | `pull.json` |
| Pull on the nearest steel pins | 0.02 N | 0.03 | - | upper estimate | same |
| Landing, whole body, per 100 N: plate's worst spot | 416 / 416 MPa | 414 / 413 | no worse | simulated, two densities | `fe.json` |
| same: slot / curved slot's edge above it | 104, 107 / 55, 56 | 136, 138 / 67, 66 | under the worst spot | same | same |
| Landing, rear bound, per 1000 N: worst / slot / edge above | 271 / 166 / 220 | 270 / 217 / 216 | same | simulated, two densities (coarser: 277 / 214 / 214) | same |
| Landing, front bound: worst / slot / edge above | 790 / 179 / 339 | 789 / 247 / 351 | same | simulated, one density | same |
| Dry fire, web, per 100 N, front case | 489.3 MPa, u 0.84 to 0.85 | 489.3, same u | 0.85 | simulated, one density | same |
| Dry fire at the slot | 0.02 | 0.02 | | same | same |

Not solved: the front bound's finer mesh and the dry fire's middle case; they were still queued at the session's end. The front bound's slot is a third of that plate's worst spot, and a dry fire puts 0.02 MPa there.

**Steel within 15 mm**, nearest first (whole stroke): closer's 3 x 7.5 dowels 2.55, carriage's 5 x 33 dowel 4.6, lever's M3 x 25 screws 5.7 and 5.9, 3 x 33 dowel 7.1, carriage's M2.5 x 16 14.7; the thick M5 and M3 spacers, 10 and 11.5, if they are steel. Nothing of the trigger group: no part of it is within 100 mm.

Geometry: his files hash as in the SMALL-EDITS-CAD record (plate 007719e75691, mirror e3046efdb234, bar 94cd4c0a4ccb, read 12-28). The solid is the 12-26 plate with the pocket cut in, as LEVER-MAGNET's. Room uses mesh set `px2_2026-12-27`, whose mid arm is 0.2 nearer than today's.

## Decisions
- 2026-12-28 Decided: block 10 x 3 x 2 across the plates, today's 6 x 2 stays under it; alternatives disc 10 x 2 alone or with a second magnet on top (landing), blocks 4 or 5 wide (0.8 mm or less to the slots), 3 thick (same); why: same gaps, same bar, more pull, no steel.
- 2026-12-28 Decided: 1.7 deep in its own cut, not 1.1 with the guide's; why: 10 mm is the length sold, and it gives 1.05 mm hold at worst.
- 2026-12-28 Decided: the disc under the block is glued, as the strip's was. The block is held by shape; the disc is not. Folded, magnetism holds it (3.9 against 2.5 N). At the hard stop the bar pulls harder (5.8 N), so there the epoxy counts, as it does for the bar's own magnet. If it let go, the disc would sit on the bar's magnet: 0.6 mm still free at the stop, 1.94 N folded, nothing jams.
