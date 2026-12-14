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
- **CableKnob M6 x 20: tighten to 3.5-4.5 N·m (nominal 4) with blue threadlocker wet on the thread.** That gives
  2.9-4.7 kN of clamp. The sweep's "3-5 kN" holds; the torque band is set so that its ends stay inside the window
  that works, 2.33-5.45 kN. Below 2.33 kN the cord lifts the cone head (the loose case, which yields at 0.75).
  Above 5.45 kN, 10.9 yields at the shot. Over the band, the worst shot margin is 1.05 in 10.9 and 1.22 in 12.9
  (12.9 preferred), and the 7075 knob lip is 1.38-1.64. In a dry fire the screw bends slightly whatever the torque
  (0.70-0.98 in 10.9): check the knob screws after one. This is written on K17, F07, C02 and in "Assembly notes" in
  the shopping list.
- **Limb-clamp spacers: PLA fails, black POM passes.** At a normal hand torque on the M4 (1.5-3 N·m) the PLA spacer
  sees 25-76 MPa against about 50 MPa (crushes, 0.66). Even at a low torque it creeps and goes soft at 55-60 °C,
  which a black part reaches in the sun. **Black POM** at **1.0 N·m** on the eight clamp M4 x 14 screws (one
  re-tightening after the first session) sees 17-25 MPa (yield margin 3.5). It keeps at least 0.40 kN per screw
  after creep against the 0.30 kN that tries to open the joint at a shot, and softens only near 100 °C. The list now
  has the POM line (P31, your scrap), and BOW-CAD sets the spacer material to POM.

## 1. HK0608 (INA) in the cam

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
must exceed 4/π · Ts.

| limit (154 gr E40 c, Ts 1829.8 N) | preload |
|---|---|
| head stays seated on its cone (4/π · Ts) | ≥ **2.33 kN** |
| 10.9 margin 1.0, arm 3.5, torsion kept / none | ≤ **5.45** / 6.24 kN |
| 10.9 margin 1.0, arm 2.5 | ≤ 8.34 / 9.68 kN |
| 12.9 margin 1.0, arm 3.5, torsion kept | ≤ 8.40 kN |

**Torque:** T = K · P · d, with K 0.16-0.20 for a black-oxide screw with medium threadlocker wet (`assumed`; Henkel
quotes about 0.17 for 243; K 0.2 dry is AS-SIZE-FE's). The window 2.33-5.45 kN maps to 2.8-5.2 N·m, and the spec
is **3.5-4.5 N·m (nominal 4.0)**, which gives 2.92-4.69 kN at the band's ends.

| case (Ts N) | preload kN | screw margin 10.9, arm 2.5 / 3.5 (torsion kept) | 12.9, arm 3.5 | knob lip 7075 (115 + 33 MPa per kN) | head seated |
|---|---|---|---|---|---|
| 154 gr E40 c (1830) | 2.92 | 1.45 / 1.17 | 1.37 | 1.64 | yes |
| 154 gr E40 c (1830) | 4.69 | 1.27 / **1.05** | 1.22 | 1.38 | yes |
| 154 gr E37 c (1693) | 4.69 | 1.33 / 1.11 | 1.29 | 1.44 | yes |
| dry fire C E40 (3099) | 2.92-4.69 | 0.87-0.95 / 0.70-0.75 | 0.82-0.88 | 0.98-1.11 | no at 2.92, yes at 4.69 |

So the sweep's "3-5 kN, about 4-6 N·m" holds for the preload. The torque is lower here (3.5-4.5 N·m) because the
threadlocker lowers K from 0.2 to 0.16-0.20, and 6 N·m at K 0.16 would give 6.25 kN, over the 5.45 kN limit in 10.9.
In a dry fire the screw yields slightly at any preload (bending dominates). That is consistent with the accepted
"small mark, inspect after one" rule. The assembly note says to roll the screws on a flat plate after a dry fire
and replace a bent one. Written on: K17 and F07 (screw table and CSVs), C02 (threadlocker purpose), and "Assembly
notes" in `docs/procurement/SHOPPING_LIST.md`.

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

1. **Knob torque 3.5-4.5 N·m with threadlocker, not "4-6 N·m".** The sweep's 4-6 N·m assumed K 0.2 dry. With the
   threadlocker on the list, K is 0.16-0.20, and 6 N·m could reach 6.25 kN, over 10.9's 5.45 kN limit at arm 3.5.
   Alternatives: 4-6 N·m dry, without threadlocker (FE-KNOB wants it locked: rejected), or a narrower 4.0 ± 0.25
   (harder to hit by hand: rejected). The lower end is set by the head staying seated (2.33 kN), a physical limit
   from FE-KNOB rather than a margin.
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
