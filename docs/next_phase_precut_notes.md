# Before cutting: points left open when CUT-READY was removed (coordinator, 2026-12-20)

Gabriel removed CUT-READY from the queue on 12-20 ~11:30. These points were in its acceptance or came up in the 12-20
audits. Nothing here is a task yet. Each line says where it comes from.

## From CUT-READY's checklist
1. **PlateSliderV3_M, head pocket floor: use the r 0.75 corner-radius end mill.** The floor-to-wall corner of the head
   pocket takes the tool's corner radius whatever the CAD says. With r 0.75 fatigue passes (margin 1.12 at E37, thin);
   with r 0.5 it does not (0.98). Put it on the drawing or in the CAM. Source: `docs/handoffs/PLATE-FIX.md`, item 1.
2. **Knob screws: the CAD has M6 x 16, the shopping list has M6 x 20 grade 10.9 or 12.9 (K17).** The list is the one to
   follow (DRY-FIX: 5 mm of nut engagement; A2-70 is too weak). The CAD still needs to show M6 x 20, or the list and CAD
   must be made to agree some other way. Source: `docs/procurement/SHOPPING_LIST.md`, row K17.
3. **P29 (M2.5 threaded rod, core of the safety bolt) is still listed "A2 or 8.8".** It should say grade 8.8 only:
   SAFE-GLUE found A2 marginal (0.9-1.8). Source: `docs/procurement/SHOPPING_LIST.md` row P29; old CUT-READY acceptance
   (QUEUE.json before commit c7d22b8e).
4. **Koyo (JTEKT) HK0608 cam bearings (P30, two to buy) have no price.** Only quotes on request (123roulement,
   123bearing.eu); no genuine priced listing found in Gabriel's shops. Order D stays out of the totals until a quote
   comes back. Source: `docs/handoffs/HW-LIST6.md`, end of the file.

## Found in the 12-20 audits
5. **StopBlock98A has no key on the bar any more.** Flattening its back (Gabriel-approved, SEAR-BACKER) removed the
   stepped back that located it. It now rests on the HSS flat's face with its end on the -y MidPlateV2 face. Latched,
   there is a 0.9 mm gap to the sear lug, so it could shift in that gap and along the bar. Recommendation (coordinator
   to decide): a drop of CA glue between the block's flat back and the bar at assembly (primer for polyurethane if it
   does not hold). No CAD change. Printed lips around the bar would need a CAD edit and would eat the bar-to-S1-leg
   clearance, which is already 0.294 mm against the 0.3 rule. Source: `docs/handoffs/SEAR-BACKER.md` (branch
   `run2/SEAR-BACKER`), Decision 4.
6. **Spring coil to trigger sweep: 0.172 mm against the 0.2 mm rule.** The trigger moves, the coil does not. It is
   measured in 2D over all planes (conservative). SEAR-CAD read 0.235 mm on 12-19; the drop comes from re-reading the
   environment files, not from SEAR-MARGIN or SEAR-BACKER, which did not move the coil in the plane. CAD-RESYNC-1220
   re-measures it with the real y extent. Source: `docs/handoffs/SEAR-MARGIN.md`, "Findings on the way".
7. **Plate stress maps are judged against 276 MPa (6061-T6).** All plates are 7075-T6 (Gabriel 12-14,
   `run2/lock/2_build.md`). The twin's plate fields still store 276 MPa from the 12-07 BOM. That is conservative, but it
   is the wrong material. Every plate field should be re-judged at 7075 (369.8 MPa fatigue, 460 MPa static,
   `docs/handoffs/SEAR-7075B.md`).
8. **The twin still labels the sear 4140 steel in the latch model** (`sear_material_name`, a known drift item in
   `tests/test_drift.py`). The sear is 7075-T6. HSS-FATIGUE fixes its colour only.
9. **The twin's p2_sized trigger pull reads 12.3 N, under the 15 N floor.** That build still uses the TRIG-FIX latch
   geometry. SEAR-CAD's latch twin of the real design gives 18-25 N. The number was already low before TWIN-SEAR-1219
   (12.40 N). The build's latch spec needs to be brought up to the design. Source: `docs/handoffs/TWIN-SEAR-1219.md`
   (branch `run2/TWIN-SEAR-1219`), Ideas.
10. **Final check before cutting:** `python -m px2_twin.cad_stale` should list no live row behind the CAD (after
    CAD-RESYNC-1220), and the open `cad_sync` refusals should be closed.

## Found in TRIG-INSERT (12-21), open for the next run
Gabriel 12-21 ~12:15, when asked about item 11: "Let's do any real change in the next run which will be more optimized".
Neither item is accepted or resolved. Both must be settled before the trigger and sear parts are cut.

11. **The trigger's over-travel stop is too close to the 7 mm sear roller.** After a shot and on re-cocking, the roller
    pushes the trigger to 19.82 deg; its stop (SafetyStopBolt) is at 20.56 deg. That is 0.74 deg, or 0.233 mm at the
    roller, on nominal parts. The stack is +-0.42 deg RSS (fits) but 0.86 deg worst case, 1.06 deg with the bench rest
    at its limit (does not fit). If the trigger reaches its stop first, the sear jams on it when re-cocking.
    Recommended to Gabriel: trim ~0.13 mm off the over-travel flank of the trigger window at the stop bolt
    (TriggerLeft and TriggerRight), +1 deg of travel; the rest flank stays. Needs his yes, then a CAD worker task.
    Fallback: a bench check and filing that flank. Source: `docs/handoffs/TRIG-INSERT.md`, section 4, picture
    `docs/cards/TRIG-INSERT_margin.png` (branch `run2/TRIG-INSERT`).
12. **SEAR-BUSH's worst-build creep check must be re-run on the CAD contact outlines.** It gave 3.795 deg at 517 N
    against 4 deg. The nominal break at 517 N rose 0.30 deg with the true roller, so the worst build very likely passes
    4 deg. Bench test 5 still protects the real part. The bench sheet's test 7 ("trigger resting at about 15 deg")
    should read about 18.6 deg. Source: `docs/handoffs/TRIG-INSERT.md`, section 3.
