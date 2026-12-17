# PINS-SIMPLE: dowel and pivot simplifications (HW-SIMPLIFY I2, I3, I5, I8), 2026-12-15, round 2 2026-12-16

## Plain summary

All four ideas passed their checks. They are in your CAD and on the shopping list.

1. **Release-block pin (I2):** a 9.2 ±0.1 piece of the Ø1.0 music wire you already buy (P06) replaces the Ø1 dowel
   pack (P20, −7.40 €). The pin carries no load. It sits in a 9.4 mm cavity: 1.2 mm in each trigger half and 7.0 mm
   through the block. It floats 0.1-0.3 mm and keeps at least 0.9 mm in each half. One new requirement: the piece
   must be straight. Its bow can be at most 0.04 mm, or it pushes the block sideways in its Ø1.10 hole. Measure it
   with calipers across the piece: it must read 1.05 or less. If your reel is too curved, the shank of a Ø1.0 drill
   does the same job.
2. **BoltHold pivot (I3):** an M2 x 10 socket screw from your kit, threaded into the bracket ear (tapped M2), now
   carries the arm. The grooved rod (P19) and the e-clip kit (F03) are out (−19.77 €). **The arm hole stays Ø2.0,
   reamed as before** (round 2 change: the spec's Ø2.1 was too loose). The arm turns on the thread crests, so it can
   rock: with the reamed Ø2.0 hole at most ±2.4° each way, and the foot moves up to 1.8 mm sideways. The foot then
   still presses on the bolt within 12° of the top (17° if the bolt also leans the other way), so it holds the bolt
   down with at least 95 % of its force, and the bolt's tang still slides under it (gap 0.10 instead of 0.15). With
   the Ø2.1 hole the foot could slide 3.6 mm off and press on the side of the bolt (58-71°, a third of the hold).
   In the CAD the rocked arm hits nothing (nearest 0.64 mm, the stop pin). Bench check: the arm must turn by its own
   weight on the screw before the spring goes in; if not, try another screw from the kit. Never drill it out.
   The head sits 0.2 mm off the arm, where the e-clip was, 23.7 mm from the bolt and 34 mm from the BoltGuide.
3. **Ø2 pins at bought length (I5):** only one Ø2 x 24 pin is left in the CAD (pin C, after STOPS-CAD). At its
   bought 25 mm it sits flush with both outer plates. Over the lever's real travel it stays 9.7 mm from the crank
   plates. Nothing to grind. The 6 x 26 half was dropped earlier (needle-roller cam axles).
4. **Eccentric bushes (I8):** they are now made to fit on assembly: the OD turns by hand in the reamed hole, and the
   offset is 0.20 ±0.03. A looser offset changes how far each mark angle moves the trigger. So the bench rule is now
   the **rest angle** (set point −0.33°, never past −0.67°), with a table in the bench sheet that converts it to mark
   angles for the offset you measure. One example of why: 25° down on a 0.23 bush would be −0.77°, past the −0.74°
   creep limit.

Order B goes from 119.49 to **92.32 €** and all orders from 196.74 to **169.57 €** (Excel read back by make_xlsx.py); after merging main (HW-LIST4 took the Ø6 pack out of order C, 77.25 → 66.76 €) all orders are **159.08 €** (make_xlsx.py read-back).
The no-cost sear-plate line ("from your own steel plate, 28-45 HRC") is added as P35 (P33 was taken by STOPS-CAD's printed sleeves on main, renumbered at the 12-16 merge). No sear quote or purchase line
existed to remove.

Not done: **idea 6 from the trigger review** (BoltHold gap 3.5 → 4.5 for a stock 3-coil spring). One search of
your sources found no stock Ø1.0 torsion spring with ID 3.5 and 3 coils on Amazon.fr. The only hits were
made-to-order makers and trade catalogues (HPC, Misumi), and none was checked. The spec says to apply it only if a
real one exists, so the ear stays where it is and the hand-wound 2-coil spring (S3) stays.

## Numbers (labels: cad = measured in your SolidWorks assembly 12-15; assumed = hand / catalogue)

Source: `docs/pins_simple/pins_simple.py` → `pins_simple.json`; CAD record `docs/cad/PINS-SIMPLE.md`.

| Idea | Check | Value | Limit / was | Label |
|---|---|---|---|---|
| I2 | pin load | 0 N | - | simulated (TRIG-NOBLOCK) |
| I2 | cavity / wire | 9.4 / 9.1-9.3, float 0.1-0.3, min engagement 0.9 per half | wire must not bottom: ≤ 9.4 | cad + assumed |
| I2 | allowed bow (block hole radial clearance, wire +0.015) | 0.0425 mm; needs natural bend radius ≥ 249 mm | a 0.10 bow pushes the block with about 34 N | assumed |
| I3 | M2 thread in the 2.5 mm 5052 ear | strips at about 1070 N | load < 4 N (×270) | assumed |
| I3 | arm ligament to the set-screw hole / boss wall | 1.20 / 1.20 mm (Ø2.0 hole, unchanged) | - | cad |
| I3 | ear ligament pivot to stop hole | 2.105 mm | was 1.905 | cad |
| I3 | spring bore radial clearance on the shank | 0.76 mm | was 0.75 | cad + assumed |
| I3 | arm rock on the crests (±c/L each way), foot side shift, Ø2.0 H7 hole | play 0.019-0.124; ±0.025 typical / ±0.0413 rad worst; ±1.09 / ±1.80 mm | arm free (play > 0) | assumed |
| I3 | foot contact off the shaft crown at worst rock | 11.6° (cad), 11.8° hand, 17.3° with the bolt 0.25 the other way; hold-down ≥ 0.955 P | Ø2.1 hole: 58.4° / 70.7°, 0.33 P (rejected) | cad / assumed |
| I3 | tang gap under the pad at worst rock about x | 0.103 (cad), 0.088 hand bound | > 0 (0.150 at rest) | cad / assumed |
| I3 | rocked arm ±0.0413 rad vs neighbours | stop pin 0.639, BoltFletch 2.12, bracket 3.30, BoltGuide 4.28, MidPlateV2 4.72 mm | > 0 | cad |
| I3 | screw clearances | bolt 23.68, BoltGuide 34.25, spring 0.46, stop pin 0.91, set screw 0.97 | > 0 | cad |
| I5 | pin C 25 vs crank plates, α 7 → 139.7° | ≥ 9.71 mm | > 0 | cad |
| I5 | pin C vs Tensioner / trigger halves / handles | 1.40 / 2.20 / 4.72 mm | > 0 | cad |
| I8 | adjustment range at offset 0.17-0.23 | ±1.35-1.82° | was ±1.585 | assumed |
| I8 | overtravel at the +0.23 extreme | 18.69° | ≥ 18 | assumed (TRIG-HW 20.51 nominal) |
| I8 | mark for rest −0.67° at e 0.17 / 0.20 / 0.23 | 29.8 / 25.0 / 21.6° down | rest −0.74° creep limit | assumed |

Interference (Load and Preload): new only the M2 screw in its Ø1.6 tap hole, 2.827 mm³ (modelled thread). No change
moved any component (all 261 instances compared in both configurations). The twin's reference was updated for the
edited parts (cad_sync record `2026-12-15_pinssimple`; round 2: `2026-12-16_pinssimple2`, read-only, 174 files identical, BoltHoldArm accepted at 636.601 mm³). The mesh set was not rebuilt: it is still blocked by other
tasks' refusals (cam, plates, Tensioner, STOPS-CAD parts).

## Files

- CAD (OneDrive PX2): StopPin2x24, TriggerBlockDowel, BoltHoldArm, BoltHoldBracket, new Fasteners/M2/M2x10,
  A. Handles, PX2; STEP of the four parts. Backup `_backups/PX2_backup_2026-12-15_PINS-SIMPLE_run2.zip` (checked).
  Round 2 (12-16): BoltHoldArm hole back to Ø2.0 and its STEP only; backup `_backups/PX2_backup_2026-12-16_PINS-SIMPLE_run2_round2.zip` (checked).
- Repo: `docs/cad/PINS-SIMPLE.md`, `docs/pins_simple/pins_simple.py|json`, `data/cad_snapshots/2026-12-15_PINS-SIMPLE.json`
  (+ classification), `data/cad_sync/records/2026-12-15_pinssimple.json`, `data/cad_sync/reference.json`,
  `data/cad_sim_deps.json` (M2x10 registered as a no-sim fastener), `docs/procurement/` (list, CSVs, Excel),
  `docs/trigger_hw/bench_sheet.md` §3 (rest-angle rule and offset table), `docs/handoffs/TRIG-HW.md` (bush drawing
  line annotated in place).

## Decisions

1. **I2 keeps the trigger halves' Ø1.0 holes.** Alternative: open them to Ø1.1 in the CAD. Why: the pin carries no
   load, so a slightly tight hole on the wire can be opened with a drill at assembly (assembly note). This avoids
   editing TriggerLeft and TriggerRight, which TRIG-STOCK is about to change. The new requirement this check found is
   straightness, not fit. It goes on the list as a caliper check, with a Ø1.0 drill shank as the fallback.
2. **I2's CAD material stays Alloy Steel.** Music wire (C85) has the same density, so the mass is unchanged. Changing
   the material name would add a material line to the twin's guard for no gain.
3. **I3 keeps the arm's Ø2.0 H7 reamed hole, not the spec's Ø2.1 drilled hole** (round 2, 12-16; round 1 chose Ø2.1
   on a rock formula that was off by 2x, caught in audit). A Ø2.1 hole lets the arm tilt ±c/L = ±0.081 rad each way
   on the crests: the foot slides up to 3.55 mm sideways, off the Ø5 shaft's crown, and presses at 58° (71° with the
   bolt's groove play), which keeps only a third of the 1.54 N hold-down and pushes the bolt sideways with 1.45 N. The
   reamed Ø2.0 hole gives ±0.0413 rad worst: contact 11.6° off the crown (CAD), hold ≥ 0.955 P, tang gap 0.103, and
   at typical play (±0.025 rad, 1.09 mm) the foot stays on the crown. It is still free on the screw: its tightest
   play is 0.019 (H7 low end on a 1.981 crest). Alternatives: a shoulder screw or a sleeve (new parts, back to buying
   what I3 removes) or Ø2.1 with a CAD check at ±0.081 (fails the hold). Why this one: it works with the reamer already
   on the list, and it is the arm as it was before this task (BoltHoldArm volume back to 636.601 mm³, ligaments 1.20).
   Only the arm part and its STEP were saved; the assemblies need no save for a hole size.
4. **The screw is held by threadlocker in the ear, with the head 0.2 off the arm.** Alternative: a nut on the ear's
   outer face. Why: there is only 0.8 mm of thread past the ear, too short for a nut, and threadlocker (C02) is
   already on the list.
5. **I5 applies to pin C only.** The sear stop, nut stop and pin D became Ø3 x 24 dowels in STOPS-CAD (live CAD).
   Those are cut from the 3 x 40 stock anyway, so their length is a cut, not a grind. The P11 line follows the live
   CAD. Note for the merge: STOPS-CAD's branch rewrites the same P11 line. Its cut plan says "1 piece ground 25 -> 24
   (pin C)", and that part becomes "as bought, 25".
6. **I8's limit is the TRIG-HOLD rest angle (−0.67°), not the spec's "rest ≥ −1.0°".** Why: −1.0° is TRIG-HW's
   older limit. The current bench sheet's never-past limit is 25° down = −0.67°, because creep passes 4° beyond
   −0.74° (TRIG-HOLD). Writing −1.0° would loosen a rule TRIG-HOLD tightened.
8. **The twin's CAD reference now also holds six parts other tasks drew.** Those parts are StopDowel3x24,
   NutStopSleeve, SearStopSleeve, SearSpringSpacerA and SearSpringSpacerB (STOPS-CAD) and HK0608 (BOW-CAD). This task's
   CAD read is the newest record, and the live CAD has those parts, so `tests/test_cad_sync.py` needs them in the
   registry and the reference. I copied STOPS-CAD's registry change verbatim (`git diff main run2/STOPS-CAD`, so the
   merge is identical) and accepted only those six parts, by name. Their groupmates are not refreshed, so the guard
   still flags STOPS-CAD's moved SearSpring and the other tasks' refusals. Alternative: leave the tests failing until
   STOPS-CAD merges. Rejected because nothing in either branch would add the read.
7. **Idea 6 (gap 4.5, stock 3-coil spring) not applied:** no stock spring found in his sources (one search). See
   the summary.
- **Merge with main 12-16 (STOPS-CAD).** Conflicts in `classification.json`, `SHOPPING_LIST.md` and `shopping_list.csv`
  resolved keeping both: both snapshot records classified; P11 keeps pin C at its bought 25 (PINS-SIMPLE) plus the
  STOPS-CAD note (only one Ø2 pin left, the other three are Ø3 x 24 from P14); the Ø3 cut row is main's (12 of 500,
  4 x 10 since P27), so the dowel table reads 17 cuts. The sear-plate line is renumbered P33 -> P35 because main's
  STOPS-CAD printed sleeves already use P33/P34 (alternative: renumber main's printed parts, which more files cite).
  The CAD needs no change: PINS-SIMPLE round 2 (12-16 05:54) was applied on top of STOPS-CAD (12-15 17:27) in the same
  assembly. `make_xlsx.py` read-back: every price matches, all orders 159.08 EUR, unchanged.
