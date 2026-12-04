# SAFE-NEW handoff: a manual safety outside the cocking lever's footprint (2026-12-04)

Status: **ready**. Design study, no SolidWorks edit. Frame B (mm, N, MPa, deg). Twin angles: trigger + = pull.

Script: `docs/safe_new/safe_new.py` (outlines cached from the 12-04 STEP exports in `docs/safe_new/outlines.json`,
results in `docs/safe_new/safe_new.json`, picture `docs/safe_new/safe_new.png`).
**Labels.** Outlines, clearances, stop angles: design values from CAD (12-04 part STEPs; lever meshes from the 11-30
export pack, the lever unchanged since). Latch angles, N_st: `simulated` (TRIG-HW `hw_twin.json`). Bolt, wire,
contact and section stresses, push force: `assumed` (hand calculations). Nothing measured.

**Recommendation: option A.** It keeps the push-through cross-bolt safety that TRIG-HW designed and moves it to
B(−209.50, 4.50), through the trigger's front arm, 5.0 mm clear of everything the lever sweeps. Every function of
the old safety is kept. The trigger stops, the stop bolt, the nut and every latch contact stay as they are.

## 0. Where the lever goes (the finding that places the safety)

- The crank turns **down**: the crank pin is below the body (`docs/trigger_v2/00_constraints.md`) and the lever
  plates clear the handles up to 135° (`docs/core/limits.md`). From stow (α 7.0°) to the rear stop (α 139.7°), the
  crank plates (|y| 4.5–16.9 over their length) only sweep the region **below and behind their stowed outline**.
- At stow the outline is the R5.0 boss about B(−229.887, 6.0), the straight edge from the boss down to
  B(−219, −2.5), and the web under the frame at z −2.5…−14.5.
- So the frame sides **forward of x ≈ −219 and above z 0** are never crossed by the lever, at any y. The handle (front
  edge x −220.89) and the Tensioner wing and root block (bottom z 12.9, |y| ≥ 13.9, x −217.4…−184) bound that window.
  Between them is a free side window **x −219…−200, z 0…12.9**, right above the trigger finger.
- The old bolt at B(−222.90, 6.50) was 6.81 from the lever pivot, inside the boss and the straight edge.
- The trigger's tail and the space above it (plates cut down to z 12–13, Tensioner rear block, handle wings, M4x30
  cross screw) have no room left for a safety. Inside the frame above the trigger, pins C, D, the sear stop and the sear
  spring fill the space. In the window, the trigger's **front arm** (solid from z −10.8 to the flat top at z 6.2) is
  the only trigger material within reach. Forward of the pivot it moves **down** when pulled, so a frame-fixed bolt
  through it blocks it.

**The break angle is absolute** (`hw_twin.json`: break + rest = 3.20° at 600 N μ 0.30 for rest −1.0, 0, +1.0, +1.5;
2.93° at 517 N μ 0.05). A safety fixed to the frame therefore keeps the same margin to the break at every
rest-bush setting. It does not need to ride on the eccentric bushes as the old one did.

## 1. Functions of TRIG-HW's safety (§2, §8) and what option A keeps

| # | Function (TRIG-HW) | Old value | Option A | Kept? |
|---|---|---|---|---|
| F1 | Blocks the **trigger** (not the sear, not the nut) | Ø4 bolt in TriggerRight pocket, 0.80° free travel from rest (0.24–1.06 with halves ±0.05) | Ø4 bolt in a TriggerLeft pocket; trigger stops at **1.03° absolute** nominal, **0.16–1.91°** with plate hole ±0.05 and halves ±0.05 worst-case | yes |
| F2 | Stays short of the break | break 2.80–3.38° from nominal rest; ≥ 0.64° margin (at +1.5° rest) | margin to the absolute break ≥ **0.89°** worst-case, at every rest setting | yes, larger |
| F3 | Two states, push-through, ambidextrous | Fire: +y end 5.0 proud, −y 2.0; push 3.0 to Safe | same: 32.0 bolt, Fire +y end at y 17.50, Safe at 14.50, travel **3.0** | yes |
| F4 | Felt: detent | two 90° V-grooves, Ø0.5 music-wire leg on the +y outer plate | two 90° V-grooves 0.5 deep, **Ø0.8** music-wire leg 12.0 free, preload 0.5: **≈ 9 N push** (`assumed`), wire 1430 MPa = 0.60 Rm | yes |
| F5 | Seen: red band in Fire only | band 2.4–4.2 (CAD-D5: 2.7–4.5) | band **2.9–4.8** from the +y end: shown in Fire (5.0 proud), hidden in Safe (2.0 proud) | yes |
| F6 | Holds a 150 N yank in Safe | 667 N on the bolt; groove root 787 MPa; bearing 62 MPa | **735 N**; neck root **773 MPa** nominal (1200 with Kt 1.55) vs Rm 2000; TriggerLeft bearing **80 MPa** vs 250; plate shear-out 63 MPa | yes |
| F7 | Holds the 45 N pull cap in Safe | 207 MPa | 220 N, neck **232 MPa**, bearing 24 MPa | yes |
| F8 | "Cock first, then Safe": Safe cannot be engaged after a shot (trigger held at 15.3° by the sear roller) | bolt shoulder meets TriggerRight's face | the Ø4 shoulder meets TriggerLeft's jaws at **every trigger angle from 2° to 22.09°** (checked at 2, 5, 10, 15.3, 18, 20.51, 22.09) | yes |
| F9 | Safe travel independent of the rest adjustment | the pocket moved with the bushes | the stop is fixed in absolute angle, and so is the break (above). Safe engages for rest **−1.6…+0.10°** (bench window −0.22…+0.10). A rest set past +0.10 (which already fails R8) makes Safe refuse to engage, which is visible | yes in substance; free travel from rest now varies (1.03° − rest) |
| F10 | Unloaded and free in Fire | full Ø4 rode in TriggerLeft's slot as the rest and overtravel stop | neck Ø2.60 free in a 3.0 slot of both halves over **−1.6…22.6°** (no contact found). The bolt carries no load in Fire | yes |
| F11 | Rest stop, overtravel stop, ±1.58° adjustment | same bolt | stay on the **fixed stop bolt** (CAD-D5, Gabriel's (a)), untouched | not safety functions, unchanged |

Nothing has to be dropped. The only change in form is F9: the free travel in Safe is no longer the same at every
bush setting. The margin to the break, the property that matters, is.

## 2. Options outside the lever's swept footprint

| | A. Cross-bolt through the front arm (recommended) | B. Rotary selector, same axis | C. Top tang slider and plunger on the trigger tail |
|---|---|---|---|
| Where | axis B(−209.50, 4.50), plain Ø4 H7 holes in the 3 plates each side | same axis; thumb lever at \|y\| 18–20 | slider on top behind the latch, Ø3 plunger down onto the tail ring top B(−222.9, 10.3) |
| Lever clearance | bolt and both ends **5.03** from the whole sweep (α 7.0–139.7); 6.4 under the Tensioner wing; 9.4 ahead of the handle | same for the shaft; the lever at \|y\| ≥ 18 is outboard of the crank plates (16.9) | lever never above z 11: clear |
| What it blocks, travel, force | trigger at 1.03°; push 3.0 mm, ≈ 9 N | trigger in both halves; 90° turn; ball detent | trigger tail (rises 2.4 at 22.3°); travel ≈ 2.9 |
| Parts changed | 6 plates: one Ø4 H7 hole each; +y outer plate (and its mirror): detent groove and anchor; trigger halves: a 1.5 tooth on the front-arm top, keyhole (TL) and slot (TR); new bolt and wire | same plate holes; identical keyholes in both halves; new shaft with 2 flats (2.80) and clip groove, thumb lever, E-clip, ball detent | Tensioner rear block and plate (TENS-ROOT2's part), HandleMiddle/TopHandle guide; the M4x30 handle cross screw must move (wall to a Ø3 plunger at x −222.9: **−0.01**); new slider, plunger, spring, detent |
| Machinable flat | yes: all cuts through, pocket R2.08, slot R1.5 ends, tooth blends R1.1, groove 1.6 (R0.8, strict class) | yes, same cuts; the lever is a flat part | rear block bore from the top: yes; slider guide: a second set-up |
| Strength at its loads | 150 N yank: neck 773 MPa / Rm 2000; bearing 80 / 250; front-arm net section 14 MPa at 600 N latch push | shaft across the flats 326 MPa; bearing 17.5 MPa (both halves engaged) | plunger 585 N, 83 MPa; bearing on the tail top OK |
| Cost to what is done | 2 trigger features, 1 hole per plate, 2 small parts | as A, plus 3 more parts, width +2.5 per side | re-opens TENS-ROOT2's part and the handles |
| Verdict | **recommended**: Gabriel's push-button concept and part designs kept, most compact (ends 5.0 proud) | works and is positive. Its lever must sit at \|y\| 18–20 and swing forward↔down, because the wing bars an upward swing. More parts | not recommended: disturbs the most finished work |

**Rejected without sizing: a safety on the sear.** If the safety blocks the sear's opening, the trigger can still slide
its release block off the roller in Safe. The sear then rests on the safety under the latch load (N_st 379 N at
600 N μ 0.30). Switching to Fire afterwards would fire the bow without a trigger pull. A sear block also fails F1.

## 3. Option A in numbers

**Geometry (rest pose, frame B).** Bolt axis Q = (−209.50, 4.50), r 6.564 from the trigger pivot P(−215.89, 6.0),
at −13.21°.
- Plate walls: 2.50 to the bottom edge, 3.06 to the trigger pivot hole, ≥ 4.6 to pins C and D, the sear stop and the
  sear pivot. Each of the three plates was checked on both faces; MidPlateV2's inner half is the trigger window there.
- Bolt clearances: 3.06 to the swept sear and roller, 16.1 to the nut sweep, 4.65 to pin D.
- New trigger material (the tooth and its blends), swept −1.6…22.6°: 2.59 to the whole sear and roller sweep, 1.06 to
  the sear spring coil on pin D (R2.7), 2.48 to leg S1, 2.75 to pin D, 4.76 to pin C.

**Safe and Fire (trigger halves).**
- TriggerLeft has a pocket R2.08, an arc band about P along r 6.564 from −14.81° to −13.11°. It admits the bolt for
  rest −1.6…+0.10°.
- Both halves have a 3.00 slot along the same arc from −14.81° to +9.39°. The slot opens through the new tooth's top,
  so no ring is needed above.
- Safe: the bolt is pushed 3.0 toward −y. The full Ø4 then fills TriggerLeft from y 2.95 to 5.25 (2.30 engaged, the
  same as CAD-D5's bolt), and the waist of the keyhole stops the trigger at 1.03°.
- Over-push past Safe ends after 2.55 more, when the full Ø reaches TriggerRight's face. Past Fire it ends after 0.3,
  at the −y shoulder.

**Loads (`assumed`).** In Safe, the trigger pushes the bolt 13° from straight down, toward the plates' bottom edge.

| Case | Bolt force | Neck root (nominal / Kt 1.55) | Full Ø | TL bearing | MidPlateV2 bearing | Plate shear-out |
|---|---|---|---|---|---|---|
| 150 N yank (finger at 32.16) | 735 N | 773 / 1198 MPa | 239 MPa | 80 MPa | 78 MPa | 63 MPa |
| 45 N cap | 220 N | 232 / 359 MPa | 72 MPa | 24 MPa | 23 MPa | 19 MPa |
| Limit | | Rm 2000 (hardened 58–62 HRC) | | 250 (7075) | 250 | 160 (6061 shear yield) |

- The keyhole's waist meets the bolt on its two edges, as TRIG-HW's keyhole did. At the 150 N abuse load those edges
  bed in locally (a few hundredths) into the conformal R2.08 arc. The nominal bearing above is the design value, as in
  TRIG-HW.
- Front arm, net section under the pocket (13.1 tall per half) at the 600 N latch push N_st 379 N, arm 11.4:
  **14 MPa** vs Sy 503.

**Latch and stops: no change, no re-check needed.**
- The stop bolt, its bushes and TriggerLeft's stop slot are untouched, so the rest stop is still at 0.000° and
  overtravel at 20.51°.
- The nut is untouched (frozen, lock §3): the bolt is 16.1 from its sweep.
- The cut features are ≥ 9 mm from the release block and its dowel (B −198.08, −0.86). The added material is
  2.59 clear of the sear and roller over the whole travel. The finger groove (TRIG-CHK1) and every sear–trigger
  contact face are unchanged.
- So no input of TRIG-CHK1/2's rules moves. The trigger loses 10.8 mm² net of section in TL and 6.2 in TR (about
  0.03 g each), which does not enter the quasi-static twin.

**Sensitivity (rule 2).**
- The Safe stop angle moves 0.87° per 0.10 mm of combined plate-hole and trigger-feature error at r 6.56: a
  governing input. At ±0.05 each the margin to the break is 0.89°. At ±0.07 each it is 0.54°. At ±0.10 each (0.20
  combined) it drops to about 0.
- The detent push force moves ±1.8 N for ±0.2 of wire preload.
- Bolt and plate stresses are far from their limits (≥ 1.7× at the abuse load): checked, not governing.
- Bench check of the Safe stop below (§5).

## 4. CAD change list for a later CAD task (frame B, design intent)

**Plates: OutPlateV2, MidPlate2, MidPlateV2 and their mirrors**
- **Ø4.000 H7 through hole**, reamed in the same pass as the other latch holes. Locate it from the trigger pivot
  hole: **6.390 ahead (+x), 1.500 below**, giving B(−209.500, 4.500) on the drawing pivot. The CAD pivot sits at
  −215.8867, so dimension from the hole (CAD-D5 decision 8).
  - In the plate frame this is X −4.500, Y 26.3867.
  - Walls: 2.50 to the bottom edge, 3.06 to the pivot hole.
- **+y OutPlateV2 outer face** (the mirror plate gets the same, CAD-D5 decision 9):
  - detent anchor Ø0.9 × 2.0 deep at B(−197.50, 5.60);
  - wire groove **1.6 wide × 0.9 deep** on the straight line from the anchor to B(−209.50, 6.57), running into the Ø4
    hole, with R0.8 ends (Ø1.6 end mill, strict R0.6 class);
  - the wire lies free in the groove, located by the anchor and the bolt;
  - the 1.6 width gives the wire its 0.33 lift to leave a groove.

**TriggerLeft (7075, flat). TriggerRight gets the tooth and the slot only**
- **Tooth:** the front-arm top flat is raised from z 6.20 to **z 7.70** between x −213.0 and −206.5 (rest pose). It
  blends into the pivot boss and into the horn with **R1.1** concave blends. Sketch intent: top line 1.70 above the
  pivot, parallel to the flat.
- **Keyhole (TriggerLeft, through):**
  - pocket: arc band about the trigger pivot, centre radius **6.564**, half-width **2.08** (R2.08 caps), from
    **−14.81° to −13.11°**. Cap centres are B(−209.544, 4.322) and B(−209.497, 4.511).
  - slot: **3.00 wide** about the pivot on the same radius, from −14.81° to **+9.39°**, cap centre B(−209.414, 7.071).
    The end cap opens through the tooth top.
  - R0.3 convex blends where the slot meets the pocket (as TRIG-HW).
- **TriggerRight slot (through):** the same 3.00 arc band from −14.81° (R1.50 closed end at B(−209.544, 4.322)) to
  +9.39°, open through the tooth top.
- Keep everything else: the stop slot, the old TriggerRight keyhole (it lets the stop bolt's neck pass and has no other
  function), the spring channel and tower, the block recess and dowel, the finger groove.

**New parts**

| Part | Definition |
|---|---|
| SafetyBolt | Ø4.000 h6 × **32.0**, silver steel 1.2210 or HSS blank, hardened 58–62 HRC, both ends chamfered 0.3. From the +y end: 90° V-grooves **0.5 deep** at **2.40 (Safe) and 5.40 (Fire)**; red band **2.9–4.8**; **neck Ø2.60 from 11.95 to 23.05**, R0.3 roots, shoulders 30° from the radial face (0.404 long) outside it: 11.546–11.95 and 23.05–23.454. Fire: +y end at y 17.50 (5.00 proud of OutPlateV2); Safe: 14.50. Mass about 2.5 g |
| SafetyDetentWire | music wire **Ø0.8** (EN 10270-1 DH): one end bent 90° into the anchor; straight leg along the groove, 12.0 free to the bolt contact, set on assembly to bear 0.5 into the bolt. The wire centre sits 2.07 above the bolt axis when seated (y 12.10, the groove's mid-depth) |

**Assembly mates (A. Slider)**
- Bolt concentric with the OutPlateV2-1 hole; its +y end face at 5.00 from OutPlateV2-1's outer face (Fire).
- Wire: three plane distances to OutPlateV2-1 (CAD-D5 decision 19 method). No Parallel mates (lock §6 crash note).

**Checks for the CAD task**
- Interference, trigger −1.6…22.3° with the bolt in Fire: none expected.
- With the bolt in Safe: first contact at about 1.03°.
- Lever α 7.0…139.7° against the bolt ends: ≥ 5.0 expected.
- `flat_mill_check` on both trigger halves and the +y plates.

## 5. Bench additions (`docs/trigger_hw/bench_sheet.md` stays; add at test 7)

- Safe engages with the rest set in the bench window.
- In Safe, the finger travel at the groove is ≤ 0.95 mm (1.9° × 29 mm). On a low-load latch, Safe on and a 45 N
  pull: no release.
- After a shot (trigger at about 15°), the bolt cannot be pushed to Safe.
- Push force on the bolt 6–12 N.

## Decisions

1. **Option A, a push-through cross-bolt through the trigger's front arm at B(−209.5, 4.5).**
   - Alternatives: B, a rotary selector on the same axis (more parts; its lever must sit at |y| 18–20 and swing
     forward↔down); C, a top tang plunger on the trigger tail (re-opens the Tensioner and the handles; collides with
     the M4x30 cross screw); a sear block (it carries latch load and fires the bow when switched off with the trigger
     held).
   - Why: A keeps the concept Gabriel chose (lock §3, "the cross-bolt button") and TRIG-HW's bolt, detent and red band
     designs. It changes the fewest finished parts (one hole per plate, two trigger features) and sits 5.0 clear of
     the lever's whole sweep.
2. **Safety fixed to the frame, not on the eccentric bushes.** The evidence is that the break is absolute (rest +
   break = constant in `hw_twin.json`), so the margin to the break is the same at every bush setting.
   - Alternative: a third eccentric bush pair at the new axis. It adds parts and a second adjustment, for nothing.
   - The pocket admits the bolt for rest −1.6…+0.10° and stops the trigger at 1.03°. Margin ≥ 0.89° worst-case against
     TRIG-HW's ≥ 0.64°.
3. **The slot opens through the top of a 1.5 tooth instead of a closed ring.** A closed ring would reach z 10.1 and
   meet the sear spring coil on pin D (bottom z 9.3). The tooth (top 7.7) keeps 1.06 to the coil.
   - For the interlock, the jaws only need to flank the neck up to 22.09°. They do: Safe cannot be engaged at any
     angle from 2° to 22.09°.
   - Alternative: a lower axis. The plate bottom edge allows z ≥ 4.0 at Ø4 (wall 2.0), and the gain is too small.
4. **Neck across both halves in Fire (11.1 long).** The safety bolt no longer has to be the overtravel stop in
   TriggerLeft, so both halves need only a 3.0 slot instead of TRIG-HW's 4.40 stop slot.
   - Alternative: TRIG-HW's layout (full Ø in TriggerLeft in Fire). It needs a 4.4 slot and a larger ring for no
     function.
5. **Detent wire Ø0.8 with a 12 mm free leg, V-grooves 0.5 deep.** This gives ≈ 9 N push at 0.60 Rm.
   - Alternative: CAD-D5's Ø0.5 wire with its ~4.9 mm leg. The cantilever estimate puts it at 1.57 Rm at pop-out
     (`assumed`).
   - The stop bolt keeps its own detent unchanged. Its stress is listed as an idea, not acted on.
6. **TriggerRight's old keyhole pocket is left in place.** The stop bolt's neck uses its slot; the pocket is unused but
   harmless. Removing it means a trigger edit for no function.

## Reproduce

    C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe docs/safe_new/safe_new.py --extract   # optional: re-read the STEPs
    C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe docs/safe_new/safe_new.py
