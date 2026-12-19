# SEAR-ASM: A. Slider updated to match the approved sear stop (Gabriel 12-19 ~23:00)

Added 2026-12-19 by the coordinator. Tier 2, `needs_sw: true`, after SEAR-CAD.

## Gabriel's approval
"Yes, update it (Recommended)" to: "Are you okay for changing A. Slider (the sear spring re-mated on the moved pin D, the
old stop sleeve and its dowel suppressed, the new 98A block and 7075 bar inserted), so the assembly matches the sear stop
you approved? (Backup first; interference checked latched and over the whole swing.)" (`run2/lock/7_order_and_later.md`,
12-19 ~23:00.)

## Background
SEAR-CAD session 21 (`docs/handoffs/SEAR-CAD.md`, "Next steps" and its Part C): SearSpring-1 is placed by three distance
mates to SliderBody_OutPlateV2-1, not on the pin, so its coil stayed at the old pin place B(-208.0, 12.0) while the pin
D dowel and spacers followed the hole to B(-210.50, 12.25) (interference 25.43 mm³ with the pin D dowel, 5.92 with the
Sear, 2.42 with the SearStopSleeve). StopBlock98A and BackerBar7075 exist in `Components/` but are in no assembly.

## The edits (only these)
1. Back up `A. Slider.SLDASM` to `C:/Users/gabri/OneDrive/PX2/_archive/` first (zip, path and hash in the handoff);
   inventory of his CAD folder (size, mtime, SHA-256) before.
2. Replace SearSpring-1's three distance mates to SliderBody_OutPlateV2-1 by a concentric to the pin D dowel, keeping
   the existing face distance.
3. Suppress SearStopSleeve-1 and its stop dowel (StopDowel3x24 at the sear stop); do not delete them.
4. Insert BackerBar7075 in the two MidPlateV2 slots and StopBlock98A on the bar, its face on the sear's lug. Take the
   backer length from the assembly (18.9 mm assumed so far); if it differs, say old -> new and do not edit the bar part
   beyond its length without a park.
5. Rebuild: zero errors, no mate errors. Interference latched and over the whole sear swing, the spring legs at their
   installed 192°; every clearance against its rule (0.2 mm moving, as SEAR-CAD's Part C).
6. An STL / mesh pack for the twin if the viewer needs the new pose (the `cad_sync` route, `docs/cad/CAD_SYNC.md`).
7. Read back, and an inventory diff after: only A. Slider changed (plus the backup). If anything else differs, or an
   edit does not go as above: restore the backup and park `needs_human` with one cheap picture. Do not improvise.

## Rules
DESIGN_LOCK section 6 in full (backup first, the CAD toolbox recipe, what to do when SolidWorks stops answering). The
sear, the plates, the spring, the block and the bar are not edited here. Handoff `docs/handoffs/SEAR-ASM.md`, plain
summary first, before/after interference table, `## Decisions`.
