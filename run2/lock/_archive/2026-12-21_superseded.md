# Decision log entries moved out on 2026-12-21 (fully superseded)
Word for word as they stood in `run2/lock/7_order_and_later.md` on main 35c9c689. History only: nothing below is in force. A one-line stub in the section file says what replaced each one.

## `run2/lock/7_order_and_later.md`

- **[Superseded 12-19 ~20:55 by the exact edits below.]** **Sear stop room: move the pin D coil + stiffer stock spring (Gabriel 12-19 ~15:20, "Move coil + stiffer spring (Recommended)", answer to SEAR-CAD's card; recorded here on 12-19 from the unblock note in `run2_state/inbox/applied/20261219_151541_670815_unblock_SEAR-CAD.json`).** He was okay for moving the sear-spring coil hole in the slider plates by ~3 mm and using a stiffer stock torsion spring, so the sear stop has room for a 98A block with x1.25 or more at 98A's softest (42 MPa); stop shape left to SEAR-CAD; a real buyable stock spring (no Amazon.de, no custom spring), cocking margin >= 1.5 and today's latch feel kept; work on copies, one card with the exact edits. This replaced the 14:25 line's "pin D coil and stock spring unchanged".

- **Sear spring spacers shortened, coil centred on the sear (Gabriel 12-20 ~10:40, "Shorten both, centred (Recommended)", his answer through the px2-asker session; card `docs/cards/SEAR-ASM_fits.png`, left half).** The question: "Are you okay for shortening the two PETG sear-spring spacers (SpacerA 5.675 -> 5.075 mm, SpacerB 0.525 -> 0.325 mm) and moving the coil 0.2 mm along pin D, so the new 5.6 mm stock spring fits (today it is 0.8 mm too long for the 4.8 mm room) with its leg centred on the sear, ~0.27 mm each side (estimate, checked in CAD before saving)? Cocking, stop and latch numbers don't change." The option he picked also said: "Done inside the running backer-bar CAD task, with the same backup and read-back". The edits: SearSpringSpacerA 5.675 -> 5.075 mm (-0.6), SearSpringSpacerB 0.525 -> 0.325 mm (-0.2), both PETG printed parts (reprint), and the coil 0.2 mm along pin D (SearSpring-1's Distance56 in A. Slider), so the 4.8 mm room becomes 5.6 mm for the 1.4 mm x 3-turn stock coil and its S1 leg sits centred on the sear's lug (~0.27 mm each side, estimate). Applied by SEAR-BACKER (spec amended 12-20): same backup and read-back; its check is the S1 leg >= 0.2 mm from the lug sides over the whole swing and no coil / spacer overlap, else the backup is restored and it parks needs_human. Nothing else on the sear, pin D, the block or the bar; the cocking margin 1.48, the 39.9 MPa stop floor and the latch are unchanged. This closes SEAR-ASM's open coil-versus-spacer fit (the 12-20 ~09:05 entry above left it out) and supersedes SEAR-ASM's suggested fix (SpacerA only, 5.675 -> 4.875 mm, coil 0.4 mm).

## Retired in stage 2 of the audit, 2026-12-21 (Gabriel 12-21: "Anything from 12-06 is obsolete"; his 12-20 rule that workers apply approved CAD edits)

`run2/lock/6_solidworks.md`:

- **Gabriel's own edits**, done by him before the final export: `MirrorA.Cam` (in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6, 7); `PlateMidarmV2` top-edge stow relief 4.0°, ≥ 2.47 mm.

`run2/lock/6_solidworks.md`:

- **FE (FE-CCX, 12-06):** new FE studies use `tools/fe` (CalculiX, Winder by default), how-to `docs/fe/CALCULIX.md`; in-house Python FE only for quick estimates. Never send your own delete or `cd X && ...` to Winder.

`run2/lock/3_trigger.md`:

- **Materials (updated 12-06 by the coordinator; the lines above and below are the decisions):** nut = one bought D2 part, 58-61 HRC (frozen, next line); sear all-7075-T6, two home-machined halves split at the sear mid plane, no steel fallback, no anodizing (Gabriel 12-17, edits 12-19, section 7); sear nose dowel, pivot pins and every Ø3 dowel = hardened ISO 8734 steel (section 4); trigger halves 7075-T6; ~~release block hardened steel (line on the insert above)~~ **release block 7075-T6 (Gabriel 12-11, line below)**. The twin export's `parts.json` (mesh set px2_2026-12-04) still tags the pivot pins as aluminium: use steel. Its aluminium tag on the release block is now right.
