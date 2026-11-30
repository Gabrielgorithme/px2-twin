# PX2 Trigger & Latch v2 — Gate 1: concept on paper

2026-11-30. Every number here comes from `gate1_handcalc.py`, a rigid hand model with Hertz line contact. **Provenance: assumed.** Nothing has been simulated yet; Gate 2 builds the parametric profiles and runs the twin and the audit.

![concept sketch](01_concept_sketch.png)

## 1. What changes, and why

**The contact elements.** Every contact is a **hardened Ø3 ground dowel (ISO 8734, ~60 HRC) bearing on a hardened blade flat**:

| Contact | Crown (cylinder) | Flat |
|---|---|---|
| Nut–sear | Ø3 × 10 dowel in the **sear nose** | blade insert on the **nut tail** |
| Sear–trigger | Ø3 × 10 dowel in the **sear tail** | blade insert on the **trigger** |

Why not blade on blade:
- R1, R2 and R4 can't hold flat-on-flat at the tolerance cases. A 0.05–0.15 mm pivot shift tilts the latched faces by up to ~2° at these lever lengths.
- Two tilted flats always bear on an edge. Blade-on-blade with a 0.1 mm edge break gives ~8 GPa at the nut, exactly the failure of the deleted V2.
- A cylinder on a flat can't edge-load. The contact stays on the dowel and only moves a little along the flat.
- The blades still do what you wanted: their ground flat face carries the load and their sharp edge never does. The dowels are the same kind of part as the blades, an off-the-shelf hardened ground insert.

**The sear pivot moves** from (−195.093, 14.313) to **(−200.5, 13.5)**, a new hole in the MidPlates and OutPlates (5.6 mm back, 0.8 mm down).
- With today's pivots, 9.3 mm apart, there is no layout where the nut contact clears the sear's pivot boss and the sear stays behind the MidPlate step. I searched it (§3).
- Moving the sear back gives the nut a 10.7 mm lever. N_ns drops from 790–950 N (today, twin) to **458 N**.

**The safety-pin hole moves.** At (−201.14, 8.25) it sits exactly on the new sear tail. Its job stays the same: block the trigger. The new position is fixed at Gate 2 (§6).

**The nut gets a longer tail.** It reaches 12.2 mm behind its pivot (today ~5.5). Its tip rises to z 26.0 at full open (46°). That's still below today's nut claws (z 28.8), but the carriage/closer sweep must be re-checked at Gate 2.

## 2. Free-body statics (latched)

| | 517 N | 600 N |
|---|---|---|
| String torque on nut, (25.5 − 16.0) × F | 4912 N·mm | 5700 N·mm |
| Nut lever to nut–sear normal | 10.72 mm | |
| **N_ns** (nut ↔ sear) | **458 N** | **532 N** |
| Sear lever of N_ns (r 5.73 mm × sin 30°) | 2.87 mm | |
| Sear torque (minus 15 N·mm sear spring) | 1298 N·mm | 1508 N·mm |
| Sear lever to sear–trigger normal | 9.09 mm | |
| **N_st** (sear ↔ trigger) | **143 N** | **166 N** |

Directions:
- Nut–sear normal (force on the sear) points 77° up from +x. The release angle is β = 30° between that normal and the sear radius. That is 13.3° above the friction angle at μ 0.30, so the nut always pushes the sear out once the trigger lets go.
- Sear–trigger contact sits on the Thales circle of the sear and trigger pivots: the sear arm is perpendicular to the contact normal, so N_st is as low as possible. The normal passes **0.89 mm** from the trigger pivot on the closing side, i.e. hold angle **−3.5°** (R6), self-closing.

## 3. How the nut–sear contact was placed

I grid-searched the contact point with every clearance enforced:
- dowel seat wall ≥ 1.5 mm from its bore (R11);
- nut tail blade + backing ≥ 0.5 mm from the sear pivot boss (R3.0) and clear of the nut bore wall;
- sear top ≤ z 21.5 (plates top z 23, groove floor z 22.5);
- β = 30°.

Results:
- **Today's sear pivot: no feasible point** with the pin on the sear. With the pin on the nut, only 6 points, all at the z limit, with 3.9 N·m sear torque (pull > 30 N).
- **Searching the sear pivot too:** the best region is S ≈ (−201 … −199.5, 13 … 14), all with the pin on the sear nose. I took (−200.5, 13.5): it keeps ≥ 5 mm from today's safety hole and ≥ 3 mm from the trigger spring support.

## 4. Lever ratios, creep, pull force

| Item | Value |
|---|---|
| Trigger pivot → sear–trigger contact, r_t | 14.5 mm |
| Sear pivot → sear–trigger contact | 9.10 mm |
| Engagement along the trigger flat (R3) | 0.85 mm target (0.8–1.0) |
| **Creep** = e / r_t | **3.36°** (3.16° at 0.8, 3.95° at 1.0). R7 2–4° ✓ |
| Creep change per 0.05 mm pivot shift | ±0.20° → worst at ±0.15 mm is still ≥ 2.6° ✓ (R7 ≥ 1.5°) |
| Contact motion per degree of trigger | 0.253 mm along the flat |
| Trigger return spring | **150 N·mm** (the twin's default 30 was too weak for R8) |

Pull force at r_finger 38 mm, F ≈ [N_st · r_t · (μ + tan 3.5°) + spring] / 38:

| μ | 0.05 | 0.15 | 0.30 |
|---|---|---|---|
| 517 N | 10.0 N | **15.5 N** | 23.6 N |
| 600 N | 11.0 N | 17.3 N | 26.8 N |

R8 (frozen): 15–30 N at μ 0.15 ✓; ≥ 10 N at μ 0.05 ✓ (just); ≤ 45 N ✓. I'd like the μ 0.15 figure nearer 20 N for margin. At Gate 2 I'll raise r_t toward ~15.5 mm or the spring toward ~200 N·mm, whichever fits the envelope better.

## 5. Stresses (R9) and walls

| Check | 517 N | 600 N | Limit | Status |
|---|---|---|---|---|
| (a) Hertz nut–sear, Ø3 dowel on blade, 6.2 mm effective | 1345 MPa | **1449 MPa** | 3000 | SF 2.07 ✓ |
| (a) Hertz sear–trigger, Ø3 on blade, 9.9 mm | 594 MPa | 641 MPa | 3000 | SF 4.7 ✓ |
| (b) 7075 under nut blade (45° spread through 0.65 mm) | 54 MPa | 62 MPa | 250 | ✓ |
| (b) 7075 under trigger blade | 11 MPa | 13 MPa | 250 | ✓ |
| (b) 7075 seat behind the nose dowel | 15 MPa | 17 MPa | 250 | ✓ |
| (c) Bond: load presses the blades and dowels into their seats | — | — | no peel | ✓ by layout |
| (c) Friction on nut blade at μ 0.3, carried by a square pocket end wall | 34 MPa bearing | 40 MPa | 250 | ✓ |
| (c) …same friction if the end wall were missing (bond shear) | 6.9 MPa | **8.0 MPa** | 10 | ✓, but I keep the end wall anyway |
| (d) 7075 roots (nut tail worst, h 5 mm × 6.6) | 67 MPa | 77 MPa | SF ≥ 2 on 503 | SF 6.5 ✓ |
| Sear pivot: bore bearing / Ø3 h6 pin bending over 11 mm | 14 / 236 MPa | 17 / 274 MPa | hardened pin | ✓ |
| Nut pivot: bore bearing / pin bending over 7 mm | 31 / 201 MPa | 36 / 234 MPa | hardened pin | ✓ |
| Safety pin, 150 N yank on the trigger, pin ~10 mm from the trigger pivot | 570 N: 40 MPa shear, 296 MPa bending | | hardened dowel | ✓ |

Not covered yet:
- **Width misalignment** in R9a: the dowel-to-flat line across the width, from pin clearance and plate-hole parallelism. My estimate: up to ~0.02 mm across the nut contact vs ~0.005 mm elastic approach, so the load can shift toward one end of the line. The SF 2.07 above assumes even loading. I'll compute it properly at Gate 3 from the real fits. Mitigations if it bites: a Ø4 nose dowel (−13 % stress), or a lightly crowned dowel end.
- **R1/R2/R4 migration**: computed in the twin at Gate 2–3, not here.

## 6. Parts, as they would be machined

**Nut (7075-T6, 6.6 mm, Ø3 H7 reamed bore)**
- Today's claws and groove kept. Tail extended to x ≈ −198.2.
- Blade pocket on the tail top: 3.2 long × full width × 0.50 deep, so a 0.65 blade stands 0.15 proud. The floor is milled with the Ø2 side.
- The pocket's two end walls are square: **engrave + file** (flagged, ±0.05 mm), because a Ø2 cutter leaves R1.0 corners a 0.65 blade can't seat in.

**Sear (7075-T6, 10.5 mm, Ø3 H7 bore at the new pivot)**
- Two Ø3 dowel seats milled as > 180° open circles (R1.5 ≥ R1.05 ✓, no filing). Dowels slide in sideways, bonded, retained by the plates (11 mm gap vs 10 mm dowel).
- Behind the MidPlate step, so it stays 10.5 wide.

**Trigger (7075-T6, TriggerLeft + Right as today, 2 × 5.25 pinned together, Ø3 H7 bore)**
- Blade pocket facing the sear tail dowel. The release edge of the blade is its **spine** (square back), stoned 0.1–0.2. Never the sharp edge.
- Front of the trigger at x ≈ −199.8, **2.1 mm ahead of today's trigger front**.

**Safety pin**
- New Ø3 hole, placed in Gate 2 where a trigger surface moves straight into it under a pull (CW).
- Candidate zones: just ahead of a trigger lug above the trigger pivot (~(−211, 8)), or under the trigger arm, if the plate outline allows a hole there.
- Free play ≤ 0.1 mm, i.e. ≤ 0.7° of trigger travel, well short of the 3.4° break.

**Pivots (decided)**
- Ø3 **H7 reamed** bores in every moving part; **Ø3 h6 hardened ground pins**; clearance 0–0.016 mm.
- Buy a Ø3 H7 machine reamer (HSS-E or carbide) and h6 ground pins (e.g. hardened dowels from Misumi, or ground ejector-pin stock).
- Standard ISO 8734 dowels are m6 (+0.002 … +0.008). Fine pressed into the plates, too tight to pivot in. Use them only as the fixed contact dowels.

## 7. Risks I see now

1. **Midarm envelope.**
   - New sear: down to z ≈ 3 at x −203, and its nose at z 21.5.
   - New trigger: front 2.1 mm ahead of today's.
   - Nut tail: 6.7 mm longer.
   - Your midarm pocket was shaped around today's parts. I'll check the sweep at Gate 2 if you or the CAD agent can give me the current midarm outline in side view (PlateMidarmV2 sketch at R 86.4 / L 125.4). Otherwise the CAD agent checks at Gate 4.
2. **The longer nut tail and the closer bushing (R12).** The z 16 preset already shows the closer bushing 0.284 mm into today's nut, which is a FAIL. The new nut outline must fix that. It's on my Gate 2 list.
3. **Capture.** On closing, the nut tail now passes under the sear nose dowel. The sear must be lifted (cam face on the nut tail) and drop in. This is a kinematic sequence the twin sim checks; the hand model can't.
4. **Plate changes.** The sear pivot hole and the safety hole move. The plates are being remade for the 4 mm MidPlate anyway, but the CAD agent needs to know.

## 8. What I need from you

- **OK to move the sear pivot to ≈ (−200.5, 13.5) and the safety hole?** That's the core of the concept. If the plates can't change, the fallback is today's pivots with a heavier load: ~1070 N on the nut, ~3.9 N·m sear torque, pull > 30 N at μ 0.15. That fails R8, so I'd come back with options.
- **Dowel-on-blade instead of blade-on-blade.** It keeps your blade inserts as the flats, and I think it's the only way R1/R2/R4 survive the tolerance sweep. OK?
- **Current midarm outline (side view)**, if easy to export, for the envelope check.
