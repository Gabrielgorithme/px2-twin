# CAR-W handoff: carriage string seats next to the nut (Gabriel 12-05)

**For Gabriel, in plain words**
- Your direction works. Each carriage side plate is cut from 6.1 mm stock instead of 1.9. Above the body it grows
  inwards into a "head", with a small "tooth" hanging under the head. The string now turns round the tooth at 4.4 mm
  from the centre instead of 10 mm. It ends up 0.575 mm from the nut on each side, against about 4.8 mm today.
- That takes about 78 % of the jump in string tension between "string on the carriage" and "string on the nut".
  It also lowers the hook force at the rear stop by 8 % (388 → 358 N, E 35, simulated).
- The tooth, the plate and the screw joint hold at the rear stop at E 40 and at 600 N on the hooks.
- **Changed after the first audit:** the screw that clamps the two plates to the middle spacer was an M3 countersunk.
  Its countersink does not fit above the new string window (it would break into it), and there is no room for a
  screw head sticking out. It becomes a smaller **M2.5 socket head screw in a counterbore**, tightened to 0.57 N·m
  with a drop of oil, and sits 0.36 mm further forward. The 0.47 mm rub on
  MidPlate2 is designed out, and every other carriage function is unchanged.
- **One catch, at the front.** To stow, the tooth must pass through a groove in MidPlateV2. That groove cuts the thin
  bridge holding MidPlateV2's top strip, and the bridge would then be too weak. A short follow-up task has to fix that
  bridge first (Decisions D4). Until then CAD-CARW draws everything except that groove.

Design for CAD: `docs/cad/CAR-W_design.md`. Study, FE and figures: `docs/carriage/CAR-W/`. No SolidWorks was touched.
Labels: **CAD** (read from the 2026-12-04 export), **simulated** (twin or FE), **assumed**. Nothing here is measured.
STR-SEAT is not on main yet, so the peak load is the twin's rear-stop over-travel scaled to E 40, plus the
600 N-on-the-hooks overload (DESIGN_LOCK §2: "600 N is not a wall for the carriage").

## 1. Carriage functions, before and after

| function | today (CAD / simulated) | after CAR-W |
|---|---|---|
| where the string bears | plate notch at \|y\| 8.10–10.00; each leg turns on the plate's **sharp outer edge, \|y\| 10.00** | seat channel in the tooth; each leg turns on a **vertical R1.5 round centred at \|y\| 4.40** (twin-equivalent kink 5.05); cord centre z_C 19.389 (CAD-09 no-sliding seat) |
| cord strength on that edge (E 40, rear stop) | SF 8.97 (sharp edge, D/d < 1) | SF **11.55** (R1.5, D/d 1.58); 7.87 at 600 N on the hooks; contact 28.7 MPa; wrap ≤ 69.9° |
| hand-over to the nut (simulated, E 35, full draw) | gap to the nut 4.78 per side; Tp 195.2 N on the carriage, 179.8 N on the nut: **jump 15.4 N** | gap **0.575** per side; Tp 183.1 → 179.8 N: **jump 3.4 N (78 % removed)**; same share at the rear stop (78.3 %) |
| hook force at the rear stop (E 35) | 388.0 N | 357.6 N |
| closing the nut (closer rod, 3x7.5 dowels and trimmed iglidur bushings at C (5.32, 11.0), \|y\| 2.5–7.5) | unchanged | unchanged; the tooth bottom (z_C 17.60) is 6.6 above the closer axis |
| iglidur sliders, slots, rear-stop cushion (4.3x0 noses at pin B −183.52) | SLIDE-CHK worst flank 18.35 MPa | pins, slots and sliders untouched. The hook load drops 8 %, so the slider loads drop too (not re-run, conservative) |
| Ø5 rear pin and boss | bore Ø4.98 (CAD) | unchanged; wall around the bore after the MidPlate2 relief **2.22** (≥ 2.0) |
| lever and arm link (midarm on the rear pin) | unchanged | unchanged (lane outline below the body top untouched except the relief) |
| clearance to the nut (all angles, open 40–60° near the stop) | plate at \|y\| ≥ 8.10 | tooth/head at \|y\| ≥ 3.90; nut ≤ 3.325 at every angle: **0.575** |
| BoltGuide, bolt path | — | BoltGuide wall \|y\| 3.40 above z_B 23.0: **0.50**; the bolt lies inside the BoltGuide |
| body top (MidPlateV2, OutPlateV2, IgliCoating, MidPlate2 tops z_B 23.0) | — | head and tooth bottom z_B 23.60: **0.60** over the whole upright stroke |
| MidPlate2 at the rear stop | **rub: 1.45 mm² overlap, first contact 0.47 before the stop** (CAD-GAB2) | **0.50 clearance** (relief on the lane) |
| sear, midarm | far below | unchanged (nothing new below z_C 17.6) |
| stowing (tuck-in at the front) | stowed top z_B 22.79 (limit 23.0) | same pose and top 22.79, **but needs a MidPlateV2 groove the bridge cannot take yet (D4)** and a FrontSpacer pocket |
| string through the new lane window | — | cord to window bottom 0.364, top 0.386, to SliderSpacer 0.586, past the post's outer face 0.224 (worst, rear-stop over-travel) |
| cord vs BoltGuide wall tops (z_C 19.33) | −2.00 (cord crosses below; BAL-05 cuts the walls, DESIGN_LOCK §6) | −1.28 (0.72 better) |

## 2. Options compared

| | what changes physically | numbers | verdict |
|---|---|---|---|
| **(a) Gabriel's: integral head and tooth** | each side plate is one 7075 part from 6.1 stock (\|y\| 3.90–10.00): the old 1.9 lane, a 4.2 head above the window and a 2.0 tooth under it; SliderSpacer narrowed to \|y\| ≤ 3.90; M2.5x16 in a counterbore instead of the M3x20 countersunk (D5) | gap 0.575; jump 3.4 N (78 % removed); tooth 186 MPa (SF 2.44), lane corner 266 MPa (SF 1.71) at E 40 | **chosen** |
| (b) separate seat block on each side | the same shape split into flat plates screwed and doweled to the 1.9 plate: a 2.2 head plate and a 2.0 tooth plate (a single block can't be 2D, since the tooth is thinner than the head) | same gap and string numbers; 3 parts per side, the tooth root becomes a plate joint (no root fillet), and the in-plan couple (1572 N·mm per side at E 40) goes through dowels in a 75 mm² head | works, not better: more parts and a joint where (a) has metal |
| (c) tooth outboard at \|y\| 6.2–7.2 (the fallback for D4) | the tooth sits in MidPlateV2's outer half, groove cut from the outer face | gap to the nut about 2.9; jump about 6.7 N (about 56 % removed; linear interpolation in kink, `assumed`); MidPlateV2 bridge 142 MPa at its share (SF 1.69 on 240) | keep in reserve: only if the D4 follow-up cannot fix the bridge |
| a full-width seat across the nut | — | impossible: the open nut swings through the middle in the last 4.5 mm before the stop (the reason the closer rod is split, CAD-GAB2 item 3) | rejected |

## 3. Checks of the chosen design

Loads (simulated twin draw_force, p2_pick, kink 5.05, rear-stop over-travel, × 40/35 for E 40): per side Tp 217.5 N,
leg direction (0.939, 0.343) → **Fx 204.3 N forward, Fy 142.9 N inward** on the tooth. Overload: 600 N on the hooks →
Tp 319.4 N (Fx 300.0, Fy 209.8). 7075-T6, Sy 455 min (`assumed`, CAD-14).

| check | result | margin |
|---|---|---|
| C1 tooth root (FE `tooth_fe3d.py`, R1.0 / R1.1 fillets, tooth to x_C 4.0) | 186.4 MPa von Mises at the R1.0 fillet behind the round; mesh change 2.1 % between two densities | SF **2.44** static (E 40), **1.66** at 600 N; fatigue 10⁵ cycles R = 0 machined SWT **1.47** |
| C1′ same, hand calc (`car_w_study` S1) | 181.7 MPa | agrees with the FE within 3 % |
| C2 lane chord–post corner (FE `lane_fe.py`) | 266.4 MPa (p1 142.2) | SF 1.71 (E 40), 1.16 at 600 N; fatigue SWT 2.13 |
| C3 post base, chord nominal (hand) | 52.6 / 111.7 MPa | SF ≥ 4 |
| C4 head–spacer–head joint (M2.5x16 12.9, `spacer_joint.py`) | preload that keeps the head–spacer face closed (real SliderSpacer outline, linear rigid contact): **1094 N at E 40**, 1606 N at 600 N | 0.57 N·m, oiled (μ 0.10–0.14 `assumed`): preload 1123–1490 N. E 40: closed, margin **1.03** (0.91 if assembled dry, μ 0.16). 600 N: the front edge opens (onset at 1.03 × the E 40 load); screw ≤ 0.52 Rp, head bearing ≤ 315 MPa (fully open bound) < 455. Head bearing ≤ **249 MPa** at E 40 (allowable 250, TRIG-FIX); screw 0.48 Rp at tightening; thread strip 5.8 kN (D5) |
| C5 cord on the R1.5 round | realised strength 2513 N (STR-SIZE rule) | SF 11.55 (E 40), 7.87 (600 N); was 8.97 on today's sharp edge |
| C6 dry fire (DESIGN_LOCK §2) | the carriage is stowed forward of the brace line during any shot: its rearmost point is 18.7 mm in front of the string at brace (B x −23.9 vs −42.65) | no string load on the seat in a dry fire (`assumed`: the string overshoots forward of brace by less than 18 mm; not simulated) |
| C7 clearances over the stroke and nut angles | section 1 table | smallest: cord past the post 0.224; cord to the R1.0 root fillet 0.21 (cord Ø2.85); window 0.364 / 0.386; nut 0.575; BoltGuide 0.50; MidPlate2 0.50; body top 0.60 |
| C8 MidPlate2 rub (CAD-GAB2) | relief 0.50 on the lane, 4.43 mm² | boss wall 2.22 ≥ 2.0 |
| C9 screw hole and counterbore walls | CAD M3 countersink (Ø6.0) at the first-pass position: −0.20 (breaks into the window and through the top edge) | Ø4.8 counterbore: **0.40** (window) / 0.49 (top) in the lane, ≥ 0.33 in the head; Ø2.7 hole ≥ 1.38 in the head, ≥ 1.17 in the SliderSpacer (D5) |
| C10 plate around the counterbore (hand, `spacer_joint.py`) | the counterbore cuts the 1.9 lane over x_C 3.6–8.4 above the window | section through it 12.7 mm² (lane-only FE model had 5.1): 60 MPa nominal at E 40, 89 at 600 N. Head-to-lane hand-over in front of it (x_C 8.4–9.45, 2.6 mm², all of Fx, peak taken as 2 × mean, `assumed`): 157 MPa, SF **1.68** on shear yield at E 40, **1.15** at 600 N |

Sensitivity (rule 2): cord diameter 2.67 → 2.85 moves the equivalent kink by < 0.01 (5.042 both; the cord radius
cancels); E 35 → 40 scales every stress linearly by 1.143 (in the table). The contact band on the tooth (±1.0 mm,
`assumed`) is next to the peak but outside it (peak at z_C 20.78, band top 20.39).

### MidPlateV2 front bridge (check for the tuck-in groove)
- The groove (tooth swept + 0.3, 58.2 mm² in x-z, 2.7 of 4.0 deep from the inner face) crosses the only bridge
  between MidPlateV2's top strip and its front block (`midplate_bridge_fe.py`, run with the earlier 1.8 tooth, 49.8 mm²;
  the 4.0 tooth adds 8.4 mm² at the front end of the crescent).
- Load (`bridge_load.py`): the front pin's normal force on the strip, strip simply supported x_B −186…−5. The worst
  front reaction is **76.0 N total at E 40** (mid-stroke, string x −156; today's seat 82.3 N): 38.0 N per side. MidPlateV2's
  share is 15.5 N (lever rule between MidPlateV2 and OutPlateV2, `assumed`).
- FE at 41 N (one side, all on MidPlateV2): as drawn 275 MPa; **groove 738 MPa**; groove with a 1.5 mm tooth 598; groove
  from the outer face for option (c) 377. Scaled to the 15.5 N share: as drawn **104 MPa (SF 2.3 on 6061's 240)**;
  **groove 279 MPa (SF 0.86)**; option (c) 142 MPa (SF 1.69).
- So the groove cannot be cut into today's 6061 bridge. That is decision D4.

## 4. What the string gains (simulated, twin draw_force, p2_pick, E 35)

| | Tp on the carriage, full draw | Tp at the rear stop | hook force at the rear stop | string strain at the rear stop |
|---|---|---|---|---|
| today (plates, kink 10.0) | 195.2 N | 203.3 N | 388.0 N | 0.819 % |
| CAR-W (kink 5.05 equivalent) | 183.1 N | 190.4 N | 357.6 N | 0.795 % |
| string on the nut (kink 3.52) | 179.8 N | 186.8 N | 349.0 N | 0.788 % |

The equivalent kink: the real seat (cord wrapping an R1.5 round centred at |y| 4.40) gives the same half length as the
twin's construction at kink 5.042 (`car_w_study.equivalent_kink`); 5.05 is used.

## Decisions
- **D1. Gabriel's direction (a), one 7075 part per side from 6.1 stock**, not (b) separate 2D blocks or (c) an outboard
  tooth. (a) gets the seat to 0.575 from the nut with metal where (b) has a joint. (c) gives up about a third of the gain.
  No machining analysis: Gabriel makes it. The design asks only for an R1.0 floor fillet and R1.1 / R1.8 profile corners.
- **D2. Target gap 0.575 per side** (tooth inner face |y| 3.90). Set by the BoltGuide wall above the body top
  (|y| 3.40, 0.50 clearance), which is wider than the nut (3.325). Going 0.5 closer would mean cutting the BoltGuide
  walls for about 1.2 N of the remaining 3.4 N jump (linear in kink, `assumed`): not worth touching a finished part.
- **D3. Tooth lengthened to x_C 4.0, with an R1.0 root fillet and an R1.1 front corner.** At 1.8 long with the same fillets it
  reached 269 MPa (fatigue SWT 1.02); at 4.0 it reaches 186 MPa (1.47). The earlier extruded model (sharp root,
  41 % mesh change) is archived in `docs/carriage/CAR-W/_archive/`. A 6.0 tooth was not modelled (the fillet ran into
  the model's cut). The cord passes outboard of the tooth's flat face at every leg angle, so length costs nothing upright.
- **D4. Front tuck-in: the groove is described, not released.** The MidPlateV2 groove is required for stowing, but it
  takes the bridge to SF 0.86 even at MidPlateV2's estimated share (section 3). CAD-CARW draws sections 1–4 of the
  design and the FrontSpacer pocket and **does not cut the MidPlateV2 groove**. Until the groove exists, the new carriage
  cannot stow fully.
  - **Follow-up task (proposed, about one session):** "MidPlateV2 front bridge with the CAR-W groove". Candidates:
    - MidPlateV2 in 7075-T6: 279 MPa vs 455, SF 1.63 static, fatigue to check;
    - a re-shaped bridge (a taller section below the groove, if the front slot allows it);
    - a better-founded load share (FE of the pin across both plates).
  - **Fallback if none works:** option (c), tooth at |y| 6.2–7.2 (bridge SF 1.69, about 56 % of the jump removed).
  - Not escalated: section 0 lets me pick, and no limit is lowered.
- **D5 (reworked after audit #1). Head–spacer joint: M2.5x16 ISO 4762 class 12.9 in a Ø4.8 x 2.6 counterbore, axis at
  C (6.00, 24.00), 0.57 N·m with oiled thread and head.** The M3x20 countersunk could not stay: the band above the
  window is 5.69 mm, the CAD countersink is Ø6.0 (walls −0.20), and the first pass's "1.20 mm ligament" held only for
  a plain Ø3.2 hole. Alternatives, with numbers (`spacer_joint_metrics.json → options_fit`):
  - M3 cap or low head in a Ø5.8 counterbore: best wall −0.06. No.
  - M3 low head (DIN 7984, k 2.0) standing on the face: the stow swing passes 0.06 from IgliCoating, and OutPlateV2
    starts at |y| 10.5. No room for any proud head.
  - M2.5 countersunk (ISO 14581, countersink Ø5.0): 0.35 walls at the face, and a 90° cone pushes outward on them as
    hard as it clamps. Rejected.
  - Raising the head's top edge to make room: it would grow the MidPlateV2 stow groove, which already needs the D4
    follow-up. Rejected.
  - Chosen: a flat-floored counterbore, whose walls carry no clamp load.
  Where on x: forward helps the joint (less preload needed), rearward helps the hand-over to the lane in front of the
  counterbore. x_C 6.0 is where both pass (scan in `spacer_joint_metrics.json → x_scan`). At 5.8 the joint needs
  1330 N; at 6.3 the hand-over drops to SF 0.95.
  Torque: 0.57 N·m keeps the head bearing ≤ 250 MPa at the low-friction end (μ 0.10) and the joint closed at the
  high end (μ 0.14). Hence **oil on thread and head is part of the design**: dry (μ 0.16) the E 40 margin drops to 0.91.
  At 600 N (a one-off overload, DESIGN_LOCK 2) the face opens at its front edge; screw and bearing stay elastic.
  Re-checked with the real SliderSpacer outline (first pass: a 7.1 mm rectangle), the first pass's own M3 at 2170 N
  needed 1498 N (E 40) and 2200 N (600 N): its "no gapping at 600 N" claim did not hold either.
- **D6. The MidPlate2 rub is fixed on the carriage (0.50 relief on the lane), not on MidPlate2.** MidPlate2 carries
  the nut pivot, and its walls there are already thin (CAD-GAB2). The plate's boss keeps 2.22 mm around the Ø5 bore.
- **D7. FE memory.** The tooth FE runs at 2.8 GB peak (rule: about 3 GB). The earlier MidPlateV2 bridge FE needed
  8.9 GB and was not re-run: its ratios are used, scaled. A 3D FE of the plate with the counterbore was attempted for
  the rework. The layered gmsh model did not join the head to the lane, and the conforming rebuild went over 3 GB
  while SolidWorks was running, so it was stopped and removed. C10 is therefore a hand check with stated margins.
  Running it with CalculiX on Winder is listed as a follow-up.
