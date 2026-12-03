# TRIG-HW handoff: the small parts the latch needs (2026-12-03)

Status: **ready**. Frame B (mm, N, MPa, deg). Twin angles: trigger + = pull, sear + = closing, nut + = opening (in
frame B a twin angle d is a rotation by −d about the part pivot).

Scripts: `docs/trigger_hw/trig_hw.py` (geometry, stops, springs, pins, impact → `trig_hw.json`, `trig_hw_layout.png`),
`docs/trigger_hw/hw_twin.py` (latch twin reruns with the new stops and springs → `hw_twin.json`),
`docs/trigger_hw/hw_geom.py` (outlines: CAD-D3 trigger, TRIG-FIX sear, TRIG-NUT steel nut, plate silhouettes).
Bench sheet: `docs/trigger_hw/bench_sheet.md`.

**Labels.** Angles, latch forces, captures: `simulated` (2D latch twin, TRIG-FIX rules, TRIG-NUT steel nut).
Clearances, stop angles, slot geometry: design values computed on the outlines. Spring rates, wire stresses, pin
stresses, release impact: `assumed` (hand calculations). Nothing is measured.

**The latch geometry is unchanged:** nut, sear, release block, block angles, pivots B(−185.9867, 16.0),
B(−195.4327, 9.5901), B(−215.89, 6.0). Every new part is outside the latch contacts.

---

## 1. What was missing, what this adds

| Function | Before | Now |
|---|---|---|
| Trigger rest stop | none (twin fixes the trigger at 0) | **safety-stop bolt**: Ø4 bolt through the TriggerLeft slot, in two eccentric bushes, **±1.58° adjustable** |
| Overtravel stop | none | far end of the same slot, **20.5° from rest** (18.9–22.1° absolute over the adjustment) |
| Safety | none (old hole cuts the sear) | **cross-bolt button**: the same bolt slides 3.0 mm; in Safe its full Ø4 sits in a TriggerRight keyhole, **0.80° of free travel** |
| Sear close / open stop | twin limits +2.0 / none | one Ø2 pin: **+2.03° / −34.69°** |
| Nut open stop | twin 46° `assumed`, none in CAD | Ø2 pin, **51.6°** (static; see §7 for the impact) |
| Trigger return spring | none; documented 30 N·mm | compression spring in the blade on a plunger, **150.3 N·mm at rest, 158.7 at 3°** (the twin's 150) |
| Sear spring | none, seat gone; twin 15 N·mm | torsion spring on pin D, **28.1 N·mm closing at latch, 101.7 at −30°** |
| Pivot pins | Ø3 sized at Gate 1 (458 N) | Ø3 h6 through-hardened, **834 MPa at 600 N, 568 MPa at 408 N** (sear pin, worst) |

## 2. Safety-stop bolt: rest stop, overtravel stop and cross-bolt safety in one part

**How it works.** A Ø4 h6 hardened bolt crosses the frame at bush axis B(−222.90, 6.50), 7.23 mm behind the trigger
pivot, through a ring added to the trigger's rear tab.
- **TriggerLeft** (y 0…5.25) has an arc slot around the bolt. Its upper end is the **rest stop**: the latch push and the
  spring press the trigger's rear down onto the bolt. Its lower end is the **overtravel stop**.
- **TriggerRight** (y −5.25…0) has a keyhole: a pocket that fits the full Ø4 bolt at rest, plus a narrow arc slot for
  the bolt's Ø2.6 groove.
- **Fire:** the groove is in TriggerRight's band, so the trigger travels to the overtravel stop. **Safe** (bolt pushed
  3.0 mm toward −y): the full Ø4 enters the pocket and the trigger stops after 0.80°, far short of the 2.2–3.1° break.
- **Adjustment:** both bushes are Ø6.5 discs with the Ø4 bore 0.20 off-centre. Turning them moves the bolt, so the rest
  stop, the safety pocket and the overtravel stop all move together. The safe travel does not depend on the setting.

| Quantity | Value |
|---|---|
| Bolt nominal centre (bush index mark to the rear, β 0) | B(−223.0995, 6.5142), r 7.2278 from the trigger pivot |
| Rest contact (TriggerLeft slot end) | 0.000° (twin rest pose kept) |
| Adjustment, both bushes together | ±1.585° at ±90° of bush turn; 0.0277°/° near nominal (1° per 36°); ±1.46° at ±67°. Radial shift ≤ 0.20 (slot and pocket sized for it) |
| Overtravel contact | 20.51° from rest; absolute 18.92–22.09° over the adjustment (≥ 18 required; re-cock 17.52, after a shot 15.3) |
| Fire: TriggerRight free over the groove | to 22.89° (margin 2.4° past the overtravel stop) |
| Safe: trigger free travel | **0.80°** at every bush setting (gap 0.08 on TriggerRight's pocket; halves ±0.05 → 0.24–1.06°). Break 2.19–3.13° (twin, §4.3); finger travel at the groove 0.41 mm |
| Rest-stop load (latch push + spring) | 94.8–120.6 N (517–600 N, μ 0.05–0.30) |
| 150 N yank at the groove (Safe or overtravel) | 667 N on the bolt. Groove root 690 MPa (Fire) / 787 MPa (Safe), full section 301 MPa (hardened 58–62 HRC, Rm ≈ 2000: static pass). At 45 N pull: 207 MPa |
| Bearing | Safe 150 N yank, TriggerRight 2.7 mm engaged: 62 MPa (7075 allowable 250). Rest: 12 MPa |
| Plate walls round the Ø6.5 bush holes | 2.26 to the trigger pivot hole, 2.26 to the lever dowel hole, ≥ 2.26 to the plate edges |
| Trigger with the ring and spring tower, swept −1.58…22.3° | lever dowel 1.02, Tensioner 1.89, pin C 2.20, pin D 2.71, sear stop 6.83 |

**Cocking with the safety on cannot happen.** After a shot the open nut holds the sear at −31° and the sear's roller
holds the trigger at about 15.3° (twin approach start: 15.5°). TriggerRight's pocket is then 1.9 mm away from the bolt.
The bolt's Ø4 shoulder meets TriggerRight's side face, so the bolt cannot reach Safe until the bow is cocked and the trigger
has returned onto the bolt. **The design enforces "cock first, then Safe."** If someone forces Safe in a non-standard state
(sear held off by hand), cocking makes the roller meet the block with the trigger locked. The sear then stays open on its
spring and the nut does not latch: the crank simply holds the draw and lets down. Bench test 7 checks both.

**Detent and indicator:** two 90° V-grooves 0.3 deep, 3.0 apart, engaged by a 0.5 music-wire leg on the +y outer
plate. A red band shows only in Fire (§8.3).

## 3. Sear stop and nut stop (static)

| Stop | Pin | Contact | Hole error 0.05 mm | Plate walls | Clearances |
|---|---|---|---|---|---|
| Sear close / open | Ø2 h6 at B(−200.05, 14.44) | **+2.027° (lobe top) / −34.69° (upper flank)**; sear rests on the open nut at −31.07 | ±0.78° close, ±0.54° open | 2.21–2.46 | nut sweep 5.1, trigger 6.8, Tensioner 3.6, midarm (R4.75 eye) 8.4 |
| Nut open | Ø2 h6 at B(−191.0, 20.2) | **51.61°** (sear stays on the nut periphery from 25 to 60°) | ±0.34° | **1.80 (under 2.0, flagged)**: the load pushes away from that edge | sear sweep 0.70, midarm 10.1 |

- **Sear close stop.** It replaces the twin's +2.0 limit, which holds the sear while the nut is at the rear stop (−4.58°). The
  twin reran capture and every latch rule at 1.50 and 2.55° (the ±0.03 hole band, rounded out): identical rows (§4.3).
- **Nut stop.** The twin's 46° is `assumed`. The stop is placed at 51.6° because no frame pin with walls ≥ 1.5 can reach the
  nut at 46–50° (carriage slot, closer bushing and midarm sweep, and the Tensioner). Approach and capture were rerun at 51.3
  and 51.9: identical latch rows. Gabriel's "first try Ø3 dowel at B(−184.79, 19.82)" cannot work: the point is 4.0 from
  the nut pivot, inside the nut.

## 4. Springs

### 4.1 Finding: the twin's trigger spring is 150 N·mm, not 30
Every latch twin run (TRIG-FIX, TRIG-CHK1, TRIG-NUT) loads the preset `trigger_v3_candidate`. That preset holds
`trigger_spring_torque_Nmm` **150.0**. The texts say 30, the schema default. Rerun with 32 N·mm (`hw_twin.json`,
`iso_trig32`), 600 N μ 0.30 gives: break 3.13 → 2.34°, pull at r38 18.98 → 15.88 N, finger torque −118 N·mm.
At 517 N μ 0.05 the R8 floor falls to 12.2 N. So R7/R8 as validated need about 150 N·mm. The real trigger spring is sized
to give 150 N·mm.

### 4.2 Finding: when cocking, the trigger spring pushes the sear open
While cocking, the trigger rests on the roller (twin: 14.9–17.1° while the sear goes −31 → −19°). Through that contact
the trigger spring pushes the sear **open**: 0.35 × the trigger torque at −30.5°. The push turns to closing at −19°. If
the sear spring loses, the sear stays open, the nut passes under it, and the bow does not latch. The twin cannot see this:
its cocking is kinematic. With the twin's own pair (150 / 15 N·mm) the ratio would be 0.3. **Rule used here: sear
closing ≥ 1.5 × the trigger's opening push, from −31 to −19°.**

### 4.3 The two springs and the twin rerun

| | Trigger return spring | Sear spring |
|---|---|---|
| Type | compression, closed and ground ends, music wire EN 10270-1 DH | torsion, music wire EN 10270-1 DH, 3 coils |
| Wire / diameter | d 0.70, De 3.80 (D 3.10), 27 active (29 total), L0 31.5 | d 1.20, De 5.40 (Di 3.0) on pin D Ø2, body 4.8 long |
| Rate | 3.04 N/mm (`assumed`, G 81.5 GPa) | 9.25 N·mm/deg (`assumed`, E 206 GPa) |
| Installed | in a channel down the trigger blade, pushing a Ø2.8 × 5 plunger onto the bolt along the slot tangent (arm 7.23). L 24.66 at rest (preload 6.84), 21.87 at 22.1° (1.57 above solid 20.3) | leg S1 (7.0 from the coil axis) under the sear lobe's left flank, B(−201.37, 9.77) at latch; leg S2 under pin C |
| Force / torque | 20.8 N = **150.3 N·mm at rest**, 158.7 at 3°, 192.8 at 15.3°, 211.6 at 22.1° | spring 34.6 N·mm at latch → **sear closing 28.1**; 18.8 at the +2 stop; 101.7 at −30°; 93.5 at −36° |
| Wire stress | τ 650 → 915 MPa (0.37 Rm, Rm 2440) | σ max 1048 MPa (0.48 Rm, Rm 2180) |
| Cocking balance (§4.2) | — | closing / opening ≥ **1.52** (worst at sear −30.5°, trigger 15.1°: 101.7 vs 67.0 N·mm) |

**Rest-stop bench test 2** (self-return without the trigger spring) is done before the spring is fitted: the spring sits
inside the closed trigger halves.

**Twin rerun** (`hw_twin.json`): TRIG-NUT steel nut, TRIG-FIX rules, sear stop 2.03, nut stop 51.6, trigger spring
150.3 (floor cases) / 158.7 (cap cases), sear spring 28.1. The results are filled in §4.4 from `final_*` rows.

### 4.4 Twin rows with the new hardware (simulated)
See the table appended at the end of this section by `hw_twin.py table`. Summary in §6.

## 5. Pivot pins at today's loads

Ø3 h6 through-hardened ground pins (58–62 HRC, `assumed` Rm ≈ 2000; ISO 8734 type is m6 and also through-hardened).
H7 holes are reamed through **both plate stacks in one pass** (OutPlateV2 + MidPlate2 + MidPlateV2 and mirrors,
|y| ≤ 12.5). Pins are fixed in the plates with retaining compound (Loctite 638), and the parts turn on them
(h6/H7: 0–0.018 clearance). Length 24 (|y| ≤ 12.0).

Pin forces come from the latched statics (TRIG-NUT 600 N μ 0.30 frame: string at the seat, N_ns 1012.3 along
(−0.0428, 0.9991) ± 0.30 friction, N_st 380.4 along (0.9637, −0.2668)), scaled linearly. Bending: simply supported
0.5 mm inside the plate faces, load spread over the part width.

| Load | Nut pin (span ±4.0, nut 6.6) | Sear pin (±6.0, sear 10.5) | Trigger pin (±6.0, 10.5) | Nose dowel (±4.0, 6.4) |
|---|---|---|---|---|
| 600 N proof | 1376 N → 610 MPa | 1311 N → **834 MPa** | 434 N → 277 MPa | 478 MPa |
| 517 N | 526 | 719 | 243 | 412 |
| 408 N (real worst, STR-03) | 415 | **568** | 199 | 325 |
| 331 N (real) | 336 | 460 | 168 | 264 |

Limits (`assumed`): static at 600 N ≤ 0.6 Rm ≈ 1200 MPa (sear pin margin 30 %); fatigue at the real load ≤ 700 MPa
pulsating (sear pin margin 19 %). Plate bearing ≤ 109 MPa at 600 N (sear pin on the 2 mm MidPlateV2) against 250.
The review's 600–1200 MPa estimate is confirmed at its lower half. **Keep Ø3**: a larger pin needs a larger sear or nut
bore, and the latch geometry is frozen.

## 6. Every existing function, before and after (simulated, TRIG-FIX rules)

Filled from `hw_twin.json` (§4.4); the baseline rows reproduce TRIG-NUT exactly.

## 7. Release impact at the nut and sear stops (outside the twin, open)

The twin is quasi-static. At release, the nut is spun open by the string: its equivalent mass at the string seat is 2.4
g, against about 16 g of bolt. It reaches the stop with about **0.09–0.21 J** (`assumed`: string speed 8.5–13 m/s at
3.6 mm of travel, I_nut 1.94e-7 kg·m²). The sear is thrown open by the nut's catch, at about 1.7 × the nut's rate, with
similar or more energy.
- A hard Ø2 stop pin (stiffness 1.5e7 N/m) would see about 1.6 kN and 4.2 GPa in bending: it would not survive.
- Absorbing 0.1 J at 300 N needs about **116 mm³ of elastomer** or a matching spring. No such volume is free in the
  latch zone at the stop positions.
- **What this task delivers:** the stops' positions and static angles, plus this finding. The bench sheet starts at 100 N
  (impact energy scales with the square of the load, about 1/36 of 600 N) and steps up while inspecting both stop pins.
- A dynamic release model (rigid-body, nut + sear + string, with stop compliance) should size the stops before the first
  full-draw shot. Listed in the ideas.

## 8. Drawing table for CAD-D4 (CAD-D format, frame B)

### 8.1 Plates: every hole reamed H7 through both stacks in one pass (OutPlateV2, MidPlate2, MidPlateV2 and mirrors)
| Feature | Frame B |
|---|---|
| Nut pivot | Ø3.000 H7 at (−185.9867, 16.0000); pin Ø3 h6 × 24 |
| Sear pivot | Ø3.000 H7 at (−195.4327, 9.5901); pin Ø3 h6 × 24 |
| Trigger pivot | Ø3.000 H7 at (−215.8900, 6.0000); pin Ø3 h6 × 24 |
| Bolt bushes | **Ø6.500 H7** at (−222.9000, 6.5000), all three plates each side |
| Sear stop pin | Ø2.000 H7 at (−200.0500, 14.4400); pin Ø2 h6 × 24 |
| Nut stop pin | Ø2.000 H7 at (−191.0000, 20.2000); pin Ø2 h6 × 24 (wall 1.80 to the top edge) |
| Spring pin C | Ø2.000 H7 at (−216.0000, 13.2000); pin Ø2 h6 × 24 |
| Spring pin D | Ø2.000 H7 at (−208.0000, 12.0000); pin Ø2 h6 × 24 |
| Detent | +y OutPlateV2 outer face: Ø0.8 × 1.5 anchor hole at (−218.0, 9.5) and a 0.6 wide × 0.5 deep groove to the bolt, at z 8.3 (§8.3) |
| Delete | the TriggerSpringSupport Ø1.6 holes (MidPlateV2 Cut-Extrude5 and mirror; support part retired); old safety hole (−201.14, 8.25); M3 pivot-screw threads (pins now). Pin C wall becomes 3.40 (MidPlateV2) / 1.98 (OutPlateV2) |

### 8.2 Trigger halves (7075-T6, flat; all corners ≥ R1.1 unless noted)
Centres are on the trigger pivot P(−215.89, 6.0). Angles are in frame B, CCW from +x.
| Feature | Frame B |
|---|---|
| Ring (both halves, outline addition) | outer boundary = TriggerLeft slot ∪ TriggerRight keyhole offset **1.5**: arcs R 10.828 and R 3.428 about P from 177.30° to 195.04°, end caps R3.70 at (−223.0099, 6.3355) and (−222.7737, 4.1506); blended into the rear tab with R1.1 |
| TriggerLeft slot (through) | annular slot about P, **centre R 7.1278, width 4.40** (R 4.928–9.328), cap centres (−223.0099, 6.3355) [rest end] and (−222.7737, 4.1506) [overtravel end], caps R2.20 |
| TriggerRight keyhole (through) | pocket = obround R**2.08** between centres (−223.0995, 6.5142) and (−222.9000, 6.5000); groove slot about P, centre R 7.1278, **width 3.00** (R 5.628–8.628), caps R1.50 at (−222.9997, 6.5071) and (−222.6909, 3.8661). Convex blends R0.3 where the slot meets the pocket |
| Spring tower (outline addition, both halves) | a strip along the channel line from (−223.2418, 4.5193) to (−225.3690, −25.3049) (direction (−0.0711, −0.9975)): width **5.3** for the first 5.5 mm (plunger), **6.3** beyond (spring); joins the blade; outer corners R1.1. Clear of the M3 × 6 screw hole by ≥ 0.95 |
| Spring channel (pocket from y 0, each half) | same line; depth **1.95** in each half (channel 3.9 across the joint); width 2.9 for the first 5.5 mm (plunger), 3.9 beyond; bottom end wall at (−225.3690, −25.3049) = spring seat |
| Remove | rear-tab spot face Cut-Extrude3 (Run 1 spring seat, CAD-D3 open item 5): its function moves to the channel |
| Keep | horn at (−206.9, 8.1) (Run 1 sear contact; no function now, no conflict), every latch feature of CAD-D3 |

### 8.3 New parts
| Part | Definition |
|---|---|
| Safety-stop bolt | Ø4.000 h6 × 32.0, silver steel 1.2210 or HSS drill blank, hardened 58–62 HRC, ends chamfered 0.3. From the +y end: V-grooves 90° × 0.3 deep at 1.7 and 4.7; red band 2.4–4.2; **groove Ø2.60 from 17.2 to 23.05** with 30° shoulders, R0.3 roots. Fire: +y end at y 17.5; Safe: at 14.5 (travel 3.0) |
| Eccentric bush ×2 | 7075, Ø6.50 −0.01/−0.02 × 7.00 −0.05; bore **Ø4.000 H7 offset 0.200 ±0.01**; two rim notches 1.0 × 0.8 at 90° from the offset; index mark on the offset side (to the rear at nominal). Flat, one set-up |
| Plunger | Ø2.80 × 5.0, hardened pin (drill blank), flat faces |
| Trigger spring | §4.3: d 0.70, De 3.80, L0 31.5, 29 total coils, closed and ground |
| Sear spring | §4.3: d 1.20, Di 3.0, 3 coils; leg S1 7.0 from the axis (to the lobe), leg S2 about 8.5 (to under pin C). Installed included angle 197.2°, **free 193.5°**; the working deflection closes the coil |
| Detent wire | music wire Ø0.5, one end bent into the Ø0.8 anchor hole; straight leg in the plate groove, 0.5 preload on the bolt |
| Sear spring seat | no change to the sear: the leg bears on the lobe's left flank (B(−201.94, 8.50) to (−201.32, 9.91) over the travel); edge break ≤ 0.1 |

### 8.4 Assembly mates (CAD-D4)
Bolt coaxial with the bush bore (bush rotation β 0, offset to the rear). TriggerLeft slot rest end tangent to the bolt
(trigger at the TRIG-FIX rest pose). Sear rest pose and nut latched pose from the TRIG-FIX spec (CAD-D2/D3 items).
Check interference over the motion: trigger −1.6…22.3°, sear −34.7…+2.03°, nut −4.6…51.6°.

## 9. Buy list (one page)

**One quote order for every hardened steel part** (the `Quotes\` pack from CAD-D1, PCBWay/JLCCNC-type CNC + wire EDM).
Rough costs are `assumed`.
| Part | Spec | Qty | Source type | Rough cost |
|---|---|---|---|---|
| Nut (TRIG-NUT) | D2/A2 58–61 HRC, wire EDM | 2 | quote pack | 40–80 € |
| Release block (TRIG-MFG) | O1/D2 58–62 HRC, wire EDM | 3 | quote pack | 20–40 € |
| Sear plates (CAD-D2) | 4140 Q&T: centre 7.0 + 2 cheeks 1.75 | 2 sets | quote pack | 30–60 € |
| Roller | Ø6 −0.005 ground, bore Ø4, w 5 (DIN 179 4×7 bush ground) | 3 | quote pack | 10–20 € |
| Safety-stop bolt | §8.3, turned, hardened | 3 | quote pack | 10–20 € |

**Catalogue parts (one order: precision pins, bearings, springs):**
| Part | Spec | Qty | Rough cost |
|---|---|---|---|
| Pivot pins | Ø3 h6 × 24 through-hardened (or ISO 8734 3×24 m6 matched from a bag) | 6 | 5 € |
| Stop and spring pins | Ø2 h6 × 24 through-hardened (ISO 8734 2×24) | 8 | 5 € |
| Nose dowel, lock pin, block dowel, roller axle | ISO 8734 3×10, 1.5×10, 1×10 (ground to 9.30), 2×8 (to 7) | 3 each | 8 € |
| Needles | ISO 3096 Ø1 × 4.8 G2 | 30 | 5 € |
| Trigger spring | compression d 0.70 De 3.80, L0 ≥ 31.5 (stock, cut to 29 coils, ends ground) | 4 | 5–10 € |
| Sear spring | torsion d 1.20 Di 3.0, 3 coils, 180° stock with S2 re-bent to 193.5°, or wound to order | 4 | 10–25 € |
| Detent wire | music wire Ø0.5 | 1 m | 2 € |
| Plunger | Ø2.8 drill blank, cut to 5.0 | 3 | 3 € |
| Compounds, grease | Loctite 638 (pins), 243 (bushes), needle grease | 1 each | 25 € |
| Tooling | machine reamers H7 Ø2, Ø3, Ø4, Ø6.5; 0–25 micrometer | 1 each | 40 € |
| Bench | crane scale 100–300 kg, ratchet strap, steel cable loop, luggage scale, marker/Dykem | 1 each | 40 € |

## 10. Build and bench sheet
`docs/trigger_hw/bench_sheet.md` (one page): calibration coupon, assembly order, setting the rest stop, bench tests 0–9.

## 11. A nut made at home
The design is the same either way (lock §3, Gabriel 20:15). The TRIG-NUT outline can be milled from annealed O1 (1.2510)
on the Genmitsu: stock, Ø2/Ø3 corners, the tip notch filed to a template. Then harden it: about 800 °C (non-magnetic),
warm-oil quench, temper twice at 180–220 °C. Then stone the catch face. Trigger review §6.2 option 1 has the method and
the margins (riser about 440–540 MPa at the real load against 763.5). Keep one bought D2 nut in the same quote order; the
600 N bench proof (test 4) decides which one is used.

## Decisions

1. **One bolt is the rest stop, the overtravel stop and the safety**, in eccentric bushes. Alternatives:
   - a separate eccentric rest pin plus a separate safety bolt. The safety's free travel then shifts with every rest
     adjustment (±1.5° against a 2.2–3.1° break), so it needs fitting on assembly.
   - an M3 set screw. An in-plane screw needs a side-drilled plate, and there is no access from outside.

   Why: referencing all three to one bolt makes the safe travel (0.80°) independent of the setting, and every hole is
   perpendicular to the plates.
2. **Bolt behind the trigger pivot, at B(−222.9, 6.5).** Above the boss it would clash with the sear and the Tensioner
   (slot closed at z 17.9). The rear is the only place with ≥ 2.0 walls round a Ø6.5 bush (2.26 to the trigger and
   lever-dowel holes).
3. **Safety in TriggerRight's band, groove on the bolt; Safe blocks the trigger, not the sear.** A sear-blocking safety lets
   a pulled trigger stay pulled, and the bow then fires when the safety goes off.
4. **Trigger spring sized to the twin's 150 N·mm**, not the documented 30. TRIG-FIX/CHK1/NUT rows ran with 150 (preset).
   Alternatives:
   - 30–35 N·mm: R8 floor 12.2 N at 517 N μ 0.05, which fails the 15 N minimum.
   - a torsion spring at the pivot: wire stress over 2000 MPa in the space available.

   A compression spring in a channel down the blade gives an almost flat 150–159 N·mm over the creep at 0.37 Rm.
5. **Sear spring = torsion spring on its own pin D, strong enough to beat the trigger's cocking push (ratio 1.52).**
   Alternatives:
   - a coil at the sear pivot: no room; a recess in MidPlateV2 would raise the sear pin to about 1060 MPa.
   - an extension spring hooked on the lock pin: the leg would sit in the sear's own opening sweep.

   The seat is the existing lobe flank, so the sear is unchanged.
6. **Nut stop at 51.6°, not the twin's 46° `assumed`.** No pin with walls ≥ 1.5 can reach the nut at 46–50°. Between 25
   and 60° the sear rides the same periphery at −31°. Approach and capture were rerun at 51.3–51.9° in the twin.
7. **Stops placed statically, release impact recorded as open (§7)** rather than sized. Sizing needs a dynamic model the
   twin does not have, and no free volume fits a bumper. The bench steps up from 100 N.
8. **Pins Ø3 h6 through-hardened, fixed in the plates, parts turning.** This drops TRIG-FIX's H6/h5 + bond-in-place
   requirement (review §3, CAD-D4). Bond-in-place stays as the marker-test fallback. Ø3 is kept because a larger pin
   needs larger bores in the frozen nut and sear.
9. **Horn kept** (Run 1's sear contact). Nothing now needs its space; removing it would change a drawn outline for
   nothing.

## Reproduce
```
python docs/trigger_hw/trig_hw.py          # ~5 min, one process -> trig_hw.json, trig_hw_layout.png
python docs/trigger_hw/hw_twin.py run      # twin reruns, 4 workers -> audit_out/trigger_hw/twin.jsonl
python docs/trigger_hw/hw_twin.py table    # -> docs/trigger_hw/hw_twin.json
```
