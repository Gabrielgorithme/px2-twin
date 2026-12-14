# SEAR-BEARING: can the sear roller be a stock miniature bearing? (2026-12-14)

**Plain summary (for Gabriel).** No. A ball bearing small enough to fit (6 mm outside, at most 5 mm wide) is rated to
carry only about 75-100 N without denting its own races. The roller carries 380 N at the 600 N latch limit, and 238 N
at the real latched load. So every one of them is 2.4 to 5 times too weak. Two of them side by side still fall short by
half. The smallest stock needle bearing is too big for the slot. A plain bushing would carry the load, but its
friction makes the break creep too far (over 4°) unless the journal friction stays under about 0.075, so the roller has
to keep its needles (corrected 12-14 by TRIG-REVIEW-CHK: the window is 15-45 N, not 30 N; see §3).

What does work with stock parts only: **a standard hardened drill bushing, DIN 179 A 4 x 7 x 8 (bore 4, outside 7,
62 HRC, ground), used as the roller exactly as bought and cut to 5.0 wide.** It runs on today's nine Ø1 needles and Ø2
axle. Today's Ø6 roller would have to be ground down from that same bushing, which the hobby rule rules out. Because
the new roller is 0.5 mm bigger in radius, the axle hole in the sear moves 0.5 mm away from the trigger block, along
the line the force acts on. The block, the frozen nut and the contact point stay exactly where they are. In the latch
simulator the trigger pull and every engagement and hold rule come out the same to 0.01 N. The pressure on the
aluminium block drops from 906 to 862 MPa. The trigger halves lose a sliver of clearance cut, about 0.8 mm deep.

The one cost: the trigger creeps about 0.3° further before it breaks. The rule is 2-4°. Nominal is 3.06-3.61°. The
worst build at Gabriel's own machining tolerances comes to about 3.98°. That passes, but the creep margin goes from
0.35° to 0.02°.

**Recommendation: adopt the Ø7 stock bush.** It is the only all-stock roller that keeps every rule. The gate is a full
tolerance Monte Carlo on it in the CAD follow-up (section 4.3). Nothing was changed in the CAD or on the shopping list.
Section 5 has the edit steps.

Labels: roller force N_st `simulated` (TRIG-FIX loads, quoted in TRIG-NOBLOCK §2.1). Latch rules `simulated` (true 2D
latch-twin runs, TRIG-CHK1 / TRIG-FIX machinery, this task). Maker ratings as published. Hertz, bearing static
capacity, journal friction and prices are `assumed` hand calculations or quotes from search results. Nothing is
`measured`. Frozen D2 nut: not touched, and its contact with the sear does not change in any option here.

## 1. Loads and limits

| Case | String force | Roller force N_st (N) |
|---|---|---|
| hard limit, μ 0.30 | 600 N | **380.3** |
| nominal, μ 0.30 | 517 N | 327.5 |
| real latched (reported, not judged) | 375 N | 237.7 |

- **Static capacity:** s0 = C0 / N_st ≥ 1.0 at 600 N. ISO 76's guideline for normal service is 1.0. 0.5 is allowed
  only for quiet, low-accuracy duty, and the break feel needs a smooth roller (`assumed`).
- **Block:** 7075-T6 shakedown p0 ≤ 1162 MPa, first yield 840 MPa. Roller R on the convex R6 face, E* 59660 MPa
  (TRIG-NOBLOCK §1, `assumed`).
- **Fit:** OD 6.0 (latch kinematics, TRIG-FIX Decision 2); width ≤ 5.0 in the 5.2 fork slot.
- **Break feel:** finger pull R8 15-30 N on the decided groove (cap 45 N), break R7 2-4°, hold R6 (TRIG-CHK1 rules).

## 2. Candidates: maker data and checks (`docs/sear_bearing/sear_bearing.py` → `sear_bearing.json`)

| Bearing | Size d x D x B (mm) | C / C0 (N), source | Price (search result, 12-14) | s0 at 600 / 517 / 375 N | p0 on block at 600 N (contact length) | Verdict |
|---|---|---|---|---|---|---|
| **today**: Ø6 x Ø4 x 5.0 tire on 9 Ø1 x 4.8 needles | 2 x 6 x 5.0 | - / **1214** (ISO 76, Lwe 4.6, hand calc.) | tire made, not stock | **3.19** / 3.71 / 5.11 | 906 MPa (4.4) | passes, but the tire has no stock source |
| 692ZZ (NSK 692ZZMC3) | 2 x 6 x 3 | 365 / **98**, NSK catalogue | Amazon.fr 4.60 € each (B0CL9LNLB1); RS PRO 11.63 € | **0.26** / 0.30 / 0.41 | 1136 MPa (2.8) | **fails C0 by 3.9x** |
| 692 open (NSK 692MC3) | 2 x 6 x 2.3 | 365 / 98, NSK | 10-packs on Amazon.fr (B0C38TLG78), price not shown | 0.26 / 0.30 / 0.41 | **1311 MPa** (2.1), over 1162 | fails C0 and block |
| 2 x 692 open, side by side | 2 x 6 x 4.6 | ~593 / **196** (pair) | 2 of the above | **0.52** / 0.60 / 0.82 | 927 MPa (4.2) | **fails C0 by 1.9x** |
| MR62ZZ | 2 x 6 x 2.5 | ~280 / ~80, distributor (Lily, 63 / 18 lbf) | eBay.fr 4-packs, price not shown | 0.21 / 0.24 / 0.34 | 1253 MPa (2.3) | fails C0 and block |
| MR63ZZ (Ø3 axle) | 3 x 6 x 2.5 | 208 / 74, MISUMI table | Amazon.fr (B078RFDJXP), price not shown | 0.19 / 0.23 / 0.31 | 1253 MPa (2.3) | fails C0 and block |
| 682ZZ | 2 x 5 x 2.3 | smaller balls than 692: below 98 N | - | < 0.26 | - | fails, and OD 5 changes the latch |
| HK0306 drawn-cup needle (INA / NTN / Koyo) | 3 x 6.5 x 6 | C0 565 (NTN) - 1140 (Koyo) | RS (INA HK0306-TV-A) | 1.5-3.0 | - | **does not fit**: 6 wide in a 5.2 slot, OD 6.5. Its thin drawn shell needs a housing and cannot be a rolling tire |

What 600 N does to a 692 (`assumed`, ISO 76 scaling): ball-race contact ≈ 4200 x (N/C0)^(1/3) = 6600 MPa, against 4200
at C0. Permanent race dent ≈ 1e-4 x Dw x (N/C0)^2 = 1.8 µm on its Ø1.2 balls. That is a brinelled bearing: notchy
from the first full-draw latch, so the break would not stay clean. Even the pair has 5240 MPa and 0.45 µm at 600 N.

**Why no ball bearing can work here:** line contact against point contact. Nine Ø1 x 4.8 needles have 12x the static
capacity of six Ø1.2 balls in the same Ø6 envelope. The smallest deep-groove bearing with C0 ≥ 380 N is about
4 x 16 x 5 (634 size, C0 ~0.68 kN). Its roller would be 2.7x bigger and the whole latch would have to be redone.
Rejected.

## 3. Break feel against rolling friction (`docs/sear_bearing/feel.py` → `feel_table.json`, simulated)

In the latch twin the roller is a contact with friction μ_st. A roller turning on a journal of radius r_j with friction
μ_j acts as μ_st ≈ μ_j · r_j / R (`assumed`):
- ball bearing: ≈ 0.0005;
- today's needles: 0.001-0.005 (TRIG-CHK1 band);
- plain bushing: Ø2 journal 0.017-0.05, Ø3 journal 0.025-0.075 (greased steel μ_j 0.05-0.15).

| μ_st | 600 N μ 0.30: R8 upper / lower (N) | R7 (°) | 517 N μ 0.05: R8 upper / lower (N) | Fails |
|---|---|---|---|---|
| 0.0005 (ball bearing) | 26.47 / 20.79 | 3.02 | 21.03 / **16.55** | none |
| 0.005 (needles, upper band, TRIG-NOBLOCK) | 27.66 / 21.71 | 3.13 | - | none |
| 0.017 | **30.82** / 24.17 | 3.45 | 24.24 / 19.05 | R8 |
| 0.025 | 32.93 / 25.81 | 3.67 | - | R8 |
| 0.033 | 35.05 / 27.46 | 3.88 | - | R8 |
| 0.050 | 39.56 / 30.96 | 4.32 | - | R6, R7, R8 |
| 0.075 | 46.2 / 36.13 | 4.99 | - | R6, R7, R8, cap 45 |

- **Ball bearing:** feel is unchanged, −1.2 N on the upper pull and inside the needle band. It is the load that rules
  it out, not the feel.
- **Plain bushing:** a stock DIN 179 A 3 x 6 x 8 drill bush keeps OD 6 and carries the load easily: 25 MPa journal
  pressure on a Ø3 dowel. But it puts μ_st at 0.025-0.075, so the 600 N pull reaches 32.9-46.2 N against the 30 N
  window. Even an unusually good μ_j of 0.05 fails it. **Rejected.**
- **Correction (TRIG-REVIEW-CHK, 12-14):** the pull window in force is 15-45 N (DESIGN_LOCK §3, 12-03 evening), not
  15-30 N, so the R8 column above does not decide it. Judged on the 15-45 N window the plain bushing passes up to
  μ_st 0.033 (35.05 N, R7 3.88°) and fails from about μ_st 0.038 on creep R7 (> 4°; linear between the 0.033 and
  0.050 rows) and on hold R6 at 0.050. On the Ø3 journal (μ_st ≈ μ_j / 2) that is μ_j above about 0.075, against
  0.05-0.15 for greased steel on steel. **The rejection stands, on creep and hold, not on the 30 N window**; a μ_j of
  0.05 would pass. (simulated rows above; the μ_j band and the r_j/R conversion are `assumed`.)

## 4. The simplest stock alternative: DIN 179 A 4 x 7 x 8 bush as a Ø7 roller

### 4.1 The part and its numbers
- **Part:** DIN 179 A 4.0 x 7 x 8 "short" drill bush, bought as is. Bore 4 F7 (4.010-4.022), OD 7 n6 (7.010-7.019),
  1.0718 carbonitrided 62 ± 2 HRC, bore and OD ground. Cut to 5.00 −0.05 wide.
  - Sources: Ganter no. 1020844 via eHorst (EU, packs of 10, price not shown); Ockert D179A sizes on ManoMano.fr (the
    4,0 x 7 x 8 not confirmed); eBay.de "DIN 179A alle Größen" from 4.62 € excl. VAT. Expect about 3.5-5 € a piece
    (`assumed` from sibling sizes: Blohm DIN 179A 4, CHF 3.55).
  - The same bush is what TRIG-FIX proposed grinding down to Ø6, so it is a known part.
- **Needle set:** unchanged (9 x Ø1 x 4.8 on Ø2 axle). C0 1214 N, **s0 3.19** at 600 N.
  - Diametral clearance with the stock bore: 0.002-0.024 mm (axle m6 2.002-2.008, needles 0.998-1.000). That is a
    normal needle-bearing clearance (`assumed` tolerances).
  - Heaviest needle 194 N (TRIG-FIX) on the concave Ø4 bore: p0 1525 MPa, against the 4000 MPa static rating of a
    hardened race; max shear 0.014 mm deep, inside the carbonitrided case.
- **Block (7075, R6 face, unchanged):** R_eff 2.21 instead of 2.0. p0 **862** / 800 / 681 MPa at 600 / 517 / 375 N
  aligned (−25.8 % to shakedown at 600 N). 1123 MPa at 1.3 mrad before run-in (−3.4 %, today +1.9 %). 1241 MPa at
  2.0 mrad (today 1309). All `assumed`, TRIG-NOBLOCK model (`docs/trigger_noblock/noblock.py misaligned`, reproduced
  906 / 1184 / 1309 for Ø6).
- **OD tolerance:** n6 puts the roller surface +0.005 to +0.010 out. TRIG-NOBLOCK's 0.01 normal shift moved R8 by
  0.07 N: negligible, checked.

### 4.2 Latch rows, nominal (`docs/sear_bearing/od7_latch.py` → `od7_table.json`, simulated)
The generator keeps the latched contact point, the block and the nut. It places the axle at contact − d_t · 3.5, which
moves it 0.500 mm along the force line, away from the block: B(−201.8642, 0.6512) → **B(−202.3461, 0.7846)**. It also
regenerates the trigger's roller clearance.

| Case (μ_st) | R1 | R3 (mm) | R4 (mm) | R6 (°) | R7 (°) Ø6 → Ø7 | R8 upper / lower (N) Ø6 = Ø7 |
|---|---|---|---|---|---|---|
| 600 N μ 0.30 (0.005) | 1.379 | 0.879 | 0.601 → 0.600 | −4.50 | 3.13 → **3.43** | 27.66 / 21.71 |
| 517 N μ 0.30 (0.005) | 1.379 | 0.879 | 0.587 → 0.585 | −4.50 | 3.30 → **3.61** | 24.62 / 19.34 |
| 600 N μ 0.05 (0.001) | 1.379 | 0.879 | 0.631 → 0.630 | −4.50 | 2.80 → 3.06 | 23.61 / 18.56 |
| 517 N μ 0.05 (0.001) | 1.379 | 0.879 | 0.620 → 0.619 | −4.50 | 2.92 → 3.20 | 21.13 / 16.63 |

- Capture, release and R12 pass in every row.
- The only flag is R9a at 2.0 mrad. It is the old steel-block contact rule and flags the Ø6 rows identically. The 7075
  block is judged by section 4.1 instead (TRIG-NOBLOCK).
- With the bigger roller the needles' friction gives μ_st × 6/7. The runs keep the Ø6 band, which is conservative.

### 4.3 R7 under tolerances (`docs/sear_bearing/od7_tol.py` → `od7_tol_table.json`, simulated)
TRIG-CHK1's one-at-a-time corners of the wide band, run at R7's worst case (517 N, μ 0.30, μ_st 0.005), for Ø6 and Ø7
(44 true runs).
- Run: faces, tail-dowel seat, the three pivots.
- Not run: outline offsets and nose-dowel seat (R7 ≤ 0.05° and 0.06° at D12, TRIG-CHK1 "negligible, checked"). They
  are added at those bounds, scaled to each band.
- The stack is also scaled to **D12, Gabriel's process band** (pivots 0.048 instead of 0.088, seats 0.02 instead of
  0.03, offsets 0.02 instead of 0.05), assuming a linear response. The drawings carry tighter values still (TRIG-CHK1
  "drawn").

| R7 (limit 2-4°) | Ø6 today | **Ø7 stock bush** |
|---|---|---|
| nominal at this case | 3.30 | 3.61 |
| single wide corners, min-max | 3.03-3.57 | 3.32-**3.91** |
| RSS stack, D12 | **3.65** (TRIG-CHK1's D12 Monte Carlo max was 3.63, so the method holds) | **3.98** (margin 0.02°, 0.4 %) |
| RSS stack, wide | 3.88 | **4.23 (over by 0.23°)** |
| linear worst case, D12 / wide | 4.38 / 5.07 | 4.77 / 5.49 (over-pessimistic: Ø6 passed every Monte Carlo draw) |

- R6 misses at two pivot-z corners for **both** diameters. That is the known TRIG-CHK1 R6 tolerance miss, not new.
  Nothing else fails apart from R9a 2.0 mrad (see 4.2).
- **Reading:** the Ø7 roller keeps R7 inside 2-4° at nominal, at every single corner and at the D12 process band, but
  with almost no margin left (0.02° against today's 0.35°). At the wide sensitivity band it goes 0.23° over.
- What R7's upper limit protects is creep: how far the trigger moves before the break. A worst-case build could have
  a few hundredths of a degree more creep than the rule allows. Hold, capture, release and the pull do not move.
- **Gate for the CAD follow-up:** the full TRIG-CHK1 D12 Monte Carlo on the Ø7 spec, 20 parts x 517 / 600 N x 3 μ:
  `docs/trigger_fix/trigfix.py mc d12 20 <seed> <F>` with `CHANGES["tail_dowel_d_mm"] = 7.0`, about 2 h on the shared PC. Accept only if R7 ≤ 4.0 on
  every draw.

### 4.4 Geometry it needs (`docs/sear_bearing/od7_geom.py` → `od7_geom.json`, `od7_spec.json`, simulated)
- **Sear:** pivot to axle 11.012 → 11.195 mm.
  - Lug about the axle R2.5. The generator's rule is roller R − 1.0, inside the roller silhouette, so it reaches
    nothing the roller does not.
  - Fork-slot floor 3.8 from the axle (R3.5 + 0.3). The section from the floor to the Ø3 pivot bore goes from 6.21 to
    5.90 mm.
- **Trigger halves (7075):** the regenerated roller/sear clearance removes 11.1 mm² and adds back 2.3 mm².
  - The main sliver is 10.75 mm², about 0.8 mm deep, centred B(−205.03, 1.81), 6.4 mm from the contact.
  - Largest inscribed radius near the contact: 2.25 → 2.18 mm.
  - FE-TRIG's 172.6 MPa on the halves (Sy 503) leaves a 2.9x margin, so the sliver is not expected to matter. It is
    **not re-solved here**.
- **Nut:** roller-to-nut gap at latch 11.09 → 10.84 mm. The frozen nut is untouched.
- **Rejected variant (B1, `od7_check.py`):** keep the axle and offset the block's face 0.5 into the block (R6 → R5.5).
  The kinematics would be identical, but the block's Ø1.10 dowel hole sits 1.05 deep from the face (radius 0.55). The
  offset would cut the face into the hole, or force a new block and pocket. Rejected (Decisions).

## 5. If Gabriel adopts it: CAD steps and list change (written, NOT applied)

CAD, frame B, by the SolidWorks rules of DESIGN_LOCK. Back up first.

1. **Roller part (CAD-D2's roller):**
   - OD 6.000 → **7.000**. Drawing: "DIN 179 A 4 x 7 x 8 as bought, OD 7 n6 / bore 4 F7 not machined".
   - Bore 4.000 → **4.0 F7**. Width stays **5.00 −0.05**.
   - Note: "cut from the plain end, remove the press-in chamfer end, lap both faces flat, stone the OD edges to
     R/C ≤ 0.3 (keeps the 4.4 contact)".
   - Material: carbonitrided 1.0718, 62 ± 2 HRC.
2. **Sear (one part, three bodies, CAD-D2):**
   - Axle hole Ø2 H7 in both fork walls moves to **B(−202.3461, 0.7846)** (+0.500 along the force line, away from the
     block).
   - The lug about it becomes R2.5.
   - Fork-slot floor: straight, perpendicular to the pivot–axle line, **3.8** from the new axle centre (was 3.3).
   - Re-run the tail exposure cut from `od7_spec.json`. The sear outline there is the generator's.
   - Pivot, cheeks, nose dowel, lock pin: unchanged.
3. **Trigger halves (CAD-D3):** replace the roller/sear clearance pocket with the outline of `od7_spec.json`
   (`profiles_rel_B.trigger`, pivot `pivots_B.trigger`).
   - The change is the sliver of §4.4. The block pocket, end wall, R0.60 fillet and Ø1 dowel holes are unchanged.
4. **Unchanged:** release block (7075, R6 face, R1.5 release arc, Ø1.10 hole), frozen D2 nut, needles, P22 axle,
   pivots, springs, safety.
5. **Twin:** a new preset or spec carrying `tail_dowel_d_mm 7.0` (the `od7_spec.json` outlines). The current preset
   stays as it is.
6. **Checks the CAD task owes:**
   - interference check of the posed latch in SolidWorks at latch, at break and at the rear stop;
   - a re-solve of the FE-TRIG trigger-halves case on the new pocket (expected well inside the 2.9x margin).

**Shopping list (docs/procurement), for HW-BUY2 or the coordinator:**
- Remove "roller machined by Gabriel".
- Add: **DIN 179 A 4,0 x 7 x 8 drill bush**, 1 needed, buy 2-10 (a spare to practise the cut on). EU source (eHorst /
  Ganter 1020844), or a French one if ManoMano lists the 4,0 x 7 x 8. Hand step: cut to 5.0 and lap, like S9's
  needle fixture.
- P22 axle and P23 needles: unchanged.

## Decisions

1. **No stock miniature bearing; needles stay.**
   - Every OD-6 ball bearing fails the 600 N latch's static rating by 1.9-5.3x (s0 0.19-0.52 against 1.0). Single
     rings also fail the block (1136-1311 MPa).
   - The stock needle bearing (HK0306) does not fit the slot.
   - Alternatives: accept s0 0.52 with two 692s (that lowers a margin set for the 600 N hard limit, so it is not mine
     to take), or a bearing about 16 mm across (the latch redone). Both rejected.
2. **Plain bushing rejected on feel**, not on load: μ_st 0.025-0.075 gives a 600 N pull of 32.9-46.2 N against the
   30 N window (simulated).
   Corrected 12-14 (TRIG-REVIEW-CHK): the window is 15-45 N; the bushing still fails, on creep R7 and hold R6 above
   μ_j ≈ 0.075 (§3).
3. **Simplest stock alternative = the DIN 179 A 4 x 7 x 8 bush at its own OD 7, with the axle moved 0.5 (variant B2).**
   - Alternatives:
     - grind the bush to Ø6 (today's drawing): excluded by the 12-14 hobby rule, no turning or hardened grinding;
     - offset the block face instead (B1): breaks into the block's dowel hole;
     - a bigger bearing: redoes the latch.
   - B2 changes two drawn parts by small amounts, adds no new part type and keeps the nut, block and contact. Every
     latch row is identical except R7 (+0.3°).
   - R7 stays ≤ 4.0 at the D12 process band (RSS 3.98, simulated corners), so no limit is lowered. The margin is thin,
     so the full D12 Monte Carlo is written as the CAD task's acceptance gate (section 4.3).
4. **CAD not applied.** The spec says Gabriel decides. There is no money question beyond a ~4 € part from a listed
   source, so no `needs_human`.

## Files
- `docs/sear_bearing/sear_bearing.py` / `.json`: candidates, s0, Hertz, ball-race contact.
- `docs/sear_bearing/feel.py` / `feel_table.json`: R8 / R7 against μ_st, 8 true runs.
- `docs/sear_bearing/od7_latch.py` / `od7_table.json`: Ø6 against Ø7 nominal latch rows, 8 true runs.
- `docs/sear_bearing/od7_tol.py` / `od7_tol_table.json`: Ø7 R7 tolerance corners, 20 true runs.
- `docs/sear_bearing/od7_geom.py` / `od7_geom.json` / `od7_spec.json`: outlines and geometry for the CAD task.
- `docs/sear_bearing/od7_check.py` / `od7_check.json`: rejected variant B1.
- Raw rows: `audit_out/sear_bearing/*.jsonl` (gitignored).

Sources (12-14): NSK 692ZZMC5 / 692MC3 pages (oss.nsk.com); MISUMI small-diameter bearing table (MR63); Lily Bearing
MR62zz; Koyo / NTN / RS (HK0306); Elesa-Ganter 179-B3-8-A and eHorst Ganter DIN 179 A pages (1020841, 1020844);
Amazon.fr B0CL9LNLB1, B0C38TLG78, B078RFDJXP; fr.rs-online.com 2346939; ebay.de 326729387906; sfs.ch 166734.
