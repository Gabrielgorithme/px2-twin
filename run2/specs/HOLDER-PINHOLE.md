# HOLDER-PINHOLE: the rear limb holder's pin hole back under the target in a dry fire

## Why
HOLDER-THREAD (12-26, simulated) found that with the screws at the low end of their tightening the 8 mm pin takes more of the push: the holder's pin hole reads u 0.91 (about 0.94 on a fine mesh, 6061) and the riser's u 0.90 (7075) in a dry fire. No yield, but over the 0.85 target. More torque does not cure it. Geometry comes first and needs no question (Gabriel 12-21); nothing of it is machined.

## Gabriel's answer, 12-27 08:11 (read first)
"Yes, 7075 for the two holders". So: his handoff's Next steps 1, 3 and 4 with 7075-T6. In the same task:
- RearLimbHolder's material in the CAD, its note, BOM / order list source, and every sheet that says 6061 for it; the 25 000 shots and the 4.1 kN end re-read in 7075. Look up a stock price for the plate the holders need (French or European shop), "seen on" date.
- **Pin:** 10 x 12 is only sold by 100. 10 x 16 m6 hardened is 0.62 EUR each at visseriefixations.fr (seen 12-27, private and France confirmed), cut to 12: choose which end goes where (cut end in the holder or outside; your `p10cut` case) and say in the note how he cuts and dresses it (garage work, about 0.1 mm).
- **Cable knob washer K23:** the M8 24 x 2 in 300 HV isn't sold in small packs, and the 23 x 4 DIN 6340 leaves the screw's thread 0.5 mm short of the nut's end. Check by a hand sum or a small solve whether an ISO 7093-1 24 x 2 in 200 HV (easy to buy) holds the 453 MPa under the nut in a dry fire, or a flange nut (DIN 6923) does; then put the buyable one in the order list with an offer.
- `tools/fe` had a wrong clamp when a `cyl` fix and a plane fix share nodes (HANDLE-GRIP audit, 12-27; FE-CYL-PLANE repairs it): check that none of your cases has it, and say so.

## Inputs to use, not re-derive
- `docs/handoffs/HOLDER-THREAD.md` (numbers, `holder_ends.py dry:2600:100LR30:mu50`), `docs/dryfire/holder_thread/`
- `docs/handoffs/HOLDER-CAD.md` (saved shape, room: pin to limbs 2.60 mm, pin to screws 4.08 mm; its steps and scripts), HOLDER-SHARE's shape study

## Lock lines
`run2/lock/2_build.md` "Rear limb holders" (Gabriel 12-26: "Yes, the pin"); `run2/lock/6_solidworks.md`; DESIGN_LOCK "Do it without asking"; correct the original sketch or feature, never stack one on top.

## Files
- Change: RearLimbHolder; RiserStock, RiserLeft, RiserRight only for the pin hole's own size or mouth. Backup first
- New: `docs/cad/HOLDER-PINHOLE/`, a change record in `data/cad_snapshots/` WITH its line in `classification.json`, handoff with the `cad_sync` accept commands for the coordinator
- Must not change: the pin idea, the two M4 screws and their threads, the limbs' seat (3 x 11 mm, R1.5), the riser's other shapes, the look from outside beyond about 1 mm

## Steps
1. In the FE first, at both ends of the tightening range (2.69 and 4.10 kN), dry fire at the 9-in-10 load: the hole mouth's round or chamfer, the pin's length in each part, the pin's place, a stock 10 mm pin if the room allows, a little more metal round the hole. Smallest change that brings holder and riser to u 0.85 or less, 25 000 shots included. A stock dowel only.
2. If geometry can't do it within the room: say so with the best shape, and what the holder in 7075 would give. Don't change the material by yourself: park with that question.
3. Edit, save, read back; limb room and pin to screw at least as HOLDER-CAD's limits; two densities at the deciding spot.
4. In the same save the holder's `AssemblyNote`: the text in HOLDER-THREAD's handoff, "Next steps" 2.
5. One picture old against new, no codes. Order list source updated if the pin changes (do not rebuild the Excel file: the coordinator does).
6. Whole-assembly checks only after the save, each in its own call (SolidWorks crashed on one on 12-26).

## Done when
Holder and riser at u 0.85 or less at both ends of the tightening, saved with a clean rebuild; or the question of step 2.

## Size and budget
- Size: 2 agent-hours. Test budget: 15 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
Any other spot gets worse than today and over 0.85.

## Third audit (coordinator, 12-27): the merges only
Two audits read the saved CAD and passed it (tip `c756fcf4`). Since then the only change is the merge of main with one conflict solved by the coordinator: `data/cad_snapshots/classification.json` keeps both tasks' lines. Check that merge (`git diff-tree --cc`) and that nothing else moved since the passed tip. **Don't open SolidWorks:** HANDLE-CAD-BODY is editing in it. That is why `needs_sw` says none now; the CAD edit itself is saved and audited.
