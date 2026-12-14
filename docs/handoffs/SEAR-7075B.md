# SEAR-7075B: can the sear be 7075-T6 at the 5 000-shot life? (study only, 2026-12-14)

**Plain summary (for Gabriel).** Still no: **the sear stays steel.** The shorter life fixes the row that failed in
fatigue last time (the nose-dowel hole edge now passes with 16 % to spare), but three things still go against
aluminium:
1. **Strength at 600 N.** Judged against the strength every 7075 bar is guaranteed to have (not its typical value),
   two spots in the thin side cheeks are 3-6 % over: the cheek between the nose dowel and the pivot, and the pivot hole.
   Thicker cheeks (1.85 instead of 1.75 mm, taken from the centre plate) would only bring them to the line, and leave
   the nut 0.15-0.20 mm of side play instead of 0.35-0.40.
2. **Trigger feel window.** An aluminium sear bends twice as much under the string, which lengthens the creep before
   the break. At TRIG-HOLD's new setting (bush marks 12° down) the creep goes to 4.02-4.14° against the 4.0° limit.
   Backing the setting off to cure it drops the lightest pull under 15 N. With aluminium no setting meets both, and
   you would also lose some of the hold you asked for.
3. **The roller fork's hole edge** fails fatigue (11 % over) unless the fork end gets the larger R2.5 outline.

Two findings that matter beyond the material choice:
- **Design S's sear stop (TRIG-STOPS) hits only one 1.75 mm cheek, not 8.1 mm of sear.** The sear's head is the two
  cheeks only (the centre plate ends 3 mm lower, in the CAD too), and the TPU sleeve reaches only the −y cheek. On
  1.75 mm, the sleeve is squeezed to 61-92 % strain at the bow's real load (its limit is 40 %, 60 % once). This is true
  in steel too. **STOPS-CAD should not draw design S until TRIG-STOPS fixes it.**
- With the steel sear's own small bending counted, TRIG-HOLD's setting sits at 3.97-4.01° of creep, right at the 4.0°
  line. Bench test 5 measures it and backs off if needed. Information for TRIG-HOLD only; nothing is changed here.

Labels:
- Latch rows: `simulated`, 2D latch twin, TRIG-HOLD's job with SEAR-7075's FE deflection built into the sear (the
  fixed-offset method is `assumed`).
- Release rows: `simulated`, TRIG-STOPS' machinery with the sear's inertia scaled by density.
- Stresses: SEAR-7075's FE and hand values (`simulated` / `assumed`).
- 7075 data, S-N curve, Kt, fretting, wear coefficients and the TPU law: `assumed` handbook values.
- Nothing is `measured`. No CAD, twin code, rule or limit changed.

## Today's inputs (what changed since SEAR-7075, and the source)

| Input | SEAR-7075 | Now | Source |
|---|---|---|---|
| Fatigue life | 20 000 shots, 1e5 cycles: 303.3 MPa at R = 0 | 5 000 shots × scatter factor 5 = **25 000 cycles: 369.8 MPa** | DESIGN_LOCK §2 (Gabriel 12-14) |
| Static allowable | typical Sy 503 (guaranteed minimum 460 reported) | **Rp0.2 min 460** judged, typical 503 beside it | spec item 3; EN 485-2 T651 6-12.5 mm 460/540 (as SEAR-7075 cited it); ASTM B209 T6 sheet ≥ 476 |
| Trigger rest | 0° (marks to the rear) | **−0.33° (12° down)** | TRIG-HOLD |
| R6 | −5…−2° | ≤ −2° and never self-opening while held | DESIGN_LOCK §3, TRIG-HOLD |
| Latch twin spec | TRIG-FIX spec (aluminium nut) | **TRIG-NUT steel spec**, TRIG-REVIEW-CHK springs per load case | TRIG-HOLD's job, unchanged |
| Sear stop | hard Ø2 pin | design S: stepped lobe, 2.0 mm rib, Ø3 pin D, TPU sleeve | TRIG-STOPS |

The S-N model is unchanged:
- Basquin σf′ 1466 MPa, b −0.143 (Dowling Table 9.1), Marin ka 0.838 for a machined surface, R = 0, SWT.
- Kt 3 at pin-loaded holes (Peterson); fretting factor 1.5 at pressed pins (Schijve ch. 15).
- **Scatter:** Dowling's constants are a median fit to smooth specimens. The life scatter factor of 5 is the
  DESIGN_LOCK one, equal to 5^0.143 = 1.26 on stress. No separate stress band is added.
- 7075 has no endurance limit: each row gives its life.

Loads and stresses are SEAR-7075's:
- FE-TRIG sub-model; CalculiX keys `6a1c3cb035f6b4c5` (4140) and `1bed47fb85d23aa3` (7075).
- 600 N μ 0.30 static; 517 N for fatigue.
- Neither design S nor TRIG-HOLD changes the latch loads on the sear. Design S cuts the lobe corner on the far side of
  the pivot from the nose dowel, outside the latch load path.

## Row-by-row verdict

Stresses in MPa; u = value / limit.

| # | Row | 7075 value | Limit | u | 7075 | Steel (4140) | Note |
|---|---|---|---|---|---|---|---|
| S1-S8, S10, S11 | hand and FE static rows | ≤ 316.7 | 460 / 250 bearing | ≤ 0.69 | pass | pass | S7 0.69, S3b 0.62 |
| **S9'** | upper cheek peak, 600 N, ×1.03 envelope | 486.4 | **460** | **1.057** | **fail** | pass (469 / 655) | 1.85 mm cheeks: 460, u 1.00 (at the line) |
| **S12** | pivot bore, cheek interior, pin contact | 473.5 (steel value, upper bound) | 460 | **1.029** | **fail** | pass | first element layer 527.9 (u 1.15); 1.85 cheeks: 448 |
| F1 | cheeks, max principal, 517 N | 189.5 | 369.8 | 0.51 | pass | pass | life 2.7e6 |
| F2 | centre plate, max principal | 221.8 | 369.8 | 0.60 | pass | pass | life 8.9e5 |
| F3 | nose-dowel hole edge, Kt 3 × fretting 1.5 | 311.5 | 369.8 | **0.84** | **pass** (was 1.03 at 1e5) | pass | life 8.3e4 |
| F4 | lock-pin hole edge | 290.2 | 369.8 | 0.78 | pass | pass | |
| **F5** | roller lug ring 1.0, pressed axle | 409.4 | 369.8 | **1.107** | **fail** | pass | lug R2.5 (B2 outline): 273, u 0.74; life today 1.2e4 |
| F6 | pivot boss wall | 116.3 | 369.8 | 0.31 | pass | pass | |
| D1 | design S rib under the spring leg, 22.6 N at T_max | 11.4 | 369.8 | 0.03 | pass | pass | latch leg force 5.6 N |
| D2 | design S impact, −y cheek nose arm, bending, 517 N (TRIG-STOPS loads, stiff sleeve) | 96.3 | 369.8 | 0.26 | pass on those loads | pass (106) | **the loads assume 8.1 mm of contact: see §3** |
| D3 | same, 600 N once | 103.4 | 460 | 0.22 | pass on those loads | pass | pivot reaction 1162 N < 1430 N latch |
| W1 | pivot-bore wear, greased, 517 N: 5 000 / 25 000 shots | 1 / 5 µm | 30 µm | — | pass if greased | pass | SEAR-7075 W1 × N |
| W2 | same, dry | 10 / 52 µm | 30 µm | — | fail at 25 000 | pass (3 µm) | |
| W3 | rib seat worn by the spring leg (bound): dry / greased, 25 000 | 160 / 16 µm | ≈ 200 µm (2.0° leg reach margin) | — | pass if greased | pass (8 µm dry) | 5 000 shots dry: 32 µm |
| W4 | latch face | steel dowel on the D2 nut | — | — | unchanged | unchanged | the sear plates never touch the nut catch |
| P1, P2 | press fits (nose dowel / roller axle), push-out per cheek / wall | 57-226 N / 27-109 N | captive axially | — | pass | pass | SEAR-7075, unchanged |
| **T1** | **creep at 517 N μ 0.30, TRIG-HOLD's rest, with tolerances** | **4.02-4.14°** | 2-4° | — | **fail** | 3.97-4.01° (at the line) | §1 |
| T2 | lightest pull, 517 N μ 0.05, with tolerances and face corners | 15.11 N | ≥ 15 | — | pass (0.11 N) | 15.55 N | §1 |
| **T3** | **creep and floor together, any rest** | no rest passes both | — | — | **fail** | passes at −0.32…−0.33° | §1 |
| T4 | hold, pull cap, R1, R3, held at 331 N | −5.16…−5.64°, ≤ 32.9 N, ≥ 1.165 mm, 0.910-0.934, ≤ −0.35° | ≤ −2, ≤ 45, ≥ 1.0, 0.8-1.0, ≤ 0 | — | pass | pass | |
| N1 | design F nut sleeve, 408 N, strain at the window's soft end 90.7 MPa | 0.357 | 0.40 | 0.89 | pass | 0.323 | the nut keeps more energy with a light sear (§2) |
| **N2** | design F nut sleeve, 600 N, strain at test 0b's floor 54.3 MPa | 0.626 | 0.60 | **1.04** | **fail** (floor would rise to about 60 MPa) | 0.581 | |
| B2 | Ø7 roller (SEAR-BEARING), D12 creep stack | see §4 | 4.0 | — | fail | fail | |
| M | mass | 1.99 g | — | — | — | 5.56 g | |

**Verdict: steel.**
- 7075 fails S9' and S12 (the 600 N hard limit at the guaranteed minimum), F5 and T1/T3. N2 is minor.
- F3 and the pull floor now pass, and the rib, impact bending, wear-if-greased and press fits are no obstacle.
- No small change rescues S9'/S12. 1.85 mm cheeks only reach u 1.00/0.97 and cut the nut's side play to 0.15-0.20 mm.
- Nothing changes for the 4140 sear: every row passes. T1 is at the line on the RSS basis (4.005°); see Decision 5.

## 1. Latch twin at TRIG-HOLD's rest with the sear's compliance (simulated)

`docs/sear_7075b/sear7075b_twin.py` → `sear7075b_twin.json` (raw rows `audit_out/sear_7075b/rows.jsonl`).

**Method.**
- The job is TRIG-HOLD's (`hold_twin.LOADS`, springs per load case, stops 2.03/51.6°, rest −0.33°), unchanged.
- The steel-nut spec is rebuilt from TRIG-FIX's parameters with `tol_nose_dowel_B` / `tol_tail_dowel_B` set to SEAR-7075's
  FE displacement relative to the pivot pin, scaled by F/600. The generator puts them into the sear outline and into
  the exact sear-trigger contact chain; the trigger outline is unchanged by them, checked.
- At 517 N the offsets are: 4140 nose (−0.0280, +0.0302), axle (−0.0015, −0.0067); 7075 nose (−0.0623, +0.0580),
  axle (+0.0025, −0.0121) mm.
- **Check:** the rigid rows reproduce TRIG-HOLD exactly: 3.59° / 16.94 N / hold −5.26°.

Nominal parts, rest −0.33°:

| Load | rigid (TRIG-HOLD) break / pull | 4140 break / pull / hold | 7075 break / pull / hold | 7075 R1 mm |
|---|---|---|---|---|
| d517 μ 0.05 | 3.17 / 16.94-23.89 | 3.21 / 16.85-23.81 / −5.32 | 3.24 / 16.67-23.58 / −5.33 | 1.241 |
| d517 μ 0.30 | 3.59 / 20.13-28.40 | 3.66 / 20.10-28.43 / −5.32 | **3.71** / 19.95-28.26 / −5.33 | 1.241 |
| d600 μ 0.05 | 3.05 / 19.06-26.91 | 3.10 / 18.95-26.81 | 3.13 / 18.07-25.61 | 1.234 |
| d600 μ 0.30 | 3.43 / 22.71-32.08 | 3.50 / 22.68-32.11 | 3.55 / 21.83-30.97 | 1.234 |
| r331 μ 0.30 (held) | 4.28, held −0.42 | 4.33, held −0.39 | 4.38, held −0.35 | 1.352 |
| r408 μ 0.30 | 3.92 | 3.97 | 4.02 | 1.347 |

Pivot Monte Carlo (TRIG-HOLD's 8 samples, seed 1214, pivot terms only):

| Load | rigid break max / pull | 4140 | 7075 |
|---|---|---|---|
| d517 μ 0.05 | 3.315° / ≥ 16.63 N | 3.357° / ≥ 16.55 N | 3.427° / **≥ 16.11 N** |
| d517 μ 0.30 | 3.757° | 3.821° | **3.956°** |
| d600 μ 0.30 | 3.589° / ≤ 33.29 N | 3.656° / ≤ 33.31 N | 3.781° / ≤ 32.89 N |

Hold −5.14…−5.64°, held at 331 N ≤ −0.35°, R1 ≥ 1.165 mm, R3 0.910-0.934 mm: all pass in every row.

**Governing creep at 517 N μ 0.30, with TRIG-HOLD's face/dowel terms:**

| Sear | pivot MC max + face/dowel RSS 0.184 | nominal + TRIG-CHK1 full-MC 0.31 | worst linear (+0.376) |
|---|---|---|---|
| rigid (TRIG-HOLD) | 3.94 | 3.90 | 4.13 |
| 4140 | **4.005** | 3.97 | 4.20 |
| 7075 | **4.14** | **4.02** | 4.33 |

**Pull floor** (MC min − 1 N face corners, TRIG-HOLD): rigid 15.63, 4140 15.55, **7075 15.11 N**.

**Is there a rest that works with 7075?** Per degree of rest (TRIG-HOLD §2): break +1.00°/°, lower pull +5.8 N/°,
hold −2.31°/°.
- Creep ≤ 4.0 on both bases needs the rest backed off by 0.14° (RSS basis), to −0.19°. The floor then falls to
  15.11 − 0.81 = **14.30 N**.
- Even on the lenient basis (0.02°, rest −0.31°) the floor is 14.99 N.
- So the 7075 window is empty, and either way the hold drops by 0.05-0.32°.
- 4140 needs 0.005° (about 0.2° of bush), which is inside the bench's resolution.

## 2. Release with a 7075 sear (simulated)

Files:
- `docs/sear_7075b/sear7075b_release.py` → `sear7075b_release.json`: TRIG-STOPS' `sear_session4.release()`, unchanged,
  I_sear × 2.81/7.85. The 4140 rows reproduce TRIG-STOPS to the digit.
- `sear7075b_softstring.py` → `sear7075b_softstring.json`: the base and soft-string (EA 160) envelopes, run directly.

| Quantity | 4140 | 7075 |
|---|---|---|
| Sear design energy 408 / 600 N (TPU 95A run) | 0.246 / 0.401 J | 0.238 / 0.318 J |
| Sear sleeve force 408 / 600 N, stiff end 146.2 MPa | 998 / 1331 N | 977 / 1162 N |
| Nut impact envelope 408 / 600 N, base string | 0.034-0.045 / 0.131 J | 0.048-0.062 / 0.184 J |
| Nut impact, soft string, direct | 0.117 / 0.302 J | **0.150 / 0.363 J** |

- A light sear takes less of the nut's energy, so the nut hits its own stop harder (+20-40 %). The sear's own stop gets
  a little less.
- Design F's nut sleeve at the window (90.7-143.5 MPa) still passes: 0.357 strain at 408 N, 0.42-0.51 at 600 N, pin
  ≤ 947 MPa.
- At test 0b's 54.3 MPa floor it goes over 0.60 at 600 N (0.626; steel 0.581), so a 7075 sear would raise that floor
  to about 60 MPa.
- TRIG-STOPS' one-run EA160 ratio is 9.58 for the 7075 sear on the stiff sleeve, because its base run is nearly empty.
  The direct soft-string envelope is used instead (Decision 3).

## 3. Design S: what touches the sear (finding, both materials)

- At first contact (−33.98°) the sleeve meets the sear at B(−195.48, 15.93) in the sear's latch frame, 6.34 mm above
  the pivot. The arm is 5.561 mm (TRIG-STOPS: 5.562).
- That point is on the **cheeks' nose arm**:
  - the twin generator's centre plate ends 3.19 mm lower;
  - the CAD-D2 read (`data/cad_snapshots/2026-12-03_CAD-D2_sear.json`) puts the centre plate's top at z ≈ 12.6;
  - between the cheeks above it is the nut's 7.0 mm slot.
- The sleeve spans y −5.25…+2.85, so it bears on **the −y cheek alone: 1.75 mm, not the 8.1 mm** TRIG-STOPS' sleeve
  law assumes (w 8.1, "R_part 6").
- TRIG-STOPS' own law with w = 1.75 and its design energies:

| Sear | 408 N strain (54.3 / 90.7 / 143.5 MPa) | 600 N strain | limits |
|---|---|---|---|
| 4140 | 0.92 / 0.75 / 0.62 | 1.12 / 0.91 / 0.75 | 0.40 long life at 408 N, 0.60 once at 600 N |
| 7075 | 0.91 / 0.74 / 0.61 | 1.02 / 0.83 / 0.69 | same |

- The sleeve would be crushed on the cheek's edge at the bow's real load, steel or aluminium. The sear then swings
  deeper, toward the spring leg's reach (−48.5°, 2.0° margin at 600 N).
- Rows D2/D3 above use TRIG-STOPS' loads as the spec asked. On those loads the cheek's bending is low (96-106 MPa).
  But the loads themselves need redoing.
- **What this means:** design S needs a TRIG-STOPS rework before STOPS-CAD draws it. Nothing is changed here (outside
  this task).

Rib under the spring leg (design S):
- Leg force 5.6 N at the latch and 22.6 N at the deepest swing (TRIG-STOPS T_max 158 N·mm on 7.0 mm).
- In-plane bending of the 1.33 mm step on the cheek alone: 11 MPa.
- The sharp seat corner flattens to 0.015 mm² (7075) / 0.008 mm² (4140) and then carries the load.
- Archard bound (slide 10.3 mm per shot, k as SEAR-7075): 7075 wears 160 µm dry or 16 µm greased over 25 000 cycles.
  About 0.1 mm off the corner costs 0.9° of the leg's 2.0° reach margin. **7075 needs the seat greased; steel does
  not** (8 µm dry).

## 4. B2 (Ø7 roller) creep with the sear's compliance

Same twin, `tail_dowel_d_mm` 7.0: SEAR-BEARING's B2, axle moved 0.5 mm along the force line by the generator. The
trigger outline is the generator's B2 one. Nominal parts, 517 N:

| Rest | Sear | break μ 0.30 | pull μ 0.05 lower | hold |
|---|---|---|---|---|
| 0° | rigid / 4140 / 7075 | 3.57 / 3.64 / 3.69° | 15.04 / 14.99 / **14.82 N** | −4.50…−4.57° |
| −0.33° | rigid / 4140 / 7075 | 3.90 / 3.97 / **4.02°** | 16.80 / 16.71 / 16.52 N | −5.20…−5.27° |

- B2 adds +0.31° of creep over Ø6 at both rests (Ø6 rigid: 3.26 / 3.59°). That matches SEAR-BEARING's +0.26-0.31°.
- The sear's compliance adds +0.07° (4140) / +0.12° (7075).
- **D12 stacks (linear on SEAR-BEARING's rigid 3.984° at rest 0):** 4140 **4.05°**, 7075 **4.10°**. That is SEAR-7075's
  4.053 / 4.106 again.
- **At TRIG-HOLD's rest, on its two bases:**
  - rigid 4.25 / 4.21°;
  - 4140 4.32 / 4.28°;
  - 7075 4.37 / 4.33°;
  - linear, no B2 Monte Carlo run.
- B2 fails R7 in both materials at both rests. With 7075 at rest 0 its nominal floor is under 15 N too.
- Nothing here changes SEAR-BEARING's or SEAR-7075's note: B2 needs its own rest/creep study, steel or not.

## Decisions
1. **Static rows judged at Rp0.2 min 460 MPa, as the spec orders.**
   - SEAR-7075 Decision 3 judged at typical 503 for consistency with the other 7075 parts.
   - The spec for this re-check names the guaranteed minimum, so S9' (486) and S12 (473.5) fail and stay failed.
     Typical-Sy u is listed beside them (0.97, 0.94).
   - No limit was moved.
2. **Compliance built into the steel-nut spec through the generator's own deviation parameters,** not added as a linear
   shift as SEAR-7075 did.
   - The rigid rows reproduce TRIG-HOLD exactly, and the Monte Carlo then carries the compliance.
   - It came out larger than the linear shift (+0.20° at the MC maximum against +0.12° nominal for 7075).
   - The offset method stays `assumed`, as in SEAR-7075.
3. **Nut impact energy taken as the direct base and soft-string envelope,** not TRIG-STOPS' envelope × one-run EA160
   ratio.
   - For the 7075 sear on the stiff sleeve that ratio is 9.58, from a nearly empty base run. It would give 0.598 J at
     408 N, an artefact.
   - The direct envelope is the larger of two full 18-case runs. For steel it is 0.117 J against TRIG-STOPS' 0.104 J at
     408 N: slightly more severe than TRIG-STOPS, not less.
4. **Design S's contact-width finding reported, not fixed.** It belongs to TRIG-STOPS and STOPS-CAD.
   - Alternatives: re-size the sleeve here (out of scope, and it would pre-empt a design choice on the stops), or stay
     silent (no: STOPS-CAD waits for this task).
5. **TRIG-HOLD's set point left as it is for the steel sear** (creep 3.97-4.005° with its own compliance).
   - The excess is 0.005° on one basis, and bench test 5 measures the break and backs off above 4.0°.
   - Changing the bench sheet's setting is TRIG-HOLD's decision, not this task's. Listed in ideas.
6. **Wear rows at 25 000 cycles and at 5 000 shots.** The spec asks for 25 000. Wear is not a fatigue row, so the
   scatter factor does not strictly apply. Both are shown; the verdict uses 25 000 (more severe).

## Files
- `docs/sear_7075b/sear7075b_twin.py`, `sear7075b_twin.json`: latch rows with compliance (rest −0.33, nominal, pivot MC,
  B2).
- `docs/sear_7075b/sear7075b_release.py`, `sear7075b_release.json`: design S release with the 7075 inertia.
- `docs/sear_7075b/sear7075b_softstring.py`, `sear7075b_softstring.json`: base and soft-string envelopes.
- `docs/sear_7075b/sear7075b_checks.py`, `sear7075b_checks.json`: static, fatigue, design S, wear and nut-sleeve rows.
- Commands, in order:
  1. `python docs/sear_7075b/sear7075b_twin.py run nom 3`, then `run mc:7075:-0.33:8 3`, `run mc:4140:-0.33:8 3`,
     `run b2 3`, then `table`. Each case takes about 20-45 s.
  2. `python docs/sear_7075b/sear7075b_release.py` (about 2 min).
  3. `python docs/sear_7075b/sear7075b_softstring.py` (about 3 min).
  4. `python docs/sear_7075b/sear7075b_checks.py`.
- No FE solve. SEAR-7075's keys are reused, so nothing is registered in `data/fe_fields/manifest.d`.
