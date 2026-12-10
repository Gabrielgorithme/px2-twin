# TRIG-NOBLOCK: the trigger without the hardened release block

**Answer.** Yes. Make the release block from **7075-T6** on the CNC, with the same shape and the same Ø1 dowel. Today's
O1/D2 block at 58–62 HRC is not needed.
- The Ø6 hardened roller on 7075 reaches **906 MPa** at the 600 N hard limit. That is under the stable-dent limit of
  **1162 MPa**, with 22 % margin.
- At the 517 N nominal case it reaches 841 MPa, which is right at the 840 MPa "no dent at all" limit.
- The face takes a dent of at most about **0.003 mm**. That is under the drawn face tolerance of ±0.01.
- Trigger pull, hold angle and release stay as validated: pull changes by ≤ 0.07 N, hold by ≤ 0.02°, break angle by
  ≤ 0.02°.

The dowel hole can be a plain **Ø1.10 drilled** hole, provided the block is pushed against its pocket end wall when
assembling. The hole does not locate the block. The pocket floor and the end wall do.

No CAD was changed in this task. The follow-up edit list is in section 6. The nut and the sear pivot are untouched.

**Plain summary (for Gabriel).** The roller can run directly on aluminium if the little block it rolls on is aluminium
made the same shape. You mill it from 7075 with the trigger halves, so there is no hardened steel part to order or heat
treat. The aluminium takes a faint polished line where the roller sits, a few thousandths of a millimetre deep, and then
stops changing. You will not feel it in the pull. If the line ever shows pitting after many shots, mill a new block in
ten minutes. When assembling, push the block against the end of its pocket before you fit the dowel. That end face
positions it, not the dowel hole.

**Labels.**
- Loads N_st are `simulated`: TRIG-FIX runs, `docs/fe/trig/loads.py`.
- Latch rules (pull, hold, engagement, break) are `simulated`: true 2D latch-twin runs, `docs/trigger_noblock/tshift.py`.
- The Hertz and tilt model, materials, contact limits, dent and fatigue estimates are `assumed` (hand calculations).
- Nothing is `measured`.

## 1. The limit, set before the numbers

Line contact of a hardened roller on 7075-T6 (Sy 503 MPa, about 150 HB / 175 HV, `assumed` handbook):

| Limit | Value | Meaning | Source (`assumed`) |
|---|---|---|---|
| L1 first yield | p0 ≤ 1.67 Sy = **840 MPa** | No permanent dent at all | Johnson, *Contact Mechanics*: line contact, Tresca, τmax = 0.300 p0 at depth 0.79 b |
| L2 elastic shakedown | p0 ≤ 4k = 2.31 Sy = **1162 MPa** | A dent forms in the first loads, then stops growing. Above L2 it keeps growing under repeated rolling | Johnson, rolling line contact, frictionless, k = Sy/√3 |
| Cross-check | ≈ **1000 MPa** ↔ 0.6 µm permanent set | ISO 76's static rating for bearings is 4000 MPa ↔ 1e-4 × roller Ø. Scaled by hardness 175/700 HV | ISO 76, hardness scaling |

**Pass criterion for option 1:**
- every case stays under L2 once the parts have run in;
- the dent is small enough that the latch rules still pass with the dent included.

The 600 N and 517 N cases are judged. DESIGN_LOCK §1 says the latch is sized for 517 / 600 N and never relaxed. The real
375 N latched load is reported beside them, not judged.

## 2. Option 1: all 7075 (recommended)

### 2.1 Contact pressure, Ø6 roller on the R6 face

The model is TRIG-CHK1's (`misaligned`):
- contact length 4.4 mm (roller tire 5.0 − 2 × R0.3);
- R_eff 2.0 mm (roller R3 on the face R6);
- E* 115385 MPa steel/steel and **59660 MPa steel/7075**.

The steel/steel column reproduces TRIG-CHK1: 1260 / 1893 / 2108 MPa. Script: `docs/trigger_noblock/noblock.py`, output
`noblock.json`.

| Case | N_st (N) | Steel block 0 / 1.3 / 2.0 mrad (MPa) | **7075 block 0 / 1.3 / 2.0 mrad (MPa)** | 7075 aligned vs L1 840 | 7075 aligned vs L2 1162 | 7075 at 1.3 mrad vs L2 | Half-width b (mm) |
|---|---|---|---|---|---|---|---|
| 600 N hard limit, μ 0.30 | 380.3 | 1260 / 1893 / 2108 | **906** / 1184 / 1309 | −7.9 % | **+22.0 %** | −1.9 % (elastic, before run-in) | 0.061 |
| 517 N nominal, μ 0.30 | 327.5 | 1169 / 1816 / 2023 | **841** / 1130 / 1255 | −0.1 % | +27.6 % | +2.7 % | 0.056 |
| 375 N real latched (N_st × 375/600) | 237.7 | 996 / 1662 / 1851 | **716** / 1031 / 1149 | +14.8 % | +38.4 % | +11.2 % | 0.048 |

All labels: N_st `simulated`, pressures `assumed`.

**Reading the table.**
- **Aligned.** Every case is under L2. At 517 N the pressure sits at L1. At 600 N it is 8 % over L1, so a sub-micron
  dent forms once. The cross-check (906 < 1000 MPa) bounds it at < 0.6 µm (`assumed`).
- **The 1.3 mrad tilt** is TRIG-FIX's chain: the pins are bonded in place, so the tilt is fixed for a given assembly.
  - Elastically it puts 1184 MPa at one end of the line at 600 N, 1.9 % over L2.
  - The tilt does not change from shot to shot, so the high end yields once until the line bears evenly. The pressure
    then falls to the aligned 906 MPa.
  - That run-in dent is at most θ × L/2 = **2.9 µm** at the high end, tapering to nothing (`assumed`). It is 4.4 µm at
    2.0 mrad.
  - After it, the case is under L2. This self-relief is what makes aluminium more forgiving of tilt than the steel block.
- **Wider contact does not help.** The contact length is set by the roller (5.0 wide in the sear's 5.2 fork slot), not
  by the block's 7.0 width or the trigger's thickness. A larger roller, a flat face or a concave face would each change
  the validated latch kinematics (TRIG-FIX Decision 2). None is needed.

### 2.2 Dent, and what Gabriel would notice

| Item | Value | Label |
|---|---|---|
| Aligned dent at 600 N (p0 906 MPa) | < 0.6 µm | assumed (ISO 76 scaled) |
| Run-in dent at the tilted end, 1.3 mrad | ≤ 2.9 µm | assumed |
| Extra elastic give of a 7075 face vs a steel one, latched, 600 N | 2.3 µm (approach 4.9 vs 2.6 µm) | assumed (Johnson eq. 4.45 form) |
| Total face recession, upper bound | ≈ 0.006 mm, under the drawn face tolerance ±0.01 | assumed |
| Latch rules with the face sunk **0.010 mm**, 600 N μ 0.30 / 517 N μ 0.05 | R8 upper 27.66 → 27.77 N; lower 16.63 → 16.68 N; R6 −4.50 → −4.53°; R7 3.135 → 3.149°; R3 0.879 → 0.882; R4 0.601 → 0.602 | simulated |
| The same at the D12 worst corner (TRIG-CHK1 29.93 N), 0.006 mm, by the slope above | ≤ 30.00 N | simulated + slope |

**What Gabriel would notice:**
- a polished line about 0.12 mm wide on the face where the roller sits and rolls, perhaps a little deeper at one end;
- no change in pull or break feel: ≤ 0.07 N and ≤ 0.02°.

**Over a hobby life.** The rolled band sees a subsurface shear reversal of about ±0.25 p0. That is about ±210 MPa at
517 N and ±180 MPa at 375 N. Rough handbook S–N for 7075-T6 puts surface pitting beyond about 10⁴ shots at 517 N and
around 10⁵ at the real 375 N (`assumed`, order of magnitude). DESIGN_LOCK §3 (12-09) rules out a wear programme.
- **Sign to watch:** a grey, frosted or pitted spot on the track.
- **Fix:** mill a new block (section 5).

### 2.3 Trigger pull and release

The geometry is unchanged, so the decided finger-groove results stand: **R8 15.04–29.93 N** over all 436 TRIG-CHK1 runs
(`simulated`, `docs/established/TRIG-CHK1.md`). They pass the §3 window of 15–30 N and the 45 N cap.

What the 7075 adds:
- **Face recession:** ≤ +0.07 N and ≤ 0.02° (section 2.2).
- **Rolling friction on aluminium:** hysteresis loss ≈ α·2b/(3πR) ≈ 1e-5. That is negligible against the roller's μ_st
  band of 0.001–0.005, which already spans R8 by 3.7 % (`assumed`).
- **Release:** the break stays on the face, the release arc stays unloaded, and R7 stays at 2.9–3.15° (`simulated`).

Re-run here as a check (`tshift_table.json`, unshifted rows):
- 600 N μ 0.30: 27.66 N upper;
- 517 N μ 0.05: 16.63 N lower;
- R6 −4.50°, R7 2.92 / 3.13°, R3 0.879.

These match TRIG-CHK1's nominal values (27.68 / 16.63 N).

### 2.4 The rest of the block in 7075

None of these needs a new solve. The stresses come from TRIG-MFG and FE-TRIG; only the allowable changes from steel to
7075.

| Check | Value | Limit | Margin | Label |
|---|---|---|---|---|
| Block body peak von Mises (FE-TRIG, steel block; a 7075 block is no stiffer) | 172.6 MPa | Sy 503 | 66 % | assumed |
| Block floor bearing on the 7075 pocket (now 7075 on 7075) | 161.4 MPa | 250 | 35 % | assumed |
| Block dowel-hole bearing / wall tear-out, full N_st as a bound (the dowel carries 0 N when seated) | 51.8 / 63.9 MPa | 250 / 290 | ≥ 78 % | assumed |
| End wall | 57.5 N | 250 MPa | as TRIG-MFG | assumed |
| Halves, dowel, cheeks | unchanged (TRIG-MFG §2) | | | assumed |

## 3. Option 2: a cheap hardened stand-in (not needed)

**A dowel or needle can only replace the face without touching the latch if it reproduces the R6 face.** That means an
ISO 8734 **Ø12** dowel centred on the face-arc centre B(−193.1905, −1.7504) (CAD-D §3.6). This does not work as a quick
swap:
- **The release arc is lost.** The R1.5 arc that lets the roller drop away after the break is lost: the R6 would
  continue. R4, R7 and the release would have to be re-run in the twin.
- **The trigger tail changes.** A Ø12 cross hole, open on the face side, takes the place of the block pocket, the floor
  and the Ø1 dowel holes. That is a new outline for the trigger halves, and the sear lug and roller clearance would need
  a CAD check.
- **Position.** The hole has to sit within about ±0.02 of where the block face is now to hold R6 and R8 (section 4).
  - That is fine on the CNC: interpolate, then ream Ø12 H7.
  - It is not realistic on a drill press without a jig.
- **Load.** Contact is steel on steel, as today: 1260 / 1893 MPa, passing. Glue counts as zero: the halves wrap more than
  180° around the pin, so metal carries the load in compression.

**A small pin (Ø3–Ø5 dowel or needle) as the face does not work.** It gives R_eff 1.0–1.25 instead of 2.0, which is a
different face. TRIG-FIX Decision 2's sweep showed that a small convex end delays the break: R7 4.3–4.7° and R4
0.26–0.30, both failing.

**Verdict:** possible, but it is a redesign of the trigger tail plus a latch re-run, for a problem option 1 already
solves.

## 4. Option 3: a home-made block, and how loose its dowel hole can be

### 4.1 What locates the block

TRIG-MFG's seated contact solve (`mfg_block_fe.json`, `simulated`) sets the block's position:
- the **pocket floor** (−v) and the **end wall** (+u) carry all of N_st (end wall 57.5 N);
- the dowel carries **0 N** at all 7 roller points;
- the dowel only stops the block lifting (+v) or sliding back up the floor (−u) when unloaded.

So **neither the dowel hole's size nor its position sets the roller's line of action**, as long as the block sits on
the floor and against the end wall.

### 4.2 What the hole's play could still do

The block can slide along its back, away from the end wall, by the hole's play. The back is parallel to the face
tangent at the latched contact (u = −t: the CAD-D back line runs along (−0.267, −0.964) and the contact normal is (0.964, −0.267); `tshift.py info` checks that the shift moves the face-arc centre along t).

Under load the block is pushed toward the end wall: 57.5 N against about 370 N normal, a ratio of 0.155. But dry
friction on the floor can hold it wherever it was assembled. New true latch runs (`docs/trigger_noblock/tshift.py`,
`simulated`; + = away from the end wall):

| Block slid along its back | R6 hold (−5…−2°) | R8 upper, 600 N μ 0.30 (≤ 30) | R8 lower, 517 N μ 0.05 (≥ 15) | R3 (0.8–1.0 mm) | R7 (2–4°) | Fails |
|---|---|---|---|---|---|---|
| −0.10 | −3.97 | 25.16 | 15.20 | 0.813 | 2.69 / 2.90 | — |
| −0.05 | −4.23 | 26.41 | 15.91 | 0.846 | 2.81 / 3.02 | — |
| 0 (on the end wall) | −4.50 | 27.66 | 16.63 | 0.879 | 2.92 / 3.13 | — |
| +0.05 | −4.77 | 28.92 | 17.35 | 0.912 | 3.04 / 3.25 | — |
| +0.10 | **−5.03** | **30.19** | 18.08 | 0.932 | 3.16 / 3.37 | R6, R8 upper (30.19 is still far under the 45 N cap) |

**Sensitivity: −5.4°/mm on the hold angle and +25 N/mm on the upper pull.** That is about 3× the face-normal
sensitivity (−7.6 N/mm on R8, TRIG-CHK1 §4a).

TRIG-CHK1's tolerance set had no term for this direction. A wire-EDM block on a CNC pocket keeps it within ±0.01. On
home-made parts it is the dimension that matters (ideas line).

**Hole tolerance (decided, D2):**
- **Ø1.10 drilled** (standard drill; Ø1.05 → Ø1.10), position **±0.03** from the drawn centre;
- the **block is pushed against the end wall at assembly** (a drop of glue may hold it there as filler only; glue
  counts as zero for strength). Then the slide is 0.
- **If it is not pushed:** the slide is at most 0.05 + 0.03 = 0.08. That gives R6 about −4.93° and R8 upper about
  29.7 N (interpolated, `simulated`): both pass on a nominal part.
- **Ø1.20 is too loose:** up to 0.13 of slide, so R6 fails.
- **Hole wall:** least wall 0.425 → 0.40 at Ø1.10. That is fine, since the dowel carries nothing when the block is seated.

### 4.3 The dimension to hold on a home-made block

Hold the face arc relative to the block's back and its end face:
- **±0.02 along the back:** R6 ±0.11°, R8 upper ±0.5 N (`simulated` slope);
- **±0.01 normal to the face:** as drawn, TRIG-CHK1.

That is CNC work, not file work, whatever the material.

### 4.4 A hardened steel block made at home, if Gabriel ever wants one

- **Hardness needed:** steel on steel, 600 N, 1.3 mrad gives 1893 MPa. No yield needs Sy ≥ 1134 MPa, which is about
  **38–40 HRC**. Shakedown needs Sy ≥ 819 MPa, about 28 HRC (`assumed`). TRIG-MFG's 46–50 HRC is comfortably enough.
  58–62 HRC was set for the supplier route, not by this contact.
- **Route:**
  1. Mill the profile in annealed O1 gauge plate on the CNC.
  2. Harden with a torch at about 800 °C (just past non-magnetic), quench in oil.
  3. Temper 1 h at 200–250 °C in a kitchen oven (about 57–60 HRC; a file skates).
  4. Polish the face.
- **Scale:** scale and decarburisation take 0.01–0.03 off the face. That is −0.03 mm normal at most, giving R8 about
  +0.3 N and R6 about −0.1° (slope from §2.2).
- **Verdict:** feasible, but option 1 gives the same function with one fewer process.

## 5. Recommended: the 7075 block. How to make it

- **Stock:** 7075-T6 plate, 8 mm or thicker, faced both sides to **6.98–7.00**. Check with calipers at 4 points.
  - With the 9.25–9.30 dowel and 1.20–1.25 holes, the least dowel engagement stays ≥ 1.00 mm per side
    (9.25 − 6.98 − 1.25 = 1.02).
- **Profile:** the existing `TriggerReleaseBlock` outline, milled lying flat, tool axis along the 7.0 thickness, in the
  same CAM job as the halves.
  - The outline is all convex, so any end mill works. Use a Ø2 or Ø3 end mill with a finishing pass on the R6 face arc
    and the R1.5 release arc.
  - Profile tolerance ±0.02 (section 4.3).
  - Break the other edges 0.1. Leave the face arc as milled, or lightly polish it with 800–1200 paper on a flat backing
    along the arc. Do not round its edges.
- **Hole:** Ø1.10 drilled through, position ±0.03, in the same set-up as the profile. Spot-drill first.
- **Dowel:** unchanged. Ø1 m6 hardened ISO 8734, ground to 9.25–9.30: a Ø1 × 10 with 0.70–0.75 ground off one end,
  squared.
- **Assembly:**
  1. Grease the roller as today.
  2. Seat the block on the pocket floor and **push it against the pocket end wall**.
  3. Fit the dowel and close the halves.
  4. Optional: a drop of thin epoxy as filler.
- **Make 3.** If the track ever shows pitting or frosting, swap the block.

## 6. CAD edit list for a follow-up task (`needs_sw`; nothing was edited here)

1. `TriggerReleaseBlock.SLDPRT`:
   - material O1/D2 → **7075-T6** (SolidWorks library aluminium 7075-T6);
   - dowel-hole feature Ø1.05 → **Ø1.10**, same centre B(−198.0791, −0.8558);
   - width stays 7.0 (drawing band **6.98–7.00**);
   - profile, face arc R6, release arc R1.5, 0.65 × 45° chamfer: **unchanged**.
2. Its drawing (CAD-Z pack):
   - material note "7075-T6, made by Gabriel, milled flat";
   - profile ±0.02, hole Ø1.10 ±0.03 position;
   - assembly note "push against pocket end wall before the dowel";
   - delete the supplier note "hardened 58–62 HRC, wire-EDM, blank ground" (TRIG-MFG §5.4).
3. **Unchanged:**
   - trigger halves (recess, R0.60 fillet, end wall, Ø1 H7 × 1.20 flat-bottom holes);
   - `TriggerBlockDowel`;
   - nut (frozen);
   - sear, roller and the sear pivot.
4. **Twin:** the export's `parts.json` already tags the release block as aluminium (DESIGN_LOCK §3 "use steel" note).
   With this change that tag is right. Any block allowable in `docs/fe/trig/loads.py` (`block_static` 1000,
   `block_fatigue` 763.5) becomes 7075 (Sy 503) in the follow-up. The FE-TRIG stresses (172.6 MPa) pass either way.
5. The coordinator records the material change in DESIGN_LOCK §3 (materials line, and the insert/block hardening line).
   This task cannot write `run2/`.

## Decisions

- **D1. Option 1, a 7075 block of the same shape, rather than making the halves' own face the rolling face.** Two other
  ways to go all 7075 were rejected:
  - **(a) Cut the face into the halves.** The two halves meet at y = 0 right under the 5.0 roller. Any step between
    them (tens of µm on separately milled halves) puts the whole load on one half. That is half the line, √2 more
    pressure, plus an edge, so 906 MPa becomes > 1280, over L2.
  - **(b) Change the face shape** (flat, concave, or a larger roller) to lower the pressure. Each changes the validated
    latch kinematics and needs the whole TRIG-FIX / TRIG-CHK1 chain re-run.

  The 7075 block changes only a material and a hole size, so every validated latch rule stands.
- **D2. Dowel hole Ø1.10 drilled, ±0.03, with the block pushed onto the end wall at assembly.**
  - Alternatives: keep Ø1.05 (a non-standard drill, no benefit), or go as loose as Ø1.20 (up to 0.13 of slide: R6
    −5.03° and R8 30.2 N at 0.10).
  - Why: the hole does not locate the block, but its play lets the block sit off the end wall. Slide sensitivity is
    −5.4°/mm on the hold and +25 N/mm on the upper pull (`simulated`). Ø1.10 ±0.03 bounds the slide at 0.08 even if
    the push is forgotten.
- **D3. Judged at 600 / 517 N, not at the real 375 N.** DESIGN_LOCK §1 sizes the latch for 517 / 600 N and never relaxes
  it. 375 N is reported (716 MPa, under L1 with 15 % margin) but carries no verdict. Using it would lower a hard limit,
  which is Gabriel's call. It is not needed.
- **D4. The 1.3 mrad tilt is judged after run-in.** Elastically, 1184 MPa at 600 N is 1.9 % over L2. The tilt is fixed
  by the bonded pins, so the high end beds in once by ≤ 2.9 µm and the line then bears at the aligned 906 MPa. That
  dent and the face's extra elastic give are carried into the latch check as a 0.010 mm sunk face (upper bound), which
  passes every rule. The alternative was to fail option 1 on a pressure peak that cannot persist. I rejected it: the
  spec accepts "a small, stable dent" and asks for its number, which is given.

## Reproduce
```
python docs/trigger_noblock/noblock.py            # contact table, limits, dent and approach -> noblock.json
python docs/trigger_noblock/tshift.py info        # checks the shift moves the face-arc centre along the face tangent
python docs/trigger_noblock/tshift.py run         # 10 latch runs, block slid -0.10..+0.10 (about 2 min, 4 processes)
python docs/trigger_noblock/tshift.py normal      # 2 latch runs, face sunk 0.010
python docs/trigger_noblock/tshift.py table       # -> docs/trigger_noblock/tshift_table.json
```
Raw rows: `audit_out/noblock/tshift.jsonl` (ignored by git).
