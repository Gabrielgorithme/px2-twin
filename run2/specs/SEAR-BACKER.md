# SEAR-BACKER: the hardened-steel backer bar and its re-cut slot, applied to Gabriel's CAD (Gabriel 12-20 ~09:05), plus the sear-spring spacers (12-20 ~10:40)

Added 2026-12-20 by the coordinator. Tier 2, `needs_sw: true`, after SEAR-MARGIN. This task SAVES his CAD, but only
the edits below.

## Gabriel's approval
"Steel bar + new slot (Recommended)" to: "Are you okay for changing the sear backer bar to a bought hardened-steel flat
2 x 4 mm (cut to 14.8 mm) and re-cutting its slot in the two inner slider plates (MidPlateV2 + mirror), so the sear
stop holds with the stiffest 98A block?" (`run2/lock/7_order_and_later.md`, 12-20 ~09:05; card
`docs/cards/SEAR-MARGIN_backer.png`). The exact edits are SEAR-MARGIN's, `docs/handoffs/SEAR-MARGIN.md`, "The change".

**Amended 12-20 ~10:40 (second approval, added while this task runs).** "Shorten both, centred (Recommended)" to: "Are
you okay for shortening the two PETG sear-spring spacers (SpacerA 5.675 -> 5.075 mm, SpacerB 0.525 -> 0.325 mm) and
moving the coil 0.2 mm along pin D, so the new 5.6 mm stock spring fits (today it is 0.8 mm too long for the 4.8 mm
room) with its leg centred on the sear, ~0.27 mm each side (estimate, checked in CAD before saving)? Cocking, stop and
latch numbers don't change." Option text: "Done inside the running backer-bar CAD task, with the same backup and
read-back" (`run2/lock/7_order_and_later.md`, 12-20 ~10:40; card `docs/cards/SEAR-ASM_fits.png`, left half). Edit 5a.

**Amended 12-20 ~11:00 (third approval, supersedes the 10:40 lengths and move).** This task measured the 10:40 cuts
in CAD and did not save them: the sear's +y cheek under the S1 leg is y 3.5..5.25 (5.43 was the pivot boss face), so
the 0.2 mm move left the leg 0.275 / 0.075 mm from the cheek sides. Gabriel picked "Centre it, 0.175 each side
(Recommended)" to: "Are you okay for centring the leg (0.175 mm each side, just under the 0.2 mm rule), with the two
spacers shortened to match?" (`run2/lock/7_order_and_later.md`, 12-20 ~11:00; card `docs/cards/SEAR-BACKER_leg.png`).
It is your handoff's option (b), and a one-off acceptance of 0.175 mm against the 0.2 mm rule for this leg edge only.

## The edits (only these; frame B, mm)
1. **Backup first**, as SEAR-CAD and SEAR-ASM did: zip every file this task may save (SliderBody_MidPlateV2,
   MirrorSliderBody_MidPlateV2, BackerBar7075, StopBlock98A, SearSpringSpacerA, SearSpringSpacerB, A. Slider, plus
   any new part) to
   `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-BACKER_before_<date>.zip`, path and SHA-256 in the handoff; inventory of his
   CAD folder (size, mtime, SHA-256 of every file) before. CAD read-back first (DESIGN_LOCK "CAD read-back first"):
   confirm Sketch19's slot, the bar, the block and their places in A. Slider match what SEAR-MARGIN read before editing;
   if they do not, stop and park (no edit).
2. **The bar: a bought HSS flat 2.0 x 4.0 x 14.8 mm** (hardened high-speed steel; the material set to a tool steel /
   HSS entry, mass about 0.96 g), edges broken (no modelled chamfer needed beyond what the read-back shows today). Prefer
   a **new part file** named for the bought part (e.g. `Components/BackerFlatHSS2x4.SLDPRT`) and **Replace Component**
   of BackerBar7075-1 in A. Slider; BackerBar7075.SLDPRT stays in the folder unused (never delete a file of his). If you
   find a reason to edit BackerBar7075 in place instead, say why in ## Decisions. Either way the BOM/part name must say
   it is the bought HSS flat, not 7075.
3. **SliderBody_MidPlateV2, Sketch19**: the backer slot becomes a 4.05 x 2.05 mm rectangle through the 2.0 mm wall,
   long sides at 165.34 deg, corners B(-206.778, 11.677) [seat corner], (-202.860, 10.652), (-202.341, 12.635),
   (-206.259, 13.660); **four Ø1.5 corner reliefs (r 0.75) centred on the four corners** (his r 0.75 end mill, 3-axis,
   same setup as today's slot). Sketch fully defined. Convert B to the part frame with the same transform SEAR-CAD
   used for this plate and show the four corners read back in B to 0.005 mm. MirrorSliderBody_MidPlateV2: rebuilt from
   it if it is a derived mirror; if it carries its own sketch, make the mirrored edit and say so. Nothing else on the
   plates (pin D hole, outline, other holes) changes.
4. **StopBlock98A**: its back made flat to the new bar's front face (0.04 mm further back than today's front face; the
   step for today's bar's raised end goes). The block's front face (on the sear's lug), its key and its place stay as
   they are. Nothing else on the block.
5. **A. Slider**: the bar in the new slot where SEAR-ASM put BackerBar7075 (SEAR-ASM: BackerBar7075-1 centred in both
   slots with Lock1 to SliderBody_MidPlateV2-1, ends 0.1 mm from the MidPlate2 faces; StopBlock98A-1 Lock2 to the bar).
   Place the bar as SEAR-MARGIN's FE seated it: on the slot's back face and on the end towards pin D, 0.05 mm on the
   front face and the other end; ends 0.1 mm from the two MidPlate2 faces. Re-tie the block so its front face stays
   where it is. Lock mates are fine (SEAR-ASM decision: face-distance mates over-defined the flexible slider). Rebuild:
   zero errors, What's Wrong empty, no mate errors.
5a. **Sear-spring spacers (amendment 12-20 ~10:40, lengths and move replaced 12-20 ~11:00)**: SearSpringSpacerA
   5.675 -> 4.975 mm and SearSpringSpacerB 0.525 -> 0.425 mm (length along pin D; nothing else on either PETG part),
   and in A. Slider SearSpring-1 moved 0.3 mm along pin D (its Distance56, SEAR-ASM's kept axial mate, 9.925 -> 10.225)
   so the 1.4 mm x 3-turn stock coil (5.6 mm) fills the new 5.6 mm room exactly (coil y -0.525..5.075) with its S1 leg
   centred on the sear's +y cheek (leg y 3.675..5.075 on the cheek's y 3.5..5.25). Read the spacers, the coil and the
   cheek back first (your 12-20 read: room 4.8 mm, coil 0.8 mm too long, cheek under the leg y 3.5..5.25, leg today
   3.975..5.375); if they do not match, do not edit and park. **The check, before saving**: the leg centred, 0.175
   +- 0.01 mm from each cheek side over the whole swing (+5 to -50 deg, same poses as step 6; 0.175 is Gabriel's
   one-off acceptance against the 0.2 rule for this edge only), and no coil / spacer overlap (coincident end faces are
   contact). If it fails, or the room cannot be made to fit the coil with these two cuts and the 0.3 mm move, restore
   the backup and park `needs_human` with one cheap picture; do not try other lengths. Nothing else on the sear, pin D,
   the spring, the block or the bar.
6. **Interference latched and over the whole sear swing** (+5 deg to -50 deg, SEAR-ASM's poses plus 1 deg steps near
   latch and first contact), before/after table: sear (+y cheek) to bar (SEAR-MARGIN predicts 0.90 mm, rule >= 0.2),
   bar to pin D coil set and S1 leg sweep (0.343 / 0.294 predicted, rule 0.3: report the leg row plainly if it stays
   below 0.3), sear to block (first contact -33.4 deg), bar and block to the plates. Coincident seat faces are contact,
   not interference. Plate walls slot to pin D hole / to outline (1.52 / 3.19 predicted, rule >= 1.0). Plus the 5a rows:
   S1 leg to each cheek side (0.175 +- 0.01, centred, Gabriel 12-20 ~11:00) and coil to spacer A / B (no overlap),
   before/after.
7. **Read back from disk after save**: SHA-256 of every saved file, the slot's corner coordinates and relief diameter,
   the bar's 2.0 / 4.0 / 14.8 mm and mass, the block's back face, the two spacer lengths (4.975 / 0.425) and the coil's
   axial place on pin D. Inventory diff of his CAD folder: only the files of
   step 1 changed or added. Anything else changed, or an edit that does not go as written: restore the backup and park
   `needs_human` with one cheap picture. Do not improvise.
8. **Backer 3D contact check re-run on the saved geometry**: SEAR-MARGIN's `docs/sear_margin/fe/hss_fe.py` /
   `hss_geom.py` (the adapted copy of FE-PLATES-1219's `backer.py` @55704412; say which commit you ran), with the slot
   and bar taken from the saved CAD read-back (STL or outline from the saved files, not SEAR-MARGIN's drawn chunk),
   at the 600 N shot with the secant 200 MPa block (u <= 0.85 against 1300 MPa; 0.71 expected) and the 408 N shot
   (sigma_max reported against 743 MPa, the borrowed dowel line; HSS-FATIGUE replaces that allowable). Two-density
   check on the 600 N case; the MidPlateV2 slot-edge bearing reported (sharp contact edge, not converged: say so). Use
   the FE cache: SEAR-MARGIN's 408 N solve `29c80034f662362b` finished its third pass on Winder at 08:44 but was never
   collected; if your geometry hashes to the same key, re-ask it, never relaunch.
9. **cad_sync**: the live run2 has no CAD-RESYNC-AUTO hook (checked 12-20 09:45: `run2/run2.py` has no `cad_resync`
   call; the patch in `docs/handoffs/CAD-RESYNC-AUTO.md` waits for a restart), so nothing will queue a resync for you.
   Do the resync steps of `docs/cad/CAD-RESYNC.md` for the parts you saved (the two MidPlateV2 plates, the bar, the
   block, A. Slider): stale list before, `cad_sync cosmetic --task SEAR-BACKER` (a refusal is committed under
   `data/cad_sync/pending/`), the accept and `pending --close` commands written in the handoff for the coordinator
   (never run `accept`), derived rows refreshed, stale list after. If a part is already in an open refusal
   (`2026-12-19_cadstale`, `2026-12-20_resync1219`), say which and leave its accept to the coordinator. The two
   spacers are in this list too.

## Out of scope (say so, do not fix)
- The cocking margin (1.48) and the 39.9 MPa stop floor: unchanged by this edit (SEAR-MARGIN "How far it gets").
- FE fields of the slider plates (FE-PLATES-1219) and the twin's effort rows (TWIN-SEAR-1219): if your saved slot makes
  one of their results stale, list it in `ideas` with the file and row.

## Rules
`run2/lock/6_solidworks.md` in full (backup first, edit the original sketch, fully defined sketches, zero rebuild
errors, the CAD toolbox recipe, what to do when SolidWorks stops answering), his machinable corners (r 0.75 end mill is
his; R0.6 strict minimum). No limit lowered, no check redefined, numbers labelled simulated / measured in CAD / assumed.
Handoff `docs/handoffs/SEAR-BACKER.md`: plain summary first, the edits as applied, before/after interference table, the
backer FE rows old -> new, the spacers and coil old -> new (SpacerA 5.675 -> 4.975, SpacerB 0.525 -> 0.425, coil 0.3 mm
along pin D, S1 leg to the cheek sides 0.175 / 0.175; both PETG spacers to reprint), the cad_sync commands for the coordinator, and `## Decisions`.
