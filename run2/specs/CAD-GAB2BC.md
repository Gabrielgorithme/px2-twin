# Spec for CAD-GAB2B and CAD-GAB2C: the rest of Gabriel's CAD review (split from CAD-GAB2)

Added 2026-12-05 01:10 by the coordinator. CAD-GAB2 did items 2, 3, 5, 7 and 9 and made the M4x14 part. It found that the rear stop is the iglidur cushion by design (CAD-C); the over-travel came from 4 flipped rear sliders and an unsigned travel limit, and both are fixed. It also found a new rub: PlateSliderV3 and its mirror overlap MidPlate2 by 2.73 mm³ per side at the rear stop, with first contact 0.472 mm before the stop. The rest is split in two, as CAD-GAB2 proposed. Read `run2/specs/CAD-GAB2.md` (the item texts), `docs/cad/CAD-GAB2.md` and `docs/handoffs/CAD-GAB2.md` first. Every rule of CAD-GAB2.md applies: keep every function, DESIGN_LOCK §6 in full, unsuppress new mates in Preload.

## CAD-GAB2B: everything in the cam assembly and its mirror (one session)
- Item 1: the right cam is held like the left (no free rotation), in Load and Preload.
- Item 10: MirrorA. Cam's three yellow mates that come back on reopen. Fix at the source (the seed A. Cam's mates or MirrorComponent1's definition). Prove it by closing and reopening PX2 twice: zero yellow mates.
- Item 6: M4x14 on all four limb clamp screws (the part exists), on the mirror side too; thread engagement in the handoff.
- Item 8, the cam part: TIP-PIN's 3x10 tip dowels move from the PX2 top level into the cam assembly (mated to the clamp hole), so the mirror carries them.

## CAD-GAB2C: carriage and midarm (one session, after B)
- Item 4: the midarm pocket redrawn from the current trigger with a stated clearance over its full travel (rest to fired, Safe and Fire); machinable (lying flat, corners ≥ R1.1, no undercut); interference check over the travel.
- Carriage travel (Gabriel 12-05 08:10: in the CAD the carriage went further back than it can, with the iglidur going through the plate at the end). CAD-GAB2 fixed it with a drag limit 0.900…165.340 that blocks at pin B −183.52, where the middle iglidur sliders just touch their slot ends. Check it with a UI drag after your relief is in: the carriage stops there, no iglidur body overlaps any plate (interference check at the stop, volume 0), and it cannot be dragged further. If it still can, shorten the path or the limit, don't add a new stop feature.
- The new rub: the carriage side plates (PlateSliderV3 and its mirror) clear MidPlate2 by at least 0.5 mm over the whole stroke up to the rear stop, keeping at least 2.0 mm of wall around the nut pivot. Pick which part gets the relief by what keeps every function and margin; Gabriel already reworked MidPlate2 for machining, so keep his shape where you can, and say why if you change it. Machinable.
- Item 8, the string part: the six string and cable parts move from the PX2 top level into the subassembly they belong to, keeping the Load/Preload behaviour; the old greyed-out virtual strings are removed from the assembly (no file deleted). STR-MODEL rebuilds these parts next, so record where they now live.
