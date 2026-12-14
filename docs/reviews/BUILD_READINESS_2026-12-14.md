> **Coordinator note 12-14:** item 2 is wrong as written. Gabriel: "The cams do have bearings, HK0608-INA". The Ø10 bore
> on the Ø6 pin is the HK0608 envelope; only the bearing part is missing from the CAD assembly (BOW-CAD inserts it).

# PX2 build-readiness sweep (2026-12-14)

Read-only sweep of `C:\PX2work\main` (handoffs, established facts, DESIGN_LOCK, QUEUE, state, IDEAS, backlog, procurement,
CAD export BOM and cad_sync reference), plus CAD-TOUCH's handoff in the merge worktree. Nothing was edited, SolidWorks
was not opened. Numbers are quoted from the files cited; my own estimates are marked **[my est.]**.
Already queued and not re-raised: TRIG-STOPS, TRIG-REVIEW-CHK, SEAR-BUSH, SAFE-SOURCE, TRIG-STOCK, PINS-SIMPLE,
TWIN-FE-TIME, TWIN-REVIEW-FIX, FE-MOVE3. The trigger area is covered by those tasks and this morning's review; I found
nothing there they miss.

## Summary

1. **The cams have no bearing.** The CAD cam bore is Ø10 on a Ø6 axle pin with nothing between. AS-SIZE sized a
   CuSn8 6/10 x 8.4 sleeve for it, and Gabriel's own brief says HK0608 needle bearings. Neither part is in the
   assembly or on the shopping list, and nobody has checked an HK0608 against the 2.3 kN shot / 3.6-4.5 kN dry-fire
   axle load. It blocks the build and decides part of the dry-fire margin.
2. **Nothing tells him how much to tighten the CableKnob M6.** With the screw loose it yields on a 154 gr shot
   (margin 0.75, FE-KNOB). Tightened to 8 kN it is 0.92 (AS-SIZE-FE). The fix is 3-5 kN (about 4-6 N·m) plus
   threadlocker, written on the list. Paper only.
3. **LimbClamp blind-bore corner: no valid stress at a normal shot.** It is drawn sharp, and the FE grows
   628 → 818 MPa as the mesh is refined. It yields on every shot as drawn. The fix is a corner radius on the
   drawing and one solve. The first shots are fine, but this part holds the cam axle, so it matters over the bow's life.
4. **PLA limb-clamp spacers under the M4 clamp preload were never checked** (about 60 MPa vs about 50 MPa for PLA,
   both assumed). STR-08 designed this joint metal-on-metal.
5. **Dry fire, left half-done:** the Tensioner wing +2.5 mm / R10.45 that Gabriel picked is not in the CAD, although
   the buy list already has the longer M6x20 screws for it. The "bolt-blocked latch" that DRY-FIX's option (a)
   included was never put to him and isn't queued.
6. **There is no bow-level first-shot sheet.** The trigger bench sheet covers the latch only. The other checks are
   spread over handoffs: string length and served cord (0.023 mm nut clearance at the top of the band), the
   left/right cam timing, staged draws, the nock marker test, knob torque, and the inspection list after a dry fire.
7. Smaller items: no fatigue check on the final cam at 154 gr (about 0.96 by my estimate; fine at 250 gr), Tensioner
   10⁵-shot life 0.81 at knob (c), sharp pocket corners on two plates, the riser rear corner under the holder lip,
   and the 154 gr energy floor (best estimate 10.64 J against 11 J).
8. Closed since the studies flagged them: the cam H1 root (FE-1212 trial 13, now in Gabriel's LeftCam, margin 1.43),
   the limb compression under the crown (LIMB-CROWN2, -0.694 %), the CableKnob, Tensioner, tip clamp and axle sizing
   (AS-SIZE, AS-SIZE-FE, TENS-ROOT2, FE-KNOB, FE-BOW), the riser slot end (7075, 1.45), the Ø5 carriage pin and the
   M2.5 carriage screw (oiled rule).

## Open items, ranked by severity for a first shot

Severity key: **safety** (can hurt someone at the first shots), **breaks a part**, **function/accuracy**, **cosmetic**.

| # | Part / check | Source | What was left open, why it matters | Closed later? | Verdict | Severity (first shot) | Smallest task that closes it |
|---|---|---|---|---|---|---|---|
| 1 | Bow-level bring-up / first-shot procedure | `docs/trigger_hw/bench_sheet.md:28-41` (latch only); `NOCK-CHK.md:29,184`; `established/STR-MODEL-CAD.md:4`; `run2_state/APPROXIMATIONS_2026-12-10.md:12-16` | The only bench sheet is the trigger's. Bow-level checks exist only as scattered lines: served cord in the nut groove (0.1088 mm clearance nominal, **0.0228 mm at the upper band**); string length ±2 mm (full-draw strain margin only 2.7 %, cable +0.021 % per mm short); the left/right cam timing (not modelled, both sides solved as one); staged first draws; the nock marker test; nut hardness; the knob torque (item 3); the inspection list after a dry fire (`DRY-FIX.md:231`); and TRIG-STOPS' "no full-draw release until the stops are sized". | No | open | safety (procedure) | One page, paper only: a bring-up sheet that collects these steps in order, with pass/fail values quoted from the established facts |
| 2 | Cam bore bearing (both cams) | `AS-SIZE.md:113-114, 127-129` ("BOM note for CAD-A": sleeve 6/10 x 8.4 CuSn8, not sintered); `AS-SIZE-FE.md:56`; `run2/specs/TWIN-UI.md:14` (Gabriel's brief: "riding on HK0608 needle bearings"); `data/cad_exports/2026-12-07_p2/bom.csv`; `data/cad_sync/reference.json` (A. Cam-1 has no bearing); `docs/procurement/SHOPPING_LIST.md` (no entry) | The CAD cam bore is Ø10 and the axle is a Ø6 pin. Nothing is drawn or bought between them. `OneDrive\PX2\Bearings\HK0608.SLDPRT` and its washer exist but are not in the assembly. The sleeve was sized for every case (1.65 at EA 1200, CuSn8). The HK0608 was never checked against the axle load: 2298 N at a 154 gr shot E40 (AS-SIZE-FE), 3589-4003 N dry fire (DRY-LOADS/DRY-FIX). The cam's axial spacing (washers) is not drawn either. | No | open | function: blocks the build (and breaks a part if an unchecked bearing goes in) | Gabriel picks sleeve or HK0608. Then a small task: maker static rating against the shot and dry-fire axle loads, the bore fit for that part in a 7075 hub, axial washers, then CAD (add the part) and the buy list |
| 3 | CableKnob M6 countersunk: tightening value and locking | `AS-SIZE-FE.md:33-35` (KNOB-7075: 3-5 kN, about 4-6 N·m, K 0.2 assumed); `FE-KNOB.md:22-25`; `screws_from_kits.csv:18` (K17: grade only) | **Loose:** the cone wedges the head and the screw yields at a 154 gr shot E40, margin **0.75** (FE-KNOB, `m6_screw_no_preload`). **8 kN preload:** screw **0.92** in 10.9 (AS-SIZE-FE, hand). The 7075 knob lip is 1.41 at 8 kN. No document tells Gabriel the value. | Partly: the knob material went to 7075 in CAD-TOUCH (merge queue, `wt2/merge/docs/handoffs/CAD-TOUCH.md:36,138`); the grade went to 10.9+ in HW-BUY2 | partly | breaks a part | Paper: add "3-5 kN, about 4-6 N·m, medium threadlocker, 12.9 preferred" to K17 and the bring-up sheet |
| 4 | LimbClamp blind-end Ø5/Ø6.05 axle-bore corner (4 clamps) | `FE-BOW.md:15` (628.5 → 739.3 → 818.3 MPa over three meshes, singular); `established/FE-BOW.md:4`; `DRY-FIX.md:192-194, 319-325`; `IDEAS.md:1818` | The corner is sharp in the CAD. At a **normal 154 gr shot** it has no finite stress and yields locally (DRY-FIX: "as it already does in a normal shot"). In a dry fire, whether it breaks "cannot be answered for a sharp edge" (2.4 → 5.5 % plastic strain with mesh). Its finite value depends on the corner the cutter or drill leaves, which nobody has set. AS-SIZE-FE's 1.45 there was superseded by FE-BOW. | No | open | breaks a part (fatigue). First shots are fine. Long term it is the part that holds the cam axle. | Drawing note: R0.3-0.5 (or the drill point) at the bore end, then one converged solve at the 154 gr E40 load with a 10⁵-shot check |
| 5 | LimbClampSpacer x4 in PLA under the M4x14 clamp screws | `CAD-SYNC.md:36`; `CAD-SYNC2.md:228` ("TO DO ... creep/preload loss unchecked"); `STR-08.md:107` (designed metal-on-metal so the walls stay parallel) | CAD-GAB2 made the spacers PLA. At a usual M4 8.8 preload: about 3.7 kN on 62 mm², about 60 MPa, against about 50 MPa for PLA (both assumed). Creep loosens the clamp screws or bends the 3.0 mm walls onto the limb edge. FE-BOW and AS-SIZE-FE model the spacer fused or rigid. | No | open | breaks a part (loosening). Low at the first shots. | Paper: a torque cap for those four M4 (about 1 N·m gives about 1.25 kN and 20 MPa **[my est.]**, K 0.2) and a re-torque after the first 20 shots. Or print or cut them in POM or aluminium. A one-line hand check. |
| 6 | Dry-fire prevention ("bolt-blocked latch") | `DRY-FIX.md:212-215` (option (a) = keep the mark **and** add the blocker, about 3 g); `DRY-LOADS.md:402` (C.4 no-bolt blocker); `run2_state/inbox/applied/20261213_115329_*_unblock_DRY-FIX.json` (the coordinator's summary of his pick leaves it out) | Gabriel accepted a permanent mark after a dry fire. The blocker that made dry fires "rare" in option (a) was never put to him, so it was not decided and not queued. Without it, a dry fire is one trigger pull away whenever the bow is cocked with no bolt. | No | open (his call) | breaks a part (accident case: yields, does not break, DRY-FIX) | One question to Gabriel. If yes: a study task (pawl on the sear, finger in the BoltGuide floor, latch rows at 517/600 N) |
| 7 | Tensioner wing +2.5 mm + leg-end R10.45, knob screw M6x20 | `DESIGN_LOCK.md:100` (his 12-13 11:50 pick); `DRY-FIX.md:20-31, 519-521`; `established/DRY-FIX.md:3-5`; `screws_from_kits.csv:18` | Picked by Gabriel and built only on a scratch copy (`Chamfer1` has to be re-picked after the R10.45). His `Tensioner.SLDPRT` still has the 5.0 mm wing. The buy list already carries M6x20 "replaces the CAD's M6x16", so the list and the CAD disagree. Today's wing in a dry fire: 805 MPa at C E40 EA 270 (margin 0.63). Normal shots pass on today's part (worst 1.07, CAD-SYNC2). | No (the coordinator left the CAD steps to Gabriel) | open | breaks a part (dry fire only) | Gabriel applies the two dimensions plus the chamfer re-pick, or a short `needs_sw` task with his OK. Then a cad_sync read. |
| 8 | Final cam, fatigue at a 154 gr shot | `FE-1212.md:329-341` (trial 13 part max 352.9 MPa, margin 1.43 at E35); `IDEAS.md` FE-1212 audit (E40 about 395 MPa, 1.27); `FE-1212.md:1591` ("fatigue spot to watch on every 154 gr shot"); method `AS-SIZE.md:75-77` (Goodman, S 240 at 10⁵, Su 572, assumed) | No fatigue row exists for the final cam. **[my est.]**, AS-SIZE's method on a 0 → peak cycle: about **0.96** at 154 gr E35 and 0.86 at E40. At 250 gr (Ts 983 vs 1404 N) about 1.37. | No | open | breaks a part (long life, not the first shots) | Shoot 250 gr and up by default, or one fatigue row on trial 13 in TWIN-REVIEW-FIX's cam re-solve |
| 9 | Tensioner 10⁵-shot life at knob (c) | `TENS-ROOT2.md:193, 197` | Wing 0.81 and root 0.91 at (c). (b) passes at 1.28. It only matters if the bench picks (c) (limbs measured at E ≤ 37). Item 7's thicker wing would help the wing, not the root. | No | open (conditional) | breaks a part (long life, only at (c)) | Re-check after the limb E is measured, or keep the knob at (b) |
| 10 | Energy floor at 154 gr | `established/SHOT-FLEX.md:5` (best estimate 10.64 J, η 0.74, band 0.66-0.80; floor needs η 0.7642) | The best estimate sits under the 11 J floor at 154 gr. 250/400 gr give 12.37/13.03 J at nominal η. Only a chronograph settles it. TWIN-REVIEW-FIX fixes the twin display, not the fact. | No | open (known) | function | Chronograph on the first shots (add to item 1) |
| 11 | Sharp pocket and profile corners on plates | `FE-COCK.md:21-26` (PlateSliderV3_M window corner, 440 → 517 MPa rising, 296 MPa 1 mm away = 0.59 of yield); `IDEAS.md:1903` (OutPlateV2 sharp inner corner, edge 176, lock asks R1.1) | The CAD corners are sharp. The real value is set by the cutter's corner radius, and nobody has set that for these pocket floors. | No | open | breaks a part (fatigue, low) | A CAM/drawing note: corner-radius cutter (r 0.5) on that pocket floor and R1.1 on the OutPlateV2 corner. Re-solve only if wanted. |
| 12 | Riser rear end under the RearLimbHolder butt lip | `FE-RISER.md:170-179`; `IDEAS.md:1091` | The FE pushes 379 N per limb through a sharp riser corner (singular, 369 → 984 MPa). "Does the real holder bear on a sharp riser edge there?" was left for the CAD owner and never answered. | No | open | function (local bedding-in) | One CAD look: is there a gap or a radius at that contact. Paper. |
| 13 | Tensioner mount (HANDLES option B) | `HANDLES.md:19-25`; `screws_from_kits.csv:14` (K13 still 6 x M4x30); `IDEAS.md:1848` and the HANDLES audit note (riser screws also take about 1.3 kN tension in a dry fire) | The recommendation "drop the M4x30 front cross screw" was not recorded as decided, and the list keeps it. If the 2.0 mm cheek tips do take load, the 6061 tear-out margin is 0.84 in a dry fire (1.69 per shot). The riser lip was never FE-loaded with the full pull. | Partly (K14 12.9 countersunk is on the list) | partly | function (dry fire only) | Gabriel says yes or no to option B. Optional riser-lip FE. |
| 14 | Final cam: no-break in a dry fire | `DRY-FIX.md:276-285` (solved on trial 7); `IDEAS.md` FE-1212 audit (final family: 559.8 MPa, PEEQ 1.22 %, one coarse mesh, indicative) | The two-mesh "nothing breaks, under 1 % permanent strain" result is on trial 7. Gabriel's cam is trial 13, with an indicative number only. | Partly | partly | breaks a part (accident case, low) | Ride along with item 8's re-solve: one dry-fire case on trial 13, two meshes |
| 15 | Cam step 10 (R0.1 on three flank edges) | `FE-1212.md:12-22, 2049-2052`; `docs/fe/fe1212/GABRIEL_CAM_EDIT.md` | The CAD edge is sharp. In metal the r0.2 ball leaves at least R0.2 (FE-1212). Trial 18 converges at 1.44. It was not applied to his LeftCam and is not on the Needs-Gabriel list. | No | open | cosmetic (CAD fidelity), if he machines that zone with the r0.2 ball | One yes/no to Gabriel, or leave it |

Fine to leave for a hobby prototype: 11, 12, 13, 15. Items 8 and 9 are fine for the first shots if he shoots 250 gr and
keeps the knob at (b).

## Checked and found closed

- **Cam H1 boss root**: AS-SIZE-FE CAM-ROOT-E40 (0.93), FE-CAM 0.69 at E40 (c), FE-1212 0.90 at today's 1404 N.
  Closed by FE-1212 trial 13 with the R0.5 roots, applied to Gabriel's LeftCam and MirrorLeftCam on 12-13: margin 1.43
  at E35, about 1.27 at E40 (`FE-1212.md:329-341`). The 0.1 mm skin (0.56, session 3) went with it.
- **Limb compression face under the crown**: -0.99 % (LIMB-ROOT) went to -0.694 % (LIMB-CROWN2, established).
  CAD-TOUCH's re-drawn limb leaves the crown and the FE as they were.
- **"Not sized" in BAL-04 and STR-03** (`BAL-04.md:92-94`, `STR-03.md:213-216`): the CableKnob, Tensioner, tip clamp
  and cam axle/bores were sized by AS-SIZE, AS-SIZE-FE, TENS-ROOT2 (1.13), FE-KNOB and FE-BOW (tension wall 2.72).
  The one exception is the blind-bore corner (item 4).
- **The 12-04 chamfer notch on Gabriel's Tensioner** (0.81-0.87): his 12-12 part removes it, worst 1.07
  (`CAD-SYNC2.md` sim on the 11:13 part).
- **CableKnob 6061 lip (0.77 at 8 kN)**: 7075 in the CAD via CAD-TOUCH (merge queue). The torque is still open (item 3).
  The K17 grade, A2 to 10.9+, was fixed in HW-BUY2.
- **RiserLeft dry-fire slot end** (0.80 on 6061): 7075 in FE-RISER-MAT / FE-RISER2, margin 1.45. CAD material set by
  CAD-TOUCH (merge queue). The 471-557 MPa unmasked riser spots are the masked singular rear corner (item 12).
- **Ø3 rear carriage pin overstress**: Ø5 hardened (TRIG-22, CAD-C: 243 MPa vs 500); P16 on the list is ISO 8734.
- **Crank pin u 0.94 on generic steel**: hardened ISO 8734, u 0.45 (DESIGN_LOCK §4; P13 from hardened 3x40 stock).
- **M2.5 carriage head screw, dry 0.96**: the oiled 0.57 N·m rule is on K01.
- **MidPlateV2 front bridge (CAR-W follow-up)**: MID-BR SF ≥ 1.54, fatigue 1.93; drawn by CAD-STOW.
- **String slip over the flat nock tab** (0.31 mm worst): BOLT-NOCK cross groove. The bench marker test is folded into item 1.
- **String and cable strength**: STR-SIZE SF 3.10 (cable, shot) and 2.56 (dry fire) against 2.5 / 1.5.
- **Bare bolt unstable**: BOLT-VANES, 5.15 cal.
- **Riser, limb holders, retainers, cocking plates, trigger plates**: FE-RISER/RISER2, FE-COCK, FE-HANDLE and FE-1212
  retainers (2.59-2.70) all pass on finite spots (sharp corners: item 11).
- **Sliders**: flank pressure 18.35 MPa passes. The pv over igus' continuous limit is a wear question for the bench
  (SLIDE-CHK). Fine for a prototype.
- **Release block in 7075** (906 vs 1162 MPa): decided and drawn (TRIG-NOBLOCK, CAD-GAB3).
- **Dry-fire string loads, tip-pin reversal, rear-stop limb peak 0.81 %**: decided or accepted by Gabriel
  (DESIGN_LOCK §2), not open.
- **Trigger** (stops, pin fit, spring pair, bonding order, stop bolt, sear bush, safety source): all in the queued
  tasks. Nothing extra found.
