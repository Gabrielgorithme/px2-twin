# BOW-PAPER: cam HK0608, CableKnob M6 torque, limb-clamp spacers

Frame B, mm, N, MPa. Hand checks only, no FE and no CAD change. Script `docs/bow_paper/bow_paper.py` writes
`docs/bow_paper/bow_paper.json`, which holds every number below. The loads are quoted from audited Run 2 results
(`simulated`). The catalogue and handbook values are `assumed`, and each one names its source in the script.

## Plain summary (for Gabriel)

- **Cam bearing HK0608: it does not pass, and it is kept (coordinator 12-14, decision (a) under your hobby rule
  'make my life easier and save me money'; you can override).** INA rates the HK0608 at
  1650 N static (C0r; the figure comes from RS's listing of the INA part, `assumed` catalogue). A normal 154 gr shot
  pushes 1772-2298 N on each cam's bearing, so the static safety is 0.93 (E35) / 0.78 (E37) / 0.72 (E40). Schaeffler
  asks for at least 3 on drawn cups. A dry fire pushes 3589-4003 N, so 0.46-0.41. Your hardened dowel is the
  inner raceway, and it is a little softer than INA's 670 HV raceway. On it the shot figure is 0.48-0.68.
  **What this means:** nothing breaks. The cam hub (7075, margin 13.8 at the shot, 7.9 in a dry fire) and the pin
  (bending margin 3.69) are fine. What happens is that the needles press shallow dents into the pin and cup at the
  same spot on every shot, because the peak load always comes at the same cam position. Over shots the cam pivot
  gets notchy and its friction rises. A dry fire deepens the dents (contact pressure about 6.2 GPa against 4.0 GPa
  at the rating). The bearing was found missing from the CAD and the list: the list now has "HK0608 INA, 2 (you have
  them)" (P30, no cost), and the CAD steps for BOW-CAD are in section 1.4. **Inspection rule** (assembly notes):
  after each session and after any dry fire, turn each cam by hand; when notchy, turn the 6 mm dowel a quarter turn
  or replace it. **Fallback** (b): a solid CuSn8 bush 6/10 x 8 in the same Ø10 bore, bearing margin 3.29 at the
  154 gr E40 shot (3.45 at AS-SIZE-FE's 8.4 length, scaled by 8.4/8), listed as P32, optional, price not read.
- **CableKnob M6 x 20: tighten to 5.0-5.6 N·m (nominal 5.3, aim at it) with blue threadlocker wet on the thread,
  with a torque driver.** That gives 4.17-5.83 kN of clamp. The band is set so that its ends stay inside the window
  that works, 4.07-6.20 kN, at the design case (E37, worst dry fire C EA 270.2). Below 4.07 kN the cord lifts the
  cone head in a dry fire (the loose case: about 2350 MPa in the screw, margin 0.40, so it could snap, which the
  lock forbids); below 2.2 kN it lifts at every shot. Above 6.20 kN the 7075 knob lip could crack in a dry fire, and
  above 6.34 kN 10.9 yields at the shot. Over the band the worst shot margin is 1.03 in 10.9 and 1.21 in 12.9
  (12.9 preferred; 0.98 / 1.15 at the old E40 case), and the knob lip is 1.30-1.51 at the shot. In a dry fire the
  head stays seated; the screw bends slightly (elastic margin 0.65-0.70 in 10.9 at the worst arm) but is 1.20 (10.9)
  / 1.46 (12.9) away from bending through, so it does not break, and the lip takes a small mark (0.90-1.00 to
  yield, under its tensile strength): check the knob screws after one. Written on K17, F07, C02 and in "Assembly
  notes" in the shopping list.
- **Limb-clamp spacers: PLA fails, black POM passes.** At a normal hand torque on the M4 (1.5-3 N·m) the PLA spacer
  sees 25-76 MPa against about 50 MPa (crushes, 0.66). Even at a low torque it creeps and goes soft at 55-60 °C,
  which a black part reaches in the sun. **Black POM** at **1.0 N·m** on the eight clamp M4 x 14 screws (one
  re-tightening after the first session) sees 17-25 MPa (yield margin 3.5). It keeps at least 0.40 kN per screw
  after creep against the 0.30 kN that tries to open the joint at a shot, and softens only near 100 °C. The list now
  has the POM line (P31, your scrap), and BOW-CAD sets the spacer material to POM.

## 1. HK0608 (INA) in the cam

**Correction (12-14, applied in the list by HW-LIST4 on 12-15).** The cam axles are NRB 6 x 25 needle rollers
(Gabriel), not ISO 8734 dowels, so the 0.48-0.68 "on the dowel" figures below do not apply. At the E37 design case
with today's FE-1212 load (about 1.9 kN per cam) the INA HK0608 is at about 0.87, the SKF HK 0608 at about 0.91 and the
Koyo HK0608 at about 1.03 (docs/reviews/CAM_BEARING_2026-12-14.md). P30 "HK0608 INA, 2 (you have them), no cost" is now a
purchase: Koyo (JTEKT) HK0608 wanted, SKF HK 0608 bought as the fallback (Koyo is on quote only), 4 with spares, order D.
In the inspection rule, "turn the 6 mm dowel" now reads "turn the 6 mm needle-roller axle".

### 1.1 Data (`assumed`, catalogue)
INA HK0608(-B): Fw 6, D 10, C 8, open ends, C0r 1650 N, Cr 2030 N, fatigue limit load 184 N (RS Components 137-1579,
a listing of the INA part; an INA/Schaeffler data page was not read). For comparison, SKF's HK 0608 is listed at 1730 N.
Static safety required by Schaeffler for drawn-cup needle roller bearings: S0 ≥ 3 (`assumed`, catalogue rule). C0 is
the load that gives 4000 MPa of contact pressure on a raceway of at least 670 HV (ISO 76). The pin hardness is
assumed at 550-650 HV (ISO 8734 type A; DIN 6325 parts are often about 60 HRC, which would put the pin at the
catalogue figure). The derating used is fH0 = (HV/670)², `assumed`.

### 1.2 Static safety (S0 = C0 / P0; axle load per cam = load on its bearing)

| case | axle N (source) | S0 catalogue | S0 on the pin, 550 / 650 HV | p0, MPa (4000·√(P/C0)) |
|---|---|---|---|---|
| 154 gr shot E35 b, p2_sized | 1772 (DRY-LOADS) | 0.93 | 0.63 / 0.88 | 4145 |
| 154 gr shot E37 c (scaled ×37/40) | 2126 | 0.78 | 0.52 / 0.73 | 4540 |
| 154 gr shot E40 c | 2298 (AS-SIZE-FE) | **0.72** | 0.48 / 0.68 | 4720 |
| rear stop (latched) E40 | 880 | 1.88 | 1.26 / 1.77 | 2921 |
| dry fire b E35 EA 222.5 | 3589 (DRY-LOADS) | 0.46 | 0.31 / 0.43 | 5899 |
| dry fire C E40 EA 222.5 | 4003 (DRY-FIX) | **0.41** | 0.28 / 0.39 | 6230 |

Load for S0 = 3: 550 N. The latched bow holds (S0 1.26-1.88 > 1, under 3). Every shot is above C0.

Sensitivity: C0 from SKF's listing (1730 N) moves every S0 by +5 %. That is negligible, checked: the shot stays
below 1 at any C0 under 2298 N. The load is the dominant input. 250 gr (axle about 1129/1702 × 1772 ≈ 1180 N at E35,
scaled) gives S0 1.40 catalogue and 0.95-1.32 on the pin. So the heavier bolts that Gabriel's other margins prefer
also nearly clear this one.

**What exceeding C0 means:** the static rating is a permanent-deformation limit (total plastic dent of 1/10 000 of
the roller diameter at C0), not a break load. Above it the dent grows with the load: brinelling. The axle pin is
fixed in the LimbClamps and the cup turns with the cam. The peak load comes at the same cam pose (near brace) on
every shot, so the dents line up in one band on the pin and one on the cup. The result is a notchy pivot with rising
friction (a small loss of shot energy) and eventually spalling. Nothing round the bearing is near its limit: the hub
bore under the cup sees 36.6 MPa at the shot and 63.7 MPa in a dry fire (7075, margins 13.8 / 7.9), and the pin
bending is 3.69 (AS-SIZE-FE, dowel).

### 1.3 Pin as raceway and bore fit (`assumed` catalogue rules)
- **Hardness:** INA asks 670-840 HV (58-64 HRC) with an adequate case depth for a shaft raceway. An ISO 8734 type A
  dowel is 550-650 HV30 (below it: the derating is in the table). A DIN 6325 dowel at 60 ± 2 HRC (the P17 Reyher
  part is DIN 6325) meets it. No change is needed for hardness beyond the table.
- **Finish:** INA asks Ra ≤ 0.2 µm (Rz 1) for a raceway. ISO 8734 allows Ra 0.8 µm; ground dowels are usually
  0.2-0.4. It is acceptable for a slow oscillating pivot, but it adds wear on top of the brinelling. Nothing to
  machine (his rule: no ground running surface).
- **Tolerance:** INA asks h6 (h5) on the shaft. An m6 dowel is +0.004/+0.012. The HK's inscribed circle (Fw 6, in a
  ring gauge) is +0.010/+0.028. That leaves −0.002 … +0.024 mm of radial-play diameter on m6 (against +0.010 …
  +0.036 on h6), so the tightest pin-bearing pair may bind slightly. Assembly note: try the pins of the pack and
  keep the freest. That is a selection, not a machining step.
- **Bore fit in 7075:** the thin cup takes its shape from the housing. INA asks N6 in steel and a tighter bore (R6,
  Ø10 −0.016/−0.025) in light alloy, so the cup stays held over temperature. The bearings are already pressed in his
  cams and nothing is to be done. BOW-CAD draws the bore as it is (Ø10) and puts the fit (R6) in the drawing note
  only if a new cam is made.

### 1.4 CAD insertion steps for BOW-CAD (`needs_sw`; follow the DESIGN_LOCK SolidWorks rules: backup, inventory_diff, save_verified)
1. Open `A. Cam` (LeftCam sub-assembly). Insert `OneDrive\PX2\Bearings\HK0608.SLDPRT` once.
2. Mates: **Concentric** between the bearing's OD and the cam's Ø10 bore. **Distance 0.2 mm** between the bearing's
   end face and the cam's outer face (the 8.0 cup centred in the 8.4 hub). Lock the rotation with a Parallel or
   Coincident between a bearing plane and a cam plane, so it is fully defined. Do not mate the bearing to the 6X25
   pin: the pin already sits concentric with the bore.
3. Check `HK0608.SLDPRT`: material steel (AISI 52100 or "alloy steel"), mass as the part gives it. Read its Fw/D/C off the
   part (6/10/8). Interference detection bearing ↔ 6X25 pin and bearing ↔ cam: zero volume, or the coincident
   surface only.
4. `HK0608 Washer.SLDPRT` is also in that folder. Measure its thickness against the cam-to-LimbClamp gap (0.4 mm in w,
   AS-SIZE §3.4). Insert one on each side only if it fits without moving the cam; otherwise leave it out and say so.
5. **Mirror side:** in `MirrorA. Cam` (MirrorComponent1), add the bearing to the mirrored components with "create
   opposite hand" unticked (as for the fasteners and the 6X25), then repair the mates that break (Gabriel's own edit
   note in DESIGN_LOCK). If the mirror regenerates badly, insert and mate the bearing directly in the mirrored cam.
6. **LimbClampSpacer + MirrorLimbClampSpacer: material PLA → POM (acetal copolymer), black appearance**, same
   geometry (section 3). Then re-read with cad_sync. The tip mass changes by about +0.2 g per side (2 spacers × 628 mm³, POM 1.41 against
   PLA 1.24 g/cm³), well inside the 55-70 g band.
7. Save, `inventory_diff` (expect +2 HK0608, and +2/+4 washers if fitted), export STEP after the last save.

## 2. CableKnob M6 x 20 countersunk 10.9 (12.9 preferred): tightening

Model: AS-SIZE-FE's audited hand model (the joint slips at any reachable preload, so the screw carries preload on As
plus bending of Ts over an arm of 2.5 or 3.5 mm on d3, with 4/3 peak shear), plus a residual-torsion sensitivity
(half the thread torque kept, VDI 2230 habit). The lower limit comes from FE-KNOB's finding that a loose cone head is
wedged up by 4/π · Ts and then bends the screw 2.75× harder (1256 MPa at a 154 gr shot, margin 0.75): the preload
must exceed 4/π · Ts. The design lock wants nothing broken in a dry fire, and the loose case in a dry fire is
1256/1708.44 × Ts: 2278 MPa at C E40 EA 222.5 (Ts 3099 N, margin 0.41), 2349 MPa (0.40) at the design dry fire below.
That is more than twice the 1040 MPa tensile strength of 10.9: a lifted head can snap the screw. **So the head must
stay seated in the worst dry fire, not only at the shot.** (Round 1 set 3.5-4.5 N·m from the shot alone; its low end,
2.92 kN, let the head lift in a dry fire. The auditor caught it.)

**Load cases the band is judged at** (DESIGN_LOCK 12-14: design case E37; E40 results are kept as conservative):
- shot: 154 gr, setting (c), Ts 1829.8 N at E40 (AS-SIZE-FE) scaled ×37/40 = **1692.6 N** (`simulated`, scaled);
- dry fire: DRY-FIX's worst judging corner, C E40 EA 270.2 kN, Ts 3342.8 N (`simulated`), scaled to E37 by
  E^0.58, the exponent of DRY-LOADS' own b E35 → b E40 pair at EA 222.5 (2749 → 2971 N): **3194.6 N** (`scaled`;
  linear scaling would give 3092 N, less conservative). The round-1 case C E40 EA 222.5 (3099 N) is below it.

| limit | preload |
|---|---|
| head seated at the E37 shot (4/π · 1692.6) | ≥ 2.16 kN (2.33 at E40) |
| **head seated in the E37 EA 270.2 dry fire (4/π · 3194.6)** | ≥ **4.07 kN** (4.26 at E40 EA 270.2, 3.95 at E40 EA 222.5) |
| 10.9 margin 1.0 at the E37 shot, arm 3.5, torsion kept / none | ≤ **6.34** / 7.23 kN (E40: 5.45 / 6.24) |
| 12.9 margin 1.0 at the E37 shot, arm 3.5, torsion kept | ≤ 9.30 kN |
| 7075 knob lip under its tensile strength 572 MPa in the E37 dry fire (115 + 33 MPa per kN) | ≤ **6.20 kN** |

**Torque:** T = K · P · d, with K 0.16-0.20 for a black-oxide screw with medium threadlocker wet (`assumed`; Henkel
quotes about 0.17 for 243; K 0.2 dry is AS-SIZE-FE's). The window 4.07-6.20 kN maps to 4.88-5.95 N·m (low end at
K 0.20, high end at K 0.16), and the spec is **5.0-5.6 N·m (nominal 5.3)**, which gives 4.17-5.83 kN at the band's
ends. The band is ±0.3 N·m: it needs a torque driver or a click wrench (or the luggage-scale method in the assembly
note), not a feel.

| case (Ts N) | preload kN | screw margin 10.9, arm 2.5 / 3.5 (torsion kept) | 12.9, arm 3.5 | knob lip 7075 vs yield 503 | head seated |
|---|---|---|---|---|---|
| 154 gr E37 c (1693), design | 4.17 | 1.39 / 1.14 | 1.34 | 1.51 | yes |
| 154 gr E37 c (1693), design | 5.83 | 1.22 / **1.03** | 1.21 | 1.30 | yes |
| 154 gr E40 c (1830), old case | 5.83 | 1.17 / 0.98 | 1.15 | 1.25 | yes |
| **dry fire C E37 EA 270.2 (3195), design** | 4.17-5.83 | 0.80-0.87 / 0.65-0.70 | 0.76-0.81 | 0.90-1.00 | **yes** at both ends |
| dry fire C E40 EA 222.5 (3099, round 1's case) | 4.17-5.83 | 0.82-0.89 / 0.67-0.71 | 0.78-0.84 | 0.92-1.02 | yes at both ends |
| dry fire C E40 EA 270.2 (3343, old case) | 4.17-5.83 | 0.78-0.84 / 0.63-0.67 | 0.74-0.78 | 0.87-0.96 | no at 4.17, yes at 5.83 |

Plastic check of the seated dry fire (minor section, M/Mp + (N/Np)² with the shear taken off the yield, preload
kept, `docs/bow_paper/bow_paper.json` `dry_fire_plastic_collapse_factor_on_Ts`): at the E37 design dry fire the load
factor to bend through is **1.20-1.28** in 10.9 at arm 3.5 (1.54-1.64 at arm 2.5) and 1.46-1.52 in 12.9. So the
elastic peak passes yield (a slight bend: the accepted "small mark, inspect after one") but the section does not
collapse, and the lip stays under its tensile strength (560 MPa at the top of the band). Nothing breaks.

**Sensitivity** (rule 2): the low end sits 2.4 % above the seated limit (4.17 against 4.07 kN), so the result hangs on
K at the low end and on the dry-fire Ts. K 0.21 instead of 0.20 would put 5.0 N·m at 3.97 kN, under the limit; the
dry fire at E40 EA 270.2 (the old case) needs 4.26 kN. Both point the same way: **aim at the nominal 5.3 N·m**
(4.42 kN at K 0.20), not at the low end. The top is set by the lip (6.20 kN) more than by the screw (6.34 kN in 10.9),
and at the old E40 case 10.9 drops to 0.98 at the top of the band: that is why 12.9 stays preferred (1.15 there). The
EA 300 kN dry fire of FE-KNOB / DRY-PAST (Ts 3443 N) is outside DRY-FIX's 222.5-270.2 kN string band and is not judged.

The assembly note says to roll the screws on a flat plate after a dry fire and replace a bent one. Written on: K17
and F07 (screw table and CSVs), C02 (threadlocker purpose), and "Assembly notes" in
`docs/procurement/SHOPPING_LIST.md`.

## 3. LimbClampSpacer under the M4 clamp preload

Joint: one spacer per clamp, 4 clamps, two M4 x 14 (K11) per clamp through wall 3.0 + spacer 5.10 + wall 2.0 and a nut.
Net spacer face 123 mm² (CAD volume 628 mm³ / 5.10, CAD-GAB2), so 61.5 mm² per screw. Preload P = T / (K d) with
K 0.16-0.24 (dry or oily kit screws, `assumed`). Creep: bolt and spacer are springs in series. The preload kept is
(δb + δs) / (δb + δs · E0/Ec), with δb = 8.1e-6 mm/N (M4 over the 10.1 grip, VDI-style) and δs = 5.10 / (61.5 E).
What opens the joint: the tension wall's exit force, 606 N at the 154 gr E40 shot (AS-SIZE-FE 140 MPa / 0.231 MPa per
N), 1056 N in a dry fire (scaled with the axle). The upper bound puts all of it on the spacer edge: 303 / 528 N per
screw.

| M4 torque | spacer | σ, MPa | yield margin (worst) | preload kept after creep | residual / shot opening | softens at |
|---|---|---|---|---|---|---|
| hand 1.5-3.0 N·m (1.6-4.7 kN) | PLA printed | 25-76 | **0.66** ✘ | 31-47 % | 1.59 | **55-60 °C** ✘ |
| hand 1.5-3.0 N·m | POM-C black | 25-76 | 1.18 (creep at 76 MPa not covered by data) | 39-56 % | 1.99 | ~100 °C |
| **1.0 N·m (1.0-1.6 kN)** | PLA printed | 17-25 | 1.97 | 31-47 % | 1.06 (marginal) | **55-60 °C** ✘ |
| **1.0 N·m** | **POM-C black** | 17-25 | **3.54** ✔ | 39-56 % | **1.32** ✔ | ~100 °C ✔ |
| any | 6061-T6 (original) | 17-76 | ≥ 3.6 | 100 % | ≥ 3.4 | – |

Materials (`assumed`, handbook): printed PLA compressive yield 50-70 MPa, creep modulus 25-40 % of E long term,
glass transition 55-60 °C. POM-C compressive strength about 90-100 MPa (ISO 604), deformation under 13.8 MPa
0.5-1 % in 24 h, creep modulus 1/3-1/2 of E long term, HDT about 100 °C. In a dry fire the residual preload of POM
at 1.0 N·m (0.40 kN) is under the 0.53 kN upper bound: the spacer face may part by microns for that instant while
the steel screws carry the wall. That is elastic, not a failure, and the joint closes after.

**Verdict:** PLA fails (it crushes at a normal hand torque; at a capped torque it is marginal on creep and goes soft
in a hot car or the sun). **Black POM at 1.0 N·m passes.** That is the fix: shopping list P31 (your scrap POM, no
cost), K11 note and assembly note (1.0 N·m, one re-tightening after the first session), and the CAD material note
for BOW-CAD (step 1.4.6).

## 4. Files changed
- `docs/bow_paper/bow_paper.py`, `bow_paper.json`: the checks.
- `docs/procurement/SHOPPING_LIST.md`: header, "Not on this list", K10-K13 and K17 rows, C02 row, S11, new
  "Already on hand" (P30 HK0608, P31 POM) and "Assembly notes" sections.
- `docs/procurement/shopping_list.csv`: P30, P31 and P32 (optional CuSn8 bush) added (no cost, out of the totals); F05, F07 and C02 notes. F07's
  last field had an unquoted comma that split it into a 20th column; it was rejoined, with the same text.
- `docs/procurement/screws_from_kits.csv`: K11 and K17. K02 was re-quoted by the CSV writer, with the same text.
- `C:\Users\gabri\OneDrive\PX2\SHOPPING_LIST_2026-12-14.xlsx` rebuilt by `make_xlsx.py`: 37 parts, 10 tools,
  19 screws, every price matches; totals unchanged (B 111.94, C 57.25, grand total 189.19 €).

## Decisions

1. **Knob torque 5.0-5.6 N·m (nominal 5.3) with threadlocker, not "4-6 N·m" and not round 1's 3.5-4.5.** The
   sweep's 4-6 N·m assumed K 0.2 dry. With the threadlocker on the list, K is 0.16-0.20. The low end is set by the
   head staying seated in the worst dry fire (4.07 kN at Ts 3194.6 N, C E37 EA 270.2), because a lifted head there is
   FE-KNOB's loose case at about 2350 MPa (margin 0.40), which can snap the screw, and the lock says nothing breaks
   in a dry fire. The top is the 7075 lip staying under its tensile strength in that dry fire (6.20 kN), just under
   10.9's shot margin 1.0 at E37 (6.34 kN). Judged at E37 because DESIGN_LOCK (12-14) moved the design case there;
   at the old E40 case the window would be 4.26-5.45 kN, i.e. 5.11-5.23 N·m, too narrow to set by hand.
   Alternatives: keep 3.5-4.5 and accept the 0.41 loose-case margin at the low end (breaks the lock's dry-fire rule:
   rejected); 4.75-5.2 N·m, seated only in the E40 EA 222.5 dry fire (ignores DRY-FIX's stiffer EA 270.2 corner,
   where it would lift: rejected); 4-6 N·m dry without threadlocker (FE-KNOB wants it locked:
   rejected); require 12.9 (does not widen the window: the lip caps it first). Cost: the band is ±0.3 N·m and wants a
   torque driver, which is not on TOOLS_LIST (not added: buying a tool is Gabriel's; the assembly note gives a
   luggage-scale method on the hex key). The low end is only 2.4 % above the seated limit, so the note says aim at
   5.3 N·m.
2. **Spacer material: black POM at 1.0 N·m with one re-torque.** The alternatives were PLA with a torque cap (fails
   on heat: a black part in the sun passes 55 °C), 6061 as originally drawn (passes everything, but Gabriel picked
   the black look, and he offered POM himself), and a printed PETG or ABS spacer (not checked: POM was the option
   he named). POM keeps the look and the geometry and costs nothing.
3. **HK0608: kept, as an accepted failed check (decision taken by the coordinator, 12-14 13:45, option (a) under
   Gabriel's hobby rule; Gabriel informed and can override).** S0 0.72-0.93 at a 154 gr shot against Schaeffler's 3,
   about 1.40 at 250 gr, 0.41-0.46 in a dry fire, 0.48-0.68 on the dowel raceway. The first session of this task
   stopped on it because accepting a failed check and spending money are Gabriel's (DESIGN_LOCK section 0). What
   this session added: the inspection rule (after each session and any dry fire, turn the cams by hand; notchy ->
   quarter-turn or replace the dowel) in the assembly notes and on P30, and option (b), a solid CuSn8 bush 6/10 x 8
   (bearing margin 3.29 at L 8 from AS-SIZE-FE's 3.45 at L 8.4), as optional line P32 in order D, out of the
   totals, price not read (123roulement refuses automated reads; a search found no 6x10x8 price). Alternative
   rejected: pressing out the fitted bearings now (costs a part and work for a pivot that only wears).
4. **Loads judged at E40 (c) with E37 and E35 shown.** E37 is the design case since 12-14, but E37-SWITCH has not
   re-run the loads, so E37 is the E40 load scaled ×37/40 (`assumed`, as BAL-04 scales). The E40 rows are the
   conservative ones that the margins quote.
5. **No FE.** Every item is a simple section (a bearing against its rating, a bolt, a compressed block). The only
   FE-sensitive input, the knob lip coefficient, is AS-SIZE-FE's audited 115 + 33 MPa per kN.
