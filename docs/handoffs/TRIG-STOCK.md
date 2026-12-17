# TRIG-STOCK handoff: stock Ø4 stop bolt, TriggerRight slot, detent wire out, Ø3 plunger, bush OD 6.0 (2026-12-16)

## In plain words
The trigger stop bolt is now a plain Ø4 × 24 pin you buy (ISO 8734 dowel) or cut from a Ø4 HSS drill shank.
There is no neck, no grooves and no detent wire. It sits in the two eccentric bushes, 0.5 mm below both outer
plate faces, held by a drop of Loctite 641 at the +y bush. TriggerRight now has the same 4.4 mm slot as TriggerLeft,
so both trigger halves hit the bolt together. The plunger is a 6.5 mm piece of the Ø3 dowel stock you already buy, in
a 3.1 channel. The spring channel is 4.3 wide for the 4.0 mm spring. The bushes are Ø6.0 instead of Ø6.5. That
removes the Ø6.5 reamer, and once set they are locked with thin CA. The trigger's rest and overtravel stops moved by
less than 0.01°. Order B drops from 92.32 to 64.04 €, all orders from 159.08 to 130.80 €, and tools from 158.19 to
132.55 €.

Full list of edits, volumes and interference tables: `docs/cad/TRIG-STOCK.md`. Record:
`data/cad_snapshots/2026-12-16_TRIG-STOCK.json`.

## Acceptance
1. **Stock Ø4 stop bolt, slot, P04 out, Ø3 plunger.**
   - `SafetyStopBolt` is a plain Ø4 × 24 with 0.5 × 45° chamfers. It needs no machining (ISO 8734 4 × 24). The garage
     fallback is a Ø4 HSS drill shank cut to 24 ± 0.1 and deburred.
   - `TriggerRight` carries TriggerLeft's 4.4 slot: the keyhole cut was deleted and the RightBlank configuration
     un-suppresses the slot.
   - The P04 detent wire is out of the CAD (DetentWire-1, its 3 mates and the plate's anchor hole and groove), out of
     the shopping list and out of the bench sheet.
   - The plunger is Ø3.0 × 6.5 from P14 stock, in a 3.1 channel.
2. **Angles unchanged; interference clean.** Values are measured from the CAD with IInterferenceDetectionMgr
   sweeps on A. Slider:

| Quantity | Before (SEAR-BUSH CAD) | After | Change |
|---|---|---|---|
| Rest stop, first contact (bolt vs TriggerLeft) | −0.8052° | **−0.8053°** | 0.0001° |
| Rest stop, TriggerRight | did not touch (keyhole) | **−0.8053°** (same volumes as Left) | now both halves stop |
| Overtravel stop, first contact | ≈ 19.86° | **19.871°** | 0.006° |
| Safety stop angle | SAFE-NEW | unchanged | not edited; nearest edit 13 mm away |
| TRIG-CHK1 stop rows (bolt axis B(−223.0811, 6.4225), eccentric 0.20, bush 22.8°) | — | same axis, same eccentric, same Angle15/16 | 0 |

   - At rest, nothing involves the bolt, the bushes, the plunger, the spring or the trigger halves. What remains is
     pre-existing and listed in the change log.
   - In the pull, the plunger overlaps the bolt by 16.2 mm³. That is by design: the plunger is a rigid solid in the
     CAD and slides back on the spring at the bench, the same as CAD-D5's 10.9 mm³ entry.
3. **Backup checked, CAD saved, twin re-read; lists, Excel, handoff.**
   - Backup: `PX2_backup_2026-12-16_TRIG-STOCK_run2.zip`, 231 entries, testzip clean.
   - CAD: 11 parts, A. Slider and PX2 saved with save_verified at 0 errors / 0 warnings, and STEP exported. PX2 was
     saved alone, confirmed by the mtimes of all 211 CAD files.
   - Shopping list: CSV and SHOPPING_LIST.md updated.
   - Tools: CSV and TOOLS_LIST.md updated.
   - Excel rebuilt with `make_xlsx.py`; it reports "every price matches".
   - Handoff: this file.

## Twin re-read
- Command: `python -m tools.cad_sync cosmetic --tag trigstock --no-mesh` (about 10 min).
- The guard answered REFUSE, as it must after real geometry edits. The record was moved to
  `audit_out/trig_stock/2026-12-16_trigstock.json`, which git ignores; a record left in `data/cad_sync/records/` fails
  `test_cad_sync`.
- Compared against SEAR-BUSH's last read (`ref_searbush4.json`, log `guard_vs_searbush4.log`), the guard lists only:
  - this task's parts: TriggerLeft, TriggerRight, SafetyStopBolt, TriggerPlunger, TriggerSpring, EccentricBush and the
    three plates with their mirrors;
  - the deleted DetentWire;
  - one line that is a read artifact: "SliderBody_MidPlateV2 (and its mirror): r 0.9 at (−21.0334, 67.8514) moved or
    gone". Both reads hold 18 cylinders and one R0.9 entry each, and the bounding box is identical. The volume change
    12686.899 → 12696.717 is exactly the Ø6.5 → Ø6.0 hole (+9.818 mm³), and inventory_diff shows only R3.25 → R3.0.
    The guard picked a different R0.9 face because the face order changed; the geometry did not change.
- The twin's numbers for these parts come from the CAD values above. Re-running the latch twin on the new read is a
  follow-up (below).

## Review points checked before use
- **TRIG-REVIEW-CHK "bush OD 6.5 → 6.0":** applied. The thin wall goes 1.05 → 0.80 (6.0/2 − 2.0 − 0.20).
- **TRIG-REVIEW-CHK "a radial 0.8 notch leaves a 0.19 mm wall":** the premise is wrong. The two face slots in
  EccentricBush are cut **axially**, 0.8 deep from the end face, so the wall under a slot is still the full radial
  wall. I read the cut direction from the part. The slots stay; they are the screwdriver slots for turning the bush.
- **S1 spring channel 3.9 → 4.3:** applied, and the depth is 2.15 per half. The tower wall is 1.00 mm, which HW-BUY S1
  accepts.
- **HW-SIMPLIFY's 1.55 depth for the plunger section:** not used. One depth, 2.15, for both sections keeps the plunger
  centred on the spring and needs one cut. The plunger sits on the channel floor in neither case (it is mated
  centred).

## Hand checks (`assumed`)
- **Bolt bending:** 2 × trigger stop load over the 24 mm span between the bushes gives σ ≈ 301–316 MPa against Rm 1300
  (dowel, hardened). The factor is about 4.1–4.3; the drill shank (HSS) is stronger.
- **Plunger on the bolt:** contact ≈ 423 MPa, slightly lower than with Ø2.8.
- **Bush hold:** the turning torque from the stop load is ≈ 67 N·mm, against ≈ 150 N·mm of friction in the H7 bore with
  μ 0.15 assumed. The CA is the lock; friction alone already holds.

## Decisions
- **TriggerRight slot:** un-suppressed TriggerLeft's slot in RightBlank instead of redrawing the keyhole, so the two
  halves share one sketch and stay identical.
- **Bolt position:** centred, 0.5 recessed below both outer faces (24 long, plate stack 25). Its ends stay inside the
  plates and nothing catches on them.
- **One channel depth, 2.15,** for the plunger and spring sections (see review points).
- **TriggerSpring model:** De 4.0 / Di 2.6, the bought S1 spring.
- **Detent features in OutPlateV2:** deleted, because nothing uses them without P04. SAFE-NEW's `Safety detent` is a
  different feature and was not touched. `DetentWire.SLDPRT` and its STEP are kept as files.
- **Bush OD 6.0** applied, with the face slots kept as turning slots. The bench sheet's 45° turn cap is removed
  because it existed for the radial notch that is not there.
- **Bush lock:** thin CA wicked in at the rim after setting, not Loctite 243. The bush is a press-free H7 fit, CA
  reaches into it, and Gabriel has CA. To reset, heat the bush or crack the CA with a turn.
- **Bolt retention:** Loctite 641 (already on the list) at the +y bush, not 648. Retaining compound of medium strength
  lets the pin be pushed out for service.
- **P37 dowel Ø4 × 24 ISO 8734** is the primary choice, with the Ø4 drill shank as fallback. The price was not read, so
  P37 is `in_totals no`.
  - Fit note: an m6 dowel in the Ø4 H7 bush bore can be tight. If it does not slide through by hand, use the drill
    shank (h8).
- **Plunger orientation fixed:** the plunger had been upside down since CAD-D5. It now has two mates on the spring
  section (Distance99, Distance100), because the plunger and spring walls are 7 µrad off parallel and mates on both
  over-define it.
- **Only PX2.SLDASM saved** at the top level. The ~128 load-time "modified" documents were left alone.

## Follow-ups
- Re-run the latch twin and the TRIG-CHK1 rows on the new cad_sync read, once the coordinator accepts the guard's
  REFUSE as the expected result of this geometry change.
- Read P37's price from the supplier at ordering and switch `in_totals` to yes.
- `DetentWire.SLDPRT` / `STEP/DetentWire.step` are unused and can go to `_archive/` whenever convenient.
